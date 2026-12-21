import tempfile
import unittest
from pathlib import Path
from scripts.regi_product_coverage_audit import analyze, write_report

class ProductCoverageAuditTests(unittest.TestCase):
    def test_detects_coverage_signals_and_possible_gaps(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"products"; product=root/"kit-demo"; product.mkdir(parents=True)
            (product/"GUIA_BORRADOR.md").write_text("# Objetivo\nPasos para completar una plantilla con un ejemplo práctico.",encoding="utf-8")
            result=analyze(root)
            item=result["products"][0]
            self.assertTrue(item["topic_coverage"]["objetivo_y_publico"]["detected"])
            self.assertTrue(item["topic_coverage"]["instrucciones_y_pasos"]["detected"])
            self.assertIn("fuentes_y_privacidad",item["possible_gaps"])
            self.assertFalse(result["publication_authorized"])
            self.assertTrue(result["human_review_required"])

    def test_writes_json_and_markdown(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"products"; product=root/"kit"; product.mkdir(parents=True)
            (product/"FICHA_PRODUCTO.md").write_text("# Público\nObjetivo y audiencia.",encoding="utf-8")
            out=Path(tmp)/"audit.json"; md=Path(tmp)/"audit.md"
            result=write_report(root,out,md)
            self.assertEqual(result["products_analyzed"],1)
            self.assertIn("cobertura temática",md.read_text(encoding="utf-8").lower())

    def test_refuses_to_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"products"; (root/"kit").mkdir(parents=True)
            (root/"kit"/"GUIA_BORRADOR.md").write_text("# Guía",encoding="utf-8")
            out=Path(tmp)/"audit.json"; out.write_text("keep",encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"output_exists_no_overwrite"):
                write_report(root,out,Path(tmp)/"audit.md")
            self.assertEqual(out.read_text(encoding="utf-8"),"keep")

    def test_rejects_empty_product_root(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)/"products"; root.mkdir()
            with self.assertRaisesRegex(ValueError,"no_product_documents"):
                analyze(root)

if __name__ == "__main__":
    unittest.main()
