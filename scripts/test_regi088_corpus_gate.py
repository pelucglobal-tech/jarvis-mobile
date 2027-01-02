"""Regression cases for complete, immutable local corpus and dashboard replay."""
import copy
from datetime import date, timedelta
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest

from regi033_review_cards import materialize
from regi061_knowledge_search import load_cards
from regi069_cli import demo_request, run_request, prepare_snapshots, encode, verify_output
from regi084_dashboard import render_verified_cli
from regi066_interop import run_rehearsal
from regi062_inventory import inventory
from regi088_corpus_gate import expected_corpus, verify_complete, verify_recorded_searches
import regi026_knowledge_queue as queue
import regi026_knowledge_sources as sources


class CompleteCorpusGateTests(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.corpus = self.root / "corpus"; self.corpus.mkdir()
        materialize(self.corpus)
        self.expected, self.counts = expected_corpus()
        self.first = self.corpus / next(iter(self.expected))
        self.output = self.root / "output"

    def test_real_exact_corpus_and_missing_bundle_regression(self):
        verify_complete(self.corpus, self.expected)
        self.assertEqual(len(load_cards(self.corpus)[0]), self.counts["card_count"])
        self.assertEqual(self.counts["department_count"], len(self.expected))
        self.first.unlink()
        # Preserve evidence that the upstream 061 loader is incomplete on
        # whole bundle absence; the integrated entry point now rejects it.
        self.assertLess(len(load_cards(self.corpus)[0]), self.counts["card_count"])
        with self.assertRaises(ValueError):
            run_request(demo_request(), self.corpus, self.output)
        self.assertFalse(self.output.exists())

    def test_addition_and_mutation_rejected_before_outputs(self):
        extra = self.corpus / "extra.json"; extra.write_text("{}")
        with self.assertRaises(ValueError): run_request(demo_request(), self.corpus, self.output)
        extra.unlink()
        self.first.write_bytes(b"{}")
        with self.assertRaises(ValueError): run_request(demo_request(), self.corpus, self.output)
        self.assertFalse(self.output.exists())

    def test_symlink_fifo_and_hardlink_rejected(self):
        first_bytes = self.first.read_bytes()
        outside = self.root / "outside.json"; outside.write_bytes(first_bytes)
        self.first.unlink()
        self.first.symlink_to(outside)
        with self.assertRaises((ValueError, OSError)): verify_complete(self.corpus, self.expected)
        self.first.unlink()
        os.mkfifo(self.first)
        with self.assertRaises((ValueError, OSError)): verify_complete(self.corpus, self.expected)
        self.first.unlink()
        os.link(outside, self.first)
        with self.assertRaises((ValueError, OSError)): verify_complete(self.corpus, self.expected)
        self.assertEqual(outside.read_bytes(), first_bytes)

    def test_ancestor_symlink_and_traversal_rejected(self):
        alias = self.root / "alias"; alias.symlink_to(self.root, target_is_directory=True)
        for directory in (alias / "corpus", self.corpus / ".." / "corpus"):
            with self.assertRaises((ValueError, OSError)):
                verify_complete(directory, self.expected)

    def test_live_and_expired_reference_keep_distinct_modes(self):
        status = run_request(demo_request(), self.corpus, self.output)
        self.assertEqual(status["executed_units"], 0)
        live = json.loads((self.output / "knowledge.json").read_bytes())
        self.assertTrue(all(h["complete_corpus"] and h["date_mode"] == "live_utc"
                            and h["loaded_card_count"] == self.counts["card_count"] for h in live["queries"]))
        self.assertEqual(verify_recorded_searches(live, demo_request())[0], "live_utc")
        latest = max(queue.parse_date(r["observed_date"]) for r in json.loads(sources.PUBLIC_SOURCE_JSON)["records"])
        historical = self.root / "history"
        status = run_request(demo_request(), self.corpus, historical, reference_date=latest+timedelta(days=queue.MAX_AGE_DAYS+1))
        self.assertEqual(status["matches"], [0, 0, 0])
        old = json.loads((historical / "knowledge.json").read_bytes())
        self.assertEqual(verify_recorded_searches(old, demo_request())[0], "explicit_reference_date")
        self.assertTrue(all(h["complete_corpus"] for h in old["queries"]))

    def test_dashboard_rejects_rehashed_semantic_tamper(self):
        run_request(demo_request(), self.corpus, self.output)
        snap = self.root / "snap"; prepare_snapshots(snap)
        interop = self.root / "interop.json"
        interop.write_bytes(encode(run_rehearsal(snap, fault="absence_and_change")))
        self.assertIn("Fecha UTC declarada al generar la consulta", render_verified_cli(self.output, interop))
        # Substitute semantic content then rebuild all unsigned hash metadata;
        # the physical index still matches, but replay cannot reconcile.
        path = self.output / "knowledge.json"
        knowledge = json.loads(path.read_bytes())
        for h in knowledge["queries"]:
            h["loaded_card_count"] -= 1
            h["loaded_department_count"] -= 1
            h["complete_corpus"] = False
        path.write_bytes(encode(knowledge))
        manifest_path = self.output / "manifest.json"
        manifest = json.loads(manifest_path.read_bytes())
        next(e for e in manifest["entries"] if e["path"] == path.name)["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        manifest_path.write_bytes(encode(manifest))
        idx = self.output / "index.json"
        idx.write_bytes(encode(inventory(self.output, manifest)))
        status = self.output / "status.json"
        marker = json.loads(status.read_bytes())
        marker["manifest_sha256"] = hashlib.sha256(manifest_path.read_bytes()).hexdigest()
        marker["index_sha256"] = hashlib.sha256(idx.read_bytes()).hexdigest()
        status.write_bytes(encode(marker))
        self.assertTrue(verify_output(self.output)["integrity_matches"])
        with self.assertRaises(ValueError):
            render_verified_cli(self.output, interop)

    def test_historical_dashboard_labels_date_explicitly(self):
        day = date(2027, 1, 2)
        run_request(demo_request(), self.corpus, self.output, reference_date=day)
        snap = self.root / "snap"; prepare_snapshots(snap)
        interop = self.root / "interop.json"
        interop.write_bytes(encode(run_rehearsal(snap, reference_date=day, fault="absence_and_change")))
        page = render_verified_cli(self.output, interop)
        self.assertIn("Fecha UTC explícita de referencia histórica: 2027-01-02", page)
        self.assertIn("No acredita vigencia actual ni revalida fuentes.", page)


if __name__ == "__main__":
    unittest.main()
