#!/usr/bin/env python3
"""Bounded internal executor for REGI. No arbitrary commands or external actions."""
from __future__ import annotations

import json
import os
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable
from concurrent.futures import ThreadPoolExecutor
from threading import Lock

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
JOURNAL = OUT / "regi-internal-execution-journal.jsonl"

# Fixed operations only. No shell, user-supplied code, URLs, credentials, or payloads.
def audit_departments() -> dict:
    from regi_department_dispatcher import build_report
    report = build_report(out_dir=OUT)
    return {"departments_checked": report["departments_checked"],
            "agent_profiles_checked": report["agent_profiles_checked"]}

def review_content_queue() -> dict:
    from regi_background_worker import build_report
    report = build_report(out_dir=OUT, root_dir=ROOT)
    return {"batches_checked": report["summary"]["batches_checked"],
            "shorts_checked": report["summary"]["shorts_checked"],
            "scripts_structurally_complete": report["summary"]["scripts_structurally_complete"]}

def audit_project_status() -> dict:
    from regi_project_status_digest import project_status
    report = project_status(root=ROOT, out_dir=OUT)
    return {"departments_registered": report["departments_registered"],
            "content_batches_present": report["content_batches_present"],
            "shorts_in_registered_batches": report["shorts_in_registered_batches"]}

def audit_risks_and_blockers() -> dict:
    from regi_project_status_digest import risk_audit
    report = risk_audit(root=ROOT, out_dir=OUT)
    return {"risks_total": len(report["risks"]), "high": report["counts"]["high"],
            "medium": report["counts"]["medium"]}

def audit_registry_evidence() -> dict:
    from regi_registry_evidence_audit import build_report
    report = build_report(root=ROOT, out_dir=OUT)
    return {"departments_checked": report["departments_checked"],
            "evidence_present": report["counts"]["evidence_present"],
            "declared_not_verified": report["counts"]["declared_not_verified"],
            "evidence_missing": report["counts"]["evidence_missing"],
            "trigger_not_verified": report["counts"]["trigger_not_verified"]}

def audit_skill_registry() -> dict:
    from regi_skill_primitives import spec_project, plan_work, test_change
    skills = {"spec_project": spec_project, "plan_work": plan_work, "test_change": test_change}
    # Exercise the planner on a fixed, read-only internal QA sequence.
    # This validates dependencies only; the returned plan is never executed here.
    validated_plan = plan_work([
        {"id": "department_catalog_review", "title": "Review the 42-department catalogue"},
        {"id": "project_status_review", "title": "Review project status"},
        {"id": "risk_review", "title": "Review risks and blockers",
         "depends_on": ["project_status_review"]},
        {"id": "owner_summary", "title": "Prepare owner summary",
         "depends_on": ["department_catalog_review", "risk_review"]},
    ])
    return {"skills_registered": sorted(skills),
            "skills_callable": sum(callable(skill) for skill in skills.values()),
            "planner_status": validated_plan["status"],
            "validated_plan_order": [task["id"] for task in validated_plan["tasks"]],
            "plan_execution_authorized": validated_plan["execution_authorized"],
            "execution_authorized": False, "external_actions": 0, "spending_eur": 0}

def audit_department_review_plan() -> dict:
    from regi_department_dispatcher import build_report
    from regi_skill_primitives import plan_work
    # The dispatcher validates the real 42-department catalogue and permission registry.
    # Keep this secondary validation report isolated: department_audit runs in
    # parallel and writes the canonical daily report into OUT. Sharing that
    # destination here would race on the same JSON/Markdown files.
    with tempfile.TemporaryDirectory(prefix="regi-department-plan-audit-") as audit_dir:
        audit = build_report(out_dir=Path(audit_dir))
    catalog_path = ROOT / "preview/v0835/regi-org-catalog-v1.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    departments = catalog["departments"]
    priority_ids = ["D12", "D13", "D14"]  # Owner's initial focus: automated channels, online work, R&D.
    ordered_rows = sorted(departments, key=lambda row: (
        0 if row["id"] in priority_ids else 1,
        priority_ids.index(row["id"]) if row["id"] in priority_ids else row["id"]
    ))
    plan = plan_work([
        {"id": row["id"], "title": "Revisar registro, alcance y permisos: " + row["name"]}
        for row in ordered_rows
    ])
    return {
        "departments_in_catalogue": audit["departments_checked"],
        "departments_in_review_plan": len(plan["tasks"]),
        "priority_departments_first": [task["id"] for task in plan["tasks"][:3]],
        "planner_status": plan["status"],
        "plan_execution_authorized": plan["execution_authorized"],
        "external_actions": 0,
        "spending_eur": 0,
    }


HANDLERS: dict[str, Callable[[], dict]] = {
    "department_audit": audit_departments,
    "content_queue_review": review_content_queue,
    "registry_evidence_audit": audit_registry_evidence,
    "project_status_digest": audit_project_status,
    "risk_and_blocker_audit": audit_risks_and_blockers,
    "skill_registry_audit": audit_skill_registry,
    "department_review_plan": audit_department_review_plan,
}
PLAN = (
    {"task_id": "REGI-INT-001", "operation": "department_audit"},
    {"task_id": "REGI-INT-002", "operation": "content_queue_review"},
    {"task_id": "REGI-INT-003", "operation": "registry_evidence_audit"},
    {"task_id": "REGI-INT-004", "operation": "project_status_digest"},
    {"task_id": "REGI-INT-005", "operation": "risk_and_blocker_audit"},
    {"task_id": "REGI-INT-006", "operation": "skill_registry_audit"},
    {"task_id": "REGI-INT-007", "operation": "department_review_plan"},
)

def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()

def execute(plan=PLAN, journal_path: Path = JOURNAL, run_id: str | None = None) -> dict:
    if not isinstance(plan, (tuple, list)) or not plan or len(plan) > len(HANDLERS):
        raise ValueError("execution_plan_invalid")
    seen: set[str] = set()
    seen_operations: set[str] = set()
    normalized = []
    for item in plan:
        if not isinstance(item, dict) or set(item) != {"task_id", "operation"}:
            raise ValueError("execution_task_schema_invalid")
        task_id, operation = item["task_id"], item["operation"]
        if not isinstance(task_id, str) or not task_id or len(task_id) > 80 or task_id in seen:
            raise ValueError("execution_task_id_invalid_or_duplicate")
        if not isinstance(operation, str) or not operation:
            raise ValueError("execution_operation_invalid")
        if operation not in HANDLERS:
            raise ValueError("execution_operation_not_allowlisted")
        if operation in seen_operations:
            raise ValueError("execution_operation_duplicate")
        seen.add(task_id)
        seen_operations.add(operation)
        normalized.append((task_id, operation))

    # Validate run identity before creating output directories or journal files.
    identity = os.environ.get("GITHUB_RUN_ID", "local") if run_id is None else run_id
    if not isinstance(identity, str) or not identity or len(identity) > 100:
        raise ValueError("execution_run_id_invalid")
    OUT.mkdir(parents=True, exist_ok=True)
    journal_path.parent.mkdir(parents=True, exist_ok=True)
    journal_lock = Lock()

    def append_event(event: dict) -> None:
        # Serialize writes from concurrent workers and flush each checkpoint immediately.
        with journal_lock:
            with journal_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")
                handle.flush()
                os.fsync(handle.fileno())

    def run_one(task_id: str, operation: str) -> dict:
        started = utc_now()
        append_event({"run_id": identity, "task_id": task_id, "operation": operation,
                      "status": "started", "started_at_utc": started})
        try:
            result = HANDLERS[operation]()
            event = {"run_id": identity, "task_id": task_id, "operation": operation,
                     "status": "completed", "started_at_utc": started,
                     "finished_at_utc": utc_now(), "result": result}
            append_event(event)
            return event
        except Exception as exc:  # Fail closed; do not retry automatically.
            event = {"run_id": identity, "task_id": task_id, "operation": operation,
                     "status": "failed", "started_at_utc": started,
                     "finished_at_utc": utc_now(), "error_type": type(exc).__name__}
            append_event(event)
            return event

    # At most three fixed read/check/report jobs run concurrently; output paths are separate.
    with ThreadPoolExecutor(max_workers=min(3, len(normalized)), thread_name_prefix="regi-internal") as pool:
        futures = [pool.submit(run_one, task_id, operation) for task_id, operation in normalized]
        events = [future.result() for future in futures]

    # Start/completion checkpoints were appended and fsynced by each worker.
    summary = {"worker": "REGI_BOUNDED_INTERNAL_EXECUTOR", "run_id": identity,
               "tasks_total": len(events),
               "tasks_completed": sum(e["status"] == "completed" for e in events),
               "tasks_failed": sum(e["status"] == "failed" for e in events),
               "external_actions": 0, "ai_calls": 0, "spending_eur": 0,
               "events": events}
    (OUT / "regi-internal-execution-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if summary["tasks_failed"]:
        raise RuntimeError("internal_execution_task_failed")
    return summary

if __name__ == "__main__":
    try:
        result = execute()
        print(f"REGI bounded executor: {result['tasks_completed']}/{result['tasks_total']} internal tasks completed")
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"REGI executor blocked safely: {exc}", file=sys.stderr)
        raise SystemExit(1)
