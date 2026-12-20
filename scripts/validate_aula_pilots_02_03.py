#!/usr/bin/env python3
"""Structural QA for Aula Digital pilot 02 and 03 SRT files."""
from __future__ import annotations
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = Path("products/aula-digital/canal-educacion-ia/subtitulos")
LANGUAGES = ("ES", "EN", "PT-PT", "FR", "DE", "IT")
TIME = re.compile(r"^(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> (\d{2}):(\d{2}):(\d{2}),(\d{3})$")

def ms(h, m, s, milli):
    return (((int(h) * 60 + int(m)) * 60 + int(s)) * 1000) + int(milli)

def parse(path: Path):
    content = path.read_text(encoding="utf-8-sig")
    blocks = [b for b in re.split(r"\r?\n\s*\r?\n", content.strip()) if b.strip()]
    cues = []
    for number, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) < 3 or lines[0].strip() != str(number):
            raise ValueError(f"{path}: invalid cue numbering at {number}")
        match = TIME.fullmatch(lines[1].strip())
        if not match:
            raise ValueError(f"{path}: invalid timestamp at cue {number}")
        values = match.groups()
        start, end = ms(*values[:4]), ms(*values[4:])
        text_lines = [line.strip() for line in lines[2:] if line.strip()]
        if end <= start or not text_lines or len(text_lines) > 2:
            raise ValueError(f"{path}: invalid duration/text at cue {number}")
        if cues and start < cues[-1][1]:
            raise ValueError(f"{path}: overlap or out-of-order cue {number}")
        cues.append((start, end, " ".join(text_lines)))
    if len(cues) != 10 or cues[0][0] != 0 or cues[-1][1] != 48000:
        raise ValueError(f"{path}: expected 10 cues spanning 0–48 seconds")
    return cues

def validate():
    report = {"status": "PASS", "pilots": {}, "limitations": [
        "Structural QA only; translation quality and reading speed require human review.",
        "Audio, visual synchronization, rights and publication approval remain pending."
    ]}
    for pilot in ("02", "03"):
        source = parse(ROOT / BASE / f"PILOTO_{pilot}_ES.srt")
        timeline = [(a, b) for a, b, _ in source]
        langs = {}
        for language in LANGUAGES:
            cues = parse(ROOT / BASE / f"PILOTO_{pilot}_{language}.srt")
            if [(a, b) for a, b, _ in cues] != timeline:
                raise ValueError(f"pilot_{pilot}: timeline mismatch for {language}")
            # ES is the source language; only target translations must differ.
            if language != "ES" and [x[2] for x in cues] == [x[2] for x in source]:
                raise ValueError(f"pilot_{pilot}: {language} appears untranslated")
            langs[language] = {"cues": len(cues), "timeline_matches_es": True}
        report["pilots"][pilot] = {"duration_seconds": 48, "languages": langs}
    return report

if __name__ == "__main__":
    result = validate()
    print(json.dumps(result, ensure_ascii=False, indent=2))
