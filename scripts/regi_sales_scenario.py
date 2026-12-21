#!/usr/bin/env python3
"""Compare hypothetical monthly unit scenarios; never forecasts demand or records sales."""
from __future__ import annotations
import argparse
import csv
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

FIELDS = ["product", "contribution_per_unit_eur", "monthly_fixed_cost_eur", "unit_scenarios"]
CENT = Decimal("0.01")

def amount(value: str, field: str) -> Decimal:
    try:
        result = Decimal(str(value).strip())
    except (InvalidOperation, AttributeError):
        raise ValueError(f"invalid_{field}") from None
    if not result.is_finite():
        raise ValueError(f"invalid_{field}")
    return result

def compare(row: dict) -> dict:
    name = str(row.get("product", "")).strip()
    if not name or len(name) > 120:
        raise ValueError("invalid_product_name")
    contribution = amount(row.get("contribution_per_unit_eur"), "contribution")
    fixed = amount(row.get("monthly_fixed_cost_eur"), "fixed_cost")
    if contribution < 0 or fixed < 0:
        raise ValueError("negative_amount_not_allowed")
    raw = str(row.get("unit_scenarios", "")).strip()
    if not raw:
        raise ValueError("missing_unit_scenarios")
    units = []
    for item in raw.split(";"):
        try:
            number = int(item.strip())
        except ValueError:
            raise ValueError("invalid_unit_scenario") from None
        if number < 0 or number > 1000000:
            raise ValueError("unit_scenario_out_of_range")
        if number not in units:
            units.append(number)
    if not units:
        raise ValueError("no_unit_scenarios")
    scenarios = []
    for count in sorted(units):
        total = contribution * count
        result = total - fixed
        scenarios.append({
            "hypothetical_units": count,
            "contribution_total_eur": str(total.quantize(CENT, rounding=ROUND_HALF_UP)),
            "monthly_fixed_cost_eur": str(fixed.quantize(CENT, rounding=ROUND_HALF_UP)),
            "illustrative_balance_eur": str(result.quantize(CENT, rounding=ROUND_HALF_UP)),
            "covers_fixed_costs": result >= 0,
        })
    return {
        "product": name,
        "contribution_per_unit_eur": str(contribution.quantize(CENT, rounding=ROUND_HALF_UP)),
        "scenarios": scenarios,
        "mode": "hypothetical_sensitivity_not_sales_forecast",
        "publication_authorized": False,
        "spending_authorized": False,
        "external_actions_performed": False,
    }

def build_report(source: Path, output: Path) -> dict:
    if output.exists():
        raise ValueError("output_exists_no_overwrite")
    with source.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or any(field not in reader.fieldnames for field in FIELDS):
            raise ValueError("missing_required_columns")
        rows = [compare(row) for row in reader]
    if not rows:
        raise ValueError("no_scenarios")
    report = {
        "mode": "hypothetical_sensitivity_analysis_only",
        "demand_validated": False,
        "sales_forecast": False,
        "scenario_count": sum(len(row["scenarios"]) for row in rows),
        "products": rows,
        "publication_authorized": False,
        "spending_authorized": False,
        "external_actions_performed": False,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = output.with_name(output.name + ".tmp")
    try:
        temp.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temp.replace(output)
    finally:
        if temp.exists():
            temp.unlink()
    return report

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv")
    parser.add_argument("output_json")
    args = parser.parse_args()
    report = build_report(Path(args.input_csv), Path(args.output_json))
    print(f"{report['scenario_count']} escenarios hipotéticos comparados; no son ventas reales.")

if __name__ == "__main__":
    main()
