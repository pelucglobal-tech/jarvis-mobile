#!/usr/bin/env python3
"""Deterministic editorial preflight for Aula Digital drafts.

Counts expected learning units and checks for basic review safeguards. This is
not fact-checking, plagiarism detection, legal review or editorial approval.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path

PRODUCTS = {
    "kit_practico_ia": {
        "title": "Kit práctico de IA",
        "guide": "products/aula-digital/kit-practico-ia-v1/GUIA_25_PLANTILLAS.md",
        "expected_units": 25,
        "unit_pattern": r"^###\s+\d+\.",
        "validation": "products/aula-digital/kit-practico-ia-v1/FICHA_PRODUCTO_Y_VALIDACION.md",
    },
    "calendario_editorial": {
        "title": "Calendario editorial de 30 días",
        "guide": "products/aula-digital/kit-calendario-editorial-30-dias/GUIA_CALENDARIO_30_DIAS.md",
        "expected_units": 30,
        "unit_pattern": r"^\|\s*\d{1,2}\s*\|",
        "validation": "products/aula-digital/kit-calendario-editorial-30-dias/FICHA_PRODUCTO.md",
    },
    "procesos_pequenos_negocios": {
        "title": "Procesos para pequeños negocios",
        "guide": "products/aula-digital/kit-procesos-pequenos-negocios/GUIA_20_PROCESOS.md",
        "expected_units": 20,
        "unit_pattern": r"^\d+\.\s+",
        "validation": "products/aula-digital/kit-procesos-pequenos-negocios/FICHA_PRODUCTO.md",
    },
}
REQUIRED_GUIDE_SIGNALS = ("revis", "privacidad", "fuente")
REQUIRED_VALIDATION_SIGNALS = ("borrador", "autoriz", "no hay ventas")


def inspect_product(root: Path, product_id: str, spec: dict) -> dict:
    guide_path = root / spec["guide"]
    validation_path = root / spec["validation"]
    guide = guide_path.read_text(encoding="utf-8") if guide_path.is_file() else ""
    validation = validation_path.read_text(encoding="utf-8") if validation_path.is_file() else ""
    unit_lines = guide.splitlines()
    learning_section_present = True
    if product_id == "kit_practico_ia":
        start = next((i for i, line in enumerate(unit_lines) if line.strip() == "## Bloque 1 — Organizar el día"), None)
        end = next((i for i, line in enumerate(unit_lines) if line.strip() == "## Hoja de práctica"), None)
        learning_section_present = start is not None and end is not None and end > start
        unit_lines = unit_lines[start + 1:end] if learning_section_present else []
    elif product_id == "procesos_pequenos_negocios":
        accepted_headings = {"## 20 procesos editables", "## 20 mapas iniciales de procesos"}
        start = next((i for i, line in enumerate(unit_lines) if line.strip() in accepted_headings), None)
        learning_section_present = start is not None
        if start is None:
            unit_lines = []
        else:
            end = next((i for i in range(start + 1, len(unit_lines)) if unit_lines[i].startswith("## ")), len(unit_lines))
            unit_lines = unit_lines[start + 1:end]
    unit_count = sum(bool(re.match(spec["unit_pattern"], line.strip())) for line in unit_lines)
    guide_lower, validation_lower = guide.lower(), validation.lower()
    signals = {
        "guide_exists": guide_path.is_file(),
        "validation_exists": validation_path.is_file(),
        "learning_section_present": learning_section_present,
        "expected_learning_units": unit_count == spec["expected_units"],
        "privacy_guidance_present": any(term in guide_lower for term in ("privad", "datos personales", "datos que no deben recopilarse", "datos bancarios", "contraseñas")),
        "verification_guidance_present": any(word in guide_lower for word in ("verific", "fuente", "comprueba")),
        "owner_approval_gate_present": "aprob" in validation_lower or "autoriz" in validation_lower,
        "commercial_status_disclosed": any(word in validation_lower for word in ("sin ventas", "no hay ventas", "no publicado", "sin ingresos")),
    }
    return {
        "product_id": product_id,
        "title": spec["title"],
        "expected_units": spec["expected_units"],
        "detected_units": unit_count,
        "checks": signals,
        "structural_preflight_passed": all(signals.values()),
        "editorial_approved": False,
        "commercially_validated": False,
        "sales_enabled": False,
        "owner_review_required": True,
    }


def run_preflight(root: Path = Path("."), out_dir: Path = Path("output")) -> dict:
    products = [inspect_product(root, key, spec) for key, spec in PRODUCTS.items()]
    report = {
        "schema_version": 1,
        "audit": "REGI_AULA_DIGITAL_EDITORIAL_PREFLIGHT",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "local_deterministic_no_ai_no_network_no_secrets",
        "summary": {
            "products_checked": len(products),
            "structural_preflight_passed": sum(p["structural_preflight_passed"] for p in products),
            "products_requiring_owner_review": len(products),
            "editorial_approved": 0,
            "commercially_validated": 0,
            "sales_enabled": 0,
            "budget_eur": 0,
        },
        "products": products,
        "limitations": [
            "Unit counts and safeguard wording do not establish factual accuracy, originality, rights clearance or usefulness.",
            "No external sources are fetched and no claims are independently fact-checked.",
            "A passing preflight is not editorial approval or permission to publish or sell.",
            "Owner approval remains required; no accounts, contact, publication, spending or sales occur.",
        ],
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "regi-aula-digital-editorial-preflight.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# REGI — Preflight editorial de Aula Digital",
        "",
        f"- Generado UTC: {report['generated_at_utc']}",
        "- Modo: local y determinista; sin IA externa, red, secretos ni gastos.",
        f"- Productos revisados: {len(products)}",
        f"- Preflight estructural superado: {report['summary']['structural_preflight_passed']}",
        "- Aprobación editorial: 0",
        "- Ventas habilitadas e ingresos: 0 €",
        "",
    ]
    for product in products:
        lines += [
            f"## {product['title']}",
            f"- Unidades detectadas: {product['detected_units']}/{product['expected_units']}",
            f"- Preflight: {'OK' if product['structural_preflight_passed'] else 'REVISAR'}",
        ]
        lines.extend(f"- {name}: {'OK' if passed else 'REVISAR'}" for name, passed in product["checks"].items())
        lines.append("- Decisión: revisión editorial y autorización del propietario pendientes.")
        lines.append("")
    lines += [
        "## Límites",
        "- Este control no verifica hechos, originalidad, licencias, demanda ni cumplimiento legal.",
        "- Superar el preflight no autoriza publicación, venta, contacto ni gasto.",
        "- Los tres productos siguen siendo borradores sujetos a revisión humana.",
        "",
    ]
    (out_dir / "regi-aula-digital-editorial-preflight.md").write_text("\n".join(lines), encoding="utf-8")
    return report


if __name__ == "__main__":
    result = run_preflight()
    print(json.dumps(result["summary"], ensure_ascii=False))
