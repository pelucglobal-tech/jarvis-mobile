#!/usr/bin/env python3
"""Offline safety tests for REGI's public-source research monitor."""
from __future__ import annotations

import unittest
from urllib.request import Request

from regi_safe_source_research import SameHostHTTPSRedirectHandler, extract_excerpt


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


if __name__ == "__main__":
    unittest.main(verbosity=2)
