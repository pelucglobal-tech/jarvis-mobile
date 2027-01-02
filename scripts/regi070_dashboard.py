#!/usr/bin/env python3
"""Tablero de solo lectura: seis informes offline, no un monitor de agentes."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import html
import json
import os
import stat
from pathlib import Path
import re
import sys

from regi026_knowledge_queue import has_sensitive_marker

MAX_BYTES = 2_000_000
DEPT = re.compile(r"D(?:0[1-9]|[1-3][0-9]|4[0-2])\Z")
SHA = re.compile(r"[0-9a-f]{40,64}\Z")
INPUTS = ("catalog", "knowledge", "inventory", "capacity", "queue", "experiments", "interop")
LABELS = {
    "catalog": "Catálogo candidato (referencia)",
    "knowledge": "REGI-061/069 · consulta curada",
    "inventory": "REGI-062 · inventario de prueba",
    "capacity": "REGI-063 · capacidad hipotética",
    "queue": "REGI-064 · cola ficticia",
    "experiments": "REGI-065 · experimentos sintéticos",
    "interop": "REGI-066 · ensayo de interoperabilidad",
    "status": "REGI-069 · estado de CLI",
}
SCOPES = {"inventory": ("D26", "D42", "D33"), "capacity": ("D08", "D35", "D36"),
          "queue": ("D01", "D36", "D11"), "interop": ("D07", "D26", "D31", "D33", "D36", "D42")}
CLASSIFICATIONS = {"blocked", "eligible", "declared_complete", "declared_in_progress", "unavailable", "waiting_dependency"}
PHYSICAL = {"COINCIDE", "CAMBIADO", "AUSENTE", "RUTA_NO_SEGURA", "NO_REGULAR",
            "CAMBIO_DURANTE_LECTURA", "LIMITE_ARCHIVO", "LIMITE_TOTAL", "NO_LEGIBLE"}
class InvalidReport(ValueError):
    pass


def require(test, label):
    if not test:
        raise InvalidReport(label)


def number(value, label):
    require(type(value) is int and 0 <= value <= 10_000_000_000, label)
    return value


def string(value, label, n=500):
    require(isinstance(value, str) and 0 < len(value) <= n
            and not has_sensitive_marker(value), label)
    return value


def seq(value, label, n=200):
    require(isinstance(value, list) and len(value) <= n, label)
    return value


def obj(value, label):
    require(isinstance(value, dict), label)
    return value


def unique_pairs(items):
    result = {}
    for key, value in items:
        require(key not in result, "json: clave duplicada")
        result[key] = value
    return result


def checked_path(path):
    absolute = Path(path).absolute()
    require(".." not in absolute.parts and absolute.resolve() == absolute,
            "ruta no segura")
    return absolute


def read_report(path):
    # No red: se leen archivos locales elegidos por quien ejecuta.
    path = checked_path(path)
    require(path.is_file() and not path.is_symlink(), "entrada no es archivo regular")
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    with os.fdopen(fd, "rb") as stream:
        require(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), "entrada no es archivo regular")
        raw = stream.read(MAX_BYTES + 1)
    require(len(raw) <= MAX_BYTES, "entrada excede tamaño permitido")
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_pairs,
                       parse_constant=lambda v: (_ for _ in ()).throw(InvalidReport("número no finito")))
    return obj(value, "raíz JSON"), hashlib.sha256(raw).hexdigest()


def zero(value, label):
    require(type(value) is int and value == 0, label)


def false(value, label):
    require(value is False, label)


def department(value):
    require(isinstance(value, str) and DEPT.fullmatch(value), "departamento inválido")
    return value


def verify_catalog(data):
    depts = obj(data, "catálogo")["departments"]
    names = {}
    for d in seq(depts, "departamentos", 42):
        obj(d, "departamento")
        key = department(d["id"])
        require(key not in names, "departamento repetido")
        names[key] = (string(d["name"], "nombre", 200), string(d["status"], "estado catálogo", 100))
    require(set(names) == {f"D{i:02}" for i in range(1,43)}, "catálogo incompleto")
    return names


def verify_knowledge(data):
    require(data["mode"] == "offline_lexical_search", "conocimiento: modo")
    false(data["automatic_execution"], "conocimiento: ejecución")
    false(data["external_sources_verified"], "conocimiento: verifica fuentes")
    number(data["loaded_card_count"], "fichas")
    number(data["loaded_department_count"], "áreas")
    require(data["loaded_department_count"] <= 42, "áreas inválidas")
    results = seq(data["results"], "coincidencias")
    require(number(data["returned_count"], "devueltas") == len(results)
            and number(data["match_count"], "coincidencias") >= len(results), "recuento conocimiento")
    for result in results:
        obj(result, "resultado conocimiento")
        false(result["execution_authorized"], "conocimiento: autorización")
        false(result["publication_authorized"], "conocimiento: publicación")
        require(result["owner_review_required"] is True, "conocimiento: revisión omitida")
        require(result["review_status"] == "pending_review", "conocimiento: estado no compatible")
        require(result["freshness"] in ("within_review_window", "expired_reference_only"), "vigencia")
        for d in seq(result["department_ids"], "departamentos ficha", 42):
            department(d); require(d != "D13", "D13 excluido")
        for field in ("title", "publisher", "claim", "action", "limitation"):
            string(result[field], field, 2000)
        string(result["observed_date"], "observado", 20)
        string(result["expires_after_utc_date"], "vence", 20)
    return results


def knowledge_group(data):
    if "queries" not in data:
        results = verify_knowledge(data)
        return results, data, [data["match_count"]]
    require(data["source_corpus"] == "REGI-033", "corpus integrado")
    false(data["automatic_application"], "conocimiento: autoaplicación")
    queries = seq(data["queries"], "consultas integradas", 100)
    require(bool(queries), "consultas integradas vacías")
    results = []
    for query in queries:
        results.extend(verify_knowledge(query))
        require(query["loaded_card_count"] == queries[0]["loaded_card_count"]
                and query["loaded_department_count"] == queries[0]["loaded_department_count"],
                "corpus inconsistente entre consultas")
    return results, queries[0], [q["match_count"] for q in queries]


def verify_inventory(data):
    require(data["approval"] == "NO_EVALUADA", "inventario: aprobación no compatible")
    rows = seq(data["rows"], "filas inventario", 2000)
    counts = Counter()
    for row in rows:
        obj(row, "fila")
        string(row["id"], "id de archivo", 100)
        require(row["physical_status"] in PHYSICAL, "estado físico")
        counts[row["physical_status"]] += 1
    require(dict(counts) == data["physical_counts"], "inventario: recuento inconsistente")
    duplicates = seq(data["duplicates"], "duplicados", 2000)
    for dup in duplicates:
        obj(dup, "duplicado")
        string(dup["kind"], "tipo duplicado", 100)
        require(len(seq(dup["rows"], "filas duplicado", 2000)) >= 2, "duplicado de una fila")
    require(type(data["needs_review"]) is bool and data["needs_review"] == (any(k != "COINCIDE" for k in counts) or bool(duplicates)), "revisión inconsistente")
    return dict(counts)


def verify_capacity(data):
    require(data["classification"] == "HYPOTHETICAL_CALCULATION_NOT_REAL_EXECUTION", "capacidad: clase")
    for k in ("actual_usage_verified", "quota_verified"):
        false(data[k], k)
    for k in ("executed_units", "real_external_calls", "budget_eur_cents", "estimated_additional_cost_eur_cents"):
        zero(data[k], k)
    jobs = seq(data["jobs"], "trabajos", 500)
    seen = set(); planned = 0
    for j in jobs:
        obj(j, "trabajo")
        jid = string(j["id"], "id", 100)
        require(jid not in seen, "trabajo repetido"); seen.add(jid)
        p = number(j["planned_units"], "planificadas")
        r = number(j["remaining_units"], "pendientes")
        require(p + r == number(j["requested_units"], "solicitadas"), "unidades incoherentes")
        require(j["exclusion"] is None or isinstance(j["exclusion"], str) and p == 0, "exclusión incoherente")
        planned += p
    if "planned_units" in data:
        require(planned == number(data["planned_units"], "total"), "total capacidad")
    return jobs, planned


def verify_queue(data):
    require(data["kind"] == "OFFLINE_QUEUE_PROPOSAL", "cola: clase")
    false(data["evidence_authenticated"], "cola: evidencia")
    zero(data["actions_executed"], "cola: acciones")
    zero(data["reservations_made"], "cola: reservas")
    tasks = seq(data["tasks"], "tareas", 2000)
    counts = Counter()
    eligible = set()
    for task in tasks:
        obj(task, "tarea")
        tid = string(task["id"], "id", 100)
        c = string(task["classification"], "clase")
        require(c in CLASSIFICATIONS, "clasificación de cola")
        counts[c] += 1
        if c == "eligible":
            require(task["scope"] == "internal" and task["recommendation"] in ("proposal_only", "deferred_capacity"), "propuesta no interna")
            require(tid not in eligible, "id elegible repetido")
            eligible.add(tid)
        for why in seq(task["reasons"], "razones", 100):
            string(why, "razón", 250)
    id_counts = Counter(t["id"] for t in tasks)
    require(all(t["classification"] == "blocked" and "duplicate_id" in t["reasons"]
                for t in tasks if id_counts[t["id"]] > 1), "id repetido no bloqueado")
    require(dict(counts) == data["counts"], "cola: recuento incoherente")
    proposals = seq(data["proposed_order"], "propuestas", 500)
    deferred = seq(data["deferred_capacity"], "aplazadas", 500)
    require(len(set(proposals + deferred)) == len(proposals + deferred)
            and set(proposals + deferred) <= eligible, "propuesta inválida")
    return tasks


def verify_experiments(data):
    require(data["classification"] == "SYNTHETIC_OFFLINE_EXPERIMENTS", "clase experimentos")
    false(data["auto_applied"], "automodificación")
    false(data["deployment"], "despliegue")
    zero(data["real_actions"], "acciones reales")
    cases = seq(data["results"], "casos", 2000)
    seen = set()
    for case in cases:
        obj(case, "caso")
        department(case["department"]); require(case["department"] != "D13", "D13 excluido")
        cid = string(case["id"], "caso", 100)
        require(cid not in seen, "caso repetido"); seen.add(cid)
        require(case["decision"] == "PENDING_HUMAN_REVIEW" and type(case["criterion_met"]) is bool, "decisión")
        criterion = obj(case["criterion"], "criterio")
        b = number(case["baseline"], "línea base")
        c = number(case["candidate"], "candidato")
        require(criterion["direction"] in ("lower", "higher"), "dirección")
        delta = (b-c if criterion["direction"] == "lower" else c-b)
        require(type(case["observed_improvement"]) is int and case["observed_improvement"] == delta
                and case["criterion_met"] == (delta >= number(criterion["minimum_improvement"], "umbral")), "resultado incoherente")
        string(case["hypothesis"], "hipótesis", 2000); string(case["limit"], "límite", 2000)
    return cases


def verify_interop(data):
    require(data["kind"] == "OFFLINE_INTEROP_REHEARSAL_NOT_INTEGRATION" and data["approval"] == "NO_EVALUADA", "interoperabilidad: clase")
    false(data["automatic_application"], "autoaplicación")
    false(data["quota_verified"], "cuota")
    for k in ("real_actions", "reservations_made", "executed_units"):
        zero(data[k], k)
    verify_inventory(data["clean_inventory"])
    verify_inventory(data["fault_inventory"])
    number(data["snapshot_files_verified_pre_and_post"], "snapshots")
    number(data["planned_units"], "plan")
    for k, v in obj(data["source_commits"], "commits").items():
        require(k in ("061", "062", "063", "064", "065") and isinstance(v,str) and re.fullmatch(r"[0-9a-f]{40}",v), "commit inválido")
    require(set(data["source_commits"]) == {"061","062","063","064","065"}, "procedencia incompleta")
    return data


def prepare(reports, hashes):
    require(set(reports) in (set(INPUTS), set(INPUTS)|{"status"}) and set(hashes) == set(reports), "se requieren los siete archivos")
    require(all(isinstance(v,str) and re.fullmatch(r"[0-9a-f]{64}",v) for v in hashes.values()), "hash inválido")
    catalog = verify_catalog(reports["catalog"])
    knowledge, knowledge_summary, matches = knowledge_group(reports["knowledge"])
    inventory = verify_inventory(reports["inventory"])
    jobs, planned = verify_capacity(reports["capacity"])
    tasks = verify_queue(reports["queue"])
    experiments = verify_experiments(reports["experiments"])
    interop = verify_interop(reports["interop"])
    if "status" in reports:
        status = reports["status"]
        require(status["classification"] == "OFFLINE_CLI_RESULTS_NOT_REAL_ACTIONS"
                and status["approval"] == "NO_EVALUADA" and status["complete"] is True, "estado CLI")
        false(status["automatic_application"], "CLI autoaplicación")
        false(status["quota_verified"], "CLI cuota")
        zero(status["executed_units"], "CLI ejecución")
        zero(status["reservations_made"], "CLI reservas")
        require(status["index_sha256"] == hashes["inventory"] and not reports["inventory"]["needs_review"]
                and status["artifact_matches"] == reports["inventory"]["physical_counts"].get("COINCIDE",0),
                "índice CLI no coincide")
        require(status["planned_units"] == planned and status["proposed_order"] == reports["queue"]["proposed_order"]
                and status["experiments"] == len(experiments) and status["queries"] == len(matches)
                and status["matches"] == matches, "estado CLI incoherente")
    return catalog, knowledge, knowledge_summary, inventory, jobs, planned, tasks, experiments, interop


def esc(value):
    require(not has_sensitive_marker(str(value)), "posible dato sensible")
    return html.escape(str(value), quote=True)


def list_items(items, empty="Ninguno en este informe."):
    return "<ul>" + "".join(f"<li>{esc(v)}</li>" for v in items) + "</ul>" if items else f"<p class=muted>{esc(empty)}</p>"


def chip(label, kind="neutral"):
    return f'<span class="chip {kind}">{esc(label)}</span>'


def table(headers, rows, caption):
    return ("<div class=tablewrap><table><caption>"+esc(caption)+"</caption><thead><tr>"
        +"".join(f'<th scope="col">{esc(v)}</th>' for v in headers)+"</tr></thead><tbody>"
        +"".join("<tr>"+"".join(f"<td>{esc(v)}</td>" for v in row)+"</tr>" for row in rows)
        +"</tbody></table></div>")


def render(reports, hashes):
    catalog, know, report, inventory, jobs, planned, tasks, experiments, interop = prepare(reports, hashes)
    q = reports["queue"]
    e = reports["experiments"]
    inv = reports["inventory"]
    blocks = [t for t in tasks if t["classification"] in ("blocked", "unavailable", "waiting_dependency")]
    # Solo se cuentan acciones declaradas por los reportes offline. Una declaración no es telemetría.
    top = [
        ("Fichas consultables", report["loaded_card_count"], "Corpus curado, revisión pendiente"),
        ("Tareas propuestas", len(q["proposed_order"]), "Cola ficticia; nunca ejecutadas"),
        ("Tareas bloqueadas", q["counts"].get("blocked",0), "Detección en fixture"),
        ("Unidades estimadas", planned, "Capacidad hipotética; no uso real"),
    ]
    metrics = "".join(f'<article class=metric><span>{esc(lbl)}</span><strong>{esc(val)}</strong><small>{esc(note)}</small></article>' for lbl,val,note in top)
    fact = f'<p>Consulta del corpus: {report["loaded_card_count"]} fichas, {report["loaded_department_count"]} departamentos, {len(know)} coincidencias devueltas por las consultas. Fuentes externas: <strong>no verificadas en la búsqueda</strong>.</p>'
    inv_rows = [[k,v] for k,v in sorted(inventory.items())]
    facts = fact + table(["Estado físico", "Archivos"], inv_rows, "Inventario · formato REGI-062 · datos de prueba")
    facts += f'<p>Duplicados: {len(inv["duplicates"])} grupos. Aprobación: <strong>no evaluada</strong>.</p>'
    facts += f'<p>Ensayo REGI-066: {interop["snapshot_files_verified_pre_and_post"]} archivos snapshot verificados antes/después, {interop["clean_inventory"]["physical_counts"].get("COINCIDE",0)} resultados coincidentes; prueba negativa: {interop["fault_inventory"]["physical_counts"].get("AUSENTE",0)} ausentes, {interop["fault_inventory"]["physical_counts"].get("CAMBIADO",0)} cambiados.</p>'
    proposals = table(["Trabajo", "Planificadas", "Pendientes", "Exclusión"], [[j["id"],j["planned_units"],j["remaining_units"],j["exclusion"] or "—"] for j in jobs], "Capacidad REGI-063 · unidades hipotéticas")
    proposals += "<h3>Orden sugerido (REGI-064)</h3>" + list_items(q["proposed_order"])
    proposals += "<h3>Aplazadas por capacidad</h3>" + list_items(q["deferred_capacity"])
    proposals += table(["Caso", "Área", "Base", "Candidato", "Criterio"], [[c["id"],c["department"],c["baseline"],c["candidate"],"Cumple fixture" if c["criterion_met"] else "No cumple fixture"] for c in experiments], "REGI-065 · decisiones pendientes de revisión humana")
    blocked = table(["Tarea", "Clasificación declarada", "Razones"], [[t["id"],t["classification"],", ".join(t["reasons"]) or "—"] for t in blocks], "Bloqueos y dependencias del ejemplo de cola")
    blocked += "<p class=muted>Estas clasificaciones pertenecen a la cola ficticia; no son las reservas reales del registro Nexo–ChatGPT.</p>"
    cards = []
    for key, (name,status) in sorted(catalog.items()):
        groups = []
        if key == "D13":
            groups.append("<p class=muted>Área excluida del alcance operativo; sin propuestas.</p>")
        else:
            for k in know:
                if key in k["department_ids"]:
                    groups.append(f'<h4>Referencia curada</h4><p>{esc(k["publisher"])} · {esc(k["title"])} · {esc(k["observed_date"])}</p>'
                                  f'<p>{esc(k["claim"])}</p><p>{chip("Referencia, no verificación externa")} {chip(k["freshness"])}</p>'
                                  f'<h4>Propuesta de acción</h4><p>{esc(k["action"])}</p><p class=muted>{esc(k["limitation"])} Vence: {esc(k["expires_after_utc_date"])}</p>')
            for c in experiments:
                if c["department"] == key:
                    groups.append(f'<h4>Experimento sintético {esc(c["id"])}</h4><p>{esc(c["hypothesis"])}</p>'
                                  f'<p>Base {esc(c["baseline"])} → candidato {esc(c["candidate"])} · {chip("Cumple criterio" if c["criterion_met"] else "No cumple criterio", "ok" if c["criterion_met"] else "warn")}</p>'
                                  f'<p class=muted>Revisión humana pendiente. {esc(c["limit"])}</p>')
            scope = [LABELS[k] for k, ds in SCOPES.items() if key in ds]
            if scope:
                groups.append("<h4>Herramientas relacionadas</h4>"+list_items(scope)+"<p class=muted>Ámbito funcional del módulo; no atribución de tareas ni actividad al departamento.</p>")
            if not groups:
                groups.append("<p class=muted>Sin resultados de departamento explícitamente atribuidos en estas entradas.</p>")
        cards.append(f'<article id="{esc(key)}" class="dept"><h3>{esc(key)} · {esc(name)}</h3><p class=muted>Catálogo declarado: {esc(status)}. Actividad real: sin telemetría.</p>'+ "".join(groups) +"</article>")
    prov = table(["Origen", "SHA-256 del archivo leído"], [[LABELS[k],hashes[k]] for k in (*INPUTS, "status") if k in hashes], "Trazabilidad local de entradas (no autenticación de su veracidad)")
    commits = list_items([f"REGI-{k}: {v}" for k,v in sorted(interop["source_commits"].items())])
    status_note = "<p>REGI-069: estado consistente con las salidas leídas e índice SHA-256 cotejado; no es aprobación.</p>" if "status" in reports else ""
    return f'''<!doctype html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'; connect-src 'none'">
<meta name="referrer" content="no-referrer"><title>REGI · tablero offline de resultados</title>
<style>
:root{{color-scheme:light dark;--bg:#0d1725;--panel:#17263a;--ink:#f0f5ff;--muted:#c0ccdb;--accent:#95e6d3;--line:#42536a;--warn:#ffd6a7}}
*{{box-sizing:border-box}}html{{scroll-behavior:auto}}body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.58 system-ui,sans-serif;overflow-wrap:anywhere}}main,header{{width:100%;max-width:1220px;min-width:0;margin:auto;padding:1.3rem}}header{{padding-top:2.4rem}}h1{{font-size:clamp(1.7rem,4vw,2.7rem);line-height:1.2;margin:.35rem 0}}h2{{margin:0 0 .7rem;font-size:1.4rem}}h3{{line-height:1.35;font-size:1.12rem}}h4{{margin-bottom:.15rem}}p{{margin:.45rem 0 1rem}}a{{color:var(--accent);text-decoration:underline;text-underline-offset:.2em}}a:focus-visible{{outline:3px solid var(--warn);outline-offset:3px}}.muted,small{{color:var(--muted)}}nav{{display:flex;flex-wrap:wrap;gap:.45rem 1rem;margin-top:1.25rem}}nav a{{padding:.5rem .3rem}}section{{max-width:100%;min-width:0;margin:0 0 1.1rem;background:var(--panel);border:1px solid var(--line);border-radius:1rem;padding:1.1rem}}.metrics,.departments{{min-width:0;max-width:100%;display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,255px),1fr));gap:.8rem}}.metric,.dept{{padding:1rem;border:1px solid var(--line);border-radius:.7rem;background:var(--bg);min-width:0}}.metric strong{{font-size:2rem;display:block;color:var(--accent)}}.metric small{{display:block}}.chip{{display:inline-block;padding:.1rem .5rem;border:1px solid var(--line);border-radius:.3rem;font-size:.86rem;color:var(--muted)}}.ok{{color:var(--accent)}}.warn{{color:var(--warn)}}.tablewrap{{width:100%;max-width:100%;min-width:0;overflow-x:auto;margin:1rem 0}}table{{border-collapse:collapse;width:100%;max-width:100%;table-layout:fixed;text-align:left}}caption{{text-align:left;font-weight:bold;margin-bottom:.6rem}}td,th{{padding:.55rem;border-bottom:1px solid var(--line);vertical-align:top;overflow-wrap:anywhere}}th{{color:var(--accent)}}.dept{{overflow-wrap:anywhere}}.notice{{border-left:4px solid var(--warn);padding:.8rem;background:var(--bg)}}.dept ul,ul{{max-width:100%;min-width:0;padding-left:1.3rem;overflow-wrap:anywhere}}#evidencia li,#evidencia td{{overflow-wrap:anywhere;word-break:break-word}}.skip{{position:absolute;left:-1000px}}.skip:focus{{position:static}}@media(max-width:600px){{header,main{{padding:.8rem}}section{{padding:.8rem}}}}
</style></head>
<body><a class=skip href="#contenido">Saltar a resultados</a><header>
<h1>REGI · resultados por departamento</h1><p class=muted>Instantánea local de herramientas REGI-061 a 066. No es un panel conectado a producción.</p>
<nav aria-label="Secciones"><a href="#hechos">Hechos comprobables</a><a href="#propuestas">Propuestas</a><a href="#bloqueos">Bloqueos</a><a href="#actividad">Actividad real</a><a href="#departamentos">Departamentos</a><a href="#evidencia">Evidencia</a></nav>
</header><main id="contenido"><div class=metrics>{metrics}</div>
<section id="actividad"><h2>Actividad real</h2><p class=notice><strong>No hay telemetría de agentes, cuotas ni cuentas.</strong> Los informes offline declaran 0 acciones externas/reales, 0 reservas y 0 unidades ejecutadas. Esto no demuestra inactividad global; no se puede inferir actividad viva, producción ni autonomía.</p></section>
<section id="hechos"><h2>Hechos comprobables en las salidas</h2>{facts}<p class=muted>Mediciones de archivos y resultados reproducibles, no aceptación de producto ni ejecución de agentes.</p></section>
<section id="propuestas"><h2>Propuestas y simulaciones</h2>{proposals}</section>
<section id="bloqueos"><h2>Bloqueos detectados</h2>{blocked}</section>
<section id="departamentos"><h2>42 departamentos</h2><p>Se muestran únicamente referencias, experimentos o ámbitos funcionales que constan en las entradas. No se asignan perfiles ni se marca actividad viva.</p><div class=departments>{"".join(cards)}</div></section>
<section id="evidencia"><h2>Evidencia y procedencia</h2>{prov}{status_note}<h3>Commits declarados por REGI-066</h3>{commits}<p class=muted>Los hashes son de los bytes locales leídos, no autentican las fuentes, permisos, aprobación ni fechas de actualización. No se han leído cuentas externas.</p></section>
</main></body></html>'''


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    for key in INPUTS:
        parser.add_argument("--"+key, type=Path, required=True)
    parser.add_argument("--status", type=Path, help="Estado integrado REGI-069 opcional")
    parser.add_argument("--output", type=Path, required=True, help="Archivo nuevo; no sobrescribe")
    args = parser.parse_args(argv)
    try:
        reports, hashes = {}, {}
        for key in INPUTS:
            reports[key], hashes[key] = read_report(getattr(args,key))
        if args.status:
            reports["status"], hashes["status"] = read_report(args.status)
        document = render(reports, hashes)
        require(args.output.suffix.lower()==".html", "salida debe ser HTML")
        with checked_path(args.output).open("x", encoding="utf-8") as file:
            file.write(document+"\n")
        return 0
    except (InvalidReport, OSError, UnicodeError, KeyError, TypeError, ValueError, RecursionError, RuntimeError) as err:
        # No se muestran valores ni rutas locales del archivo.
        print("Entrada o salida inválida: no se generó un tablero válido.", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
