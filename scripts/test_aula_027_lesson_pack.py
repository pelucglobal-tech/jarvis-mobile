#!/usr/bin/env python3
"""AULA-027 content and readable subtitle alignment tests."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "products/aula-digital/lecciones/AULA-027-PROTEGE-DATOS-IA.md"
SRT = ROOT / "products/aula-digital/lecciones/AULA-027-PROTEGE-DATOS-IA.srt"


class Aula027Tests(unittest.TestCase):
    def test_metadata_sources_and_safety(self):
        text = LESSON.read_text(encoding="utf-8")
        for item in (
            "id: AULA-027", "publishing_authorized: false", "sales_enabled: false",
            "spending_eur: 0", "owner_review_required: true", "editorial_approved: false",
            "aepd.es/infografias/recomendaciones-ia-info.pdf",
            "aepd.es/guias/decalogo-usuarios-asistentes-agentes-ia.pdf",
            "## Tres clips derivados", "## Ejercicio práctico", "## Solución orientativa", "## Glosario",
        ):
            self.assertIn(item, text)
        self.assertIn("anonimizar", text.lower())
        self.assertIn("seudonimizar", text.lower())
        self.assertIn("datos ficticios", text.lower())

    def test_narration_word_count_and_target_pace_match_metadata(self):
        text = LESSON.read_text(encoding="utf-8")
        word_count = int(re.search(r"^narration_word_count: (\\d+)$", text, re.M).group(1))
        target_wpm = int(re.search(r"^narration_target_words_per_minute: (\\d+)$", text, re.M).group(1))
        duration = re.search(r'^target_duration: "([0-9]{2}):([0-9]{2})"        text = LESSON.read_text(encoding="utf-8")
        script = text.split("## Guion principal", 1)[1].split("## Tres clips derivados", 1)[0]
        narration = re.findall(
            r"^### (\d{2}):(\d{2})–(\d{2}):(\d{2}) · Bloque \d+\n+(.+?)(?=\n\n### |\Z)",
            script, re.M | re.S,
        )
        self.assertEqual(len(narration), 31)
        blocks = re.split(r"\n\s*\n", SRT.read_text(encoding="utf-8").strip())
        self.assertEqual(len(blocks), 62)
        actual_lines = []
        previous_end = 0
        for index, block in enumerate(blocks, 1):
            lines = block.splitlines()
            self.assertEqual(lines[0], str(index))
            match = re.fullmatch(
                r"(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> (\d{2}):(\d{2}):(\d{2}),(\d{3})",
                lines[1],
            )
            self.assertIsNotNone(match)
            values = list(map(int, match.groups()))
            start = (((values[0]*60)+values[1])*60+values[2])*1000+values[3]
            end = (((values[4]*60)+values[5])*60+values[6])*1000+values[7]
            self.assertEqual(start, previous_end)
            self.assertEqual(end-start, 5000)
            caption_lines = lines[2:]
            self.assertLessEqual(len(caption_lines), 2)
            self.assertTrue(caption_lines)
            for caption_line in caption_lines:
                self.assertLessEqual(len(caption_line), 42)
            actual_lines.extend(caption_lines)
            previous_end = end
        expected = " ".join(" ".join(item[4].split()) for item in narration)
        actual = " ".join(" ".join(actual_lines).split())
        self.assertEqual(actual, expected)
        self.assertEqual(previous_end, 310000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
, text, re.M)
        self.assertIsNotNone(duration)
        seconds = int(duration.group(1)) * 60 + int(duration.group(2))
        script = text.split("## Guion principal", 1)[1].split("## Tres clips derivados", 1)[0]
        narration = re.findall(
            r"^### (\\d{2}):(\\d{2})–(\\d{2}):(\\d{2}) · Bloque \\d+\\n+(.+?)(?=\\n\\n### |\\Z)",
            script, re.M | re.S,
        )
        actual_words = sum(len(item[4].split()) for item in narration)
        self.assertEqual(actual_words, word_count)
        actual_wpm = actual_words * 60 / seconds
        self.assertAlmostEqual(actual_wpm, target_wpm, delta=1.0)

    def test_62_readable_subtitles_match_every_narration_word(self):
        text = LESSON.read_text(encoding="utf-8")
        script = text.split("## Guion principal", 1)[1].split("## Tres clips derivados", 1)[0]
        narration = re.findall(
            r"^### (\d{2}):(\d{2})–(\d{2}):(\d{2}) · Bloque \d+\n+(.+?)(?=\n\n### |\Z)",
            script, re.M | re.S,
        )
        self.assertEqual(len(narration), 31)
        blocks = re.split(r"\n\s*\n", SRT.read_text(encoding="utf-8").strip())
        self.assertEqual(len(blocks), 62)
        actual_lines = []
        previous_end = 0
        for index, block in enumerate(blocks, 1):
            lines = block.splitlines()
            self.assertEqual(lines[0], str(index))
            match = re.fullmatch(
                r"(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> (\d{2}):(\d{2}):(\d{2}),(\d{3})",
                lines[1],
            )
            self.assertIsNotNone(match)
            values = list(map(int, match.groups()))
            start = (((values[0]*60)+values[1])*60+values[2])*1000+values[3]
            end = (((values[4]*60)+values[5])*60+values[6])*1000+values[7]
            self.assertEqual(start, previous_end)
            self.assertEqual(end-start, 5000)
            caption_lines = lines[2:]
            self.assertLessEqual(len(caption_lines), 2)
            self.assertTrue(caption_lines)
            for caption_line in caption_lines:
                self.assertLessEqual(len(caption_line), 42)
            actual_lines.extend(caption_lines)
            previous_end = end
        expected = " ".join(" ".join(item[4].split()) for item in narration)
        actual = " ".join(" ".join(actual_lines).split())
        self.assertEqual(actual, expected)
        self.assertEqual(previous_end, 310000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
