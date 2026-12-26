"""Read-only portfolio performance review for REGI project records.

Compares supplied targets, progress, time, EUR budget and verified outcome evidence.
It produces review signals only: no project is started, paused, funded or contacted.
"""
from __future__ import annotations
import argparse
import json
import math
from datetime import date
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

def finite_number(value: Any) -> bool:
    return not isinstance(value, bool) and isinstance(value, (int, float)) and math.isfinite(value)

def valid_https(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = urlparse(value)
        return parsed.scheme == "https" and bool(parsed.hostname) and parsed.username is None and parsed.password is None
    except ValueError:
        return False

def parse_date(value: Any) -> date | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = date.fromisoformat(value)
        return parsed if parsed.isoformat() == value else None
    except ValueError:
        return None

def review_project(row: Any, today: date | None = None) -> dict[str, Any]:
    today = today or date.today()
    result = {
        "project_id": None, "name": None, "progress_pct": None,
        "time_elapsed_pct": None, "schedule_variance_pp": None,
        "budget_used_pct": None, "cost_per_actual_unit_eur": None,
        "hours_per_actual_unit": None, "status": "blocked",
        "review_signals": [], "owner_decision_required": True,
        "start_pause_funding_authorized": False
    }
    if not isinstance(row, dict):
        result["review_signals"] = ["project_record_invalid"]
        return result
    pid, name = row.get("project_id"), row.get("name")
    if isinstance(pid, str) and pid.strip() and len(pid.strip()) <= 80:
        result["project_id"] = pid.strip()
    else:
        result["review_signals"].append("project_id_missing_or_invalid")
    if isinstance(name, str) and name.strip() and len(name.strip()) <= 160:
        result["name"] = name.strip()
    else:
        result["review_signals"].append("project_name_missing_or_invalid")

    target, actual = row.get("target_units"), row.get("actual_units")
    if not finite_number(target) or target <= 0:
        result["review_signals"].append("target_units_invalid")
    if not finite_number(actual) or actual < 0:
        result["review_signals"].append("actual_units_invalid")
    if finite_number(target) and target > 0 and finite_number(actual) and actual >= 0:
        progress = actual / target * 100
        result["progress_pct"] = round(progress, 2)

    budget, spent = row.get("budget_eur"), row.get("spent_eur")
    if not finite_number(budget) or budget < 0:
        result["review_signals"].append("budget_eur_invalid")
    if not finite_number(spent) or spent < 0:
        result["review_signals"].append("spent_eur_invalid")
    if finite_number(budget) and budget >= 0 and finite_number(spent) and spent >= 0:
        result["budget_used_pct"] = round(spent / budget * 100, 2) if budget > 0 else (0 if spent == 0 else None)
        if spent > budget:
            result["review_signals"].append("budget_exceeded")
        if budget == 0 and spent > 0:
            result["review_signals"].append("zero_budget_overrun")

    hours = row.get("hours_spent")
    if not finite_number(hours) or hours < 0:
        result["review_signals"].append("hours_spent_invalid")
    if finite_number(actual) and actual > 0 and finite_number(spent) and spent >= 0:
        result["cost_per_actual_unit_eur"] = round(spent / actual, 4)
    if finite_number(actual) and actual > 0 and finite_number(hours) and hours > 0:
        result["hours_per_actual_unit"] = round(hours / actual, 4)

    start, due = parse_date(row.get("start_date")), parse_date(row.get("due_date"))
    if start is None or due is None or due <= start:
        result["review_signals"].append("project_dates_invalid")
    elif today < start:
        result["review_signals"].append("project_start_date_in_future")
    else:
        elapsed = min(1.0, max(0.0, (today - start).days / (due - start).days))
        result["time_elapsed_pct"] = round(elapsed * 100, 2)
        if result["progress_pct"] is not None:
            variance = result["progress_pct"] - result["time_elapsed_pct"]
            result["schedule_variance_pp"] = round(variance, 2)
            if variance < -15:
                result["review_signals"].append("progress_behind_schedule")
            elif variance > 20:
                result["review_signals"].append("progress_ahead_of_schedule")

    evidence_ok = row.get("outcome_verified") is True
    evidence_url = valid_https(row.get("evidence_url"))
    evidence_date = parse_date(row.get("evidence_checked_at"))
    if not evidence_ok or not evidence_url or evidence_date is None or evidence_date > today or (today - evidence_date).days > 30:
        result["review_signals"].append("outcome_evidence_missing_invalid_or_stale")

    blockers = {"project_id_missing_or_invalid", "project_name_missing_or_invalid",
                "target_units_invalid", "actual_units_invalid", "budget_eur_invalid",
                "spent_eur_invalid", "hours_spent_invalid", "project_dates_invalid",
                "project_start_date_in_future"}
    if blockers.intersection(result["review_signals"]):
        result["status"] = "blocked"
    elif "budget_exceeded" in result["review_signals"]:
        result["status"] = "over_budget"
    elif "outcome_evidence_missing_invalid_or_stale" in result["review_signals"]:
        result["status"] = "needs_evidence"
    elif "progress_behind_schedule" in result["review_signals"]:
        result["status"] = "behind_schedule"
    elif "progress_ahead_of_schedule" in result["review_signals"]:
        result["status"] = "ahead_of_schedule"
    else:
        result["status"] = "on_track"
    return result

def review_portfolio(payload: Any, today: date | None = None) -> dict[str, Any]:
    if not isinstance(payload, dict) or not isinstance(payload.get("projects"), list):
        return {"valid": False, "errors": ["project_portfolio_invalid"], "projects": [],
                "external_actions": 0, "spending_eur": 0}
    reviewed = [review_project(item, today=today) for item in payload["projects"]]
    ids = [x["project_id"].casefold() for x in reviewed if x["project_id"]]
    errors = ["duplicate_project_id"] if len(ids) != len(set(ids)) else []
    priority = {"blocked": 0, "over_budget": 1, "needs_evidence": 2, "behind_schedule": 3,
                "on_track": 4, "ahead_of_schedule": 5}
    reviewed.sort(key=lambda x: (priority.get(x["status"], 0),
                                 x["schedule_variance_pp"] if x["schedule_variance_pp"] is not None else -10000,
                                 x["project_id"] or ""))
    counts = {key: sum(x["status"] == key for x in reviewed)
              for key in ("blocked", "over_budget", "needs_evidence", "behind_schedule", "on_track", "ahead_of_schedule")}
    return {
        "valid": not errors, "errors": errors, "projects_reviewed": len(reviewed),
        "status_counts": counts, "projects": reviewed,
        "interpretation": "Signals are based only on supplied records; missing or stale evidence is not treated as success.",
        "decision_policy": "Review suggestions only. Owner retains all decisions about starting, pausing, funding, staffing or changing scope.",
        "external_actions": 0, "spending_eur": 0, "accounts_accessed": False
    }

def main() -> int:
    parser = argparse.ArgumentParser(description="Review supplied REGI project performance records")
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        print(json.dumps({"valid": False, "errors": ["input_unreadable"]}))
        return 2
    report = review_portfolio(payload)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if report["valid"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
