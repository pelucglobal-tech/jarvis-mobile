"""Offline-only ZIP delivery simulator. No network, real orders, PII or payments."""
from __future__ import annotations

import hashlib
import io
import json
import re
import sqlite3
import tempfile
import zipfile
from pathlib import Path
from typing import Mapping

MAX_ZIP = 2_000_000
MAX_MEMBER = 100_000
MAX_TOTAL = 1_000_000
MAX_FILES = 32
MAX_ATTEMPTS = 3
SAFE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*\.txt\Z")
SAFE_ID = re.compile(r"DEMO-[A-Z0-9-]{1,48}\Z")
PRICE = "9.90 EUR (referencia ficticia; no cobrada)"


class DeliveryError(Exception):
    pass


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def fixture() -> tuple[bytes, dict]:
    """Synthetic content, not the approved product or a copy of it."""
    files = {
        f"fixture-{i:02d}.txt": f"SIMULACION {i:02d} - archivo ficticio, sin valor comercial.\n".encode()
        for i in range(1, 26)
    }
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", compression=zipfile.ZIP_STORED) as archive:
        for name, content in files.items():
            info = zipfile.ZipInfo(name, date_time=(2020, 1, 1, 0, 0, 0))
            archive.writestr(info, content)
    payload = out.getvalue()
    return payload, {"schema": 1, "zip_sha256": sha(payload),
                     "files": {name: sha(content) for name, content in files.items()}}


def validate_zip(payload: bytes, manifest: Mapping) -> None:
    """Fail closed: match trusted manifest, then inspect without extraction."""
    if not isinstance(payload, bytes) or len(payload) > MAX_ZIP:
        raise DeliveryError("zip_size")
    if manifest.get("schema") != 1 or sha(payload) != manifest.get("zip_sha256"):
        raise DeliveryError("zip_digest")
    expected = manifest.get("files")
    if not isinstance(expected, dict) or not 1 <= len(expected) <= MAX_FILES:
        raise DeliveryError("manifest_files")
    try:
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            members = archive.infolist()
            names = [m.filename for m in members]
            if len(names) != len(set(names)) or set(names) != set(expected):
                raise DeliveryError("zip_members")
            if len(members) > MAX_FILES or sum(m.file_size for m in members) > MAX_TOTAL:
                raise DeliveryError("expanded_size")
            for m in members:
                if not SAFE_NAME.fullmatch(m.filename) or m.is_dir():
                    raise DeliveryError("unsafe_name")
                mode = (m.external_attr >> 16) & 0o170000
                if mode not in (0, 0o100000) or m.flag_bits & 1:
                    raise DeliveryError("unsafe_member")
                if m.file_size > MAX_MEMBER:
                    raise DeliveryError("member_size")
                with archive.open(m) as fp:
                    data = fp.read(MAX_MEMBER + 1)
                if len(data) != m.file_size or sha(data) != expected[m.filename]:
                    raise DeliveryError("member_digest")
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError, EOFError) as exc:
        raise DeliveryError("invalid_zip") from exc


class Simulator:
    """Single-machine demo: SQLite transaction serializes retry ledger.
    Request IDs are fictional idempotency keys, NOT authentication tokens.
    """

    def __init__(self, path: Path, payload: bytes, manifest: dict):
        validate_zip(payload, manifest)
        self.payload = payload
        self.manifest = json.loads(json.dumps(manifest))
        self.path = path
        with sqlite3.connect(path) as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS demo_orders(
                id TEXT PRIMARY KEY, digest TEXT NOT NULL, expires INTEGER NOT NULL,
                count INTEGER NOT NULL DEFAULT 0, receipt TEXT);
            CREATE TABLE IF NOT EXISTS demo_attempts(
                order_id TEXT NOT NULL, request_id TEXT NOT NULL, result TEXT NOT NULL,
                PRIMARY KEY(order_id,request_id));
            """)
        # No external or personal data in this fixture database.

    @staticmethod
    def _id(value: str) -> None:
        if not isinstance(value, str) or not SAFE_ID.fullmatch(value):
            raise DeliveryError("demo_id_required")

    def create_demo_order(self, order_id: str, now: int, ttl: int = 900) -> None:
        self._id(order_id)
        if not isinstance(now, int) or now < 0 or not 1 <= ttl <= 3600:
            raise DeliveryError("invalid_expiry")
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT OR IGNORE INTO demo_orders(id,digest,expires) VALUES (?,?,?)",
                       (order_id, self.manifest["zip_sha256"], now + ttl))
            row = db.execute("SELECT digest,expires FROM demo_orders WHERE id=?", (order_id,)).fetchone()
            if row != (self.manifest["zip_sha256"], now + ttl):
                raise DeliveryError("existing_order_conflict")

    def fetch(self, order_id: str, request_id: str, now: int,
              fault: str = "none") -> tuple[dict, bytes | None]:
        self._id(order_id)
        self._id(request_id)
        if fault not in {"none", "interrupted", "corrupt"} or not isinstance(now, int) or now < 0:
            raise DeliveryError("invalid_request")
        with sqlite3.connect(self.path, isolation_level=None) as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT digest,expires,count,receipt FROM demo_orders WHERE id=?",
                             (order_id,)).fetchone()
            if row is None:
                db.rollback()
                return {"status": "unknown_demo_order"}, None
            digest, expires, count, receipt = row
            if digest != self.manifest["zip_sha256"] or now >= expires:
                db.rollback()
                return {"status": "denied_digest_or_expiry"}, None
            old = db.execute("SELECT result FROM demo_attempts WHERE order_id=? AND request_id=?",
                             (order_id, request_id)).fetchone()
            if old:
                result = json.loads(old[0])
                db.commit()
                if result["status"] == "delivered":
                    validate_zip(self.payload, self.manifest)
                    return result, self.payload
                return result, None
            if count >= MAX_ATTEMPTS:
                db.rollback()
                return {"status": "attempt_limit", "attempts": count}, None
            count += 1
            if fault == "interrupted":
                result = {"status": "interrupted", "attempts": count}
                data = None
            else:
                data = self.payload[:-7] if fault == "corrupt" else self.payload
                try:
                    validate_zip(data, self.manifest)
                except DeliveryError:
                    result = {"status": "integrity_failed", "attempts": count}
                    data = None
                else:
                    if receipt is None:
                        receipt = json.dumps({
                            "receipt_id": "SIM-" + sha(order_id.encode())[:16],
                            "order_id": order_id, "payment": "NOT_PROCESSED",
                            "price_reference": PRICE, "zip_sha256": digest,
                            "first_success_at": now, "notice": "SIMULACION. NO FACTURA."
                        }, sort_keys=True)
                    result = {"status": "delivered", "attempts": count,
                              "receipt": json.loads(receipt)}
            db.execute("UPDATE demo_orders SET count=?,receipt=? WHERE id=?", (count, receipt, order_id))
            db.execute("INSERT INTO demo_attempts VALUES (?,?,?)",
                       (order_id, request_id, json.dumps(result, sort_keys=True)))
            db.commit()
            return result, data


def run_demo(output: Path) -> None:
    output.mkdir(parents=True, exist_ok=False)
    payload, manifest = fixture()
    sim = Simulator(output / "ledger.sqlite3", payload, manifest)
    now = 1_800_000_000
    sim.create_demo_order("DEMO-ORDER", now)
    results = []
    for req, fault in [("DEMO-A", "interrupted"), ("DEMO-B", "corrupt"), ("DEMO-C", "none"), ("DEMO-C", "none")]:
        result, data = sim.fetch("DEMO-ORDER", req, now, fault)
        results.append(result)
        if data:
            validate_zip(data, manifest)
            target = output / "downloaded-fixture.zip"
            with tempfile.NamedTemporaryFile(dir=output, delete=False) as fp:
                fp.write(data)
                temporary = Path(fp.name)
            temporary.replace(target)
    (output / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    (output / "simulation-results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({"states": [r["status"] for r in results], "sha256": sha(payload),
                      "payment": "NOT_PROCESSED"}, indent=2))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="New local directory only")
    run_demo(parser.parse_args().output)
