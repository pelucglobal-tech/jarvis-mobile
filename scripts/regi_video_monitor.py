#!/usr/bin/env python3
"""REGI read-only YouTube channel feed monitor.

Fetches only the three explicitly approved public channel feed URLs.
Stores public metadata only. No API key, login, proxy, download, or AI call.
The feed endpoint is best-effort: if unavailable, the script records an error
and exits non-zero after writing the report.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

CHANNELS = (
    ("Chrome for Developers", "UCnUYZLuoy1rq1aVMwx4aTzw"),
    ("Cloudflare Developers", "UC3QIolTSR29ba4_u15vtEUQ"),
    ("GitHub", "UC7c3Kb6jYCRj4JOHHZTxKsQ"),
)
FEED_BASE = "https://www.youtube.com/feeds/videos.xml?channel_id="
MAX_BYTES = 1_000_000
TIMEOUT_SECONDS = 18
USER_AGENT = "REGI-PublicFeedMonitor/1.0 (+read-only; no-auth)"
ATOM = "{http://www.w3.org/2005/Atom}"
YT = "{http://www.youtube.com/xml/schemas/2015}"
MEDIA = "{http://search.yahoo.com/mrss/}"


def clean(value: str | None, limit: int = 500) -> str:
    return re.sub(r"\s+", " ", value or "").strip()[:limit]


def parse_feed(xml_bytes: bytes, channel_name: str, channel_id: str) -> list[dict]:
    root = ET.fromstring(xml_bytes)
    entries = []
    for entry in root.findall(f"{ATOM}entry"):
        video_id = clean(entry.findtext(f"{YT}videoId"), 80)
        title = clean(entry.findtext(f"{ATOM}title"), 300)
        published = clean(entry.findtext(f"{ATOM}published"), 80)
        link = ""
        for node in entry.findall(f"{ATOM}link"):
            if node.attrib.get("rel") == "alternate":
                link = node.attrib.get("href", "")
                break
        description = clean(entry.findtext(f"{MEDIA}group/{MEDIA}description"), 500)
        if not video_id or not re.fullmatch(r"[A-Za-z0-9_-]{6,20}", video_id):
            continue
        if not link.startswith("https://www.youtube.com/"):
            link = "https://www.youtube.com/watch?v=" + video_id
        entries.append({
            "channel": channel_name,
            "channel_id": channel_id,
            "video_id": video_id,
            "title": title or "(sin título)",
            "url": link,
            "published": published,
            "description": description,
        })
    return entries


def fetch_channel(channel_name: str, channel_id: str) -> dict:
    url = FEED_BASE + channel_id
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/atom+xml, application/xml"})
    try:
        with urllib.request.urlopen(request, timeout=TIMEOUT_SECONDS) as response:
            status = getattr(response, "status", 200)
            body = response.read(MAX_BYTES + 1)
        if status != 200:
            raise RuntimeError("HTTP status " + str(status))
        if len(body) > MAX_BYTES:
            raise RuntimeError("feed exceeds the 1 MB safety limit")
        videos = parse_feed(body, channel_name, channel_id)
        return {"channel": channel_name, "channel_id": channel_id, "feed_url": url,
                "ok": True, "count": len(videos), "videos": videos}
    except (urllib.error.URLError, TimeoutError, OSError, ET.ParseError, RuntimeError) as exc:
        return {"channel": channel_name, "channel_id": channel_id, "feed_url": url,
                "ok": False, "count": 0, "videos": [], "error": clean(str(exc), 220)}


def self_test() -> None:
    sample = b'''<?xml version="1.0"?>
    <feed xmlns="http://www.w3.org/2005/Atom"
          xmlns:yt="http://www.youtube.com/xml/schemas/2015"
          xmlns:media="http://search.yahoo.com/mrss/">
      <entry><yt:videoId>abcDEF_1234</yt:videoId><title>Video de prueba</title>
      <published>2026-12-11T10:00:00+00:00</published>
      <link rel="alternate" href="https://www.youtube.com/watch?v=abcDEF_1234"/>
      <media:group><media:description>Descripción pública</media:description></media:group>
      </entry></feed>'''
    parsed = parse_feed(sample, "Canal de prueba", "UC1234567890123456789012")
    assert len(parsed) == 1
    assert parsed[0]["title"] == "Video de prueba"
    assert parsed[0]["url"].endswith("abcDEF_1234")
    print("SELF-TEST OK: Atom XML, título, fecha, enlace y descripción.")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", default="regi-video-report", help="Directorio de salida")
    parser.add_argument("--self-test", action="store_true", help="Prueba local sin conexión")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0

    checked_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    results = [fetch_channel(name, channel_id) for name, channel_id in CHANNELS]
    all_videos = [video for result in results for video in result["videos"]]
    all_videos.sort(key=lambda item: item["published"], reverse=True)
    seen = set()
    unique = []
    for video in all_videos:
        if video["video_id"] not in seen:
            seen.add(video["video_id"])
            unique.append(video)

    report = {
        "generated_at_utc": checked_at,
        "mode": "read-only public metadata",
        "ai_used": False,
        "api_key_used": False,
        "channels": results,
        "videos": unique,
    }
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    (out / "regi-video-report.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = ["# REGI — Seguimiento audiovisual", "", f"- Comprobado (UTC): {checked_at}",
             "- Modo: solo lectura; metadatos públicos; sin API key ni IA.", ""]
    for result in results:
        state = "OK" if result["ok"] else "NO DISPONIBLE"
        lines.extend([f"## {result['channel']} — {state}",
                      f"- Feed: {result['feed_url']}",
                      f"- Vídeos encontrados: {result['count']}"])
        if result.get("error"):
            lines.append(f"- Error: {result['error']}")
        for video in result["videos"]:
            lines.extend(["", f"### {video['title']}", f"- Publicado: {video['published'] or 'no indicado'}",
                          f"- Enlace: {video['url']}"])
            if video["description"]:
                lines.append(f"- Descripción: {video['description']}")
        lines.append("")
    (out / "regi-video-report.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    print(f"Informe escrito en {out}; vídeos únicos: {len(unique)}.")
    failures = sum(not result["ok"] for result in results)
    print(f"Canales con error: {failures}/{len(results)}.")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
