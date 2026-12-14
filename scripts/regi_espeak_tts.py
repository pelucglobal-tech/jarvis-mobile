#!/usr/bin/env python3
"""Add optional Spanish eSpeak NG narration to REGI owner-review Shorts."""
from __future__ import annotations
import shutil
import subprocess
import tempfile
import wave
from pathlib import Path

RATE = 22050

def _seconds(value: str) -> float:
    hh, mm, rest = value.strip().split(":")
    ss, ms = rest.split(",")
    return int(hh) * 3600 + int(mm) * 60 + int(ss) + int(ms) / 1000

def _run(command: list[str]) -> None:
    subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

def add_spanish_voice(video: Path, cues: list[dict], total_seconds: int) -> Path:
    """Create a Spanish synthetic voice track, keeping each cue inside its SRT slot."""
    espeak = shutil.which("espeak-ng")
    ffmpeg = shutil.which("ffmpeg")
    if not espeak or not ffmpeg:
        raise RuntimeError("eSpeak NG and FFmpeg are required for the voice render")
    if not cues or total_seconds < 1:
        raise ValueError("Voice render requires timed subtitle cues and a positive duration")
    with tempfile.TemporaryDirectory(prefix="regi-voice-") as directory:
        tmp = Path(directory)
        combined = tmp / "voice.wav"
        frames = bytearray()
        cursor = 0.0
        for index, cue in enumerate(cues):
            start = _seconds(cue["start"])
            end = _seconds(cue["end"])
            if start < cursor or end <= start or end > total_seconds + 0.05:
                raise ValueError("Subtitle timings overlap or exceed the video duration")
            text = " ".join(str(cue.get("text", "")).split()).strip()
            if not text:
                raise ValueError("Empty subtitle cue cannot be narrated")
            silence = max(0.0, start - cursor)
            frames.extend(b"\x00\x00" * int(silence * RATE))
            source = tmp / f"cue-{index:02d}-source.wav"
            fitted = tmp / f"cue-{index:02d}-fitted.wav"
            _run([espeak, "-v", "es", "-s", "165", "-a", "155", "-w", str(source), text])
            with wave.open(str(source), "rb") as wav:
                source_duration = wav.getnframes() / wav.getframerate()
            slot = end - start
            tempo = max(1.0, source_duration / max(0.1, slot - 0.08))
            if tempo > 1.85:
                raise ValueError(f"Spanish narration is too long for subtitle slot {index + 1}; shorten the script")
            filters = []
            if tempo > 1.01:
                filters.append(f"atempo={tempo:.4f}")
            filters.extend([f"apad=pad_dur={slot:.3f}", f"atrim=duration={slot:.3f}"])
            _run([ffmpeg, "-y", "-loglevel", "error", "-i", str(source),
                  "-af", ",".join(filters), "-ar", str(RATE), "-ac", "1", str(fitted)])
            with wave.open(str(fitted), "rb") as wav:
                if wav.getframerate() != RATE or wav.getnchannels() != 1 or wav.getsampwidth() != 2:
                    raise RuntimeError("Unexpected synthesized audio format")
                frames.extend(wav.readframes(wav.getnframes()))
            cursor = end
        frames.extend(b"\x00\x00" * max(0, int((total_seconds - cursor) * RATE)))
        with wave.open(str(combined), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(RATE)
            wav.writeframes(bytes(frames))
        voiced = video.with_name(video.stem + "-voice.mp4")
        _run([ffmpeg, "-y", "-loglevel", "error", "-i", str(video), "-i", str(combined),
              "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
              "-af", "alimiter=limit=0.80:level=false",
              "-b:a", "128k", "-t", str(total_seconds), "-movflags", "+faststart", str(voiced)])
        voiced.replace(video)
    return video
