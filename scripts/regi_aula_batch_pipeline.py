#!/usr/bin/env python3
"""Run the offline Aula Digital preparation pipeline; never publishes or contacts anyone."""
import argparse
import csv
import json
import os
import shutil
import tempfile
from pathlib import Path

from scripts.regi_catalog_readiness import audit_catalog
from scripts.regi_editorial_brief_generator import generate
from scripts.regi_product_manifest import write_manifest
from scripts.regi_product_package import package_product
from scripts.regi_content_repetition_audit import find_repetitions, render_report
from scripts.regi_production_planner import build_plan
from scripts.regi_product_improvement_queue import write_queue
from scripts.regi_product_scaffold_generator import generate_scaffolds
from scripts.regi_portfolio_dashboard import build_dashboard
from scripts.regi_draft_content_audit import write_report as audit_draft_content
from scripts.regi_product_editorial_map import build_map as build_editorial_map
from scripts.regi_product_coverage_audit import write_report as audit_product_coverage
from scripts.regi_improvement_proposals import write_proposals as build_improvement_proposals

DEFAULT_CATALOG = Path("products/aula-digital")
DEFAULT_IDEAS = DEFAULT_CATALOG / "IDEAS_EJEMPLO.csv"
DEFAULT_PLAN = DEFAULT_CATALOG / "PLAN_PRODUCCION_EJEMPLO.csv"




def build_owner_review_checklist(catalog_rows):
    """Create a human-review checklist; never infer or grant approval."""
    lines = [
        "# Expediente de revisión del propietario", "",
        "Estado: BORRADOR · REVISIÓN HUMANA PENDIENTE", "",
        "Este documento organiza comprobaciones. Ninguna casilla está marcada y su generación no autoriza publicación, gasto, contacto externo ni distribución.", "",
        "## Revisión común obligatoria", "",
        "- [ ] Confirmar exactitud, utilidad y claridad del contenido.",
        "- [ ] Verificar fuentes, enlaces, licencias, derechos de autor e imágenes.",
        "- [ ] Comprobar privacidad y ausencia de datos personales o credenciales.",
        "- [ ] Revisar accesibilidad, formato y funcionamiento en móvil.",
        "- [ ] Validar público objetivo y utilidad con pruebas apropiadas.",
        "- [ ] Comprobar plataforma, comisiones, condiciones, impuestos y reembolsos con información vigente.",
        "- [ ] Definir soporte, actualizaciones y tratamiento de incidencias.",
        "- [ ] Revisar el paquete final y sus huellas SHA-256.",
        "- [ ] El propietario concede o deniega expresamente la autorización de publicación.",
        "", "## Estado documental por producto", ""
    ]
    for row in catalog_rows:
        name = str(row.get("product", "producto")).replace(chr(96), "'").replace(chr(10), " ").replace(chr(13), " ")
        lines.extend([
            "### " + name, "",
            "- Estado documental automático: " + str(row.get("readiness", "desconocido")) + ".",
            "- Guía: " + str(row.get("guide_present", "no")) + "; muestra: " + str(row.get("sample_present", "no")) + "; ficha: " + str(row.get("product_sheet_present", "no")) + ".",
            "- Incidencias: " + str(row.get("document_issues") or "Ninguna detectada por la comprobación técnica."),
            "- [ ] Revisar el contenido completo de este producto.",
            "- [ ] Resolver todas las incidencias documentales y editoriales.",
            "- [ ] Aceptación expresa del propietario para este producto (no preseleccionada).", ""
        ])
    lines.extend([
        "## Decisión final", "",
        "- Decisión: PENDIENTE.",
        "- Publicación autorizada: NO.",
        "- Gastos autorizados: NO.",
        "- Contactos externos autorizados: NO.",
        "- Fecha y responsable de revisión: pendiente de completar por el propietario.", ""
    ])
    return chr(10).join(lines)


def build_quality_gate(catalog_rows, repetition_matches, packages, scaffold_manifest, draft_audit=None):
    """Summarize technical checks without granting release or publication approval."""
    blockers = []
    incomplete = [row.get("product", "producto") for row in catalog_rows
                  if row.get("readiness") != "listo_para_revision_humana"]
    if incomplete:
        blockers.append({"type": "documentacion_incompleta", "products": incomplete})
    if repetition_matches:
        blockers.append({"type": "posible_repeticion", "candidate_count": len(repetition_matches),
                         "action": "Revisión editorial humana obligatoria."})
    unverified = [item.get("product", "producto") for item in packages if not item.get("verified")]
    if unverified:
        blockers.append({"type": "paquete_no_verificado", "products": unverified})
    if draft_audit and draft_audit.get("issue_count", 0):
        blockers.append({"type": "incidencias_en_borradores",
                         "products_with_issues": draft_audit.get("products_with_issues", 0),
                         "issue_count": draft_audit.get("issue_count", 0),
                         "action": "Resolver incidencias documentales antes de la revisión editorial."})
    scaffold_count = scaffold_manifest["products_created"] if scaffold_manifest else 0
    if scaffold_count:
        blockers.append({"type": "nuevos_borradores_sin_revision",
                         "count": scaffold_count,
                         "action": "Completar contenido y revisar antes de considerar cualquier distribución."})
    return {
        "status": "requiere_revision_humana" if blockers else "comprobaciones_tecnicas_superadas_revision_humana_pendiente",
        "products_checked": len(catalog_rows),
        "packages_checked": len(packages),
        "packages_verified": len(packages) - len(unverified),
        "blockers": blockers,
        "human_review_required": True,
        "publication_authorized": False,
        "spending_authorized": False,
        "external_actions_performed": False,
    }

def run_pipeline(catalog, ideas, plan_input, output, scaffold_ideas=None):
    catalog, ideas, plan_input, output = map(Path, (catalog, ideas, plan_input, output))
    if not catalog.is_dir() or not ideas.is_file() or not plan_input.is_file():
        raise ValueError("Falta el catálogo o alguno de los CSV de entrada")
    if output.exists():
        raise ValueError("La carpeta de salida ya existe; no se sobrescribirá")
    products = sorted(p for p in catalog.iterdir() if p.is_dir() and not p.name.startswith("."))
    if not products:
        raise ValueError("El catálogo no contiene carpetas de producto")

    catalog_rows = audit_catalog(catalog)
    output.parent.mkdir(parents=True, exist_ok=True)
    stage = Path(tempfile.mkdtemp(prefix=f".{output.name}.staging-", dir=output.parent))
    try:
        with (stage / "catalogo.csv").open("w", newline="", encoding="utf-8") as handle:
            from scripts.regi_catalog_readiness import FIELDS
            writer = csv.DictWriter(handle, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(catalog_rows)

        (stage / "REVISION_PROPIETARIO.md").write_text(
            build_owner_review_checklist(catalog_rows), encoding="utf-8"
        )
        plan_rows = build_plan(plan_input, stage / "plan-produccion.csv")
        portfolio = build_dashboard(stage / "catalogo.csv", stage / "plan-produccion.csv",
                                    stage / "PANEL_CARTERA.json")
        brief_files = generate(ideas, stage / "briefs-editoriales")
        scaffold_manifest = None
        draft_audit = None
        if scaffold_ideas is not None:
            scaffold_manifest = generate_scaffolds(Path(scaffold_ideas), stage / "borradores-productos")
            draft_audit = audit_draft_content(stage / "borradores-productos", stage / "AUDITORIA_BORRADORES.json")
        editorial_map = build_editorial_map(catalog, stage / "MAPA_EDITORIAL.md")
        draft_editorial_map = (build_editorial_map(stage / "borradores-productos", stage / "MAPA_BORRADORES.md")
                               if scaffold_manifest else None)
        coverage_audit = audit_product_coverage(catalog, stage / "COBERTURA_TEMATICA.json",
                                                 stage / "COBERTURA_TEMATICA.md")
        draft_coverage_audit = (audit_product_coverage(stage / "borradores-productos",
                                                       stage / "COBERTURA_BORRADORES.json",
                                                       stage / "COBERTURA_BORRADORES.md")
                                if scaffold_manifest else None)
        improvement_proposals = build_improvement_proposals(
            stage / "COBERTURA_TEMATICA.json",
            stage / "PROPUESTAS_MEJORA.json",
            stage / "PROPUESTAS_MEJORA.md",
            stage / "AUDITORIA_BORRADORES.json" if draft_audit else None,
        )
        repetition_matches = find_repetitions(products)
        (stage / "INFORME_REPETICION_CONTENIDO.md").write_text(
            render_report(repetition_matches, len(products)), encoding="utf-8"
        )
        improvement_queue = write_queue(
            catalog_rows, repetition_matches,
            stage / "COLA_MEJORAS.json", stage / "COLA_MEJORAS.md"
        )
        manifests = []
        packages = []
        for product in products:
            manifest = write_manifest(product, stage / "inventarios" / product.name)
            manifests.append({"product": product.name, "file_count": manifest["file_count"],
                              "total_bytes": manifest["total_bytes"]})
            package = package_product(product, stage / "paquetes" / f"{product.name}.zip")
            packages.append({"product": product.name, "package": package["package"],
                             "file_count": package["file_count"], "zip_bytes": package["zip_bytes"],
                             "sha256": package["sha256"], "verified": package["verified"]})

        quality_gate = build_quality_gate(catalog_rows, repetition_matches, packages, scaffold_manifest, draft_audit)
        (stage / "CONTROL_CALIDAD.json").write_text(
            json.dumps(quality_gate, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        summary = {
            "status": "preparacion_local_completada_revision_humana_pendiente",
            "products_audited": len(catalog_rows),
            "products_ready_for_human_review": sum(
                row["readiness"] == "listo_para_revision_humana" for row in catalog_rows
            ),
            "products_with_incomplete_documents": sum(
                row["readiness"] == "documentacion_incompleta" for row in catalog_rows
            ),
            "documents_requiring_attention": sum(bool(row["document_issues"]) for row in catalog_rows),
            "production_ideas_planned": len(plan_rows),
            "editorial_briefs_created": len(brief_files),
            "product_scaffolds_created": scaffold_manifest["products_created"] if scaffold_manifest else 0,
            "product_scaffold_status": scaffold_manifest["status"] if scaffold_manifest else "no_solicitado",
            "drafts_with_content_issues": draft_audit["products_with_issues"] if draft_audit else 0,
            "draft_content_issue_count": draft_audit["issue_count"] if draft_audit else 0,
            "drafts_audited": draft_audit["products_audited"] if draft_audit else 0,
            "editorial_map_documents": editorial_map["document_count"],
            "draft_editorial_map_documents": draft_editorial_map["document_count"] if draft_editorial_map else 0,
            "possible_topic_gaps": coverage_audit["possible_gap_count"],
            "draft_possible_topic_gaps": draft_coverage_audit["possible_gap_count"] if draft_coverage_audit else 0,
            "portfolio_blockers": len(portfolio["blockers"]),
            "portfolio_products_ready_for_review": portfolio["catalog"]["ready_for_human_review"],
            "quality_gate_status": quality_gate["status"],
            "quality_gate_blockers": len(quality_gate["blockers"]),
            "inventories_created": manifests,
            "packages_created": packages,
            "content_repetition_candidates": len(repetition_matches),
            "improvement_actions_proposed": len(improvement_queue),
            "owner_review_proposals_created": improvement_proposals["proposal_count"],
            "owner_review_proposals_approved": 0,
            "improvement_actions_approved": 0,
            "publication_authorized": False,
            "external_actions_performed": False,
            "spending_authorized": False,
        }
        (stage / "RESUMEN.json").write_text(
            json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        if output.exists():
            raise ValueError("La carpeta de salida apareció durante el proceso; no se sobrescribirá")
        os.replace(stage, output)
        return summary
    finally:
        if stage.exists():
            shutil.rmtree(stage)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalogo", default=str(DEFAULT_CATALOG))
    parser.add_argument("--ideas", default=str(DEFAULT_IDEAS))
    parser.add_argument("--plan", default=str(DEFAULT_PLAN))
    parser.add_argument("--ideas-productos", default=str(DEFAULT_CATALOG / "IDEAS_PRODUCTOS_BORRADOR.csv"),
                        help="CSV opcional de ideas para generar estructuras de productos")
    parser.add_argument("--salida", required=True, help="Carpeta nueva para todos los informes")
    args = parser.parse_args()
    summary = run_pipeline(args.catalogo, args.ideas, args.plan, args.salida, args.ideas_productos)
    print("Preparación completada: "
          f"{summary['products_audited']} productos auditados, "
          f"{summary['production_ideas_planned']} ideas ordenadas y "
          f"{summary['editorial_briefs_created']} briefs y "
          f"{summary['product_scaffolds_created']} estructuras de producto creadas. "
          "Nada se ha publicado ni enviado.")


if __name__ == "__main__":
    main()
