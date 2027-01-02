"""Laboratorio de experimentos deterministas con fixtures, no aplica mejoras."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

KEY = re.compile(r"[A-Z][A-Z0-9_-]{0,31}\Z")
LIMIT = 64_000


def keys(obj, names):
    if type(obj) is not dict or set(obj) != set(names):
        raise ValueError("Campos no permitidos o ausentes")


def integer(v, low, high):
    if type(v) is not int or not low <= v <= high:
        raise ValueError("Entero fuera de límites")
    return v


def identifier(value):
    if type(value) is not str or not KEY.fullmatch(value):
        raise ValueError("Identificador de fixture inválido")
    return value


def sequence(value, limit=100):
    if type(value) is not list or not 1 <= len(value) <= limit:
        raise ValueError("Longitud de fixture inválida")
    return value


def learning(data):
    """Coverage of a short practice window, NOT learning/retention measured."""
    keys(data, ["items","slots"])
    items = sequence(data["items"], 30)
    for x in items: identifier(x)
    slots = integer(data["slots"], 1, 100)
    # Baseline: consecutive triples; alternative: round-robin unique topics.
    triples = [i for i in items for _ in range(3)]
    baseline = (triples * ((slots + len(triples)-1)//len(triples)))[:slots]
    unique = list(dict.fromkeys(items))
    candidate = (unique * ((slots + len(unique)-1)//len(unique)))[:slots]
    return len(set(baseline)), len(set(candidate))


def memory(data):
    """Count stale or conflicted overwrites in artificial incoming version events."""
    keys(data, ["events"])
    events = sequence(data["events"])
    for event in events:
        keys(event, ["key","version","value_id"])
        identifier(event["key"]); identifier(event["value_id"])
        integer(event["version"], 0, 1000)
    def count(guard):
        state = {}
        bad = 0
        for e in events:
            prior = state.get(e["key"])
            stale = prior is not None and (e["version"] < prior["version"] or
                    (e["version"] == prior["version"] and e["value_id"] != prior["value_id"]))
            if stale and guard:
                continue
            if stale:
                bad += 1
            state[e["key"]] = e
        return bad
    return count(False), count(True)


def interface(data):
    """Count modelled transitions along two supplied synthetic navigation graphs."""
    keys(data, ["baseline","candidate","target"])
    target = identifier(data["target"])
    def path(graph):
        if type(graph) is not dict or not 1 <= len(graph) <= 30 or "HOME" not in graph or target not in graph:
            raise ValueError("Grafo inválido")
        for name, edges in graph.items():
            identifier(name)
            if type(edges) is not list or len(edges) > 30 or len(edges) != len(set(edges)):
                raise ValueError("Arcos inválidos")
            if any(type(e) is not str or e not in graph for e in edges):
                raise ValueError("Destino inexistente")
        seen = {"HOME"}
        current = [("HOME", 0)]
        while current:
            node, distance = current.pop(0)
            if node == target:
                return distance
            for adjacent in graph[node]:
                if adjacent not in seen:
                    seen.add(adjacent)
                    current.append((adjacent, distance + 1))
        raise ValueError("Destino inaccesible")
    return path(data["baseline"]), path(data["candidate"])


def automation(data):
    """Count repeat executions in a fixed mocked stream of local events."""
    keys(data, ["events"])
    events = sequence(data["events"])
    for e in events: identifier(e)
    # Count duplicate mock effects in separate simulated lists, never run handlers.
    baseline_effects = list(events)
    candidate_effects, seen = [], set()
    for event_id in events:
        if event_id not in seen:
            candidate_effects.append(event_id)
            seen.add(event_id)
    def duplicates(effects):
        return len(effects) - len(set(effects))
    return duplicates(baseline_effects), duplicates(candidate_effects)


EXPERIMENTS = {
    "LEARNING": {
        "department":"D34", "hypothesis":"Alternar temas puede ampliar la cobertura de una ventana de práctica ficticia.",
        "metric":"distinct_topics", "direction":"higher", "minimum_delta":2, "run":learning,
        "limit":"Cobertura de temas, no aprendizaje, retención ni desempeño de una persona.",
    },
    "MEMORY": {
        "department":"D31", "hypothesis":"Rechazar versiones antiguas o conflictivas reduce escrituras obsoletas de fixture.",
        "metric":"stale_or_conflicting_overwrites", "direction":"lower", "minimum_delta":1, "run":memory,
        "limit":"Estado simulado en memoria, no resolución de conflictos reales ni persistencia física.",
    },
    "INTERFACE": {
        "department":"D41", "hypothesis":"Una ruta directa puede reducir las transiciones necesarias en un grafo de navegación ficticio.",
        "metric":"shortest_path_transitions", "direction":"lower", "minimum_delta":1, "run":interface,
        "limit":"Grafo sintético, no evaluación del DOM, accesibilidad, tiempos o interfaz real.",
    },
    "AUTOMATION": {
        "department":"D32", "hypothesis":"Identidades de evento únicas pueden evitar efectos duplicados en una secuencia simulada.",
        "metric":"duplicate_mock_effects", "direction":"lower", "minimum_delta":1, "run":automation,
        "limit":"No hay ejecutor ni efectos reales; memoria de IDs en una sola sesión ficticia.",
    },
}


def demo_cases():
    graph = {"HOME":["TOOLS"],"TOOLS":["LIST"],"LIST":["TARGET"],"TARGET":[]}
    return [
        {"id":"E_LEARN","kind":"LEARNING","fixture":{"items":["A","B","C","D"],"slots":4}},
        {"id":"E_MEMORY","kind":"MEMORY","fixture":{"events":[
            {"key":"A","version":2,"value_id":"V2"},
            {"key":"A","version":1,"value_id":"V1"},
            {"key":"A","version":2,"value_id":"V2"},
            {"key":"A","version":2,"value_id":"OTHER"}]}},
        {"id":"E_UI","kind":"INTERFACE","fixture":{"target":"TARGET","baseline":graph,
            "candidate":{"HOME":["TOOLS","TARGET"],"TOOLS":["LIST"],"LIST":["TARGET"],"TARGET":[]}}},
        {"id":"E_AUTO","kind":"AUTOMATION","fixture":{"events":["EVENT1","EVENT2","EVENT1","EVENT3","EVENT2"]}},
        {"id":"E_NO_IMPROVEMENT","kind":"AUTOMATION","fixture":{"events":["A","B","C"]}},
    ]


def run_cases(cases):
    seen = set()
    results = []
    for case in sequence(cases, 30):
        keys(case, ["id","kind","fixture"])
        name = identifier(case["id"])
        if name in seen:
            raise ValueError("ID de experimento duplicado")
        seen.add(name)
        kind = case["kind"]
        if type(kind) is not str or kind not in EXPERIMENTS:
            raise ValueError("Tipo de experimento no admitido")
        e = EXPERIMENTS[kind]
        try:
            baseline, candidate = e["run"](case["fixture"])
        except (TypeError, KeyError) as exc:
            raise ValueError("Fixture inválido") from exc
        delta = candidate-baseline if e["direction"] == "higher" else baseline-candidate
        results.append({
            "id":name,"kind":kind,"department":e["department"],
            "hypothesis":e["hypothesis"],"measure":e["metric"],
            "criterion":{"direction":e["direction"],"minimum_improvement":e["minimum_delta"]},
            "baseline":baseline,"candidate":candidate,"observed_improvement":delta,
            "criterion_met":delta >= e["minimum_delta"],"decision":"PENDING_HUMAN_REVIEW",
            "limit":e["limit"],
        })
    return {"classification":"SYNTHETIC_OFFLINE_EXPERIMENTS", "real_actions":0,
            "auto_applied":False,"deployment":False,"results":sorted(results,key=lambda x:x["id"])}


def read_cases(path):
    if path.stat().st_size > LIMIT: raise ValueError("Entrada excesiva")
    def pairs(items):
        d = {}
        for k,v in items:
            if k in d: raise ValueError("Clave duplicada")
            d[k] = v
        return d
    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--demo",action="store_true")
    mode.add_argument("--demo-cases",action="store_true")
    mode.add_argument("--cases",type=Path)
    args=parser.parse_args()
    try:
        result = demo_cases() if args.demo_cases else run_cases(demo_cases() if args.demo else read_cases(args.cases))
    except (ValueError,OSError) as exc:
        parser.error("Fixture inválido; no se ha aplicado ninguna modificación.")
    print(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True))


if __name__=="__main__":
    main()
