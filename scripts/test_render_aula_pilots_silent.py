#!/usr/bin/env python3
"""Unit tests for the reusable silent pilot renderer."""
import tempfile
import unittest
from pathlib import Path
from render_aula_pilots_silent import read_srt

VALID = """1
00:00:00,000 --> 00:00:04,000
First cue.

2
00:00:04,000 --> 00:00:48,000
Second cue.
"""

class SilentRendererTests(unittest.TestCase):
    def test_reads_valid_srt(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.srt"; path.write_text(VALID,encoding="utf-8")
            self.assertEqual(len(read_srt(path)),2)

    def test_accepts_windows_line_endings(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.srt"; path.write_bytes(VALID.replace("\n","\r\n").encode("utf-8"))
            self.assertEqual(len(read_srt(path)),2)

    def test_rejects_overlapping_cues(self):
        bad=VALID.replace("00:00:04,000 --> 00:00:48,000","00:00:03,000 --> 00:00:48,000")
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.srt"; path.write_text(bad,encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"invalid or overlapping cue"):
                read_srt(path)

    def test_rejects_wrong_duration_or_cue_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.srt"; path.write_text(VALID,encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"expected ten cues"):
                read_srt(path)

if __name__=="__main__":
    unittest.main(verbosity=2)
