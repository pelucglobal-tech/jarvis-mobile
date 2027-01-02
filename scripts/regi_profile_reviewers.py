"""Owner-authorized bounded reviewer pilot: deterministic, no network/AI.

The eighteen fixed jobs are associated with real catalogue profile IDs. Each runs
once after a complete internal cycle; it reads only repository assets and that
cycle's result evidence. This does not activate persistent agent permissions.
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

PROFILES = {
    "A024": ("D07", "architecture_assets"),
    "A025": ("D07", "task_and_result_integrity"),
    "A026": ("D07", "security_and_scope"),
    "A027": ("D07", "recovery_evidence"),
    "A028": ("D07", "budget_and_provider_limits"),
    "A052": ("D33", "handoff_and_review_quality"),
    "A009": ("D02", "subtitle_draft_review"),
    "A010": ("D02", "editorial_release_gate_review"),
    "A017": ("D04", "curated_source_queue_review"),
    "A061": ("D42", "department_evidence_reconciliation"),
    "A044": ("D25", "product_integrity_review"),
    "A047": ("D28", "rights_evidence_review"),
    "A060": ("D41", "ux_accessibility_review"),
    "A033": ("D11", "profile_permission_inventory"),
    "A051": ("D32", "workflow_scope_review"),
    "A045": ("D26", "checkpoint_documentary_review"),
    "A055": ("D36", "milestone_dependency_review"),
    "A057": ("D38", "corpus_integrity_recovery_review"),
}
ASSETS = (
    "index.html", "preview/v0835/index.html", "preview/v0835/regi-cloud-sync-ui.js",
    "preview/v0835/manifest.webmanifest", "preview/v0835/sw.js",
)
ZERO_FLAGS = {"external_actions", "spending_eur", "budget_eur", "ai_calls",
              "permissions_changed", "permission_changes", "agent_profiles_activated"}
FALSE_FLAGS = {"publishing_authorized", "deployment_authorized", "execution_authorized",
               "secrets_read", "cloud_write_performed", "sales_enabled", "message_sent"}

def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()

def walk_flags(value):
    """Report codes only, not the raw input or content of a result."""
    if isinstance(value, list):
        return [finding for item in value for finding in walk_flags(item)]
    if not isinstance(value, dict):
        return []
    found=[]
    for key, child in value.items():
        if key in ZERO_FLAGS and not (child is False or type(child) in (int,float) and child == 0):
            found.append("nonzero_or_unverified_" + key)
        if key in FALSE_FLAGS and child is not False:
            found.append("unsafe_" + key)
        found.extend(walk_flags(child))
    return sorted(set(found))

def run_profile_reviews(*, root: Path, run_id: str, expected_tasks, events,
                        delivery, handoffs, peer_reviews, catalog, ledger):
    """Execute fixed per-profile reviewer functions; no permission mutation.

    Only completed full cycles may call this entrypoint. Calls share current
    outputs, so review results are deterministic cross-checks, not independent
    model opinions or independent production monitoring.
    """
    from regi052_profile_permissions import reviewer_identity_checks, inventory_review
    if not reviewer_identity_checks(catalog,PROFILES):
        raise ValueError("reviewer_registry_identity_or_permissions_invalid")
    profiles={p["id"]:p for p in catalog["agents"]}
    by_operation={e["operation"]:e for e in events}
    by_id={e["task_id"]:e for e in events}
    expected=dict(expected_tasks)
    if len(expected)!=28 or len(by_id)!=28 or len(by_operation)!=28:
        raise ValueError("reviewer_full_cycle_required")
    for profile_id,(department,_) in PROFILES.items():
        profile=profiles.get(profile_id,{})
        if (profile.get("departmentId")!=department
            or profile.get("status")!="registered_not_active"
            or not profile.get("permissions")
            or any(v is not False for v in profile["permissions"].values())):
            raise ValueError("reviewer_catalog_permission_scope_invalid")
    def result(operation): return by_operation[operation]["result"]
    def architecture():
        expected_assets=result("sync_continuity").get("required_assets",{})
        files={path:(root/path).is_file() for path in ASSETS}
        return {"asset_manifest_exact": set(expected_assets)==set(ASSETS),
                "repository_assets_exist": all(files.values()),
                "preflight_agrees_with_files": expected_assets==files}, ["sync_continuity"]
    def integrity():
        task_rows=delivery["task_evidence"]
        refs={item["task_id"]:item for item in task_rows}
        return {"task_ids_match_plan": set(by_id)==set(expected),
                "operations_match_plan": all(by_id[k]["operation"]==op for k,op in expected.items()),
                "all_terminal_completed": all(e["status"]=="completed" for e in events),
                "scope_counts_reconcile": delivery["tasks_completed_repository_scope"]+delivery["tasks_completed_fixture_scope"]==28,
                "all_evidence_hashes_match": set(refs)==set(by_id) and all(refs[k]["result_sha256"]==digest(e["result"]) for k,e in by_id.items())}, sorted(by_operation)
    def security():
        findings=sorted(set(finding for e in events for finding in walk_flags(e["result"])))
        return {"no_unsafe_result_flags": not findings,
                "handoffs_no_external_actions": all(h["external_actions"]==0 and h["spending_eur"]==0 for h in handoffs),
                "all_review_results_owner_gated": all(p.get("owner_review_required") is True for p in peer_reviews)}, sorted(by_operation)
    def recovery():
        r=result("sync_continuity");gates=ledger["gates"];backup=gates["backup_restore_verified"]
        return {"local_recovery_assets_ready": r.get("status")=="ready_for_owner_device_test",
                "isolated_restore_evidence_recorded": backup.get("verified") is True and isinstance(backup.get("evidence_ref"),str) and bool(backup.get("verified_at")),
                "not_claiming_physical_acceptance": gates["android_pc_sync_verified"]["verified"] is False and r.get("cross_device_verified") is False,
                "no_cloud_write": r.get("cloud_write_performed") is False}, ["sync_continuity"]
    def cost():
        r=result("zero_cost_policy");review=r.get("department_cost_review",{})
        return {"budget_declared_zero": type(r.get("budget_eur")) is int and r["budget_eur"]==0,
                "paid_services_remain_blocked": r.get("paid_services_blocked") is True,
                "external_owner_gate_intact": r.get("external_actions_owner_gated") is True,
                "account_quota_not_claimed": review.get("account_quota_verified") is False,
                "scheduled_inference_not_claimed": review.get("scheduled_inference_verified") is False,
                "no_secrets_read": r.get("secrets_read") is False}, ["zero_cost_policy"]
    def quality():
        h={x["task_id"]:x for x in handoffs};p={x["task_id"]:x for x in peer_reviews}
        return {"unique_handoffs_cover_tasks": len(h)==len(handoffs)==28 and set(h)==set(by_id),
                "unique_peer_reviews_cover_tasks": len(p)==len(peer_reviews)==28 and set(p)==set(by_id),
                "peer_screen_results_pass": all(row.get("status")=="deterministic_safety_screen_passed" for row in peer_reviews),
                "handoffs_not_mislabeled_as_executed": all(row.get("status")=="prepared_not_executed" for row in handoffs),
                "handoff_hashes_match": set(h)==set(by_id) and all(h[k]["result_sha256"]==digest(e["result"]) for k,e in by_id.items())}, sorted(by_operation)
    handlers={"architecture_assets":architecture,"task_and_result_integrity":integrity,
              "security_and_scope":security,"recovery_evidence":recovery,
              "budget_and_provider_limits":cost,"handoff_and_review_quality":quality}
    from regi029_aula_review import subtitle_review, editorial_review
    from regi029_source_review import source_review
    from regi029_department_review import department_review
    from regi044_product_review import product_review
    from regi046_rights_review import rights_review
    from regi048_ux_review import ux_review
    from regi054_workflow_review import workflow_review
    from regi086_corpus_recovery import recovery_review
    from regi092_document_review import document_review
    from regi094_planning_review import planning_review
    planning_ops=["project_status_digest","risk_and_blocker_audit","owner_decision_queue","sync_continuity"]
    extra_handlers = {
        "milestone_dependency_review": (lambda: planning_review(root,{op:result(op) for op in planning_ops},ledger), planning_ops),
        "checkpoint_documentary_review": (lambda: document_review(root,result("registry_evidence_audit")), ["registry_evidence_audit"]),
        "corpus_integrity_recovery_review": (lambda: recovery_review(root,result("risk_and_blocker_audit")), ["risk_and_blocker_audit"]),
        "workflow_scope_review": (lambda: workflow_review(root), ["registry_evidence_audit"]),
        "profile_permission_inventory": (lambda: inventory_review(root,catalog,PROFILES,result("department_audit"),result("agent_roster_reconciliation")), ["department_audit","agent_roster_reconciliation"]),
        "ux_accessibility_review": (lambda: ux_review(root, result("accessibility_review")), ["accessibility_review"]),
        "rights_evidence_review": (lambda: rights_review(root, result("rights_clearance_preflight")), ["rights_clearance_preflight"]),
        "product_integrity_review": (lambda: product_review(root, result("digital_product_portfolio")), ["digital_product_portfolio"]),
        "subtitle_draft_review": (lambda: subtitle_review(root), ["content_queue_review"]),
        "editorial_release_gate_review": (lambda: editorial_review(root), ["content_queue_review"]),
        "curated_source_queue_review": (lambda: source_review(root), ["research_source_triage"]),
        "department_evidence_reconciliation": (lambda: department_review(events, delivery), sorted(by_operation)),
    }
    def execute_one(profile_id):
        department,task=PROFILES[profile_id]
        started=datetime.now(timezone.utc).isoformat()
        details={}
        try:
            if task in extra_handlers:
                action, operations = extra_handlers[task]
                checks, details = action()
            else:
                checks,operations=handlers[task]()
            status="review_passed" if checks and all(v is True for v in checks.values()) else "review_failed"
            evidence_ids=sorted(by_operation[op]["task_id"] for op in operations)
        except Exception as exc:
            checks={"review_handler_completed":False}
            status="review_failed";evidence_ids=[];details={}
        return {"profile_id":profile_id,"department_id":department,"review_task":task,
                "status":status,"checks":checks,"input_task_ids":evidence_ids,
                "review_input_scope": ("curated_repository_sources_offline" if task=="curated_source_queue_review"
                    else "public_repository_lesson_and_draft_assets" if task in ("subtitle_draft_review","editorial_release_gate_review")
                    else "public_repository_product_integrity_and_cycle_portfolio_evidence" if task=="product_integrity_review"
                    else "public_repository_draft_rights_declarations_and_fixture_blocker" if task=="rights_evidence_review"
                    else "actual_public_ui_source_static_checks_and_fixture_scope" if task=="ux_accessibility_review"
                    else "actual_catalogue_and_reviewer_registry_identity_scope" if task=="profile_permission_inventory"
                    else "actual_versioned_workflow_scope_and_permission_review" if task=="workflow_scope_review"
                    else "pinned_documentary_chain_and_supervised_synthetic_checkpoint" if task=="checkpoint_documentary_review"
                    else "current_repository_milestones_and_review_only_dependencies" if task=="milestone_dependency_review"
                    else "actual_curated_corpus_and_fictional_cli_recovery_rehearsal" if task=="corpus_integrity_recovery_review"
                    else "current_cycle_repository_assets_and_result_evidence"),
                "review_details":details, "review_output_sha256":digest({"checks": checks, "details": details}),"started_at_utc":started,
                "finished_at_utc":datetime.now(timezone.utc).isoformat(),
                "activation_scope":"this_cycle_only_read_only_repository_and_result_evidence",
                "profile_permissions_changed":False,"persistent_agent_activation":False,
                "ai_calls":0,"external_actions":0,"spending_eur":0}
    with ThreadPoolExecutor(max_workers=3,thread_name_prefix="regi-profile-review") as pool:
        results=list(pool.map(execute_one,PROFILES))
    return {"run_id":run_id,"mode":"bounded_deterministic_profile_reviewers",
            "unique_profile_review_jobs_executed":len(results),
            "review_jobs_passed":sum(r["status"]=="review_passed" for r in results),
            "review_jobs_failed":sum(r["status"]=="review_failed" for r in results),
            "results":results,"autonomous_agents_activated":0,"permissions_changed":0,
            "ai_calls":0,"external_actions":0,"spending_eur":0,
            "scope_note":"Eighteen separate fixed reviewer functions executed after the original 28 jobs; review passed means the checks completed, not editorial approval, source re-verification, independent department execution or persistent agents."}
