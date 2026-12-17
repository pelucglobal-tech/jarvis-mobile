import csv
import tempfile
import unittest
from pathlib import Path

from scripts.regi_catalog_readiness import audit_catalog, write_report


class CatalogReadinessTests(unittest.TestCase):
    COMPLETE = ["GUIA_CALENDARIO_30_DIAS.md", "MUESTRA_7_IDEAS.md", "FICHA_PRODUCTO.md"]

    def make_product(self, root, name, files):
        folder = root / name
        folder.mkdir()
        for filename, content in files:
            (folder / filename).write_text(content, encoding="utf-8")
        return folder

    def test_complete_document_set_is_only_ready_for_human_review(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_product(root, "kit-a", [(name, "Contenido válido de prueba.") for name in self.COMPLETE])
            row = audit_catalog(root)[0]
            self.assertEqual(row["readiness"], "listo_para_revision_humana")
            self.assertEqual(row["publication_authorized"], "no")

    def test_missing_documents_are_reported(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_product(root, "kit-b", [("GUIA_20_PROCESOS.md", "Guía de prueba.")])
            row = audit_catalog(root)[0]
            self.assertEqual(row["readiness"], "documentacion_incompleta")
            self.assertIn("sample", row["missing_items"])
            self.assertIn("product_sheet", row["missing_items"])

    def test_empty_and_unreadable_documents_are_not_marked_present(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder = self.make_product(root, "kit-c", [(self.COMPLETE[0], "  "), (self.COMPLETE[1], "Muestra.")])
            (folder / self.COMPLETE[2]).write_bytes(b"\\xff")
            row = audit_catalog(root)[0]
            self.assertEqual(row["guide_present"], "no")
            self.assertEqual(row["product_sheet_present"], "no")
            self.assertIn("vacío", row["document_issues"])
            self.assertIn("UTF-8", row["document_issues"])

    def test_multiple_products_are_sorted_and_audited(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            self.make_product(root, "zeta", [])
            self.make_product(root, "alfa", [])
            self.assertEqual([r["product"] for r in audit_catalog(root)], ["alfa", "zeta"])

    def test_report_is_written_as_csv_and_refuses_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "catalog"
            root.mkdir()
            self.make_product(root, "kit-a", [(name, "Contenido válido.") for name in self.COMPLETE])
            output = Path(temp) / "reports" / "report.csv"
            write_report(root, output)
            with output.open(newline="", encoding="utf-8") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["publication_authorized"], "no")
            original = output.read_text(encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "no se sobrescribirá"):
                write_report(root, output)
            self.assertEqual(output.read_text(encoding="utf-8"), original)

    def test_nonexistent_catalog_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                audit_catalog(Path(temp) / "missing")


if __name__ == "__main__":
    unittest.main()
