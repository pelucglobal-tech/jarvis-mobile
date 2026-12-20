#!/usr/bin/env python3
"""Regression tests for the Aula Digital 02/03 multilingual subtitle validator."""
from __future__ import annotations
import unittest
import validate_aula_pilots_02_03 as qa

class ValidatorTests(unittest.TestCase):
    def test_spanish_source_language_is_accepted(self) -> None:
        report = qa.validate()
        self.assertEqual(report["status"], "PASS")
        self.assertEqual(set(report["pilots"]), {"02", "03"})
        for pilot in report["pilots"].values():
            self.assertIn("ES", pilot["languages"])
            self.assertEqual(pilot["languages"]["ES"]["timeline_matches_es"], True)

    def test_all_target_languages_are_present(self) -> None:
        report = qa.validate()
        for pilot in report["pilots"].values():
            self.assertEqual(set(pilot["languages"]), set(qa.LANGUAGES))

if __name__ == "__main__":
    unittest.main(verbosity=2)
