import tempfile
import unittest
from pathlib import Path
from validate_regi_aula_batch import REQUIRED_SECTIONS, validate

class AulaBatchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.package = "video-production/aula-digital/piloto-02/PKG.md"
        target = self.root / self.package
        target.parent.mkdir(parents=True)
        target.write_text("\n".join(REQUIRED_SECTIONS) + "\n" + chr(96)*3 + "srt\n1\n" + chr(96)*3 + "\n", encoding="utf-8")
        self.manifest = {"videos": [{
            "brand": "Aula Digital con REGI", "stage": "script",
            "publish_authorized": False, "external_actions": False,
            "production_package": self.package
        }] * 3}

    def tearDown(self):
        self.temp.cleanup()

    def test_valid_batch_with_existing_packages(self):
        self.assertEqual(validate(self.manifest, self.root), [])

    def test_rejects_missing_package(self):
        self.manifest["videos"][0]["production_package"] = "missing.md"
        self.assertTrue(any("does not exist" in e for e in validate(self.manifest, self.root)))

    def test_rejects_publishing_authorization(self):
        self.manifest["videos"][0]["publish_authorized"] = True
        self.assertTrue(any("publishing must remain unauthorized" in e for e in validate(self.manifest, self.root)))

    def test_rejects_external_actions(self):
        self.manifest["videos"][0]["external_actions"] = True
        self.assertTrue(any("external actions must remain disabled" in e for e in validate(self.manifest, self.root)))

    def test_rejects_wrong_stage(self):
        self.manifest["videos"][0]["stage"] = "production"
        self.assertTrue(any("script stage" in e for e in validate(self.manifest, self.root)))

    def test_rejects_unsafe_path(self):
        self.manifest["videos"][0]["production_package"] = "../outside.md"
        self.assertTrue(any("safe repository-relative" in e for e in validate(self.manifest, self.root)))

    def test_rejects_missing_sections(self):
        target = self.root / self.package
        target.write_text("## Locución original\n", encoding="utf-8")
        self.assertTrue(any("package missing section" in e for e in validate(self.manifest, self.root)))

    def test_requires_exactly_three_videos(self):
        self.manifest["videos"].pop()
        self.assertTrue(any("exactly three" in e for e in validate(self.manifest, self.root)))

if __name__ == "__main__":
    unittest.main()
