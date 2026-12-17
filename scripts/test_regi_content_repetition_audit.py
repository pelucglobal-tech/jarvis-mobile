import tempfile
import unittest
from pathlib import Path

from scripts.regi_content_repetition_audit import find_repetitions, render_report


class ContentRepetitionAuditTests(unittest.TestCase):
    def test_detects_near_duplicate_paragraphs_between_products(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            a, b = root / "producto-a", root / "producto-b"
            a.mkdir()
            b.mkdir()
            paragraph = ("Este proceso permite organizar cuidadosamente cada actividad digital mediante "
                         "pasos claros, responsables definidos, comprobaciones periódicas y resultados "
                         "medibles para mejorar la calidad del trabajo y reducir errores habituales.")
            (a / "guia.md").write_text(paragraph, encoding="utf-8")
            (b / "guia.md").write_text(paragraph, encoding="utf-8")
            matches = find_repetitions([a, b])
            self.assertEqual(len(matches), 1)
            self.assertGreaterEqual(matches[0]["similarity"], 0.82)
            self.assertTrue(matches[0]["review_required"])

    def test_does_not_compare_paragraphs_inside_same_product(self):
        with tempfile.TemporaryDirectory() as temp:
            product = Path(temp) / "producto"
            product.mkdir()
            paragraph = ("Este proceso permite organizar cuidadosamente cada actividad digital mediante "
                         "pasos claros, responsables definidos, comprobaciones periódicas y resultados "
                         "medibles para mejorar la calidad del trabajo y reducir errores habituales.")
            (product / "guia.md").write_text(paragraph + "\n\n" + paragraph, encoding="utf-8")
            self.assertEqual(find_repetitions([product]), [])

    def test_short_paragraphs_are_ignored(self):
        with tempfile.TemporaryDirectory() as temp:
            a, b = Path(temp) / "a", Path(temp) / "b"
            a.mkdir()
            b.mkdir()
            (a / "x.md").write_text("Texto corto.", encoding="utf-8")
            (b / "x.md").write_text("Texto corto.", encoding="utf-8")
            self.assertEqual(find_repetitions([a, b]), [])

    def test_report_never_claims_publication_authorization(self):
        report = render_report([], 2)
        self.assertIn("REVISIÓN EDITORIAL HUMANA", report)
        self.assertIn("No se autoriza publicación", report)
        self.assertIn("No se han encontrado coincidencias", report)

    def test_invalid_utf8_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            product = Path(temp) / "producto"
            product.mkdir()
            (product / "mal.md").write_bytes(b"\xff")
            with self.assertRaises(ValueError):
                find_repetitions([product])


if __name__ == "__main__":
    unittest.main()
