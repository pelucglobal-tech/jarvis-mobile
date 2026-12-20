#!/usr/bin/env python3
"""Offline structural and subtitle QA for the Aula Digital pre-production batch."""
from __future__ import annotations
import json
import re
import sys
from pathlib import Path

# Keep the original headings supported while accepting the newer production
# package format used by pilots 02 and 03.
REQUIRED_SECTIONS = (
    "## Objetivo didáctico", "## Locución original", "## Storyboard propuesto",
    "## Subtítulos SRT", "## Control de calidad antes de producir",
    "## Criterio de aceptación",
)
REQUIRED_SECTION_GROUPS = (
    ("## Objetivo didáctico",),
    ("## Locución original", "## Locución maestra (sincronizada con 10 cues)"),
    ("## Storyboard propuesto", "## Storyboard alineado con el SRT"),
    ("## Control de calidad antes de producir", "## Control editorial y de seguridad"),
    ("## Criterio de aceptación",),
)
TIME = re.compile(r"^(\\d{2}):(\\d{2}):(\\d{2}),(\\d{3})$")


def _safe_file(root: Path, raw: object, prefix: str, errors: list[str]) -> Path | None:
    if not isinstance(raw, str) or not raw:
        errors.append(f"{prefix} path is required")
        return None
    rel = Path(raw)
    if rel.is_absolute() or ".." in rel.parts:
        errors.append(f"{prefix} must be a safe repository-relative path")
        return None
    target = root / rel
    if not target.is_file():
        errors.append(f"{prefix} file does not exist: {raw}")
        return None
    return target


def _milliseconds(value: str) -> int | None:
    match = TIME.fullmatch(value)
    if not match:
        return None
    hours, minutes, seconds, millis = map(int, match.groups())
    if minutes > 59 or seconds > 59:
        return None
    return ((hours * 60 + minutes) * 60 + seconds) * 1000 + millis


def validate_srt(content: str, expected_ms: int = 45000) -> list[str]:
    errors: list[str] = []
    blocks = [b.strip() for b in re.split(r"\\n\\s*\\n", content.strip()) if b.strip()]
    if not blocks:
        return ["SRT must contain at least one cue"]
    previous_end = -1
    final_end = None
    for position, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) < 3 or lines[0].strip() != str(position):
            errors.append(f"SRT cue {position} must have sequential numbering and text")
            continue
        if " --> " not in lines[1]:
            errors.append(f"SRT cue {position} has an invalid time range")
            continue
        start_text, end_text = lines[1].split(" --> ", 1)
        start, end = _milliseconds(start_text), _milliseconds(end_text)
        if start is None or end is None or end <= start:
            errors.append(f"SRT cue {position} has invalid timestamps")
            continue
        if start < previous_end:
            errors.append(f"SRT cue {position} overlaps the previous cue")
        if start > previous_end and previous_end >= 0:
            errors.append(f"SRT cue {position} leaves a subtitle gap")
        if not any(line.strip() for line in lines[2:]):
            errors.append(f"SRT cue {position} has empty text")
        previous_end, final_end = end, end
    if final_end is not None and final_end != expected_ms:
        errors.append(f"SRT must end at {expected_ms} ms; found {final_end} ms")
    return errors


def validate(manifest: object, root: Path) -> list[str]:
    errors: list[str] = []
    if not isinstance(manifest, dict) or not isinstance(manifest.get("videos"), list):
        return ["Manifest must contain a videos list"]
    videos = manifest["videos"]
    if len(videos) != 3:
        errors.append("This pilot batch must contain exactly three Aula Digital videos")
    for index, video in enumerate(videos):
        prefix = f"videos[{index}]"
        if not isinstance(video, dict):
            errors.append(f"{prefix} must be an object")
            continue
        if video.get("brand") != "Aula Digital con REGI":
            errors.append(f"{prefix} must belong to Aula Digital con REGI")
        if video.get("stage") != "script":
            errors.append(f"{prefix} must remain at script stage until review")
        if video.get("publish_authorized") is not False:
            errors.append(f"{prefix} publishing must remain unauthorized")
        if video.get("external_actions") is not False:
            errors.append(f"{prefix} external actions must remain disabled")

        package = _safe_file(root, video.get("production_package"), f"{prefix}.production_package", errors)
        if package:
            content = package.read_text(encoding="utf-8")
            for alternatives in REQUIRED_SECTION_GROUPS:
                if not any(heading in content for heading in alternatives):
                    errors.append(f"{prefix} package missing section: {' or '.join(alternatives)}")

        expected_seconds = video.get("duration_seconds", 45)
        if isinstance(expected_seconds, bool) or not isinstance(expected_seconds, int) or not 1 <= expected_seconds <= 600:
            errors.append(f"{prefix} duration_seconds must be an integer between 1 and 600")
            expected_ms = 45000
        else:
            expected_ms = expected_seconds * 1000

        subtitle = _safe_file(root, video.get("subtitle_file"), f"{prefix}.subtitle_file", errors)
        if subtitle:
            for issue in validate_srt(subtitle.read_text(encoding="utf-8"), expected_ms=expected_ms):
                errors.append(f"{prefix} subtitle: {issue}")

        narration = _safe_file(root, video.get("narration_file"), f"{prefix}.narration_file", errors)
        if narration and len(narration.read_text(encoding="utf-8").strip()) < 100:
            errors.append(f"{prefix} narration file is unexpectedly short")
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/validate_regi_aula_batch.py MANIFEST.json")
        return 2
    path = Path(sys.argv[1])
    try:
        manifest = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: cannot read manifest: {exc}")
        return 1
    errors = validate(manifest, Path.cwd())
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print("PASS: 3 scripts, 3 standalone SRTs and 3 narration files; timing and safety gates valid")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
