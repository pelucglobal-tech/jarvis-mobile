#!/usr/bin/env python3
"""Read-only validation and reconciliation for REGI's supervised financial ledger."""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

ALLOWED_TYPES = {"income", "fee", "expense", "refund"}
ALLOWED_STATUSES = {"planned", "pending", "confirmed", "rejected", "reconciled"}
SENSITIVE_KEY = re.compile(
    r"(?:token|secret|password|credential|api.?key|authorization|private.?key|"
    r"client.?secret|cookie|session.?id|access.?key|refresh.?token|auth.?header|bearer|"
    r"card.?number|bank.?account|iban|cvv|routing.?number)",
    re.IGNORECASE,
)


def contains_sensitive_key(value: Any) -> bool:
    if isinstance(value, dict):
        return any(SENSITIVE_KEY.search(str(key)) or contains_sensitive_key(item)
                   for key, item in value.items())
    if isinstance(value, list):
        return any(contains_sensitive_key(item) for item in value)
    return False


def valid_date(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        date.fromisoformat(value)
        return bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", value))
    except ValueError:
        return False


def money(value: Any) -> Decimal | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        amount = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None
    if not amount.is_finite() or amount < 0:
        return None
    return amount.quantize(Decimal("0.01"))


def audit_ledger(document: Any) -> dict[str, Any]:
    issues: list[dict[str, str]] = []
    if not isinstance(document, dict):
        return {"valid": False, "issues": [{"code": "ledger_root_invalid"}],
                "record_count": 0, "confirmed_count": 0, "totals_by_currency": {}}
    records = document.get("movements", [])
    if not isinstance(records, list):
        return {"valid": False, "issues": [{"code": "movements_list_invalid"}],
                "record_count": 0, "confirmed_count": 0, "totals_by_currency": {}}
    if contains_sensitive_key(document):
        issues.append({"code": "sensitive_field_detected"})
    seen: set[str] = set()
    totals: dict[str, dict[str, Decimal]] = defaultdict(
        lambda: {"income": Decimal("0"), "fees": Decimal("0"),
                 "expenses": Decimal("0"), "refunds": Decimal("0"), "net": Decimal("0")}
    )
    confirmed_count = 0

    for index, record in enumerate(records):
        prefix = f"movement_{index}"
        if not isinstance(record, dict):
            issues.append({"code": "movement_not_object", "record": prefix})
            continue
        movement_id = record.get("id")
        if not isinstance(movement_id, str) or not movement_id.strip():
            issues.append({"code": "movement_id_invalid", "record": prefix})
            continue
        if movement_id in seen:
            issues.append({"code": "duplicate_movement_id", "record": movement_id})
            continue
        seen.add(movement_id)

        movement_type = record.get("type")
        status = record.get("status")
        currency = record.get("currency")
        amount = money(record.get("amount"))
        if movement_type not in ALLOWED_TYPES:
            issues.append({"code": "movement_type_invalid", "record": movement_id})
            continue
        if status not in ALLOWED_STATUSES:
            issues.append({"code": "movement_status_invalid", "record": movement_id})
            continue
        if not valid_date(record.get("date")):
            issues.append({"code": "movement_date_invalid", "record": movement_id})
            continue
        if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
            issues.append({"code": "movement_currency_invalid", "record": movement_id})
            continue
        if amount is None:
            issues.append({"code": "movement_amount_invalid", "record": movement_id})
            continue
        if not isinstance(record.get("project"), str) or not record["project"].strip():
            issues.append({"code": "movement_project_missing", "record": movement_id})
            continue
        if status not in {"confirmed", "reconciled"}:
            continue

        evidence_ok = record.get("evidenceValidated") is True
        owner_approved = record.get("ownerApproved") is True
        if not evidence_ok:
            issues.append({"code": "confirmed_movement_missing_validated_evidence",
                           "record": movement_id})
            continue
        if movement_type == "expense" and not owner_approved:
            issues.append({"code": "expense_missing_owner_approval", "record": movement_id})
            continue

        bucket = totals[currency]
        if movement_type == "income":
            bucket["income"] += amount
            bucket["net"] += amount
        elif movement_type == "fee":
            bucket["fees"] += amount
            bucket["net"] -= amount
        elif movement_type == "expense":
            bucket["expenses"] += amount
            bucket["net"] -= amount
        elif movement_type == "refund":
            bucket["refunds"] += amount
            bucket["net"] -= amount
        confirmed_count += 1

    rendered = {
        currency: {key: f"{value:.2f}" for key, value in values.items()}
        for currency, values in sorted(totals.items())
    }
    return {
        "valid": not issues,
        "record_count": len(records),
        "confirmed_count": confirmed_count,
        "pending_count": sum(
            isinstance(row, dict) and row.get("status") in {"planned", "pending"}
            for row in records
        ),
        "totals_by_currency": rendered,
        "issues": issues,
        "read_only": True,
        "payments_enabled": False,
        "bank_or_paypal_connected": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ledger", type=Path, help="Path to a JSON ledger export")
    args = parser.parse_args()
    try:
        document = json.loads(args.ledger.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        print(json.dumps({"valid": False, "issues": [{"code": "ledger_read_failed"}]}))
        return 2
    result = audit_ledger(document)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["valid"] else 1


if __name__ == "__main__":
    sys.exit(main())
