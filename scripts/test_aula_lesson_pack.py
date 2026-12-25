#!/usr/bin/env python3
"""Structural and subtitle-to-narration checks for the AULA-025 lesson pack."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "products/aula-digital/lecciones/AULA-025-PEDIR-MEJOR-VERIFICAR.md"
SRT = ROOT / "products/aula-digital/lecciones/AULA-025-PEDIR-MEJOR-VERIFICAR.srt"


def normalize_caption(value):
    return re.sub(r"\s+", " ", value).strip()


def timestamp_ms(hours, minutes, seconds, milliseconds):
    return (((int(hours) * 60) + int(minutes)) * 60 + int(seconds)) * 1000 + int(milliseconds)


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
        self.assertEqual(len(re.findall(r"^### 0[0-5]:", text, re.M)), 31)
        self.assertIn("help.openai.com/es-es/articles/8313428-does-chatgpt-tell-the-truth", text)
        self.assertIn("NIST.AI.600-1.pdf", text)

    def test_subtitles_match_every_narration_block_and_timestamp(self):
        lesson_text = LESSON.read_text(encoding="utf-8")
        script = lesson_text.split("# Guion principal", 1)[1].split("## Tres clips derivados", 1)[0]
        narration = re.findall(
            r"^### (\d{2}):(\d{2})–(\d{2}):(\d{2}) · [^\n]+\n+(.*?)(?=\n\n### |\Z)",
            script,
            re.M | re.S,
        )
        self.assertEqual(len(narration), 31, "Expected 31 timed narration blocks")

        subtitle_text = SRT.read_text(encoding="utf-8").strip()
        blocks = re.split(r"\n\s*\n", subtitle_text)
        self.assertEqual(len(blocks), len(narration))
        previous_end = -1

        for expected, (block, narration_block) in enumerate(zip(blocks, narration), 1):
            lines = block.splitlines()
            self.assertEqual(lines[0], str(expected))
            match = re.fullmatch(
                r"(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> "
                r"(\d{2}):(\d{2}):(\d{2}),(\d{3})",
                lines[1],
            )
            self.assertIsNotNone(match, f"Invalid SRT timestamp in cue {expected}")
            values = list(map(int, match.groups()))
            start = timestamp_ms(*values[:4])
            end = timestamp_ms(*values[4:])
            self.assertGreaterEqual(start, previous_end)
            self.assertGreater(end, start)
            previous_end = end

            start_min, start_sec, end_min, end_sec, spoken_text = narration_block
            expected_start = (int(start_min) * 60 + int(start_sec)) * 1000
            expected_end = (int(end_min) * 60 + int(end_sec)) * 1000
            self.assertEqual(start, expected_start, f"Cue {expected} start differs from narration")
            self.assertEqual(end, expected_end, f"Cue {expected} end differs from narration")
            caption = normalize_caption(" ".join(lines[2:]))
            self.assertEqual(
                caption,
                normalize_caption(spoken_text),
                f"Cue {expected} subtitle text differs from the narration",
            )

        self.assertEqual(previous_end, 5 * 60 * 1000 + 10 * 1000)
        self.assertIn("¿Has pedido algo a una IA", blocks[0])

    def test_clips_have_complete_editorial_scaffolding(self):
        text = LESSON.read_text(encoding="utf-8")
        clips = text.split("## Tres clips derivados", 1)[1].split("## Ejercicio práctico", 1)[0]
        for clip_number in (1, 2, 3):
            section = re.search(
                rf"### Clip {clip_number} · .*?(?=\n### Clip {clip_number + 1} · |\\Z)",
                clips,
                re.S,
            )
            self.assertIsNotNone(section, f"Missing clip {clip_number}")
            for field in ("**Duración objetivo:**", "**Gancho:**", "**Texto:**", "**Pantalla:**", "**CTA:**"):
                self.assertIn(field, section.group(0), f"Clip {clip_number} missing {field}")

    def test_learning_framework_and_owner_safety_are_explicit(self):
        text = LESSON.read_text(encoding="utf-8")
        for concept in ("contexto", "tarea", "formato", "límites", "verificación", "privacidad"):
            self.assertIn(concept, text.lower())
        for safeguard in (
            "No introduzcas contraseñas",
            "La decisión final sigue siendo tuya",
            "No publicada, no vendida, sin gasto",
            "Autorización de publicación:** false",
            "Revisión del propietario:** obligatoria",
        ):
            self.assertIn(safeguard, text)
        self.assertRegex(text, r"https://help\\.openai\\.com/")
        self.assertRegex(text, r"https://nvlpubs\\.nist\\.gov/")


if __name__ == "__main__":
    unittest.main(verbosity=2)
