#!/usr/bin/env python3
"""Offline tests for REGI's persistent, review-only learning memory."""
from __future__ import annotations

import unittest

from regi_learning_memory import build_records, is_safe_evidence_url, merge_knowledge, validate_api_base


class LearningEvidenceTests(unittest.TestCase):
    def test_api_base_requires_clean_https_origin(self):
        self.assertEqual(validate_api_base("https://regi.example/"), "https://regi.example")
        for value in ("http://regi.example", "https://user:pass@regi.example",
                      "https://regi.example/path", "https://regi.example/?token=x",
                      "https://regi.example/#fragment", ""):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "owner_authenticated_https_configuration_required"):
                    validate_api_base(value)

    def setUp(self):
        self.sources = [
            {
                "title": "Official creator guidance",
                "url": "https://example.com/creator",
                "excerpt": "Original educational content helps viewers learn.",
                "checked_at_utc": "2026-12-21 10:00:00 UTC",
                "fetch_ok": True,
            },
            {
                "title": "Unavailable source",
                "url": "https://example.com/unavailable",
                "excerpt": "Do not persist this.",
                "checked_at_utc": "2026-12-21 10:00:00 UTC",
                "fetch_ok": False,
            },
            {
                "title": "Malformed HTTPS URL",
                "url": "https://example.com:invalid/unsafe",
                "excerpt": "Do not persist this either.",
                "checked_at_utc": "2026-12-21 10:00:00 UTC",
                "fetch_ok": True,
            },
        ]

    def test_evidence_url_validation_rejects_malformed_or_ambiguous_urls(self):
        self.assertTrue(is_safe_evidence_url("https://example.com/creator?lang=es"))
        self.assertTrue(is_safe_evidence_url("https://example.com:443/creator"))
        for value in (
            "http://example.com/creator",
            "https://user:pass@example.com/creator",
            "https://example.com:invalid/creator",
            "https://example.com:65536/creator",
            "https://example.com:8443/creator",
            "https://example.com/creator#fragment",
            " https://example.com/creator",
            "https://example.com/creator\x7fheader",
            "https:///missing-host",
            None,
        ):
            with self.subTest(value=value):
                self.assertFalse(is_safe_evidence_url(value))

    def test_only_successful_https_evidence_is_collected(self):
        records = build_records(self.sources, "2026-12-21T12:00:00Z")
        self.assertEqual(len(records), 1)
        self.assertEqual(records[0]["source"], "https://example.com/creator")

    def test_evidence_matches_existing_regi_knowledge_library_fields(self):
        record = build_records(self.sources, "2026-12-21T12:00:00Z")[0]
        for field in ("id", "title", "body", "category", "source", "tags", "createdAt", "updatedAt"):
            self.assertIn(field, record)
        self.assertIsInstance(record["id"], int)

    def test_evidence_is_pending_review_and_never_auto_applied(self):
        record = build_records(self.sources, "2026-12-21T12:00:00Z")[0]
        self.assertEqual(record["reviewStatus"], "pending_review")
        self.assertTrue(record["reviewRequired"])
        self.assertFalse(record["autoApplied"])

    def test_stable_fingerprint_deduplicates_repeated_evidence(self):
        first = build_records(self.sources, "2026-12-21T12:00:00Z")
        second = build_records(self.sources, "2026-12-22T12:00:00Z")
        self.assertEqual(first[0]["evidenceId"], second[0]["evidenceId"])

    def test_merge_preserves_existing_owner_knowledge_and_adds_evidence(self):
        existing = [{"id": 123, "title": "Owner note", "body": "Owner-authored note"}]
        incoming = build_records(self.sources, "2026-12-21T12:00:00Z")
        merged, added = merge_knowledge(existing, incoming)
        self.assertEqual(added, 1)
        self.assertEqual(merged[0]["id"], 123)
        self.assertEqual(len(merged), 2)

    def test_duplicate_merge_does_not_add_second_copy(self):
        incoming = build_records(self.sources, "2026-12-21T12:00:00Z")
        once, _ = merge_knowledge(None, incoming)
        twice, added = merge_knowledge(once, incoming)
        self.assertEqual(added, 0)
        self.assertEqual(len(twice), 1)

    def test_invalid_existing_memory_fails_closed(self):
        with self.assertRaisesRegex(ValueError, "existing_knowledge_items_invalid"):
            merge_knowledge({"items": []}, [], "2026-12-21T12:00:00Z")

    def test_learning_never_discards_old_records_at_capacity(self):
        existing = [{"id": i} for i in range(1000)]
        incoming = build_records(self.sources, "2026-12-21T12:00:00Z")
        with self.assertRaisesRegex(ValueError, "knowledge_capacity_review_required"):
            merge_knowledge(existing, incoming)


if __name__ == "__main__":
    unittest.main(verbosity=2)
