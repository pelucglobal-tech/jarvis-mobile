#!/usr/bin/env python3
"""Audit an Aula Digital catalog and produce a readiness report; never publishes."""
import argparse
import csv
from pathlib import Path

REQUIRED_FILES = {
    "guide": ("GUIA_25_PLANTILLAS.md", "GUIA_20_PROCESOS.md", "GUIA_CALENDARIO_30_DIAS.md"),
    "sample": ("MUESTRA_GRATUITA_5_PLANTILLAS.md", "MUESTRA_5_PROCESOS.md", "MUESTRA_7_IDEAS.md"),
    "product_sheet": ("FICHA_PRODUCTO_Y_VALIDACION.md", "FICHA_PRODUCTO.md"),
}
FIELDS = ("product", "folder", "guide_present", "sample_present", "product_sheet_present",
          "readiness", "missing_items", "publication_authorized")


def first_existing(folder, candidates):
    return next((name for name in candidates if (folder / name).is_file()), None)


def audit_catalog(root):
    root = Path(root)
    if not root.is_dir():
        raise ValueError("No existe la carpeta del catálogo")
    results = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        guide = first_existing(folder, REQUIRED_FILES["guide"])
        sample = first_existing(folder, REQUIRED_FILES["sample"])
        sheet = first_existing(folder, REQUIRED_FILES["product_sheet"])
        missing = []
        if not guide:
            missing.append("guía")
        if not sample:
            missing.append("muestra")
        if not sheet:
            missing.append("ficha de producto")
        readiness = "documentacion_incompleta" if missing else "listo_para_revision_humana"
        results.append({
            "product": folder.name,
            "folder": folder.as_posix(),
            "guide_present": "yes" if guide else "no",
            "sample_present": "yes" if sample else "no",
            "product_sheet_present": "yes" if sheet else "no",
            "readiness": readiness,
            "missing_items": "; ".join(missing),
            "publication_authorized": "no",
        })
    return results


def write_report(root, output):
    rows = audit_catalog(root)
    output = Path(output)
    with output.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalogo", help="Carpeta raíz de productos")
    parser.add_argument("salida", help="Ruta del informe CSV")
    args = parser.parse_args()
    rows = write_report(args.catalogo, args.salida)
    ready = sum(row["readiness"] == "listo_para_revision_humana" for row in rows)
    print(f"Auditoría terminada: {len(rows)} productos; {ready} listos para revisión humana. Publicación autorizada: 0.")


if __name__ == "__main__":
    main()
