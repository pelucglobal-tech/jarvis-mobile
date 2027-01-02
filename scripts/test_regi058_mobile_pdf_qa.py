"""Reproducible unit/integration checks using synthetic PDFs only."""
from __future__ import annotations

import contextlib
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import pymupdf as pdf
from regi058_mobile_pdf_qa import assess_pdf, assess_text, InputError, main


class MobilePdfQaTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def fixture(self, add_content, *, width=320, height=640, rotation=0,
                name="synthetic.pdf", password=None):
        target = self.root / name
        with pdf.open() as doc:
            page = doc.new_page(width=width, height=height)
            add_content(page)
            page.set_rotation(rotation)
            if password:
                doc.save(target, encryption=pdf.PDF_ENCRYPT_AES_256,
                         owner_pw="owner-fixture", user_pw=password)
            else:
                doc.save(target)
        return target

    def readable(self, page):
        page.insert_text((20, 42), "Ejercicio ficticio", fontsize=18)

    def test_readable_portrait_passes(self):
        report = assess_pdf(self.fixture(self.readable))
        self.assertEqual(report["status"], "proxy_checks_pass")
        self.assertEqual(len(report["pages"][0]["viewports"]), 3)
        self.assertEqual(report["pages"][0]["viewports"][0]["minimum_estimated_font_css_px"], 18)

    def test_small_text_requires_review(self):
        report = assess_pdf(self.fixture(lambda p: p.insert_text((20, 50), "Fixture breve", fontsize=9)))
        self.assertEqual(report["status"], "review_required")
        self.assertIn("small_text_at_fit_width", report["pages"][0]["warnings"])
        self.assertEqual(report["pages"][0]["viewports"][0]["percent_below_threshold"], 100)

    def test_wide_page_shrinks_font_at_mobile_width(self):
        report = assess_pdf(self.fixture(self.readable, width=600, height=840))
        self.assertEqual(report["pages"][0]["viewports"][0]["minimum_estimated_font_css_px"], 9.6)
        self.assertEqual(report["status"], "review_required")

    def test_outside_right_edge(self):
        report = assess_pdf(self.fixture(lambda p: p.insert_text((306, 70), "texto fuera", fontsize=18)))
        self.assertIn("text_outside_page_box", report["pages"][0]["warnings"])
        self.assertGreater(report["pages"][0]["clipped_chars"], 0)

    def test_clipped_crop_box(self):
        def content(page):
            page.insert_text((160, 80), "texto fuera", fontsize=18)
            page.set_cropbox(pdf.Rect(0, 0, 180, 640))
        report = assess_pdf(self.fixture(content))
        self.assertIn("text_outside_page_box", report["pages"][0]["warnings"])

    def test_fully_cropped_only_text_requires_review(self):
        def content(page):
            page.insert_text((220, 80), "fuera del recorte", fontsize=18)
            page.set_cropbox(pdf.Rect(0, 0, 180, 640))
        report = assess_pdf(self.fixture(content))
        self.assertIn("no_usable_extracted_text", report["pages"][0]["warnings"])

    def test_rotation_fit_width(self):
        report = assess_pdf(self.fixture(self.readable, rotation=90))
        page = report["pages"][0]
        self.assertEqual(page["display_width_pt"], 640)
        self.assertEqual(page["viewports"][0]["minimum_estimated_font_css_px"], 9)
        self.assertEqual(page["clipped_chars"], 0)

    def test_blank_or_graphic_only(self):
        report = assess_pdf(self.fixture(lambda p: p.draw_rect(pdf.Rect(30, 40, 100, 100), fill=(0, 0, 0))))
        self.assertIn("no_usable_extracted_text", report["pages"][0]["warnings"])
        self.assertIsNone(report["pages"][0]["viewports"][0]["percent_below_threshold"])

    def test_explicit_transparency(self):
        report = assess_pdf(self.fixture(lambda p: p.insert_text((30, 90), "texto oculto", fontsize=20,
                                                                fill_opacity=0)))
        self.assertEqual(report["status"], "review_required")
        self.assertIn("no_usable_extracted_text", report["pages"][0]["warnings"])

    def test_multiple_pages_are_separate(self):
        target = self.root / "multi.pdf"
        with pdf.open() as doc:
            self.readable(doc.new_page(width=320, height=640))
            doc.new_page(width=320, height=640)
            doc.save(target)
        report = assess_pdf(target)
        self.assertEqual(report["page_count"], 2)
        self.assertEqual(report["pages_requiring_review"], 1)
        self.assertEqual(report["pages"][1]["page"], 2)

    def test_custom_threshold_and_viewports(self):
        report = assess_pdf(self.fixture(self.readable), (240,), 16)
        self.assertEqual(report["pages"][0]["viewports"][0]["minimum_estimated_font_css_px"], 13.5)
        self.assertEqual(report["status"], "review_required")

    def test_input_validation(self):
        target = self.fixture(self.readable)
        for widths, threshold in [((0,), 14), ((), 14), ((320, 320), 14),
                                  ((320,), float("nan")), ((320,), 1)]:
            with self.subTest(widths=widths, threshold=threshold), self.assertRaises(InputError):
                assess_pdf(target, widths, threshold)

    def test_size_limit(self):
        target = self.fixture(self.readable)
        with patch("regi058_mobile_pdf_qa.MAX_FILE_BYTES", 128):
            with self.assertRaisesRegex(InputError, "file_size_limit"):
                assess_pdf(target)

    def test_page_count_limit(self):
        target = self.fixture(self.readable)
        with patch("regi058_mobile_pdf_qa.MAX_PAGES", 0):
            with self.assertRaisesRegex(InputError, "page_count_limit"):
                assess_pdf(target)

    def test_character_limit(self):
        target = self.fixture(self.readable)
        with patch("regi058_mobile_pdf_qa.MAX_CHARS_PER_PAGE", 2):
            with self.assertRaisesRegex(InputError, "page_character_limit"):
                assess_pdf(target)

    def test_corrupt_pdf_rejected(self):
        target = self.root / "broken.pdf"
        target.write_bytes(b"%PDF-1.7\nthis is synthetic corrupt data\n")
        with self.assertRaises(InputError):
            assess_pdf(target)

    def test_nonpdf_rejected(self):
        target = self.root / "plain.txt"
        target.write_text("synthetic text")
        with self.assertRaisesRegex(InputError, "not_a_pdf"):
            assess_pdf(target)

    def test_encrypted_rejected_without_password(self):
        target = self.fixture(self.readable, password="synthetic-fixture")
        with self.assertRaisesRegex(InputError, "encrypted_pdf"):
            assess_pdf(target)

    def test_source_bytes_unchanged_and_no_text_or_path_in_report(self):
        target = self.fixture(lambda p: p.insert_text((20, 90), "MARCADORFICTICIO", fontsize=18),
                              name="FICHEROFICTICIO.pdf")
        before = hashlib.sha256(target.read_bytes()).hexdigest()
        report = json.dumps(assess_pdf(target))
        self.assertEqual(before, hashlib.sha256(target.read_bytes()).hexdigest())
        self.assertNotIn("MARCADORFICTICIO", report)
        self.assertNotIn("FICHEROFICTICIO.pdf", report)

    def text_fixture(self, content: str) -> Path:
        target = self.root / "fixture.txt"
        target.write_text(content, encoding="utf-8")
        return target

    def test_text_short_lines_pass(self):
        target = self.text_fixture("Título ficticio\nPaso 1: ejemplo.")
        report = assess_text(target)
        self.assertEqual(report["status"], "proxy_checks_pass")
        self.assertEqual(report["lines"], 2)

    def test_text_long_line(self):
        report = assess_text(self.text_fixture("paso " * 15))
        self.assertIn("long_lines_require_wrap", report["warnings"])
        self.assertNotIn("long_tokens_require_break", report["warnings"])
        self.assertEqual(report["viewports"][0]["lines_needing_wrap"], 1)

    def test_text_long_token(self):
        report = assess_text(self.text_fixture("X" * 50))
        self.assertIn("long_tokens_require_break", report["warnings"])
        self.assertEqual(report["viewports"][0]["tokens_needing_wrap_within_token"], 1)

    def test_text_unicode_and_tabs(self):
        report = assess_text(self.text_fixture("e\u0301\t界"), (320,))
        self.assertEqual(report["maximum_line_cells"], 6)
        self.assertEqual(report["control_characters"], 0)

    def test_text_empty_and_controls(self):
        self.assertIn("no_nonspace_text", assess_text(self.text_fixture(" \n\t"))["warnings"])
        report = assess_text(self.text_fixture("ficticio\x00"))
        self.assertIn("control_characters", report["warnings"])

    def test_text_invalid_utf8(self):
        target = self.root / "invalid.txt"
        target.write_bytes(b"\xff")
        with self.assertRaisesRegex(InputError, "not_utf8_text"):
            assess_text(target)

    def test_text_limits(self):
        target = self.text_fixture("ficticio\n" * 3)
        with patch("regi058_mobile_pdf_qa.MAX_TEXT_BYTES", 2):
            with self.assertRaisesRegex(InputError, "text_size_limit"):
                assess_text(target)
        with patch("regi058_mobile_pdf_qa.MAX_TEXT_LINES", 2):
            with self.assertRaisesRegex(InputError, "text_line_limit"):
                assess_text(target)

    def test_text_cli_readonly_no_content_in_output(self):
        target = self.text_fixture("MARCADORFICTICIO")
        before = hashlib.sha256(target.read_bytes()).hexdigest()
        with contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(main([str(target), "--format", "txt"]), 0)
        self.assertNotIn("MARCADORFICTICIO", output.getvalue())
        self.assertNotIn("fixture.txt", output.getvalue())
        self.assertEqual(before, hashlib.sha256(target.read_bytes()).hexdigest())

    def test_cli_status_and_read_only(self):
        cases = [
            (self.fixture(self.readable, name="pass.pdf"), 0, "proxy_checks_pass"),
            (self.fixture(lambda p: None, name="review.pdf"), 1, "review_required"),
            (self.root / "missing.pdf", 2, "input_error"),
        ]
        for path, code, status in cases:
            with self.subTest(status=status), contextlib.redirect_stdout(io.StringIO()) as output:
                self.assertEqual(main([str(path)]), code)
                self.assertEqual(json.loads(output.getvalue())["status"], status)


if __name__ == "__main__":
    unittest.main()
