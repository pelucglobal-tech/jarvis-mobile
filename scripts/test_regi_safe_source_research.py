#!/usr/bin/env python3
"""Offline safety tests for REGI's public-source research monitor."""
from __future__ import annotations

import unittest
from urllib.parse import urlparse
from urllib.request import Request

from regi_safe_source_research import (
    SOURCES,
    SameHostHTTPSRedirectHandler,
    extract_excerpt,
)


class RedirectSafetyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.handler = SameHostHTTPSRedirectHandler()
        self.request = Request("https://example.com/source")

    def redirect(self, target: str):
        return self.handler.redirect_request(
            self.request, None, 302, "Found", {}, target
        )

    def test_allows_same_host_https_redirect(self) -> None:
        result = self.redirect("https://example.com/updated")
        self.assertIsInstance(result, Request)

    def test_blocks_cross_host_redirect(self) -> None:
        self.assertIsNone(self.redirect("https://other.example/"))

    def test_blocks_https_downgrade(self) -> None:
        self.assertIsNone(self.redirect("http://example.com/"))

    def test_blocks_redirect_with_credentials(self) -> None:
        self.assertIsNone(self.redirect("https://user:pass@example.com/"))

    def test_blocks_invalid_port(self) -> None:
        self.assertIsNone(self.redirect("https://example.com:invalid/"))

    def test_blocks_nonstandard_port(self) -> None:
        self.assertIsNone(self.redirect("https://example.com:8443/"))


class SourceCatalogSafetyTests(unittest.TestCase):
    def test_all_sources_use_https(self) -> None:
        for title, url in SOURCES:
            with self.subTest(source=title):
                parsed = urlparse(url)
                self.assertEqual(parsed.scheme, "https")
                self.assertTrue(parsed.hostname)
                self.assertIsNone(parsed.username)
                self.assertIsNone(parsed.password)
                self.assertIn(parsed.port, (None, 443))

    def test_source_urls_are_unique(self) -> None:
        urls = [url for _, url in SOURCES]
        self.assertEqual(len(urls), len(set(urls)))

    def test_catalog_is_bounded(self) -> None:
        self.assertGreater(len(SOURCES), 0)
        self.assertLessEqual(len(SOURCES), 20)


class EvidenceClassificationTests(unittest.TestCase):
    def test_relevant_public_text_is_distinguished(self) -> None:
        from regi_safe_source_research import classify_evidence
        self.assertEqual(
            classify_evidence(True, "Spanish contributors in Spain may be eligible"),
            "relevant_public_text_found",
        )

    def test_successful_page_without_relevant_terms_is_not_evidence(self) -> None:
        from regi_safe_source_research import classify_evidence
        self.assertEqual(
            classify_evidence(True, "Welcome to our corporate homepage"),
            "page_loaded_no_matching_terms",
        )

    def test_failed_fetch_is_not_evidence(self) -> None:
        from regi_safe_source_research import classify_evidence
        self.assertEqual(classify_evidence(False, "Spain remote project"), "fetch_failed")


class PublicTextExtractionTests(unittest.TestCase):
    def test_ignores_hidden_page_sections(self) -> None:
        html = (
            b"<html><nav>Hidden Spain</nav><body>"
            b"Spanish contributors in Spain may be eligible for remote projects."
            b"<script>Hidden API key and secret</script>"
            b"<footer>Hidden payment information</footer>"
            b"</body></html>"
        )
        excerpt = extract_excerpt(html)
        self.assertIn("Spanish", excerpt)
        self.assertNotIn("Hidden API key", excerpt)
        self.assertNotIn("Hidden payment information", excerpt)

    def test_excerpt_is_bounded(self) -> None:
        html = ("<p>Spanish remote project eligibility payment. </p>" * 500).encode()
        self.assertLessEqual(len(extract_excerpt(html)), 650)

    def test_plain_text_fallback_is_bounded(self) -> None:
        html = ("<p>Ordinary public information. </p>" * 500).encode()
        self.assertLessEqual(len(extract_excerpt(html)), 450)


if __name__ == "__main__":
    unittest.main(verbosity=2)
