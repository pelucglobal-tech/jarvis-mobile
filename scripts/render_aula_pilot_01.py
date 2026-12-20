#!/usr/bin/env python3
"""Offline, owner-review-only renderer for Aula Digital pilot 01."""
from __future__ import annotations
import argparse, json, shutil, subprocess, tempfile, wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRT = ROOT / "products/aula-digital/canal-educacion-ia/subtitulos/PILOTO_01_ES.srt"
OUT = ROOT / "output/aula-digital"
WIDTH, HEIGHT, FPS, RATE = 720, 1280, 25, 22050
PALETTE = [(19, 38, 59), (27, 47, 70), (33, 45, 68), (24, 55, 61)]
ACCENTS = [(104, 221, 201), (255, 183, 105), (133, 186, 255), (143, 222, 164)]

def parse_srt(path: Path):
    raw = path.read_text(encoding="utf-8").strip()
    cues = []
    for block in raw.split("\n\n"):
        lines = block.splitlines()
        if len(lines) < 3 or "-->" not in lines[1]:
            raise ValueError("invalid_srt_block")
        def seconds(stamp):
            hh, mm, rest = stamp.strip().split(":")
            ss, ms = rest.split(",")
            return int(hh)*3600 + int(mm)*60 + int(ss) + int(ms)/1000
        start, end = [seconds(x) for x in lines[1].split("-->")]
        text = "\n".join(lines[2:]).strip()
        if end <= start or not text:
            raise ValueError("invalid_srt_cue")
        if cues and start < cues[-1]["end"]:
            raise ValueError("overlapping_srt_cues")
        cues.append({"start": start, "end": end, "text": text})
    if len(cues) != 10 or cues[0]["start"] != 0 or cues[-1]["end"] != 48:
        raise ValueError("pilot_01_must_have_10_cues_over_48_seconds")
    return cues

def require_tools(silent=False):
    required = ["ffmpeg", "ffprobe"]
    if not silent and not (shutil.which("espeak-ng") or shutil.which("espeak")):
        raise RuntimeError("Missing local tool: install eSpeak NG or eSpeak")
    missing = [tool for tool in required if not shutil.which(tool)]
    if missing:
        raise RuntimeError("Missing local tools: " + ", ".join(missing))

def wrap(draw, text, font, max_width):
    words = text.split()
    lines, current = [], ""
    for word in words:
        candidate = (current + " " + word).strip()
        if current and draw.textbbox((0, 0), candidate, font=font)[2] > max_width:
            lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)
    return lines

def make_slide(cue, index, total, path):
    from PIL import Image, ImageDraw, ImageFont
    regular = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    bold = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if not Path(regular).exists() or not Path(bold).exists():
        raise RuntimeError("Install DejaVu Sans fonts locally")
    im = Image.new("RGB", (WIDTH, HEIGHT), PALETTE[index % len(PALETTE)])
    d = ImageDraw.Draw(im)
    f_brand = ImageFont.truetype(bold, 25)
    f_small = ImageFont.truetype(regular, 18)
    f_main = ImageFont.truetype(bold, 42)
    f_footer = ImageFont.truetype(bold, 17)
    accent = ACCENTS[index % len(ACCENTS)]
    d.rounded_rectangle((30, 30, WIDTH-30, HEIGHT-30), radius=34, outline=accent, width=3)
    d.text((68, 80), "AULA DIGITAL · CON REGI", font=f_brand, fill=accent)
    d.text((68, 135), "PILOTO 01  /  INTELIGENCIA ARTIFICIAL", font=f_small, fill=(202, 215, 228))
    d.rounded_rectangle((68, 260, WIDTH-68, 960), radius=30, fill=(13, 26, 43), outline=accent, width=3)
    # Original abstract diagram; no external imagery or brand assets.
    cx, cy = WIDTH//2, 410
    d.ellipse((cx-72, cy-72, cx+72, cy+72), outline=accent, width=7)
    d.ellipse((cx-18, cy-18, cx+18, cy+18), fill=accent)
    for dx, dy in [(-145, 0), (145, 0), (0, 145)]:
        d.line((cx, cy, cx+dx, cy+dy), fill=accent, width=5)
        d.ellipse((cx+dx-18, cy+dy-18, cx+dx+18, cy+dy+18), fill=accent)
    lines = wrap(d, cue["text"], f_main, WIDTH-170)
    y = 610 if len(lines) <= 2 else 575
    for line in lines:
        bounds = d.textbbox((0, 0), line, font=f_main)
        d.text(((WIDTH-(bounds[2]-bounds[0]))//2, y), line, font=f_main, fill=(248, 250, 253))
        y += 62
    d.rounded_rectangle((68, 1030, WIDTH-68, 1040), radius=5, fill=(60, 79, 99))
    x2 = 68 + int((WIDTH-136)*(index+1)/total)
    d.rounded_rectangle((68, 1030, x2, 1040), radius=5, fill=accent)
    d.text((68, 1085), f"ESCENA {index+1:02d} / {total:02d}", font=f_small, fill=(202, 215, 228))
    d.text((68, 1160), "BORRADOR · REVISIÓN HUMANA PENDIENTE", font=f_footer, fill=accent)
    im.save(path)

def run(cmd):
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)

def render(silent=False):
    require_tools(silent)
    cues = parse_srt(SRT)
    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="aula-pilot-01-") as tmp_name:
        tmp = Path(tmp_name)
        video_parts, audio_parts = [], []
        for i, cue in enumerate(cues):
            duration = cue["end"] - cue["start"]
            png = tmp / f"scene-{i:02d}.png"
            part = tmp / f"scene-{i:02d}.mp4"
            make_slide(cue, i, len(cues), png)
            run(["ffmpeg", "-y", "-loglevel", "error", "-loop", "1", "-framerate", str(FPS),
                 "-i", str(png), "-t", f"{duration:.3f}",
                 "-vf", f"scale={WIDTH}:{HEIGHT},format=yuv420p", "-r", str(FPS),
                 "-an", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24", str(part)])
            video_parts.append(part)
            if not silent:
                raw = tmp / f"voice-{i:02d}-raw.wav"
                wav = tmp / f"voice-{i:02d}.wav"
                tts = shutil.which("espeak-ng") or shutil.which("espeak")
                run([tts, "-v", "es", "-s", "150", "-a", "155", "-w", str(raw), cue["text"]])
                run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(raw), "-ar", str(RATE), "-ac", "1", str(wav)])
                with wave.open(str(wav), "rb") as f:
                    params, frames = f.getparams(), f.readframes(f.getnframes())
                max_frames = int(duration * RATE)
                if len(frames) // params.nchannels // (params.sampwidth) > max_frames:
                    raise RuntimeError(f"Voiceover too long for cue {i+1}; do not speed it up, revise timing or record a human voice")
                audio_parts.append((params, frames, max_frames))
        listing = tmp / "concat.txt"
        listing.write_text("".join(f"file '{p.as_posix()}'\n" for p in video_parts), encoding="utf-8")
        silent_video = tmp / "video.mp4"
        run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(listing), "-c", "copy", str(silent_video)])
        silent_wav = tmp / "silent.wav"
        if not silent:
            with wave.open(str(silent_wav), "wb") as out:
                out.setparams(audio_parts[0][0])
                for params, frames, max_frames in audio_parts:
                    frame_count = len(frames) // params.nchannels // params.sampwidth
                    out.writeframes(frames)
                    out.writeframes(b"\x00" * ((max_frames-frame_count)*params.nchannels*params.sampwidth))
        target = OUT / "AULA-PILOTO-01_es-ES.mp4"
        if silent:
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent_video), "-c", "copy", "-movflags", "+faststart", str(target)])
        else:
            run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(silent_video), "-i", str(silent_wav),
                 "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac",
                 "-b:a", "128k", "-af", "alimiter=limit=0.80:level=false", "-shortest", "-movflags", "+faststart", str(target)])
        probe = json.loads(subprocess.run(
            ["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height",
             "-show_entries", "format=duration", "-of", "json", str(target)],
            check=True, capture_output=True, text=True).stdout)
        streams = probe.get("streams", [])
        video = next((s for s in streams if s.get("codec_type") == "video"), None)
        audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
        if not video or (video.get("width"), video.get("height")) != (WIDTH, HEIGHT):
            raise RuntimeError("Rendered video has invalid dimensions")
        if not silent and not audio:
            raise RuntimeError("Rendered video has no audio stream")
        manifest = {
            "id": "AULA-PILOTO-01", "file": target.name,
            "duration_seconds": round(float(probe["format"]["duration"]), 2),
            "resolution": f"{WIDTH}x{HEIGHT}", "voice": "none" if silent else ("eSpeak NG" if shutil.which("espeak-ng") else "eSpeak") + " Spanish synthetic voice",
            "voice_review_required": not silent, "human_language_review_required": True,
            "publishing_authorized": False, "external_actions": False, "spending_eur": 0,
            "status": "local_draft_owner_review_required"
        }
        (OUT / "render-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"PASS: {target} ({manifest['duration_seconds']} s, {manifest['resolution']})")
    print("DRAFT ONLY: listen and inspect manually; publication is not authorized.")
    return target

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--silent", action="store_true", help="Render without narration for visual/timing review")
    args = parser.parse_args()
    render(silent=args.silent)
