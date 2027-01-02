#!/usr/bin/env python3
"""Static guard and offline preparation tests; never dispatch or contact a service."""
import json
from pathlib import Path
import tempfile
import unittest

from regi054_workflow_review import inspect, mapping_sections, main_guard
from regi033_review_cards import materialize

ROOT=Path(__file__).resolve().parents[1]
WORKFLOW=ROOT/".github/workflows/regi-nightly-research.yml"

class NightlyResearchWorkflowSafetyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source=WORKFLOW.read_text(encoding="utf-8")
        cls.review=inspect(WORKFLOW.name,cls.source)

    def test_manual_only_main_and_read_only(self):
        self.assertEqual(self.review["events"],["workflow_dispatch"])
        self.assertFalse(self.review["findings"])
        root=mapping_sections(list(enumerate(self.source.splitlines(),1)),0)
        jobs=mapping_sections(root["jobs"]["children"],2)
        research=mapping_sections(jobs["research"]["children"],4)
        self.assertTrue(main_guard(research))
        self.assertIn("persist-credentials: false",self.source)

    def test_no_secret_owner_session_or_live_provider_reference(self):
        self.assertEqual(self.review["secret_reference_jobs"],0)
        self.assertEqual(self.review["production_reference_jobs"],0)
        self.assertEqual(self.review["deployment_reference_jobs"],0)
        for marker in ("secrets.","REGI_OWNER_TOKEN","SESSION_TOKEN","/api/auth/session","/api/ai/chat",
                       "gemini","urlopen","curl ","requests."):
            self.assertNotIn(marker,self.source)

    def test_only_curated_offline_review_script(self):
        self.assertIn("python scripts/regi033_review_cards.py output/nightly-review-cards",self.source)
        self.assertNotIn("regi_learning_memory",self.source)
        self.assertNotIn("regi_safe_source_research.py",self.source)
        self.assertIn("test_regi029_source_review test_regi033_review_cards",self.source)

    def test_prepared_cards_actual_local_cli_payload_remains_gated(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp)
            result=materialize(directory)
            self.assertGreater(result["files_created"],0)
            self.assertFalse(result["automatic_execution"])
            self.assertFalse(result["external_sources_verified"])
            for p in directory.glob("*.json"):
                bundle=json.loads(p.read_text())
                self.assertNotEqual(bundle["department_id"],"D13")
                self.assertFalse(bundle["automatic_execution"])
                self.assertEqual(bundle["provider_calls"],0)
                self.assertFalse(bundle["external_actions"])
                for card in bundle["cards"]:
                    self.assertEqual(card["review_status"],"pending_review")
                    self.assertTrue(card["owner_review_required"])
                    self.assertFalse(card["execution_authorized"])
                    self.assertFalse(card["publication_authorized"])

    def test_report_artifact_only_review_cards_and_limited_retention(self):
        self.assertIn("retention-days: 14",self.source)
        self.assertIn("output/nightly-review-summary.json",self.source)
        self.assertIn("output/nightly-review-cards/*.json",self.source)
        self.assertNotIn("output/**",self.source)
        self.assertNotIn("output/session",self.source)

if __name__=="__main__":
    unittest.main(verbosity=2)
