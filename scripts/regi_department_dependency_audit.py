"""Audit explicitly declared REGI department dependencies; read-only only."""
from __future__ import annotations
import argparse, json
from pathlib import Path
from typing import Any

def audit_dependencies(payload: Any) -> dict[str, Any]:
    if not isinstance(payload, dict):
        return {"valid": False, "blockers": ["graph_invalid"], "nodes": [], "edges": []}
    raw_nodes, raw_edges = payload.get("nodes"), payload.get("dependencies")
    if not isinstance(raw_nodes, list) or not isinstance(raw_edges, list):
        return {"valid": False, "blockers": ["nodes_or_dependencies_invalid"], "nodes": [], "edges": []}
    blockers, warnings, nodes, edges = [], [], {}, set()
    for item in raw_nodes:
        if not isinstance(item, dict):
            blockers.append("node_record_invalid"); continue
        node_id = item.get("id")
        if not isinstance(node_id, str) or not node_id.strip() or len(node_id) > 80:
            blockers.append("node_id_invalid"); continue
        if node_id in nodes:
            blockers.append("duplicate_node_id"); continue
        state = item.get("state", "unknown")
        if state not in ("ready", "blocked", "in_progress", "pending", "unknown"):
            warnings.append("node_state_unrecognized"); state = "unknown"
        nodes[node_id] = state
    for edge in raw_edges:
        if not isinstance(edge, dict):
            blockers.append("dependency_record_invalid"); continue
        a, b = edge.get("depends_on"), edge.get("blocks")
        if not isinstance(a, str) or not isinstance(b, str):
            blockers.append("dependency_endpoint_invalid"); continue
        if a not in nodes or b not in nodes:
            blockers.append("dependency_endpoint_missing"); continue
        if a == b:
            blockers.append("self_dependency"); continue
        if (a,b) in edges:
            warnings.append("duplicate_dependency"); continue
        edges.add((a,b))
    adjacency = {n: [] for n in nodes}
    indegree = {n: 0 for n in nodes}
    for a,b in edges:
        adjacency[a].append(b); indegree[b] += 1
    ready = sorted(n for n,d in indegree.items() if d == 0)
    order = []
    while ready:
        n = ready.pop(0); order.append(n)
        for child in sorted(adjacency[n]):
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child); ready.sort()
    cycle = len(order) != len(nodes)
    if cycle: blockers.append("dependency_cycle_detected")
    blocked_by = {n: [] for n in nodes}
    for a,b in sorted(edges):
        if nodes[a] != "ready": blocked_by[b].append(a)
    return {
        "valid": not blockers, "blockers": sorted(set(blockers)),
        "warnings": sorted(set(warnings)), "topological_order": order if not cycle else [],
        "nodes": [{"id": n, "state": nodes[n], "blocked_by": sorted(blocked_by[n]),
                   "dependency_ready": not blocked_by[n]} for n in sorted(nodes)],
        "edges": [{"depends_on": a, "blocks": b} for a,b in sorted(edges)],
        "inferred_dependencies": 0, "assignments_created": 0,
        "external_actions": 0, "spending_eur": 0,
    }

def main() -> int:
    parser = argparse.ArgumentParser(description="Audit explicit REGI dependencies")
    parser.add_argument("graph", type=Path); args = parser.parse_args()
    try: payload = json.loads(args.graph.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        print(json.dumps({"valid": False, "blockers": ["graph_unreadable"]})); return 2
    report = audit_dependencies(payload)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["valid"] else 1

if __name__ == "__main__":
    raise SystemExit(main())
