"""A045: independently reconcile the pinned 071 documentary evidence and 090 rehearsal."""
import hashlib
import json
from pathlib import Path
import stat

ORIGINS = {
    "governance/REGI_071_DEMO.json": "e567950a57d0e0ed720f90f2a273d9a108fca9f77851b5fd4141551093051104",
    "governance/REGI_071_RECUPERACION_COLA_OFFLINE.md": "df797df722a8d8d69d386e16baa273e086b0464d5a91d78ec3d2f1f9531b19b7",
    "scripts/regi071_checkpoint.py": "88c8ad0fd4b9c3c3d162816398bdb8fc63589f34247809b86b53d7e539b9aef6",
    "scripts/regi071_demo.py": "dcda48348c3a6de35dbf515fd8686bac764d461093b27ed389ee299b8a15cd2b",
    "scripts/test_regi071_checkpoint.py": "795d3c3589ca37582733d3440a69224a7e2920fa8e5fb3f62ede1e9a10ac90fa",
}
SUPERVISOR = "scripts/regi090_supervisor.py"
SUPERVISOR_SHA = "d7dcd2c9f62184e1969fb531e11c4106df3c45a3ff60efc641bea554cc2772c4"
DEMO = "governance/REGI_071_DEMO.json"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

def read_pinned(root, rel, expected):
    path = root / rel
    if path.resolve() != path.absolute():
        raise ValueError("linked_document")
    s = path.lstat()
    if not stat.S_ISREG(s.st_mode) or s.st_nlink != 1 or s.st_size > 256000:
        raise ValueError("unsafe_document")
    raw = path.read_bytes()
    if sha(raw) != expected:
        raise ValueError("document_hash")
    return raw

def check_documents(root):
    return {p: read_pinned(root,p,h) for p,h in {**ORIGINS,SUPERVISOR:SUPERVISOR_SHA}.items()}

def equal(a,b):
    # Canonical representation distinguishes false/0, true/1.
    return canonical(a) == canonical(b)

def reconcile(demo, actual, registry):
    stages = ("checkpoint_before_commit","checkpoint_after_commit","failure","final")
    reports = [demo[name] for name in stages]
    events = [r["events"] for r in reports]
    jobs = [{j["id"]:(j["state"],j["attempts"]) for j in r["jobs"]} for r in reports]
    results = [r["synthetic_results"] for r in reports]
    expected_result_ids = [[],["DEMO-DIGEST"],["DEMO-DIGEST"],["DEMO-DIGEST","DEMO-SUM"]]
    final_hash = sha(canonical(reports[-1]))
    expected_summary = {
        "classification":"SUPERVISED_OFFLINE_DEMO_NOT_REAL_EXECUTION",
        "original_files_verified":5,"demo_sha256":ORIGINS[DEMO],
        "final_report_sha256":final_hash,"replay_identical":True,
        "exit_before_commit":71,"exit_after_commit":72,
        "after_claim_interruptions":3,"unconfirmed_recovery_denied":3,
        "exhausted_retry_denied":True,
        "exhausted_fixture":{"id":"DEMO-CANCEL","state":"failed","attempts":3},
        "synthetic_results":2,"committed_events":2,
        "real_jobs_executed":0,"external_actions":0,"approval":"NO_EVALUADA",
        "production_recovery_verified":False,"distributed_recovery_verified":False,
    }
    registry_fields = ("evidence_present","declared_not_verified","evidence_missing","trigger_not_verified")
    checks = {
        "cycle_registry_evidence_scope": type(registry) is dict and type(registry.get("departments_checked")) is int
            and registry["departments_checked"] == 42 and all(type(registry.get(k)) is int and registry[k]>=0 for k in registry_fields),
        "document_stage_keys":set(demo)==set(stages)|{"crash_before_commit","crash_after_commit","final_report_sha256","replay_identical"},
        "stage_events_append_only": [len(e) for e in events]==[5,8,10,13]
            and all(equal(a,b[:len(a)]) for a,b in zip(events,events[1:])),
        "stage_scope_preserved":all(r["classification"]=="OFFLINE_SYNTHETIC_QUEUE_NOT_REAL_EXECUTION"
            and equal(r["real_jobs_executed"],0) and equal(r["external_actions"],0) and r["approval"]=="NO_EVALUADA" for r in reports),
        "checkpoint_states_match":jobs == [
            {"DEMO-CANCEL":("cancelled",0),"DEMO-DIGEST":("running",1),"DEMO-SUM":("pending",0)},
            {"DEMO-CANCEL":("cancelled",0),"DEMO-DIGEST":("complete",2),"DEMO-SUM":("pending",0)},
            {"DEMO-CANCEL":("cancelled",0),"DEMO-DIGEST":("complete",2),"DEMO-SUM":("failed",1)},
            {"DEMO-CANCEL":("cancelled",0),"DEMO-DIGEST":("complete",2),"DEMO-SUM":("complete",2)}],
        "stage_result_ids_match":[[r["job_id"] for r in rows] for rows in results]==expected_result_ids,
        "committed_payloads_unchanged":equal(results[1],results[2]) and equal(results[1],results[-1][:1])
            and all(r["sha256"]==sha(canonical(r["payload"])) for rows in results for r in rows),
        "exit_and_final_digest_match": equal(demo["crash_before_commit"],{"exit_code":71}) and equal(demo["crash_after_commit"],{"exit_code":72})
            and demo["final_report_sha256"]==final_hash and demo["replay_identical"] is True,
        "actual_supervisor_summary_exact":equal(actual,expected_summary),
    }
    return checks, {"stage_event_counts":[len(e) for e in events],"stage_result_counts":[len(r) for r in results],
                    "final_report_sha256":final_hash,"real_queue_verified":False,"execution_authorized":False,
                    "production_recovery_verified":False,"external_actions":0,"ai_calls":0,"spending_eur":0}

def document_review(root, registry):
    try:
        # Before importing the executable supervisor, check all five pinned origins plus its exact bytes.
        documents=check_documents(root)
        if root.resolve()!=Path(__file__).resolve().parents[1]:
            raise ValueError("review_root_not_checkout")
        from regi090_supervisor import reproduce
        actual=reproduce()
        checks,details=reconcile(json.loads(documents[DEMO]),actual,registry)
        checks["all_six_files_unchanged"]=check_documents(root)==documents
        details.update(original_files_checked=len(ORIGINS),supervisor_sha256=SUPERVISOR_SHA,
                       demo_sha256=ORIGINS[DEMO],documented_stages=4)
        return checks,details
    except (ValueError,OSError,KeyError,TypeError):
        return {"documentary_chain_verified":False}, {"execution_authorized":False,"real_queue_verified":False}
