#!/usr/bin/env python3
"""Audit draft completeness and editorial placeholders; never approves or edits content."""
from __future__ import annotations
import argparse
import json
from pathlib import Path

REQUIRED = ("GUIA_BORRADOR.md", "MUESTRA_BORRADOR.md", "FICHA_PRODUCTO.md", "REVISION_CALIDAD.md", "PLAN_VALIDACION.md")
PLACEHOLDERS = (
    "[crear ", "[indicar ", "[añadir ", "[completar", "desarrollar aquí",
    "añadir aquí", "pendiente de verificar", "fuentes pendientes",
    "no contiene validación", "borrador · revisión humana pendiente",
)

def audit(root: Path) -> dict:
    root = Path(root)
    if not root.is_dir():
        raise ValueError("draft_root_not_directory")
    products = []
    for folder in sorted(p for p in root.iterdir() if p.is_dir() and not p.name.startswith(".")):
        issues = []
        docs = {}
        for name in REQUIRED:
            path = folder / name
            if not path.is_file():
                issues.append("missing:" + name)
                continue
            try:
                content = path.read_text(encoding="utf-8")
            except UnicodeDecodeError:
                issues.append("invalid_utf8:" + name)
                continue
            if not content.strip():
                issues.append("empty:" + name)
                continue
            words = len(content.split())
            placeholder_hits = [marker for marker in PLACEHOLDERS if marker in content.casefold()]
            docs[name] = {"words": words, "placeholder_markers": placeholder_hits}
            if placeholder_hits:
                issues.append("placeholders:" + name)
            if name == "GUIA_BORRADOR.md" and words < 120:
                issues.append("guide_too_short")
            if name == "MUESTRA_BORRADOR.md" and words < 35:
                issues.append("sample_too_short")
        status = "requiere_completar_borrador" if issues else "completitud_basica_sin_validacion_editorial"
        products.append({"slug": folder.name, "status": status, "documents": docs, "issues": issues})
    if not products:
        raise ValueError("no_product_draft_folders")
    issue_count = sum(len(item["issues"]) for item in products)
    return {
        "schema_version": 1,
        "products_audited": len(products),
        "products_with_issues": sum(bool(item["issues"]) for item in products),
        "issue_count": issue_count,
        "products": products,
        "human_review_required": True,
        "editorial_accuracy_verified": False,
        "demand_validated": False,
        "publication_authorized": False,
        "spending_authorized": False,
        "external_actions_performed": False,
    }

def write_report(root: Path, output: Path) -> dict:
    output = Path(output)
    if output.exists():
        raise ValueError("output_exists_no_overwrite")
    result = audit(root)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=2) + chr(10), encoding="utf-8")
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft_root")
    parser.add_argument("output_json")
    args = parser.parse_args()
    result = write_report(Path(args.draft_root), Path(args.output_json))
    print(f"{result['products_audited']} borradores auditados; {result['issue_count']} incidencias; sin aprobación automática.")

if __name__ == "__main__":
    main()
