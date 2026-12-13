#!/usr/bin/env python3
"""Validate a REGI video batch manifest without network access or external services.

Planning/QA only: never renders, uploads, schedules or publishes.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ALLOWED_BRANDS = {"Aula Digital con REGI", "PELUC KIDS"}
# Publication is deliberately not a queue stage; owner approval is a separate gate.
ALLOWED_STAGES = {
    "idea", "research", "script", "storyboard", "production",
    "quality_review", "owner_review",
}
MAX_BATCH_SIZE = 20


def validate(data: object) -> list[str]:
    errors: list[str] = []
    if not isinstance(data, dict):
        return ["Manifest root must be an object"]
    if data.get("schemaVersion") != 1:
        errors.append("schemaVersion must be 1")
    if data.get("policy") != "planning_only_owner_review_required":
        errors.append("policy must require owner review")
    items = data.get("videos")
    if not isinstance(items, list) or not items:
        return errors + ["videos must be a non-empty list"]
    if len(items) > MAX_BATCH_SIZE:
        errors.append(f"videos cannot exceed {MAX_BATCH_SIZE} entries")
    seen: set[str] = set()
    for index, item in enumerate(items):
        prefix = f"videos[{index}]"
        if not isinstance(item, dict):
            errors.append(f"{prefix} must be an object")
            continue
        video_id = item.get("id")
        if not isinstance(video_id, str) or not video_id.strip() or len(video_id) > 40:
            errors.append(f"{prefix}.id is required and must be at most 40 characters")
        else:
            normalized_id = video_id.strip().casefold()
            if normalized_id in seen:
                errors.append(f"Duplicate video id: {video_id}")
            seen.add(normalized_id)
        if item.get("brand") not in ALLOWED_BRANDS:
            errors.append(f"{prefix}.brand is not an approved project line")
        if item.get("stage") not in ALLOWED_STAGES:
            errors.append(f"{prefix}.stage is invalid or beyond owner review")
        title = item.get("title")
        if not isinstance(title, str) or not title.strip() or len(title) > 140:
            errors.append(f"{prefix}.title is required and must be at most 140 characters")
        if item.get("publish_authorized") is not False:
            errors.append(f"{prefix}.publish_authorized must remain false in the batch queue")
        if item.get("external_actions") is not False:
            errors.append(f"{prefix}.external_actions must remain false in the batch queue")
    return errors


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: python scripts/regi_video_batch_guard.py PATH_TO_JSON")
        return 2
    path = Path(sys.argv[1])
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL: cannot read manifest: {exc}")
        return 1
    errors = validate(data)
    if errors:
        for error in errors:
            print(f"FAIL: {error}")
        return 1
    print(f"PASS: {len(data['videos'])} video entries; owner review required; external actions and publishing disabled")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
