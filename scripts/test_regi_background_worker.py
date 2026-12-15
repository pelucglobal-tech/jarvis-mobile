import json
import tempfile
import unittest
from pathlib import Path

from regi_background_worker import build_report


class BackgroundWorkerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.batch_source = self.root / "source.md"
        self.batch_source.write_text("# approved internal draft", encoding="utf-8")
        self.batch = self.root / "batch.json"
        self.research = self.root / "research.json"
        self.out = self.root / "out"
        self.payload = {
            "batchId": "TEST",
            "policy": "planning_only_owner_review_required",
            "publishing_authorized": False,
            "external_actions": False,
            "items": [{
                "id": "TEST-01", "title": "Short test", "durationSeconds": 20,
                "stage": "script", "source": "source.md",
                "publish_authorized": False, "external_actions": False
            }]
        }
        self.batch.write_text(json.dumps(self.payload), encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_builds_report_and_blocks_incomplete_script(self):
        report = build_report(self.batch, self.research, self.out, self.root)
        self.assertEqual(len(report["content_tasks"]), 1)
        self.assertEqual(report["summary"]["videos_rendered"], 0)
        self.assertEqual(report["summary"]["scripts_structurally_complete"], 0)
        self.assertEqual(report["summary"]["scripts_missing_sections"], 1)
        self.assertEqual(report["content_tasks"][0]["next_step"], "complete_missing_script_sections")
        self.assertTrue((self.out / "regi-background-worker.md").is_file())
        self.assertTrue((self.out / "regi-background-worker.json").is_file())

    def test_marks_complete_structure_but_still_requires_owner_review(self):
        self.batch_source.write_text(
            "# Short test\nGancho\nLocución\nStoryboard\nSubtítulos",
            encoding="utf-8"
        )
        report = build_report(self.batch, self.research, self.out, self.root)
        task = report["content_tasks"][0]
        self.assertTrue(task["structural_content_review"]["passed"])
        self.assertEqual(task["next_step"], "owner_editorial_review_then_render")
        self.assertEqual(report["summary"]["scripts_structurally_complete"], 1)
        self.assertFalse(task["publish_authorized"])
        self.assertFalse(task["external_actions"])

    def test_accepts_spoken_opening_without_explicit_hook_label(self):
        self.batch_source.write_text(
            "# Short test\n**Locución:**\n«¿Has visto esto? Comprueba la fuente.»\n"
            "## Storyboard\n## Subtítulos",
            encoding="utf-8"
        )
        report = build_report(self.batch, self.research, self.out, self.root)
        task = report["content_tasks"][0]
        self.assertTrue(task["structural_content_review"]["passed"])
        self.assertTrue(task["structural_content_review"]["checks"]["hook_or_spoken_opening_present"])

    def test_rejects_batch_level_publish_authorization(self):
        self.payload["publishing_authorized"] = True
        self.batch.write_text(json.dumps(self.payload), encoding="utf-8")
        with self.assertRaises(ValueError):
            build_report(self.batch, self.research, self.out, self.root)

    def test_rejects_publish_authorization(self):
        self.payload["items"][0]["publish_authorized"] = True
        self.batch.write_text(json.dumps(self.payload), encoding="utf-8")
        with self.assertRaises(ValueError):
            build_report(self.batch, self.research, self.out, self.root)

    def test_rejects_external_actions(self):
        self.payload["items"][0]["external_actions"] = True
        self.batch.write_text(json.dumps(self.payload), encoding="utf-8")
        with self.assertRaises(ValueError):
            build_report(self.batch, self.research, self.out, self.root)

    def test_rejects_too_long_short(self):
        self.payload["items"][0]["durationSeconds"] = 45
        self.batch.write_text(json.dumps(self.payload), encoding="utf-8")
        with self.assertRaises(ValueError):
            build_report(self.batch, self.research, self.out, self.root)

    def test_rejects_missing_source(self):
        self.payload["items"][0]["source"] = "../outside.md"
        self.batch.write_text(json.dumps(self.payload), encoding="utf-8")
        with self.assertRaises(ValueError):
            build_report(self.batch, self.research, self.out, self.root)

    def test_rejects_duplicate_task_ids(self):
        duplicate = dict(self.payload["items"][0])
        duplicate["title"] = "Second task"
        self.payload["items"].append(duplicate)
        self.batch.write_text(json.dumps(self.payload), encoding="utf-8")
        with self.assertRaises(ValueError):
            build_report(self.batch, self.research, self.out, self.root)

    def test_rejects_blank_task_title(self):
        self.payload["items"][0]["title"] = "   "
        self.batch.write_text(json.dumps(self.payload), encoding="utf-8")
        with self.assertRaises(ValueError):
            build_report(self.batch, self.research, self.out, self.root)

    def test_rejects_duplicate_batch_ids(self):
        from unittest.mock import patch
        second = self.root / "batch-2.json"
        second.write_text(json.dumps(self.payload), encoding="utf-8")
        with patch("regi_background_worker.ADDITIONAL_BATCHES", [Path("batch-2.json")]):
            with self.assertRaises(ValueError):
                build_report(self.batch, self.research, self.out, self.root)

    def test_rejects_non_string_stage(self):
        self.payload["items"][0]["stage"] = ["script"]
        self.batch.write_text(json.dumps(self.payload), encoding="utf-8")
        with self.assertRaises(ValueError):
            build_report(self.batch, self.research, self.out, self.root)

    def test_rejects_boolean_duration(self):
        self.payload["items"][0]["durationSeconds"] = True
        self.batch.write_text(json.dumps(self.payload), encoding="utf-8")
        with self.assertRaises(ValueError):
            build_report(self.batch, self.research, self.out, self.root)

    def test_includes_research_status(self):
        self.research.write_text(json.dumps([{
            "title": "Example", "url": "https://example.com",
            "fetch_ok": True, "checked_at_utc": "2026-12-13 00:00 UTC",
            "excerpt": "public snippet"
        }]), encoding="utf-8")
        report = build_report(self.batch, self.research, self.out, self.root)
        self.assertEqual(report["public_research"]["sources_available"], 1)


if __name__ == "__main__":
    unittest.main()
