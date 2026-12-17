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
from scripts.regi_production_planner import build_plan

DEFAULT_CATALOG = Path("products/aula-digital")
DEFAULT_IDEAS = DEFAULT_CATALOG / "IDEAS_EJEMPLO.csv"
DEFAULT_PLAN = DEFAULT_CATALOG / "PLAN_PRODUCCION_EJEMPLO.csv"


def run_pipeline(catalog, ideas, plan_input, output):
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

        plan_rows = build_plan(plan_input, stage / "plan-produccion.csv")
        brief_files = generate(ideas, stage / "briefs-editoriales")
        manifests = []
        for product in products:
            manifest = write_manifest(product, stage / "inventarios" / product.name)
            manifests.append({"product": product.name, "file_count": manifest["file_count"],
                              "total_bytes": manifest["total_bytes"]})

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
            "inventories_created": manifests,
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
    parser.add_argument("--salida", required=True, help="Carpeta nueva para todos los informes")
    args = parser.parse_args()
    summary = run_pipeline(args.catalogo, args.ideas, args.plan, args.salida)
    print("Preparación completada: "
          f"{summary['products_audited']} productos auditados, "
          f"{summary['production_ideas_planned']} ideas ordenadas y "
          f"{summary['editorial_briefs_created']} briefs creados. "
          "Nada se ha publicado ni enviado.")


if __name__ == "__main__":
    main()
