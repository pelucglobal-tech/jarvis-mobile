#!/usr/bin/env python3
import json, tempfile, unittest
from pathlib import Path
from unittest.mock import patch
from regi_aula_digital_agent_cycle import ROLES, load_brief, run_cycle

class ManifestTests(unittest.TestCase):
    def test_current_manifest_is_review_only(self):
        batch, brief, titles = load_brief()
        self.assertTrue(batch.startswith("AULA-DIGITAL"))
        self.assertTrue(titles)
        self.assertLessEqual(len(brief), 1000)
    def test_publication_enabled_is_rejected(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "manifest.json"
            path.write_text(json.dumps({"schemaVersion":1,"policy":"planning_only_owner_review_required",
                "publishing_authorized":True,"external_actions":False,
                "items":[{"title":"Unsafe","publish_authorized":False,"external_actions":False}]}),encoding="utf-8")
            with self.assertRaises(ValueError): load_brief(path)

class AgentCycleTests(unittest.TestCase):
    def test_all_roles_are_required_and_ordered(self):
        self.assertEqual(ROLES,("coordinator","researcher","content","quality"))
    def test_gemini_mode_stops_before_job_creation(self):
        with patch("regi_aula_digital_agent_cycle.request_json",return_value={
            "ok":True,"executionMode":"gemini","geminiExecutionEnabled":True}) as request:
            with self.assertRaises(RuntimeError): run_cycle("https://example.invalid","x"*40,"test-batch","test")
            self.assertEqual(request.call_count,1)

if __name__ == "__main__": unittest.main(verbosity=2)
