from datetime import date
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from contextlib import redirect_stdout, redirect_stderr

from regi033_review_cards import materialize, content_id, canonical_bytes
from regi061_knowledge_search import search, main, MAX_FILE_BYTES


VALID_DATE = date(2027, 1, 2)
EXPIRY_DATE = date(2027, 3, 31)
AFTER_EXPIRY = date(2027, 4, 1)


class SearchTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        # REGI-033 produces actual corpus. Freeze only the producer's UTC clock
        # during this reproduction to keep tests valid after source expiration.
        from unittest.mock import patch
        with patch("regi026_knowledge_queue.utc_today", return_value=VALID_DATE):
            generated = materialize(self.directory)
        self.assertEqual(generated["card_count"], 45)
        self.assertEqual(generated["department_count"], 26)

    def call(self, words="service worker", **kwargs):
        return search(self.directory, words, **({"as_of": VALID_DATE} | kwargs))

    def change_bundle(self, transform, department="D31", fix_card=True):
        original = next(self.directory.glob(department + "-*.json"))
        bundle = json.loads(original.read_text())
        transform(bundle)
        if fix_card:
            for card in bundle["cards"]:
                card["card_id"] = content_id({k: v for k, v in card.items() if k != "card_id"})
        bundle["bundle_id"] = content_id({k: v for k, v in bundle.items() if k != "bundle_id"})
        original.unlink()
        new = self.directory / f"{department}-{bundle['bundle_id']}.json"
        new.write_bytes(canonical_bytes(bundle))
        return new

    def test_actual_corpus_and_provenance(self):
        result = self.call(department="D31")
        self.assertTrue(result["complete_corpus"])
        self.assertEqual((result["loaded_card_count"], result["loaded_department_count"]), (45, 26))
        self.assertEqual(result["match_count"], 1)
        row = result["results"][0]
        self.assertEqual(row["department_ids"], ["D31"])
        self.assertEqual(row["observed_date"], "2026-12-31")
        self.assertEqual(row["expires_after_utc_date"], EXPIRY_DATE.isoformat())
        self.assertTrue(row["source_url"].startswith("https://developer.mozilla.org/"))
        self.assertEqual(row["publisher"], "MDN Web Docs")
        self.assertEqual(row["review_status"], "pending_review")
        self.assertFalse(row["external_sources_verified"])
        self.assertTrue(row["owner_review_required"])
        self.assertFalse(row["execution_authorized"])
        self.assertFalse(row["publication_authorized"])
        self.assertIn("claim", row["matched_fields"])

    def test_global_results_group_by_evidence(self):
        results = self.call()["results"]
        self.assertEqual(len(results), 1)
        self.assertEqual(len(results[0]["department_ids"]), 6)
        self.assertEqual(len(set(results[0]["card_ids"])), 6)

    def test_normalizes_accents_and_case(self):
        a = self.call("LICENCIA")
        b = self.call("licÉncia")
        self.assertEqual(a, b)
        self.assertGreater(a["match_count"], 0)

    def test_empty_result_is_not_error(self):
        result = self.call("xyznotfound")
        self.assertEqual(result["results"], [])
        self.assertEqual(result["match_count"], 0)
        self.assertTrue(result["complete_corpus"])

    def test_all_keywords_required(self):
        self.assertEqual(self.call("service xyznotfound")["match_count"], 0)

    def test_department_scope_no_result(self):
        self.assertEqual(self.call(department="D21")["match_count"], 0)

    def test_limit_and_deterministic_order(self):
        full = self.call("prueba")
        one = self.call("prueba", limit=1)
        self.assertGreater(full["match_count"], 1)
        self.assertEqual(one["match_count"], full["match_count"])
        self.assertEqual(one["results"], full["results"][:1])
        self.assertEqual(full, self.call("prueba"))

    def test_expiry_inclusive(self):
        self.assertEqual(self.call(as_of=EXPIRY_DATE)["match_count"], 1)

    def test_expired_excluded_default(self):
        result = self.call(as_of=AFTER_EXPIRY)
        self.assertEqual(result["expired_scoped_card_count"], 45)
        self.assertEqual(result["match_count"], 0)

    def test_expired_reference_label(self):
        result = self.call(as_of=AFTER_EXPIRY, include_expired=True)
        self.assertEqual(result["match_count"], 1)
        self.assertEqual(result["results"][0]["freshness"], "expired_reference_only")
        self.assertEqual(result["results"][0]["review_status"], "pending_review")
        self.assertFalse(result["results"][0]["execution_authorized"])

    def test_future_observation_rejected(self):
        with self.assertRaisesRegex(ValueError, "future_observation"):
            self.call(as_of=date(2026, 12, 30))

    def test_invalid_queries(self):
        for words in ("", "   ", "###", "de la y", "x" * 161, "test\nquery",
                      "a b c d e f g h i j k l m n", "token=synthetic-fixture",
                      "nobody@example.invalid", None, 12):
            with self.subTest(words=words), self.assertRaises(ValueError):
                self.call(words)

    def test_invalid_filters(self):
        for kwargs in ({"department": "D13"}, {"department": "D99"}, {"limit": 0},
                       {"limit": 26}, {"limit": True}, {"include_expired": 1},
                       {"as_of": "2027-01-02"}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.call(**kwargs)

    def test_partial_corpus_distinguished(self):
        original = next(self.directory.glob("D04-*.json"))
        original.unlink()
        result = self.call()
        self.assertFalse(result["complete_corpus"])
        self.assertEqual(result["loaded_department_count"], 25)
        self.assertEqual(result["expected_department_count"], 26)

    def test_empty_directory_rejected(self):
        for file in self.directory.iterdir():
            file.unlink()
        with self.assertRaisesRegex(ValueError, "invalid_bundle_count"):
            self.call()

    def test_changed_card_unrehashed(self):
        self.change_bundle(lambda b: b["cards"][0].update(claim="alterado"), fix_card=False)
        with self.assertRaisesRegex(ValueError, "identity_mismatch"):
            self.call()

    def test_rehashed_fabricated_claim_rejected(self):
        self.change_bundle(lambda b: b["cards"][0].update(claim="fuente inventada"))
        with self.assertRaisesRegex(ValueError, "card_source_mismatch"):
            self.call()

    def test_rehashed_fabricated_source_rejected(self):
        self.change_bundle(lambda b: b["cards"][0].update(source_url="https://example.invalid/fixture"))
        with self.assertRaisesRegex(ValueError, "card_source_mismatch"):
            self.call()

    def test_forged_review_authorization_rejected(self):
        self.change_bundle(lambda b: b["cards"][0].update(execution_authorized=True))
        with self.assertRaisesRegex(ValueError, "unsafe_review_flags"):
            self.call()

    def test_rehashed_expiry_extension_rejected(self):
        self.change_bundle(lambda b: b["cards"][0].update(expires_after_utc_date="2099-01-01"))
        with self.assertRaisesRegex(ValueError, "invalid_expiration"):
            self.call()

    def test_duplicate_card_rejected(self):
        self.change_bundle(lambda b: b["cards"].append(b["cards"][0]))
        with self.assertRaisesRegex(ValueError, "incomplete_or_duplicate_bundle"):
            self.call()

    def test_duplicated_key_rejected(self):
        file = next(self.directory.glob("D31-*.json"))
        raw = file.read_bytes()
        file.write_bytes(b'{"schema_version":1,' + raw[1:])
        with self.assertRaises(ValueError):
            self.call()

    def test_oversized_file_rejected(self):
        file = next(self.directory.glob("D31-*.json"))
        file.write_bytes(b"x" * (MAX_FILE_BYTES + 1))
        with self.assertRaisesRegex(ValueError, "unsafe_bundle_file"):
            self.call()

    def test_symlink_bundle_rejected(self):
        file = next(self.directory.glob("D31-*.json"))
        with tempfile.TemporaryDirectory() as dest:
            target = Path(dest) / "external"
            target.write_bytes(file.read_bytes())
            file.unlink()
            file.symlink_to(target)
            with self.assertRaises(OSError):
                self.call()

    def test_symlink_directory_rejected(self):
        with tempfile.TemporaryDirectory() as dest:
            linked = Path(dest) / "linked"
            linked.symlink_to(self.directory, target_is_directory=True)
            with self.assertRaises(OSError):
                search(linked, "service worker", as_of=VALID_DATE)

    def test_dedicated_folder_rejects_unexpected_files(self):
        (self.directory / "fixture.txt").write_text("no leer")
        with self.assertRaisesRegex(ValueError, "unexpected_or_duplicate_bundle"):
            self.call()

    def test_read_only_no_mutation(self):
        before = {p.name: p.read_bytes() for p in self.directory.iterdir()}
        self.call()
        self.assertEqual(before, {p.name: p.read_bytes() for p in self.directory.iterdir()})

    def test_cli_valid_and_invalid(self):
        output = io.StringIO()
        with redirect_stdout(output):
            self.assertEqual(main([str(self.directory), "service worker", "--as-of", VALID_DATE.isoformat()]), 0)
        self.assertEqual(json.loads(output.getvalue())["match_count"], 1)
        output, error = io.StringIO(), io.StringIO()
        with redirect_stdout(output), redirect_stderr(error):
            self.assertEqual(main([str(self.directory), "token=synthetic-fixture"]), 2)
        self.assertEqual(output.getvalue(), "")
        self.assertNotIn("synthetic-fixture", error.getvalue())


if __name__ == "__main__":
    unittest.main()
