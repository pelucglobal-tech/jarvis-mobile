"""Deterministic, internal-only REGI skill primitives. No shell, network, AI, or writes."""
from __future__ import annotations

from collections import defaultdict, deque
from typing import Any

FORBIDDEN_ACTIONS = {
    "spend", "purchase", "publish", "contact_external", "hire",
    "commit", "share_externally", "deploy", "delete_production",
}
REQUIRED_SPEC_FIELDS = {"title", "objective", "constraints", "acceptance_criteria"}


def spec_project(data: dict[str, Any]) -> dict[str, Any]:
    """Validate a project brief; never authorise execution."""
    if not isinstance(data, dict):
        raise ValueError("project_spec_must_be_object")
    missing = sorted(REQUIRED_SPEC_FIELDS - set(data))
    if missing:
        raise ValueError("project_spec_missing_fields:" + ",".join(missing))
    for field in REQUIRED_SPEC_FIELDS:
        value = data[field]
        if field == "title" or field == "objective":
            if not isinstance(value, str) or not value.strip():
                raise ValueError("project_spec_invalid_" + field)
        elif not isinstance(value, list) or not value or any(
            not isinstance(item, str) or not item.strip() for item in value
        ):
            raise ValueError("project_spec_invalid_" + field)
    requested = data.get("requested_actions", [])
    if not isinstance(requested, list) or any(not isinstance(x, str) for x in requested):
        raise ValueError("project_spec_invalid_requested_actions")
    blocked = sorted(set(requested) & FORBIDDEN_ACTIONS)
    return {
        "skill": "spec_project",
        "status": "needs_owner_review" if blocked else "specification_validated",
        "title": data["title"].strip(),
        "objective": data["objective"].strip(),
        "constraints": list(data["constraints"]),
        "acceptance_criteria": list(data["acceptance_criteria"]),
        "blocked_actions": blocked,
        "execution_authorized": False,
        "external_actions": 0,
        "spending_eur": 0,
    }


def plan_work(tasks: list[dict[str, Any]]) -> dict[str, Any]:
    """Validate dependencies and return a stable topological plan; does not execute."""
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("work_plan_must_be_nonempty_list")
    by_id: dict[str, dict[str, Any]] = {}
    for task in tasks:
        if not isinstance(task, dict) or set(task) - {"id", "title", "depends_on"}:
            raise ValueError("work_plan_task_schema_invalid")
        task_id, title = task.get("id"), task.get("title")
        deps = task.get("depends_on", [])
        if not isinstance(task_id, str) or not task_id.strip() or task_id in by_id:
            raise ValueError("work_plan_task_id_invalid_or_duplicate")
        if not isinstance(title, str) or not title.strip():
            raise ValueError("work_plan_task_title_invalid")
        if not isinstance(deps, list) or any(not isinstance(d, str) for d in deps):
            raise ValueError("work_plan_dependencies_invalid")
        by_id[task_id] = {"id": task_id, "title": title.strip(), "depends_on": deps}
    indegree = {key: 0 for key in by_id}
    children: dict[str, list[str]] = defaultdict(list)
    for task_id, task in by_id.items():
        if len(set(task["depends_on"])) != len(task["depends_on"]):
            raise ValueError("work_plan_duplicate_dependency")
        for dep in task["depends_on"]:
            if dep not in by_id:
                raise ValueError("work_plan_unknown_dependency:" + dep)
            if dep == task_id:
                raise ValueError("work_plan_self_dependency")
            indegree[task_id] += 1
            children[dep].append(task_id)
    ready = deque(key for key in by_id if indegree[key] == 0)
    ordered = []
    while ready:
        current = ready.popleft()
        ordered.append(by_id[current])
        for child in children[current]:
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child)
    if len(ordered) != len(by_id):
        raise ValueError("work_plan_dependency_cycle")
    return {
        "skill": "plan_work",
        "status": "plan_validated",
        "tasks": ordered,
        "execution_authorized": False,
        "external_actions": 0,
        "spending_eur": 0,
    }


def test_change(results: list[dict[str, Any]]) -> dict[str, Any]:
    """Summarise supplied test evidence; this function does not run tests."""
    if not isinstance(results, list) or not results:
        raise ValueError("test_evidence_must_be_nonempty_list")
    normalized = []
    for item in results:
        if not isinstance(item, dict) or set(item) != {"name", "status"}:
            raise ValueError("test_evidence_schema_invalid")
        if not isinstance(item["name"], str) or not item["name"].strip():
            raise ValueError("test_evidence_name_invalid")
        if item["status"] not in {"passed", "failed", "skipped", "not_run"}:
            raise ValueError("test_evidence_status_invalid")
        normalized.append({"name": item["name"].strip(), "status": item["status"]})
    counts = {status: sum(x["status"] == status for x in normalized)
              for status in ("passed", "failed", "skipped", "not_run")}
    ready = counts["failed"] == 0 and counts["skipped"] == 0 and counts["not_run"] == 0
    return {
        "skill": "test_change",
        "status": "evidence_complete" if ready else "not_ready",
        "counts": counts,
        "tests_executed_by_skill": False,
        "release_approved": False,
        "external_actions": 0,
        "spending_eur": 0,
    }
