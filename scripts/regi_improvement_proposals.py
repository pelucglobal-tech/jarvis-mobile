#!/usr/bin/env python3
"""Turn structural audit signals into owner-reviewed improvement proposals; never edits source content."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path

TOPIC_ACTIONS = {
    "objetivo_y_publico": ("Aclarar público y resultado esperado", "Añadir una sección breve que identifique a quién va dirigido el recurso, qué necesidad aborda y qué resultado realista ofrece."),
    "instrucciones_y_pasos": ("Completar instrucciones paso a paso", "Revisar si el lector puede aplicar el contenido sin ayuda; añadir pasos ordenados y criterios para saber cuándo termina cada uno."),
    "ejemplos_practicos": ("Incorporar ejemplos prácticos", "Añadir un ejemplo original y contextualizado que muestre cómo aplicar el concepto, sin presentar resultados como garantizados."),
    "plantillas_y_ejercicios": ("Añadir práctica reutilizable", "Preparar una plantilla, ejercicio o lista de trabajo que permita aplicar el contenido."),
    "revision_y_calidad": ("Incluir una comprobación de calidad", "Añadir una lista de verificación para detectar errores y revisar el resultado antes de utilizarlo."),
    "fuentes_y_privacidad": ("Reforzar fuentes, derechos y privacidad", "Identificar fuentes verificables, explicar límites de uso y recordar que no deben introducirse datos personales o confidenciales."),
}

def _proposal(slug: str, kind: str, key: str, title: str, action: str) -> dict:
    raw = "|".join((slug, kind, key))
    proposal_id = "PROP-" + hashlib.sha256(raw.encode("utf-8")).hexdigest()[:12].upper()
    return {"id": proposal_id, "product": slug, "signal_type": kind, "signal": key,
            "title": title, "proposed_action": action,
            "status": "pendiente_revision_propietario", "owner_approval_required": True,
            "automatic_changes_allowed": False, "publication_authorized": False}

def build_proposals(coverage: dict, draft_audit: dict | None = None) -> dict:
    proposals = []
    for product in coverage.get("products", []):
        slug = str(product.get("slug", "producto"))
        for topic in sorted(set(product.get("possible_gaps", []))):
            title, action = TOPIC_ACTIONS.get(topic, ("Revisar cobertura temática", "Comprobar manualmente si este tema necesita ampliación."))
            proposals.append(_proposal(slug, "posible_hueco_tematico", topic, title, action))
    if draft_audit:
        for product in draft_audit.get("products", []):
            slug = str(product.get("slug", "borrador"))
            for issue in sorted(set(product.get("issues", []))):
                if issue.startswith("missing:"):
                    doc = issue.split(":", 1)[1]
                    action = f"Preparar el documento {doc} como borrador y someterlo a revisión; no generarlo ni modificarlo automáticamente."
                elif issue.startswith("placeholders:"):
                    doc = issue.split(":", 1)[1]
                    action = f"Revisar manualmente los marcadores pendientes en {doc} y sustituirlos solo tras verificar el contenido."
                elif issue.startswith("empty:") or issue.startswith("invalid_utf8:"):
                    doc = issue.split(":", 1)[1]
                    action = f"Comprobar el archivo {doc}, recuperar su contenido válido y revisar la versión antes de aceptarla."
                elif issue == "guide_too_short":
                    action = "Evaluar si la guía necesita más explicación, ejemplos y pasos aplicables; definir el alcance con el propietario."
                elif issue == "sample_too_short":
                    action = "Evaluar si la muestra gratuita permite entender el valor del recurso sin prometer resultados."
                else:
                    action = f"Investigar la incidencia {issue} y proponer una corrección para revisión humana."
                proposals.append(_proposal(slug, "incidencia_documental", issue, "Resolver incidencia: " + issue, action))
    proposals.sort(key=lambda item: (item["product"], item["signal_type"], item["signal"], item["id"]))
    return {"schema_version": 1, "proposal_count": len(proposals), "proposals": proposals,
            "human_review_required": True, "owner_approval_required": True,
            "automatic_changes_allowed": False, "source_files_modified": False,
            "new_versions_created": False, "publication_authorized": False,
            "spending_authorized": False, "external_actions_performed": False}

def write_proposals(coverage_path: Path, output_json: Path, output_markdown: Path,
                    draft_audit_path: Path | None = None) -> dict:
    outputs = (Path(output_json), Path(output_markdown))
    if any(path.exists() for path in outputs):
        raise ValueError("output_exists_no_overwrite")
    coverage = json.loads(Path(coverage_path).read_text(encoding="utf-8"))
    draft = json.loads(Path(draft_audit_path).read_text(encoding="utf-8")) if draft_audit_path else None
    result = build_proposals(coverage, draft)
    lines = ["# Propuestas de mejora para revisión del propietario", "",
             "Estas propuestas derivan de señales estructurales; no prueban que el contenido esté mal ni lo modifican.", "",
             "Estado: PENDIENTE DE REVISIÓN. No se crean versiones ni se autoriza publicación, gasto o acciones externas.", ""]
    for item in result["proposals"]:
        lines.extend([f"## {item['id']} · {item['product']}", "", f"- Tipo: {item['signal_type']}",
                      f"- Señal: {item['signal']}", f"- Propuesta: {item['title']}",
                      f"- Acción sugerida: {item['proposed_action']}", "- Aprobación del propietario: obligatoria", ""])
    if not result["proposals"]:
        lines.append("No se detectaron señales para proponer mejoras en estos informes.")
    for path in outputs:
        path.parent.mkdir(parents=True, exist_ok=True)
    Path(output_json).write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    Path(output_markdown).write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("coverage_json")
    parser.add_argument("output_json")
    parser.add_argument("output_markdown")
    parser.add_argument("--draft-audit")
    args = parser.parse_args()
    result = write_proposals(Path(args.coverage_json), Path(args.output_json), Path(args.output_markdown),
                             Path(args.draft_audit) if args.draft_audit else None)
    print(f"{result['proposal_count']} propuestas preparadas; requieren aprobación del propietario.")

if __name__ == "__main__":
    main()
