"""A055 D36: reconcile current milestone dependencies, without scheduling or authorizing."""
import hashlib
import json
from pathlib import Path
from regi_autonomy_readiness import audit, REQUIRED_GATES
from regi_project_status_digest import project_status, risk_audit, BATCHES

PLAN = "governance/REGI_AUTONOMY_BUILD_PLAN_V1_2026-12-14.md"
REGISTRY = "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json"
CATALOG = "preview/v0835/regi-org-catalog-v1.json"
LEDGER = "agents/REGI_AUTONOMY_EVIDENCE_LEDGER.json"
IDS = {f"D{i:02}" for i in range(1,43)}
EXPECTED_MILESTONES = {
    "M1": "present", "M2": "present",
    "M3": "backend_read_write_test_passed_cross_device_validation_pending",
    "M4": "provider_disabled_until_zero_cost_quota_verified_mobile_validation_pending",
    "M5": "blocked_until_separate_authorization",
    "M6": "blocked_until_explicit_owner_approval",
}
DEPENDENCIES = {
    "M3": ("backup_restore_verified","android_pc_sync_verified"),
    "M4": ("live_model_quota_verified","live_inference_verified"),
    "M5": REQUIRED_GATES,
}
def read(root, rel):
    path=root/rel
    if path.resolve()!=path.absolute() or not path.is_file() or path.stat().st_size>500_000:
        raise ValueError("unsafe_planning_source")
    data=path.read_bytes()
    if len(data)>500_000:
        raise ValueError("oversized_planning_source")
    return data

def exact(a,b):
    return json.dumps(a,sort_keys=True,allow_nan=False)==json.dumps(b,sort_keys=True,allow_nan=False)

def reconcile(catalog,registry,ledger,plan,status,risk,cycle):
    regs=registry["departments"]
    cats=catalog["departments"]
    modes={r["id"]:r["automationMode"] for r in regs}
    status_rows=status["milestones"]
    milestone_status={m["id"]:m["status"] for m in status_rows}
    gates=audit(ledger)
    gate_status={g["gate"]:g["status"] for g in gates["gates"]}
    unmet={m:[g for g in deps if gate_status[g]!="evidence_recorded"] for m,deps in DEPENDENCIES.items()}
    risk_ids={r["id"] for r in risk["risks"]}
    queue=cycle["owner_decision_queue"]
    rows=queue["queue"]
    blocked={d for d,mode in modes.items() if mode.startswith("blocked") or mode=="integration_pending"}-{"D13"}
    manual={d for d,mode in modes.items() if mode=="manual_review"}-{"D13"}
    pending=blocked|manual
    qmap={r["department_id"]:r for r in rows}
    ledger_shape=all(type(x.get("verified")) is bool and
        (x["verified"] or x.get("verified_at") is None) for x in ledger["gates"].values())
    sync=cycle["sync_continuity"]
    checks={
        "actual_catalogue_and_registry_ids_exact":len(regs)==len(cats)==42 and set(modes)=={r["id"] for r in cats}==IDS,
        "d13_d31_exclusion_and_d36_schedule_intact":modes.get("D13")=="manual_review" and next(r for r in regs if r["id"]=="D13")["trigger"]=="disabled_by_owner_priority" and next(r for r in regs if r["id"]=="D13")["handler"]=="excluded_manual_microtasks" and modes.get("D31")=="blocked_integration"
            and modes.get("D36")=="scheduled_audit" and next(r for r in regs if r["id"]=="D36")["handler"]=="project_status_digest",
        "historical_plan_requirements_present":all(phrase in plan for phrase in (
            "### Hito A", "### Hito B", "### Hito C", "### Hito D",
            "Criterios para declarar el primer agente supervisor activo",
            "Cuenta y plan Free confirmados", "Inferencia Workers AI verificada",
            "sincronización entre dos dispositivos", "aprobación del propietario",
            "PELUC KIDS queda bloqueado")),
        "current_status_reconciled":exact(cycle["project_status_digest"],{k:status[k] for k in (
            "departments_registered","content_batches_present","shorts_in_registered_batches")}),
        "current_risk_reconciled":exact(cycle["risk_and_blocker_audit"],{"risks_total":len(risk["risks"]),
            "high":risk["counts"]["high"],"medium":risk["counts"]["medium"]}),
        "milestones_exact_and_no_runtime_claim":len(status_rows)==6 and milestone_status==EXPECTED_MILESTONES
            and status["runtime_success_claimed"] is False and exact(status["agent_profiles_active"],0),
        "gate_schema_and_dependency_status":ledger_shape and set(gate_status)==set(REQUIRED_GATES)
            and gates["autonomy_enabled"] is False and gates["owner_review_required"] is True,
        "sync_pending_not_disguised_as_completion":bool(unmet["M3"]) and "android_pc_sync_verified" in unmet["M3"]
            and sync["cross_device_verified"] is False and sync["cloud_write_performed"] is False and "SYNC-001" in risk_ids,
        "inference_quota_pending_and_supervisor_not_approved":set(unmet["M4"])==set(DEPENDENCIES["M4"])
            and bool(unmet["M5"]) and {"AI-001","AGENTS-001","COST-001","EXT-001"}<=risk_ids,
        "review_queue_matches_blocked_and_manual_departments":len(rows)==len(qmap) and set(qmap)==pending
            and all(row["automation_mode"]==modes[d] and row["execution_authorized"] is False for d,row in qmap.items())
            and all(qmap[d]["review_kind"]==("owner_decision" if modes[d] in ("blocked_owner_decision","blocked_owner_approval") else
                    "integration_preflight" if d in blocked else "internal_review") for d in pending),
        "queue_gates_and_scope_preserved":queue["excluded_department_ids"]==["D13"]
            and queue["execution_authorized"] is False and queue["runtime_success_verified"] is False
            and exact(queue["queue_items"],len(rows)) and all(exact(queue["priority_"+str(i)+"_"+key],sum(r["priority"]==i for r in rows))
                 for i,key in ((1,"owner_decisions"),(2,"integrations"),(3,"manual_reviews"))),
    }
    notes=[]
    if milestone_status.get("M4","").startswith("provider_disabled") and "manual" in ledger["gates"]["live_model_quota_verified"].get("reason",""):
        notes.append("M4_legacy_disabled_label_vs_recorded_manual_configuration_not_live_verified")
    details={"milestones_reported":6,"planning_wording_discrepancies":notes,"milestones_repository_present":["M1","M2"],
             "milestone_pending_dependencies":unmet,"owner_approval_still_required":["M5","M6"],
             "ledger_gates_with_recorded_evidence":gates["gates_evidence_recorded"],
             "ledger_gates_pending":gates["gates_blocked"],
             "dependency_review_departments":sorted(blocked),"review_queue_items":len(rows),
             "dates_committed":0,"live_evidence_reverified":False,"runtime_success_verified":False,
             "execution_authorized":False,"persistent_agent_activation":False,
             "external_actions":0,"ai_calls":0,"spending_eur":0}
    return checks,details

def planning_review(root, cycle, ledger):
    try:
        # Fixed, versioned paths; no mutable output files or remote references read.
        paths=(PLAN,REGISTRY,CATALOG,LEDGER,*BATCHES)
        raw={p:read(root,p) for p in paths}
        disk_ledger=json.loads(raw[LEDGER])
        if not exact(disk_ledger,ledger):
            raise ValueError("cycle_ledger_mismatch")
        status=project_status(root=root)
        risk=risk_audit(root=root)
        checks,details=reconcile(json.loads(raw[CATALOG]),json.loads(raw[REGISTRY]),
                                disk_ledger,raw[PLAN].decode(),status,risk,cycle)
        checks["sources_unchanged_during_review"]=all(read(root,p)==b for p,b in raw.items())
        checks["six_batch_sources_reconciled"]=len(status["content_batches"])==len(BATCHES)==6 and all(
            row["file"]==p and row["status"]=="present" and row["shorts"]==len(json.loads(raw[p])["items"])
            for p,row in zip(BATCHES,status["content_batches"]))
        details["source_hashes"]={p:hashlib.sha256(b).hexdigest() for p,b in raw.items()}
        return checks,details
    except (ValueError,OSError,KeyError,TypeError):
        return {"planning_evidence_consistent":False},{"execution_authorized":False,"runtime_success_verified":False}
