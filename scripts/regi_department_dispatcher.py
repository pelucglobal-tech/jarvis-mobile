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
    declared_counts = catalog.get("counts", {})
    if not isinstance(agent_rows, list) or len(agent_rows) != declared_counts.get("newAgentProfiles"):
        raise ValueError("new_agent_profile_count_mismatch")
    if declared_counts.get("totalAgentProfiles") != declared_counts.get("existingApprovedAgents", 0) + len(agent_rows):
        raise ValueError("total_agent_profile_count_mismatch")
    # Audit every enumerated profile as a real, uniquely identifiable record.
    agent_ids = [row.get("id") for row in agent_rows]
    agent_names = [str(row.get("name", "")).strip().casefold() for row in agent_rows]
    if any(not isinstance(value, str) or not value.strip() for value in agent_ids) or len(set(agent_ids)) != len(agent_ids):
        raise ValueError("agent_ids_invalid_or_duplicate")
    if any(not name for name in agent_names) or len(set(agent_names)) != len(agent_names):
        raise ValueError("agent_names_invalid_or_duplicate")
    department_by_id = {row["id"]: row for row in departments}
    if any(
        not isinstance(row.get("role"), str) or not row["role"].strip()
        or not isinstance(row.get("department"), str) or not row["department"].strip()
        for row in agent_rows
    ):
        raise ValueError("agent_profile_fields_incomplete")
    if any(row.get("status") != "registered_not_active" for row in agent_rows):
        raise ValueError("agent_activation_policy_invalid")
    department_id_set = set(ids)
    if any(row.get("departmentId") not in department_id_set for row in agent_rows):
        raise ValueError("agent_department_reference_invalid")
    if any(row["department"] != department_by_id[row["departmentId"]]["name"] for row in agent_rows):
        raise ValueError("agent_department_name_mismatch")
    required_permissions = {"readTasks", "editTasks", "useAI", "externalContact", "publish", "spend", "hire", "commit", "shareExternally"}
    if any(set(row.get("permissions", {})) != required_permissions or any(value is not False for value in row.get("permissions", {}).values()) for row in agent_rows):
        raise ValueError("agent_permissions_not_locked")

    by_id = {row["id"]: row for row in entries}
    agents_by_department = {department_id: 0 for department_id in ids}
    for agent in agent_rows:
        agents_by_department[agent["departmentId"]] += 1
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
            "automation_mode": mode, "trigger": item["trigger"],
            "handler": item["handler"], "scope": item["scope"],
            "agent_activation": "not_active",
            "external_actions": "blocked",
        })
    generated = datetime.now(timezone.utc).isoformat()
    report = {
        "worker": "REGI_42_DEPARTMENT_DISPATCHER",
        "generated_at_utc": generated,
        "mode": "read_only_audit_no_ai_no_secrets_no_external_actions",
        "departments_checked": len(report_rows),
        "agent_profiles_checked": len(agent_rows),
        "agent_profiles": [
            {
                "id": row["id"], "name": row["name"],
                "department_id": row["departmentId"], "department": row["department"],
                "role": row["role"], "status": row["status"],
                "permissions": row["permissions"]
            }
            for row in agent_rows
        ],
        "agent_profile_coverage": {
            "new_profiles_listed_and_audited": len(agent_rows),
            "existing_approved_profiles_declared": declared_counts.get("existingApprovedAgents", 0),
            "total_profiles_declared": declared_counts.get("totalAgentProfiles", 0),
            "existing_profiles_individually_audited_here": 0,
            "coverage_note": "Los perfiles existentes declarados no están enumerados en este catálogo; este informe no afirma haber auditado sus permisos."
        },
        "automation_modes": counts,
        "agent_coverage": {
            "departments_with_registered_profiles": sum(1 for count in agents_by_department.values() if count),
            "departments_without_registered_profiles": sum(1 for count in agents_by_department.values() if not count),
            "new_profiles_by_department": agents_by_department,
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
        f"- Perfiles nuevos enumerados y verificados: {len(agent_rows)}; todos inactivos y sin permisos.",
        f"- Perfiles existentes declarados: {declared_counts.get('existingApprovedAgents', 0)}; no están enumerados aquí y no se afirman como auditados individualmente.",
        f"- Total declarado por el catálogo: {declared_counts.get('totalAgentProfiles', 0)} perfiles.",
        f"- Departamentos con perfiles nuevos registrados: {report['agent_coverage']['departments_with_registered_profiles']}/42.",
        f"- Departamentos sin perfiles nuevos registrados: {report['agent_coverage']['departments_without_registered_profiles']}/42.",
        "",
        "## Estado por tipo de automatización", ""
    ]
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
            "- Agente autónomo: no activado.",
            ""
        ]
    lines += [
        "## Límites y lectura correcta", "",
        "- Un disparador o una auditoría no equivale a un agente de IA trabajando.",
        "- Los pipelines existentes son parciales y solo hacen las operaciones descritas.",
        "- La cobertura de agentes es parcial: se auditan los perfiles nuevos enumerados; los perfiles existentes declarados requieren un registro verificable propio.",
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
