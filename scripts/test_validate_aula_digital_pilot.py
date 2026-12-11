#!/usr/bin/env python3
"""Offline unit tests for the Aula Digital pilot validator."""
from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import validate_aula_digital_pilot as qa  # noqa: E402


class SrtParserTests(unittest.TestCase):
    def write_srt(self, text: str) -> Path:
        handle = tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".srt", delete=False)
        self.addCleanup(Path(handle.name).unlink, missing_ok=True)
        handle.write(text)
        handle.close()
        return Path(handle.name)

    def test_real_pilot_srt_has_ten_ordered_cues_and_ends_at_48_seconds(self) -> None:
        cues = qa.parse_srt(qa.SRT)
        self.assertEqual(len(cues), 10)
        self.assertEqual(cues[-1][1], 48_000)
        self.assertTrue(all(end > start for start, end, _ in cues))

    def test_rejects_non_sequential_cue_numbers(self) -> None:
        path = self.write_srt("2\n00:00:00,000 --> 00:00:01,000\nTexto\n")
        with self.assertRaisesRegex(ValueError, "Expected cue 1"):
            qa.parse_srt(path)

    def test_rejects_overlapping_cues(self) -> None:
        path = self.write_srt(
            "1\n00:00:00,000 --> 00:00:03,000\nUno\n\n"
            "2\n00:00:02,000 --> 00:00:48,000\nDos\n"
        )
        with self.assertRaisesRegex(ValueError, "overlaps"):
            qa.parse_srt(path)

    def test_rejects_wrong_final_duration(self) -> None:
        path = self.write_srt("1\n00:00:00,000 --> 00:00:01,000\nTexto\n")
        with self.assertRaisesRegex(ValueError, "48,000"):
            qa.parse_srt(path)


class PilotSynchronizationTests(unittest.TestCase):
    def test_preview_cues_match_srt_text_time_and_scene(self) -> None:
        srt_cues = qa.parse_srt(qa.SRT)
        source = qa.HTML.read_text(encoding="utf-8")
        preview_cues = qa.parse_preview_cues(source)
        expected = [
            (start // 1000, 0 if start < 12_000 else 1 if start < 30_000 else 2, caption)
            for start, _, caption in srt_cues
        ]
        self.assertEqual(len(preview_cues), 10)
        self.assertEqual(preview_cues, expected)

    def test_rejects_a_preview_with_a_missing_cue(self) -> None:
        source = qa.HTML.read_text(encoding="utf-8")
        cues = qa.parse_preview_cues(source)
        self.assertEqual(len(cues[:-1]), 9)
        self.assertNotEqual(len(cues[:-1]), len(qa.parse_srt(qa.SRT)))


if __name__ == "__main__":
    unittest.main(verbosity=2)
