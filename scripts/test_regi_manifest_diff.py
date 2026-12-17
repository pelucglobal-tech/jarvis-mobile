import json
import tempfile
import unittest
from pathlib import Path

from scripts.regi_manifest_diff import compare_manifests


class ManifestDiffTests(unittest.TestCase):
    def write_manifest(self, path, files, product="kit-demo"):
        path.write_text(json.dumps({
            "schema_version": 1, "product": product,
            "files": [{"path": name, "sha256": digest} for name, digest in files],
        }), encoding="utf-8")

    def test_detects_added_removed_changed_and_unchanged_files(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            old, new = root / "old.json", root / "new.json"
            self.write_manifest(old, [("keep.md", "a" * 64), ("edit.md", "b" * 64), ("gone.md", "c" * 64)])
            self.write_manifest(new, [("keep.md", "a" * 64), ("edit.md", "d" * 64), ("new.md", "e" * 64)])
            result = compare_manifests(old, new)
            self.assertEqual(result["added"], ["new.md"])
            self.assertEqual(result["removed"], ["gone.md"])
            self.assertEqual(result["changed"], ["edit.md"])
            self.assertEqual(result["unchanged"], ["keep.md"])
            self.assertTrue(result["has_changes"])
            self.assertFalse(result["publication_authorized"])

    def test_rejects_different_products(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            old, new = root / "old.json", root / "new.json"
            self.write_manifest(old, [("a.md", "a" * 64)], "one")
            self.write_manifest(new, [("a.md", "a" * 64)], "two")
            with self.assertRaises(ValueError):
                compare_manifests(old, new)

    def test_rejects_duplicate_paths(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            old, new = root / "old.json", root / "new.json"
            self.write_manifest(old, [("a.md", "a" * 64), ("a.md", "b" * 64)])
            self.write_manifest(new, [("a.md", "a" * 64)])
            with self.assertRaises(ValueError):
                compare_manifests(old, new)

    def test_rejects_path_traversal_and_invalid_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            old, new = root / "old.json", root / "new.json"
            self.write_manifest(old, [("../secret", "a" * 64)])
            self.write_manifest(new, [("a.md", "z" * 64)])
            with self.assertRaises(ValueError):
                compare_manifests(old, new)
            self.write_manifest(old, [("a.md", "a" * 64)])
            with self.assertRaises(ValueError):
                compare_manifests(old, new)


if __name__ == "__main__":
    unittest.main()
