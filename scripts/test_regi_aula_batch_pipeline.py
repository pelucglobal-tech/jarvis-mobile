import csv
import json
import tempfile
import unittest
from pathlib import Path

from scripts.regi_aula_batch_pipeline import run_pipeline


class AulaBatchPipelineTests(unittest.TestCase):
    def fixture(self, root):
        catalog = root / "catalog"
        product = catalog / "kit-demo"
        product.mkdir(parents=True)
        (product / "GUIA_20_PROCESOS.md").write_text("guia", encoding="utf-8")
        (product / "MUESTRA_5_PROCESOS.md").write_text("muestra", encoding="utf-8")
        (product / "FICHA_PRODUCTO.md").write_text("ficha", encoding="utf-8")
        ideas = root / "ideas.csv"
        with ideas.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["dia", "pilar", "idea", "audiencia", "objetivo", "fuentes"])
            writer.writeheader()
            writer.writerow({"dia": "1", "pilar": "Enseñar", "idea": "Explicar un proceso",
                             "audiencia": "Principiantes", "objetivo": "Orientar",
                             "fuentes": "Documentación oficial"})
        plan = root / "plan.csv"
        with plan.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=["id", "idea", "impacto", "reutilizacion", "esfuerzo", "riesgo"])
            writer.writeheader()
            writer.writerow({"id": "p1", "idea": "Crear una guía", "impacto": "5",
                             "reutilizacion": "4", "esfuerzo": "2", "riesgo": "1"})
        return catalog, ideas, plan

    def test_pipeline_creates_all_local_outputs_and_keeps_external_gates_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            catalog, ideas, plan = self.fixture(root)
            output = root / "out"
            summary = run_pipeline(catalog, ideas, plan, output)
            self.assertTrue((output / "catalogo.csv").is_file())
            self.assertTrue((output / "PANEL_CARTERA.json").is_file())
            self.assertTrue((output / "CONTROL_CALIDAD.json").is_file())
            self.assertTrue((output / "COBERTURA_TEMATICA.json").is_file())
            self.assertTrue((output / "COBERTURA_TEMATICA.md").is_file())
            coverage = json.loads((output / "COBERTURA_TEMATICA.json").read_text(encoding="utf-8"))
            self.assertEqual(coverage["products_analyzed"], 1)
            self.assertFalse(coverage["publication_authorized"])
            self.assertGreaterEqual(summary["possible_topic_gaps"], 0)
            quality = json.loads((output / "CONTROL_CALIDAD.json").read_text(encoding="utf-8"))
            self.assertEqual(quality["status"], "comprobaciones_tecnicas_superadas_revision_humana_pendiente")
            self.assertEqual(quality["packages_verified"], 1)
            self.assertTrue(quality["human_review_required"])
            self.assertFalse(quality["publication_authorized"])
            self.assertEqual(summary["quality_gate_blockers"], 0)
            portfolio = json.loads((output / "PANEL_CARTERA.json").read_text(encoding="utf-8"))
            self.assertEqual(portfolio["catalog"]["products_total"], 1)
            self.assertFalse(portfolio["publication_authorized"])
            self.assertEqual(summary["portfolio_products_ready_for_review"], 1)
            review = (output / "REVISION_PROPIETARIO.md").read_text(encoding="utf-8")
            self.assertIn("PENDIENTE", review)
            self.assertIn("- [ ]", review)
            self.assertIn("Publicación autorizada: NO", review)
            self.assertNotIn("- [x]", review)
            self.assertTrue((output / "plan-produccion.csv").is_file())
            self.assertTrue((output / "briefs-editoriales/dia-001.md").is_file())
            self.assertTrue((output / "inventarios/kit-demo/MANIFEST.json").is_file())
            self.assertTrue((output / "paquetes/kit-demo.zip").is_file())
            repetition_report = (output / "INFORME_REPETICION_CONTENIDO.md").read_text(encoding="utf-8")
            self.assertIn("REVISIÓN EDITORIAL HUMANA", repetition_report)
            self.assertEqual(summary["content_repetition_candidates"], 0)
            self.assertTrue((output / "COLA_MEJORAS.json").is_file())
            self.assertTrue((output / "COLA_MEJORAS.md").is_file())
            self.assertTrue((output / "PROPUESTAS_MEJORA.json").is_file())
            self.assertTrue((output / "PROPUESTAS_MEJORA.md").is_file())
            proposals = json.loads((output / "PROPUESTAS_MEJORA.json").read_text(encoding="utf-8"))
            self.assertTrue(proposals["owner_approval_required"])
            self.assertFalse(proposals["automatic_changes_allowed"])
            self.assertFalse(proposals["source_files_modified"])
            self.assertEqual(summary["owner_review_proposals_approved"], 0)
            self.assertEqual(summary["improvement_actions_proposed"], 1)
            self.assertEqual(summary["improvement_actions_approved"], 0)
            improvement_data = json.loads((output / "COLA_MEJORAS.json").read_text(encoding="utf-8"))
            self.assertTrue(improvement_data["owner_approval_required"])
            self.assertFalse(improvement_data["automatic_changes_allowed"])
            self.assertTrue(summary["packages_created"][0]["verified"])
            self.assertEqual(summary["packages_created"][0]["file_count"], 3)
            saved = json.loads((output / "RESUMEN.json").read_text(encoding="utf-8"))
            self.assertEqual(saved, summary)
            self.assertFalse(saved["publication_authorized"])
            self.assertFalse(saved["external_actions_performed"])
            self.assertFalse(saved["spending_authorized"])
            self.assertEqual(saved["products_with_incomplete_documents"], 0)
            self.assertEqual(saved["documents_requiring_attention"], 0)


    def test_pipeline_can_generate_product_scaffolds_atomically(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            catalog, ideas, plan = self.fixture(root)
            scaffold_ideas = root / "product-ideas.csv"
            with scaffold_ideas.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=[
                    "slug", "title", "audience", "problem", "outcome", "format", "source_notes"
                ])
                writer.writeheader()
                writer.writerow({
                    "slug": "organizacion-digital",
                    "title": "Organización digital básica",
                    "audience": "Personas que empiezan",
                    "problem": "Información dispersa",
                    "outcome": "Ordenar archivos y tareas",
                    "format": "Guía descargable",
                    "source_notes": "Fuentes pendientes de verificar",
                })
            output = root / "out"
            summary = run_pipeline(catalog, ideas, plan, output, scaffold_ideas)
            scaffold = output / "borradores-productos" / "organizacion-digital"
            self.assertTrue((scaffold / "GUIA_BORRADOR.md").is_file())
            self.assertTrue((scaffold / "REVISION_CALIDAD.md").is_file())
            self.assertTrue((output / "AUDITORIA_BORRADORES.json").is_file())
            self.assertTrue((output / "COBERTURA_BORRADORES.json").is_file())
            self.assertGreaterEqual(summary["draft_possible_topic_gaps"], 0)
            self.assertGreater(summary["drafts_audited"], 0)
            quality = json.loads((output / "CONTROL_CALIDAD.json").read_text(encoding="utf-8"))
            self.assertTrue(any(item["type"] == "incidencias_en_borradores" for item in quality["blockers"]))
            draft_audit = json.loads((output / "AUDITORIA_BORRADORES.json").read_text(encoding="utf-8"))
            self.assertEqual(draft_audit["products_audited"], 1)
            self.assertGreater(draft_audit["issue_count"], 0)
            self.assertFalse(draft_audit["publication_authorized"])
            self.assertGreater(summary["draft_content_issue_count"], 0)
            self.assertEqual(summary["product_scaffolds_created"], 1)
            self.assertEqual(summary["product_scaffold_status"],
                             "borradores_generados_revision_humana_pendiente")
            generated = json.loads((output / "borradores-productos" / "GENERACION.json").read_text())
            self.assertTrue(generated["owner_approval_required"])
            self.assertFalse(generated["publication_authorized"])
            self.assertFalse(summary["publication_authorized"])
            self.assertFalse(summary["spending_authorized"])

    def test_invalid_product_ideas_roll_back_entire_pipeline(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            catalog, ideas, plan = self.fixture(root)
            scaffold_ideas = root / "product-ideas.csv"
            scaffold_ideas.write_text("slug,title\\ninvalid,Incomplete\\n", encoding="utf-8")
            output = root / "out"
            with self.assertRaises(ValueError):
                run_pipeline(catalog, ideas, plan, output, scaffold_ideas)
            self.assertFalse(output.exists())
            self.assertEqual(list(root.glob(".out.staging-*")), [])

    def test_existing_output_directory_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            catalog, ideas, plan = self.fixture(root)
            output = root / "out"
            output.mkdir()
            marker = output / "keep.txt"
            marker.write_text("keep", encoding="utf-8")
            with self.assertRaises(ValueError):
                run_pipeline(catalog, ideas, plan, output)
            self.assertEqual(marker.read_text(encoding="utf-8"), "keep")

    def test_missing_input_is_rejected_before_output_creation(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            catalog, ideas, plan = self.fixture(root)
            missing = root / "missing.csv"
            output = root / "out"
            with self.assertRaises(ValueError):
                run_pipeline(catalog, ideas, missing, output)
            self.assertFalse(output.exists())

    def test_invalid_editorial_csv_leaves_no_partial_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            catalog, ideas, plan = self.fixture(root)
            ideas.write_text("dia,pilar,idea\\n1,Enseñar,Incompleto\\n", encoding="utf-8")
            output = root / "out"
            with self.assertRaises(ValueError):
                run_pipeline(catalog, ideas, plan, output)
            self.assertFalse(output.exists())
            self.assertEqual(list(root.glob(".out.staging-*")), [])

    def test_invalid_plan_csv_leaves_no_partial_output(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            catalog, ideas, plan = self.fixture(root)
            plan.write_text("id,idea,impacto\\np1,Incompleto,5\\n", encoding="utf-8")
            output = root / "out"
            with self.assertRaises(ValueError):
                run_pipeline(catalog, ideas, plan, output)
            self.assertFalse(output.exists())
            self.assertEqual(list(root.glob(".out.staging-*")), [])

    def test_empty_catalog_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            catalog = root / "catalog"
            catalog.mkdir()
            ideas = root / "ideas.csv"
            ideas.write_text("dia,pilar,idea,audiencia,objetivo,fuentes\n", encoding="utf-8")
            plan = root / "plan.csv"
            plan.write_text("id,idea,impacto,reutilizacion,esfuerzo,riesgo\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                run_pipeline(catalog, ideas, plan, root / "out")


if __name__ == "__main__":
    unittest.main()
