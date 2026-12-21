"""Offline task-routing validator for REGI's 42 departments."""
from __future__ import annotations
import json
from pathlib import Path
DEPARTMENTS={f"D{i:02d}" for i in range(1,43)}
BLOCKED_ACTIONS={"publish","external_contact","spend","hire","commit","share_externally","create_account","apply_for_job"}

def validate(plan:dict)->dict:
    if not isinstance(plan,dict) or plan.get("schemaVersion")!=1:
        raise ValueError("plan_schema_invalid")
    if plan.get("budgetEUR")!=0:
        raise ValueError("budget_must_be_zero")
    tasks=plan.get("tasks")
    if not isinstance(tasks,list) or len(tasks)>500:
        raise ValueError("tasks_invalid")
    ids=set(); rows=[]
    for index,task in enumerate(tasks):
        if not isinstance(task,dict): raise ValueError(f"task_{index}_invalid")
        tid=task.get("taskId"); dept=task.get("departmentId")
        if not isinstance(tid,str) or not tid.strip() or tid in ids:
            raise ValueError("task_id_invalid_or_duplicate")
        ids.add(tid)
        if dept not in DEPARTMENTS: raise ValueError("task_department_invalid")
        action=task.get("action","internal_prepare")
        if action in BLOCKED_ACTIONS: status="blocked_owner_approval"
        elif action!="internal_prepare": raise ValueError("task_action_unknown")
        else: status="ready_for_internal_queue"
        deps=task.get("dependsOn",[])
        if not isinstance(deps,list) or any(not isinstance(x,str) for x in deps):
            raise ValueError("task_dependencies_invalid")
        rows.append({"taskId":tid,"departmentId":dept,"status":status,"dependsOn":deps})
    for row in rows:
        if any(dep not in ids for dep in row["dependsOn"]):
            row["status"]="blocked_missing_dependency"
    graph={row["taskId"]:row["dependsOn"] for row in rows}
    visiting=set(); visited=set()
    def visit(node):
        if node in visiting: raise ValueError("task_dependency_cycle")
        if node in visited: return
        visiting.add(node)
        for dep in graph[node]:
            if dep in graph: visit(dep)
        visiting.remove(node); visited.add(node)
    for node in graph: visit(node)
    blocked=sum(row["status"]!="ready_for_internal_queue" for row in rows)
    return {"schemaVersion":1,"agent":"REGI_CROSS_DEPARTMENT_TASK_COORDINATOR",
            "mode":"offline_plan_validation_only","tasks":rows,
            "summary":{"tasks_total":len(rows),"tasks_blocked":blocked,
                       "tasks_ready_for_internal_queue":len(rows)-blocked,
                       "plan_status":"blocked" if blocked else "owner_review_required"},
            "limitations":["This validates routing metadata only; it does not execute tasks.",
                           "No automatic permissions, spending, publication, or external contact."],
            "budgetEUR":0,"external_actions":False,"publishing_authorized":False}

def main():
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument("input",type=Path)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    report=validate(json.loads(args.input.read_text(encoding="utf-8")))
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(report["summary"],ensure_ascii=False))
if __name__=="__main__": main()
