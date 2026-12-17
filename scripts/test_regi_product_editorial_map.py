import tempfile
import unittest
from pathlib import Path
from scripts.regi_product_editorial_map import build_map

class EditorialMapTests(unittest.TestCase):
    def test_indexes_headings_and_word_counts_without_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "products"
            product = root / "kit-demo"
            product.mkdir(parents=True)
            (product / "GUIA_BORRADOR.md").write_text("# Guía\n\n## Paso uno\ntexto útil\n", encoding="utf-8")
            output = Path(tmp) / "MAPA.md"
            result = build_map(root, output)
            self.assertEqual(result["product_count"], 1)
            self.assertEqual(result["document_count"], 1)
            self.assertIn("Paso uno", output.read_text(encoding="utf-8"))
            self.assertFalse(result["publication_authorized"])
            self.assertTrue(result["human_review_required"])

    def test_rejects_existing_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "products"
            (root / "kit").mkdir(parents=True)
            (root / "kit" / "GUIA_BORRADOR.md").write_text("# Guía", encoding="utf-8")
            output = Path(tmp) / "MAPA.md"
            output.write_text("keep", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "output_exists_no_overwrite"):
                build_map(root, output)
            self.assertEqual(output.read_text(encoding="utf-8"), "keep")

    def test_rejects_empty_catalog(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "products"
            root.mkdir()
            with self.assertRaisesRegex(ValueError, "no_markdown_product_documents"):
                build_map(root, Path(tmp) / "MAPA.md")

if __name__ == "__main__":
    unittest.main()
