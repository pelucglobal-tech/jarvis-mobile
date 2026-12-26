"""Zero-budget adoption gate for tool research; analysis only, never subscribes."""
from __future__ import annotations
import argparse, json, re
from datetime import date
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

STATUSES = {"free", "paid", "trial", "unknown"}
MAX_EVIDENCE_AGE_DAYS = 30

def _valid_https_url(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return parsed.scheme == "https" and bool(parsed.hostname) and parsed.username is None and parsed.password is None

def _cost(value: Any) -> Decimal | None:
    if isinstance(value, bool) or value is None:
        return None
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return None
    return result if result.is_finite() and result >= 0 else None

def evaluate_tool(record: Any, today: date | None = None) -> dict[str, Any]:
    today = today or date.today()
    result = {"tool": None, "decision": "manual_review_required", "reasons": [],
              "eligible_for_owner_review": False, "adoption_authorized": False,
              "purchase_authorized": False, "external_actions": 0, "spending_eur": 0}
    if not isinstance(record, dict):
        result["reasons"] = ["record_invalid"]
        return result
    name = record.get("name")
    result["tool"] = name.strip()[:100] if isinstance(name, str) and name.strip() else None
    if not result["tool"]:
        result["reasons"].append("tool_name_missing")
    status = record.get("pricing_status")
    if status not in STATUSES:
        result["reasons"].append("pricing_status_invalid")
    card = record.get("payment_card_required")
    if card is not None and not isinstance(card, bool):
        result["reasons"].append("payment_card_requirement_invalid")
    trial_only = record.get("trial_only")
    if not isinstance(trial_only, bool):
        result["reasons"].append("trial_status_invalid")
    cost = _cost(record.get("recurring_cost"))
    if cost is None:
        result["reasons"].append("recurring_cost_invalid")
    source = record.get("source_url")
    if not _valid_https_url(source):
        result["reasons"].append("pricing_source_invalid")
    evidence = record.get("evidence")
    if not isinstance(evidence, str) or not evidence.strip() or len(evidence) > 1000:
        result["reasons"].append("pricing_evidence_missing_or_invalid")
    checked = record.get("checked_at")
    try:
        checked_date = date.fromisoformat(checked) if isinstance(checked, str) else None
    except ValueError:
        checked_date = None
    if checked_date is None:
        result["reasons"].append("evidence_date_invalid")
    elif checked_date > today:
        result["reasons"].append("evidence_date_in_future")
    elif (today - checked_date).days > MAX_EVIDENCE_AGE_DAYS:
        result["reasons"].append("pricing_evidence_stale")
    if result["reasons"]:
        return result
    if status == "paid" or cost > 0:
        result["decision"] = "blocked_paid_tool"
        result["reasons"] = ["nonzero_cost_or_paid_plan"]
    elif card is True:
        result["decision"] = "blocked_card_required"
        result["reasons"] = ["payment_card_required_even_if_plan_is_free"]
    elif status == "trial" or trial_only:
        result["decision"] = "blocked_trial_only"
        result["reasons"] = ["trial_is_not_a_confirmed_permanent_free_tier"]
    elif status != "free" or card is not False:
        result["decision"] = "manual_review_required"
        result["reasons"] = ["free_tier_or_no_card_requirement_not_confirmed"]
    else:
        result["decision"] = "eligible_for_owner_review"
        result["eligible_for_owner_review"] = True
        result["reasons"] = ["current_evidence_indicates_free_tier_without_card; owner_must_review_limits_and_terms"]
    return result

def evaluate_catalog(payload: Any, today: date | None = None) -> dict[str, Any]:
    if not isinstance(payload, dict) or not isinstance(payload.get("tools"), list):
        return {"valid": False, "errors": ["tool_catalog_invalid"], "results": [],
                "adoption_authorized": False, "purchase_authorized": False, "spending_eur": 0}
    results = [evaluate_tool(row, today=today) for row in payload["tools"]]
    names = [row.get("tool") for row in results if row.get("tool")]
    duplicates = len(names) != len(set(names))
    errors = ["duplicate_tool_name"] if duplicates else []
    return {"valid": not errors, "errors": errors, "tools_checked": len(results),
            "owner_review_candidates": sum(row["eligible_for_owner_review"] for row in results),
            "blocked_or_unverified": sum(not row["eligible_for_owner_review"] for row in results),
            "results": results, "adoption_authorized": False, "purchase_authorized": False,
            "external_actions": 0, "spending_eur": 0,
            "policy": "Candidate status is not approval. Owner must review terms, limits, privacy, and suitability before any adoption."}

def main() -> int:
    parser = argparse.ArgumentParser(description="Evaluate zero-budget tool evidence")
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        print(json.dumps({"valid": False, "errors": ["input_unreadable"]}))
        return 2
    report = evaluate_catalog(payload)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if report["valid"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
