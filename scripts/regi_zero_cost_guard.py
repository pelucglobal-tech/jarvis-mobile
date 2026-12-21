"""Offline zero-cost and least-privilege guard for REGI department plans."""
from __future__ import annotations
import json
from pathlib import Path

PERMISSIONS = ("readTasks","editTasks","useAI","externalContact","publish","spend","hire","commit","shareExternally")

def audit(plan: dict) -> dict:
    if not isinstance(plan, dict) or plan.get("schemaVersion") != 1:
        raise ValueError("plan_schema_invalid")
    if plan.get("budgetEUR") != 0:
        raise ValueError("budget_must_be_zero")
    departments = plan.get("departments")
    if not isinstance(departments, list) or not 1 <= len(departments) <= 42:
        raise ValueError("departments_invalid")
    rows=[]
    seen=set()
    for row in departments:
        if not isinstance(row,dict):
            raise ValueError("department_entry_invalid")
        did=row.get("departmentId")
        if not isinstance(did,str) or did not in {f"D{i:02d}" for i in range(1,43)} or did in seen:
            raise ValueError("department_id_invalid_or_duplicate")
        seen.add(did)
        permissions=row.get("permissions")
        if not isinstance(permissions,dict) or set(permissions)!=set(PERMISSIONS):
            raise ValueError("permission_schema_incomplete")
        if any(value is not False for value in permissions.values()):
            raise ValueError("privileged_permission_enabled")
        rows.append({"departmentId":did,"permissions":"all_disabled"})
    services=plan.get("services",[])
    if not isinstance(services,list) or len(services)>100:
        raise ValueError("services_invalid")
    service_rows=[]
    for item in services:
        if not isinstance(item,dict) or not isinstance(item.get("name"),str) or not item["name"].strip():
            raise ValueError("service_entry_invalid")
        cost=item.get("monthlyCostEUR")
        proof=item.get("freeTierEvidence")
        verified=item.get("freeTierVerified") is True
        safe=(isinstance(cost,(int,float)) and not isinstance(cost,bool) and cost==0 and
              verified and isinstance(proof,str) and bool(proof.strip()))
        service_rows.append({"name":item["name"],"status":"zero_cost_evidence_recorded" if safe else "blocked_cost_unverified"})
    blocked=sum(x["status"]!="zero_cost_evidence_recorded" for x in service_rows)
    return {"schemaVersion":1,"agent":"REGI_ZERO_COST_LEAST_PRIVILEGE_GUARD",
            "mode":"offline_plan_audit","departments_checked":len(rows),
            "departments":rows,"services":service_rows,
            "summary":{"services_total":len(service_rows),"services_blocked":blocked,
                       "plan_status":"blocked" if blocked else "owner_review_required"},
            "limitations":["Evidence references are not independent billing verification.",
                           "Owner review remains required; no services are enabled."],
            "spending_eur":0,"external_actions":False,"publishing_authorized":False}

def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("input",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    result=audit(json.loads(args.input.read_text(encoding="utf-8")))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result["summary"],ensure_ascii=False))

if __name__=="__main__":
    main()
