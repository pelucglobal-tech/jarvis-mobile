"""Read-only evidence reconciliation, not activation of departments or profiles."""
from __future__ import annotations

import hashlib
import json


def _digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


def department_review(events, delivery):
    from regi_internal_executor import FIXTURE_OPERATIONS, REPOSITORY_OPERATIONS
    by_id = {e["task_id"]: e for e in events}
    ids = {f"D{i:02}" for i in range(1, 43)}
    originals = delivery["task_evidence"]
    rows = delivery["department_evidence"]
    packets = delivery["review_packets"]
    def valid_entry(entry):
        e = by_id.get(entry["task_id"])
        if not e:
            return False
        op = e["operation"]
        scope = ("synthetic_fixture" if op in FIXTURE_OPERATIONS else
                 "repository_read_or_report" if op in REPOSITORY_OPERATIONS else None)
        return (scope is not None and entry["input_scope"] == scope
                and entry["operation"] == op and entry["status"] == e["status"] == "completed"
                and entry["result_sha256"] == _digest(e["result"]))
    def row_counts(row):
        evidence = row["evidence"]
        return (len({e["task_id"] for e in evidence}) == len(evidence)
                and all(valid_entry(e) for e in evidence)
                and row["related_repository_results"] == sum(e["input_scope"]=="repository_read_or_report" for e in evidence)
                and row["related_fixture_tests"] == sum(e["input_scope"]=="synthetic_fixture" for e in evidence)
                and row["related_failed_tasks"] == 0
                and row["result_scope"] == "shared_task_evidence_not_department_execution"
                and row["autonomous_agent_active"] is False
                and row["excluded_by_owner"] is (row["department_id"]=="D13")
                and (row["department_id"]!="D13" or not evidence))
    source = next((e for e in events if e["operation"]=="owner_decision_queue"), None)
    if source is None:
        raise ValueError("review_packet_source_missing")
    queue = source["result"]["queue"]
    def projection(item):
        return {k: item[k] for k in ("department_id","priority","review_kind","review_role","next_step","acceptance_criteria","execution_authorized")}
    checks = {
        "complete_unique_department_map": len(rows)==len(ids)==delivery["departments_reported"] and {r["department_id"] for r in rows}==ids,
        "distinct_actual_tasks_reconciled": len(events)==len(by_id)==len(originals)==delivery["unique_tasks"]==28 and {e["task_id"] for e in originals}==set(by_id) and all(valid_entry(e) for e in originals),
        "repository_fixture_scope_reconciled": delivery["tasks_completed_repository_scope"]==sum(e["operation"] in REPOSITORY_OPERATIONS for e in events) and delivery["tasks_completed_fixture_scope"]==sum(e["operation"] in FIXTURE_OPERATIONS for e in events),
        "department_projection_and_exclusions": all(row_counts(row) for row in rows),
        "packets_exact_source_and_not_executed": len(packets)==len(queue)==delivery["review_packets_prepared"] and len({p["department_id"] for p in packets})==len(packets) and all(p["department_id"] in ids-{"D13"} and p["state"]=="prepared_not_executed" and p["source_task_id"]==source["task_id"] and p["execution_authorized"] is False for p in packets) and sorted(map(_digest,map(projection,packets)))==sorted(map(_digest,map(projection,queue))),
        "no_activation_or_side_effect_claims": all(type(delivery[k]) is int and delivery[k]==0 for k in ("agent_profiles_activated","ai_calls","external_actions","spending_eur","tasks_failed")),
    }
    details = {"departments_mapped":len(rows),
               "unique_tasks":len(by_id),
               "departments_with_repository_links":sum(r["related_repository_results"]>0 for r in rows),
               "packets_prepared_not_executed":len(packets),
               "independent_department_executions_claimed":0}
    return checks, details
