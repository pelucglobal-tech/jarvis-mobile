#!/usr/bin/env python3
"""Static safety tests for the supervised executor's rerun/replay workflow."""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/regi-safe-public-source-research.yml"


class InternalExecutorWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = WORKFLOW.read_text(encoding="utf-8")

    def test_pull_requests_run_tests_only(self):
        self.assertIn("pull_request:", self.source)
        for step in (
            "Collect allowlisted public sources",
            "Process internal production queue",
            "Execute bounded internal task plan",
            "Save REGI background work report",
        ):
            block_start = self.source.index("- name: " + step)
            block_end = self.source.find("\n      - name:", block_start + 1)
            block = self.source[block_start:block_end if block_end >= 0 else None]
            self.assertIn("if: github.event_name != 'pull_request'", block)

    def test_scheduled_and_manual_execution_requires_owner_enabled_flag(self):
        self.assertIn("vars.REGI_INTERNAL_AUTOMATION_ENABLED == 'true'", self.source)
        for step in (
            "Collect allowlisted public sources",
            "Process internal production queue",
            "Execute bounded internal task plan",
            "Save REGI background work report",
        ):
            block_start = self.source.index("- name: " + step)
            block_end = self.source.find("\n      - name:", block_start + 1)
            block = self.source[block_start:block_end if block_end >= 0 else None]
            self.assertIn("vars.REGI_INTERNAL_AUTOMATION_ENABLED == 'true'", block)

    def test_workflow_rerun_restores_previous_execution_journal(self):
        self.assertIn("github.run_attempt > 1", self.source)
        self.assertIn("actions/download-artifact@v4", self.source)
        self.assertIn("name: regi-background-work-${{ github.run_id }}", self.source)
        self.assertIn("path: output", self.source)

    def test_missing_journal_on_rerun_fails_closed(self):
        self.assertIn("steps.restore_journal.outcome != 'success'", self.source)
        self.assertIn("refusing to repeat internal tasks", self.source)
        self.assertIn("exit 1", self.source)

    def test_rerun_replaces_artifact_with_updated_append_only_journal(self):
        self.assertIn("actions/upload-artifact@v4", self.source)
        self.assertIn("overwrite: true", self.source)
        self.assertIn("output/regi-internal-execution-journal.jsonl", self.source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
