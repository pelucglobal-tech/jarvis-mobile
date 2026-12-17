import json
import tempfile
import unittest
from pathlib import Path
from scripts.regi_draft_content_audit import audit, write_report

class DraftContentAuditTests(unittest.TestCase):
    def make_product(self, root, slug="draft"):
        folder = root / slug
        folder.mkdir()
        (folder / "GUIA_BORRADOR.md").write_text(
            "# Guía\\n\\n" + " ".join(["paso práctico"] * 130), encoding="utf-8")
        (folder / "MUESTRA_BORRADOR.md").write_text(
            "# Muestra\\n\\n" + " ".join(["ejemplo útil"] * 40), encoding="utf-8")
        (folder / "FICHA_PRODUCTO.md").write_text("# Ficha\\n\\nPúblico y objetivo.", encoding="utf-8")
        (folder / "REVISION_CALIDAD.md").write_text("# Revisión\\n\\n- [ ] Verificar.", encoding="utf-8")
        (folder / "PLAN_VALIDACION.md").write_text("# Validación\\n\\nRevisar el borrador.", encoding="utf-8")
        return folder

    def test_complete_draft_is_not_mistaken_for_editorially_approved(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); self.make_product(root)
            result = audit(root)
            self.assertEqual(result["products_with_issues"], 0)
            self.assertTrue(result["human_review_required"])
            self.assertFalse(result["editorial_accuracy_verified"])
            self.assertFalse(result["publication_authorized"])

    def test_detects_placeholders_and_short_documents(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); folder = self.make_product(root)
            (folder / "GUIA_BORRADOR.md").write_text("# Guía\\nDesarrollar aquí.", encoding="utf-8")
            (folder / "MUESTRA_BORRADOR.md").write_text("# Muestra\\n[Crear un ejemplo]", encoding="utf-8")
            result = audit(root)
            issues = result["products"][0]["issues"]
            self.assertIn("guide_too_short", issues)
            self.assertIn("sample_too_short", issues)
            self.assertTrue(any(x.startswith("placeholders:") for x in issues))

    def test_detects_missing_document(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); folder = self.make_product(root)
            (folder / "FICHA_PRODUCTO.md").unlink()
            self.assertIn("missing:FICHA_PRODUCTO.md", audit(root)["products"][0]["issues"])

    def test_rejects_empty_root_and_invalid_utf8(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            with self.assertRaises(ValueError): audit(root)
            folder = self.make_product(root)
            (folder / "FICHA_PRODUCTO.md").write_bytes(bytes((255,)))
            self.assertIn("invalid_utf8:FICHA_PRODUCTO.md", audit(root)["products"][0]["issues"])

    def test_report_is_json_and_never_overwrites(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); self.make_product(root); output = root / "report.json"
            result = write_report(root, output)
            self.assertEqual(json.loads(output.read_text())["products_audited"], 1)
            with self.assertRaises(ValueError): write_report(root, output)
            self.assertEqual(result["spending_authorized"], False)

if __name__ == "__main__": unittest.main(verbosity=2)
