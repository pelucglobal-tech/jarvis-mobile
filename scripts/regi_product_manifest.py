#!/usr/bin/env python3
"""Build a deterministic, read-only inventory for an Aula Digital product folder."""
import argparse
import hashlib
import json
from pathlib import Path

EXCLUDED_PARTS = {".git", "__pycache__", ".pytest_cache"}
EXCLUDED_SUFFIXES = {".pyc", ".zip", ".tmp"}
REQUIRED_TEXT_SUFFIXES = {".md", ".csv", ".txt"}


def inventory(product_dir):
    root = Path(product_dir).resolve()
    if not root.is_dir():
        raise ValueError("La carpeta de producto no existe")
    entries = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or any(part in EXCLUDED_PARTS for part in path.parts):
            continue
        if path.suffix.lower() in EXCLUDED_SUFFIXES or path.name in {"MANIFEST.json", "MANIFEST.md"}:
            continue
        resolved = path.resolve()
        if root not in resolved.parents:
            raise ValueError("Se detectó una ruta fuera de la carpeta de producto")
        data = path.read_bytes()
        entries.append({
            "path": path.relative_to(root).as_posix(),
            "bytes": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
        })
    if not entries:
        raise ValueError("La carpeta no contiene archivos de producto")
    return {
        "schema_version": 1,
        "product": root.name,
        "file_count": len(entries),
        "total_bytes": sum(item["bytes"] for item in entries),
        "files": entries,
        "status": "inventory_only_not_publication_approval",
    }


def write_manifest(product_dir, output_dir):
    manifest = inventory(product_dir)
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    (target / "MANIFEST.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8"
    )
    lines = [
        f"# Inventario · {manifest['product']}", "",
        f"- Archivos: {manifest['file_count']}",
        f"- Tamaño total: {manifest['total_bytes']} bytes",
        "- Estado: inventario técnico; no implica aprobación comercial ni publicación.", "",
        "| Archivo | Bytes | SHA-256 |", "|---|---:|---|",
    ]
    lines.extend(f"| `{item['path']}` | {item['bytes']} | `{item['sha256']}` |" for item in manifest["files"])
    (target / "MANIFEST.md").write_text("\\n".join(lines) + "\\n", encoding="utf-8")
    return manifest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("producto", help="Carpeta del producto")
    parser.add_argument("salida", help="Carpeta donde guardar los manifiestos")
    args = parser.parse_args()
    result = write_manifest(args.producto, args.salida)
    print(f"Inventario creado: {result['file_count']} archivos; sin publicación ni acciones externas.")


if __name__ == "__main__":
    main()
