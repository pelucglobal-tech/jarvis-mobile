#!/usr/bin/env python3
"""Static safety tests for REGI's owner-triggered AI research workflow.

These tests inspect the workflow only; they never call Gemini or any external API.
"""
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github/workflows/regi-nightly-research.yml"


class NightlyResearchWorkflowSafetyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = WORKFLOW.read_text(encoding="utf-8")

    def test_ai_research_is_manual_only(self):
        self.assertIn("workflow_dispatch:", self.source)
        self.assertNotIn("  schedule:", self.source)
        self.assertNotIn("  push:", self.source)
        self.assertNotIn("  pull_request:", self.source)

    def test_research_uses_bounded_same_host_source_reader(self):
        self.assertIn("run: python3 scripts/regi_safe_source_research.py", self.source)
        self.assertNotIn("urlopen(", self.source)
        self.assertNotIn("from urllib.request import Request, urlopen", self.source)

    def test_owner_token_is_only_used_to_create_short_lived_session(self):
        self.assertIn("https://regi-api.pelucglobal.workers.dev/api/auth/session", self.source)
        self.assertIn('Authorization: Bearer $REGI_OWNER_TOKEN', self.source)
        self.assertIn('test "$SESSION_TTL" = "900"', self.source)
        self.assertIn("unset REGI_OWNER_TOKEN", self.source)
        self.assertIn('Authorization: Bearer $SESSION_TOKEN', self.source)
        chat_start = self.source.index('http_code=$(curl')
        chat_end = self.source.index('echo "REGI API HTTP status:', chat_start)
        chat_call = self.source[chat_start:chat_end]
        self.assertIn('-H "Authorization: Bearer $SESSION_TOKEN"', chat_call)
        self.assertNotIn("REGI_OWNER_TOKEN", chat_call)

    def test_session_is_not_logged_or_saved_as_an_artifact(self):
        self.assertIn("rm -f output/session.json", self.source)
        self.assertIn("unset SESSION_TOKEN", self.source)
        self.assertNotIn('echo "$SESSION_TOKEN"', self.source)
        self.assertNotIn("output/session.json\n", self.source.split("path:", 1)[-1])

    def test_ai_request_remains_explicitly_gemini_only(self):
        self.assertIn('json.dump({"provider":"gemini","message":prompt}', self.source)
        self.assertIn("https://regi-api.pelucglobal.workers.dev/api/ai/chat", self.source)

    def test_research_cannot_apply_for_jobs_or_take_external_actions(self):
        for phrase in (
            "No registres cuentas",
            "no solicites trabajos",
            "no envíes mensajes",
            "no publiques",
            "no compres",
            "asumas compromisos",
        ):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.source)


    def test_secret_bearing_jobs_are_restricted_to_main(self):
        deploy = (ROOT / ".github/workflows/deploy-regi-worker.yml").read_text(encoding="utf-8")
        deploy_job = deploy.split("jobs:", 1)[1].split("\n", 1)[1]
        research_job = self.source.split("jobs:", 1)[1].split("\n", 1)[1]
        guard = "if: github.ref == 'refs/heads/main'"
        self.assertIn(guard, deploy_job.split("steps:", 1)[0])
        self.assertIn(guard, research_job.split("steps:", 1)[0])

    def test_deploy_is_push_to_main_only_and_has_defense_in_depth_guard(self):
        deploy = (ROOT / ".github/workflows/deploy-regi-worker.yml").read_text(encoding="utf-8")
        self.assertIn("branches:\n      - main", deploy)
        self.assertNotIn("workflow_dispatch:", deploy)
        deploy_job = deploy.split("jobs:", 1)[1].split("\n", 1)[1]
        self.assertIn("if: github.ref == 'refs/heads/main'", deploy_job.split("steps:", 1)[0])

    def test_deploy_never_writes_production_sync_state_or_calls_gemini(self):
        deploy = (ROOT / ".github/workflows/deploy-regi-worker.yml").read_text(encoding="utf-8")
        self.assertNotIn('"-X PUT"', deploy)
        self.assertNotIn(" -X PUT ", deploy)
        self.assertNotIn('method: "PUT"', deploy)
        self.assertNotIn("/api/ai/chat", deploy)
        self.assertNotIn("Run one real Gemini smoke test", deploy)

    def test_report_artifact_has_limited_retention(self):
        self.assertIn("retention-days: 14", self.source)


if __name__ == "__main__":
    unittest.main(verbosity=2)
