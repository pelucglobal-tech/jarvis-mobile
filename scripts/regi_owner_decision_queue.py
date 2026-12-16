"""Aggregate REGI reports into a prioritized owner-review queue.

This module is intentionally advisory: it never approves, assigns, executes,
publishes, contacts, changes permissions, or spends money.
"""
from __future__ import annotations
import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

PRIORITY = {"high": 0, "medium": 1, "low": 2}
MODE_MAP = {
    "blocked_owner_decision": ("high", "owner_decision"),
    "blocked_owner_approval": ("high", "owner_approval"),
    "integration_pending": ("high", "integration_review"),
    "blocked_integration": ("high", "integration_review"),
    "manual_review": ("medium", "manual_review"),
}
COORDINATION_MAP = {
    "dependency_cycle": ("high", "Resolve dependency cycle"),
    "dependency_unknown": ("high", "Verify missing dependency"),
    "self_dependency": ("high", "Remove self-dependency"),
    "overdue": ("high", "Review overdue task"),
    "dependency_not_complete": ("medium", "Review upstream dependency"),
    "handoff_owner_role_missing": ("medium", "Define handoff owner role"),
    "possible_duplicate_active_task": ("medium", "Review possible duplicate task"),
    "department_missing_or_unknown": ("high", "Correct department reference"),
    "task_title_invalid": ("medium", "Correct task title"),
    "due_date_invalid": ("medium", "Correct task due date"),
    "estimated_hours_invalid": ("low", "Correct task estimate"),
}

def _parse_timestamp(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        return None
    return parsed.astimezone(timezone.utc)

def build_owner_decision_queue(payload: Any, now: datetime | None = None,
                               max_age_days: int = 7) -> dict[str, Any]:
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None or now.utcoffset() is None:
        return {"valid": False, "errors": ["analysis_time_must_be_timezone_aware"],
                "items": [], "external_actions": 0, "spending_eur": 0}
    if (not isinstance(max_age_days, int) or isinstance(max_age_days, bool)
            or not 1 <= max_age_days <= 90):
        return {"valid": False, "errors": ["max_age_days_invalid"],
                "items": [], "external_actions": 0, "spending_eur": 0}
    if not isinstance(payload, dict):
        return {"valid": False, "errors": ["decision_queue_input_invalid"],
                "items": [], "external_actions": 0, "spending_eur": 0}
    accepted = {"department_report", "risk_report", "coordination_report"}
    if not accepted.intersection(payload):
        return {"valid": False, "errors": ["no_supported_reports_supplied"],
                "items": [], "external_actions": 0, "spending_eur": 0}

    items: dict[str, dict[str, Any]] = {}
    source_health: list[dict[str, Any]] = []
    errors: list[str] = []
    def add(item_id: str, priority: str, category: str, title: str,
            detail: str, action: str, owner_decision: bool = False,
            source: str = "unknown") -> None:
        if item_id in items:
            existing = items[item_id]
            existing["sources"] = sorted(set(existing["sources"] + [source]))
            if PRIORITY[priority] < PRIORITY[existing["priority"]]:
                existing["priority"] = priority
            existing["owner_decision_required"] = existing["owner_decision_required"] or owner_decision
            return
        items[item_id] = {
            "id": item_id, "priority": priority, "category": category,
            "title": title, "detail": detail, "proposed_next_step": action,
            "owner_decision_required": owner_decision, "sources": [source],
            "execution_authorized": False
        }

    def check_source(name: str, report: Any) -> bool:
        if not isinstance(report, dict):
            errors.append(name + "_invalid")
            return False
        generated = _parse_timestamp(report.get("generated_at_utc"))
        if generated is None:
            source_health.append({"source": name, "status": "timestamp_missing_or_invalid"})
            add("SOURCE-" + name.upper(), "medium", "evidence_freshness",
                "Report timestamp missing or invalid: " + name,
                "The report cannot be trusted as fresh without a timezone-aware timestamp.",
                "Regenerate the report and review its source.", False, name)
        else:
            age = now.astimezone(timezone.utc) - generated
            if age < timedelta(0):
                status = "timestamp_in_future"
            elif age > timedelta(days=max_age_days):
                status = "stale"
            else:
                status = "fresh"
            source_health.append({"source": name, "status": status,
                                  "age_days": round(age.total_seconds() / 86400, 2)})
            if status != "fresh":
                add("SOURCE-" + name.upper(), "medium", "evidence_freshness",
                    "Report evidence needs refresh: " + name,
                    "Source status: " + status + ".",
                    "Regenerate and review the report before relying on its findings.", False, name)
        return True

    department_report = payload.get("department_report")
    if department_report is not None and check_source("department_report", department_report):
        rows = department_report.get("departments")
        if not isinstance(rows, list):
            errors.append("department_report_rows_invalid")
        else:
            seen: set[str] = set()
            for row in rows:
                if not isinstance(row, dict) or not isinstance(row.get("id"), str):
                    errors.append("department_report_row_invalid")
                    continue
                did = row["id"]
                if did in seen:
                    errors.append("department_report_duplicate_id")
                    continue
                seen.add(did)
                mode = row.get("automation_mode")
                mapped = MODE_MAP.get(mode) if isinstance(mode, str) else None
                if mapped:
                    priority, category = mapped
                    add("DEPT-" + did, priority, category,
                        "Department requires review: " + str(row.get("name") or did),
                        str(row.get("scope") or mode),
                        "Review the declared blocker and decide whether to keep it blocked or authorize a separately scoped next step.",
                        mode in {"blocked_owner_decision", "blocked_owner_approval"}, "department_report")

    risk_report = payload.get("risk_report")
    if risk_report is not None and check_source("risk_report", risk_report):
        rows = risk_report.get("risks")
        if not isinstance(rows, list):
            errors.append("risk_report_rows_invalid")
        else:
            seen: set[str] = set()
            for row in rows:
                if not isinstance(row, dict) or not isinstance(row.get("id"), str):
                    errors.append("risk_report_row_invalid")
                    continue
                rid = row["id"]
                if rid in seen:
                    errors.append("risk_report_duplicate_id")
                    continue
                seen.add(rid)
                severity = row.get("severity")
                if not isinstance(severity, str) or severity not in PRIORITY:
                    errors.append("risk_severity_invalid")
                    continue
                risk_item_id = "DEPT-" + rid[len("OWNER-"):] if rid.startswith("OWNER-") else "RISK-" + rid
                add(risk_item_id, severity, "risk",
                    str(row.get("title") or rid), str(row.get("detail") or ""),
                    str(row.get("required_action") or "Review risk evidence."),
                    "owner" in rid.casefold() or "approval" in rid.casefold(), "risk_report")

    coordination_report = payload.get("coordination_report")
    if coordination_report is not None and check_source("coordination_report", coordination_report):
        if coordination_report.get("valid") is not True:
            errors.append("coordination_report_not_valid")
        else:
            rows = coordination_report.get("tasks", [])
            loads = coordination_report.get("department_load", [])
            if not isinstance(rows, list) or not isinstance(loads, list):
                errors.append("coordination_report_rows_invalid")
            else:
                for row in rows:
                    if not isinstance(row, dict) or not isinstance(row.get("task_id"), str):
                        errors.append("coordination_task_invalid")
                        continue
                    signals = row.get("signals", [])
                    if not isinstance(signals, list):
                        errors.append("coordination_task_signals_invalid")
                        continue
                    for signal in sorted(set(s for s in signals if isinstance(s, str))):
                        mapped = COORDINATION_MAP.get(signal)
                        if not mapped:
                            continue
                        priority, title = mapped
                        add("TASK-" + row["task_id"] + "-" + signal, priority,
                            "task_coordination", title + ": " + row["task_id"],
                            str(row.get("title") or "") + " (" + signal + ")",
                            "Review the task and its source evidence; do not auto-edit or reassign.",
                            False, "coordination_report")
                for row in loads:
                    if not isinstance(row, dict) or not isinstance(row.get("department_id"), str):
                        errors.append("coordination_load_invalid")
                        continue
                    if row.get("capacity_overrun") is True:
                        did = row["department_id"]
                        add("CAPACITY-" + did, "high", "capacity",
                            "Declared capacity exceeded: " + did,
                            str(row.get("active_estimated_hours")) + " estimated hours against " +
                            str(row.get("declared_capacity_hours")) + " declared hours.",
                            "Review workload and capacity; any reassignment requires owner approval.",
                            True, "coordination_report")

    if errors:
        return {"valid": False, "errors": sorted(set(errors)), "items": [],
                "source_health": source_health, "external_actions": 0, "spending_eur": 0}
    ordered = sorted(items.values(), key=lambda x: (
        PRIORITY[x["priority"]], not x["owner_decision_required"], x["category"], x["id"]))
    summary = {
        "total_items": len(ordered),
        "high": sum(x["priority"] == "high" for x in ordered),
        "medium": sum(x["priority"] == "medium" for x in ordered),
        "low": sum(x["priority"] == "low" for x in ordered),
        "owner_decisions": sum(x["owner_decision_required"] for x in ordered),
        "stale_or_unverifiable_sources": sum(x["status"] != "fresh" for x in source_health)
    }
    return {
        "valid": True, "generated_at_utc": now.astimezone(timezone.utc).isoformat(),
        "summary": summary, "source_health": source_health, "items": ordered,
        "policy": "Advisory queue only. No approval, assignment, permission change, execution or external action is performed.",
        "external_actions": 0, "spending_eur": 0
    }

def main() -> int:
    parser = argparse.ArgumentParser(description="Build REGI's owner decision queue from existing reports")
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        print(json.dumps({"valid": False, "errors": ["input_unreadable"]}))
        return 2
    report = build_owner_decision_queue(payload)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if report["valid"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
