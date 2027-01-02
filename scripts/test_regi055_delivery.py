import io
import json
import sqlite3
import tempfile
import unittest
import zipfile
from pathlib import Path

from regi055_delivery import DeliveryError, MAX_MEMBER, Simulator, fixture, sha, validate_zip


def custom_zip(name, content, attr=None):
    stream = io.BytesIO()
    with zipfile.ZipFile(stream, "w") as archive:
        info = zipfile.ZipInfo(name)
        if attr is not None:
            info.external_attr = attr
        archive.writestr(info, content)
    payload = stream.getvalue()
    return payload, {"schema": 1, "zip_sha256": sha(payload), "files": {name: sha(content)}}


class IntegrityTests(unittest.TestCase):
    def setUp(self):
        self.payload, self.manifest = fixture()

    def test_valid(self):
        validate_zip(self.payload, self.manifest)

    def test_fixture_deterministic(self):
        self.assertEqual(fixture(), fixture())
        self.assertEqual(len(self.manifest["files"]), 25)

    def test_truncated(self):
        with self.assertRaisesRegex(DeliveryError, "zip_digest"):
            validate_zip(self.payload[:-1], self.manifest)

    def test_bad_zip_even_with_matching_hash(self):
        data = b"no zip"
        with self.assertRaisesRegex(DeliveryError, "invalid_zip"):
            validate_zip(data, {"schema": 1, "zip_sha256": sha(data), "files": {"a.txt": sha(b"1")}})

    def test_per_file_digest(self):
        self.manifest["files"]["fixture-01.txt"] = "0"*64
        with self.assertRaisesRegex(DeliveryError, "member_digest"):
            validate_zip(self.payload, self.manifest)

    def test_missing_member(self):
        self.manifest["files"].pop("fixture-01.txt")
        with self.assertRaisesRegex(DeliveryError, "zip_members"):
            validate_zip(self.payload, self.manifest)

    def test_traversal(self):
        with self.assertRaisesRegex(DeliveryError, "unsafe_name"):
            validate_zip(*custom_zip("../escape.txt", b"no"))

    def test_absolute_path(self):
        with self.assertRaisesRegex(DeliveryError, "unsafe_name"):
            validate_zip(*custom_zip("/escape.txt", b"no"))

    def test_symlink(self):
        with self.assertRaisesRegex(DeliveryError, "unsafe_member"):
            validate_zip(*custom_zip("link.txt", b"target", 0o120777 << 16))

    def test_large_member(self):
        with self.assertRaisesRegex(DeliveryError, "member_size"):
            validate_zip(*custom_zip("large.txt", b"0"*(MAX_MEMBER + 1)))

    def test_zip_size(self):
        with self.assertRaisesRegex(DeliveryError, "zip_size"):
            validate_zip(b"0"*2_000_001, self.manifest)

    def test_crc_failure_with_matching_zip_hash(self):
        altered = self.payload.replace(b"SIMULACION 01", b"SIMULACIoN 01", 1)
        self.assertNotEqual(altered, self.payload)
        self.manifest["zip_sha256"] = sha(altered)
        with self.assertRaisesRegex(DeliveryError, "invalid_zip"):
            validate_zip(altered, self.manifest)


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "demo.sqlite"
        self.payload, self.manifest = fixture()
        self.sim = Simulator(self.path, self.payload, self.manifest)
        self.sim.create_demo_order("DEMO-ORDER", 100, 30)

    def fetch(self, req="DEMO-A", now=101, fault="none"):
        return self.sim.fetch("DEMO-ORDER", req, now, fault)

    def test_success_and_receipt(self):
        result, data = self.fetch()
        self.assertEqual(result["status"], "delivered")
        self.assertEqual(result["receipt"]["payment"], "NOT_PROCESSED")
        self.assertEqual(result["receipt"]["zip_sha256"], sha(data))
        self.assertEqual(data, self.payload)

    def test_retry_after_interruption(self):
        self.assertEqual(self.fetch(fault="interrupted"), ({"status":"interrupted","attempts":1}, None))
        self.assertEqual(self.fetch("DEMO-B")[0]["status"], "delivered")

    def test_corruption_no_receipt(self):
        result, data = self.fetch(fault="corrupt")
        self.assertEqual(result["status"], "integrity_failed")
        self.assertIsNone(data)
        self.assertNotIn("receipt", result)

    def test_idempotent_success_after_restart(self):
        first = self.fetch()
        self.sim = Simulator(self.path, self.payload, self.manifest)
        self.assertEqual(first, self.fetch())

    def test_idempotent_failure(self):
        first = self.fetch(fault="interrupted")
        self.assertEqual(first, self.fetch())
        self.assertEqual(self.fetch("DEMO-B")[0]["attempts"], 2)

    def test_receipt_not_duplicated(self):
        first, _ = self.fetch()
        second, _ = self.fetch("DEMO-B")
        self.assertEqual(first["receipt"], second["receipt"])

    def test_attempt_limit(self):
        for req in ["DEMO-A","DEMO-B","DEMO-C"]:
            self.fetch(req, fault="interrupted")
        self.assertEqual(self.fetch("DEMO-D"), ({"status":"attempt_limit","attempts":3}, None))

    def test_expired_even_after_success(self):
        self.fetch()
        self.assertEqual(self.fetch(now=130), ({"status":"denied_digest_or_expiry"}, None))

    def test_unknown_order(self):
        self.assertEqual(self.sim.fetch("DEMO-UNKNOWN","DEMO-A",101), ({"status":"unknown_demo_order"},None))

    def test_non_demo_id(self):
        with self.assertRaisesRegex(DeliveryError, "demo_id_required"):
            self.sim.fetch("real-order","DEMO-A",101)

    def test_invalid_fault(self):
        with self.assertRaisesRegex(DeliveryError, "invalid_request"):
            self.fetch(fault="other")

    def test_order_conflict(self):
        with self.assertRaisesRegex(DeliveryError, "existing_order_conflict"):
            self.sim.create_demo_order("DEMO-ORDER", 102,30)

    def test_order_idempotency_no_extension(self):
        self.sim.create_demo_order("DEMO-ORDER",100,30)
        self.assertEqual(self.fetch(now=130)[0]["status"], "denied_digest_or_expiry")

    def test_digest_mismatch_ledger(self):
        with sqlite3.connect(self.path) as db:
            db.execute("UPDATE demo_orders SET digest='incorrect'")
        self.assertEqual(self.fetch(), ({"status":"denied_digest_or_expiry"},None))

    def test_ledger_no_receipt_after_failures(self):
        self.fetch(fault="corrupt")
        with sqlite3.connect(self.path) as db:
            self.assertIsNone(db.execute("SELECT receipt FROM demo_orders").fetchone()[0])

    def test_independent_demo_orders(self):
        self.fetch()
        self.sim.create_demo_order("DEMO-SECOND", 100)
        second, _ = self.sim.fetch("DEMO-SECOND","DEMO-A",101)
        self.assertEqual(second["attempts"], 1)
        self.assertNotEqual(second["receipt"]["order_id"], "DEMO-ORDER")


if __name__ == "__main__":
    unittest.main()
