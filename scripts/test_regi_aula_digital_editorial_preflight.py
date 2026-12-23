import tempfile
import unittest
from pathlib import Path

from regi_aula_digital_editorial_preflight import inspect_product, PRODUCTS, run_preflight


class EditorialPreflightTests(unittest.TestCase):
    def test_all_repository_products_pass_structure_but_not_approval(self):
        report = run_preflight(Path(".."), Path(tempfile.mkdtemp()))
        self.assertEqual(report["summary"]["products_checked"], 3)
        self.assertEqual(report["summary"]["structural_preflight_passed"], 3)
        self.assertEqual(report["summary"]["editorial_approved"], 0)
        self.assertEqual(report["summary"]["sales_enabled"], 0)
        self.assertTrue(all(p["owner_review_required"] for p in report["products"]))

    def test_missing_unit_fails_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            spec = PRODUCTS["kit_practico_ia"]
            guide = root / spec["guide"]
            validation = root / spec["validation"]
            guide.parent.mkdir(parents=True)
            validation.parent.mkdir(parents=True, exist_ok=True)
            guide.write_text("# Test\n" + "\n".join(f"### {i}. Item" for i in range(1, 25)) + "\nPrivacidad y fuentes.", encoding="utf-8")
            validation.write_text("Borrador. Autorización pendiente. No hay ventas.", encoding="utf-8")
            result = inspect_product(root, "kit_practico_ia", spec)
            self.assertFalse(result["checks"]["expected_learning_units"])
            self.assertFalse(result["structural_preflight_passed"])

    def test_report_never_promotes_products_to_sale_ready(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = run_preflight(Path(".."), Path(tmp))
            for product in report["products"]:
                self.assertFalse(product["editorial_approved"])
                self.assertFalse(product["commercially_validated"])
                self.assertFalse(product["sales_enabled"])


if __name__ == "__main__":
    unittest.main()
