import copy
from datetime import timedelta
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import regi026_knowledge_queue as queue
import regi026_knowledge_sources as sources
from regi033_review_cards import build_review_cards, content_id, materialize, main


def observed():
    return max(queue.parse_date(row["observed_date"])
               for row in json.loads(sources.PUBLIC_SOURCE_JSON)["records"])


class ReviewCardsTests(unittest.TestCase):
    def test_exact_corpus_routes_and_content_address(self):
        with patch("regi026_knowledge_queue.utc_today", return_value=observed()), \
             patch("socket.socket", side_effect=AssertionError("network")):
            report = queue.build_public_review_queue()
            bundles = build_review_cards()
        self.assertEqual(len(bundles), len(report["review_queues"]))
        self.assertNotIn("D13", bundles)
        routed = set()
        for dept, bundle in bundles.items():
            self.assertEqual(bundle["bundle_id"], content_id({k:v for k,v in bundle.items() if k != "bundle_id"}))
            for card in bundle["cards"]:
                self.assertEqual(dept, card["department_id"])
                self.assertEqual(card["card_id"], content_id({k:v for k,v in card.items() if k != "card_id"}))
                self.assertFalse(card["execution_authorized"])
                self.assertFalse(card["publication_authorized"])
                self.assertFalse(card["external_sources_verified"])
                self.assertTrue(card["action"] and card["acceptance"])
                pair = (dept, card["evidence_id"])
                self.assertNotIn(pair, routed)
                routed.add(pair)
        self.assertEqual(routed, {(dept, identity) for dept, ids in report["review_queues"].items() for identity in ids})

    def test_stable_across_live_days(self):
        with patch("regi026_knowledge_queue.utc_today", return_value=observed()):
            first = build_review_cards()
        with patch("regi026_knowledge_queue.utc_today", return_value=observed()+timedelta(days=1)):
            self.assertEqual(build_review_cards(), first)

    def test_stale_rejected_no_files(self):
        with tempfile.TemporaryDirectory() as temp, \
             patch("regi026_knowledge_queue.utc_today", return_value=observed()+timedelta(days=queue.MAX_AGE_DAYS+1)):
            self.assertEqual(main([temp]), 1)
            self.assertEqual(list(Path(temp).iterdir()), [])

    def test_mutated_queue_rejected(self):
        with patch("regi026_knowledge_queue.utc_today", return_value=observed()):
            report = queue.build_public_review_queue()
            for mutate in [
                lambda r: r["candidates"][0].update(execution_authorized=0),
                lambda r: r.update(evaluation_mode="historical_replay"),
                lambda r: r["review_queues"].update(D13=[r["candidates"][0]["evidence_id"]]),
                lambda r: r["candidates"].append(copy.deepcopy(r["candidates"][0])),
                lambda r: r["candidates"][0].update(action="Contradictory action"),
                lambda r: r.update(duplicate_count=1),
            ]:
                altered = copy.deepcopy(report)
                mutate(altered)
                with patch("regi026_knowledge_queue.build_public_review_queue", return_value=altered):
                    with self.assertRaises(ValueError):
                        build_review_cards()

    def test_idempotent_file_contents_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp, patch("regi026_knowledge_queue.utc_today", return_value=observed()):
            path = Path(temp)
            first = materialize(path)
            before = {p.name:p.read_bytes() for p in path.iterdir()}
            second = materialize(path)
            self.assertEqual(first["files_created"], first["department_count"])
            self.assertEqual(second["files_created"], 0)
            self.assertEqual(second["files_reused"], first["files_created"])
            self.assertEqual(before, {p.name:p.read_bytes() for p in path.iterdir()})
            target = next(path.iterdir())
            target.write_bytes(b"untouchable")
            with self.assertRaises(ValueError):
                materialize(path)
            self.assertEqual(target.read_bytes(), b"untouchable")

    def test_reject_symlink_directory_and_file(self):
        with tempfile.TemporaryDirectory() as temp, patch("regi026_knowledge_queue.utc_today", return_value=observed()):
            root = Path(temp)
            real = root/"real"
            real.mkdir()
            alias = root/"alias"
            alias.symlink_to(real, target_is_directory=True)
            with self.assertRaises(OSError):
                materialize(alias)
            self.assertEqual(list(real.iterdir()), [])
            target = root/"untouchable"
            target.write_bytes(b"safe")
            bundle = next(iter(build_review_cards().values()))
            (real/f"{bundle['department_id']}-{bundle['bundle_id']}.json").symlink_to(target)
            with self.assertRaises(OSError):
                materialize(real)
            self.assertEqual(target.read_bytes(), b"safe")

    def test_reject_dotdot_path(self):
        with tempfile.TemporaryDirectory() as temp, patch("regi026_knowledge_queue.utc_today", return_value=observed()):
            path = Path(temp)
            child = path/"child"
            child.mkdir()
            with self.assertRaises(ValueError):
                materialize(child/"..")
            self.assertEqual(list(child.iterdir()), [])


if __name__ == "__main__":
    unittest.main()
