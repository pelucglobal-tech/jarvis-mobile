"""Deterministic operations triage from repository-owned reports, not a work executor."""
from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path


DEPARTMENT_IDS = {f"D{i:02d}" for i in range(1, 43)}
EXCLUDED_IDS = {"D13"}
INTERNAL_REVIEW_ORDER = {"D12": 0, "D14": 1, "D41": 2}
REPOSITORY_MODES = {"existing_pipeline", "scheduled_audit"}
# Keep legacy next_step codes while supplying an actionable offline review packet.
REVIEW_MODES = {
    "blocked_owner_decision": (1, "owner_decision_required", "owner_decision",
        "Expediente de decisión con alternativas, riesgos y alcance.",
        "La decisión explícita del propietario está registrada; sigue sin autorizar ejecución."),
    "blocked_owner_approval": (1, "specific_owner_approval_required", "owner_decision",
        "Petición de aprobación específica con acción, destino y límites.",
        "La aprobación de esa acción y su alcance están registrados; no se ejecuta desde esta cola."),
    "blocked_integration": (2, "integration_and_device_validation_required", "integration_preflight",
        "Preflight de integración con pruebas locales, controles de privacidad y pruebas reales pendientes.",
        "Evidencia local separada de pruebas reales; autorización específica aún necesaria para acciones externas."),
    "integration_pending": (2, "approved_integration_required", "integration_preflight",
        "Preflight de integración con alternativa offline y requisitos de autorización.",
        "Controles, coste cero y requisitos documentados; integración no activada."),
    "manual_review": (3, "human_review_required", "internal_review",
        "Borrador interno limitado al alcance registrado, con criterio y evidencia.",
        "Borrador revisado por el rol correspondiente; ninguna publicación o acción externa queda autorizada."),
}
REVIEW_ROLES = {
    "owner_decision": "coordinator",
    "integration_preflight": "quality",
    "internal_review": "coordinator",
}
EVIDENCE_ACTIONS = {
    "evidence_missing": "Comprobar archivos concretos ausentes y preparar corrección interna.",
    "trigger_not_verified": "Cotejar el disparador esperado con el workflow versionado.",
    "declared_not_verified": "Documentar archivos y disparador que prueben la declaración; no inferir por nombre.",
}


def _index(rows, id_key: str) -> dict:
    if not isinstance(rows, list) or len(rows) != len(DEPARTMENT_IDS):
        raise ValueError("operations_department_coverage_invalid")
    if any(not isinstance(row, dict) or not isinstance(row.get(id_key), str) for row in rows):
        raise ValueError("operations_department_row_invalid")
    indexed = {row[id_key]: row for row in rows}
    if set(indexed) != DEPARTMENT_IDS:
        raise ValueError("operations_department_ids_mismatch")
    return indexed


def build_operations_queue(departments: list[dict], registry: list[dict], evidence: list[dict]) -> dict:
    """Return a review-only queue from three matching, 42-department snapshots.

    Pure: no writes, execution, network, IA, permissions, or account actions.
    Caller supplies evidence from the existing repository-only evidence auditor.
    """
    names = _index(departments, "id")
    modes = _index(registry, "id")
    audited = _index(evidence, "department_id")
    queue = []
    gaps = []
    existing_with_evidence = 0
    for dep_id in sorted(DEPARTMENT_IDS):
        registry_row = modes[dep_id]
        evidence_row = audited[dep_id]
        mode = registry_row.get("automationMode")
        handler = registry_row.get("handler")
        scope = registry_row.get("scope")
        name = names[dep_id].get("name")
        if not all(isinstance(value, str) and value.strip() for value in (mode, handler, scope, name)):
            raise ValueError("operations_registry_entry_incomplete:" + dep_id)
        if evidence_row.get("automation_mode") != mode or evidence_row.get("handler") != handler:
            raise ValueError("operations_stale_evidence:" + dep_id)
        if mode not in REPOSITORY_MODES.union(REVIEW_MODES):
            raise ValueError("operations_mode_invalid:" + dep_id)
        evidence_status = evidence_row.get("status")
        valid_evidence = (set(EVIDENCE_ACTIONS) | {"evidence_present"} if mode in REPOSITORY_MODES
                          else {"not_executable_by_design"})
        if not isinstance(evidence_status, str) or evidence_status not in valid_evidence:
            raise ValueError("operations_evidence_status_invalid:" + dep_id)
        if evidence_status == "evidence_present" and (
            evidence_row.get("trigger_verified") is not True
            or evidence_row.get("missing_files") != []
            or not isinstance(evidence_row.get("evidence_files"), list)
            or not evidence_row["evidence_files"]
            or any(not isinstance(path, str) or not path.strip() for path in evidence_row["evidence_files"])
        ):
            raise ValueError("operations_evidence_inconsistent:" + dep_id)
        if dep_id in EXCLUDED_IDS:
            continue
        common = {"department_id": dep_id, "department_name": name, "automation_mode": mode,
                  "handler": handler, "scope": scope, "execution_authorized": False}
        if mode in REPOSITORY_MODES:
            if evidence_status == "evidence_present":
                existing_with_evidence += 1
            else:
                gaps.append({**common, "evidence_status": evidence_status, "review_role": "quality",
                             "review_artifact": EVIDENCE_ACTIONS[evidence_status],
                             "acceptance_criteria": "Evidencia de repositorio y disparador revisados; resultado runtime no verificado.",
                             "runtime_success_verified": False})
            continue
        priority, next_step, review_kind, artifact, acceptance = REVIEW_MODES[mode]
        queue.append({**common, "priority": priority, "next_step": next_step,
                      "review_kind": review_kind, "review_role": REVIEW_ROLES[review_kind],
                      "review_artifact": artifact, "acceptance_criteria": acceptance,
                      "owner_decision_needed_now": review_kind == "owner_decision"})
    queue.sort(key=lambda row: (row["priority"], INTERNAL_REVIEW_ORDER.get(row["department_id"], 10)
                                if row["priority"] == 3 else 10, row["department_id"]))
    return {
        "agent": "A092_owner_decision_and_integration_queue",
        "skill": "regi-operations",
        "departments_checked": len(DEPARTMENT_IDS),
        "departments_eligible": len(DEPARTMENT_IDS - EXCLUDED_IDS),
        "excluded_department_ids": sorted(EXCLUDED_IDS),
        "queue_items": len(queue),
        "priority_1_owner_decisions": sum(row["priority"] == 1 for row in queue),
        "priority_2_integrations": sum(row["priority"] == 2 for row in queue),
        "priority_3_manual_reviews": sum(row["priority"] == 3 for row in queue),
        "queue": queue,
        "repository_evidence_gap_items": len(gaps),
        "repository_evidence_gap_queue": gaps,
        "existing_or_scheduled_with_repository_evidence": existing_with_evidence,
        "runtime_success_verified": False,
        "execution_authorized": False,
        "agent_profiles_activated": 0,
        "permissions_changed": 0,
        "ai_calls": 0,
        "external_actions": 0,
        "spending_eur": 0,
        "owner_review_required": True,
    }


def write_operations_report(report: dict, out_dir: Path) -> None:
    """Write an internal review artifact; no external state or registry changes."""
    out_dir.mkdir(parents=True, exist_ok=True)
    generated = datetime.now(timezone.utc).isoformat()
    (out_dir / "regi-operations-review-queue.json").write_text(
        json.dumps({**report, "generated_at_utc": generated}, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# REGI — Cola operativa de revisión interna", "", f"Fecha UTC: {generated}",
             f"- Departamentos comprobados: {report['departments_checked']}; elegibles: {report['departments_eligible']}.",
             "- D13 excluido de trabajo productivo.",
             f"- Decisiones del propietario: {report['priority_1_owner_decisions']}.",
             f"- Preflight de integración: {report['priority_2_integrations']}.",
             f"- Revisiones internas: {report['priority_3_manual_reviews']}.",
             f"- Brechas de evidencia de repositorio: {report['repository_evidence_gap_items']}.",
             "- Sin gasto, IA, permisos nuevos ni acciones externas. Este informe no autoriza ejecución.", "",
             "## Próximos pasos por prioridad", ""]
    for row in report["queue"]:
        lines += [f"### P{row['priority']} · {row['department_id']} — {row['department_name']}",
                  f"- Modo y proceso: {row['automation_mode']} · {row['handler']}",
                  f"- Alcance registrado: {row['scope']}",
                  f"- Rol de revisión: {row['review_role']} · {row['review_kind']}",
                  f"- Entregable: {row['review_artifact']}", f"- Aceptación: {row['acceptance_criteria']}", ""]
    lines += ["## Brechas de evidencia de repositorio", "", "No equivalen a fallos runtime confirmados.", ""]
    for row in report["repository_evidence_gap_queue"]:
        lines += [f"- {row['department_id']} · {row['department_name']}: {row['evidence_status']} — {row['review_artifact']}"]
    if not report["repository_evidence_gap_queue"]:
        lines += ["- No hay brechas declaradas en esta auditoría. La evidencia de archivos no demuestra éxito runtime."]
    (out_dir / "regi-operations-review-queue.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
