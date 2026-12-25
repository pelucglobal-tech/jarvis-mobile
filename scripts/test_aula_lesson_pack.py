#!/usr/bin/env python3
"""Structural safety checks for the AULA-025 supervised lesson pack."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "products/aula-digital/lecciones/AULA-025-PEDIR-MEJOR-VERIFICAR.md"
SRT = ROOT / "products/aula-digital/lecciones/AULA-025-PEDIR-MEJOR-VERIFICAR.srt"

class AulaLessonPackTests(unittest.TestCase):
    def test_lesson_contains_required_learning_and_review_sections(self):
        text = LESSON.read_text(encoding="utf-8")
        for heading in (
            "# Guion principal", "## Tres clips derivados", "## Ejercicio práctico",
            "## Solución orientativa", "## Glosario", "## Fuentes y control de afirmaciones",
            "## Revisión editorial pendiente",
        ):
            self.assertIn(heading, text)
        self.assertIn("publishing_authorized: false", text)
        self.assertIn("sales_enabled: false", text)
        self.assertIn("spending_eur: 0", text)
        self.assertIn("owner_review_required: true", text)
        self.assertIn("narration_word_count: 663", text)
        self.assertGreaterEqual(len(re.findall(r"^### 0[0-5]:", text, re.M)), 30)
        self.assertIn("help.openai.com/es-es/articles/8313428-does-chatgpt-tell-the-truth", text)
        self.assertIn("NIST.AI.600-1.pdf", text)

    def test_subtitles_have_ordered_cues_and_five_minute_duration(self):
        text = SRT.read_text(encoding="utf-8").strip()
        blocks = re.split(r"\n\s*\n", text)
        self.assertGreaterEqual(len(blocks), 30)
        previous_end = -1
        for expected, block in enumerate(blocks, 1):
            lines = block.splitlines()
            self.assertEqual(lines[0], str(expected))
            match = re.fullmatch(r"(\d\d):(\d\d):(\d\d),(\d{3}) --> (\d\d):(\d\d):(\d\d),(\d{3})", lines[1])
            self.assertIsNotNone(match)
            values = list(map(int, match.groups()))
            start = ((values[0]*60+values[1])*60+values[2])*1000+values[3]
            end = ((values[4]*60+values[5])*60+values[6])*1000+values[7]
            self.assertGreaterEqual(start, previous_end)
            self.assertGreater(end, start)
            previous_end = end
        self.assertEqual(previous_end, 5*60*1000 + 10*1000)
        self.assertEqual(len(blocks), 31)
        self.assertIn("¿Has pedido algo a una IA", blocks[0])

if __name__ == "__main__":
    unittest.main(verbosity=2)
