#!/usr/bin/env python3
"""Deterministic readiness audit for REGI's zero-cost digital product drafts.

This checks file integrity and minimum structure only. It does not certify
originality, factual accuracy, legal/tax compliance, market demand or sales.
"""
from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(".")
OUT = ROOT / "output"
PRODUCTS = {
    "kit_practico_ia": {
        "title": "Kit práctico de IA",
        "files": {
            "guide": "products/aula-digital/kit-practico-ia-v1/GUIA_25_PLANTILLAS.md",
            "sample": "products/aula-digital/kit-practico-ia-v1/MUESTRA_GRATUITA_5_PLANTILLAS.md",
            "validation": "products/aula-digital/kit-practico-ia-v1/FICHA_PRODUCTO_Y_VALIDACION.md",
            "sales_page_draft": "products/aula-digital/kit-practico-ia-v1/FICHA_VENTA_BORRADOR.md",
        },
    },
    "calendario_editorial": {
        "title": "Calendario editorial de 30 días",
        "files": {
            "guide": "products/aula-digital/kit-calendario-editorial-30-dias/GUIA_CALENDARIO_30_DIAS.md",
            "sample": "products/aula-digital/kit-calendario-editorial-30-dias/MUESTRA_7_IDEAS.md",
            "validation": "products/aula-digital/kit-calendario-editorial-30-dias/FICHA_PRODUCTO.md",
            "ideas_csv": "products/aula-digital/kit-calendario-editorial-30-dias/IDEAS_EJEMPLO.csv",
        },
    },
    "procesos_pequenos_negocios": {
        "title": "Procesos para pequeños negocios",
        "files": {
            "guide": "products/aula-digital/kit-procesos-pequenos-negocios/GUIA_20_PROCESOS.md",
            "sample": "products/aula-digital/kit-procesos-pequenos-negocios/MUESTRA_5_PROCESOS.md",
            "validation": "products/aula-digital/kit-procesos-pequenos-negocios/FICHA_PRODUCTO.md",
            "prioritization_csv": "products/aula-digital/kit-procesos-pequenos-negocios/MATRIZ_PRIORIZACION_AUTOMATIZACION.csv",
        },
    },
}
FORBIDDEN_MARKERS = ("\x00",)


def audit_products(root: Path = ROOT, out_dir: Path = OUT) -> dict:
    products = []
    for product_id, spec in PRODUCTS.items():
        checks = {}
        evidence = {}
        for role, relative in spec["files"].items():
            path = root / relative
            exists = path.is_file()
            readable = False
            nonempty = False
            structurally_valid = False
            size = 0
            error = ""
            if exists:
                try:
                    raw = path.read_bytes()
                    size = len(raw)
                    content = raw.decode("utf-8")
                    readable = True
                    nonempty = bool(content.strip())
                    if role.endswith("csv"):
                        rows = list(csv.reader(content.splitlines()))
                        structurally_valid = len(rows) >= 2 and len(rows[0]) >= 2
                    else:
                        structurally_valid = content.lstrip().startswith("#") and len(content.strip()) >= 120
                    if any(marker in content for marker in FORBIDDEN_MARKERS):
                        structurally_valid = False
                except (OSError, UnicodeDecodeError, csv.Error) as exc:
                    error = str(exc)[:160]
            checks[role] = {
                "path": relative,
                "exists": exists,
                "readable_utf8": readable,
                "nonempty": nonempty,
                "minimum_structure": structurally_valid,
                "size_bytes": size,
                "error": error,
            }
            evidence[role] = exists and readable and nonempty and structurally_valid
        passed = bool(checks) and all(evidence.values())
        products.append({
            "product_id": product_id,
            "title": spec["title"],
            "status": "complete_for_owner_review" if passed else "blocked_missing_or_invalid_files",
            "checks": checks,
            "all_integrity_checks_passed": passed,
            "commercially_validated": False,
            "editorial_approved": False,
            "sales_enabled": False,
            "budget_eur": 0,
            "owner_review_required": True,
        })

    report = {
        "schema_version": 1,
        "audit": "REGI_AULA_DIGITAL_PRODUCT_READINESS",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "local_deterministic_no_ai_no_network_no_secrets",
        "summary": {
            "products_checked": len(products),
            "products_integrity_complete": sum(p["all_integrity_checks_passed"] for p in products),
            "products_blocked": sum(not p["all_integrity_checks_passed"] for p in products),
            "commercially_validated": 0,
            "sales_enabled": 0,
            "revenue_generated_eur": 0,
        },
        "products": products,
        "limitations": [
            "File integrity and minimum structure are not editorial or factual approval.",
            "No plagiarism, rights, market demand, platform, tax or legal validation is performed.",
            "No accounts, listings, publication, external contact, spending or sales are created.",
            "Owner approval remains required before any external distribution.",
        ],
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "regi-aula-digital-product-audit.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# REGI — Auditoría de integridad de productos Aula Digital",
        "",
        f"- Generado UTC: {report['generated_at_utc']}",
        "- Modo: local, determinista, sin IA externa, red, secretos ni gastos.",
        f"- Productos revisados: {report['summary']['products_checked']}",
        f"- Integridad mínima completa: {report['summary']['products_integrity_complete']}",
        f"- Bloqueados por archivos o estructura: {report['summary']['products_blocked']}",
        "- Validación comercial: ninguna.",
        "- Ventas e ingresos: 0.",
        "",
    ]
    for product in products:
        lines += [f"## {product['title']}", f"- Estado: {product['status']}"]
        for role, check in product["checks"].items():
            status = "OK" if check["exists"] and check["readable_utf8"] and check["nonempty"] and check["minimum_structure"] else "REVISAR"
            lines.append(f"- {role}: {status} ({check['size_bytes']} bytes) — {check['path']}")
        lines.append("")
    lines += [
        "## Límites",
        "- La integridad de archivos no demuestra calidad, originalidad, exactitud ni demanda.",
        "- No se ha creado ninguna cuenta, ficha comercial ni publicación.",
        "- No se ha gastado dinero ni se han generado ingresos.",
        "- Todos los materiales requieren revisión y autorización del propietario.",
        "",
    ]
    (out_dir / "regi-aula-digital-product-audit.md").write_text("\n".join(lines), encoding="utf-8")
    return report


if __name__ == "__main__":
    report = audit_products()
    print(json.dumps(report["summary"], ensure_ascii=False))
