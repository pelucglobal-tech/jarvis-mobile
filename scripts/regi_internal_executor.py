#!/usr/bin/env python3
"""Bounded internal executor for REGI. No arbitrary commands or external actions."""
from __future__ import annotations

import hashlib
import json
import os
import sys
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
    from regi_skill_loader import load_all_skills
    skills = {"spec_project": spec_project, "plan_work": plan_work, "test_change": test_change}
    portable_skills = load_all_skills(root=ROOT)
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
            "portable_skills_loaded": sorted(portable_skills),
            "portable_skill_count": len(portable_skills),
            "portable_skills_execution_authorized": any(item["execution_authorized"] for item in portable_skills.values()),
            "planner_status": validated_plan["status"],
            "validated_plan_order": [task["id"] for task in validated_plan["tasks"]],
            "plan_execution_authorized": validated_plan["execution_authorized"],
            "execution_authorized": False, "external_actions": 0, "spending_eur": 0}

def audit_department_review_plan() -> dict:
    from regi_department_dispatcher import build_report
    from regi_skill_primitives import plan_work
    # The dispatcher validates the real 42-department catalogue and permission registry.
    audit = build_report(out_dir=OUT / "department-review-plan-audit")
    catalog_path = ROOT / "preview/v0835/regi-org-catalog-v1.json"
    catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    departments = catalog["departments"]
    priority_ids = ["D12", "D14"]  # Automated channels first, then R&D.
    excluded_department_ids = {"D13"}  # Manual microtasks/online work excluded by owner priority.
    eligible_rows = [row for row in departments if row["id"] not in excluded_department_ids]
    ordered_rows = sorted(eligible_rows, key=lambda row: (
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
        "excluded_department_ids": sorted(excluded_department_ids),
        "planner_status": plan["status"],
        "plan_execution_authorized": plan["execution_authorized"],
        "external_actions": 0,
        "spending_eur": 0,
    }



def audit_research_sources() -> dict:
    from regi_research_and_ops_agents import research_source_triage
    report = research_source_triage([
        {"url": "https://example.org/research/one", "title": "Sample source", "publishedAt": "2026-01-01", "excerpt": "Offline fixture"},
        {"url": "https://example.org/research/one", "title": "Duplicate fixture"},
        {"url": "http://example.org/blocked", "title": "Blocked insecure fixture"},
    ])
    counts = {}
    for row in report["results"]:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    return {"agent": "A076_research_source_triage", "fixture_records": len(report["results"]),
            "status_counts": counts, "network_access": report["networkAccess"],
            "claims_verified": report["claimsVerified"], "owner_review_required": True}

def audit_income_pipeline() -> dict:
    from regi_income_opportunity_screener import screen_opportunity
    report = screen_opportunity({"kind": "digital_resource", "startupCostEUR": 0,
        "monthlyCostEUR": 0, "evidence": ["https://example.org/evidence/a", "https://example.org/evidence/b"],
        "ownerFit": "education_tutorials"})
    return {"agent": "A075_automated_income_screener", "fixture_status": report["status"],
            "budget_eur": report["budgetEUR"], "income_guaranteed": report["income_guaranteed"],
            "external_actions": report["external_actions"], "publishing_authorized": False,
            "owner_review_required": True}

def audit_education_pipeline() -> dict:
    from regi_research_and_ops_agents import score_education_topic
    report = score_education_topic({"topic": "Seguridad digital para principiantes",
        "audience": "Personas que empiezan", "learningOutcome": "Reconocer señales básicas de fraude online",
        "sourceUrls": ["https://example.org/guide/a", "https://example.org/guide/b"],
        "originalAngle": "Explicación práctica en español con ejemplos cotidianos", "format": "tutorial"})
    return {"agent": "A077_spanish_education_topic_planner", "fixture_status": report["status"],
            "editorial_score": report["score"], "max_score": report["maxScore"],
            "language": report["language"], "publishing_authorized": report["publishingAuthorized"],
            "revenue_forecast": report["revenueForecast"], "owner_review_required": True}

def audit_infrastructure_readiness() -> dict:
    from regi_research_and_ops_agents import infrastructure_preflight
    report = infrastructure_preflight({"healthEndpointConfigured": True, "ownerAuthRequired": True,
        "corsRestricted": True, "databaseBindingConfigured": True, "secretsStoredServerSide": True,
        "loggingRedactsSecrets": True, "zeroCostVerified": True, "debugMode": False})
    return {"agent": "A078_infrastructure_preflight", "fixture_status": report["status"],
            "missing_controls": report["missingControls"], "secrets_read": report["secretsRead"],
            "network_access": report["networkAccess"], "deployment_authorized": report["deploymentAuthorized"],
            "budget_eur": report["budgetEUR"], "owner_review_required": True}


def audit_cross_department_coordination() -> dict:
    from regi_task_coordinator import validate
    report = validate({"schemaVersion": 1, "budgetEUR": 0, "tasks": [
        {"taskId": "research", "departmentId": "D15", "action": "internal_prepare", "dependsOn": []},
        {"taskId": "education", "departmentId": "D12", "action": "internal_prepare", "dependsOn": ["research"]},
        {"taskId": "technology", "departmentId": "D30", "action": "internal_prepare", "dependsOn": ["research"]},
        {"taskId": "release", "departmentId": "D12", "action": "publish", "dependsOn": ["education", "technology"]},
    ]})
    return {"agent": "REGI_CROSS_DEPARTMENT_TASK_COORDINATOR",
            "tasks_total": report["summary"]["tasks_total"],
            "tasks_ready_for_internal_queue": report["summary"]["tasks_ready_for_internal_queue"],
            "tasks_blocked": report["summary"]["tasks_blocked"],
            "blocked_release_requires_owner_approval":
                any(row["taskId"] == "release" and row["status"] == "blocked_owner_approval"
                    for row in report["tasks"]),
            "mode": report["mode"], "budget_eur": report["budgetEUR"],
            "external_actions": report["external_actions"],
            "publishing_authorized": report["publishing_authorized"]}


def audit_support_triage() -> dict:
    from regi_multi_area_agents import support_triage
    report = support_triage({"category": "content_question", "message": "¿Cómo encuentro nuestros tutoriales?", "language": "es"})
    return {**report, "fixture_only": True}


def audit_privacy_preflight() -> dict:
    from regi_multi_area_agents import privacy_preflight
    report = privacy_preflight({"purpose": "Internal support workflow", "data_minimized": True,
        "consent_required": True, "retention_defined": False})
    return {**report, "fixture_only": True}


def audit_localization_quality() -> dict:
    from regi_multi_area_agents import localization_quality_review
    report = localization_quality_review({"source_language": "es", "title": "Seguridad digital para principiantes",
        "script": "Este ejemplo explica medidas sencillas para proteger una cuenta y reconocer mensajes sospechosos.",
        "has_source_citations": True})
    return {**report, "fixture_only": True}


def audit_channel_metrics_readiness() -> dict:
    from regi_multi_area_agents import channel_metrics_readiness
    report = channel_metrics_readiness({"views": 120, "watch_time_minutes": 40,
        "subscribers_gained": 3, "source": "synthetic_fixture"})
    return {**report, "fixture_only": True}



def audit_accessibility_review() -> dict:
    from regi_content_safety_agents import accessibility_review
    return {**accessibility_review({"captions_present": True, "contrast_checked": False,
        "plain_language": True, "alt_text_present": False}), "fixture_only": True}


def audit_rights_clearance_preflight() -> dict:
    from regi_content_safety_agents import rights_clearance_preflight
    return {**rights_clearance_preflight({"assets_original_or_licensed": True,
        "license_evidence_recorded": False, "music_rights_checked": False}), "fixture_only": True}


def audit_claims_quality_review() -> dict:
    from regi_content_safety_agents import claims_quality_review
    return {**claims_quality_review({"claims_listed": 3, "sources_attached": True,
        "high_impact_claims_checked": False}), "fixture_only": True}


def audit_digital_product_readiness() -> dict:
    from regi_content_safety_agents import digital_product_readiness
    return {**digital_product_readiness({"problem_defined": True, "sample_prepared": True,
        "zero_cost_checked": True, "terms_and_tax_reviewed": False}), "fixture_only": True}


def audit_sync_continuity() -> dict:
    # REGI's published app and PWA assets live under preview/v0835/.
    # The root index.html is only a redirect to that app.
    required = [
        "index.html",
        "preview/v0835/index.html",
        "preview/v0835/regi-cloud-sync-ui.js",
        "preview/v0835/manifest.webmanifest",
        "preview/v0835/sw.js",
    ]
    present = {path: (ROOT / path).is_file() for path in required}
    return {
        "agent": "A087_sync_continuity_preflight",
        "status": "ready_for_owner_device_test" if all(present.values()) else "blocked_missing_sync_assets",
        "required_assets": present,
        "cross_device_verified": False,
        "cloud_write_performed": False,
        "owner_review_required": True,
        "external_actions": 0,
    }


def audit_support_integration() -> dict:
    registry = json.loads((ROOT / "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json").read_text(encoding="utf-8"))
    row = next(item for item in registry["departments"] if item["id"] == "D09")
    return {
        "agent": "A088_community_support_integration_gate",
        "department_mode": row["automationMode"],
        "status": "integration_pending" if row["automationMode"] == "integration_pending" else "owner_review_required",
        "messages_sent": 0,
        "customer_data_read": False,
        "external_actions": 0,
        "owner_review_required": True,
    }


def audit_digital_product_portfolio() -> dict:
    required = {
        "kit-practico-ia-v1": (
            "GUIA_25_PLANTILLAS.md", "MUESTRA_GRATUITA_5_PLANTILLAS.md",
            "FICHA_PRODUCTO_Y_VALIDACION.md",
        ),
        "kit-calendario-editorial-30-dias": (
            "GUIA_CALENDARIO_30_DIAS.md", "MUESTRA_7_IDEAS.md",
            "FICHA_PRODUCTO.md",
        ),
        "kit-procesos-pequenos-negocios": (
            "GUIA_20_PROCESOS.md", "MUESTRA_5_PROCESOS.md",
            "FICHA_PRODUCTO.md",
        ),
    }
    missing = {
        product: [name for name in files
                  if not (ROOT / "products/aula-digital" / product / name).is_file()]
        for product, files in required.items()
    }
    ready = sum(not files for files in missing.values())
    return {
        "agent": "A089_digital_product_portfolio_audit",
        "status": "ready_for_owner_review" if ready == len(required) else "blocked_product_materials_missing",
        "products_expected": len(required),
        "products_ready": ready,
        "missing_files": missing,
        "sales_enabled": False,
        "publishing_authorized": False,
        "owner_review_required": True,
        "budget_eur": 0,
    }



def audit_multi_area_readiness_matrix() -> dict:
    """Summarize real automation modes across all 42 departments without activating permissions."""
    registry = json.loads((ROOT / "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json").read_text(encoding="utf-8"))
    rows = registry.get("departments", [])
    if len(rows) != 42 or len({row.get("id") for row in rows}) != 42:
        raise ValueError("department_automation_registry_invalid")
    counts = {}
    for row in rows:
        mode = row.get("automationMode")
        if not isinstance(mode, str) or not mode:
            raise ValueError("department_automation_mode_invalid")
        counts[mode] = counts.get(mode, 0) + 1
    automated = counts.get("existing_pipeline", 0) + counts.get("scheduled_audit", 0)
    blocked = sum(value for mode, value in counts.items() if mode.startswith("blocked") or mode == "integration_pending")
    return {
        "agent": "A091_multi_area_readiness_matrix",
        "departments_checked": len(rows),
        "automation_modes": dict(sorted(counts.items())),
        "departments_with_existing_or_scheduled_automation": automated,
        "departments_blocked_or_waiting_for_integration": blocked,
        "agent_profiles_activated": 0,
        "permission_changes": 0,
        "external_actions": 0,
        "spending_eur": 0,
        "owner_review_required": True,
    }



def audit_owner_decision_queue() -> dict:
    """Prepare operations review packets using the real registry and evidence audit."""
    from regi_operations_queue import build_operations_queue, write_operations_report
    from regi_registry_evidence_audit import build_report
    catalog = json.loads((ROOT / "preview/v0835/regi-org-catalog-v1.json").read_text(encoding="utf-8"))
    registry = json.loads((ROOT / "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json").read_text(encoding="utf-8"))
    # Separate output directory avoids racing with the existing evidence audit handler.
    evidence = build_report(root=ROOT, out_dir=OUT / "operations-evidence-audit")
    report = build_operations_queue(catalog["departments"], registry["departments"], evidence["departments"])
    write_operations_report(report, OUT)
    return report



def audit_agent_roster_reconciliation() -> dict:
    """Reconcile declared agent counts and map profiles to existing bounded offline handlers."""
    catalog = json.loads((ROOT / "preview/v0835/regi-org-catalog-v1.json").read_text(encoding="utf-8"))
    departments = catalog.get("departments", [])
    profiles = catalog.get("agents", [])
    counts = catalog.get("counts", {})
    if len(departments) != 42 or len({row.get("id") for row in departments}) != 42:
        raise ValueError("department_catalog_invalid")
    if len({row.get("id") for row in profiles}) != len(profiles):
        raise ValueError("agent_profile_ids_not_unique")
    if len(profiles) != counts.get("newAgentProfiles"):
        raise ValueError("new_agent_profile_count_mismatch")
    if counts.get("existingApprovedAgents", 0) + len(profiles) != counts.get("totalAgentProfiles"):
        raise ValueError("total_agent_profile_count_mismatch")

    # Every profile is mapped only to existing, bounded, offline audit handlers.
    # Mapping is descriptive: it does not activate agents, grant permissions, or execute work.
    handler_map = {
        "D01": ["cross_department_coordination", "owner_decision_queue", "department_review_plan"],
        "D02": ["education_topic_plan", "content_queue_review", "accessibility_review",
                "rights_clearance_preflight", "claims_quality_review"],
        "D03": [],
        "D04": ["research_source_triage"],
        "D05": ["channel_metrics_readiness", "digital_product_portfolio"],
        "D06": ["research_source_triage"],
        "D07": ["infrastructure_preflight", "sync_continuity", "zero_cost_policy",
                "skill_registry_audit"],
        "D08": ["zero_cost_policy", "digital_product_readiness"],
        "D09": ["support_triage", "support_integration", "privacy_preflight"],
        "D10": ["automated_income_screen", "research_source_triage"],
        "D11": ["agent_roster_reconciliation", "multi_area_readiness_matrix"],
        "D12": ["education_topic_plan", "automated_income_screen", "content_queue_review",
                "digital_product_portfolio", "research_source_triage"],
        "D13": ["zero_cost_policy"],
        "D14": ["research_source_triage", "skill_registry_audit"],
        "D15": ["education_topic_plan", "localization_quality"],
        "D16": ["content_queue_review", "claims_quality_review"],
        "D17": ["accessibility_review", "rights_clearance_preflight"],
        "D18": ["localization_quality"],
        "D19": ["content_queue_review", "accessibility_review"],
        "D20": ["accessibility_review", "localization_quality"],
        "D21": [],
        "D22": ["claims_quality_review", "localization_quality"],
        "D23": ["claims_quality_review", "channel_metrics_readiness"],
        "D24": ["channel_metrics_readiness"],
        "D25": ["automated_income_screen", "digital_product_readiness"],
        "D26": ["registry_evidence_audit", "project_status_digest"],
        "D27": ["privacy_preflight", "zero_cost_policy"],
        "D28": ["rights_clearance_preflight"],
        "D29": ["infrastructure_preflight", "zero_cost_policy"],
        "D30": ["infrastructure_preflight", "risk_and_blocker_audit"],
        "D31": ["sync_continuity"],
        "D32": ["skill_registry_audit", "cross_department_coordination"],
        "D33": ["skill_registry_audit", "registry_evidence_audit"],
        "D34": ["localization_quality", "education_topic_plan"],
        "D35": ["zero_cost_policy", "digital_product_readiness"],
        "D36": ["project_status_digest", "department_review_plan"],
        "D37": ["skill_registry_audit", "digital_product_readiness"],
        "D38": ["risk_and_blocker_audit", "owner_decision_queue"],
        "D39": ["research_source_triage"],
        "D40": ["content_queue_review", "claims_quality_review"],
        "D41": ["accessibility_review", "sync_continuity"],
        "D42": ["registry_evidence_audit", "owner_decision_queue"],
    }
    mapped = []
    blocked = []
    unmapped = []
    for profile in profiles:
        department_id = profile.get("departmentId")
        handlers = handler_map.get(department_id)
        if handlers is None:
            unmapped.append(profile.get("id"))
            continue
        entry = {
            "agent_id": profile["id"],
            "department_id": department_id,
            "profile_status": profile.get("status"),
            "bounded_handlers": handlers,
        }
        if department_id in {"D03", "D21"}:
            entry["blocker"] = (
                "owner_must_approve_child_audience_and_safety_criteria"
                if department_id == "D03"
                else "adult_safety_review_and_owner_approval_required"
            )
            blocked.append(entry)
        elif handlers:
            mapped.append(entry)
        else:
            unmapped.append(profile.get("id"))

    return {
        "agent": "A093_agent_roster_reconciliation",
        "departments_checked": len(departments),
        "new_profiles_expected": counts.get("newAgentProfiles"),
        "new_profiles_found": len(profiles),
        "existing_approved_profiles_counted_separately": counts.get("existingApprovedAgents", 0),
        "total_profiles_declared": counts.get("totalAgentProfiles"),
        "profile_status_counts": {
            status: sum(profile.get("status") == status for profile in profiles)
            for status in sorted({profile.get("status") for profile in profiles})
        },
        "profiles_mapped_to_bounded_offline_handlers": len(mapped),
        "profiles_blocked_for_owner_decision": len(blocked),
        "profiles_without_handler_mapping": len(unmapped),
        "mapped_profiles": mapped,
        "blocked_profiles": blocked,
        "unmapped_profile_ids": unmapped,
        "agent_profiles_activated": 0,
        "permissions_changed": 0,
        "ai_calls": 0,
        "external_actions": 0,
        "spending_eur": 0,
        "owner_review_required": True,
    }


def audit_agent_handler_coverage() -> dict:
    """Verify every profile-to-handler mapping resolves to an allowlisted offline executor."""
    roster = audit_agent_roster_reconciliation()
    mapped_profiles = roster["mapped_profiles"]
    missing = []
    references = 0
    for profile in mapped_profiles:
        for handler in profile["bounded_handlers"]:
            references += 1
            if handler not in HANDLERS:
                missing.append({
                    "agent_id": profile["agent_id"],
                    "department_id": profile["department_id"],
                    "handler": handler,
                })
    if roster["profiles_without_handler_mapping"] != 0:
        raise ValueError("agent_profile_handler_mapping_incomplete")
    return {
        "agent": "A094_agent_handler_coverage_audit",
        "profiles_checked": roster["new_profiles_found"],
        "profiles_with_bounded_handlers": len(mapped_profiles),
        "profiles_blocked_for_owner_decision": roster["profiles_blocked_for_owner_decision"],
        "handler_references_checked": references,
        "unique_handlers_referenced": len({
            handler for profile in mapped_profiles for handler in profile["bounded_handlers"]
        }),
        "allowlisted_handlers_available": len(HANDLERS),
        "missing_handler_references": missing,
        "status": "coverage_passed" if not missing else "blocked_missing_handler",
        "agent_profiles_activated": 0,
        "permissions_changed": 0,
        "ai_calls": 0,
        "external_actions": 0,
        "spending_eur": 0,
        "owner_review_required": True,
    }


def review_zero_cost_departments(root: Path, rules: dict) -> dict:
    """Perform the D08 and D35 offline reviews using declared project configuration.

    Read only allowlisted public repository settings; no environment variables,
    account endpoints, credentials, or inference. Declared flags are not proof
    of a free quota. Reports are internal review artifacts, not authorization.
    """
    import tomllib
    registry = json.loads((root / "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json").read_text(encoding="utf-8"))
    rows = registry.get("departments", [])
    expected = {"D08": "internal_cost_review", "D35": "free_tier_and_cost_review"}
    for dep, handler in expected.items():
        matches = [row for row in rows if row.get("id") == dep]
        if len(matches) != 1 or matches[0].get("automationMode") != "manual_review" or matches[0].get("handler") != handler:
            raise ValueError("cost_department_scope_invalid:" + dep)
    policy_checks = {
        "zero_budget": type(rules.get("initialBudgetEUR")) is int and rules["initialBudgetEUR"] == 0,
        "paid_and_unverified_services_blocked": rules.get("noPaidServicesOrUnverifiedBilling") is True,
        "external_actions_owner_gated": rules.get("noExternalActionsWithoutSpecificOwnerAuthorization") is True,
    }
    config = tomllib.loads((root / "cloudflare/wrangler.toml").read_text(encoding="utf-8"))
    variables = config.get("vars", {})
    # Do not expose other configuration values or model identifiers.
    def flag(name):
        value = variables.get(name)
        return value if value in ("true", "false") else "missing_or_invalid"
    gemini = flag("REGI_ZERO_COST_CONFIRMED")
    execution = flag("REGI_AGENT_EXECUTION_ENABLED")
    cf_enabled = flag("REGI_CLOUDFLARE_AI_ENABLED")
    cf_free = flag("REGI_CLOUDFLARE_AI_FREE_CONFIRMED")
    providers = []
    for provider, flags, enabled in (
        ("Gemini", {"REGI_ZERO_COST_CONFIRMED": gemini,
                    "REGI_AGENT_EXECUTION_ENABLED": execution}, gemini == "true"),
        ("Cloudflare Workers AI", {"REGI_CLOUDFLARE_AI_ENABLED": cf_enabled,
                                   "REGI_CLOUDFLARE_AI_FREE_CONFIRMED": cf_free},
         cf_enabled == "true" and cf_free == "true"),
    ):
        status = ("configuration_needs_review" if "missing_or_invalid" in flags.values()
                  else "declared_enabled_account_quota_unverified" if enabled
                  else "declared_gate_closed")
        providers.append({"provider": provider, "declared_flags": flags, "status": status,
                          "account_quota_verified": False, "runtime_access_verified": False,
                          "next_step": ("Mantener Gemini deshabilitado hasta verificar cuota y autorización."
                                        if provider == "Gemini" else
                                        "Respetar autorización manual registrada; contrastar plan, cuota y modelo antes de ampliar uso."),
                          "historical_authorization_reference": ("cloudflare/README.md#activación-autorizada-por-el-propietario-26-de-diciembre-de-2026"
                                                                 if provider == "Cloudflare Workers AI" else None)})
    report = {
        "mode": "offline_internal_cost_and_tool_review",
        "departments_reviewed": 2,
        "departments": [
            {"department_id": "D08", "operation": expected["D08"],
             "status": "policy_checks_passed" if all(policy_checks.values()) else "policy_checks_blocked",
             "checks": policy_checks, "budget_eur": rules.get("initialBudgetEUR"),
             "account_spending_verified": False},
            {"department_id": "D35", "operation": expected["D35"], "status": "account_verification_required",
             "providers": providers,
             "declared_enabled_count": sum(row["status"] == "declared_enabled_account_quota_unverified" for row in providers)},
        ],
        "account_quota_verified": False, "runtime_access_verified": False,
        "scheduled_inference_verified": False,
        "scope_note": "Flags de repositorio no acreditan facturación, plan actual ni ejecución programada.",
        "agent_profiles_activated": 0, "permissions_changed": 0,
        "owner_review_required": True, "execution_authorized": False,
        "external_actions": 0, "ai_calls": 0, "spending_eur": 0,
    }
    return report


def audit_zero_cost_policy() -> dict:
    catalog = json.loads((ROOT / "preview/v0835/regi-org-catalog-v1.json").read_text(encoding="utf-8"))
    rules = catalog.get("rules", {})
    passed = (
        rules.get("initialBudgetEUR") == 0
        and rules.get("noPaidServicesOrUnverifiedBilling") is True
        and rules.get("noExternalActionsWithoutSpecificOwnerAuthorization") is True
    )
    review = review_zero_cost_departments(ROOT, rules)
    return {
        "department_cost_review": review,
        "agent": "A090_zero_cost_and_owner_policy_guard",
        "status": "policy_passed" if passed else "blocked_policy_mismatch",
        "budget_eur": rules.get("initialBudgetEUR"),
        "paid_services_blocked": rules.get("noPaidServicesOrUnverifiedBilling") is True,
        "external_actions_owner_gated": rules.get("noExternalActionsWithoutSpecificOwnerAuthorization") is True,
        "secrets_read": False,
        "external_actions": 0,
    }


HANDLERS: dict[str, Callable[[], dict]] = {
    "department_audit": audit_departments,
    "content_queue_review": review_content_queue,
    "registry_evidence_audit": audit_registry_evidence,
    "project_status_digest": audit_project_status,
    "risk_and_blocker_audit": audit_risks_and_blockers,
    "skill_registry_audit": audit_skill_registry,
    "department_review_plan": audit_department_review_plan,
    "research_source_triage": audit_research_sources,
    "automated_income_screen": audit_income_pipeline,
    "education_topic_plan": audit_education_pipeline,
    "infrastructure_preflight": audit_infrastructure_readiness,
    "cross_department_coordination": audit_cross_department_coordination,
    "support_triage": audit_support_triage,
    "privacy_preflight": audit_privacy_preflight,
    "localization_quality": audit_localization_quality,
    "channel_metrics_readiness": audit_channel_metrics_readiness,
    "accessibility_review": audit_accessibility_review,
    "rights_clearance_preflight": audit_rights_clearance_preflight,
    "claims_quality_review": audit_claims_quality_review,
    "digital_product_readiness": audit_digital_product_readiness,
    "sync_continuity": audit_sync_continuity,
    "support_integration": audit_support_integration,
    "digital_product_portfolio": audit_digital_product_portfolio,
    "zero_cost_policy": audit_zero_cost_policy,
    "multi_area_readiness_matrix": audit_multi_area_readiness_matrix,
    "owner_decision_queue": audit_owner_decision_queue,
    "agent_roster_reconciliation": audit_agent_roster_reconciliation,
    "agent_handler_coverage": audit_agent_handler_coverage,
}
# Explicit role ownership for scheduled, bounded offline work. These are assignments,
# not autonomous LLM agents; each operation remains a fixed read-only/report handler.
ROLE_OWNERSHIP = {
    "department_audit": "coordinator",
    "content_queue_review": "content",
    "registry_evidence_audit": "researcher",
    "project_status_digest": "coordinator",
    "risk_and_blocker_audit": "quality",
    "skill_registry_audit": "coordinator",
    "department_review_plan": "coordinator",
    "research_source_triage": "researcher",
    "automated_income_screen": "researcher",
    "education_topic_plan": "content",
    "infrastructure_preflight": "researcher",
    "cross_department_coordination": "coordinator",
    "support_triage": "content",
    "privacy_preflight": "quality",
    "localization_quality": "content",
    "channel_metrics_readiness": "researcher",
    "accessibility_review": "quality",
    "rights_clearance_preflight": "quality",
    "claims_quality_review": "quality",
    "digital_product_readiness": "content",
    "sync_continuity": "researcher",
    "support_integration": "coordinator",
    "digital_product_portfolio": "content",
    "zero_cost_policy": "quality",
    "multi_area_readiness_matrix": "coordinator",
    "owner_decision_queue": "coordinator",
    "agent_roster_reconciliation": "coordinator",
    "agent_handler_coverage": "quality",
}
ROLE_NAMES = ("coordinator", "researcher", "content", "quality")
ROLE_MANDATES = {
    "coordinator": "Coordina en paralelo REGI y Aula Digital. Mantén trazabilidad de los 11 controles de autonomía y prioriza los gates pendientes del ledger vigente: cuota gratuita verificable, inferencia real y sincronización Android-PC. Conserva la evidencia de backup/restauración aislada, no equivale a aceptación física. Revisa PR #183 y PR #184 con una comparación actualizada contra main en cada ciclo; no reutilices cifras de divergencia antiguas y prepara matriz de conflictos sin merge, rebase ni force-push. Separa tareas internas completadas, handoffs preparados y revisión realmente ejecutada por el receptor. D13/microtareas excluidas; no declares autonomía por auditorías offline.",
    "researcher": "Audita las fuentes públicas registradas y actualiza la matriz de disponibilidad con URL, fecha, estado HTTP y límites de cada extracto; no reutilices el recuento 10/13 ni nombres de fuentes fallidas sin verificar el artefacto del ciclo actual. Extrae solo requisitos demostrables de YouTube, Google Search, Instagram, Comisión Europea, AEPD, NIST, Gumroad y Ko-fi. No inventes tarifas, requisitos ni ingresos. Mantén la cuota estimada de 10.000 Neurons/día como referencia no verificada; comprueba el estado real de la cuenta sin consumir inferencia ni activar facturación. Prepara protocolo de backup/restauración y Android-PC, manteniendo cuota Workers AI e inferencia real como no verificadas.",
    "content": "Mantén AULA-027, sus 31 bloques narrativos y 62 subtítulos, los 24 guiones y los tres productos digitales como BORRADORES pendientes de revisión del propietario. Usa la investigación pública 10/13 solo para crear una matriz afirmación-fuente de los contenidos existentes; marca las tres fuentes no recuperadas como pendientes y no rellenes sus huecos por inferencia. Distingue 24 guiones estructurales de vídeos terminados: 0 renderizados, 0 publicados. No abras unidades nuevas, no locutes, no renderices ni publiques/vendas. Coste 0 €.",
    "quality": "Comprueba los fingerprints SHA-256 de los resultados en cada handoff, que los estados permanezcan prepared_not_executed y que ninguna pantalla de seguridad se denomine revisión real de otro agente. Verifica los 28 traspasos, los 11 controles de autonomía, el recuento vigente y los gates bloqueados del ledger, y 0 perfiles activos; no atribuyas a main pruebas de la candidata. Revisa AULA-027, sus 62 subtítulos y los productos en borrador contra fuentes verificables, privacidad, derechos, accesibilidad y claims prudentes. La auditoría offline no activa autonomía ni acredita inferencia real.",
}
ROLE_HANDOFFS = {
    "coordinator": "quality",
    "researcher": "coordinator",
    "content": "quality",
    "quality": "owner_review",
}
PEER_REVIEWERS = {
    "coordinator": "quality",
    "researcher": "quality",
    "content": "researcher",
    "quality": "coordinator",
}

def _result_fingerprint(result: dict) -> str:
    canonical = json.dumps(result, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def _review_result_safety(result: object) -> list[str]:
    if not isinstance(result, dict):
        return ["result_not_structured"]
    findings = []
    external = result.get("external_actions", 0)
    if external is True or (isinstance(external, (int, float)) and external != 0):
        findings.append("external_action_flagged")
    spending = result.get("spending_eur", 0)
    if isinstance(spending, bool) or not isinstance(spending, (int, float)) or spending < 0:
        findings.append("spending_value_invalid")
    elif spending > 0:
        findings.append("spending_not_zero")
    for field in ("publishing_authorized", "message_sent", "deployment_authorized"):
        if result.get(field) is True:
            findings.append(f"{field}_must_remain_false")
    if result.get("owner_review_required") is False:
        findings.append("owner_review_cannot_be_bypassed")
    return sorted(set(findings))

def build_peer_review_queue(events: list[dict]) -> list[dict]:
    """Run a deterministic safety review of completed results; no LLM or external tools."""
    queue = []
    for event in events:
        if event.get("status") != "completed":
            continue
        source_role = event.get("agent_role")
        reviewer = PEER_REVIEWERS.get(source_role)
        if reviewer is None:
            raise ValueError("peer_reviewer_not_allowlisted")
        result = event.get("result")
        findings = _review_result_safety(result)
        queue.append({
            "task_id": event["task_id"],
            "operation": event["operation"],
            "source_role": source_role,
            "reviewer_role": reviewer,
            "result_sha256": _result_fingerprint(result) if isinstance(result, dict) else None,
            "findings": findings,
            "status": "deterministic_safety_screen_passed" if not findings else "deterministic_safety_screen_blocked",
            "review_mode": "deterministic_offline_safety_review",
            "llm_inference_used": False,
            "owner_review_required": True,
            "external_actions": 0,
            "spending_eur": 0,
        })
    return queue

def audit_peer_review_queue(events: list[dict], queue: list[dict]) -> dict:
    completed = {
        event["task_id"]: event
        for event in events
        if event.get("status") == "completed"
    }
    queued_ids = [item.get("task_id") for item in queue]
    errors = []
    if len(queued_ids) != len(set(queued_ids)):
        errors.append("duplicate_peer_review_task")
    if set(queued_ids) != set(completed):
        errors.append("peer_review_coverage_mismatch")
    for item in queue:
        event = completed.get(item.get("task_id"))
        if event is None:
            continue
        result = event.get("result")
        expected_hash = _result_fingerprint(result) if isinstance(result, dict) else None
        if item.get("result_sha256") != expected_hash:
            errors.append("peer_review_result_integrity_mismatch")
        expected_findings = _review_result_safety(result)
        if item.get("findings") != expected_findings:
            errors.append("peer_review_findings_mismatch")
        expected_status = "deterministic_safety_screen_passed" if not expected_findings else "deterministic_safety_screen_blocked"
        if item.get("status") != expected_status:
            errors.append("peer_review_status_mismatch")
        if item.get("reviewer_role") != PEER_REVIEWERS.get(event.get("agent_role")):
            errors.append("peer_reviewer_role_mismatch")
        if item.get("status") not in {"deterministic_safety_screen_passed", "deterministic_safety_screen_blocked"}:
            errors.append("peer_review_status_invalid")
        if item.get("llm_inference_used") is not False:
            errors.append("peer_review_must_be_offline")
        if item.get("owner_review_required") is not True:
            errors.append("peer_review_owner_gate_missing")
        if item.get("external_actions") != 0 or item.get("spending_eur") != 0:
            errors.append("peer_review_cost_or_external_action")
    return {
        "status": "deterministic_safety_screen_validated" if not errors else "deterministic_safety_screen_blocked",
        "completed_tasks": len(completed),
        "reviews_checked": len(queue),
        "errors": sorted(set(errors)),
        "llm_inference_used": False,
        "owner_review_required": True,
        "external_actions": 0,
        "spending_eur": 0,
    }

# Fixed checks consume actual outputs from separate role handlers in the current
# execution. No arbitrary dispatch, fixture data, or stale report files.
COORDINATION_CHECKS = (
    ("department_registry_coverage", "department_audit", "departments_checked",
     "registry_evidence_audit", "departments_checked"),
    ("handler_profile_coverage", "agent_roster_reconciliation", "new_profiles_found",
     "agent_handler_coverage", "profiles_checked"),
    ("mapped_profile_coverage", "agent_roster_reconciliation", "profiles_mapped_to_bounded_offline_handlers",
     "agent_handler_coverage", "profiles_with_bounded_handlers"),
    ("blocked_profile_coverage", "agent_roster_reconciliation", "profiles_blocked_for_owner_decision",
     "agent_handler_coverage", "profiles_blocked_for_owner_decision"),
)

def reconcile_current_results(events: list[dict]) -> dict:
    by_operation = {event["operation"]: event for event in events}
    checks = []
    for name, left, left_key, right, right_key in COORDINATION_CHECKS:
        inputs = [(by_operation.get(left), left_key), (by_operation.get(right), right_key)]
        sources = []
        values = []
        for event, key in inputs:
            if not event or event.get("status") != "completed" or not isinstance(event.get("result"), dict):
                continue
            result = event["result"]
            values.append(result.get(key))
            sources.append({"task_id": event["task_id"], "role": event["agent_role"],
                            "field": key, "value": result.get(key),
                            "result_sha256": _result_fingerprint(result)})
        if len(sources) != 2:
            status = "not_checked_missing_completed_inputs"
        elif any(type(value) is not int or value < 0 for value in values):
            status = "blocked_invalid_count"
        elif values[0] != values[1]:
            status = "blocked_inconsistent_counts"
        else:
            status = "matched"
        checks.append({"check": name, "status": status, "sources": sources})
    blocked = sum(row["status"].startswith("blocked") for row in checks)
    matched = sum(row["status"] == "matched" for row in checks)
    return {"mode": "deterministic_cross_role_result_reconciliation",
            "checks": checks, "matched": matched, "blocked": blocked,
            "not_checked": len(checks) - matched - blocked,
            "owner_review_required": True, "agent_activation": False,
            "external_actions": 0, "ai_calls": 0, "spending_eur": 0,
            "scope_note": "Only compares current offline handler outputs; does not execute receiving agents or verify production."}

# Classify operations by their actual input scope, not by their success counter.
# A successful fixture validates a rule only; it is not operational progress.
FIXTURE_OPERATIONS = frozenset({
    "research_source_triage", "automated_income_screen", "education_topic_plan",
    "infrastructure_preflight", "cross_department_coordination", "support_triage",
    "privacy_preflight", "localization_quality", "channel_metrics_readiness",
    "accessibility_review", "rights_clearance_preflight", "claims_quality_review",
    "digital_product_readiness",
})
REPOSITORY_OPERATIONS = frozenset({
    "department_audit", "content_queue_review", "registry_evidence_audit",
    "project_status_digest", "risk_and_blocker_audit", "skill_registry_audit",
    "department_review_plan", "sync_continuity", "support_integration",
    "digital_product_portfolio", "zero_cost_policy", "multi_area_readiness_matrix",
    "owner_decision_queue", "agent_roster_reconciliation", "agent_handler_coverage",
})


def build_cycle_delivery_report(events: list[dict], registry: list[dict]) -> dict:
    """Derive a per-department review map from this cycle's measured results.

    A task is executed once regardless of how many departments its evidence
    relates to. Fixture successes never count as repository evidence, and
    neither kind enables a profile, clears an integration gate, or permits
    external actions. Only task IDs, status and result hashes are projected.
    """
    if FIXTURE_OPERATIONS & REPOSITORY_OPERATIONS or (
        not set(HANDLERS) <= (FIXTURE_OPERATIONS | REPOSITORY_OPERATIONS)
    ):
        raise ValueError("cycle_operation_scope_unclassified")
    ids = {f"D{i:02d}" for i in range(1, 43)}
    if len(registry) != len(ids) or {row.get("id") for row in registry} != ids:
        raise ValueError("cycle_department_registry_invalid")
    if len({event.get("task_id") for event in events}) != len(events):
        raise ValueError("cycle_duplicate_task_evidence")
    by_operation = {event["operation"]: event for event in events}
    if len(by_operation) != len(events):
        raise ValueError("cycle_duplicate_operation_evidence")
    if not set(by_operation) <= set(HANDLERS):
        raise ValueError("cycle_unknown_operation")
    roster = by_operation.get("agent_roster_reconciliation", {})
    roster_result = roster.get("result", {}) if roster.get("status") == "completed" else {}
    related = {dep: set() for dep in ids}
    for profile in roster_result.get("mapped_profiles", []):
        dep = profile.get("department_id")
        if dep not in ids or not set(profile.get("bounded_handlers", [])) <= set(HANDLERS):
            raise ValueError("cycle_profile_mapping_invalid")
        related[dep].update(profile.get("bounded_handlers", []))
    # These departments have pre-existing profiles and are not represented in
    # mapped_profiles (which covers the 61 new catalog records).
    related["D12"].update(("digital_product_portfolio", "content_queue_review"))
    related["D14"].update(("skill_registry_audit", "research_source_triage"))
    related["D13"].clear()
    def entry(event):
        result = event.get("result")
        completed = event.get("status") == "completed"
        return {
            "task_id": event["task_id"], "operation": event["operation"],
            "status": event["status"],
            "input_scope": ("synthetic_fixture" if event["operation"] in FIXTURE_OPERATIONS
                            else "repository_read_or_report"),
            "result_sha256": _result_fingerprint(result) if completed and isinstance(result, dict) else None,
        }
    tasks = [entry(event) for event in events]
    rows = []
    for row in sorted(registry, key=lambda x: x["id"]):
        dep = row["id"]
        evidence = [entry(by_operation[op]) for op in sorted(related[dep]) if op in by_operation]
        nreal = sum(x["status"] == "completed" and x["input_scope"] == "repository_read_or_report" for x in evidence)
        nfixtures = sum(x["status"] == "completed" and x["input_scope"] == "synthetic_fixture" for x in evidence)
        rows.append({
            "department_id": dep, "automation_mode": row["automationMode"],
            "excluded_by_owner": dep == "D13",
            "related_repository_results": nreal, "related_fixture_tests": nfixtures,
            "related_failed_tasks": sum(x["status"] == "failed" for x in evidence),
            "evidence": evidence,
            "result_scope": "shared_task_evidence_not_department_execution",
            "autonomous_agent_active": False,
        })
    # Reuse the current real operations queue, never a stale artifact or invented
    # fixture. Expose identifiers and review requirements, not raw records.
    queue_event = by_operation.get("owner_decision_queue", {})
    queue_result = queue_event.get("result", {}) if queue_event.get("status") == "completed" else {}
    packets = []
    for item in queue_result.get("queue", []):
        dep = item.get("department_id")
        if dep not in ids or dep == "D13" or item.get("execution_authorized") is not False:
            raise ValueError("cycle_unsafe_review_packet")
        packets.append({
            "department_id": dep, "priority": item["priority"],
            "review_kind": item["review_kind"], "review_role": item["review_role"],
            "next_step": item["next_step"],
            "acceptance_criteria": item["acceptance_criteria"],
            "state": "prepared_not_executed", "source_task_id": queue_event["task_id"],
            "execution_authorized": False,
        })
    if len({x["department_id"] for x in packets}) != len(packets):
        raise ValueError("cycle_duplicate_review_packet")
    return {
        "mode": "bounded_cycle_delivery_evidence",
        "tasks_completed_repository_scope": sum(x["status"] == "completed" and x["input_scope"] == "repository_read_or_report" for x in tasks),
        "tasks_completed_fixture_scope": sum(x["status"] == "completed" and x["input_scope"] == "synthetic_fixture" for x in tasks),
        "tasks_failed": sum(x["status"] == "failed" for x in tasks),
        "unique_tasks": len(tasks), "task_evidence": tasks,
        "departments_reported": len(rows), "department_evidence": rows,
        "review_packets_prepared": len(packets), "review_packets": packets,
        "agent_profiles_activated": 0, "ai_calls": 0, "external_actions": 0, "spending_eur": 0,
        "limitations": ["Fixture tests do not establish real-world results.",
                        "Department links reuse shared task evidence; do not sum them as additional executions.",
                        "Review packets are prepared, not executed; no permission is granted."],
    }


def build_handoff_queue(events: list[dict]) -> list[dict]:
    """Prepare explicit review handoffs; never executes the receiving role."""
    queue = []
    for event in events:
        if event.get("status") != "completed":
            continue
        source_role = event.get("agent_role")
        destination = ROLE_HANDOFFS.get(source_role)
        if destination is None:
            raise ValueError("handoff_role_not_allowlisted")
        queue.append({
            "task_id": event["task_id"],
            "operation": event["operation"],
            "from_role": source_role,
            "to_role": destination,
            "status": "prepared_not_executed",
            "result_attached": True,
            "result_sha256": _result_fingerprint(event.get("result")) if isinstance(event.get("result"), dict) else None,
            "owner_review_required": True,
            "external_actions": 0,
            "spending_eur": 0,
        })
    return queue

def audit_handoff_queue(events: list[dict], queue: list[dict]) -> dict:
    """Check that every completed task has one safe, correctly routed review handoff."""
    completed = {
        event["task_id"]: event
        for event in events
        if event.get("status") == "completed"
    }
    queued_ids = [item.get("task_id") for item in queue]
    errors = []
    if len(queued_ids) != len(set(queued_ids)):
        errors.append("duplicate_handoff_task")
    if set(queued_ids) != set(completed):
        errors.append("handoff_coverage_mismatch")
    for item in queue:
        event = completed.get(item.get("task_id"))
        if event is None:
            continue
        if item.get("from_role") != event.get("agent_role"):
            errors.append("handoff_source_role_mismatch")
        if item.get("to_role") != ROLE_HANDOFFS.get(event.get("agent_role")):
            errors.append("handoff_destination_mismatch")
        expected_hash = _result_fingerprint(event.get("result")) if isinstance(event.get("result"), dict) else None
        if item.get("result_sha256") != expected_hash:
            errors.append("handoff_result_integrity_mismatch")
        if item.get("status") != "prepared_not_executed":
            errors.append("handoff_must_not_auto_execute")
        if item.get("owner_review_required") is not True:
            errors.append("handoff_owner_review_required")
        if item.get("external_actions") != 0 or item.get("spending_eur") != 0:
            errors.append("handoff_cost_or_external_action")
    return {
        "status": "handoff_queue_validated" if not errors else "handoff_queue_blocked",
        "completed_tasks": len(completed),
        "handoffs_checked": len(queue),
        "errors": sorted(set(errors)),
        "receiving_roles_executed": False,
        "owner_review_required": True,
        "external_actions": 0,
        "spending_eur": 0,
    }

def build_agent_orders(normalized_tasks: list[tuple[str, str]]) -> list[dict]:
    """Create explicit, bounded work orders for REGI's four internal roles."""
    if any(operation not in ROLE_OWNERSHIP for _, operation in normalized_tasks):
        raise ValueError("agent_order_operation_not_allowlisted")
    orders = []
    for role in ROLE_NAMES:
        assigned = [
            {"task_id": task_id, "operation": operation}
            for task_id, operation in normalized_tasks
            if ROLE_OWNERSHIP[operation] == role
        ]
        orders.append({
            "role": role,
            "instruction": ROLE_MANDATES[role],
            "assigned_tasks": assigned,
            "execution_scope": "fixed_offline_read_only_handlers",
            "llm_inference_used": False,
            "external_actions": 0,
            "spending_eur": 0,
            "owner_review_required": True,
        })
    return orders

PLAN = (
    {"task_id": "REGI-INT-001", "operation": "department_audit"},
    {"task_id": "REGI-INT-002", "operation": "content_queue_review"},
    {"task_id": "REGI-INT-003", "operation": "registry_evidence_audit"},
    {"task_id": "REGI-INT-004", "operation": "project_status_digest"},
    {"task_id": "REGI-INT-005", "operation": "risk_and_blocker_audit"},
    {"task_id": "REGI-INT-006", "operation": "skill_registry_audit"},
    {"task_id": "REGI-INT-007", "operation": "department_review_plan"},
    {"task_id": "REGI-INT-008", "operation": "research_source_triage"},
    {"task_id": "REGI-INT-009", "operation": "automated_income_screen"},
    {"task_id": "REGI-INT-010", "operation": "education_topic_plan"},
    {"task_id": "REGI-INT-011", "operation": "infrastructure_preflight"},
    {"task_id": "REGI-INT-012", "operation": "cross_department_coordination"},
    {"task_id": "REGI-INT-013", "operation": "support_triage"},
    {"task_id": "REGI-INT-014", "operation": "privacy_preflight"},
    {"task_id": "REGI-INT-015", "operation": "localization_quality"},
    {"task_id": "REGI-INT-016", "operation": "channel_metrics_readiness"},
    {"task_id": "REGI-INT-017", "operation": "accessibility_review"},
    {"task_id": "REGI-INT-018", "operation": "rights_clearance_preflight"},
    {"task_id": "REGI-INT-019", "operation": "claims_quality_review"},
    {"task_id": "REGI-INT-020", "operation": "digital_product_readiness"},
    {"task_id": "REGI-INT-021", "operation": "sync_continuity"},
    {"task_id": "REGI-INT-022", "operation": "support_integration"},
    {"task_id": "REGI-INT-023", "operation": "digital_product_portfolio"},
    {"task_id": "REGI-INT-024", "operation": "zero_cost_policy"},
    {"task_id": "REGI-INT-025", "operation": "multi_area_readiness_matrix"},
    {"task_id": "REGI-INT-026", "operation": "owner_decision_queue"},
    {"task_id": "REGI-INT-027", "operation": "agent_roster_reconciliation"},
    {"task_id": "REGI-INT-028", "operation": "agent_handler_coverage"},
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
        if operation not in HANDLERS:
            raise ValueError("execution_operation_not_allowlisted")
        if operation in seen_operations:
            raise ValueError("execution_operation_duplicate")
        seen.add(task_id)
        seen_operations.add(operation)
        normalized.append((task_id, operation))

    if any(
        operation not in ROLE_OWNERSHIP or ROLE_OWNERSHIP[operation] not in ROLE_NAMES
        for _, operation in normalized
    ):
        raise ValueError("agent_role_ownership_incomplete")

    OUT.mkdir(parents=True, exist_ok=True)
    identity = run_id or os.environ.get("GITHUB_RUN_ID", "local")
    if not isinstance(identity, str) or not identity or len(identity) > 100:
        raise ValueError("execution_run_id_invalid")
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
                     "agent_role": ROLE_OWNERSHIP[operation], "status": "completed", "started_at_utc": started,
                     "finished_at_utc": utc_now(), "result": result}
            append_event(event)
            return event
        except Exception as exc:  # Fail closed; do not retry automatically.
            event = {"run_id": identity, "task_id": task_id, "operation": operation,
                     "agent_role": ROLE_OWNERSHIP[operation], "status": "failed", "started_at_utc": started,
                     "finished_at_utc": utc_now(), "error_type": type(exc).__name__}
            append_event(event)
            return event

    # At most three fixed read/check/report jobs run concurrently; output paths are separate.
    with ThreadPoolExecutor(max_workers=min(3, len(normalized)), thread_name_prefix="regi-internal") as pool:
        futures = [pool.submit(run_one, task_id, operation) for task_id, operation in normalized]
        events = [future.result() for future in futures]

    # Start/completion checkpoints were appended and fsynced by each worker.
    role_summary = {
        role: {
            "tasks_total": sum(ROLE_OWNERSHIP[operation] == role for _, operation in normalized),
            "tasks_completed": sum(
                event["agent_role"] == role and event["status"] == "completed" for event in events
            ),
            "tasks_failed": sum(
                event["agent_role"] == role and event["status"] == "failed" for event in events
            ),
        }
        for role in ROLE_NAMES
    }
    agent_orders = build_agent_orders(normalized)
    handoff_queue = build_handoff_queue(events)
    handoff_audit = audit_handoff_queue(events, handoff_queue)
    if handoff_audit["status"] != "handoff_queue_validated":
        raise RuntimeError("internal_handoff_audit_failed")
    peer_review_queue = build_peer_review_queue(events)
    peer_review_audit = audit_peer_review_queue(events, peer_review_queue)
    if peer_review_audit["status"] != "deterministic_safety_screen_validated":
        raise RuntimeError("internal_peer_review_audit_failed")
    coordination = reconcile_current_results(events)
    registry = json.loads((ROOT / "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json").read_text(encoding="utf-8"))
    delivery_report = build_cycle_delivery_report(events, registry["departments"])
    # Only a complete, successful cycle triggers owner-authorized fixed review
    # jobs; partial/failed plans never imply activation.
    profile_reviews = {"mode": "not_run_incomplete_cycle", "unique_profile_review_jobs_executed": 0,
                       "review_jobs_passed": 0, "review_jobs_failed": 0, "results": []}
    if len(normalized) == len(PLAN) and all(e["status"] == "completed" for e in events):
        from regi_profile_reviewers import run_profile_reviews
        catalog = json.loads((ROOT / "preview/v0835/regi-org-catalog-v1.json").read_text(encoding="utf-8"))
        ledger = json.loads((ROOT / "agents/REGI_AUTONOMY_EVIDENCE_LEDGER.json").read_text(encoding="utf-8"))
        profile_reviews = run_profile_reviews(root=ROOT, run_id=identity, expected_tasks=normalized,
            events=events, delivery=delivery_report, handoffs=handoff_queue, peer_reviews=peer_review_queue,
            catalog=catalog, ledger=ledger)
    summary = {"worker": "REGI_BOUNDED_INTERNAL_EXECUTOR",
               "cycle_delivery_evidence": delivery_report,
               "profile_review_execution": profile_reviews, "run_id": identity,
               "agent_role_summary": role_summary,
               "agent_orders": agent_orders,
               "handoff_queue": handoff_queue,
               "handoff_queue_status": "prepared_not_executed",
               "handoff_audit": handoff_audit,
               "peer_review_queue": peer_review_queue,
               "peer_review_audit": peer_review_audit,
               "cross_role_result_reconciliation": coordination,
               "deterministic_safety_screen_status": "deterministic_offline_policy_check_only",
               "tasks_total": len(events),
               "tasks_completed": sum(e["status"] == "completed" for e in events),
               "tasks_failed": sum(e["status"] == "failed" for e in events),
               "external_actions": 0, "ai_calls": 0, "spending_eur": 0,
               "events": events}
    (OUT / "regi-internal-execution-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if coordination["blocked"]:
        raise RuntimeError("internal_cross_role_reconciliation_failed")
    if profile_reviews["review_jobs_failed"]:
        raise RuntimeError("internal_profile_review_failed")
    if summary["tasks_failed"]:
        raise RuntimeError("internal_execution_task_failed")
    return summary

if __name__ == "__main__":
    try:
        result = execute()
        print(f"REGI bounded executor: {result['tasks_completed']}/{result['tasks_total']} internal tasks completed")
        reviewers = result["profile_review_execution"]
        print(f"REGI bounded profile reviewers: {reviewers['review_jobs_passed']}/{reviewers['unique_profile_review_jobs_executed']} passed; autonomous agents activated: 0")
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"REGI executor blocked safely: {exc}", file=sys.stderr)
        raise SystemExit(1)
