#!/usr/bin/env python3
"""Compare two REGI product manifests and report file-level changes without modifying either."""
import argparse
import json
from pathlib import Path


def load_manifest(path):
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise ValueError(f"No se pudo leer un manifiesto válido: {path}") from exc
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("Versión de manifiesto no compatible")
    files = data.get("files")
    if not isinstance(files, list):
        raise ValueError("El manifiesto no contiene una lista de archivos")
    indexed = {}
    for item in files:
        if not isinstance(item, dict):
            raise ValueError("Entrada de archivo no válida")
        name, digest = item.get("path"), item.get("sha256")
        if not isinstance(name, str) or not name or name.startswith("/") or ".." in Path(name).parts:
            raise ValueError("Ruta de archivo no válida en el manifiesto")
        if not isinstance(digest, str) or len(digest) != 64 or any(c not in "0123456789abcdef" for c in digest.lower()):
            raise ValueError(f"SHA-256 no válido para {name}")
        if name in indexed:
            raise ValueError(f"Ruta duplicada en el manifiesto: {name}")
        indexed[name] = digest.lower()
    return data, indexed


def compare_manifests(previous_path, current_path):
    previous, old = load_manifest(previous_path)
    current, new = load_manifest(current_path)
    if previous.get("product") != current.get("product"):
        raise ValueError("Los manifiestos pertenecen a productos distintos")
    added = sorted(new.keys() - old.keys())
    removed = sorted(old.keys() - new.keys())
    changed = sorted(name for name in old.keys() & new.keys() if old[name] != new[name])
    unchanged = sorted(name for name in old.keys() & new.keys() if old[name] == new[name])
    return {
        "product": current.get("product"),
        "previous_file_count": len(old),
        "current_file_count": len(new),
        "added": added,
        "removed": removed,
        "changed": changed,
        "unchanged": unchanged,
        "has_changes": bool(added or removed or changed),
        "status": "comparison_only_not_publication_approval",
        "publication_authorized": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("anterior", help="MANIFEST.json anterior")
    parser.add_argument("actual", help="MANIFEST.json actual")
    parser.add_argument("--salida", help="Ruta nueva para guardar el informe JSON")
    args = parser.parse_args()
    report = compare_manifests(args.anterior, args.actual)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.salida:
        destination = Path(args.salida)
        if destination.exists():
            raise ValueError("El informe ya existe; no se sobrescribirá")
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(rendered, encoding="utf-8")
    print(rendered, end="")


if __name__ == "__main__":
    main()
