#!/usr/bin/env python3
"""Build a deterministic editorial navigation map from Markdown product folders."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

DOC_NAMES = ("GUIA_25_PLANTILLAS.md", "GUIA_20_PROCESOS.md", "GUIA_CALENDARIO_30_DIAS.md",
             "GUIA_BORRADOR.md", "MUESTRA_GRATUITA_5_PLANTILLAS.md", "MUESTRA_5_PROCESOS.md",
             "MUESTRA_7_IDEAS.md", "MUESTRA_BORRADOR.md", "FICHA_PRODUCTO.md",
             "FICHA_PRODUCTO_Y_VALIDACION.md", "PLAN_VALIDACION.md", "REVISION_CALIDAD.md")

def build_map(root: Path, output: Path) -> dict:
    root, output = Path(root), Path(output)
    if not root.is_dir():
        raise ValueError("product_root_not_directory")
    if output.exists():
        raise ValueError("output_exists_no_overwrite")
    products, lines = [], ["# Mapa editorial del catálogo", "",
        "Índice técnico generado desde los encabezados Markdown. No evalúa exactitud, calidad, demanda ni derechos.", ""]
    for folder in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        docs, product_lines = [], ["## " + folder.name, ""]
        for name in DOC_NAMES:
            path = folder / name
            if not path.is_file():
                continue
            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                docs.append({"file": name, "status": "invalid_utf8", "words": 0, "headings": []})
                product_lines.append("- **" + name + "**: error de codificación UTF-8.")
                continue
            headings = [line.lstrip("#").strip() for line in content.splitlines()
                        if line.startswith("#") and line.strip("# ")]
            words = len(content.split())
            duplicate_headings = sorted({h for h in headings if headings.count(h) > 1})
            docs.append({"file": name, "status": "readable", "words": words,
                         "headings": headings, "duplicate_headings": duplicate_headings})
            product_lines.append("- **" + name + "** — " + str(words) + " palabras.")
            if headings:
                product_lines.extend("  - " + heading for heading in headings)
            else:
                product_lines.append("  - Sin encabezados Markdown detectados.")
            if duplicate_headings:
                product_lines.append("  - Encabezados repetidos: " + "; ".join(duplicate_headings) + ".")
        if docs:
            products.append({"slug": folder.name, "documents": docs,
                             "document_count": len(docs),
                             "word_count": sum(d["words"] for d in docs)})
            lines.extend(product_lines + [""])
    if not products:
        raise ValueError("no_markdown_product_documents")
    result = {"schema_version": 1, "products": products,
              "product_count": len(products),
              "document_count": sum(p["document_count"] for p in products),
              "word_count": sum(p["word_count"] for p in products),
              "editorial_quality_verified": False, "human_review_required": True,
              "publication_authorized": False, "spending_authorized": False,
              "external_actions_performed": False}
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("product_root")
    parser.add_argument("output_markdown")
    args = parser.parse_args()
    result = build_map(Path(args.product_root), Path(args.output_markdown))
    print(f"{result['product_count']} productos; {result['document_count']} documentos indexados; sin aprobación automática.")

if __name__ == "__main__":
    main()
