#!/usr/bin/env python3
"""Estimate digital-product net proceeds from user-supplied assumptions.

This is a planning calculator, not accounting, tax, legal or platform-fee advice.
It performs no network, payment or publishing actions.
"""
from __future__ import annotations

import argparse
import json
import sys
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP


CENT = Decimal("0.01")
ZERO = Decimal("0")


def money(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def parse_decimal(name: str, raw: str, *, minimum: Decimal = ZERO, maximum: Decimal | None = None) -> Decimal:
    try:
        value = Decimal(raw)
    except (InvalidOperation, TypeError):
        raise ValueError(f"{name}_must_be_numeric") from None
    if not value.is_finite() or value < minimum or (maximum is not None and value > maximum):
        raise ValueError(f"{name}_out_of_range")
    return value


def estimate(
    price_eur: Decimal,
    units: int,
    platform_percent: Decimal,
    fixed_fee_per_sale_eur: Decimal,
    refunds_eur: Decimal,
    reserve_percent: Decimal,
    fixed_setup_cost_eur: Decimal = ZERO,
) -> dict:
    if isinstance(units, bool) or not isinstance(units, int) or units < 0:
        raise ValueError("units_must_be_nonnegative_integer")
    for name, value in (
        ("price_eur", price_eur),
        ("fixed_fee_per_sale_eur", fixed_fee_per_sale_eur),
        ("refunds_eur", refunds_eur),
        ("fixed_setup_cost_eur", fixed_setup_cost_eur),
    ):
        if not value.is_finite() or value < ZERO:
            raise ValueError(f"{name}_out_of_range")
    for name, value in (("platform_percent", platform_percent), ("reserve_percent", reserve_percent)):
        if not value.is_finite() or value < ZERO or value > Decimal("100"):
            raise ValueError(f"{name}_out_of_range")

    gross = money(price_eur * units)
    if refunds_eur > gross:
        raise ValueError("refunds_exceed_gross_revenue")
    platform_fee = money(gross * platform_percent / Decimal("100"))
    fixed_fees = money(fixed_fee_per_sale_eur * units)
    after_fees_and_refunds = max(ZERO, gross - platform_fee - fixed_fees - refunds_eur)
    reserve = money(after_fees_and_refunds * reserve_percent / Decimal("100"))
    net_before_setup = money(after_fees_and_refunds - reserve)
    net_after_setup = money(net_before_setup - fixed_setup_cost_eur)
    net_per_unit = money(net_before_setup / units) if units else ZERO

    return {
        "currency": "EUR",
        "inputs": {
            "unit_price_eur": str(money(price_eur)),
            "units": units,
            "platform_percent_assumed": str(platform_percent),
            "fixed_fee_per_sale_eur_assumed": str(money(fixed_fee_per_sale_eur)),
            "refunds_eur_assumed": str(money(refunds_eur)),
            "reserve_percent_assumed": str(reserve_percent),
            "fixed_setup_cost_eur_assumed": str(money(fixed_setup_cost_eur)),
        },
        "gross_revenue_eur": str(gross),
        "platform_percentage_fee_eur": str(platform_fee),
        "fixed_transaction_fees_eur": str(fixed_fees),
        "refunds_eur": str(money(refunds_eur)),
        "hypothetical_reserve_eur": str(reserve),
        "net_before_setup_cost_eur": str(net_before_setup),
        "fixed_setup_cost_eur": str(money(fixed_setup_cost_eur)),
        "net_after_setup_cost_eur": str(net_after_setup),
        "net_per_unit_before_setup_eur": str(net_per_unit),
        "assumptions_only": True,
        "tax_due_calculated": False,
        "platform_fees_verified": False,
        "sales_verified": False,
        "external_actions": 0,
        "spending_authorized": False,
        "notice": "Planning estimate only. Reserve is a user-defined scenario, not a tax calculation. Verify actual platform fees, refunds, VAT/tax and legal obligations independently.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--price-eur", required=True)
    parser.add_argument("--units", required=True, type=int)
    parser.add_argument("--platform-percent", default="0")
    parser.add_argument("--fixed-fee-per-sale-eur", default="0")
    parser.add_argument("--refunds-eur", default="0")
    parser.add_argument("--reserve-percent", default="0")
    parser.add_argument("--fixed-setup-cost-eur", default="0")
    args = parser.parse_args()
    try:
        report = estimate(
            parse_decimal("price_eur", args.price_eur),
            args.units,
            parse_decimal("platform_percent", args.platform_percent, maximum=Decimal("100")),
            parse_decimal("fixed_fee_per_sale_eur", args.fixed_fee_per_sale_eur),
            parse_decimal("refunds_eur", args.refunds_eur),
            parse_decimal("reserve_percent", args.reserve_percent, maximum=Decimal("100")),
            parse_decimal("fixed_setup_cost_eur", args.fixed_setup_cost_eur),
        )
    except (ValueError, ArithmeticError) as exc:
        print(f"REGI_REVENUE_ESTIMATE_ERROR: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
