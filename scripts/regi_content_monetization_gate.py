#!/usr/bin/env python3
"""Read-only monetization-readiness gate for REGI digital video drafts.

This tool checks editorial evidence and obvious batch-level repetition signals.
It does not predict monetization approval and never publishes or contacts platforms.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse


SIMILARITY_THRESHOLD = 0.92
MIN_TEXT_LENGTH = 60


def _text(value: object) -> str:
    return value.strip() if isinstance(value, str) else ""


def _tokens(value: str) -> set[str]:
    return set(re.findall(r"[a-z0-9áéíóúüñ]+", value.lower()))


def _similarity(left: str, right: str) -> float:
    a, b = _tokens(left), _tokens(right)
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return len(a & b) / len(a | b)


def _valid_https_url(value: object) -> bool:
    if not isinstance(value, str):
        return False
    parsed = urlparse(value)
    return parsed.scheme == "https" and bool(parsed.netloc) and not parsed.username and not parsed.password


def evaluate_video(video: object) -> dict:
    if not isinstance(video, dict):
        return {"id": None, "status": "needs_revision", "blockers": ["video_record_invalid"]}
    blockers: list[str] = []
    video_id = _text(video.get("id")) or None
    if not video_id:
        blockers.append("video_id_missing")
    if not _text(video.get("title")):
        blockers.append("title_missing")
    script = _text(video.get("script"))
    if len(script) < MIN_TEXT_LENGTH:
        blockers.append("script_or_narration_too_short")
    if len(_text(video.get("original_contribution"))) < MIN_TEXT_LENGTH:
        blockers.append("original_contribution_not_documented")
    if len(_text(video.get("viewer_value"))) < MIN_TEXT_LENGTH:
        blockers.append("viewer_value_not_documented")

    materials = video.get("source_materials")
    if not isinstance(materials, list) or not materials:
        blockers.append("source_rights_evidence_missing")
    else:
        for index, material in enumerate(materials):
            if not isinstance(material, dict):
                blockers.append(f"source_material_{index}_invalid")
                continue
            rights = _text(material.get("rights_status"))
            if rights not in {"original", "licensed", "public_domain"}:
                blockers.append(f"source_material_{index}_rights_unverified")
            elif rights in {"licensed", "public_domain"} and not _valid_https_url(material.get("evidence_url")):
                blockers.append(f"source_material_{index}_evidence_url_invalid")

    realistic = video.get("realistic_synthetic_media")
    disclosure = video.get("ai_disclosure_applied")
    if not isinstance(realistic, bool):
        blockers.append("realistic_synthetic_media_flag_invalid")
    elif realistic and disclosure is not True:
        blockers.append("realistic_ai_disclosure_missing")
    elif not isinstance(disclosure, bool):
        blockers.append("ai_disclosure_flag_invalid")

    if video.get("human_editorial_review_passed") is not True:
        blockers.append("human_editorial_review_missing")

    return {
        "id": video_id,
        "title": _text(video.get("title")) or None,
        "status": "needs_revision" if blockers else "ready_for_owner_review",
        "blockers": sorted(set(blockers)),
        "publication_authorized": False,
    }


def evaluate_manifest(payload: object) -> dict:
    if not isinstance(payload, dict) or not isinstance(payload.get("videos"), list):
        raise ValueError("manifest_must_contain_videos_array")
    videos = payload["videos"]
    results = [evaluate_video(video) for video in videos]
    valid_records = [(i, v) for i, v in enumerate(videos) if isinstance(v, dict)]
    for pos, (left_index, left) in enumerate(valid_records):
        left_script = _text(left.get("script"))
        if not left_script:
            continue
        for right_index, right in valid_records[pos + 1:]:
            right_script = _text(right.get("script"))
            if not right_script:
                continue
            similarity = _similarity(left_script, right_script)
            if similarity >= SIMILARITY_THRESHOLD:
                for index, other in ((left_index, right_index), (right_index, left_index)):
                    result = results[index]
                    result["blockers"] = sorted(set(result["blockers"] + [f"highly_similar_to_video_{other}"]))
                    result["status"] = "needs_revision"

    ready = sum(item["status"] == "ready_for_owner_review" for item in results)
    return {
        "schema_version": 1,
        "video_count": len(results),
        "ready_for_owner_review": ready,
        "needs_revision": len(results) - ready,
        "publication_authorized": False,
        "external_actions": 0,
        "spending_eur": 0,
        "videos": results,
        "limitations": [
            "This is an editorial evidence check, not a platform monetization decision.",
            "Human review and rights evidence remain required.",
            "No account, upload, publication, payment, or external action is performed.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON manifest containing a videos array")
    parser.add_argument("--output", type=Path, help="Optional JSON report path")
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text(encoding="utf-8"))
        report = evaluate_manifest(payload)
    except (OSError, json.JSONDecodeError, ValueError) as exc:
        print(f"REGI_CONTENT_MONETIZATION_GATE_ERROR: {exc}", file=sys.stderr)
        return 2
    rendered = json.dumps(report, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        sys.stdout.write(rendered)
    return 0 if report["needs_revision"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
