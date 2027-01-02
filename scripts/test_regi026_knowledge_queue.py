import copy
import json
import tempfile
import unittest
from datetime import date, datetime, timezone
from pathlib import Path
from unittest.mock import patch

import hashlib
from regi026_knowledge_queue import build_queue, main, read_input, MAX_BYTES, MAX_DEPTH, load_document, utc_today, build_public_review_queue, canonical_url
from regi026_knowledge_sources import PUBLIC_SOURCE_JSON, PUBLIC_SOURCE_GIT_BLOB

ROOT = Path(__file__).resolve().parents[1]
AS_OF = date(2026, 12, 31)
SEED = json.loads(PUBLIC_SOURCE_JSON)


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

    def test_exact_corpus_and_output_blob_match(self):
        def blob(raw):
            return hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
        self.assertEqual(blob(PUBLIC_SOURCE_JSON.encode("utf-8")), PUBLIC_SOURCE_GIT_BLOB)
        result = build_queue(SEED, AS_OF)
        raw = (json.dumps(result, indent=2, ensure_ascii=False) + "\n").encode()
        self.assertEqual(blob(raw), "2ab51e5c82e4a7648c8ff1a9f2098de7a5d9d7a1")
        self.assertEqual(len(result["review_queues"]), 26)
        self.assertEqual(sum(map(len, result["review_queues"].values())), 45)

    def test_secret_prefixes_in_url_path_redacted(self):
        for marker in ["ghp_" + "Z"*36, "github_pat_" + "Z"*36,
                       "sk-" + "Z"*24, "AIza" + "Z"*35, "AKIA" + "Z"*16]:
            with self.subTest(prefix=marker[:3]):
                result = build_queue(single(source_url="https://docs.github.com/path/" + marker), AS_OF)
                self.assertEqual(result["rejected"][0]["reason"], "possible_sensitive_data")
                self.assertNotIn(marker, json.dumps(result))

    def test_secret_segment_and_prefix_without_boundary(self):
        for path in ["token", "password", "api_key", "preghp_" + "Z"*30]:
            with self.subTest(path=path):
                self.assert_rejected("possible_sensitive_data", source_url="https://docs.github.com/path/"+path)

    def test_nested_bytes_fail_closed_before_parse(self):
        with self.assertRaisesRegex(ValueError, "input_too_deep"):
            load_document(b"[" * 2000 + b"0" + b"]" * 2000)
        with self.assertRaisesRegex(ValueError, "input_not_bytes"):
            load_document("{}")

    def test_depth_ignores_escaped_quoted_brackets(self):
        v = '["\\\"' + ('[' * (MAX_DEPTH + 3)) + '"'
        self.assertEqual(load_document(json.dumps({"value": v}).encode())["value"], v)
        self.assertEqual(load_document(b"["*MAX_DEPTH + b"0" + b"]"*MAX_DEPTH), self._nest(0, MAX_DEPTH))

    @staticmethod
    def _nest(value, depth):
        for _ in range(depth):
            value = [value]
        return value

    def test_no_float_or_compact_date(self):
        with self.assertRaisesRegex(ValueError, "unexpected_float"):
            load_document(b'{"x":1e309}')
        self.assert_rejected("invalid_date", observed_date="20261231")

    def test_live_corpus_age_window_expires_without_replay(self):
        with patch("regi026_knowledge_queue.utc_today", return_value=date(2027, 3, 31)):
            self.assertEqual(build_public_review_queue()["candidate_count"], 7)
        with patch("regi026_knowledge_queue.utc_today", return_value=date(2027, 4, 1)):
            report = build_public_review_queue()
            self.assertEqual(report["candidate_count"], 0)
            self.assertEqual(report["rejected_count"], 7)
            self.assertTrue(all(r["reason"] == "stale_observation" for r in report["rejected"]))
        with patch("regi026_knowledge_sources.PUBLIC_SOURCE_JSON", "{}"):
            with self.assertRaisesRegex(ValueError, "source_blob_mismatch"):
                build_public_review_queue()

    def test_live_utc_and_no_historical_replay_accidental(self):
        with patch("regi026_knowledge_queue.datetime") as dt:
            dt.now.return_value = datetime(2026, 12, 31, 23, 59, tzinfo=timezone.utc)
            self.assertEqual(utc_today(), AS_OF)
            dt.now.assert_called_with(timezone.utc)
            self.assertEqual(build_public_review_queue()["candidate_count"], 7)
        with tempfile.TemporaryDirectory() as temp:
            inp, out = Path(temp)/"input.json", Path(temp)/"output.json"
            inp.write_text(PUBLIC_SOURCE_JSON, encoding="utf-8")
            self.assertEqual(main([str(inp), str(out), "--as-of", "2026-12-31"]), 1)
            self.assertFalse(out.exists())
            with patch("regi026_knowledge_queue.utc_today", return_value=AS_OF):
                self.assertEqual(main([str(inp), str(out)]), 0)
                data = json.loads(out.read_bytes())
                self.assertEqual(data["evaluation_mode"], "utc_live")
                self.assertEqual(data["candidate_count"], 7)

    def test_cli_no_network_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as temp, patch("socket.socket", side_effect=AssertionError("network")):
            root = Path(temp)
            out = root / "queue.json"
            inp = root / "sources.json"
            inp.write_text(PUBLIC_SOURCE_JSON, encoding="utf-8")
            args = [str(inp), str(out), "--replay", "--as-of", "2026-12-31"]
            self.assertEqual(main(args), 0)
            original = out.read_bytes()
            self.assertEqual(json.loads(original)["evaluation_mode"], "historical_replay")
            self.assertEqual(main(args), 1)
            self.assertEqual(out.read_bytes(), original)
            self.assertEqual(main([str(inp), str(inp), "--replay", "--as-of", "2026-12-31"]), 1)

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
            self.assertEqual(main([str(path), str(out), "--replay", "--as-of", "2026-12-31"]), 2)
            result = json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(result["candidate_count"], 0)
            self.assertEqual(result["rejected_count"], 1)


if __name__ == "__main__":
    unittest.main()
