"""Structural/readability fixtures and real repository read-only acceptance."""
import json
import os
import unittest
from pathlib import Path

from regi022_lesson_review import (
    Cue, LESSONS, LESSON_DURATION, build_report, format_srt, inspect_lesson,
    match_narration, normalize, parse_lesson, parse_srt, readability,
    reflow_cue,
)

ROOT = Path(os.environ.get("REGI022_REPO_ROOT", Path(__file__).resolve().parents[1]))


def srt(line, start="00:00:00,000", end="00:00:05,000"):
    return f"1\n{start} --> {end}\n{line}\n"


class SrtFixtures(unittest.TestCase):
    def test_roundtrip(self):
        src = srt("Hola, persona.\nPrueba una tarea.")
        self.assertEqual(parse_srt(format_srt(parse_srt(src))), parse_srt(src))

    def test_invalid_seconds_and_minutes(self):
        for start in ("00:00:60,000", "00:60:00,000"):
            with self.subTest(start=start), self.assertRaises(ValueError):
                parse_srt(srt("Hola", start, "01:01:00,000"))

    def test_non_numeric_index_and_markup(self):
        for src in (srt("Hola").replace("1\n", "x\n", 1), srt("<a>Hola</a>")):
            with self.subTest(src=src), self.assertRaises(ValueError):
                parse_srt(src)

    def test_overlap_and_bad_duration(self):
        src = srt("Hola") + "\n2\n00:00:04,000 --> 00:00:05,000\nOtro\n"
        for value in (src, srt("Hola", end="00:00:00,000")):
            with self.subTest(value=value), self.assertRaises(ValueError):
                parse_srt(value)

    def test_readability_detects_line_width_count_and_duration(self):
        c = Cue(0, 10000, ("A" * 43, "B", "C"))
        self.assertEqual(set(readability(c)), {"too_many_lines", "line_too_long", "display_duration"})

    def test_readability_detects_cps(self):
        self.assertIn("reading_speed", readability(Cue(0, 1000, ("x" * 18,))))

    def test_compliant_cue_is_preserved(self):
        cue = Cue(0, 5000, ("Una frase clara.",))
        self.assertEqual(reflow_cue(cue), [cue])

    def test_reflow_preserves_words_and_window(self):
        c = Cue(2000, 12000, ("Primero revisa la información y después practica con ejemplos. Comprueba el resultado antes de publicarlo y conserva una copia.",))
        proposed = reflow_cue(c)
        self.assertIsNotNone(proposed)
        self.assertGreater(len(proposed), 1)
        self.assertEqual(proposed[0].start, c.start)
        self.assertEqual(proposed[-1].end, c.end)
        self.assertEqual(normalize(" ".join(x.text for x in proposed)), c.text)
        self.assertTrue(all(not readability(x) for x in proposed))
        self.assertEqual(parse_srt(format_srt(proposed)), proposed)

    def test_reflow_refuses_overdense_or_unbreakable(self):
        impossible = Cue(0, 10000, ("esto " * 40,))
        self.assertIsNone(reflow_cue(impossible))
        self.assertIsNone(reflow_cue(Cue(0, 5000, ("x" * 43,))))

    def test_alignment_refuses_gap_mutation_and_cross_block(self):
        blocks = [Cue(0, 10000, ("Hola persona",)), Cue(10000, 20000, ("Fin",))]
        good = [Cue(0, 4000, ("Hola",)), Cue(4000, 10000, ("persona",)), Cue(10000, 20000, ("Fin",))]
        self.assertTrue(match_narration(blocks, good))
        for bad in ([Cue(0, 3900, ("Hola",)), *good[1:]], [Cue(0, 4000, ("Oye",)), *good[1:]],
                    [Cue(0, 11000, ("Hola persona",)), Cue(11000, 20000, ("Fin",))]):
            self.assertFalse(match_narration(blocks, bad))

    def test_bounded_input(self):
        with self.assertRaises(ValueError):
            parse_srt("x" * 512001)


class ActualPublicMaterialTests(unittest.TestCase):
    def test_three_actual_repository_lessons_audited(self):
        r = build_report(ROOT)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["lessons_checked"], 3)
        self.assertEqual({x["lesson"] for x in r["lessons"]}, set(LESSONS))
        self.assertTrue(all(x["narration_text_and_timeline_match"] for x in r["lessons"]))
        self.assertTrue(all(x["source_https_reference_count"] > 0 for x in r["lessons"]))
        self.assertFalse(r["source_claims_verified"])
        self.assertFalse(r["publication_authorized"])
        self.assertFalse(r["sales_enabled"])
        self.assertEqual(r["spending_eur"], 0)

    def test_actual_proposals_keep_narration_and_total_duration(self):
        for lesson_id in LESSONS:
            rec, proposal = inspect_lesson(ROOT, lesson_id)
            self.assertFalse(rec["editorial_approved"])
            self.assertFalse(rec["rights_verified"])
            self.assertFalse(rec["human_audio_sync_verified"])
            if proposal is not None:
                self.assertEqual(proposal[0].start, 0)
                self.assertEqual(proposal[-1].end, LESSON_DURATION)
                self.assertTrue(all(not readability(c) for c in proposal))
                self.assertEqual(parse_srt(format_srt(proposal)), proposal)
            else:
                self.assertTrue(rec["unfit_original_cues"] or not rec["narration_text_and_timeline_match"])

    def test_actual_metadata_gate_rejects_mutation(self):
        lesson = ROOT / "products/aula-digital/lecciones/AULA-027-PROTEGE-DATOS-IA.md"
        text = lesson.read_text(encoding="utf-8")
        for field in ("publishing_authorized", "sales_enabled", "editorial_approved", "commercially_validated"):
            with self.subTest(field=field), self.assertRaises(ValueError):
                parse_lesson(text.replace(field + ": false", field + ": true", 1))
        with self.assertRaises(ValueError):
            parse_lesson(text.replace("owner_review_required: true", "owner_review_required: false", 1))

    def test_corrected_aula025_draft_preserves_guards_and_readability(self):
        draft = (ROOT / "governance/REGI_022_AULA025_PROPUESTA.md").read_text(encoding="utf-8")
        captions = parse_srt((ROOT / "governance/REGI_022_AULA025_PROPUESTA.srt").read_text(encoding="utf-8"))
        meta, blocks, _, rights_pending = parse_lesson(draft)
        self.assertTrue(rights_pending)
        self.assertEqual(meta["publishing_authorized"], "false")
        self.assertEqual(meta["sales_enabled"], "false")
        self.assertEqual(int(meta["narration_word_count"]), sum(len(b.text.split()) for b in blocks))
        self.assertEqual(len(captions), 67)
        self.assertTrue(match_narration(blocks, captions))
        self.assertTrue(all(not readability(c) for c in captions))

    def test_actual_report_reproducible_without_network_or_mutation(self):
        self.assertEqual(json.dumps(build_report(ROOT), sort_keys=True),
                         json.dumps(build_report(ROOT), sort_keys=True))


if __name__ == "__main__":
    unittest.main()
