#!/usr/bin/env python3
"""Build a deterministic, owner-reviewed improvement backlog from product audits."""
import argparse
import hashlib
import json
from pathlib import Path


def _item(product, kind, priority, title, reason, action):
    stable = "|".join((product, kind, title))
    return {
        "id": hashlib.sha256(stable.encode("utf-8")).hexdigest()[:12],
        "product": product,
        "type": kind,
        "priority": priority,
        "title": title,
        "reason": reason,
        "recommended_action": action,
        "status": "pendiente_revision_propietario",
        "owner_approval_required": True,
        "automatic_changes_allowed": False,
    }


def build_improvement_queue(catalog_rows, repetition_matches=()):
    queue = []
    for row in catalog_rows:
        product = str(row.get("product", "producto"))
        if row.get("readiness") == "documentacion_incompleta":
            missing = row.get("missing_items") or "documentos requeridos"
            queue.append(_item(
                product, "documentacion", "alta",
                "Completar documentación del producto",
                "Faltan documentos o no superan la comprobación de lectura: " + str(missing),
                "Crear o reparar los documentos ausentes y volver a ejecutar la auditoría."
            ))
        elif row.get("readiness") == "listo_para_revision_humana":
            queue.append(_item(
                product, "revision_editorial", "media",
                "Realizar revisión editorial humana",
                "La documentación básica existe; esto no acredita calidad, derechos ni demanda.",
                "Revisar exactitud, utilidad, fuentes, licencias, privacidad y accesibilidad."
            ))
        if row.get("document_issues"):
            queue.append(_item(
                product, "integridad_documental", "alta",
                "Resolver incidencias de lectura",
                str(row["document_issues"]),
                "Corregir archivos vacíos, ilegibles o dañados y repetir el control."
            ))
    for match in repetition_matches:
        left, right = match["left"], match["right"]
        for side, other in ((left, right), (right, left)):
            product = str(side["product"])
            queue.append(_item(
                product, "posible_repeticion", "media",
                "Revisar posible contenido repetido",
                f"Posible similitud {match['similarity']:.1%} con {other['product']}/{other['file']}.",
                "Comparar ambos pasajes en contexto; confirmar reutilización legítima o reescribir si procede."
            ))
    queue.sort(key=lambda item: (
        {"alta": 0, "media": 1, "baja": 2}[item["priority"]],
        item["product"], item["type"], item["id"]
    ))
    return queue


def render_markdown(queue):
    lines = [
        "# Cola de mejoras de Aula Digital", "",
        "Estado: PROPUESTAS · APROBACIÓN DEL PROPIETARIO PENDIENTE.", "",
        f"- Acciones propuestas: {len(queue)}",
        "- Ninguna tarea se ha ejecutado ni aprobado automáticamente.",
        "- No se modifican productos, no se publica, no se gasta y no se contacta con terceros.",
        "", "## Acciones pendientes", ""
    ]
    if not queue:
        lines.append("No hay incidencias automáticas detectadas. La revisión humana sigue siendo necesaria.")
    for item in queue:
        lines.extend([
            f"### [{item['priority'].upper()}] {item['product']} · {item['title']}",
            "",
            f"- ID: `{item['id']}`",
            f"- Motivo: {item['reason']}",
            f"- Acción sugerida: {item['recommended_action']}",
            "- Estado: pendiente de revisión del propietario.",
            ""
        ])
    return "\n".join(lines)


def write_queue(catalog_rows, repetition_matches, json_path, markdown_path):
    json_path, markdown_path = Path(json_path), Path(markdown_path)
    if json_path.exists() or markdown_path.exists():
        raise ValueError("Una de las salidas ya existe; no se sobrescribirá")
    queue = build_improvement_queue(catalog_rows, repetition_matches)
    json_path.parent.mkdir(parents=True, exist_ok=True)
    markdown_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps({
        "schema_version": 1,
        "items": queue,
        "owner_approval_required": True,
        "automatic_changes_allowed": False,
        "publication_authorized": False,
        "spending_authorized": False,
        "external_actions_performed": False,
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    markdown_path.write_text(render_markdown(queue), encoding="utf-8")
    return queue


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("catalog_csv")
    parser.add_argument("--json", required=True)
    parser.add_argument("--markdown", required=True)
    args = parser.parse_args()
    import csv
    with Path(args.catalog_csv).open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    queue = write_queue(rows, (), args.json, args.markdown)
    print(f"Acciones propuestas: {len(queue)}; cambios automáticos: 0; aprobación requerida: sí.")


if __name__ == "__main__":
    main()
