import json
import tempfile
import unittest
from pathlib import Path

from scripts.regi_product_manifest import inventory, write_manifest


class ProductManifestTests(unittest.TestCase):
    def test_inventory_contains_deterministic_hash_and_relative_path(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "producto"
            root.mkdir()
            (root / "guia.md").write_text("contenido", encoding="utf-8")
            first = inventory(root)
            second = inventory(root)
            self.assertEqual(first, second)
            self.assertEqual(first["files"][0]["path"], "guia.md")
            self.assertEqual(len(first["files"][0]["sha256"]), 64)

    def test_empty_product_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                inventory(temp)

    def test_manifest_marks_itself_as_not_publication_approval(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "producto"
            root.mkdir()
            (root / "guia.md").write_text("contenido", encoding="utf-8")
            out = Path(temp) / "out"
            result = write_manifest(root, out)
            data = json.loads((out / "MANIFEST.json").read_text(encoding="utf-8"))
            self.assertEqual(data["status"], "inventory_only_not_publication_approval")
            self.assertEqual(result["file_count"], 1)
            self.assertTrue((out / "MANIFEST.md").exists())

    def test_generated_manifest_files_are_not_included_in_source_inventory(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "producto"
            root.mkdir()
            (root / "guia.md").write_text("contenido", encoding="utf-8")
            out = root / "inventario"
            write_manifest(root, out)
            result = inventory(root)
            names = [entry["path"] for entry in result["files"]]
            self.assertEqual(names, ["guia.md"])


if __name__ == "__main__":
    unittest.main()
