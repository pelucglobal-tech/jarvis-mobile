#!/usr/bin/env python3
"""Technical QA for REGI Aula Digital Shorts render artifacts; never publishes."""
from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

BATCHES = [
    ("video-production/aula-digital/SHORTS_BATCH_2026-12-13.json", "output/shorts"),
    ("video-production/aula-digital/SHORTS_BATCH_2026-12-13-02.json", "output/shorts-batch-02"),
    ("video-production/aula-digital/SHORTS_BATCH_2026-12-13-03.json", "output/shorts-batch-03"),
    ("video-production/aula-digital/SHORTS_BATCH_2026-12-14-04.json", "output/shorts-batch-04"),
    ("video-production/aula-digital/SHORTS_BATCH_2026-12-14-05.json", "output/shorts-batch-05"),
    ("video-production/aula-digital/SHORTS_BATCH_2026-12-14-06.json", "output/shorts-batch-06"),
]
POLICY = "planning_only_owner_review_required"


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


def audio_peak_db(path: Path) -> float:
    """Measure decoded audio peak and return the overall peak in dBFS."""
    result = subprocess.run(
        ["ffmpeg", "-hide_banner", "-i", str(path), "-vn",
         "-af", "astats=metadata=0:reset=0", "-f", "null", "-"],
        check=True, capture_output=True, text=True,
    )
    matches = re.findall(r"Peak level dB:\s*(-?(?:\d+(?:\.\d+)?|inf))", result.stderr)
    if not matches or matches[-1] == "-inf":
        raise ValueError(f"{path}: audio peak could not be measured")
    return float(matches[-1])


def safe_output_file(output_dir: Path, filename: str) -> Path:
    """Resolve a manifest filename and reject paths escaping its batch folder."""
    if not filename or Path(filename).name != filename:
        raise ValueError(f"Unsafe output filename in manifest: {filename!r}")
    root = output_dir.resolve()
    target = (output_dir / filename).resolve()
    if target.parent != root:
        raise ValueError(f"Manifest path escapes output folder: {filename!r}")
    return target


def validate_srt(path: Path, target_seconds: float) -> None:
    text = path.read_text(encoding="utf-8-sig").replace("\r\n", "\n").replace("\r", "\n").strip()
    if not text:
        raise ValueError(f"{path}: subtitles are empty")
    blocks = [block for block in re.split(r"\n[ \t]*\n+", text) if block.strip()]
    if not blocks:
        raise ValueError(f"{path}: no SRT cue blocks")
    previous_end = 0.0

    def parse_time(value: str) -> float:
        match = re.fullmatch(r"(\d{2,}):([0-5]\d):([0-5]\d),(\d{3})", value.strip())
        if not match:
            raise ValueError(f"{path}: malformed SRT timestamp {value!r}")
        hh, mm, ss, millis = (int(part) for part in match.groups())
        return hh * 3600 + mm * 60 + ss + millis / 1000

    for number, block in enumerate(blocks, start=1):
        lines = block.splitlines()
        if len(lines) < 3 or lines[0].strip() != str(number) or " --> " not in lines[1]:
            raise ValueError(f"{path}: malformed or non-sequential SRT cue {number}")
        start_text, end_text = lines[1].split(" --> ", 1)
        start, end = parse_time(start_text), parse_time(end_text)
        if start < previous_end - 0.001 or end <= start or end > target_seconds + 0.05:
            raise ValueError(f"{path}: invalid/overlapping timing in cue {number}")
        if not any(line.strip() for line in lines[2:]):
            raise ValueError(f"{path}: empty subtitle cue {number}")
        previous_end = end


def validate_batch(batch_path: Path, output_dir: Path) -> list[str]:
    batch = json.loads(batch_path.read_text(encoding="utf-8"))
    if batch.get("policy") != POLICY or batch.get("format") != "vertical_9_16":
        raise ValueError(f"{batch_path}: unsafe policy or unsupported format")
    if batch.get("publishing_authorized") is not False or batch.get("external_actions") is not False:
        raise ValueError(f"{batch_path}: batch-level external-action gate must remain closed")
    if batch.get("language") != "es-ES" or not batch.get("batchId"):
        raise ValueError(f"{batch_path}: missing batch identity or expected language")
    items = batch.get("items")
    if not isinstance(items, list) or not items:
        raise ValueError(f"{batch_path}: no content items")
    expected = {}
    for item in items:
        ident = item.get("id")
        if not ident or ident in expected:
            raise ValueError(f"{batch_path}: missing or duplicate item id")
        if not isinstance(item.get("title"), str) or not item["title"].strip():
            raise ValueError(f"{ident}: title is missing")
        source_path = item.get("source")
        if not isinstance(source_path, str) or Path(source_path).is_absolute() or ".." in Path(source_path).parts:
            raise ValueError(f"{ident}: unsafe source path")
        if not Path(source_path).is_file():
            raise ValueError(f"{ident}: source document is missing")
        if item.get("publish_authorized") is not False or item.get("external_actions") is not False:
            raise ValueError(f"{ident}: external-action gate must remain closed")
        if item.get("stage") != "script":
            raise ValueError(f"{ident}: only script-stage content may be rendered")
        duration = float(item.get("durationSeconds", 0))
        if not 10 <= duration <= 30:
            raise ValueError(f"{ident}: duration outside 10–30 seconds")
        expected[ident] = item

    manifest_path = output_dir / "render-manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("batch_id") != batch.get("batchId"):
        raise ValueError(f"{manifest_path}: batch id mismatch")
    if manifest.get("publishing_authorized") is not False or manifest.get("external_actions") is not False:
        raise ValueError(f"{manifest_path}: external-action gate must remain closed")
    if manifest.get("status") != "draft_with_synthetic_spanish_voice_owner_review_required":
        raise ValueError(f"{manifest_path}: unexpected render status")
    rendered_items = manifest.get("items", [])
    rendered = {item.get("id"): item for item in rendered_items if item.get("id")}
    if len(rendered) != len(rendered_items) or set(expected) != set(rendered):
        raise ValueError(f"{manifest_path}: rendered item set differs from approved batch")

    checked = []
    for ident, source in expected.items():
        record = rendered[ident]
        if record.get("published") is not False or record.get("owner_review_required") is not True:
            raise ValueError(f"{ident}: publication/review flags invalid")
        if record.get("audio") != "espeak-ng_es":
            raise ValueError(f"{ident}: expected Spanish synthetic audio marker")
        video = safe_output_file(output_dir, record.get("video", ""))
        subtitles = safe_output_file(output_dir, record.get("subtitles", ""))
        if not video.is_file() or video.stat().st_size < 10_000:
            raise ValueError(f"{ident}: missing or implausibly small MP4")
        if not subtitles.is_file():
            raise ValueError(f"{ident}: missing subtitles")
        validate_srt(subtitles, float(source["durationSeconds"]))
        digest = hashlib.sha256(video.read_bytes()).hexdigest()
        if record.get("sha256") != digest:
            raise ValueError(f"{ident}: video SHA-256 does not match manifest")
        metadata = probe(video)
        streams = metadata.get("streams", [])
        video_streams = [stream for stream in streams if stream.get("codec_type") == "video"]
        audio_streams = [stream for stream in streams if stream.get("codec_type") == "audio"]
        if not video_streams or not audio_streams:
            raise ValueError(f"{ident}: MP4 must contain video and audio streams")
        peak_db = audio_peak_db(video)
        if peak_db > -1.0:
            raise ValueError(f"{ident}: audio peak {peak_db:.2f} dBFS exceeds -1.0 dBFS ceiling")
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
    if len(all_checked) != 24 or len(set(all_checked)) != 24:
        raise ValueError(f"Expected 24 unique Shorts, checked {len(all_checked)}")
    print(
        f"REGI render QA passed: {len(all_checked)} Shorts; video/audio streams, "
        "720x1280, duration, SRT timing, SHA-256, safe paths and owner-review gates verified."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(f"REGI render QA FAILED: {exc}", file=sys.stderr)
        raise
