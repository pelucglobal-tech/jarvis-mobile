import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.regi_product_package import package_product


class ProductPackageTests(unittest.TestCase):
    def make_product(self, root):
        product = root / "producto"
        product.mkdir()
        (product / "guia.md").write_text("Contenido de prueba\n", encoding="utf-8")
        (product / "muestra.txt").write_text("Muestra\n", encoding="utf-8")
        cache = product / "__pycache__"
        cache.mkdir()
        (cache / "ignorar.pyc").write_bytes(b"cache")
        return product

    def test_creates_verified_zip_with_only_product_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            product = self.make_product(root)
            output = root / "paquete.zip"
            report = package_product(product, output)
            self.assertTrue(report["verified"])
            self.assertEqual(report["file_count"], 2)
            with zipfile.ZipFile(output) as archive:
                self.assertEqual(archive.namelist(), ["guia.md", "muestra.txt"])
                self.assertIsNone(archive.testzip())
            self.assertFalse(report["publication_authorized"])
            self.assertFalse(report["external_actions_performed"])
            self.assertFalse(report["spending_authorized"])

    def test_package_is_reproducible(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            product = self.make_product(root)
            first = package_product(product, root / "first.zip")
            second = package_product(product, root / "second.zip")
            self.assertEqual(first["sha256"], second["sha256"])

    def test_existing_destination_is_never_overwritten(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            product = self.make_product(root)
            output = root / "existing.zip"
            output.write_bytes(b"keep")
            with self.assertRaises(ValueError):
                package_product(product, output)
            self.assertEqual(output.read_bytes(), b"keep")

    def test_destination_inside_product_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            product = self.make_product(root)
            with self.assertRaises(ValueError):
                package_product(product, product / "inside.zip")

    def test_empty_product_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            product = Path(temp) / "empty"
            product.mkdir()
            (product / "__pycache__").mkdir()
            (product / "__pycache__" / "ignored.pyc").write_bytes(b"x")
            with self.assertRaises(ValueError):
                package_product(product, Path(temp) / "empty.zip")

    def test_symlink_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            product = self.make_product(root)
            outside = root / "outside.txt"
            outside.write_text("outside", encoding="utf-8")
            link = product / "external.txt"
            try:
                link.symlink_to(outside)
            except (OSError, NotImplementedError):
                self.skipTest("El sistema no permite crear enlaces simbólicos")
            with self.assertRaises(ValueError):
                package_product(product, root / "unsafe.zip")


if __name__ == "__main__":
    unittest.main()
