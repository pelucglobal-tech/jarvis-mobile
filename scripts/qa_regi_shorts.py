#!/usr/bin/env python3
"""Technical QA for REGI Aula Digital Shorts render artifacts; never publishes."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

BATCHES = [
    ("video-production/aula-digital/SHORTS_BATCH_2026-12-13.json", "output/shorts"),
    ("video-production/aula-digital/SHORTS_BATCH_2026-12-13-02.json", "output/shorts-batch-02"),
    ("video-production/aula-digital/SHORTS_BATCH_2026-12-13-03.json", "output/shorts-batch-03"),
]


def probe(path: Path) -> dict:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,width,height", "-show_entries",
            "format=duration", "-of", "json", str(path),
        ],
        check=True, capture_output=True, text=True,
    )
    return json.loads(result.stdout)


def validate_batch(batch_path: Path, output_dir: Path) -> list[str]:
    batch = json.loads(batch_path.read_text(encoding="utf-8"))
    if batch.get("policy") != "planning_only_owner_review_required":
        raise ValueError(f"{batch_path}: unsafe batch policy")
    manifest_path = output_dir / "render-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("publishing_authorized") is not False or manifest.get("external_actions") is not False:
        raise ValueError(f"{manifest_path}: external-action gate must remain closed")
    if manifest.get("batch_id") != batch.get("batchId"):
        raise ValueError(f"{manifest_path}: batch id mismatch")
    expected = {item["id"]: item for item in batch["items"]}
    rendered = {item["id"]: item for item in manifest.get("items", [])}
    if set(expected) != set(rendered):
        raise ValueError(f"{manifest_path}: rendered item set differs from approved batch")

    checked = []
    for ident, source in expected.items():
        record = rendered[ident]
        if record.get("published") is not False or record.get("owner_review_required") is not True:
            raise ValueError(f"{ident}: publication/review flags invalid")
        if record.get("audio") != "espeak-ng_es":
            raise ValueError(f"{ident}: expected Spanish synthetic audio marker")
        video = output_dir / record["video"]
        subtitles = output_dir / record["subtitles"]
        if not video.is_file() or video.stat().st_size < 10_000:
            raise ValueError(f"{ident}: missing or implausibly small MP4")
        if not subtitles.is_file() or not subtitles.read_text(encoding="utf-8").strip():
            raise ValueError(f"{ident}: missing/empty subtitles")
        metadata = probe(video)
        streams = metadata.get("streams", [])
        video_streams = [s for s in streams if s.get("codec_type") == "video"]
        audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
        if not video_streams or not audio_streams:
            raise ValueError(f"{ident}: MP4 must contain video and audio streams")
        if video_streams[0].get("width") != 720 or video_streams[0].get("height") != 1280:
            raise ValueError(f"{ident}: expected 720x1280 vertical video")
        duration = float(metadata.get("format", {}).get("duration", 0))
        target = float(source["durationSeconds"])
        if duration <= 0 or abs(duration - target) > 2.0:
            raise ValueError(f"{ident}: duration {duration:.2f}s differs from target {target:.2f}s")
        checked.append(ident)
    return checked


def main() -> int:
    if not shutil.which("ffprobe"):
        raise RuntimeError("ffprobe is required for render QA")
    all_checked = []
    for batch, output in BATCHES:
        all_checked.extend(validate_batch(Path(batch), Path(output)))
    if len(all_checked) != 12:
        raise ValueError(f"Expected 12 Shorts, checked {len(all_checked)}")
    print(f"REGI render QA passed: {len(all_checked)} Shorts; video/audio streams, 720x1280, duration, subtitles and owner-review gates verified.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"REGI render QA FAILED: {exc}", file=sys.stderr)
        raise
