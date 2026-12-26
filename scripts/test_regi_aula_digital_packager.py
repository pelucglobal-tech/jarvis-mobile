import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.regi_aula_digital_packager import REQUIRED_FILES, build_package


class AulaDigitalPackagerTests(unittest.TestCase):
    def make_source(self, root):
        source = root / "product"
        source.mkdir()
        for name in REQUIRED_FILES:
            (source / name).write_text(f"Draft content for {name}\n", encoding="utf-8")
        return source

    def test_builds_zip_with_manifest_and_hashes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self.make_source(root)
            output = root / "out" / "product.zip"
            report = build_package(source, output, "Kit de IA")
            self.assertTrue(output.is_file())
            self.assertEqual(report["package_status"], "draft_for_owner_review")
            self.assertFalse(report["publication_authorized"])
            with zipfile.ZipFile(output) as archive:
                self.assertEqual(set(archive.namelist()), set(REQUIRED_FILES) | {"PACKAGE_MANIFEST.json"})

    def test_owner_approval_is_only_recorded_not_publication_authority(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self.make_source(root)
            report = build_package(source, root / "product.zip", "Kit", owner_approved=True)
            self.assertTrue(report["owner_approved"])
            self.assertEqual(report["package_status"], "owner_approved_for_distribution")
            self.assertFalse(report["publication_authorized"])
            self.assertFalse(report["payment_collection_enabled"])

    def test_missing_required_file_fails_closed(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self.make_source(root)
            (source / REQUIRED_FILES[0]).unlink()
            with self.assertRaisesRegex(ValueError, "required_product_file_missing"):
                build_package(source, root / "product.zip", "Kit")

    def test_package_is_reproducible_in_content_hashes(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self.make_source(root)
            first = build_package(source, root / "first.zip", "Kit")
            second = build_package(source, root / "second.zip", "Kit")
            self.assertEqual(
                [(x["path"], x["sha256"]) for x in first["files"]],
                [(x["path"], x["sha256"]) for x in second["files"]],
            )

    def test_rejects_empty_name_and_output_source_overwrite(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = self.make_source(root)
            with self.assertRaisesRegex(ValueError, "product_name_empty"):
                build_package(source, root / "product.zip", " ")
            with self.assertRaisesRegex(ValueError, "output_must_not_overwrite_source"):
                build_package(source, source / REQUIRED_FILES[0], "Kit")


if __name__ == "__main__":
    unittest.main()
