"""Simulador offline de capacidad hipotética. No consulta, reserva ni activa servicios."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ID = re.compile(r"[A-Z][A-Z0-9_-]{0,31}\Z")
MAX_BYTES = 128_000
MAX_DEMAND = 10_000


def fields(obj, required, optional=()):
    if type(obj) is not dict or not set(required) <= set(obj) or set(obj) - set(required) - set(optional):
        raise ValueError("Campos ausentes o adicionales")


def integer(value, low, high, label):
    if type(value) is not int or not low <= value <= high:
        raise ValueError(f"{label}: entero entre {low} y {high}")
    return value


def validate(config):
    fields(config, ["cycle_minutes", "window_minutes", "lanes", "reserve_minutes",
                    "ops_per_cycle", "jobs"], ["observations"])
    cycle = integer(config["cycle_minutes"], 1, 1440, "cycle_minutes")
    integer(config["window_minutes"], 0, 1440, "window_minutes")
    integer(config["lanes"], 0, 16, "lanes")
    integer(config["reserve_minutes"], 0, cycle, "reserve_minutes")
    integer(config["ops_per_cycle"], 0, 1000, "ops_per_cycle")
    jobs = config["jobs"]
    if type(jobs) is not list or len(jobs) > 100:
        raise ValueError("jobs: lista de hasta 100")
    seen = set()
    demand = 0
    for job in jobs:
        fields(job, ["id", "units", "minutes_per_unit", "estimated_eur_cents",
                     "internal_offline", "priority"])
        name = job["id"]
        if type(name) is not str or not ID.fullmatch(name) or name in seen:
            raise ValueError("ID inválido o duplicado")
        seen.add(name)
        demand += integer(job["units"], 0, 1000, "units")
        integer(job["minutes_per_unit"], 1, 1440, "minutes_per_unit")
        integer(job["priority"], 0, 3, "priority")
        if type(job["internal_offline"]) is not bool:
            raise ValueError("internal_offline debe ser booleano")
        cents = job["estimated_eur_cents"]
        if cents is not None:
            integer(cents, 0, 1_000_000, "estimated_eur_cents")
    if demand > MAX_DEMAND:
        raise ValueError("Demanda total excesiva")
    if "observations" in config:
        obs = config["observations"]
        fields(obs, ["local_operations", "local_minutes", "source"])
        integer(obs["local_operations"], 0, 1_000_000, "local_operations")
        integer(obs["local_minutes"], 0, 1_000_000, "local_minutes")
        if obs["source"] not in ("manual_unverified", "synthetic_fixture"):
            raise ValueError("Observación debe etiquetarse como manual no verificada o fixture")


def simulate(config):
    validate(config)
    cycle = config["cycle_minutes"]
    cycles = config["window_minutes"] // cycle
    lanes = config["lanes"]
    usable = cycle - config["reserve_minutes"]
    op_cap = config["ops_per_cycle"]
    ordered = sorted(config["jobs"], key=lambda j: (j["priority"], j["id"]))
    remaining = {j["id"]: j["units"] for j in ordered}
    excluded = {}
    for j in ordered:
        if not j["internal_offline"]:
            excluded[j["id"]] = "external_or_not_offline"
        elif j["estimated_eur_cents"] is None:
            excluded[j["id"]] = "cost_unknown"
        elif j["estimated_eur_cents"] != 0:
            excluded[j["id"]] = "positive_estimated_cost"
        elif j["minutes_per_unit"] > usable:
            excluded[j["id"]] = "unit_exceeds_lane_window"
    summary = []
    used_minutes = 0
    operations = 0
    # Greedy deterministic, individual units never cross a lane/cycle boundary.
    # No execution; "lanes" are hypothetical independent capacity slots.
    for index in range(cycles):
        free = [usable] * lanes
        plan = []
        count = 0
        for j in ordered:
            if j["id"] in excluded or count >= op_cap:
                continue
            duration = j["minutes_per_unit"]
            for lane in range(lanes):
                fit = min(remaining[j["id"]], free[lane] // duration, op_cap - count)
                if fit <= 0:
                    continue
                remaining[j["id"]] -= fit
                free[lane] -= fit * duration
                count += fit
                plan.append({"job": j["id"], "lane": lane + 1, "units": fit,
                             "minutes": fit * duration})
        minutes = usable * lanes - sum(free)
        operations += count
        used_minutes += minutes
        summary.append({"cycle": index + 1, "planned_units": count,
                        "planned_lane_minutes": minutes, "plan": plan})
    cap = cycles * lanes * usable
    return {
        "classification": "HYPOTHETICAL_CALCULATION_NOT_REAL_EXECUTION",
        "budget_eur_cents": 0,
        "estimated_additional_cost_eur_cents": 0,
        "quota_verified": False, "actual_usage_verified": False,
        "executed_units": 0, "real_external_calls": 0,
        "assumptions": {k: config[k] for k in ("cycle_minutes","window_minutes","lanes",
                        "reserve_minutes","ops_per_cycle")},
        "complete_cycles": cycles,
        "discarded_partial_window_minutes": config["window_minutes"] % cycle,
        "capacity_lane_minutes": cap, "capacity_operation_ceiling": cycles * op_cap,
        "planned_units": operations, "planned_lane_minutes": used_minutes,
        "unused_lane_minutes": cap - used_minutes,
        "load_basis_points": (used_minutes * 10_000 // cap) if cap else None,
        "jobs": [{"id": j["id"], "requested_units": j["units"],
                  "planned_units": j["units"] - remaining[j["id"]],
                  "remaining_units": remaining[j["id"]],
                  "exclusion": excluded.get(j["id"])}
                 for j in ordered],
        "cycles": summary,
        "reported_observations": config.get("observations"),
        "observations_notice": "Declaración de entrada, no medida/verificada por el simulador ni usada para acreditar cuota.",
    }


def demo_config():
    return {
        "cycle_minutes": 30, "window_minutes": 120, "lanes": 2, "reserve_minutes": 5,
        "ops_per_cycle": 5,
        "jobs": [
            {"id":"QA","units":7,"minutes_per_unit":8,"estimated_eur_cents":0,"internal_offline":True,"priority":0},
            {"id":"LEARN","units":9,"minutes_per_unit":10,"estimated_eur_cents":0,"internal_offline":True,"priority":1},
            {"id":"DOCS","units":8,"minutes_per_unit":6,"estimated_eur_cents":0,"internal_offline":True,"priority":2},
            {"id":"UNKNOWN","units":2,"minutes_per_unit":5,"estimated_eur_cents":None,"internal_offline":True,"priority":0},
            {"id":"PAID","units":1,"minutes_per_unit":5,"estimated_eur_cents":1,"internal_offline":True,"priority":0},
            {"id":"EXTERNAL","units":1,"minutes_per_unit":5,"estimated_eur_cents":0,"internal_offline":False,"priority":0},
        ],
        "observations":{"local_operations":3,"local_minutes":18,"source":"synthetic_fixture"}
    }


def read_config(path):
    if path.stat().st_size > MAX_BYTES:
        raise ValueError("Entrada excesiva")
    def pairs(items):
        result = {}
        for k, v in items:
            if k in result:
                raise ValueError("Clave JSON duplicada")
            result[k] = v
        return result
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo-config", action="store_true")
    mode.add_argument("--demo", action="store_true")
    mode.add_argument("--config", type=Path)
    args = parser.parse_args()
    try:
        result = demo_config() if args.demo_config else simulate(
            demo_config() if args.demo else read_config(args.config))
    except (ValueError, OSError):
        parser.error("Configuración inválida; no se ha calculado ni ejecutado nada.")
    print(json.dumps(result, indent=2, ensure_ascii=False, sort_keys=True))


if __name__ == "__main__":
    main()
