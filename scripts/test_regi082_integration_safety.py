"""Integration-specific negative cases; original REGI-069 tests untouched."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from datetime import date
import regi026_knowledge_queue as queue
from regi033_review_cards import materialize
from regi069_cli import demo_request, prepare_snapshots, run_request, read_json, verify_output, encode, FILE_LIMIT


class IntegrationSafetyTests(unittest.TestCase):
    def setUp(self):
        local = tempfile.TemporaryDirectory()
        self.addCleanup(local.cleanup)
        self.root = Path(local.name)
        self.corpus = self.root / "corpus"
        self.corpus.mkdir()
        with patch.object(queue, "utc_today", return_value=date(2027, 1, 2)):
            materialize(self.corpus)
        self.alias = self.root / "alias"
        self.alias.symlink_to(self.root, target_is_directory=True)

    def test_output_under_symlink_or_traversal_rejected(self):
        for path in (self.alias / "result", self.corpus / ".." / "result"):
            with self.assertRaises(ValueError):
                run_request(demo_request(), self.corpus, path)
        self.assertFalse((self.root / "result").exists())

    def test_snapshot_output_under_symlink_rejected(self):
        with self.assertRaises(ValueError):
            prepare_snapshots(self.alias / "snapshots")
        self.assertFalse((self.root / "snapshots").exists())

    def test_input_path_and_size_fail_closed(self):
        p = self.root / "fixture.json"
        p.write_text("{}")
        with self.assertRaises(ValueError):
            read_json(self.alias / p.name)
        p.write_bytes(b" "* (FILE_LIMIT + 1))
        with self.assertRaises(ValueError):
            read_json(p)

    def test_verify_rejects_modified_safety_marker(self):
        out = self.root / "result"
        run_request(demo_request(), self.corpus, out, reference_date=date(2027, 1, 2))
        self.assertTrue(verify_output(out)["integrity_matches"])
        status = read_json(out / "status.json")
        for key, value in (("reservations_made", 1), ("quota_verified", True),
                           ("automatic_application", True), ("executed_units", False)):
            (out / "status.json").write_bytes(encode({**status, key:value}))
            with self.assertRaises(ValueError):
                verify_output(out)
        with self.assertRaises(ValueError):
            verify_output(self.alias / out.name)


if __name__ == "__main__":
    unittest.main()
