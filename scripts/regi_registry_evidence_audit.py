#!/usr/bin/env python3
"""Read-only evidence audit for REGI's 42-department automation registry.

This checks whether declared scheduled/existing handlers have concrete files and
workflow triggers in the repository. Presence is not proof of runtime success.
It never calls APIs, activates agents, changes permissions, or performs external actions.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "preview/v0835/regi-org-catalog-v1.json"
REGISTRY = ROOT / "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json"
OUT = ROOT / "output"

# Evidence is deliberately explicit. Do not infer implementation from handler names.
EVIDENCE = {
    "department_health_report": {
        "files": ["scripts/regi_department_dispatcher.py", ".github/workflows/regi-42-department-dispatcher.yml"],
        "trigger": "schedule",
    },
    "project_status_digest": {
        "files": ["scripts/regi_project_status_digest.py", ".github/workflows/regi-42-department-dispatcher.yml"],
        "trigger": "schedule",
    },
    "risk_and_blocker_audit": {
        "files": ["scripts/regi_project_status_digest.py", ".github/workflows/regi-42-department-dispatcher.yml"],
        "trigger": "schedule",
    },
    "workflow_registry_audit": {
        "files": ["scripts/regi_registry_evidence_audit.py", ".github/workflows/regi-safe-public-source-research.yml"],
        "trigger": "schedule",
    },
    "governance_and_evidence_audit": {
        "files": [
            "scripts/regi_department_dispatcher.py",
            "scripts/regi_registry_evidence_audit.py",
            ".github/workflows/regi-42-department-dispatcher.yml",
            ".github/workflows/regi-safe-public-source-research.yml",
        ],
        "trigger": "schedule",
    },
    "agent_roster_policy_audit": {
        "files": ["scripts/regi_department_dispatcher.py", ".github/workflows/regi-42-department-dispatcher.yml"],
        "trigger": "schedule",
    },
    "documentation_integrity_check": {
        "files": ["scripts/regi_department_dispatcher.py", ".github/workflows/regi-42-department-dispatcher.yml"],
        "trigger": "schedule",
    },
    "aula_shorts_render": {
        "files": ["scripts/render_regi_shorts.py", ".github/workflows/regi-render-aula-shorts.yml"],
        "trigger": "schedule",
    },
    "safe_public_source_research": {
        "files": ["scripts/regi_safe_source_research.py", ".github/workflows/regi-safe-public-source-research.yml"],
        "trigger": "schedule",
    },
    "job_engine_qa": {
        "files": [".github/workflows/regi-job-engine-qa.yml", "scripts/test_regi_internal_executor.py"],
        "trigger": "push_or_dispatch",
    },
    "script_preparation": {
        "files": ["scripts/regi_background_worker.py", "video-production/aula-digital/SHORTS_BATCH_2026-12-13.json"],
        "trigger": "schedule",
    },
    "visual_asset_render": {
        "files": ["scripts/regi_aula_visual_pilot.py", ".github/workflows/regi-aula-visual-pilot.yml"],
        "trigger": "dispatch",
    },
    "spanish_synthetic_voice": {
        "files": ["scripts/regi_espeak_tts.py", ".github/workflows/regi-render-aula-shorts.yml"],
        "trigger": "schedule",
    },
    "ffmpeg_video_render": {
        "files": ["scripts/render_regi_shorts.py", ".github/workflows/regi-render-aula-shorts.yml"],
        "trigger": "schedule",
    },
    "subtitle_and_render_qa": {
        "files": ["scripts/qa_regi_shorts.py", ".github/workflows/regi-render-aula-shorts.yml"],
        "trigger": "schedule",
    },
    "security_static_tests": {
        "files": ["scripts/test_regi_safe_source_research.py", ".github/workflows/regi-safe-public-source-research.yml"],
        "trigger": "schedule",
    },
    "quality_test_suite": {
        "files": [".github/workflows/regi-task-queue-tests.yml", ".github/workflows/regi-job-engine-qa.yml"],
        "trigger": "push_or_dispatch",
    },
    "editorial_draft_pipeline": {
        "files": ["scripts/regi_background_worker.py", "video-production/aula-digital/SHORTS_BATCH_2026-12-13.json"],
        "trigger": "schedule",
    },
}

def build_report(root: Path = ROOT, out_dir: Path = OUT) -> dict:
    catalog = json.loads((root / CATALOG.relative_to(ROOT)).read_text(encoding="utf-8"))
    registry = json.loads((root / REGISTRY.relative_to(ROOT)).read_text(encoding="utf-8"))
    departments = catalog.get("departments")
    entries = registry.get("departments")
    if not isinstance(departments, list) or len(departments) != 42:
        raise ValueError("department_catalog_invalid")
    if not isinstance(entries, list) or len(entries) != 42:
        raise ValueError("department_registry_invalid")
    department_ids = {row.get("id") for row in departments}
    if len(department_ids) != 42 or {row.get("id") for row in entries} != department_ids:
        raise ValueError("department_registry_ids_mismatch")

    audited = []
    for item in sorted(entries, key=lambda row: row["id"]):
        mode = item.get("automationMode")
        handler = item.get("handler")
        evidence = EVIDENCE.get(handler)
        row = {
            "department_id": item["id"],
            "handler": handler,
            "automation_mode": mode,
            "status": "not_executable_by_design",
            "evidence_files": [],
            "missing_files": [],
            "trigger_verified": False,
        }
        if mode not in {"existing_pipeline", "scheduled_audit"}:
            row["reason"] = "Registry mode requires manual review, owner approval, or a pending integration."
        elif evidence is None:
            row["status"] = "declared_not_verified"
            row["reason"] = "No explicit repository evidence mapping exists for this handler."
        else:
            files = evidence["files"]
            row["evidence_files"] = files
            row["missing_files"] = [name for name in files if not (root / name).is_file()]
            if not row["missing_files"]:
                workflow_files = [name for name in files if name.startswith(".github/workflows/")]
                trigger_ok = True
                for workflow in workflow_files:
                    source = (root / workflow).read_text(encoding="utf-8")
                    expected = evidence["trigger"]
                    if expected == "schedule":
                        trigger_ok = trigger_ok and "schedule:" in source
                    elif expected == "dispatch":
                        trigger_ok = trigger_ok and "workflow_dispatch:" in source
                    elif expected == "push_or_dispatch":
                        trigger_ok = trigger_ok and ("push:" in source or "workflow_dispatch:" in source)
                row["trigger_verified"] = trigger_ok
                row["status"] = "evidence_present" if trigger_ok else "trigger_not_verified"
                row["reason"] = "Repository files and expected trigger are present; runtime success is tracked separately."
            else:
                row["status"] = "evidence_missing"
                row["reason"] = "One or more explicitly mapped implementation files are absent."

        audited.append(row)

    executable = [row for row in audited if row["automation_mode"] in {"existing_pipeline", "scheduled_audit"}]
    counts = {status: sum(row["status"] == status for row in audited)
              for status in ("evidence_present", "declared_not_verified", "evidence_missing", "trigger_not_verified", "not_executable_by_design")}
    report = {
        "worker": "REGI_REGISTRY_EVIDENCE_AUDIT",
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "mode": "read_only_repository_evidence_only",
        "departments_checked": len(audited),
        "scheduled_or_existing_handlers_checked": len(executable),
        "counts": counts,
        "runtime_success_claimed": False,
        "external_actions": 0,
        "ai_calls": 0,
        "spending_eur": 0,
        "departments": audited,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "regi-registry-evidence-audit.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# REGI — Auditoría de evidencias del registro",
        "",
        f"- Departamentos revisados: {len(audited)}",
        f"- Procesos declarados como existentes/programados: {len(executable)}",
        f"- Evidencia de repositorio y disparador presentes: {counts['evidence_present']}",
        f"- Declarados sin evidencia mapeada: {counts['declared_not_verified']}",
        f"- Evidencia ausente: {counts['evidence_missing']}",
        f"- Disparador no verificado: {counts['trigger_not_verified']}",
        f"- Revisión manual, aprobación o integración pendiente: {counts['not_executable_by_design']}",
        "",
        "La presencia de archivos y disparadores no demuestra que el proceso haya terminado correctamente.",
        "",
        "## Elementos que necesitan atención",
    ]
    for row in audited:
        if row["status"] not in {"evidence_present", "not_executable_by_design"}:
            lines.append(f"- {row['department_id']} · {row['handler']}: {row['status']}")
    (out_dir / "regi-registry-evidence-audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return report

if __name__ == "__main__":
    report = build_report()
    print(
        "REGI registry evidence audit: "
        f"{report['counts']['evidence_present']} verified evidence mappings; "
        f"{report['counts']['declared_not_verified']} declared but unverified; "
        f"{report['counts']['evidence_missing']} missing."
    )
