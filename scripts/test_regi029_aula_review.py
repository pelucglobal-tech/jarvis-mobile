"""Actual-material and malformed-input tests for offline Aula review."""
import json
from pathlib import Path
import tempfile
import unittest

from regi029_aula_review import (
    DIRECTORY, LESSONS, SUBTITLE_INPUTS, editorial_review, subtitle_review,
)

ROOT = Path(__file__).resolve().parents[1]
ORIGINALS = tuple(DIRECTORY / (stem + ".md") for stem in LESSONS.values())
FILES = set(ORIGINALS)
for _, md, srt in SUBTITLE_INPUTS:
    FILES.update((md, srt))


def snapshot(root):
    return {p: (root / p).read_bytes() for p in FILES}


class ActualMaterials(unittest.TestCase):
    def test_subtitle_review_exact_draft_evidence(self):
        checks, detail = subtitle_review(ROOT)
        self.assertTrue(all(checks.values()), checks)
        self.assertEqual(detail["lessons_checked"], 3)
        self.assertEqual(detail["narration_blocks"], 93)
        self.assertEqual(detail["cue_count"], 198)
        self.assertEqual(detail["proposal_cue_count"], 136)
        self.assertEqual(detail["retained_original_cue_count"], 62)
        self.assertEqual(detail["readability_issue_cues"], 0)
        self.assertEqual(detail["overdense_narration_blocks"], 0)
        self.assertIn("HUMAN_AUDIO_SYNC_NOT_VERIFIED", detail["finding_codes"])

    def test_editorial_review_actual_open_findings(self):
        checks, detail = editorial_review(ROOT)
        self.assertTrue(all(checks.values()), checks)
        self.assertEqual(detail["source_https_reference_count"], 8)
        self.assertEqual(detail["rights_and_owner_pending_lessons"], 3)
        self.assertEqual(detail["known_unresolved_findings"], 4)
        self.assertEqual(set(detail["finding_codes"]), {
            "SOURCE_CONTENT_NOT_VERIFIED", "RIGHTS_NOT_VERIFIED",
            "HUMAN_EDITORIAL_APPROVAL_PENDING",
            "PUBLICATION_NOT_AUTHORIZED_BY_REVIEW",
            "AULA-025:ORIGINAL_CUE4_OVERDENSE",
            "AULA-025:ORIGINAL_CONCORDANCE_PENDING",
            "AULA-026:CATEGORICAL_PROVIDER_CLAIM_PENDING",
            "AULA-027:DATA_UPLOAD_DISTINCTION_PENDING",
        })

    def test_reproducible_no_writes_or_private_output(self):
        before = snapshot(ROOT)
        for review in (subtitle_review, editorial_review):
            first = review(ROOT)
            self.assertEqual(first, review(ROOT))
            checks, detail = first
            self.assertTrue(all(type(v) is bool for v in checks.values()))
            self.assertTrue(all(type(v) is int or (k == "finding_codes" and
                                all(type(code) is str for code in v))
                                for k, v in detail.items()))
            self.assertNotIn("https://", json.dumps(detail))
            self.assertNotIn(str(ROOT), json.dumps(detail))
        self.assertEqual(before, snapshot(ROOT))


class MalformedMaterials(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for rel, data in snapshot(ROOT).items():
            path = self.root / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)

    def change(self, rel, old, new):
        p = self.root / rel
        text = p.read_text(encoding="utf-8")
        self.assertIn(old, text)
        p.write_text(text.replace(old, new, 1), encoding="utf-8")

    def test_missing_and_invalid_srt(self):
        p = self.root / SUBTITLE_INPUTS[0][2]
        p.unlink()
        self.assertFalse(subtitle_review(self.root)[0]["subtitle_sources_readable"])
        p.write_bytes(b"\xff")
        self.assertFalse(subtitle_review(self.root)[0]["subtitle_sources_readable"])

    def test_parseable_caption_text_mismatch(self):
        rel = SUBTITLE_INPUTS[0][2]
        content = (self.root / rel).read_text()
        line = content.splitlines()[2]
        self.change(rel, line, "OTRO TEXTO")
        checks, detail = subtitle_review(self.root)
        self.assertTrue(checks["subtitle_sources_readable"])
        self.assertFalse(checks["subtitle_timing_text_match"])
        self.assertIn("AULA-025:TIMING_OR_TEXT_MISMATCH", detail["finding_codes"])

    def test_readability_detects_unreflowed_original(self):
        original = (ROOT / DIRECTORY / (LESSONS["AULA-026"] + ".srt")).read_bytes()
        (self.root / SUBTITLE_INPUTS[1][2]).write_bytes(original)
        checks, detail = subtitle_review(self.root)
        self.assertTrue(checks["subtitle_timing_text_match"])
        self.assertFalse(checks["subtitle_readability"])
        self.assertEqual(detail["readability_issue_cues"], 31)

    def test_no_symlink_even_for_valid_file(self):
        rel = SUBTITLE_INPUTS[0][2]
        p = self.root / rel
        p.unlink()
        p.symlink_to(ROOT / rel)
        checks, detail = subtitle_review(self.root)
        self.assertFalse(checks["subtitle_sources_readable"])
        self.assertIn("AULA-025:DRAFT_INVALID_OR_UNREADABLE", detail["finding_codes"])
        p = self.root / ORIGINALS[0]
        p.unlink()
        p.symlink_to(ROOT / ORIGINALS[0])
        self.assertFalse(editorial_review(self.root)[0]["editorial_sources_readable"])

    def test_metadata_gate_reopening_rejected(self):
        self.change(ORIGINALS[0], "publishing_authorized: false", "publishing_authorized: true")
        checks, detail = editorial_review(self.root)
        self.assertFalse(checks["editorial_metadata_closed"])
        self.assertFalse(checks["editorial_known_findings_reported"])
        self.assertIn("AULA-025:METADATA_OR_SOURCE_INVALID", detail["finding_codes"])

    def test_metadata_count_drift_flagged(self):
        self.change(ORIGINALS[0], "narration_word_count: 663", "narration_word_count: 123")
        self.assertFalse(editorial_review(self.root)[0]["editorial_metadata_closed"])

    def test_review_gate_does_not_infer_approval(self):
        self.change(ORIGINALS[0], "- [ ] Revisar derechos", "- [x] Revisar derechos")
        checks, detail = editorial_review(self.root)
        self.assertFalse(checks["editorial_rights_and_owner_review_pending"])
        self.assertIn("AULA-025:HUMAN_REVIEW_GATE_MISSING", detail["finding_codes"])
        self.assertIn("RIGHTS_NOT_VERIFIED", detail["finding_codes"])

    def test_source_reference_removal_and_malformed(self):
        self.change(ORIGINALS[0], "https://help.openai.com", "http://help.openai.com")
        checks, detail = editorial_review(self.root)
        self.assertFalse(checks["editorial_source_references_present"])
        self.assertIn("AULA-025:SOURCE_REFERENCES_INSUFFICIENT", detail["finding_codes"])
        self.assertEqual(detail["source_https_reference_count"], 7)

    def test_checked_owner_gate_is_not_approval(self):
        self.change(ORIGINALS[0], "- [ ] Aprobar expresamente", "- [x] Aprobar expresamente")
        self.assertFalse(editorial_review(self.root)[0]["editorial_rights_and_owner_review_pending"])


if __name__ == "__main__":
    unittest.main()
