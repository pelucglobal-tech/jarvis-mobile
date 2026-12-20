#!/usr/bin/env python3
"""Unit tests for the reusable silent pilot renderer."""
import tempfile
import unittest
from pathlib import Path
from render_aula_pilots_silent import read_srt

VALID = """1
00:00:00,000 --> 00:00:04,000
Cue one.

2
00:00:04,000 --> 00:00:09,000
Cue two.

3
00:00:09,000 --> 00:00:14,000
Cue three.

4
00:00:14,000 --> 00:00:19,000
Cue four.

5
00:00:19,000 --> 00:00:24,000
Cue five.

6
00:00:24,000 --> 00:00:29,000
Cue six.

7
00:00:29,000 --> 00:00:34,000
Cue seven.

8
00:00:34,000 --> 00:00:39,000
Cue eight.

9
00:00:39,000 --> 00:00:44,000
Cue nine.

10
00:00:44,000 --> 00:00:48,000
Cue ten.
"""

class SilentRendererTests(unittest.TestCase):
    def test_reads_valid_srt(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.srt"; path.write_text(VALID,encoding="utf-8")
            self.assertEqual(len(read_srt(path)),10)

    def test_accepts_windows_line_endings(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.srt"; path.write_bytes(VALID.replace("\n","\r\n").encode("utf-8"))
            self.assertEqual(len(read_srt(path)),10)

    def test_rejects_overlapping_cues(self):
        bad=VALID.replace("00:00:04,000 --> 00:00:09,000","00:00:03,000 --> 00:00:09,000")
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.srt"; path.write_text(bad,encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"invalid or overlapping cue"):
                read_srt(path)

    def test_rejects_wrong_duration_or_cue_count(self):
        bad=VALID.replace("00:00:44,000 --> 00:00:48,000","00:00:44,000 --> 00:00:47,000")
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"test.srt"; path.write_text(bad,encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"expected ten cues"):
                read_srt(path)

if __name__=="__main__":
    unittest.main(verbosity=2)
