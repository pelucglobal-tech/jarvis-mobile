"""Genera un inventario de ejemplo con datos completamente ficticios."""
import argparse
import hashlib
import json
from pathlib import Path

from regi062_inventory import encode, inventory


def sha(data):
    return hashlib.sha256(data).hexdigest()


def generate(directory):
    directory = Path(directory)
    directory.mkdir(exist_ok=False)
    root = directory / "fixtures"
    root.mkdir()
    contents = {
        "one.txt": b"fixture alpha\n",
        "next.txt": b"altered fixture\n",
        "copy.txt": b"fixture alpha\n",
        "other.txt": b"unique fixture\n",
    }
    for name, data in contents.items():
        (root / name).write_bytes(data)
    expected = [
        ("DEMO-A", "1", "one.txt", b"fixture alpha\n", "PREPARADO"),
        ("DEMO-A", "2", "next.txt", b"fixture beta\n", "PREPARADO"),
        ("DEMO-B", "1", "missing.txt", b"missing fixture\n", "PENDIENTE"),
        ("DEMO-C", "1", "copy.txt", b"fixture alpha\n", "BLOQUEADO"),
        ("DEMO-D", "1", "one.txt", b"expected different\n", "VERIFICADO"),
        ("DEMO-E", "1", "other.txt", b"unique fixture\n", "PREPARADO"),
    ]
    manifest = {"schema": 1, "entries": [
        {"id": ident, "version": version, "path": name,
         "sha256": sha(data), "declared_state": state}
        for ident, version, name, data, state in expected
    ]}
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n",
                                              encoding="utf-8")
    report = inventory(root, manifest)
    (directory / "index.json").write_text(encode(report), encoding="utf-8")
    print("Ejemplo sintético creado. Estado de revisión:", report["needs_review"])
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", help="directorio nuevo (no debe existir)")
    generate(parser.parse_args().directory)
