#!/usr/bin/env python3
"""Unit tests for the offline multilingual subtitle validator."""
import tempfile
import unittest
from pathlib import Path

from validate_aula_multilingual_subtitles import parse_srt, validate

VALID = """1
00:00:00,000 --> 00:00:02,000
Hello there.

2
00:00:02,000 --> 00:00:04,000
Goodbye.
"""


class SubtitleValidatorTests(unittest.TestCase):
    def test_parses_valid_cues(self):
        self.assertEqual(len(parse_srt(VALID)), 2)

    def test_rejects_bad_timestamp(self):
        with self.assertRaisesRegex(ValueError, "srt_timestamp_invalid"):
            parse_srt(VALID.replace("00:00:02,000", "not-a-time", 1))

    def test_rejects_overlapping_cues(self):
        overlapping = VALID.replace("00:00:02,000 --> 00:00:04,000", "00:00:01,000 --> 00:00:04,000")
        with self.assertRaisesRegex(ValueError, "srt_cues_overlap_or_out_of_order"):
            parse_srt(overlapping)

    def test_rejects_more_than_two_lines(self):
        three_lines = VALID.replace("Hello there.", "Line one.\nLine two.\nLine three.")
        with self.assertRaisesRegex(ValueError, "srt_text_line_count_invalid"):
            parse_srt(three_lines)

    def test_all_six_language_timelines_match(self):
        report = validate()
        self.assertEqual(report["source_cue_count"], 10)
        self.assertEqual(set(report["languages_checked"]), {"en", "pt-PT", "fr", "de", "it"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
