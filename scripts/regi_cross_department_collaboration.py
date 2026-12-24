#!/usr/bin/env python3
"""REGI cross-department collaboration map; read-only, offline and zero-cost."""
from __future__ import annotations
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "preview/v0835/regi-org-catalog-v1.json"
REGISTRY = ROOT / "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json"
OUT = ROOT / "output"

# Workstreams are coordinated teams, not new permissions or autonomous agents.
WORKSTREAMS = {
    "aula_digital": ["D12", "D02", "D15", "D16", "D17", "D18", "D19", "D20", "D22", "D23", "D28", "D40"],
    "research_and_opportunities": ["D04", "D14", "D25", "D35", "D39"],
    "platform_and_reliability": ["D07", "D26", "D29", "D30", "D31", "D32", "D33", "D36", "D37", "D38", "D41"],
    "governance_and_resources": ["D01", "D08", "D11", "D27", "D42"],
    "audience_and_distribution": ["D05", "D06", "D09", "D10", "D22", "D23", "D24", "D25", "D27"],
    "internal_learning": ["D34", "D14", "D07", "D33"],
}
OWNER_GATED = {
    "D03": "owner_must_define_children_audience_and_concept",
    "D06": "external_accounts_and_publication_need_specific_owner_approval",
    "D09": "customer_data_and_external_replies_need_approved_integration",
    "D10": "external_sales_and_partnership_contact_need_owner_approval",
    "D21": "child_safety_scope_and_adult_review_required",
    "D24": "real_channel_metrics_integration_required",
    "D29": "cloud_cost_and_billing_preflight_required",
    "D31": "authenticated_memory_write_and_device_sync_validation_required",
}
EXCLUDED = {"D13"}

def build_report(catalog_path: Path = CATALOG, registry_path: Path = REGISTRY) -> dict:
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    departments = catalog.get("departments", [])
    entries = registry.get("departments", [])
    if catalog.get("schemaVersion") != 1 or len(departments) != 42:
        raise ValueError("department_catalog_invalid")
    if registry.get("schemaVersion") != 1 or len(entries) != 42:
        raise ValueError("department_registry_invalid")
    names = {row["id"]: row["name"] for row in departments}
    if set(names) != {f"D{i:02d}" for i in range(1, 43)}:
        raise ValueError("department_ids_invalid")
    if catalog.get("rules", {}).get("initialBudgetEUR") != 0:
        raise ValueError("zero_cost_policy_invalid")
    assigned = [dept for group in WORKSTREAMS.values() for dept in group]
    if any(dept not in names for dept in assigned):
        raise ValueError("workstream_department_unknown")
    if any(not group for group in WORKSTREAMS.values()):
        raise ValueError("empty_workstream")
    covered = set(assigned)
    if not EXCLUDED.issubset(names) or not set(OWNER_GATED).issubset(names):
        raise ValueError("gate_department_unknown")
    if "D13" in covered:
        raise ValueError("excluded_department_in_workstream")
    uncovered = set(names) - covered - EXCLUDED - set(OWNER_GATED)
    if uncovered:
        raise ValueError("department_without_workstream_or_gate:" + ",".join(sorted(uncovered)))
    modes = {row["id"]: row["automationMode"] for row in entries}
    if set(modes) != set(names):
        raise ValueError("registry_id_mismatch")
    # Child-related departments remain blocked; the owner-excluded microtask area never runs.
    if modes["D03"] != "blocked_owner_decision" or modes["D21"] != "blocked_owner_decision":
        raise ValueError("child_safety_gate_mismatch")
    if modes["D13"] != "manual_review":
        raise ValueError("owner_exclusion_gate_mismatch")
    groups = []
    for key, ids in WORKSTREAMS.items():
        groups.append({
            "workstream": key,
            "departments": [{"id": dept, "name": names[dept], "automation_mode": modes[dept]} for dept in ids],
            "department_count": len(ids),
            "status": "coordination_map_only_owner_review",
        })
    report = {
        "worker": "REGI_CROSS_DEPARTMENT_COLLABORATION_MAP",
        "mode": "offline_read_only_coordination_map",
        "departments_checked": len(names),
        "workstreams": groups,
        "departments_covered_by_workstreams": len(covered),
        "owner_gated_departments": [{"id": d, "name": names[d], "reason": reason} for d, reason in sorted(OWNER_GATED.items())],
        "excluded_departments": [{"id": d, "name": names[d], "reason": "owner_priority_excludes_manual_microtasks"} for d in sorted(EXCLUDED)],
        "unassigned_departments": [],
        "agent_profiles_activated": 0,
        "permissions_changed": 0,
        "ai_calls": 0,
        "external_actions": 0,
        "spending_eur": 0,
        "publication_authorized": False,
        "owner_review_required": True,
        "limitations": [
            "Workstreams coordinate existing internal responsibilities; they do not activate registered profiles.",
            "Only existing allowlisted offline jobs may execute; the map itself does not execute department work.",
            "Owner-gated integrations and external actions remain blocked.",
            "D13 manual microtasks are excluded by owner priority.",
        ],
    }
    return report

def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    report = build_report()
    (OUT / "regi-cross-department-collaboration.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "departments_checked": report["departments_checked"],
        "workstreams": len(report["workstreams"]),
        "departments_covered": report["departments_covered_by_workstreams"],
        "owner_gated": len(report["owner_gated_departments"]),
        "excluded": len(report["excluded_departments"]),
        "agent_profiles_activated": report["agent_profiles_activated"],
    }, ensure_ascii=False))

if __name__ == "__main__":
    main()
