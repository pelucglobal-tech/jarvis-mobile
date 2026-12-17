#!/usr/bin/env python3
"""Offline scenario calculator for digital-product unit economics; never predicts sales."""
from __future__ import annotations
import argparse
import csv
import json
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from pathlib import Path

FIELDS = ["product", "price_eur", "variable_cost_eur", "platform_fee_pct",
          "fixed_fee_eur", "tax_reserve_pct", "monthly_fixed_cost_eur"]
CENT = Decimal("0.01")

def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)

def dec(row: dict, key: str) -> Decimal:
    try:
        value = Decimal(str(row[key]).strip())
    except (KeyError, InvalidOperation):
        raise ValueError(f"invalid_{key}") from None
    if not value.is_finite():
        raise ValueError(f"invalid_{key}")
    return value

def calculate(row: dict) -> dict:
    name = str(row.get("product", "")).strip()
    if not name or len(name) > 120:
        raise ValueError("invalid_product_name")
    price = dec(row, "price_eur")
    variable = dec(row, "variable_cost_eur")
    fee_pct = dec(row, "platform_fee_pct")
    fixed_fee = dec(row, "fixed_fee_eur")
    reserve_pct = dec(row, "tax_reserve_pct")
    monthly_fixed = dec(row, "monthly_fixed_cost_eur")
    if price <= 0 or variable < 0 or fixed_fee < 0 or monthly_fixed < 0:
        raise ValueError("invalid_negative_or_zero_amount")
    if not (0 <= fee_pct <= 100 and 0 <= reserve_pct <= 100):
        raise ValueError("percentage_out_of_range")
    platform_fee = price * fee_pct / 100 + fixed_fee
    contribution_before_reserve = price - variable - platform_fee
    reserve = max(Decimal("0"), contribution_before_reserve) * reserve_pct / 100
    net = contribution_before_reserve - reserve
    units = None if net <= 0 else int((monthly_fixed / net).to_integral_value(rounding="ROUND_CEILING"))
    return {
        "product": name, "price_eur": str(money(price)),
        "platform_fee_estimate_eur": str(money(platform_fee)),
        "contribution_before_reserve_eur": str(money(contribution_before_reserve)),
        "tax_reserve_estimate_eur": str(money(reserve)),
        "estimated_contribution_eur": str(money(net)),
        "monthly_fixed_cost_eur": str(money(monthly_fixed)),
        "units_to_cover_monthly_fixed_cost": units,
        "unit_economics_positive": net > 0,
        "status": "scenario_only_not_forecast",
        "publication_authorized": False, "spending_authorized": False,
        "external_actions_performed": False,
    }

def build_report(source: Path, output: Path) -> list[dict]:
    if output.exists():
        raise ValueError("output_exists_no_overwrite")
    with source.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None or any(field not in reader.fieldnames for field in FIELDS):
            raise ValueError("missing_required_columns")
        rows = [calculate(row) for row in reader]
    if not rows:
        raise ValueError("no_scenarios")
    output.parent.mkdir(parents=True, exist_ok=True)
    temp = output.with_name(output.name + ".tmp")
    try:
        temp.write_text(json.dumps({
            "mode": "illustrative_unit_economics_only",
            "scenario_count": len(rows), "scenarios": rows,
            "sales_forecast": False, "tax_advice": False,
            "publication_authorized": False, "spending_authorized": False,
            "external_actions_performed": False,
        }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        temp.replace(output)
    finally:
        if temp.exists():
            temp.unlink()
    return rows

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_csv")
    parser.add_argument("output_json")
    args = parser.parse_args()
    rows = build_report(Path(args.input_csv), Path(args.output_json))
    print(f"{len(rows)} escenarios calculados; no son previsiones de ventas ni autorizaciones.")

if __name__ == "__main__":
    main()
