"""Planificador de cola interna por instantánea declarada; no reserva ni ejecuta."""
import argparse
import collections
import datetime as dt
import json
import re
import sys
from pathlib import Path

MAX_INPUT = 256_000
MAX_TASKS = 250
MAX_DEPS = 50
MAX_OWNERS = 100
TOKEN = re.compile(r"[A-Z][A-Z0-9_-]{0,39}\Z")
WORK = re.compile(r"[a-z0-9][a-z0-9_-]{0,63}\Z")
REF = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}\Z")
DATE = re.compile(r"[0-9]{4}-[0-9]{2}-[0-9]{2}\Z")
TASK_FIELDS = {"id", "work_key", "owner", "status", "scope", "urgency", "due",
               "depends_on", "evidence", "evidence_ref"}
STATUSES = ("queued", "in_progress", "complete", "blocked")
SCOPES = ("internal", "external", "approval_required")
EVIDENCES = ("none", "prepared", "verified")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def token(value, pattern):
    return isinstance(value, str) and pattern.fullmatch(value) is not None


def day(value):
    require(token(value, DATE), "Fecha inválida: use AAAA-MM-DD.")
    try:
        return dt.date.fromisoformat(value)
    except ValueError:
        raise ValueError("Fecha de calendario inválida.") from None


def unique_pairs(items):
    result = {}
    for key, value in items:
        require(key not in result, "Clave JSON repetida.")
        result[key] = value
    return result


def read_input(path):
    with open(path, "rb") as stream:
        raw = stream.read(MAX_INPUT + 1)
    require(len(raw) <= MAX_INPUT, "Entrada demasiado grande.")
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs,
                          parse_constant=lambda _: (_ for _ in ()).throw(ValueError()))
    except (UnicodeError, ValueError, RecursionError):
        raise ValueError("JSON inválido o ambiguo.") from None


def validate(data):
    require(type(data) is dict and set(data) == {"as_of", "owner_slots", "tasks"},
            "Esquema de instantánea inválido.")
    snapshot = day(data["as_of"])
    slots = data["owner_slots"]
    require(type(slots) is dict and len(slots) <= MAX_OWNERS, "Mapa de disponibilidad inválido.")
    for owner, count in slots.items():
        require(token(owner, TOKEN) and type(count) is int and 0 <= count <= 100,
                "Responsable o capacidad inválidos.")
    tasks = data["tasks"]
    require(type(tasks) is list and len(tasks) <= MAX_TASKS, "Lista de tareas inválida o excesiva.")
    for task in tasks:
        require(type(task) is dict and set(task) == TASK_FIELDS, "Campos de tarea inválidos.")
        require(token(task["id"], TOKEN) and token(task["owner"], TOKEN)
                and token(task["work_key"], WORK), "Identificador o clave de trabajo inválidos.")
        require(task["status"] in STATUSES and task["scope"] in SCOPES
                and task["evidence"] in EVIDENCES, "Estado, alcance o evidencia inválidos.")
        require(type(task["urgency"]) is int and 0 <= task["urgency"] <= 3,
                "Urgencia debe ser entero de 0 a 3.")
        if task["due"] is not None:
            day(task["due"])
        deps = task["depends_on"]
        require(type(deps) is list and len(deps) <= MAX_DEPS
                and all(token(dep, TOKEN) for dep in deps), "Dependencias inválidas.")
        require(len(set(deps)) == len(deps), "Dependencia repetida en la misma tarea.")
        ref = task["evidence_ref"]
        if task["evidence"] == "none":
            require(ref is None, "No adjunte referencias a evidencia inexistente.")
        else:
            require(token(ref, REF), "Referencia de evidencia obligatoria; use identificador no sensible.")
    return snapshot, slots, tasks


def cyclic_components(graph):
    """Tarjan: componentes fuertemente conexas, incluidos bucles unitarios."""
    index, stack, active, indices, low, groups = 0, [], set(), {}, {}, []

    def visit(node):
        nonlocal index
        indices[node] = low[node] = index
        index += 1
        stack.append(node)
        active.add(node)
        for other in sorted(graph[node]):
            if other not in indices:
                visit(other)
                low[node] = min(low[node], low[other])
            elif other in active:
                low[node] = min(low[node], indices[other])
        if low[node] == indices[node]:
            component = []
            while True:
                member = stack.pop()
                active.remove(member)
                component.append(member)
                if member == node:
                    break
            if len(component) > 1 or node in graph[node]:
                groups.append(sorted(component))

    for node in sorted(graph):
        if node not in indices:
            visit(node)
    return sorted(groups)


def plan(data):
    snapshot, limits, tasks = validate(data)
    by_id = collections.defaultdict(list)
    by_work = collections.defaultdict(list)
    for i, task in enumerate(tasks):
        by_id[task["id"]].append(i)
        by_work[task["work_key"]].append(i)
    unique = {key: values[0] for key, values in by_id.items() if len(values) == 1}
    graph = {key: set(tasks[i]["depends_on"]) & unique.keys() for key, i in unique.items()}
    components = cyclic_components(graph)
    cycle_ids = {node for group in components for node in group}
    reasons = [set() for _ in tasks]

    # Bloqueos estructurales. Se conservan incluso si la tarea figura completa.
    for i, t in enumerate(tasks):
        r = reasons[i]
        if len(by_id[t["id"]]) > 1:
            r.add("duplicate_id")
        if len(by_work[t["work_key"]]) > 1:
            r.add("duplicate_work_key")
        if t["id"] in cycle_ids:
            r.add("dependency_cycle")
        if t["scope"] != "internal":
            r.add("scope_not_internal")
        if t["status"] == "blocked":
            r.add("declared_blocked")
        if t["status"] == "complete" and t["evidence"] != "verified":
            r.add("completion_evidence_not_verified")
        if t["status"] in ("queued", "in_progress") and t["evidence"] == "verified":
            r.add("status_evidence_conflict")
        for dep in t["depends_on"]:
            if dep not in by_id:
                r.add("missing_dependency:" + dep)
            elif dep not in unique:
                r.add("ambiguous_dependency:" + dep)
            elif t["status"] in ("complete", "in_progress") and tasks[unique[dep]]["status"] != "complete":
                r.add("status_dependency_conflict:" + dep)

    # Propagación hasta punto fijo: una dependencia rota impide liberar descendientes.
    for _ in range(len(tasks)):
        changed = False
        for i, t in enumerate(tasks):
            for dep in t["depends_on"]:
                if dep in unique and reasons[unique[dep]]:
                    code = "blocked_dependency:" + dep
                    if code not in reasons[i]:
                        reasons[i].add(code)
                        changed = True
        if not changed:
            break

    active = collections.Counter(t["owner"] for t in tasks if t["status"] == "in_progress")
    owners = sorted(set(limits) | set(active) | {t["owner"] for t in tasks})
    capacity = {
        owner: {"declared_slots": limits.get(owner),
                "declared_active": active[owner],
                "free_slots": max(0, limits[owner] - active[owner]) if owner in limits else None,
                "over_capacity": owner in limits and active[owner] > limits[owner]}
        for owner in owners
    }
    rows, ready = [], []
    for i, t in enumerate(tasks):
        waiting = sorted(d for d in t["depends_on"] if d in unique
                         and tasks[unique[d]]["status"] != "complete")
        row = {k: t[k] for k in ("id", "work_key", "owner", "status", "scope", "urgency",
                                  "due", "evidence", "evidence_ref")}
        row["depends_on"] = sorted(t["depends_on"])
        row["reasons"] = sorted(reasons[i])
        row["waiting_on"] = waiting
        if reasons[i]:
            row["classification"] = "blocked"
        elif t["status"] == "complete":
            row["classification"] = "declared_complete"
        elif t["status"] == "in_progress":
            row["classification"] = "declared_in_progress"
        elif waiting:
            row["classification"] = "waiting_dependency"
        elif capacity[t["owner"]]["free_slots"] is None:
            row["classification"] = "unavailable"
            row["reasons"] = ["owner_availability_unknown"]
        elif capacity[t["owner"]]["free_slots"] == 0:
            row["classification"] = "unavailable"
            row["reasons"] = ["no_free_slot"]
        else:
            row["classification"] = "eligible"
            ready.append(row)
        rows.append(row)

    # Para cada responsable, el límite de propuestas respeta las plazas declaradas.
    # Esto NO reserva, ni altera plazas reales, ni acredita las referencias de evidencia.
    def rank(row):
        date = dt.date.fromisoformat(row["due"]) if row["due"] else dt.date.max
        bucket = 3 if not row["due"] else (0 if date < snapshot else 1 if date == snapshot else 2)
        return (-row["urgency"], bucket, date, -int(row["evidence"] == "prepared"),
                -capacity[row["owner"]]["free_slots"], row["owner"], row["id"])

    prioritized, deferred = [], []
    proposed = collections.Counter()
    for row in sorted(ready, key=rank):
        owner = row["owner"]
        row["priority_rank"] = len(prioritized) + len(deferred) + 1
        if proposed[owner] < capacity[owner]["free_slots"]:
            prioritized.append(row["id"])
            proposed[owner] += 1
            row["recommendation"] = "proposal_only"
        else:
            deferred.append(row["id"])
            row["recommendation"] = "deferred_capacity"

    rows.sort(key=lambda r: (r["id"], json.dumps(r, sort_keys=True, ensure_ascii=True)))
    return {
        "kind": "OFFLINE_QUEUE_PROPOSAL",
        "as_of": snapshot.isoformat(),
        "reservations_made": 0, "actions_executed": 0, "evidence_authenticated": False,
        "capacity": capacity,
        "duplicate_ids": sorted(k for k, v in by_id.items() if len(v) > 1),
        "duplicate_work_keys": sorted(k for k, v in by_work.items() if len(v) > 1),
        "cycles": components,
        "proposed_order": prioritized, "deferred_capacity": deferred,
        "counts": dict(sorted(collections.Counter(r["classification"] for r in rows).items())),
        "tasks": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path, help="Fichero JSON local autorizado, sin datos privados.")
    args = parser.parse_args()
    try:
        result = plan(read_input(args.snapshot))
    except (OSError, ValueError, RecursionError):
        print("Entrada rechazada: instantánea inválida, ambigua, excesiva o no legible.", file=sys.stderr)
        return 2
    print(json.dumps(result, sort_keys=True, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
