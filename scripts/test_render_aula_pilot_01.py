import unittest
from pathlib import Path
from render_aula_pilot_01 import parse_srt, SRT

class AulaPilotRenderTests(unittest.TestCase):
    def test_source_has_ten_non_overlapping_cues_over_48_seconds(self):
        cues = parse_srt(SRT)
        self.assertEqual(len(cues), 10)
        self.assertEqual(cues[0]["start"], 0)
        self.assertEqual(cues[-1]["end"], 48)
        self.assertTrue(all(c["end"] <= cues[i+1]["start"] for i,c in enumerate(cues[:-1])))

    def test_source_covers_privacy_and_verification(self):
        text = " ".join(c["text"].lower() for c in parse_srt(SRT))
        self.assertIn("protege tus datos", text)
        self.assertIn("comprueba la información", text)
        self.assertIn("tu criterio", text)

if __name__ == "__main__":
    unittest.main()
