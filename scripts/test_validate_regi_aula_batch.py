import tempfile
import unittest
from pathlib import Path
from validate_regi_aula_batch import REQUIRED_SECTIONS, validate, validate_srt

class AulaBatchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.package = "video-production/aula-digital/piloto-02/PKG.md"
        self.subtitle = "video-production/aula-digital/piloto-02/PKG.srt"
        self.narration = "video-production/aula-digital/piloto-02/PKG.txt"
        target = self.root / self.package
        target.parent.mkdir(parents=True)
        target.write_text("\n".join(REQUIRED_SECTIONS) + "\n" + chr(96)*3 + "srt\n1\n" + chr(96)*3 + "\n", encoding="utf-8")
        (self.root / self.subtitle).write_text("1\n00:00:00,000 --> 00:00:45,000\nTest subtitle\n", encoding="utf-8")
        (self.root / self.narration).write_text("A sufficiently long narration draft for the test fixture, with more than one hundred characters to meet the content threshold in this quality gate.", encoding="utf-8")
        self.manifest = {"videos": [{
            "brand": "Aula Digital con REGI", "stage": "script",
            "publish_authorized": False, "external_actions": False,
            "production_package": self.package, "subtitle_file": self.subtitle,
            "narration_file": self.narration
        } for _ in range(3)]}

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
        (self.root / self.package).write_text("## Locución original\n", encoding="utf-8")
        self.assertTrue(any("package missing section" in e for e in validate(self.manifest, self.root)))

    def test_requires_exactly_three_videos(self):
        self.manifest["videos"].pop()
        self.assertTrue(any("exactly three" in e for e in validate(self.manifest, self.root)))

    def test_srt_accepts_contiguous_timed_cues(self):
        srt = "1\n00:00:00,000 --> 00:00:10,000\nUno\n\n2\n00:00:10,000 --> 00:00:45,000\nDos\n"
        self.assertEqual(validate_srt(srt), [])

    def test_srt_rejects_overlaps(self):
        srt = "1\n00:00:00,000 --> 00:00:20,000\nUno\n\n2\n00:00:19,000 --> 00:00:45,000\nDos\n"
        self.assertTrue(any("overlaps" in e for e in validate_srt(srt)))

    def test_srt_rejects_gaps(self):
        srt = "1\n00:00:00,000 --> 00:00:10,000\nUno\n\n2\n00:00:11,000 --> 00:00:45,000\nDos\n"
        self.assertTrue(any("gap" in e for e in validate_srt(srt)))

    def test_srt_rejects_wrong_final_duration(self):
        srt = "1\n00:00:00,000 --> 00:00:44,000\nUno\n"
        self.assertTrue(any("must end" in e for e in validate_srt(srt)))

    def test_srt_rejects_invalid_timestamp(self):
        srt = "1\n00:00:00,000 --> 00:60:45,000\nUno\n"
        self.assertTrue(any("invalid timestamps" in e for e in validate_srt(srt)))

    def test_rejects_missing_subtitle_asset(self):
        self.manifest["videos"][0]["subtitle_file"] = "missing.srt"
        self.assertTrue(any("subtitle_file file does not exist" in e for e in validate(self.manifest, self.root)))

    def test_rejects_missing_narration_asset(self):
        self.manifest["videos"][0]["narration_file"] = "missing.txt"
        self.assertTrue(any("narration_file file does not exist" in e for e in validate(self.manifest, self.root)))

    def test_accepts_current_package_headings_and_declared_duration(self):
        # Regression guard for the current 48-second pilot package format.
        package = self.root / self.package
        package.write_text(
            "## Objetivo didáctico\n"
            "## Locución maestra (sincronizada con 10 cues)\n"
            "## Storyboard alineado con el SRT\n"
            "## Control editorial y de seguridad\n"
            "## Criterio de aceptación\n",
            encoding="utf-8"
        )
        (self.root / self.subtitle).write_text(
            "1\n00:00:00,000 --> 00:00:48,000\nTexto de prueba\n",
            encoding="utf-8"
        )
        for video in self.manifest["videos"]:
            video["duration_seconds"] = 48
        self.assertEqual(validate(self.manifest, self.root), [])

if __name__ == "__main__":
    unittest.main()
