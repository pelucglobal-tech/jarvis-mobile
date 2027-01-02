#!/usr/bin/env python3
"""Read-only, offline PDF/TXT QA for estimated small-screen readability.

Requires an existing PyMuPDF installation. Never installs packages or sends data.
The report contains counts and measurements, not filenames or extracted text.
"""
from __future__ import annotations

import argparse
import json
import math
import re
import unicodedata
from pathlib import Path
from typing import Any

import pymupdf as pdf

DEFAULT_VIEWPORTS = (320, 360, 412)
MAX_FILE_BYTES = 16 * 1024 * 1024
MAX_PAGES = 80
MAX_CHARS_PER_PAGE = 100_000
TOLERANCE_PT = 0.75
SCHEMA = "regi058.mobile-pdf-qa.v1"
TEXT_SCHEMA = "regi058.mobile-txt-qa.v1"
MAX_TEXT_BYTES = 2 * 1024 * 1024
MAX_TEXT_LINES = 20_000
MONOSPACE_CELL_CSS_PX = 9.6  # assumed 16px font, 0.6em/cell; not actual viewer geometry


class InputError(ValueError):
    """Invalid or unsupported input; no full path or PDF content in messages."""


def validate_options(viewports: tuple[int, ...], min_css_px: float) -> None:
    if not viewports or len(viewports) > 8 or len(set(viewports)) != len(viewports):
        raise InputError("invalid_viewports")
    if any(type(w) is not int or not 240 <= w <= 1080 for w in viewports):
        raise InputError("invalid_viewports")
    if not math.isfinite(min_css_px) or not 8 <= min_css_px <= 32:
        raise InputError("invalid_min_css_px")


def _page_report(page: pdf.Page, viewports: tuple[int, ...],
                 min_css_px: float) -> dict[str, Any]:
    rect = page.rect  # Displayed box after page rotation.
    if not rect.is_valid or rect.is_empty or not all(math.isfinite(x) for x in rect):
        raise InputError("invalid_page_geometry")
    # Include text outside the page's visible box, but do not load images.
    flags = pdf.TEXTFLAGS_RAWDICT & ~pdf.TEXT_PRESERVE_IMAGES
    raw = page.get_text("rawdict", flags=flags, clip=pdf.INFINITE_RECT())
    spans = [span for block in raw["blocks"] if block["type"] == 0
             for line in block.get("lines", []) for span in line.get("spans", [])]
    total_chars = 0
    clipped_chars = 0
    transparent_chars = 0
    replacement_chars = 0
    usable_chars = 0
    font_sizes: list[float] = []
    geometry_chars = 0
    for span in spans:
        size = float(span["size"])
        for ch in span["chars"]:
            symbol = ch["c"]
            if symbol.isspace():
                continue
            total_chars += 1
            if total_chars > MAX_CHARS_PER_PAGE:
                raise InputError("page_character_limit")
            if symbol == "\ufffd":
                replacement_chars += 1
            bbox = pdf.Rect(ch["bbox"]) * page.rotation_matrix
            if not bbox.is_valid or bbox.is_empty or not all(math.isfinite(x) for x in bbox):
                geometry_chars += 1
                continue
            if (bbox.x0 < rect.x0 - TOLERANCE_PT or bbox.y0 < rect.y0 - TOLERANCE_PT
                    or bbox.x1 > rect.x1 + TOLERANCE_PT or bbox.y1 > rect.y1 + TOLERANCE_PT):
                clipped_chars += 1
                continue
            # Alpha is available in supported recent PyMuPDF builds. No inference
            # about contrast or visibility on the actual background is made.
            if span.get("alpha", 255) == 0:
                transparent_chars += 1
                continue
            if symbol == "\ufffd":
                continue
            if not math.isfinite(size) or size <= 0:
                geometry_chars += 1
                continue
            usable_chars += 1
            font_sizes.append(size)

    windows: list[dict[str, Any]] = []
    for width in viewports:
        # Ideal full-page fit: assumes all CSS viewport width is available and
        # estimates text size from span nominal point size and displayed width.
        sizes_px = [size * width / rect.width for size in font_sizes]
        below = sum(px < min_css_px - 1e-8 for px in sizes_px)
        windows.append({
            "viewport_css_px": width,
            "minimum_estimated_font_css_px": round(min(sizes_px), 2) if sizes_px else None,
            "chars_below_threshold": below,
            "usable_chars": usable_chars,
            "percent_below_threshold": round(100 * below / usable_chars, 2)
            if usable_chars else None,
        })
    warnings = []
    if not usable_chars:
        warnings.append("no_usable_extracted_text")
    if clipped_chars:
        warnings.append("text_outside_page_box")
    if transparent_chars:
        warnings.append("fully_transparent_text")
    if replacement_chars:
        warnings.append("replacement_characters")
    if geometry_chars:
        warnings.append("invalid_character_geometry")
    if any(w["chars_below_threshold"] for w in windows):
        warnings.append("small_text_at_fit_width")
    return {
        "page": page.number + 1,
        "display_width_pt": round(rect.width, 2),
        "display_height_pt": round(rect.height, 2),
        "rotation": page.rotation,
        "nonspace_chars_extracted": total_chars,
        "usable_chars": usable_chars,
        "clipped_chars": clipped_chars,
        "transparent_chars": transparent_chars,
        "replacement_chars": replacement_chars,
        "invalid_geometry_chars": geometry_chars,
        "viewports": windows,
        "warnings": warnings,
    }


def assess_pdf(path: str | Path, viewports: tuple[int, ...] = DEFAULT_VIEWPORTS,
               min_css_px: float = 14.0) -> dict[str, Any]:
    """Report proxies only; pass does not imply compliance or human approval."""
    validate_options(viewports, min_css_px)
    p = Path(path)
    try:
        if not p.is_file():
            raise InputError("not_a_file")
        with p.open("rb") as source:
            data = source.read(MAX_FILE_BYTES + 1)
    except OSError:
        raise InputError("cannot_read_file") from None
    if len(data) > MAX_FILE_BYTES:
        raise InputError("file_size_limit")
    if not data.startswith(b"%PDF-"):
        raise InputError("not_a_pdf")
    try:
        with pdf.open(stream=data, filetype="pdf") as doc:
            if doc.needs_pass or doc.is_encrypted:
                raise InputError("encrypted_pdf")
            if doc.is_repaired:
                raise InputError("repaired_pdf")
            if not 1 <= doc.page_count <= MAX_PAGES:
                raise InputError("page_count_limit")
            pages = [_page_report(page, viewports, min_css_px) for page in doc]
    except InputError:
        raise
    except Exception:
        raise InputError("pdf_interpretation_failed") from None
    flagged = sum(bool(page["warnings"]) for page in pages)
    return {
        "schema": SCHEMA,
        "status": "review_required" if flagged else "proxy_checks_pass",
        "page_count": len(pages),
        "pages_requiring_review": flagged,
        "threshold_css_px": min_css_px,
        "pages": pages,
    }


def _cells(text: str) -> int:
    width = 0
    for ch in text:
        if ch == "\t":
            width += 4 - (width % 4)
        elif unicodedata.combining(ch):
            continue
        else:
            width += 2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1
    return width


def assess_text(path: str | Path, viewports: tuple[int, ...] = DEFAULT_VIEWPORTS
                ) -> dict[str, Any]:
    """Estimate wrap/overflow risk for a UTF-8 document, not actual text rendering."""
    validate_options(viewports, 14.0)
    try:
        p = Path(path)
        if not p.is_file():
            raise InputError("not_a_file")
        with p.open("rb") as source:
            data = source.read(MAX_TEXT_BYTES + 1)
    except OSError:
        raise InputError("cannot_read_file") from None
    if len(data) > MAX_TEXT_BYTES:
        raise InputError("text_size_limit")
    try:
        source_text = data.decode("utf-8-sig")
    except UnicodeDecodeError:
        raise InputError("not_utf8_text") from None
    lines = source_text.splitlines()
    if len(lines) > MAX_TEXT_LINES:
        raise InputError("text_line_limit")
    # Text control codes other than tab and CR/LF: report counts only.
    controls = sum(unicodedata.category(ch) == "Cc" and ch not in "\t\r\n" for ch in source_text)
    line_cells = [_cells(line) for line in lines]
    token_cells = [_cells(token) for token in re.findall(r"\S+", source_text)]
    views = []
    for width in viewports:
        capacity = math.floor(width / MONOSPACE_CELL_CSS_PX)
        views.append({
            "viewport_css_px": width,
            "assumed_cells_per_line": capacity,
            "lines_needing_wrap": sum(n > capacity for n in line_cells),
            "tokens_needing_wrap_within_token": sum(n > capacity for n in token_cells),
        })
    warnings = []
    if not source_text.strip():
        warnings.append("no_nonspace_text")
    if controls:
        warnings.append("control_characters")
    if any(v["lines_needing_wrap"] for v in views):
        warnings.append("long_lines_require_wrap")
    if any(v["tokens_needing_wrap_within_token"] for v in views):
        warnings.append("long_tokens_require_break")
    return {
        "schema": TEXT_SCHEMA,
        "status": "review_required" if warnings else "proxy_checks_pass",
        "lines": len(lines),
        "control_characters": controls,
        "maximum_line_cells": max(line_cells, default=0),
        "maximum_token_cells": max(token_cells, default=0),
        "assumed_monospace_cell_css_px": MONOSPACE_CELL_CSS_PX,
        "viewports": views,
        "warnings": warnings,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("document", help="Local PDF or UTF-8 TXT (read only)")
    parser.add_argument("--format", choices=("pdf", "txt"), default="pdf")
    parser.add_argument("--viewport", type=int, action="append",
                        help="Viewport CSS width, repeatable; defaults: 320, 360, 412")
    parser.add_argument("--min-css-px", type=float, default=14.0,
                        help="Internal threshold for fit-width estimate (not WCAG)")
    args = parser.parse_args(argv)
    try:
        widths = tuple(args.viewport or DEFAULT_VIEWPORTS)
        if args.format == "txt":
            report = assess_text(args.document, widths)
        else:
            report = assess_pdf(args.document, widths, args.min_css_px)
    except InputError as error:
        print(json.dumps({"schema": TEXT_SCHEMA if args.format == "txt" else SCHEMA,
                          "status": "input_error", "error": str(error)}))
        return 2
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 1 if report["status"] == "review_required" else 0


if __name__ == "__main__":
    raise SystemExit(main())
