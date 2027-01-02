#!/usr/bin/env python3
"""Offline document from one freshly executed, bounded REGI cycle.

No publication, inference, third-party access, or autonomous agent activation.
This report describes local results, not verified account or production facts.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

from regi_internal_executor import PLAN, ROOT, execute
from regi029_department_review import department_review
from regi_profile_reviewers import PROFILES, digest


def render_cycle(summary: dict, reference: str) -> str:
    """Validate a complete bounded result before rendering counts only.

    Reference is an operator-supplied commit label, not a certificate.
    No untrusted free text, event payloads, source URLs or file paths are rendered.
    """
    if not isinstance(reference, str) or not re.fullmatch(r"[a-f0-9]{40}", reference):
        raise ValueError("invalid_reference_label")
    if summary.get("worker") != "REGI_BOUNDED_INTERNAL_EXECUTOR":
        raise ValueError("wrong_worker")
    run_id = summary.get("run_id")
    if not isinstance(run_id, str) or not re.fullmatch(r"doc-[0-9]{8}T[0-9]{12}Z", run_id):
        raise ValueError("wrong_document_run_id")
    if any(type(summary.get(k)) is not int or summary[k] != 0
           for k in ("tasks_failed", "external_actions", "ai_calls", "spending_eur")):
        raise ValueError("unsafe_or_failed_cycle")
    events = summary["events"]
    plan = {t["task_id"]:t["operation"] for t in PLAN}
    if (len(events) != len(plan) or {e["task_id"]:e["operation"] for e in events} != plan
            or any(e["status"]!="completed" for e in events)
            or summary["tasks_completed"] != len(plan) or summary["tasks_total"] != len(plan)):
        raise ValueError("incomplete_or_mismatched_cycle")
    delivery = summary["cycle_delivery_evidence"]
    checks, details = department_review(events, delivery)
    if not all(v is True for v in checks.values()):
        raise ValueError("department_evidence_not_reconciled")
    reviews = summary["profile_review_execution"]
    items = reviews["results"]
    if (reviews.get("run_id") != run_id or len(items) != len(PROFILES)
            or {r["profile_id"] for r in items} != set(PROFILES)
            or reviews["unique_profile_review_jobs_executed"] != len(PROFILES)
            or reviews["review_jobs_passed"] != len(PROFILES)
            or reviews["review_jobs_failed"] != 0
            or any(type(reviews.get(k)) is not int or reviews[k] != 0 for k in
                ("autonomous_agents_activated", "permissions_changed", "ai_calls", "external_actions", "spending_eur"))):
        raise ValueError("reviewer_scope_not_reconciled")
    for item in items:
        profile = item["profile_id"]
        dept, task = PROFILES[profile]
        if (item["department_id"] != dept or item["review_task"] != task or item["status"]!="review_passed"
                or not item["checks"] or not all(v is True for v in item["checks"].values())
                or item["review_output_sha256"] != digest({"checks":item["checks"],"details":item["review_details"]})
                or item["profile_permissions_changed"] is not False
                or item["persistent_agent_activation"] is not False
                or not item["input_task_ids"] or not set(item["input_task_ids"]) <= set(plan)
                or any(type(item.get(k)) is not int or item[k] != 0 for k in ("ai_calls","external_actions","spending_eur"))):
            raise ValueError("profile_evidence_invalid")
    # Render only fixed identifiers and validated nonnegative counts, never
    # free-form review notes, packet next steps or result payloads.
    packets = {p["department_id"] for p in delivery["review_packets"]}
    by_dept = {}
    for item in items:
        by_dept.setdefault(item["department_id"], []).append(item["profile_id"])
    lines = [
        "# REGI — informe interno de un ciclo local",
        "",
        f"- Identificador del ciclo: `{run_id}`.",
        f"- Referencia de revisión aportada: `{reference}` (no certifica por sí sola el checkout).",
        f"- Operaciones completadas: {len(plan)}, de las cuales {delivery['tasks_completed_repository_scope']} leen material real de repositorio y {delivery['tasks_completed_fixture_scope']} usan datos de prueba.",
        f"- Revisiones deterministas correctas: {len(PROFILES)}. Agentes autónomos persistentes activados: 0.",
        f"- Departamentos con enlaces a resultados reales compartidos: {details['departments_with_repository_links']}. Paquetes preparados, no ejecutados: {len(packets)}.",
        "- Gastos, inferencias y acciones externas de esta ejecución: 0.",
        "",
        "Los enlaces de evidencia reutilizan operaciones comunes. No representan 42 ejecuciones independientes; no deben sumarse como tales.",
        "No acredita cuota de proveedor, sincronización física, voz real, derechos, publicación, ingresos ni despliegue.",
        "",
        "| Departamento | Enlaces reales | Enlaces de prueba | Paquete preparado | Revisores en este ciclo |",
        "|---|---:|---:|---|---|",
    ]
    for row in sorted(delivery["department_evidence"], key=lambda r:r["department_id"]):
        dept = row["department_id"]
        if dept == "D13":
            lines.append("| D13 | 0 | 0 | Excluido por propietario | — |")
        else:
            label = "Sí, no ejecutado" if dept in packets else "No"
            reviewers = ", ".join(sorted(by_dept.get(dept, ()))) or "—"
            lines.append(f"| {dept} | {row['related_repository_results']} | {row['related_fixture_tests']} | {label} | {reviewers} |")
    lines += ["", "## Alcance de las revisiones nuevas", "",
              "- A009: legibilidad de subtítulos provisionales, no sincronía de audio real.",
              "- A010: control editorial y límites de aprobación, no derechos ni venta.",
              "- A017: coherencia de fuentes curadas y propuestas, no comprobación externa.",
              "- A061: reconciliación de evidencias compartidas, no ejecución independiente de departamentos.",
              "- A044: integridad y correspondencia del catálogo público de borradores; no valida derechos, precio, IVA, cuenta, pasarela ni ventas.",
              "- A047: inventario de evidencias de derechos pendientes del kit y pilotos; no verifica licencias ni desbloquea distribución.",
              "- A060: comprobaciones estáticas del código de navegación, directorio y alternativa de sede; no acredita comportamiento en navegador, dispositivos ni conformidad WCAG.",
              "- A033: identidades y estados de los 66 perfiles, permisos declarados y registro acotado de revisores; los permisos legados omitidos no se conceden ni se verifica acceso real.",
              "- A051: revisión estática de ramas, permisos y gates de workflows; no verifica ajustes de GitHub, credenciales, despliegue o seguridad absoluta.",
              "- A045: cotejo documental de los originales 071 y ensayo supervisado 090; no acredita recuperación de cola real.",
              "- A055: cotejo de hitos y dependencias con registro y ciclo actual; sin plazos inventados ni aprobación de ejecución.",
              "- A057: ensayo local desechable de integridad, detección y regeneración del corpus y evidencias CLI/tablero; no acredita recuperación de memoria real, nube ni sincronización.", ""]
    return "\n".join(lines)


def main(argv=None):
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--reference", required=True, help="Etiqueta SHA de la revisión, aportada por el operador.")
    cli.add_argument("--output", required=True, type=Path, help="Documento de salida nuevo; no sobrescribe.")
    args = cli.parse_args(argv)
    try:
        # Validate before executing and refuse an existing destination.
        if Path.cwd().resolve() != ROOT or not re.fullmatch(r"[a-f0-9]{40}", args.reference):
            raise ValueError("invalid_checkout_or_reference")
        if args.output.exists() or args.output.is_symlink() or not args.output.parent.is_dir():
            raise ValueError("output_unavailable")
        run_id = datetime.now(timezone.utc).strftime("doc-%Y%m%dT%H%M%S%fZ")
        document = render_cycle(execute(run_id=run_id), args.reference)
        with args.output.open("x", encoding="utf-8") as file:
            file.write(document)
        print(f"Documento interno generado: {len(PLAN)} operaciones y {len(PROFILES)} revisiones reconciliadas.")
        return 0
    except (OSError, ValueError, KeyError, TypeError, RuntimeError, AttributeError):
        print("REGI-030: informe bloqueado; entrada o evidencia inconsistente.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
