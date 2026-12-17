#!/usr/bin/env python3
"""Prepare a human-reviewed product version note from two integrity manifests."""
import argparse
import json
from pathlib import Path

from scripts.regi_manifest_diff import compare_manifests


def suggest_version(previous, comparison):
    parts = previous.split(".")
    if len(parts) != 3 or any(not part.isdigit() for part in parts):
        raise ValueError("La versión debe tener formato MAJOR.MINOR.PATCH")
    major, minor, patch = map(int, parts)
    if comparison["removed"]:
        major += 1
        minor = patch = 0
        reason = "Hay archivos eliminados; se propone revisar un cambio mayor."
    elif comparison["changed"]:
        minor += 1
        patch = 0
        reason = "Hay archivos modificados; se propone revisar una versión menor."
    elif comparison["added"]:
        minor += 1
        patch = 0
        reason = "Hay archivos añadidos; se propone revisar una versión menor."
    else:
        patch += 1
        reason = "No hay cambios de contenido detectados; revisar si procede una revisión técnica."
    return {"suggested": f"{major}.{minor}.{patch}", "reason": reason}


def build_version_review(previous_manifest, current_manifest, previous_version):
    comparison = compare_manifests(previous_manifest, current_manifest)
    version = suggest_version(previous_version, comparison)
    return {
        "product": comparison["product"],
        "previous_version": previous_version,
        "suggested_version": version["suggested"],
        "version_reason": version["reason"],
        "changes": {
            "added": comparison["added"],
            "changed": comparison["changed"],
            "removed": comparison["removed"],
            "unchanged": comparison["unchanged"],
        },
        "review_status": "pendiente_revision_propietario",
        "version_bump_applied": False,
        "owner_approval_required": True,
        "publication_authorized": False,
        "external_actions_performed": False,
        "spending_authorized": False,
    }


def render_markdown(review):
    lines = [
        f"# Propuesta de versión · {review['product']}", "",
        "Estado: BORRADOR · NO APLICADO.", "",
        f"- Versión actual declarada: {review['previous_version']}",
        f"- Versión sugerida: {review['suggested_version']}",
        f"- Motivo: {review['version_reason']}",
        "- Cambio de versión aplicado: NO.",
        "- Aprobación del propietario: PENDIENTE.",
        "", "## Cambios detectados", ""
    ]
    for key, label in (("added", "Archivos añadidos"), ("changed", "Archivos modificados"),
                       ("removed", "Archivos eliminados"), ("unchanged", "Sin cambios")):
        lines.extend([f"### {label}", ""])
        values = review["changes"][key]
        lines.extend([f"- `{value}`" for value in values] if values else ["- Ninguno."])
        lines.append("")
    lines.extend([
        "## Comprobaciones antes de aceptar", "",
        "- [ ] Revisar el contenido real de cada cambio.",
        "- [ ] Comprobar compatibilidad y documentación.",
        "- [ ] Confirmar que no se han eliminado elementos necesarios.",
        "- [ ] Aprobar expresamente la nueva versión.",
        "", "No se ha modificado el producto, publicado ni distribuido nada.", ""
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifiesto_anterior")
    parser.add_argument("manifiesto_actual")
    parser.add_argument("--version-actual", required=True)
    parser.add_argument("--salida", required=True)
    args = parser.parse_args()
    destination = Path(args.salida)
    if destination.exists():
        raise ValueError("El informe ya existe; no se sobrescribirá")
    review = build_version_review(args.manifiesto_anterior, args.manifiesto_actual, args.version_actual)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(render_markdown(review), encoding="utf-8")
    print(json.dumps(review, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
