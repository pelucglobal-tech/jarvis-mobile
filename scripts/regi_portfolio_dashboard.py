#!/usr/bin/env python3
"""Build a read-only portfolio dashboard from REGI reports; never authorizes or publishes."""
from __future__ import annotations
import argparse
import csv
import json
from pathlib import Path

def read_csv(path: Path, required: set[str]) -> list[dict]:
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or not required.issubset(set(reader.fieldnames)):
            raise ValueError(f"invalid_csv_schema:{path.name}")
        return list(reader)

def read_json(path: Path | None) -> dict | None:
    if path is None:
        return None
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"invalid_json_object:{path.name}")
    return data

def build_dashboard(catalog_csv: Path, plan_csv: Path, output: Path,
                    economics_json: Path | None = None,
                    volume_json: Path | None = None) -> dict:
    if output.exists():
        raise ValueError("output_exists_no_overwrite")
    catalog = read_csv(catalog_csv, {"product", "readiness", "publication_authorized"})
    plan = read_csv(plan_csv, {"id", "idea", "prioridad", "estado"})
    economics = read_json(economics_json)
    volume = read_json(volume_json)

    incomplete = [r for r in catalog if r["readiness"] != "listo_para_revision_humana"]
    ready_review = [r for r in catalog if r["readiness"] == "listo_para_revision_humana"]
    planned = [r for r in plan if r["estado"] == "pendiente_revision"]
    priority_counts = {level: sum(r["prioridad"] == level for r in planned)
                       for level in ("alta", "media", "baja")}

    econ_rows = (economics or {}).get("scenarios", [])
    econ_warnings = [r.get("product", "sin_nombre") for r in econ_rows
                     if not r.get("unit_economics_positive", False)]
    volume_products = (volume or {}).get("products", [])
    volume_warnings = []
    for product in volume_products:
        scenarios = product.get("scenarios", [])
        if scenarios and not any(s.get("covers_fixed_costs") for s in scenarios):
            volume_warnings.append(product.get("product", "sin_nombre"))

    blockers = []
    if incomplete:
        blockers.append({"type": "documentacion", "count": len(incomplete),
                         "items": [r["product"] for r in incomplete],
                         "action": "Completar y revisar documentos."})
    if econ_warnings:
        blockers.append({"type": "economia_unitaria", "count": len(econ_warnings),
                         "items": econ_warnings,
                         "action": "Revisar supuestos de precio y costes; no son tarifas verificadas."})
    if volume_warnings:
        blockers.append({"type": "escenarios_volumen", "count": len(volume_warnings),
                         "items": volume_warnings,
                         "action": "Revisar contribución y costes; los volúmenes son hipotéticos."})

    report = {
        "status": "informe_consolidado_revision_propietario_pendiente",
        "catalog": {"products_total": len(catalog), "ready_for_human_review": len(ready_review),
                    "documentation_incomplete": len(incomplete),
                    "publication_authorized_count": 0},
        "production": {"ideas_total": len(plan), "pending_review": len(planned),
                       "priority_counts": priority_counts},
        "economics": {"included": economics is not None, "unit_scenarios": len(econ_rows),
                      "products_with_non_positive_contribution": econ_warnings},
        "volume_sensitivity": {"included": volume is not None,
                               "scenario_count": (volume or {}).get("scenario_count", 0),
                               "products_not_covering_fixed_costs_in_any_scenario": volume_warnings},
        "blockers": blockers,
        "owner_actions": [
            "Revisar los productos y resolver los bloqueos documentales.",
            "Confirmar con datos vigentes las comisiones, costes y obligaciones fiscales.",
            "Validar utilidad y demanda con pruebas autorizadas antes de elegir canales.",
            "Decidir expresamente si se autoriza alguna publicación o gasto."
        ],
        "publication_authorized": False,
        "spending_authorized": False,
        "external_actions_performed": False,
        "sales_forecast": False,
        "demand_validated": False
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = output.with_name(output.name + ".tmp")
    try:
        stage.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        stage.replace(output)
    finally:
        if stage.exists():
            stage.unlink()
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_csv")
    parser.add_argument("plan_csv")
    parser.add_argument("output_json")
    parser.add_argument("--economics")
    parser.add_argument("--volume")
    args = parser.parse_args()
    report = build_dashboard(Path(args.catalog_csv), Path(args.plan_csv), Path(args.output_json),
                             Path(args.economics) if args.economics else None,
                             Path(args.volume) if args.volume else None)
    print(f"Informe consolidado: {report['catalog']['products_total']} productos, "
          f"{report['production']['ideas_total']} ideas y {len(report['blockers'])} bloqueos. "
          "Sin autorizaciones externas.")

if __name__ == "__main__":
    main()
