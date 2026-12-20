#!/usr/bin/env python3
"""Three bounded REGI specialist workers; deterministic, internal-only, no LLM."""
from __future__ import annotations

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from threading import Lock
from typing import Callable

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output"
AGENT_ROOT = OUT / "regi-agents"

AGENTS = {
    "source_scout": {
        "name": "Explorador de fuentes",
        "role": "Resume evidencias de fuentes públicas ya recopiladas.",
        "capabilities": ["read_allowlisted_research_report", "flag_unavailable_sources"],
    },
    "aula_editor": {
        "name": "Revisor de Aula Digital",
        "role": "Prioriza borradores por secciones estructurales pendientes.",
        "capabilities": ["read_internal_content_report", "prioritize_incomplete_drafts"],
    },
    "governance_guardian": {
        "name": "Guardián de gobernanza",
        "role": "Audita departamentos, evidencias y permisos por defecto.",
        "capabilities": ["read_department_catalogue", "audit_permissions", "audit_repository_evidence"],
    },
}

def now() -> str:
    return datetime.now(timezone.utc).isoformat()

def read_json(path: Path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)

def source_scout(root: Path, out_dir: Path) -> dict:
    records = read_json(root / "output/safe-source-research.json")
    if not isinstance(records, list) or not records:
        raise ValueError("source_research_report_missing_or_invalid")
    if any(not isinstance(row, dict) or not isinstance(row.get("fetch_ok"), bool) for row in records):
        raise ValueError("source_research_record_invalid")
    available = [row for row in records if row["fetch_ok"]]
    unavailable = [str(row.get("title", "Fuente sin título")) for row in records if not row["fetch_ok"]]
    return {
        "sources_checked": len(records),
        "sources_available": len(available),
        "sources_unavailable": unavailable,
        "evidence_only": True,
        "eligibility_confirmed": False,
        "payments_confirmed": False,
        "accounts_created": 0,
        "applications_sent": 0,
    }

def aula_editor(root: Path, out_dir: Path) -> dict:
    report = read_json(root / "output/regi-background-worker.json")
    tasks = report.get("content_tasks") if isinstance(report, dict) else None
    if not isinstance(tasks, list):
        raise ValueError("content_review_report_missing_or_invalid")
    incomplete = []
    for task in tasks:
        if not isinstance(task, dict) or not isinstance(task.get("id"), str):
            raise ValueError("content_task_record_invalid")
        review = task.get("structural_content_review", {})
        if not isinstance(review, dict):
            raise ValueError("content_task_review_invalid")
        if review.get("passed") is not True:
            checks = review.get("checks", {})
            missing = sorted(key for key, passed in checks.items() if passed is not True)
            incomplete.append({"task_id": task["id"], "missing_sections": missing})
    return {
        "drafts_reviewed": len(tasks),
        "structurally_complete": len(tasks) - len(incomplete),
        "drafts_needing_work": incomplete,
        "videos_rendered": 0,
        "videos_published": 0,
        "editorial_release_approved": False,
    }

def governance_guardian(root: Path, out_dir: Path) -> dict:
    catalog_path = root / "preview/v0835/regi-org-catalog-v1.json"
    registry_path = root / "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json"
    catalog = read_json(catalog_path)
    permissions = catalog.get("rules", {}).get("defaultPermissions", {})
    expected = {
        "readTasks", "editTasks", "useAI", "externalContact", "publish",
        "spend", "hire", "commit", "shareExternally",
    }
    if set(permissions) != expected or any(value is not False for value in permissions.values()):
        raise ValueError("default_permissions_not_locked")
    from regi_department_dispatcher import build_report as department_audit
    from regi_registry_evidence_audit import build_report as evidence_audit
    department_report = department_audit(
        catalog_path=catalog_path, registry_path=registry_path,
        out_dir=out_dir / "governance-audit",
    )
    evidence_report = evidence_audit(root=root, out_dir=out_dir / "governance-audit")
    profiles = catalog.get("agents", []) + catalog.get("existingAgentProfiles", [])
    inactive = sum(row.get("status") == "registered_not_active" for row in profiles)
    return {
        "departments_checked": department_report["departments_checked"],
        "agent_profiles_registered": len(profiles),
        "agent_profiles_still_inactive": inactive,
        "evidence_counts": evidence_report["counts"],
        "default_permissions_locked": True,
        "external_permissions": False,
        "spending_permissions": False,
    }

HANDLERS: dict[str, Callable[[Path, Path], dict]] = {
    "source_scout": source_scout,
    "aula_editor": aula_editor,
    "governance_guardian": governance_guardian,
}

def run_agents(root: Path = ROOT, out_dir: Path = AGENT_ROOT) -> dict:
    root = Path(root).resolve()
    out_dir = Path(out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    journal_path = out_dir / "execution-journal.jsonl"
    lock = Lock()

    def append(event: dict) -> None:
        with lock:
            with journal_path.open("a", encoding="utf-8") as handle:
                handle.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")
                handle.flush()

    def run_one(agent_id: str) -> dict:
        profile = AGENTS[agent_id]
        started = now()
        append({"agent_id": agent_id, "status": "started", "started_at_utc": started})
        try:
            result = HANDLERS[agent_id](root, out_dir)
            event = {
                "agent_id": agent_id, "name": profile["name"], "role": profile["role"],
                "status": "completed", "started_at_utc": started, "finished_at_utc": now(),
                "capabilities_used": profile["capabilities"], "result": result,
                "ai_calls": 0, "external_actions": 0, "spending_eur": 0,
            }
        except Exception as exc:
            event = {
                "agent_id": agent_id, "name": profile["name"], "role": profile["role"],
                "status": "failed", "started_at_utc": started, "finished_at_utc": now(),
                "error_type": type(exc).__name__, "ai_calls": 0,
                "external_actions": 0, "spending_eur": 0,
            }
        (out_dir / (agent_id + ".json")).write_text(
            json.dumps(event, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        append(event)
        return event

    # These are specialist software workers, not LLM agents. Their scopes are read-only.
    with ThreadPoolExecutor(max_workers=3, thread_name_prefix="regi-agent") as pool:
        events = list(pool.map(run_one, AGENTS.keys()))

    summary = {
        "orchestrator": "REGI_SPECIALIST_INTERNAL_WORKERS",
        "generated_at_utc": now(),
        "execution_mode": "deterministic_internal_only",
        "agents_total": len(events),
        "agents_completed": sum(row["status"] == "completed" for row in events),
        "agents_failed": sum(row["status"] == "failed" for row in events),
        "ai_calls": 0,
        "external_actions": 0,
        "spending_eur": 0,
        "agents": events,
    }
    (out_dir / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    if summary["agents_failed"]:
        raise RuntimeError("specialist_agent_execution_failed")
    return summary

if __name__ == "__main__":
    try:
        report = run_agents()
        print(f"REGI specialist workers: {report['agents_completed']}/{report['agents_total']} completed")
    except (OSError, ValueError, RuntimeError, KeyError) as exc:
        print(f"REGI specialist workers blocked safely: {exc}", file=sys.stderr)
        raise SystemExit(1)
