import json
import tempfile
import unittest
from pathlib import Path

from scripts.regi_improvement_proposals import build_proposals, write_proposals


class ImprovementProposalTests(unittest.TestCase):
    def test_builds_specific_deterministic_owner_gated_proposals(self):
        coverage = {"products": [{"slug": "kit-demo", "possible_gaps": ["ejemplos_practicos", "fuentes_y_privacidad"]}]}
        draft = {"products": [{"slug": "borrador-demo", "issues": ["missing:FICHA_PRODUCTO.md", "guide_too_short"]}]}
        first = build_proposals(coverage, draft)
        second = build_proposals(coverage, draft)
        self.assertEqual(first, second)
        self.assertEqual(first["proposal_count"], 4)
        self.assertEqual(len({p["id"] for p in first["proposals"]}), 4)
        for proposal in first["proposals"]:
            self.assertEqual(proposal["status"], "pendiente_revision_propietario")
            self.assertTrue(proposal["owner_approval_required"])
            self.assertFalse(proposal["automatic_changes_allowed"])
            self.assertFalse(proposal["publication_authorized"])
        self.assertFalse(first["source_files_modified"])
        self.assertFalse(first["new_versions_created"])
        self.assertFalse(first["spending_authorized"])
        self.assertFalse(first["external_actions_performed"])

    def test_empty_signals_produce_empty_queue(self):
        result = build_proposals({"products": []})
        self.assertEqual(result["proposal_count"], 0)
        self.assertTrue(result["human_review_required"])

    def test_writer_creates_json_and_markdown_without_overwriting(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            coverage = root / "coverage.json"
            coverage.write_text(json.dumps({"products": [{"slug": "x", "possible_gaps": ["plantillas_y_ejercicios"]}]}), encoding="utf-8")
            output = root / "proposals.json"
            report = root / "proposals.md"
            result = write_proposals(coverage, output, report)
            self.assertEqual(result["proposal_count"], 1)
            self.assertIn("PENDIENTE DE REVISIÓN", report.read_text(encoding="utf-8"))
            with self.assertRaises(ValueError):
                write_proposals(coverage, output, report)
            self.assertEqual(json.loads(output.read_text(encoding="utf-8"))["proposal_count"], 1)


if __name__ == "__main__":
    unittest.main()
