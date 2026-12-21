#!/usr/bin/env python3
"""Identify editorial coverage signals and possible gaps without editing product files."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

TOPICS = {
    "objetivo_y_publico": ("objetivo", "audiencia", "publico", "para quien", "necesidad"),
    "instrucciones_y_pasos": ("paso", "procedimiento", "instruccion", "como hacerlo", "proceso"),
    "ejemplos_practicos": ("ejemplo", "caso practico", "demostracion", "situacion"),
    "plantillas_y_ejercicios": ("plantilla", "ejercicio", "hoja de trabajo", "rellenar", "practica"),
    "revision_y_calidad": ("revision", "lista de comprobacion", "checklist", "calidad", "evaluacion"),
    "fuentes_y_privacidad": ("fuente", "referencia", "privacidad", "datos personales", "derechos"),
}
DOCS = ("GUIA_25_PLANTILLAS.md", "GUIA_20_PROCESOS.md", "GUIA_CALENDARIO_30_DIAS.md",
        "GUIA_BORRADOR.md", "MUESTRA_GRATUITA_5_PLANTILLAS.md", "MUESTRA_5_PROCESOS.md",
        "MUESTRA_7_IDEAS.md", "MUESTRA_BORRADOR.md", "FICHA_PRODUCTO.md",
        "FICHA_PRODUCTO_Y_VALIDACION.md", "PLAN_VALIDACION.md", "REVISION_CALIDAD.md")

def normalize(value: str) -> str:
    return value.casefold().replace("á", "a").replace("é", "e").replace("í", "i").replace("ó", "o").replace("ú", "u").replace("ü", "u")

def analyze(root: Path) -> dict:
    root = Path(root)
    if not root.is_dir():
        raise ValueError("product_root_not_directory")
    products = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        chunks, docs, issues = [], [], []
        for name in DOCS:
            path = folder / name
            if not path.is_file():
                continue
            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                issues.append("invalid_utf8:" + name)
                continue
            chunks.append(content)
            docs.append(name)
        if not docs:
            continue
        corpus = normalize("\n".join(chunks))
        coverage = {}
        missing = []
        for topic, terms in TOPICS.items():
            hits = [term for term in terms if normalize(term) in corpus]
            coverage[topic] = {"detected": bool(hits), "signals": hits}
            if not hits:
                missing.append(topic)
        products.append({"slug": folder.name, "documents_scanned": docs,
                         "topic_coverage": coverage, "possible_gaps": missing,
                         "issues": issues,
                         "interpretation": "La ausencia de una señal textual no demuestra que el tema falte; revisar el contenido."})
    if not products:
        raise ValueError("no_product_documents")
    return {"schema_version": 1, "products_analyzed": len(products),
            "possible_gap_count": sum(len(p["possible_gaps"]) for p in products),
            "products": products, "semantic_quality_verified": False,
            "human_review_required": True, "publication_authorized": False,
            "spending_authorized": False, "external_actions_performed": False}

def write_report(root: Path, json_output: Path, markdown_output: Path) -> dict:
    for output in (Path(json_output), Path(markdown_output)):
        if output.exists():
            raise ValueError("output_exists_no_overwrite")
    result = analyze(root)
    lines = ["# Informe de cobertura temática", "",
             "Señales de texto detectadas automáticamente; no es una evaluación semántica ni una certificación de calidad.", ""]
    for product in result["products"]:
        lines.extend(["## " + product["slug"], "",
                      "- Documentos revisados: " + str(len(product["documents_scanned"])),
                      "- Posibles temas que conviene comprobar: " + (", ".join(product["possible_gaps"]) or "ninguno detectado") + ".",
                      "- Interpretación: ausencia de palabras clave no demuestra ausencia de contenido.", ""])
    Path(json_output).parent.mkdir(parents=True, exist_ok=True)
    Path(markdown_output).parent.mkdir(parents=True, exist_ok=True)
    Path(json_output).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    Path(markdown_output).write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("product_root")
    parser.add_argument("output_json")
    parser.add_argument("output_markdown")
    args = parser.parse_args()
    result = write_report(Path(args.product_root), Path(args.output_json), Path(args.output_markdown))
    print(f"{result['products_analyzed']} productos analizados; {result['possible_gap_count']} posibles huecos para revisión.")

if __name__ == "__main__":
    main()
