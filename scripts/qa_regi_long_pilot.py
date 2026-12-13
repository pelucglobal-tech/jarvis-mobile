#!/usr/bin/env python3
"""Verify the Aula Digital long pilot technical output; no publishing actions."""
from __future__ import annotations
import json
import shutil
import subprocess
from pathlib import Path

OUT=Path("output/aula-digital-long-pilot")

def main():
    if not shutil.which("ffprobe"):
        raise RuntimeError("ffprobe is required")
    manifest=json.loads((OUT/"render-manifest.json").read_text(encoding="utf-8"))
    if manifest.get("pilot_id")!="AULA-DIGITAL-LONG-001":
        raise ValueError("Unexpected pilot ID")
    for key in ("published","publishing_authorized","external_actions"):
        if manifest.get(key) is not False:
            raise ValueError(f"{key} must remain false")
    if manifest.get("owner_review_required") is not True:
        raise ValueError("Owner review must remain required")
    video=OUT/manifest["video"]
    subtitles=OUT/manifest["subtitles"]
    if not video.is_file() or video.stat().st_size<20_000:
        raise ValueError("Missing or implausibly small video")
    if not subtitles.is_file() or len(subtitles.read_text(encoding="utf-8").strip())<100:
        raise ValueError("Missing subtitles")
    result=subprocess.run([
        "ffprobe","-v","error","-show_entries",
        "stream=codec_type,width,height","-show_entries",
        "format=duration","-of","json",str(video)
    ],check=True,capture_output=True,text=True)
    metadata=json.loads(result.stdout)
    streams=metadata.get("streams",[])
    video_stream=[s for s in streams if s.get("codec_type")=="video"]
    audio_stream=[s for s in streams if s.get("codec_type")=="audio"]
    if not video_stream or not audio_stream:
        raise ValueError("MP4 must contain video and audio")
    if (video_stream[0].get("width"),video_stream[0].get("height"))!=(1920,1080):
        raise ValueError("Expected 1920x1080 horizontal format")
    duration=float(metadata.get("format",{}).get("duration",0))
    if abs(duration-45)>1.5:
        raise ValueError(f"Expected 45s duration, got {duration:.2f}s")
    print("REGI long pilot QA passed: 1920x1080, 45s, audio/video streams, subtitles and owner-review gates verified.")

if __name__=="__main__":
    main()
