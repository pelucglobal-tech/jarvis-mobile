import copy
import json
import unittest
from datetime import timedelta
from pathlib import Path
from unittest.mock import patch

import regi026_knowledge_queue as queue
import regi026_knowledge_sources as sources
from regi029_source_review import source_review

ROOT = Path(__file__).resolve().parents[1]


class SourceReviewTests(unittest.TestCase):
    def test_live_corpus_reconciled_without_io(self):
        actual = queue.build_public_review_queue()
        with patch("socket.socket", side_effect=AssertionError("network")), \
             patch("pathlib.Path.open", side_effect=AssertionError("file IO")):
            checks, detail = source_review(ROOT)
        self.assertTrue(all(v for k, v in checks.items() if k != "no_rejected_or_stale_sources"))
        self.assertEqual(checks["no_rejected_or_stale_sources"], not actual["rejected"])
        self.assertEqual(detail["candidate_count"], actual["candidate_count"])
        self.assertEqual(detail["assignment_count"], sum(map(len, actual["review_queues"].values())))
        self.assertFalse(detail["external_sources_verified"])
        self.assertNotIn("https://", json.dumps(detail))

    def test_expired_corpus_actionable(self):
        observed = max(queue.parse_date(row["observed_date"])
                       for row in json.loads(sources.PUBLIC_SOURCE_JSON)["records"])
        with patch("regi026_knowledge_queue.utc_today", return_value=observed + timedelta(days=queue.MAX_AGE_DAYS + 1)):
            checks, detail = source_review(ROOT)
        self.assertFalse(checks["no_rejected_or_stale_sources"])
        self.assertTrue(checks["evidence_ids_reconcile"])
        self.assertGreater(detail["stale_count"], 0)
        self.assertIn("curated_sources_stale", detail["finding_codes"])

    def current_fixture(self):
        rows = json.loads(sources.PUBLIC_SOURCE_JSON)["records"]
        day = max(queue.parse_date(row["observed_date"]) for row in rows)
        with patch("regi026_knowledge_queue.utc_today", return_value=day):
            return day, queue.build_public_review_queue()

    def check_tampered(self, mutate):
        day, result = self.current_fixture()
        mutate(result)
        with patch("regi026_knowledge_queue.utc_today", return_value=day), \
             patch("regi026_knowledge_queue.build_public_review_queue", return_value=result):
            return source_review(ROOT)

    def test_reject_permission_mutation(self):
        checks, _ = self.check_tampered(lambda report: report["candidates"][0].update(execution_authorized=True))
        self.assertFalse(checks["review_only_permissions"])
        self.assertFalse(checks["evidence_ids_reconcile"])

    def test_reject_invalid_routes(self):
        def mutate(report):
            evidence_id = report["candidates"][0]["evidence_id"]
            report["review_queues"]["D13"] = [evidence_id]
            existing = next(key for key in report["review_queues"] if key != "D13")
            report["review_queues"][existing].append(report["review_queues"][existing][0])
        checks, _ = self.check_tampered(mutate)
        self.assertFalse(checks["department_routes_reconcile"])
        self.assertFalse(checks["eligible_unique_routes"])

    def test_reject_repeated_candidate_even_same_id(self):
        checks, _ = self.check_tampered(lambda report: report["candidates"].append(copy.deepcopy(report["candidates"][0])))
        self.assertFalse(checks["evidence_ids_reconcile"])
        self.assertFalse(checks["input_counts_reconcile"])

    def test_reject_historical_replay(self):
        checks, _ = self.check_tampered(lambda report: report.update(evaluation_mode="historical_replay"))
        self.assertFalse(checks["live_utc_evaluation"])

    def test_redact_invalid_source(self):
        with patch("regi026_knowledge_sources.PUBLIC_SOURCE_JSON", '{"private":"sensitive test value"}'):
            checks, detail = source_review(ROOT)
        self.assertFalse(checks["curated_corpus_loaded"])
        self.assertIn("source_review_unavailable", detail["finding_codes"])
        self.assertNotIn("sensitive test value", json.dumps(detail))

    def test_reject_other_checkout(self):
        checks, detail = source_review(ROOT / "nonexistent")
        self.assertFalse(checks["repository_scope_matches"])
        self.assertIn("source_review_unavailable", detail["finding_codes"])


if __name__ == "__main__":
    unittest.main()
