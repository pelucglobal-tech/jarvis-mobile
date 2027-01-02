import copy
import hashlib
import json
from pathlib import Path
import tempfile
import unittest

import regi070_dashboard as dashboard
from regi084_dashboard import build, render_verified_cli
from regi069_cli import ROOT, demo_request, run_request, prepare_snapshots, encode
from regi033_review_cards import materialize
from regi066_interop import run_rehearsal


class DashboardIntegrationTests(unittest.TestCase):
    def test_real_candidate_corpus_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as local:
            output = Path(local) / "tablero.html"
            result = build(output)
            raw = output.read_bytes()
            self.assertEqual(hashlib.sha256(raw).hexdigest(), result["html_sha256"])
            self.assertEqual(result["artifact_matches"], 7)
            self.assertEqual(result["executed_units"], 0)
            self.assertEqual(raw.count(b'class="dept"'), 42)
            self.assertIn(b'id="D13"', raw)
            self.assertNotIn(b"<script", raw)
            with self.assertRaises(ValueError):
                build(output)
            self.assertEqual(output.read_bytes(), raw)

    def test_responsive_layout_wraps_evidence_and_contains_tables(self):
        fixture = json.loads((ROOT / "scripts/regi070_fixture.json").read_bytes())
        page = dashboard.render(fixture, {k: "a"*64 for k in fixture})
        self.assertIn("body{margin:0;", page)
        self.assertIn("font:16px/1.58 system-ui,sans-serif;overflow-wrap:anywhere}", page)
        self.assertIn(".tablewrap{width:100%;max-width:100%;min-width:0;overflow-x:auto", page)
        self.assertIn("table-layout:fixed", page)
        self.assertIn("#evidencia li,#evidencia td{overflow-wrap:anywhere", page)
        self.assertNotIn("overflow-x:hidden", page)
        self.assertNotIn("overflow-x:clip", page)

    def test_manifest_protects_knowledge_even_when_index_matches(self):
        with tempfile.TemporaryDirectory() as local:
            root = Path(local)
            corpus = root / "corpus"; corpus.mkdir(); materialize(corpus)
            cli = root / "cli"; run_request(demo_request(), corpus, cli)
            snap = root / "snap"; prepare_snapshots(snap)
            interop = root / "interop.json"
            interop.write_bytes(encode(run_rehearsal(snap, fault="absence_and_change")))
            self.assertIn("REGI-069: estado consistente", render_verified_cli(cli, interop))
            knowledge = cli / "knowledge.json"
            data = json.loads(knowledge.read_bytes())
            data["queries"][0]["results"][0]["claim"] = "Una afirmación modificada."
            knowledge.write_bytes(encode(data))
            with self.assertRaises(ValueError):
                render_verified_cli(cli, interop)

    def test_known_sensitive_marker_and_duplicate_not_blocked(self):
        fixture = json.loads((ROOT / "scripts/regi070_fixture.json").read_bytes())
        hashes = {k: "a"*64 for k in fixture}
        private = copy.deepcopy(fixture)
        private["catalog"]["departments"][0]["name"] = "person@example.com"
        with self.assertRaises(dashboard.InvalidReport):
            dashboard.render(private, hashes)
        dup = next(t for t in fixture["queue"]["tasks"] if t["id"] == "AMBIG")
        dup["reasons"] = []
        with self.assertRaises(dashboard.InvalidReport):
            dashboard.render(fixture, hashes)

    def test_ancestor_symlink_and_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as local:
            root = Path(local); alias = root / "alias"; alias.symlink_to(root, target_is_directory=True)
            data = root / "data.json"; data.write_text("{}")
            for path in (alias / data.name, root / ".." / root.name / data.name):
                with self.assertRaises(dashboard.InvalidReport):
                    dashboard.read_report(path)
            with self.assertRaises(ValueError):
                build(alias / "out.html")
            self.assertFalse((root / "out.html").exists())


if __name__ == "__main__":
    unittest.main()
