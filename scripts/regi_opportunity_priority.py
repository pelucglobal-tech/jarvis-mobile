"""Transparent opportunity scorecard for owner-reviewed online work research.

Ranks supplied evidence only. It does not assert live vacancies, apply, contact,
create accounts, or authorize any external action.
"""
from __future__ import annotations
import argparse, json, math
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

ALLOWED_AVAILABILITY = {"open", "project_dependent", "waitlist", "closed", "unknown"}
MAX_EVIDENCE_AGE_DAYS = 30

def _https(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return parsed.scheme == "https" and bool(parsed.hostname) and parsed.username is None and parsed.password is None

def score_opportunity(row: Any, today: date | None = None) -> dict[str, Any]:
    today = today or date.today()
    out = {"name": None, "score": 0, "tier": "unverified",
           "review_reasons": [], "hard_blocks": [],
           "availability_claim": "not_established",
           "application_authorized": False, "contact_authorized": False,
           "spending_eur": 0, "external_actions": 0}
    if not isinstance(row, dict):
        out["hard_blocks"] = ["record_invalid"]
        return out
    name = row.get("name")
    if isinstance(name, str) and name.strip():
        out["name"] = name.strip()[:120]
    else:
        out["hard_blocks"].append("name_missing")
    country = row.get("spain_eligibility")
    if country is False:
        out["hard_blocks"].append("not_eligible_from_spain")
    elif country is not True:
        out["review_reasons"].append("spain_eligibility_unverified")
    cost = row.get("startup_cost_eur")
    if isinstance(cost, bool) or not isinstance(cost, (int, float)) or not math.isfinite(cost) or cost < 0:
        out["hard_blocks"].append("startup_cost_invalid")
    elif cost > 0:
        out["hard_blocks"].append("nonzero_startup_cost")
    availability = row.get("availability", "unknown")
    if not isinstance(availability, str) or availability not in ALLOWED_AVAILABILITY:
        out["review_reasons"].append("availability_status_invalid")
        availability = "unknown"
    if availability == "closed":
        out["hard_blocks"].append("opportunity_marked_closed")
    elif availability in ("unknown", "waitlist"):
        out["review_reasons"].append("availability_not_confirmed_open")
    elif availability == "project_dependent":
        out["review_reasons"].append("project_allocation_not_guaranteed")
    evidence_url = row.get("evidence_url")
    if not _https(evidence_url):
        out["review_reasons"].append("evidence_url_missing_or_not_https")
    evidence_text = row.get("evidence_summary")
    if not isinstance(evidence_text, str) or not evidence_text.strip() or len(evidence_text) > 1200:
        out["review_reasons"].append("evidence_summary_missing_or_invalid")
    checked = row.get("checked_at")
    try:
        checked_date = date.fromisoformat(checked) if isinstance(checked, str) else None
    except ValueError:
        checked_date = None
    if checked_date is None:
        out["review_reasons"].append("evidence_date_invalid")
    elif checked_date > today:
        out["review_reasons"].append("evidence_date_in_future")
    elif (today - checked_date).days > MAX_EVIDENCE_AGE_DAYS:
        out["review_reasons"].append("evidence_stale")
    language = row.get("language_match")
    if language is True:
        pass
    elif language is False:
        out["hard_blocks"].append("language_requirement_not_met")
    else:
        out["review_reasons"].append("language_match_unverified")
    payment = row.get("payment_method_verified")
    if payment is not True:
        out["review_reasons"].append("payment_method_not_verified")
    pay_terms = row.get("compensation_terms_verified")
    if pay_terms is not True:
        out["review_reasons"].append("compensation_terms_not_verified")
    effort = row.get("hours_per_week")
    if isinstance(effort, bool) or not isinstance(effort, (int, float)) or not math.isfinite(effort) or effort <= 0 or effort > 168:
        out["review_reasons"].append("time_requirement_unknown_or_invalid")
    if out["hard_blocks"]:
        out["tier"] = "blocked"
        return out
    score = 0
    score += 25 if country is True else 0
    score += 15 if cost == 0 else 0
    score += 15 if availability == "open" else (8 if availability == "project_dependent" else 0)
    score += 10 if language is True else 0
    score += 10 if payment is True else 0
    score += 10 if pay_terms is True else 0
    score += 10 if _https(evidence_url) and isinstance(evidence_text, str) and evidence_text.strip() else 0
    score += 5 if checked_date is not None and 0 <= (today - checked_date).days <= MAX_EVIDENCE_AGE_DAYS else 0
    out["score"] = score
    if out["review_reasons"]:
        out["tier"] = "needs_verification"
    elif score >= 85:
        out["tier"] = "priority_review"
    elif score >= 65:
        out["tier"] = "standard_review"
    else:
        out["tier"] = "low_priority"
    return out

def rank_opportunities(payload: Any, today: date | None = None) -> dict[str, Any]:
    if not isinstance(payload, dict) or not isinstance(payload.get("opportunities"), list):
        return {"valid": False, "errors": ["opportunity_catalog_invalid"], "ranked": [],
                "external_actions": 0, "spending_eur": 0}
    ranked = [score_opportunity(item, today=today) for item in payload["opportunities"]]
    names = [item["name"].casefold() for item in ranked if item["name"]]
    errors = ["duplicate_opportunity_name"] if len(names) != len(set(names)) else []
    ranked.sort(key=lambda item: (-item["score"], item["name"] or ""))
    for index, item in enumerate(ranked, start=1):
        item["rank"] = index
    return {"valid": not errors, "errors": errors, "opportunities_reviewed": len(ranked),
            "ranked": ranked, "priority_count": sum(x["tier"] == "priority_review" for x in ranked),
            "availability_policy": "Research evidence is not proof of a live vacancy, guaranteed work, acceptance, or earnings.",
            "scoring_policy": "Transparent evidence score only; hard blockers override score; missing evidence lowers priority.",
            "external_actions": 0, "spending_eur": 0}

def main() -> int:
    parser = argparse.ArgumentParser(description="Rank owner-review opportunity evidence")
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        print(json.dumps({"valid": False, "errors": ["input_unreadable"]}))
        return 2
    report = rank_opportunities(payload)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if report["valid"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
