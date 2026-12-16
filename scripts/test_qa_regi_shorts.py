import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import subprocess

from qa_regi_shorts import safe_output_file, validate_srt, audio_peak_db


class ShortsQATests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.output = self.root / "batch"
        self.output.mkdir()

    def tearDown(self):
        self.temp.cleanup()

    def test_accepts_safe_manifest_filename(self):
        target = safe_output_file(self.output, "AULA-001.mp4")
        self.assertEqual(target, self.output.resolve() / "AULA-001.mp4")

    def test_rejects_path_traversal(self):
        with self.assertRaises(ValueError):
            safe_output_file(self.output, "../outside.mp4")

    def test_rejects_absolute_filename(self):
        with self.assertRaises(ValueError):
            safe_output_file(self.output, str(self.root / "outside.mp4"))

    def test_accepts_valid_srt(self):
        srt = self.output / "valid.srt"
        srt.write_text(
            "1\n00:00:00,000 --> 00:00:02,000\nPrimera frase.\n\n"
            "2\n00:00:02,000 --> 00:00:04,000\nSegunda frase.\n",
            encoding="utf-8"
        )
        validate_srt(srt, 4.0)

    def test_rejects_empty_srt(self):
        srt = self.output / "empty.srt"
        srt.write_text("  \n", encoding="utf-8")
        with self.assertRaises(ValueError):
            validate_srt(srt, 4.0)

    def test_rejects_overlapping_srt_cues(self):
        srt = self.output / "overlap.srt"
        srt.write_text(
            "1\n00:00:00,000 --> 00:00:02,500\nPrimera frase.\n\n"
            "2\n00:00:02,000 --> 00:00:04,000\nSegunda frase.\n",
            encoding="utf-8"
        )
        with self.assertRaises(ValueError):
            validate_srt(srt, 4.0)

    def test_rejects_srt_past_video_duration(self):
        srt = self.output / "late.srt"
        srt.write_text(
            "1\n00:00:00,000 --> 00:00:05,000\nFrase tardía.\n",
            encoding="utf-8"
        )
        with self.assertRaises(ValueError):
            validate_srt(srt, 4.0)

    def test_measures_audio_peak(self):
        completed = subprocess.CompletedProcess(
            args=["ffmpeg"], returncode=0, stdout="", stderr="Peak level dB: -7.25\n"
        )
        with patch("qa_regi_shorts.subprocess.run", return_value=completed):
            self.assertAlmostEqual(audio_peak_db(Path("sample.mp4")), -7.25)

    def test_rejects_silent_audio_peak(self):
        completed = subprocess.CompletedProcess(
            args=["ffmpeg"], returncode=0, stdout="", stderr="Peak level dB: -inf\n"
        )
        with patch("qa_regi_shorts.subprocess.run", return_value=completed):
            with self.assertRaises(ValueError):
                audio_peak_db(Path("silent.mp4"))


    def test_accepts_crlf_srt_and_utf8_bom(self):
        srt = self.output / "windows.srt"
        srt.write_text(
            "\ufeff1\r\n00:00:00,000 --> 00:00:02,000\r\nPrimera frase.\r\n\r\n"
            "2\r\n00:00:02,000 --> 00:00:04,000\r\nSegunda frase.\r\n",
            encoding="utf-8"
        )
        validate_srt(srt, 4.0)

    def test_rejects_out_of_range_timestamp_components(self):
        srt = self.output / "bad-clock.srt"
        srt.write_text(
            "1\n00:61:00,000 --> 00:62:00,000\nReloj inválido.\n",
            encoding="utf-8"
        )
        with self.assertRaises(ValueError):
            validate_srt(srt, 4000.0)

    def test_rejects_non_sequential_cue_numbers(self):
        srt = self.output / "bad-index.srt"
        srt.write_text(
            "1\n00:00:00,000 --> 00:00:01,000\nPrimera.\n\n"
            "3\n00:00:01,000 --> 00:00:02,000\nTercera.\n",
            encoding="utf-8"
        )
        with self.assertRaises(ValueError):
            validate_srt(srt, 2.0)

    def test_rejects_malformed_timestamp_precision(self):
        srt = self.output / "bad-precision.srt"
        srt.write_text(
            "1\n00:00:00,00 --> 00:00:01,000\nPrecisión inválida.\n",
            encoding="utf-8"
        )
        with self.assertRaises(ValueError):
            validate_srt(srt, 2.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
