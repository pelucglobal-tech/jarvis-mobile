import tempfile
import unittest
from pathlib import Path

from regi_aula_digital_product_audit import PRODUCTS, audit_products


class ProductReadinessAuditTests(unittest.TestCase):
    def make_tree(self, root: Path):
        for spec in PRODUCTS.values():
            for role, relative in spec["files"].items():
                path = root / relative
                path.parent.mkdir(parents=True, exist_ok=True)
                if role.endswith("csv"):
                    path.write_text("name,description\nexample,content\n", encoding="utf-8")
                else:
                    path.write_text("# Example product file\n\n" + ("Valid draft content. " * 12), encoding="utf-8")

    def test_all_complete_drafts_are_ready_only_for_owner_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "out"
            self.make_tree(root)
            report = audit_products(root, out)
            self.assertEqual(report["summary"]["products_checked"], 3)
            self.assertEqual(report["summary"]["products_integrity_complete"], 3)
            self.assertEqual(report["summary"]["commercially_validated"], 0)
            self.assertEqual(report["summary"]["sales_enabled"], 0)
            self.assertTrue(all(p["owner_review_required"] for p in report["products"]))
            self.assertTrue((out / "regi-aula-digital-product-audit.json").is_file())
            self.assertTrue((out / "regi-aula-digital-product-audit.md").is_file())

    def test_missing_file_blocks_product_without_claiming_commercial_validation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "out"
            self.make_tree(root)
            missing = root / next(iter(PRODUCTS.values()))["files"]["sample"]
            missing.unlink()
            report = audit_products(root, out)
            first = report["products"][0]
            self.assertFalse(first["all_integrity_checks_passed"])
            self.assertEqual(first["status"], "blocked_missing_or_invalid_files")
            self.assertFalse(first["commercially_validated"])
            self.assertEqual(report["summary"]["sales_enabled"], 0)

    def test_invalid_csv_structure_is_blocked(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "out"
            self.make_tree(root)
            csv_path = root / PRODUCTS["calendario_editorial"]["files"]["ideas_csv"]
            csv_path.write_text("only_one_column\n", encoding="utf-8")
            report = audit_products(root, out)
            calendar = next(p for p in report["products"] if p["product_id"] == "calendario_editorial")
            self.assertFalse(calendar["all_integrity_checks_passed"])


if __name__ == "__main__":
    unittest.main()
