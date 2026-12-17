import csv
import tempfile
import unittest
from pathlib import Path

from scripts.regi_catalog_readiness import audit_catalog, write_report


class CatalogReadinessTests(unittest.TestCase):
    def make_product(self, root, name, files):
        folder = root / name
        folder.mkdir()
        for filename in files:
            (folder / filename).write_text("contenido de prueba", encoding="utf-8")
        return folder

    def test_complete_document_set_is_only_ready_for_human_review(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_product(root, "kit-a", [
                "GUIA_CALENDARIO_30_DIAS.md", "MUESTRA_7_IDEAS.md", "FICHA_PRODUCTO.md"
            ])
            row = audit_catalog(root)[0]
            self.assertEqual(row["readiness"], "listo_para_revision_humana")
            self.assertEqual(row["publication_authorized"], "no")

    def test_missing_documents_are_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_product(root, "kit-b", ["GUIA_20_PROCESOS.md"])
            row = audit_catalog(root)[0]
            self.assertEqual(row["readiness"], "documentacion_incompleta")
            self.assertIn("muestra", row["missing_items"])
            self.assertIn("ficha de producto", row["missing_items"])

    def test_multiple_products_are_sorted_and_audited(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_product(root, "zeta", [])
            self.make_product(root, "alfa", [])
            self.assertEqual([r["product"] for r in audit_catalog(root)], ["alfa", "zeta"])

    def test_report_is_written_as_csv(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "catalog"
            root.mkdir()
            self.make_product(root, "kit-a", [
                "GUIA_CALENDARIO_30_DIAS.md", "MUESTRA_7_IDEAS.md", "FICHA_PRODUCTO.md"
            ])
            output = Path(temp) / "report.csv"
            write_report(root, output)
            with output.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["publication_authorized"], "no")

    def test_nonexistent_catalog_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                audit_catalog(Path(temp) / "missing")


if __name__ == "__main__":
    unittest.main()
