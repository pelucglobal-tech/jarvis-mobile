import copy
import json
import tempfile
import unittest
from datetime import date
from pathlib import Path
from unittest.mock import patch

from regi006_learning_queue import build_queue, main, read_input, MAX_BYTES

ROOT = Path(__file__).resolve().parents[1]
AS_OF = date(2026, 12, 31)
SEED = json.loads((ROOT / "research/REGI_006_EVIDENCIAS_PUBLICAS.json").read_text(encoding="utf-8"))


def single(**overrides):
    record = {**copy.deepcopy(SEED["records"][0]), **overrides}
    return {"schema_version": 1, "records": [record]}


class QueueTests(unittest.TestCase):
    def assert_rejected(self, reason, **overrides):
        result = build_queue(single(**overrides), AS_OF)
        self.assertEqual(result["candidate_count"], 0)
        self.assertEqual(result["rejected"], [{"row": 1, "reason": reason}])
        self.assertEqual(result["review_queues"], {})

    def test_real_corpus(self):
        result = build_queue(SEED, AS_OF)
        self.assertEqual(result["candidate_count"], 7)
        self.assertEqual(result["rejected_count"], 0)
        self.assertFalse(result["automatic_execution"])
        self.assertNotIn("D13", result["review_queues"])
        self.assertGreaterEqual(len(result["review_queues"]), 20)
        self.assertTrue(all(not row["execution_authorized"] for row in result["candidates"]))

    def test_deterministic(self):
        self.assertEqual(build_queue(SEED, AS_OF), build_queue(SEED, AS_OF))

    def test_extra_field(self):
        self.assert_rejected("invalid_record_fields", approved=True)

    def test_unobserved(self):
        self.assert_rejected("source_not_observed", source_status="pending")

    def test_rights(self):
        self.assert_rejected("rights_not_cleared_for_reference", rights_mode="download_and_reuse")

    def test_excluded(self):
        self.assert_rejected("invalid_or_excluded_department", departments=["D14", "D13"])

    def test_unknown_department(self):
        self.assert_rejected("invalid_or_excluded_department", departments=["D43"])

    def test_duplicate_department(self):
        self.assert_rejected("invalid_or_excluded_department", departments=["D14", "D14"])

    def test_query_credentials_and_fragment(self):
        for url in [
            "https://docs.github.com/path?token=secret", "https://token@docs.github.com/path",
            "https://docs.github.com/path#fragment", "http://docs.github.com/path",
            "https://docs.github.com:443/path",
        ]:
            with self.subTest(url=url):
                self.assert_rejected("invalid_source_url", source_url=url)

    def test_host_spoofing(self):
        self.assert_rejected("unapproved_source_host", source_url="https://docs.github.com.example.com/path")

    def test_dot_segments(self):
        self.assert_rejected("invalid_source_path", source_url="https://docs.github.com/a/../path")

    def test_bad_date(self):
        self.assert_rejected("invalid_date", observed_date="2026-02-31")

    def test_stale(self):
        self.assert_rejected("stale_observation", observed_date="2026-06-01")

    def test_future(self):
        self.assert_rejected("future_observation", observed_date="2027-01-01")

    def test_sensitive_data_not_echoed(self):
        marker = "person@example.com"
        result = build_queue(single(claim=marker), AS_OF)
        self.assertEqual(result["rejected"][0]["reason"], "possible_sensitive_data")
        self.assertNotIn(marker, json.dumps(result))

    def test_text_control(self):
        self.assert_rejected("invalid_text", acceptance="malicious\x00value")

    def test_repeated_text(self):
        self.assert_rejected("nonactionable_repeated_text", action=SEED["records"][0]["claim"])

    def test_identical_duplicate_and_normalized_url(self):
        item = copy.deepcopy(SEED["records"][0])
        copy_item = copy.deepcopy(item)
        copy_item["source_url"] += "/"
        result = build_queue({"schema_version": 1, "records": [item, copy_item]}, AS_OF)
        self.assertEqual(result["candidate_count"], 1)
        self.assertEqual(result["duplicate_count"], 1)

    def test_conflict_quarantines_all_duplicates(self):
        item = copy.deepcopy(SEED["records"][0])
        variant = copy.deepcopy(item)
        variant["action"] = "Una acción distinta crea ambigüedad."
        result = build_queue({"schema_version": 1, "records": [item, item, variant, item]}, AS_OF)
        self.assertEqual(result["candidate_count"], 0)
        self.assertEqual(result["duplicate_count"], 0)
        self.assertEqual(result["rejected_count"], 4)

    def test_integer_schema_only(self):
        with self.assertRaisesRegex(ValueError, "invalid_input_envelope"):
            build_queue({**single(), "schema_version": True}, AS_OF)

    def test_cli_no_network_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp, patch("socket.socket", side_effect=AssertionError("network")):
            root = Path(temp)
            out = root / "queue.json"
            inp = ROOT / "research/REGI_006_EVIDENCIAS_PUBLICAS.json"
            args = [str(inp), str(out), "--as-of", "2026-12-31"]
            self.assertEqual(main(args), 0)
            original = out.read_bytes()
            self.assertEqual(main(args), 1)
            self.assertEqual(out.read_bytes(), original)
            self.assertEqual(main([str(inp), str(inp), "--as-of", "2026-12-31"]), 1)

    def test_reject_duplicate_json_keys(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "input.json"
            path.write_text('{"schema_version":1,"schema_version":2}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate_json_key"):
                read_input(path)

    def test_reject_nonfinite_and_oversize_json(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "input.json"
            path.write_text('{"x": NaN}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "nonfinite_json"):
                read_input(path)
            path.write_bytes(b" " * (MAX_BYTES + 1))
            with self.assertRaisesRegex(ValueError, "input_too_large"):
                read_input(path)

    def test_cli_rejected_rows_are_nonzero_and_redacted(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "input.json"
            out = Path(temp) / "output.json"
            path.write_text(json.dumps(single(departments=["D13"])), encoding="utf-8")
            self.assertEqual(main([str(path), str(out), "--as-of", "2026-12-31"]), 2)
            result = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(result["candidate_count"], 0)
            self.assertEqual(result["rejected_count"], 1)


if __name__ == "__main__":
    unittest.main()
