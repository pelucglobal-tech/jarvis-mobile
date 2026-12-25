#!/usr/bin/env python3
"""AULA-026 structural and subtitle alignment checks."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / "products/aula-digital/lecciones/AULA-026-DELEGA-IA-SEGURA.md"
SRT = ROOT / "products/aula-digital/lecciones/AULA-026-DELEGA-IA-SEGURA.srt"


def normalize(value):
    return re.sub(r"\s+", " ", value).strip()


class Aula026Tests(unittest.TestCase):
    def test_metadata_sources_and_editorial_safeguards(self):
        text = LESSON.read_text(encoding="utf-8")
        self.assertIn("narration_word_count: 678", text)
        self.assertIn("narration_target_words_per_minute: 131", text)
        for item in ("id: AULA-026", "publishing_authorized: false", "sales_enabled: false",
                     "spending_eur: 0", "owner_review_required: true",
                     "administracionelectronica.gob.es", "aepd.es/guias/decalogo-usuarios-asistentes-agentes-ia.pdf",
                     "## Tres clips derivados", "## Ejercicio práctico", "## Solución orientativa", "## Glosario"):
            self.assertIn(item, text)
        for claim in ("qué puede ver", "qué puede recordar", "qué puede hacer",
                      "dónde envía", "instrucciones ocultas", "confirmación", "detener"):
            self.assertIn(claim, text.lower())
        self.assertIn("no sustituyen controles técnicos", text.lower())

    def test_all_31_subtitles_match_narration_exactly(self):
        text = LESSON.read_text(encoding="utf-8")
        script = text.split("## Guion principal", 1)[1].split("## Tres clips derivados", 1)[0]
        narration = re.findall(r"^### (\d{2}):(\d{2})–(\d{2}):(\d{2}) · [^\n]+\n+(.*?)(?=\n\n### |\Z)", script, re.M | re.S)
        self.assertEqual(len(narration), 31)
        blocks = re.split(r"\n\s*\n", SRT.read_text(encoding="utf-8").strip())
        self.assertEqual(len(blocks), 31)
        previous_end = -1
        for index, (block, expected) in enumerate(zip(blocks, narration), 1):
            lines = block.splitlines()
            self.assertEqual(lines[0], str(index))
            match = re.fullmatch(r"(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> (\d{2}):(\d{2}):(\d{2}),(\d{3})", lines[1])
            self.assertIsNotNone(match)
            values = list(map(int, match.groups()))
            start = (((values[0]*60)+values[1])*60+values[2])*1000+values[3]
            end = (((values[4]*60)+values[5])*60+values[6])*1000+values[7]
            self.assertGreaterEqual(start, previous_end)
            self.assertGreater(end, start)
            previous_end = end
            sm, ss, em, es, spoken = expected
            self.assertEqual(start, (int(sm)*60+int(ss))*1000)
            self.assertEqual(end, (int(em)*60+int(es))*1000)
            self.assertEqual(normalize(" ".join(lines[2:])), normalize(spoken))
        self.assertEqual(previous_end, 310000)

    def test_three_clips_have_complete_scaffolding(self):
        text = LESSON.read_text(encoding="utf-8")
        clips = text.split("## Tres clips derivados", 1)[1].split("## Ejercicio práctico", 1)[0]
        for number in (1, 2, 3):
            match = re.search(rf"### Clip {number} · .*?(?=\n### Clip {number+1} · |\Z)", clips, re.S)
            self.assertIsNotNone(match)
            for field in ("**Duración objetivo:**", "**Gancho:**", "**Texto:**", "**Pantalla:**", "**CTA:**"):
                self.assertIn(field, match.group(0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
