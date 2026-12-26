#!/usr/bin/env python3
"""Create an automated technical preflight report for owner review; never approves content."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import subprocess
from pathlib import Path

def run(args: list[str]) -> str:
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout

def parse_srt(path: Path) -> list[dict]:
    raw = path.read_text(encoding="utf-8-sig").strip()
    cues = []
    for block in re.split(r"\n\s*\n", raw):
        lines = [line.strip() for line in block.splitlines() if line.strip()]
        if len(lines) < 3 or "-->" not in lines[1]:
            raise ValueError(f"invalid_srt_block:{path.name}")
        left, right = [x.strip() for x in lines[1].split("-->", 1)]
        def seconds(value: str) -> float:
            m = re.fullmatch(r"(\d{2}):(\d{2}):(\d{2}),(\d{3})", value)
            if not m:
                raise ValueError(f"invalid_srt_timestamp:{path.name}:{value}")
            h, minute, sec, ms = map(int, m.groups())
            return h * 3600 + minute * 60 + sec + ms / 1000
        text = " ".join(lines[2:]).strip()
        cues.append({"start": seconds(left), "end": seconds(right), "text": text})
    return cues

def inspect_item(out: Path, item: dict) -> dict:
    video = out / item["file"]
    subtitle = out / item["subtitle_file"]
    if not video.is_file() or not subtitle.is_file():
        raise ValueError(f"missing_video_or_subtitle:{item.get('id')}")
    probe = json.loads(run(["ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,codec_name,width,height", "-show_entries", "format=duration",
        "-of", "json", str(video)]))
    streams = probe.get("streams", [])
    v = next((s for s in streams if s.get("codec_type") == "video"), None)
    a = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = float(probe["format"]["duration"])
    cues = parse_srt(subtitle)
    errors = []
    if not v or (v.get("codec_name"), v.get("width"), v.get("height")) != ("h264", 720, 1280):
        errors.append("video_codec_or_resolution")
    if not a or a.get("codec_name") != "aac":
        errors.append("audio_track_or_codec")
    if not 12 <= duration <= 45:
        errors.append("duration_out_of_range")
    if len(cues) != int(item.get("subtitle_cues", -1)) or len(cues) != 4:
        errors.append("subtitle_count_mismatch")
    previous_end = -1.0
    for cue in cues:
        if not cue["text"] or cue["start"] < 0 or cue["end"] <= cue["start"] or cue["end"] > duration + 0.15:
            errors.append("invalid_subtitle_timing_or_text")
        if cue["start"] < previous_end - 0.02:
            errors.append("overlapping_subtitles")
        if len(cue["text"]) > 150:
            errors.append("subtitle_too_long_for_manual_review")
        previous_end = cue["end"]
    peak = run(["ffmpeg", "-hide_banner", "-i", str(video), "-vn", "-af",
        "astats=metadata=0:reset=0", "-f", "null", "-"]).strip()
    peak_values = re.findall(r"Peak level dB:\s*(-?(?:\d+(?:\.\d+)?|inf))", peak)
    peak_db = float(peak_values[-1]) if peak_values and peak_values[-1] != "-inf" else None
    if peak_db is None or peak_db > -1.0:
        errors.append("audio_peak_headroom")
    digest = hashlib.sha256(video.read_bytes()).hexdigest()
    return {
        "id": item["id"], "video": item["file"], "subtitles": item["subtitle_file"],
        "duration_seconds": round(duration, 3), "resolution": f"{v.get('width')}x{v.get('height')}" if v else None,
        "video_codec": v.get("codec_name") if v else None,
        "audio_codec": a.get("codec_name") if a else None, "audio_peak_dbfs": peak_db,
        "subtitle_cues": len(cues), "subtitle_timing_valid": "invalid_subtitle_timing_or_text" not in errors,
        "sha256": digest, "technical_errors": sorted(set(errors)),
        "technical_preflight": "pass" if not errors else "fail",
        "owner_listening_review_required": True,
    }

def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, default=Path("output/aula-visual-video-pilot"))
    args = parser.parse_args()
    out = args.output_dir
    manifest = json.loads((out / "manifest.json").read_text(encoding="utf-8"))
    gate_keys = {"publishing_authorized": False, "external_actions": False,
        "sales_enabled": False, "spending_eur": 0, "editorial_approved": False,
        "commercially_validated": False, "owner_review_required": True}
    gate_errors = [key for key, expected in gate_keys.items() if manifest.get(key) != expected]
    items = [inspect_item(out, item) for item in manifest.get("items", [])]
    passed = len(items) == 4 and not gate_errors and all(x["technical_preflight"] == "pass" for x in items)
    report = {
        "status": "technical_preflight_passed_owner_review_required" if passed else "technical_preflight_failed",
        "technical_preflight_passed": passed,
        "editorial_approved": False, "commercially_validated": False,
        "publishing_authorized": False, "sales_enabled": False,
        "spending_eur": 0, "external_actions": False, "owner_review_required": True,
        "gate_errors": gate_errors, "items": items,
        "human_review_checklist": [
            "Escuchar cada vídeo completo: pronunciación, naturalidad, ritmo y volumen.",
            "Comprobar que cada subtítulo coincide con la locución y se lee en móvil.",
            "Verificar las afirmaciones educativas con fuentes fiables y actuales.",
            "Revisar ortografía, claridad, accesibilidad y adecuación al público.",
            "Confirmar derechos y licencias de todos los elementos antes de cualquier uso comercial.",
            "Aprobar expresamente cada pieza antes de publicar o vender."
        ]
    }
    (out / "editorial-preflight-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    lines = ["# Aula Digital — informe de preflight técnico", "",
        f"**Resultado técnico:** {'APTO PARA REVISIÓN HUMANA' if passed else 'NO SUPERADO'}",
        "", "**Esto no es una aprobación editorial ni comercial.** Publicación y ventas continúan desactivadas; gasto: 0 €.", "",
        "| Pieza | Duración | Resolución | Audio pico | Subtítulos | Preflight |",
        "|---|---:|---|---:|---:|---|"]
    for x in items:
        peak = f"{x['audio_peak_dbfs']:.1f} dBFS" if x["audio_peak_dbfs"] is not None else "N/D"
        lines.append(f"| {x['id']} | {x['duration_seconds']:.1f} s | {x['resolution'] or 'N/D'} | {peak} | {x['subtitle_cues']} | {x['technical_preflight']} |")
    lines += ["", "## Revisión humana obligatoria", ""] + [f"- [ ] {x}" for x in report["human_review_checklist"]]
    (out / "REVISION_HUMANA_AULA_DIGITAL.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Technical preflight: {'PASS' if passed else 'FAIL'}; editorial approval: FALSE; items: {len(items)}")
    return 0 if passed else 1

if __name__ == "__main__":
    raise SystemExit(main())
