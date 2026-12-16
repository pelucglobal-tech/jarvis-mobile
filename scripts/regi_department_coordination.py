"""Read-only cross-department task coordination audit for REGI.

Finds duplicate active work, invalid/missing handoffs, overdue tasks, blocked
dependencies, dependency cycles and declared capacity overruns. It never assigns,
edits, starts or executes tasks.
"""
from __future__ import annotations
import argparse
import json
import re
import unicodedata
from collections import defaultdict
from datetime import date
from pathlib import Path
from typing import Any

TASK_STATES = {"todo", "in_progress", "blocked", "done", "cancelled"}
PRIORITIES = {"P1", "P2", "P3"}
ACTIVE_STATES = {"todo", "in_progress", "blocked"}

def valid_date(value: Any) -> date | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = date.fromisoformat(value)
        return parsed if parsed.isoformat() == value else None
    except ValueError:
        return None

def finite_nonnegative(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0 and value < float("inf")

def normalize_title(value: str) -> str:
    decomposed = unicodedata.normalize("NFKD", value.casefold())
    plain = "".join(char for char in decomposed if not unicodedata.combining(char))
    return " ".join(re.findall(r"[a-z0-9]+", plain))

def _cycle_nodes(graph: dict[str, list[str]]) -> set[str]:
    visiting: set[str] = set()
    visited: set[str] = set()
    cyclic: set[str] = set()
    stack: list[str] = []
    def visit(node: str) -> None:
        if node in visiting:
            if node in stack:
                cyclic.update(stack[stack.index(node):])
            return
        if node in visited:
            return
        visiting.add(node)
        stack.append(node)
        for dep in graph.get(node, []):
            if dep in graph:
                visit(dep)
        stack.pop()
        visiting.remove(node)
        visited.add(node)
    for node in graph:
        visit(node)
    return cyclic

def audit_coordination(payload: Any, today: date | None = None) -> dict[str, Any]:
    today = today or date.today()
    if not isinstance(payload, dict) or not isinstance(payload.get("tasks"), list) or not isinstance(payload.get("departments"), list):
        return {"valid": False, "errors": ["coordination_input_invalid"], "tasks": [],
                "department_load": [], "external_actions": 0, "spending_eur": 0}
    errors: list[str] = []
    departments: dict[str, dict[str, Any]] = {}
    for row in payload["departments"]:
        if not isinstance(row, dict):
            errors.append("department_record_invalid")
            continue
        did = row.get("department_id")
        cap = row.get("capacity_hours")
        if not isinstance(did, str) or not did.strip() or did in departments:
            errors.append("department_id_missing_or_duplicate")
            continue
        if not finite_nonnegative(cap):
            errors.append("department_capacity_invalid")
            continue
        departments[did] = {"capacity_hours": float(cap), "name": str(row.get("name") or did)}
    rows: dict[str, dict[str, Any]] = {}
    for row in payload["tasks"]:
        if not isinstance(row, dict):
            errors.append("task_record_invalid")
            continue
        tid = row.get("task_id")
        if not isinstance(tid, str) or not tid.strip() or tid in rows:
            errors.append("task_id_missing_or_duplicate")
            continue
        rows[tid] = row
    if errors:
        return {"valid": False, "errors": sorted(set(errors)), "tasks": [],
                "department_load": [], "external_actions": 0, "spending_eur": 0}

    graph: dict[str, list[str]] = {}
    normalized: dict[str, list[str]] = defaultdict(list)
    load: dict[str, float] = defaultdict(float)
    reviewed: dict[str, dict[str, Any]] = {}
    for tid, row in rows.items():
        signals: list[str] = []
        did = row.get("department_id")
        title = row.get("title")
        state = row.get("status")
        priority = row.get("priority")
        due = valid_date(row.get("due_date"))
        estimate = row.get("estimated_hours")
        owner = row.get("owner_role")
        deps = row.get("depends_on", [])
        if not isinstance(did, str) or did not in departments:
            signals.append("department_missing_or_unknown")
        if not isinstance(title, str) or not title.strip() or len(title.strip()) > 180:
            signals.append("task_title_invalid")
            title_key = ""
        else:
            title_key = normalize_title(title)
            if not title_key:
                signals.append("task_title_not_searchable")
        if not isinstance(state, str) or state not in TASK_STATES:
            signals.append("task_status_invalid")
        if not isinstance(priority, str) or priority not in PRIORITIES:
            signals.append("task_priority_invalid")
        if due is None:
            signals.append("due_date_invalid")
        elif isinstance(state, str) and state in ACTIVE_STATES and due < today:
            signals.append("overdue")
        if not finite_nonnegative(estimate):
            signals.append("estimated_hours_invalid")
        elif isinstance(did, str) and did in departments and isinstance(state, str) and state in ACTIVE_STATES:
            load[did] += float(estimate)
        if not isinstance(owner, str) or not owner.strip():
            signals.append("handoff_owner_role_missing")
        if not isinstance(deps, list) or any(not isinstance(dep, str) or not dep.strip() for dep in deps):
            signals.append("dependency_list_invalid")
            deps = []
        if tid in deps:
            signals.append("self_dependency")
        graph[tid] = deps
        if title_key and isinstance(state, str) and state in ACTIVE_STATES:
            normalized[title_key].append(tid)
        reviewed[tid] = {"task_id": tid, "title": title.strip() if isinstance(title, str) else None,
                         "department_id": did if isinstance(did, str) else None,
                         "status": state if isinstance(state, str) else None,
                         "priority": priority if isinstance(priority, str) else None,
                         "signals": signals, "depends_on": list(deps) if isinstance(deps, list) else []}

    for tid, deps in graph.items():
        task = reviewed[tid]
        for dep in deps:
            if dep not in rows:
                task["signals"].append("dependency_unknown")
            elif rows[dep].get("status") not in {"done", "cancelled"}:
                task["signals"].append("dependency_not_complete")
    cycles = _cycle_nodes(graph)
    for tid in cycles:
        reviewed[tid]["signals"].append("dependency_cycle")
    for title_key, ids in normalized.items():
        if len(ids) > 1:
            for tid in ids:
                reviewed[tid]["signals"].append("possible_duplicate_active_task")
                reviewed[tid]["duplicate_task_ids"] = sorted(x for x in ids if x != tid)

    priority_order = {"P1": 0, "P2": 1, "P3": 2}
    for task in reviewed.values():
        task["signals"] = sorted(set(task["signals"]))
        task["review_priority"] = priority_order.get(task["priority"], 3)
    task_results = sorted(reviewed.values(), key=lambda x: (
        0 if any(s in x["signals"] for s in ("dependency_cycle", "dependency_unknown", "self_dependency")) else 1,
        0 if "overdue" in x["signals"] else 1,
        x["review_priority"], x["task_id"]))
    department_load = []
    for did, info in sorted(departments.items()):
        used = round(load[did], 2)
        capacity = info["capacity_hours"]
        department_load.append({
            "department_id": did, "name": info["name"],
            "active_estimated_hours": used, "declared_capacity_hours": capacity,
            "capacity_used_pct": round(used / capacity * 100, 2) if capacity > 0 else (0 if used == 0 else None),
            "capacity_overrun": used > capacity
        })
    counts = {
        "overdue": sum("overdue" in x["signals"] for x in task_results),
        "tasks_in_duplicate_groups": sum("possible_duplicate_active_task" in x["signals"] for x in task_results),
        "dependency_issues": sum(any(s in x["signals"] for s in ("dependency_unknown", "dependency_not_complete", "dependency_cycle", "self_dependency")) for x in task_results),
        "handoff_owner_missing": sum("handoff_owner_role_missing" in x["signals"] for x in task_results),
        "departments_over_capacity": sum(x["capacity_overrun"] for x in department_load)
    }
    return {
        "valid": True, "errors": [], "tasks_reviewed": len(task_results),
        "summary": counts, "tasks": task_results, "department_load": department_load,
        "policy": "Recommendations only. No automatic assignment, reprioritization, status change, agent activation or task execution.",
        "external_actions": 0, "spending_eur": 0
    }

def main() -> int:
    parser = argparse.ArgumentParser(description="Audit REGI cross-department task coordination")
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        print(json.dumps({"valid": False, "errors": ["input_unreadable"]}))
        return 2
    report = audit_coordination(payload)
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered, encoding="utf-8")
    print(rendered, end="")
    return 0 if report["valid"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
