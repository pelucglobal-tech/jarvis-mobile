"""Evidence-based, currency-separated economics for online task opportunities.

Only verified completed-work records enter realized totals. Estimates are kept
separate and never presented as income. No accounts, applications, or payments.
"""
from __future__ import annotations
import argparse
import json
import re
from collections import defaultdict
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

CURRENCY = re.compile(r"^[A-Z]{3}$")

def amount(value: Any) -> Decimal:
    if isinstance(value, bool) or value is None:
        raise ValueError("amount_invalid")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValueError("amount_invalid") from None
    if not result.is_finite() or result < 0:
        raise ValueError("amount_invalid")
    return result

def analyze_records(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict) or not isinstance(payload.get("records"), list):
        return {"valid": False, "errors": ["records_invalid"], "realized": [], "estimates_excluded": 0}
    totals: dict[tuple[str, str], dict[str, Decimal]] = defaultdict(
        lambda: {"gross": Decimal("0"), "fees": Decimal("0"), "costs": Decimal("0"), "hours": Decimal("0"), "count": Decimal("0")}
    )
    errors: list[str] = []
    estimates_excluded = 0
    unverified_excluded = 0
    for index, row in enumerate(payload["records"]):
        prefix = f"record_{index}"
        if not isinstance(row, dict):
            errors.append(prefix + ":record_invalid")
            continue
        if row.get("status") == "estimate":
            estimates_excluded += 1
            continue
        if row.get("status") != "completed":
            errors.append(prefix + ":status_invalid")
            continue
        evidence = row.get("evidence")
        if not isinstance(evidence, dict) or evidence.get("verified") is not True or not isinstance(evidence.get("reference"), str) or not evidence["reference"].strip():
            unverified_excluded += 1
            continue
        platform = row.get("platform")
        currency = row.get("currency")
        if not isinstance(platform, str) or not platform.strip() or len(platform) > 100:
            errors.append(prefix + ":platform_invalid"); continue
        if not isinstance(currency, str) or not CURRENCY.fullmatch(currency):
            errors.append(prefix + ":currency_invalid"); continue
        try:
            gross, fees, costs, hours = (amount(row.get(key)) for key in ("gross_received", "fees", "costs", "hours"))
            if hours <= 0:
                raise ValueError("hours_invalid")
        except ValueError as exc:
            errors.append(prefix + ":" + str(exc)); continue
        bucket = totals[(platform.strip(), currency)]
        bucket["gross"] += gross
        bucket["fees"] += fees
        bucket["costs"] += costs
        bucket["hours"] += hours
        bucket["count"] += 1
    realized = []
    for (platform, currency), values in sorted(totals.items()):
        net = values["gross"] - values["fees"] - values["costs"]
        realized.append({
            "platform": platform, "currency": currency,
            "verified_records": int(values["count"]),
            "gross_received": str(values["gross"]),
            "fees": str(values["fees"]), "costs": str(values["costs"]),
            "net_received": str(net), "hours": str(values["hours"]),
            "net_per_hour": str((net / values["hours"]).quantize(Decimal("0.01"))),
            "basis": "verified_completed_records_only",
        })
    return {
        "valid": not errors, "errors": errors, "realized": realized,
        "estimates_excluded": estimates_excluded,
        "unverified_excluded": unverified_excluded,
        "currency_policy": "Never aggregate or compare totals across currencies without an explicit exchange-rate source and timestamp.",
        "income_claim_policy": "Only completed records with verified evidence are included; this report does not predict earnings or confirm future availability.",
        "external_actions": 0, "spending_eur": 0,
    }

def main() -> int:
    parser = argparse.ArgumentParser(description="Analyze verified task income records")
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        print(json.dumps({"valid": False, "errors": ["input_unreadable"]}))
        return 2
    report = analyze_records(payload)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if report["valid"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
