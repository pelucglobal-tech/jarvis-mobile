import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from regi_agent_orchestrator import run_agents, source_scout, aula_editor, governance_guardian, AGENTS

class SpecialistAgentTests(unittest.TestCase):
    def write_json(self, path, value):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(value), encoding="utf-8")

    def test_three_specialist_workers_are_registered_with_no_external_capabilities(self):
        self.assertEqual(set(AGENTS), {"source_scout", "aula_editor", "governance_guardian"})
        for profile in AGENTS.values():
            self.assertTrue(profile["capabilities"])
            self.assertNotIn("publish", profile["capabilities"])
            self.assertNotIn("contact_external", profile["capabilities"])

    def test_source_scout_reports_only_source_evidence(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_json(root / "output/safe-source-research.json", [
                {"title": "Source A", "fetch_ok": True},
                {"title": "Source B", "fetch_ok": False},
            ])
            result = source_scout(root, root / "agents")
            self.assertEqual(result["sources_checked"], 2)
            self.assertEqual(result["sources_available"], 1)
            self.assertEqual(result["sources_unavailable"], ["Source B"])
            self.assertFalse(result["eligibility_confirmed"])
            self.assertEqual(result["applications_sent"], 0)

    def test_aula_editor_prioritizes_missing_sections_without_approving_release(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.write_json(root / "output/regi-background-worker.json", {"content_tasks": [
                {"id": "AULA-001", "structural_content_review": {"passed": False, "checks": {"hook": True, "subtitles": False}}},
                {"id": "AULA-002", "structural_content_review": {"passed": True, "checks": {"hook": True}}},
            ]})
            result = aula_editor(root, root / "agents")
            self.assertEqual(result["drafts_reviewed"], 2)
            self.assertEqual(result["structurally_complete"], 1)
            self.assertEqual(result["drafts_needing_work"], [{"task_id": "AULA-001", "missing_sections": ["subtitles"]}])
            self.assertFalse(result["editorial_release_approved"])
            self.assertEqual(result["videos_published"], 0)

    def test_orchestrator_writes_three_agent_reports_and_zero_action_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            out = root / "output"
            self.write_json(out / "safe-source-research.json", [{"title": "Source", "fetch_ok": True}])
            self.write_json(out / "regi-background-worker.json", {"content_tasks": []})
            with patch("regi_agent_orchestrator.HANDLERS", {
                "source_scout": lambda root, out: {"sources_available": 1},
                "aula_editor": lambda root, out: {"drafts_reviewed": 0},
                "governance_guardian": lambda root, out: {"departments_checked": 42},
            }):
                result = run_agents(root=root, out_dir=out / "agents")
            self.assertEqual(result["agents_completed"], 3)
            self.assertEqual(result["agents_failed"], 0)
            self.assertEqual(result["ai_calls"], 0)
            self.assertEqual(result["external_actions"], 0)
            self.assertEqual(result["spending_eur"], 0)
            self.assertTrue((out / "agents/summary.json").is_file())
            self.assertTrue((out / "agents/execution-journal.jsonl").is_file())
            for agent_id in AGENTS:
                self.assertTrue((out / "agents" / (agent_id + ".json")).is_file())

    def test_governance_agent_fails_closed_when_permissions_open(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            catalog = {"rules": {"defaultPermissions": {"publish": True}}}
            self.write_json(root / "preview/v0835/regi-org-catalog-v1.json", catalog)
            with self.assertRaisesRegex(ValueError, "default_permissions_not_locked"):
                governance_guardian(root, root / "output/agents")

if __name__ == "__main__":
    unittest.main()
