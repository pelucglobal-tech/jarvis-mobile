import json
import tempfile
import unittest
from pathlib import Path

from scripts.regi_version_review import build_version_review, render_markdown, suggest_version


class VersionReviewTests(unittest.TestCase):
    def comparison(self, added=(), changed=(), removed=()):
        return {"added": list(added), "changed": list(changed), "removed": list(removed)}

    def test_removed_files_suggest_major_review(self):
        self.assertEqual(suggest_version("1.2.3", self.comparison(removed=["old.md"]))["suggested"], "2.0.0")

    def test_changed_files_suggest_minor_review(self):
        self.assertEqual(suggest_version("1.2.3", self.comparison(changed=["guide.md"]))["suggested"], "1.3.0")

    def test_added_files_suggest_minor_review(self):
        self.assertEqual(suggest_version("1.2.3", self.comparison(added=["new.md"]))["suggested"], "1.3.0")

    def test_no_changes_suggest_patch_review(self):
        self.assertEqual(suggest_version("1.2.3", self.comparison())["suggested"], "1.2.4")

    def test_invalid_version_is_rejected(self):
        with self.assertRaises(ValueError):
            suggest_version("v1", self.comparison())

    def test_version_review_is_only_a_proposal(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            old, new = root / "old.json", root / "new.json"
            old.write_text(json.dumps({"schema_version": 1, "product": "kit",
                "files": [{"path": "guide.md", "sha256": "a" * 64}]}), encoding="utf-8")
            new.write_text(json.dumps({"schema_version": 1, "product": "kit",
                "files": [{"path": "guide.md", "sha256": "b" * 64},
                          {"path": "sample.md", "sha256": "c" * 64}]}), encoding="utf-8")
            review = build_version_review(old, new, "1.0.0")
            self.assertEqual(review["suggested_version"], "1.1.0")
            self.assertFalse(review["version_bump_applied"])
            self.assertTrue(review["owner_approval_required"])
            self.assertFalse(review["publication_authorized"])
            self.assertIn("NO APLICADO", render_markdown(review))


if __name__ == "__main__":
    unittest.main()
