import tempfile
import unittest
from pathlib import Path
try:
    from scripts.regi_aula_draft_packager import build_packages
except ModuleNotFoundError:
    from regi_aula_draft_packager import build_packages

class AulaDigitalDraftPackagerTests(unittest.TestCase):
    def test_builds_three_deterministic_owner_review_archives(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            base = root / "products/aula-digital"
            names = ("kit-practico-ia-v1", "kit-calendario-editorial-30-dias", "kit-procesos-pequenos-negocios")
            for name in names:
                folder = base / name
                folder.mkdir(parents=True)
                (folder / "GUIA.md").write_text("Borrador de prueba", encoding="utf-8")
                (folder / "FICHA.md").write_text("Pendiente de revisión", encoding="utf-8")
            first = build_packages(root, root / "out1")
            second = build_packages(root, root / "out2")
            self.assertEqual(len(first["products"]), 3)
            self.assertEqual([x["sha256"] for x in first["products"]],
                             [x["sha256"] for x in second["products"]])
            self.assertFalse(first["publishing_authorized"])
            self.assertFalse(first["sales_enabled"])
            self.assertFalse(first["spending_authorized"])
            self.assertTrue(first["owner_review_required"])

    def test_rejects_missing_product_folder(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError, "product_folder_missing"):
                build_packages(Path(tmp), Path(tmp) / "out")

if __name__ == "__main__":
    unittest.main()
