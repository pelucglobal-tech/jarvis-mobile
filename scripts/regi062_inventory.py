"""Inventario físico offline. Compara un manifiesto local con archivos de solo lectura.
No crea ni aprueba entregables, ni consulta GitHub, cuentas o red.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import errno
import hashlib
import json
import os
from pathlib import PurePosixPath
import re
import stat
import sys

MAX_MANIFEST = 512 * 1024
MAX_ENTRIES = 200
MAX_FILE = 32 * 1024 * 1024
MAX_TOTAL = 128 * 1024 * 1024
CHUNK = 64 * 1024
STATES = {"PREPARADO", "VERIFICADO", "BLOQUEADO", "CANCELADO", "PENDIENTE"}
TOKEN = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}\Z")
SHA256 = re.compile(r"[a-f0-9]{64}\Z")
SEGMENT = re.compile(r"[A-Za-z0-9_][A-Za-z0-9_. -]{0,99}\Z")


class InventoryError(ValueError):
    """Entrada inválida o plataforma incompatible; nunca una aprobación."""


def _unique_pairs(pairs):
    out = {}
    for key, value in pairs:
        if key in out:
            raise InventoryError("clave JSON duplicada")
        out[key] = value
    return out


def _platform():
    if not all(hasattr(os, k) for k in ("O_NOFOLLOW", "O_DIRECTORY", "O_NONBLOCK")):
        raise InventoryError("se requiere un sistema POSIX con O_NOFOLLOW")
    if os.open not in os.supports_dir_fd or os.stat not in os.supports_dir_fd:
        raise InventoryError("el sistema no admite descriptores de directorio")


def _safe_path(value):
    if not isinstance(value, str) or not 1 <= len(value) <= 240:
        return False
    parts = value.split("/")
    return (len(parts) <= 12 and
            all(SEGMENT.fullmatch(p) and not p.endswith((" ", "."))
                for p in parts) and
            str(PurePosixPath(value)) == value)


def _token(value):
    return isinstance(value, str) and TOKEN.fullmatch(value) is not None


def validate(manifest):
    if not isinstance(manifest, dict) or set(manifest) != {"schema", "entries"}:
        raise InventoryError("manifest requiere schema y entries")
    if type(manifest["schema"]) is not int or manifest["schema"] != 1:
        raise InventoryError("schema no admitido")
    items = manifest["entries"]
    if not isinstance(items, list) or not 1 <= len(items) <= MAX_ENTRIES:
        raise InventoryError("número de entradas inválido")
    result = []
    fields = {"id", "version", "path", "sha256", "declared_state"}
    for i, item in enumerate(items, 1):
        if not isinstance(item, dict) or set(item) != fields:
            raise InventoryError(f"entrada {i}: campos inválidos")
        if not _token(item["id"]) or not _token(item["version"]):
            raise InventoryError(f"entrada {i}: identidad/versión inválida")
        if not _safe_path(item["path"]):
            raise InventoryError(f"entrada {i}: ruta no admitida")
        if not isinstance(item["sha256"], str) or not SHA256.fullmatch(item["sha256"]):
            raise InventoryError(f"entrada {i}: SHA-256 inválido")
        if not isinstance(item["declared_state"], str) or item["declared_state"] not in STATES:
            raise InventoryError(f"entrada {i}: estado no admitido")
        result.append(dict(item))
    # Stable and independent of original order.
    return sorted(result, key=lambda x: (x["id"], x["version"], x["path"],
                                         x["sha256"], x["declared_state"]))


def _signature(st):
    return (st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns)


def _bounded_read(fd, limit):
    """Read at most limit + 1, with a pre/post change check."""
    before = os.fstat(fd)
    if not stat.S_ISREG(before.st_mode):
        raise InventoryError("entrada no regular")
    if before.st_size > limit:
        raise InventoryError("límite de tamaño")
    out = bytearray()
    while len(out) <= limit:
        block = os.read(fd, min(CHUNK, limit + 1 - len(out)))
        if not block:
            break
        out.extend(block)
    if len(out) > limit:
        raise InventoryError("límite de tamaño")
    if _signature(before) != _signature(os.fstat(fd)) or len(out) != before.st_size:
        raise InventoryError("archivo cambió durante lectura")
    return bytes(out)


def load_manifest(path):
    _platform()
    try:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        try:
            raw = _bounded_read(fd, MAX_MANIFEST)
        finally:
            os.close(fd)
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_pairs)
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError) as exc:
        # Never output absolute paths or partial untrusted input.
        raise InventoryError("manifest ilegible o JSON inválido") from exc


def _status(result, **values):
    return {"physical_status": result, "actual_sha256": None, "size_bytes": None, **values}


def _inspect(base_fd, relative, budget):
    """Open path components from held descriptors; do not follow links."""
    parents = []
    spent = 0
    fd = None
    try:
        parent_fd = base_fd
        parts = relative.split("/")
        for segment in parts[:-1]:
            child = os.open(segment, os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY,
                            dir_fd=parent_fd)
            parents.append(child)
            parent_fd = child
        named_before = os.stat(parts[-1], dir_fd=parent_fd, follow_symlinks=False)
        if stat.S_ISLNK(named_before.st_mode):
            return _status("RUTA_NO_SEGURA"), spent
        if not stat.S_ISREG(named_before.st_mode):
            return _status("NO_REGULAR"), spent
        if named_before.st_nlink != 1:
            return _status("RUTA_NO_SEGURA"), spent
        fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK,
                     dir_fd=parent_fd)
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1:
            return _status("RUTA_NO_SEGURA"), spent
        if _signature(named_before) != _signature(before):
            return _status("CAMBIO_DURANTE_LECTURA"), spent
        if before.st_size > MAX_FILE:
            return _status("LIMITE_ARCHIVO", size_bytes=before.st_size), spent
        if before.st_size > budget:
            return _status("LIMITE_TOTAL", size_bytes=before.st_size), spent
        digest = hashlib.sha256()
        # Read exactly original length at most, with no extra read past budget.
        # Post-fstat detects size or timestamp changes during the read.
        remaining = before.st_size
        while remaining:
            block = os.read(fd, min(CHUNK, remaining))
            if not block:
                break
            digest.update(block)
            spent += len(block)
            remaining -= len(block)
        try:
            named_after = os.stat(parts[-1], dir_fd=parent_fd, follow_symlinks=False)
        except OSError:
            return _status("CAMBIO_DURANTE_LECTURA"), spent
        if (remaining or _signature(before) != _signature(os.fstat(fd))
            or _signature(before) != _signature(named_after) or named_after.st_nlink != 1):
            return _status("CAMBIO_DURANTE_LECTURA"), spent
        return _status("LEIDO", actual_sha256=digest.hexdigest(),
                       size_bytes=spent), spent
    except FileNotFoundError:
        return _status("AUSENTE"), spent
    except OSError as exc:
        return _status("RUTA_NO_SEGURA" if exc.errno in (errno.ELOOP, errno.ENOTDIR)
                       else "NO_LEGIBLE"), spent
    finally:
        if fd is not None:
            os.close(fd)
        for fd in reversed(parents):
            os.close(fd)


def _duplicates(rows):
    groups = {kind: defaultdict(list) for kind in
              ("IDENTIDAD_VERSION", "RUTA", "SHA_ESPERADO", "SHA_REAL")}
    for row in rows:
        number = row["row"]
        groups["IDENTIDAD_VERSION"][(row["id"], row["version"])].append(number)
        groups["RUTA"][row["path"]].append(number)
        groups["SHA_ESPERADO"][row["sha256"]].append(number)
        if row["actual_sha256"] is not None:
            groups["SHA_REAL"][row["actual_sha256"]].append(number)
    findings = []
    for kind, by_key in groups.items():
        for key, members in sorted(by_key.items()):
            if len(members) > 1:
                findings.append({"kind": kind, "rows": members})
    return findings


def inventory(root, manifest):
    _platform()
    entries = validate(manifest)
    try:
        base_fd = os.open(root, os.O_RDONLY | os.O_NOFOLLOW | os.O_DIRECTORY)
    except OSError as exc:
        raise InventoryError("directorio raíz ilegible o no seguro") from exc
    rows, cache = [], {}
    total = 0
    try:
        for i, item in enumerate(entries, 1):
            path = item["path"]
            if path not in cache:
                cache[path], read = _inspect(base_fd, path, MAX_TOTAL - total)
                total += read
            obs = dict(cache[path])
            if obs["physical_status"] == "LEIDO":
                obs["physical_status"] = ("COINCIDE" if obs["actual_sha256"] == item["sha256"]
                                          else "CAMBIADO")
            rows.append({"row": i, **item, **obs})
    finally:
        os.close(base_fd)
    duplicates = _duplicates(rows)
    counts = defaultdict(int)
    for row in rows:
        counts[row["physical_status"]] += 1
    return {"schema": 1, "scope": "MANIFIESTO_EXPLICITO_SOLO_LECTURA",
            "approval": "NO_EVALUADA", "rows": rows,
            "duplicates": duplicates, "physical_counts": dict(sorted(counts.items())),
            "unique_paths": len(cache), "bytes_read": total,
            "needs_review": bool(duplicates or any(
                item["physical_status"] != "COINCIDE" for item in rows))}


def encode(report):
    return json.dumps(report, sort_keys=True, indent=2, ensure_ascii=True) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, help="raíz local autorizada")
    parser.add_argument("--manifest", required=True, help="manifiesto local JSON")
    args = parser.parse_args(argv)
    try:
        report = inventory(args.root, load_manifest(args.manifest))
    except InventoryError as exc:
        print(f"Entrada inválida: {exc}", file=sys.stderr)
        return 2
    print(encode(report), end="")
    return int(report["needs_review"])


if __name__ == "__main__":
    sys.exit(main())
