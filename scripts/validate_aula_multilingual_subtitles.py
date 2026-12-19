#!/usr/bin/env python3
"""Offline structural validation for Aula Digital pilot 01 subtitles."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path("video-production/AULA_DIGITAL_PILOTO_01_BORRADOR.srt")
TRANSLATIONS = {
    "en": Path("products/aula-digital/canal-educacion-ia/subtitulos/PILOTO_01_EN.srt"),
    "pt-PT": Path("products/aula-digital/canal-educacion-ia/subtitulos/PILOTO_01_PT.srt"),
    "fr": Path("products/aula-digital/canal-educacion-ia/subtitulos/PILOTO_01_FR.srt"),
    "de": Path("products/aula-digital/canal-educacion-ia/subtitulos/PILOTO_01_DE.srt"),
    "it": Path("products/aula-digital/canal-educacion-ia/subtitulos/PILOTO_01_IT.srt"),
}
TIME = re.compile(r"^(\\d{2}):(\\d{2}):(\\d{2}),(\\d{3}) --> (\\d{2}):(\\d{2}):(\\d{2}),(\\d{3})$")


def _milliseconds(parts: tuple[str, ...]) -> tuple[int, int]:
    def one(h: str, m: str, s: str, ms: str) -> int:
        return (((int(h) * 60 + int(m)) * 60 + int(s)) * 1000) + int(ms)
    return one(*parts[:4]), one(*parts[4:])


def parse_srt(content: str) -> list[tuple[int, int, str]]:
    blocks = [block for block in re.split(r"\\r?\\n\\s*\\r?\\n", content.strip()) if block.strip()]
    if not blocks:
        raise ValueError("srt_empty")
    cues = []
    for expected, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) < 3 or lines[0].strip() != str(expected):
            raise ValueError("srt_cue_number_or_text_invalid")
        match = TIME.fullmatch(lines[1].strip())
        if not match:
            raise ValueError("srt_timestamp_invalid")
        start, end = _milliseconds(match.groups())
        text_lines = [line.strip() for line in lines[2:] if line.strip()]
        if not text_lines or len(text_lines) > 2:
            raise ValueError("srt_text_line_count_invalid")
        if end <= start:
            raise ValueError("srt_duration_invalid")
        if cues and start < cues[-1][1]:
            raise ValueError("srt_cues_overlap_or_out_of_order")
        cues.append((start, end, " ".join(text_lines)))
    return cues


def validate(root: Path = ROOT) -> dict:
    source_path = root / SOURCE
    source = parse_srt(source_path.read_text(encoding="utf-8"))
    if len(source) != 10 or source[0][0] != 0 or source[-1][1] != 48_000:
        raise ValueError("source_timeline_unexpected")
    expected_timeline = [(start, end) for start, end, _ in source]
    checked = {}
    for language, relative in TRANSLATIONS.items():
        path = root / relative
        translated = parse_srt(path.read_text(encoding="utf-8"))
        if [(start, end) for start, end, _ in translated] != expected_timeline:
            raise ValueError(f"timeline_mismatch:{language}")
        if [text for _, _, text in translated] == [text for _, _, text in source]:
            raise ValueError(f"translation_identical_to_source:{language}")
        checked[language] = {
            "cue_count": len(translated),
            "timeline_matches_source": True,
            "human_language_review": "pending",
            "audio_sync_review": "pending",
        }
    return {
        "status": "PASS",
        "source_language": "es-ES",
        "source_cue_count": len(source),
        "duration_seconds": 48,
        "languages_checked": checked,
        "limitations": [
            "Structural validation only; it does not assess translation quality.",
            "Human linguistic review and audiovisual synchronization remain pending.",
            "This report does not authorize publication.",
        ],
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path, help="Optional path for a machine-readable JSON QA report")
    args = parser.parse_args()
    report = validate()
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\\n"
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(rendered, encoding="utf-8")
    print(f"PASS: {report['source_cue_count']} cues, {len(report['languages_checked']) + 1} languages, {report['duration_seconds']} seconds")
    if args.report:
        print(f"QA report: {args.report}")
