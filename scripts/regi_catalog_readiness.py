#!/usr/bin/env python3
"""Audit an Aula Digital catalog; verifies required files are readable and non-empty."""
import argparse
import csv
from pathlib import Path

REQUIRED_FILES = {
    "guide": ("GUIA_25_PLANTILLAS.md", "GUIA_20_PROCESOS.md", "GUIA_CALENDARIO_30_DIAS.md"),
    "sample": ("MUESTRA_GRATUITA_5_PLANTILLAS.md", "MUESTRA_5_PROCESOS.md", "MUESTRA_7_IDEAS.md"),
    "product_sheet": ("FICHA_PRODUCTO_Y_VALIDACION.md", "FICHA_PRODUCTO.md"),
}
FIELDS = ("product", "folder", "guide_present", "sample_present", "product_sheet_present",
          "readiness", "missing_items", "document_issues", "publication_authorized")


def first_existing(folder, candidates):
    return next((folder / name for name in candidates if (folder / name).is_file()), None)


def inspect_document(path, label):
    if path is None:
        return False, label
    try:
        content = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return False, label + " (no legible como UTF-8)"
    if not content.strip():
        return False, label + " (vacío)"
    return True, None


def audit_catalog(root):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("No existe la carpeta del catálogo")
    results = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        selected = {
            "guide": first_existing(folder, REQUIRED_FILES["guide"]),
            "sample": first_existing(folder, REQUIRED_FILES["sample"]),
            "product_sheet": first_existing(folder, REQUIRED_FILES["product_sheet"]),
        }
        checks = {key: inspect_document(path, key) for key, path in selected.items()}
        missing = [key for key, (valid, _) in checks.items() if not valid]
        issues = [issue for valid, issue in checks.values() if issue]
        results.append({
            "product": folder.name,
            "folder": folder.as_posix(),
            "guide_present": "yes" if checks["guide"][0] else "no",
            "sample_present": "yes" if checks["sample"][0] else "no",
            "product_sheet_present": "yes" if checks["product_sheet"][0] else "no",
            "readiness": "documentacion_incompleta" if missing else "listo_para_revision_humana",
            "missing_items": "; ".join(missing),
            "document_issues": "; ".join(issues),
            "publication_authorized": "no",
        })
    return results


def write_report(root, output):
    rows = audit_catalog(root)
    output = Path(output)
    output.parent.mkdir(parents=True, exist_ok=True)
    try:
        handle = output.open("x", newline="", encoding="utf-8")
    except FileExistsError as exc:
        raise ValueError("El informe ya existe; no se sobrescribirá") from exc
    try:
        with handle:
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
    except Exception:
        output.unlink(missing_ok=True)
        raise
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogo", help="Carpeta raíz de productos")
    parser.add_argument("salida", help="Ruta nueva para el informe CSV")
    args = parser.parse_args()
    rows = write_report(args.catalogo, args.salida)
    ready = sum(row["readiness"] == "listo_para_revision_humana" for row in rows)
    print(f"Auditoría terminada: {len(rows)} productos; {ready} listos para revisión humana. Publicación autorizada: 0.")


if __name__ == "__main__":
    main()
