#!/usr/bin/env python3
"""Offline structural QA for the Aula Digital pre-production batch."""
from __future__ import annotations
import json
import sys
from pathlib import Path

REQUIRED_SECTIONS = (
    "## Objetivo didáctico",
    "## Locución original",
    "## Storyboard propuesto",
    "## Subtítulos SRT",
    "## Control de calidad antes de producir",
    "## Criterio de aceptación",
)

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
        package = video.get("production_package")
        if not isinstance(package, str) or not package or Path(package).is_absolute() or ".." in Path(package).parts:
            errors.append(f"{prefix}.production_package must be a safe repository-relative path")
            continue
        target = root / package
        if not target.is_file():
            errors.append(f"{prefix} production package does not exist: {package}")
            continue
        content = target.read_text(encoding="utf-8")
        for heading in REQUIRED_SECTIONS:
            if heading not in content:
                errors.append(f"{prefix} package missing section: {heading}")
        if chr(96) * 3 + "srt" not in content:
            errors.append(f"{prefix} package missing an SRT subtitle block")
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
    print("PASS: 3 pre-production packages structurally complete; publishing and external actions disabled")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
