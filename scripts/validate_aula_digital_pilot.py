#!/usr/bin/env python3
"""Static, dependency-free checks for the Aula Digital pilot source files."""
from __future__ import annotations

from html.parser import HTMLParser
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "video-production/aula-digital/piloto-01/preview.html"
SRT = ROOT / "video-production/AULA_DIGITAL_PILOTO_01_BORRADOR.srt"


class PreviewParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.scenes = 0
        self.ids: set[str] = set()
        self.caption_live = False
        self.external_assets: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attrs_dict = dict(attrs)
        if tag == "section" and "scene" in (attrs_dict.get("class") or "").split():
            self.scenes += 1
        if attrs_dict.get("id"):
            self.ids.add(attrs_dict["id"] or "")
        if attrs_dict.get("aria-live") == "polite":
            self.caption_live = True
        for key in ("src", "href"):
            value = attrs_dict.get(key) or ""
            if value.startswith(("http://", "https://", "//")):
                # Links to documentation are fine; external executable/media assets are not.
                if key == "src" or tag in {"script", "link", "iframe", "audio", "video"}:
                    self.external_assets.append(value)


def parse_srt(path: Path) -> list[tuple[int, int, str]]:
    raw = path.read_text(encoding="utf-8").strip()
    if not raw:
        raise ValueError("SRT is empty")
    blocks = re.split(r"\n\s*\n", raw)
    cues: list[tuple[int, int, str]] = []
    pattern = re.compile(
        r"^(\d+)\n(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> "
        r"(\d{2}):(\d{2}):(\d{2}),(\d{3})\n(.+)$",
        re.S,
    )
    for expected, block in enumerate(blocks, 1):
        match = pattern.match(block.strip())
        if not match:
            raise ValueError(f"Invalid SRT block {expected}")
        number = int(match.group(1))
        if number != expected:
            raise ValueError(f"Expected cue {expected}, found {number}")
        values = [int(x) for x in match.groups()[1:9]]
        sh, sm, ss, sms, eh, em, es, ems = values
        start = ((sh * 60 + sm) * 60 + ss) * 1000 + sms
        end = ((eh * 60 + em) * 60 + es) * 1000 + ems
        if end <= start:
            raise ValueError(f"Cue {number} has non-positive duration")
        cues.append((start, end, match.group(10).strip()))
    for index, cue in enumerate(cues):
        if index and cue[0] < cues[index - 1][1]:
            raise ValueError(f"Cue {index + 1} overlaps previous cue")
    if cues[-1][1] != 48_000:
        raise ValueError("Final subtitle cue must end at 00:00:48,000")
    return cues


def main() -> int:
    errors: list[str] = []
    if not HTML.is_file() or not SRT.is_file():
        print("FAIL: pilot preview or SRT file is missing")
        return 1

    source = HTML.read_text(encoding="utf-8")
    parser = PreviewParser()
    parser.feed(source)
    if parser.scenes != 3:
        errors.append(f"Expected exactly 3 scenes; found {parser.scenes}")
    for required in ("play", "reset", "caption", "progress", "time"):
        if required not in parser.ids:
            errors.append(f"Missing required element id: {required}")
    if not parser.caption_live:
        errors.append("Captions need aria-live=polite")
    if parser.external_assets:
        errors.append("External executable/media assets detected")
    if "prefers-reduced-motion" not in source:
        errors.append("Reduced-motion preference is not handled")
    if "Reproducir vista previa" not in source:
        errors.append("Play control label is missing")
    if "No contiene audio ni genera un MP4" not in source:
        errors.append("Preview must disclose that it is not an MP4/audio render")
    if len(cues) != 10:
        errors.append("Expected ten timed subtitle cues")
    for _, _, caption_text in cues:
        if caption_text not in source:
            errors.append(f"Preview is missing subtitle text: {caption_text}")

    try:
        cues = parse_srt(SRT)
        print(f"PASS: SRT structure, cue order and timing ({len(cues)} cues)")
    except (OSError, ValueError) as exc:
        errors.append(f"SRT: {exc}")

    else:
        if len(cues) != 10:
            errors.append("Expected ten timed subtitle cues")
        for _, _, caption_text in cues:
            if caption_text not in source:
                errors.append(f"Preview is missing subtitle text: {caption_text}")

    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: 3 scenes, controls, live captions, reduced motion and local-only assets")
    print("PASS: pilot source files satisfy the static QA checks")
    return 0


if __name__ == "__main__":
    sys.exit(main())
