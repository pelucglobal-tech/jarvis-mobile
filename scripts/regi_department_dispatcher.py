#!/usr/bin/env python3
"""REGI 42-department dispatcher: daily audit and honest automation status report.

This script performs a read-only audit. It does not call an LLM, external API,
write to GitHub, activate agents, publish, contact people, or spend money.
"""
from __future__ import annotations
import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "preview/v0835/regi-org-catalog-v1.json"
REGISTRY = ROOT / "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json"
OUT = ROOT / "output"
VALID_MODES = {
    "scheduled_audit", "existing_pipeline", "manual_review",
    "blocked_owner_decision", "blocked_owner_approval",
    "integration_pending", "blocked_integration"
}

def load_json(path: Path):
    with path.open(encoding="utf-8") as handle:
        return json.load(handle)

def next_step_for_mode(mode: str) -> str:
    """Return a review prompt, never an instruction to perform external actions."""
    return {
        "scheduled_audit": "Revisar el último informe y confirmar la fecha de ejecución.",
        "existing_pipeline": "Revisar los artefactos recientes y su cobertura; el modo configurado no prueba que el último run haya ocurrido.",
        "manual_review": "Preparar una propuesta concreta para revisión del propietario.",
        "blocked_owner_decision": "Esperar la definición expresa del propietario antes de avanzar.",
        "blocked_owner_approval": "Solicitar aprobación específica antes de cualquier acción externa.",
        "integration_pending": "Definir una integración de solo lectura y validar sus permisos antes de conectarla.",
        "blocked_integration": "Mantener bloqueado hasta resolver y verificar la integración necesaria.",
    }[mode]


def build_report(catalog_path: Path = CATALOG, registry_path: Path = REGISTRY, out_dir: Path = OUT):
    catalog = load_json(catalog_path)
    registry = load_json(registry_path)
    departments = catalog.get("departments")
    entries = registry.get("departments")
    if catalog.get("schemaVersion") != 1 or not isinstance(departments, list) or len(departments) != 42:
        raise ValueError("department_catalog_invalid")
    if registry.get("schemaVersion") != 1 or not isinstance(entries, list) or len(entries) != 42:
        raise ValueError("department_automation_registry_invalid")
    ids = [row.get("id") for row in departments]
    entry_ids = [row.get("id") for row in entries]
    if len(set(ids)) != 42 or set(ids) != set(entry_ids):
        raise ValueError("department_registry_ids_mismatch")
    names = [str(row.get("name", "")).strip().casefold() for row in departments]
    if any(not name for name in names) or len(set(names)) != 42:
        raise ValueError("department_names_invalid")
    rules = catalog.get("rules", {})
    if rules.get("initialBudgetEUR") != 0 or rules.get("ownerFinalDecision") is not True:
        raise ValueError("owner_or_budget_policy_invalid")
    defaults = rules.get("defaultPermissions", {})
    required_permissions = {"readTasks", "editTasks", "useAI", "externalContact", "publish", "spend", "hire", "commit", "shareExternally"}
    if set(defaults) != required_permissions or any(value is not False for value in defaults.values()):
        raise ValueError("default_permissions_not_locked")
    agent_rows = catalog.get("agents", [])
    existing_rows = catalog.get("existingAgentProfiles", [])
    declared_counts = catalog.get("counts", {})
    if not isinstance(agent_rows, list) or len(agent_rows) != declared_counts.get("newAgentProfiles"):
        raise ValueError("new_agent_profile_count_mismatch")
    if not isinstance(existing_rows, list) or len(existing_rows) != declared_counts.get("existingApprovedAgents"):
        raise ValueError("existing_agent_profile_count_mismatch")
    if declared_counts.get("totalAgentProfiles") != len(existing_rows) + len(agent_rows):
        raise ValueError("total_agent_profile_count_mismatch")
    # Audit both the newly proposed roster and the five preapproved legacy profiles.
    all_rows = existing_rows + agent_rows
    agent_ids = [row.get("id") for row in all_rows]
    agent_names = [str(row.get("name", "")).strip().casefold() for row in all_rows]
    if any(not isinstance(value, str) or not value.strip() for value in agent_ids) or len(set(agent_ids)) != len(agent_ids):
        raise ValueError("agent_ids_invalid_or_duplicate")
    if any(not name for name in agent_names) or len(set(agent_names)) != len(agent_names):
        raise ValueError("agent_names_invalid_or_duplicate")
    department_by_id = {row["id"]: row for row in departments}
    if any(
        not isinstance(row.get("role"), str) or not row["role"].strip()
        or not isinstance(row.get("department"), str) or not row["department"].strip()
        for row in all_rows
    ):
        raise ValueError("agent_profile_fields_incomplete")
    if any(row.get("status") != "registered_not_active" for row in all_rows):
        raise ValueError("agent_activation_policy_invalid")
    department_id_set = set(ids)
    if any(row.get("departmentId") not in department_id_set for row in all_rows):
        raise ValueError("agent_department_reference_invalid")
    if any(row["department"] != department_by_id[row["departmentId"]]["name"] for row in all_rows):
        raise ValueError("agent_department_name_mismatch")
    required_permissions = {"readTasks", "editTasks", "useAI", "externalContact", "publish", "spend", "hire", "commit", "shareExternally"}
    if any(set(row.get("permissions", {})) != required_permissions or any(value is not False for value in row.get("permissions", {}).values()) for row in agent_rows):
        raise ValueError("agent_permissions_not_locked")
    for row in existing_rows:
        permissions = row.get("permissions", {})
        missing = sorted(required_permissions - set(permissions))
        if (not isinstance(permissions, dict) or any(key not in required_permissions for key in permissions)
                or any(value is not False for value in permissions.values())
                or sorted(row.get("missingPermissions", [])) != missing):
            raise ValueError("existing_agent_permissions_incomplete_or_unlocked")
        if row.get("source") != "APPROVED_PROJECT_AGENTS":
            raise ValueError("existing_agent_source_unverified")

    by_id = {row["id"]: row for row in entries}
    agents_by_department = {department_id: 0 for department_id in ids}
    new_agents_by_department = {department_id: 0 for department_id in ids}
    existing_agents_by_department = {department_id: 0 for department_id in ids}
    for agent in all_rows:
        agents_by_department[agent["departmentId"]] += 1
    for agent in agent_rows:
        new_agents_by_department[agent["departmentId"]] += 1
    for agent in existing_rows:
        existing_agents_by_department[agent["departmentId"]] += 1
    report_rows = []
    counts = {mode: 0 for mode in sorted(VALID_MODES)}
    for department in sorted(departments, key=lambda row: row["id"]):
        item = by_id[department["id"]]
        mode = item.get("automationMode")
        if mode not in VALID_MODES:
            raise ValueError("automation_mode_invalid:" + str(department["id"]))
        if not all(isinstance(item.get(key), str) and item[key].strip() for key in ("trigger", "handler", "scope")):
            raise ValueError("automation_entry_incomplete:" + str(department["id"]))
        counts[mode] += 1
        report_rows.append({
            "id": department["id"], "name": department["name"],
            "registered_agent_profiles": agents_by_department[department["id"]],
            "new_agent_profiles": new_agents_by_department[department["id"]],
            "existing_agent_profiles": existing_agents_by_department[department["id"]],
            "automation_mode": mode, "trigger": item["trigger"],
            "handler": item["handler"], "scope": item["scope"],
            "agent_activation": "not_active",
            "external_actions": "blocked",
            "next_review_step": next_step_for_mode(mode),
        })
    generated = datetime.now(timezone.utc).isoformat()
    configured_modes = {"scheduled_audit", "existing_pipeline"}
    owner_gated_modes = {"blocked_owner_decision", "blocked_owner_approval"}
    priority_ids = ("D12", "D13")
    priority_rows = {row["id"]: row for row in report_rows if row["id"] in priority_ids}
    if set(priority_rows) != set(priority_ids):
        raise ValueError("priority_department_missing")
    readiness = {
        "configured_pipeline_or_audit": sum(counts[mode] for mode in configured_modes),
        "manual_review": counts["manual_review"],
        "owner_decision_or_approval_blocked": sum(counts[mode] for mode in owner_gated_modes),
        "integration_pending_or_blocked": counts["integration_pending"] + counts["blocked_integration"],
        "interpretation": "Clasificación del modo declarado en el registro; no es una puntuación de rendimiento ni prueba de ejecución reciente.",
    }
    report = {
        "executive_readiness": readiness,
        "priority_focus": [
            {
                "id": priority_rows[department_id]["id"],
                "name": priority_rows[department_id]["name"],
                "automation_mode": priority_rows[department_id]["automation_mode"],
                "handler": priority_rows[department_id]["handler"],
                "current_scope": priority_rows[department_id]["scope"],
                "next_review_step": priority_rows[department_id]["next_review_step"],
            }
            for department_id in priority_ids
        ],
        "worker": "REGI_42_DEPARTMENT_DISPATCHER",
        "generated_at_utc": generated,
        "mode": "read_only_audit_no_ai_no_secrets_no_external_actions",
        "departments_checked": len(report_rows),
        "agent_profiles_checked": len(all_rows),
        "agent_profiles": [
            {
                "id": row["id"], "profile_type": "existing_approved" if row in existing_rows else "new_catalog",
                "name": row["name"], "department_id": row["departmentId"],
                "department": row["department"], "role": row["role"],
                "status": row["status"], "permissions": row["permissions"],
                "missing_permissions": row.get("missingPermissions", [])
            }
            for row in all_rows
        ],
        "agent_profile_coverage": {
            "new_profiles_listed_and_audited": len(agent_rows),
            "existing_approved_profiles_declared": declared_counts.get("existingApprovedAgents", 0),
            "existing_profiles_individually_identified_and_audited": len(existing_rows),
            "existing_profiles_with_incomplete_permission_schema": sum(1 for row in existing_rows if row.get("missingPermissions")),
            "total_profiles_declared": declared_counts.get("totalAgentProfiles", 0),
            "total_profiles_identified_and_audited": len(all_rows),
            "coverage_note": "Los cinco perfiles existentes se han identificado en APPROVED_PROJECT_AGENTS. Sus seis permisos presentes están desactivados; hire, commit y shareExternally no están definidos en el esquema antiguo y se marcan como desconocidos, no como autorizados."
        },
        "automation_modes": counts,
        "agent_coverage": {
            "departments_with_registered_profiles": sum(1 for count in agents_by_department.values() if count),
            "departments_without_registered_profiles": sum(1 for count in agents_by_department.values() if not count),
            "new_profiles_by_department": new_agents_by_department,
            "existing_profiles_by_department": existing_agents_by_department,
            "total_profiles_by_department": agents_by_department,
            "note": "La asignación indica perfiles registrados, no agentes activos ni ejecución autónoma."
        },
        "owner_gates": {
            "spending": "blocked",
            "publishing": "blocked_until_specific_owner_approval",
            "external_contact": "blocked",
            "account_creation_and_job_applications": "blocked",
            "agent_activation": "separate_explicit_permission_required"
        },
        "departments": report_rows
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "regi-department-automation-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# REGI — Informe diario de automatización departamental", "",
        f"- Fecha UTC: {generated}",
        "- Modo: auditoría de solo lectura; sin IA, secretos, gastos ni acciones externas.",
        f"- Departamentos verificados: {len(report_rows)}/42",
        f"- Perfiles nuevos enumerados y verificados: {len(agent_rows)}; todos inactivos y con los nueve permisos explícitamente desactivados.",
        f"- Perfiles existentes identificados y auditados: {len(existing_rows)}; los seis permisos presentes están desactivados.",
        f"- Esquema de permisos antiguo incompleto: {report['agent_profile_coverage']['existing_profiles_with_incomplete_permission_schema']} perfiles no declaran hire, commit y shareExternally; esos permisos quedan como desconocidos/bloqueados.",
        f"- Total declarado e identificado por el catálogo: {len(all_rows)} perfiles.",
        f"- Departamentos con perfiles registrados (antiguos o nuevos): {report['agent_coverage']['departments_with_registered_profiles']}/42.",
        f"- Departamentos sin perfiles registrados: {report['agent_coverage']['departments_without_registered_profiles']}/42.",
        "",
        "## Resumen ejecutivo de preparación", "",
        f"- Pipelines/auditorías configurados en el registro: {readiness['configured_pipeline_or_audit']} (no confirma ejecución reciente). ",
        f"- Revisión manual: {readiness['manual_review']}.",
        f"- Bloqueados por decisión/aprobación del propietario: {readiness['owner_decision_or_approval_blocked']}.",
        f"- Integración pendiente o bloqueada: {readiness['integration_pending_or_blocked']}.",
        f"- Interpretación: {readiness['interpretation']}",
        "",
        "## Prioridades iniciales: Canales Automatizados y Trabajos Online", ""
    ]
    for item in report["priority_focus"]:
        lines += [
            f"- {item['id']} — {item['name']}: {item['automation_mode']}.",
            f"  - Proceso registrado: {item['handler']}.",
            f"  - Siguiente revisión: {item['next_review_step']}",
        ]
    lines += ["", "## Estado por tipo de automatización", ""]
    for mode, count in counts.items():
        lines.append(f"- {mode}: {count}")
    lines += ["", "## Departamentos", ""]
    for row in report_rows:
        lines += [
            f"### {row['id']} — {row['name']}",
            f"- Perfiles nuevos registrados: {row['registered_agent_profiles']}",
            f"- Modo: {row['automation_mode']}",
            f"- Disparador: {row['trigger']}",
            f"- Proceso: {row['handler']}",
            f"- Alcance: {row['scope']}",
            f"- Siguiente revisión: {row['next_review_step']}",
            "- Agente autónomo: no activado.",
            ""
        ]
    lines += [
        "## Límites y lectura correcta", "",
        "- Un disparador o una auditoría no equivale a un agente de IA trabajando.",
        "- Los pipelines existentes son parciales y solo hacen las operaciones descritas.",
        "- Los cinco perfiles existentes ya están identificados, pero su esquema de permisos antiguo omite hire, commit y shareExternally; esos campos no se interpretan como permisos concedidos.",
        "- Los 33 perfiles siguen inactivos; la auditoría no activa agentes ni concede permisos reales.",
        "- Los procesos manuales, bloqueados o pendientes de integración no se ejecutan.",
        "- No se ha habilitado ningún gasto, publicación, contacto o contratación.",
        "- Los informes de GitHub Actions son artefactos temporales; no son memoria sincronizada multi-dispositivo.",
        ""
    ]
    (out_dir / "regi-department-automation-report.md").write_text("\n".join(lines), encoding="utf-8")
    return report

if __name__ == "__main__":
    report = build_report()
    print(f"REGI department dispatcher: {report['departments_checked']}/42 departments checked")
    print(f"Agent profiles checked: {report['agent_profiles_checked']} (all inactive)")
    print("Mode counts: " + json.dumps(report["automation_modes"], sort_keys=True))
