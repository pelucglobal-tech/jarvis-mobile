#!/usr/bin/env python3
"""REGI-022: offline readability and editorial preflight for public lessons 025–027.

It reads an explicit allowlist, emits evidence to stdout, and NEVER publishes,
rewrites the originals, fetches sources, clears rights or approves a sale.
The thresholds are an internal review target, not a platform/legal standard.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

LESSONS = {
    "AULA-025": "AULA-025-PEDIR-MEJOR-VERIFICAR",
    "AULA-026": "AULA-026-DELEGA-IA-SEGURA",
    "AULA-027": "AULA-027-PROTEGE-DATOS-IA",
}
DIRECTORY = Path("products/aula-digital/lecciones")
MAX_BYTES = 512_000
MAX_CUES = 1000
MAX_WORDS_PER_CUE = 200
MAX_LINE = 42
MAX_LINES = 2
MAX_CPS = 17
MIN_MS = 1000
MAX_MS = 7000
TIME = re.compile(r"^(\d{2}):(\d{2}):(\d{2}),(\d{3}) --> (\d{2}):(\d{2}):(\d{2}),(\d{3})$")
HEADING = re.compile(r"^### (\d{2}):(\d{2})–(\d{2}):(\d{2}) · [^\n]+$", re.M)
LESSON_DURATION = 310_000
REQUIRED_METADATA = {
    "publishing_authorized": "false",
    "sales_enabled": "false",
    "spending_eur": "0",
    "owner_review_required": "true",
}


@dataclass(frozen=True)
class Cue:
    start: int
    end: int
    lines: tuple[str, ...]

    @property
    def text(self) -> str:
        return " ".join(self.lines)


def normalize(text: str) -> str:
    return " ".join(text.split())


def _ms(parts: tuple[str, ...]) -> int:
    h, m, s, ms = map(int, parts)
    if m > 59 or s > 59:
        raise ValueError("invalid_timestamp_range")
    return ((h * 60 + m) * 60 + s) * 1000 + ms


def parse_srt(text: str) -> list[Cue]:
    if len(text.encode("utf-8")) > MAX_BYTES:
        raise ValueError("srt_too_large")
    blocks = re.split(r"\r?\n\s*\r?\n", text.strip())
    if not text.strip() or len(blocks) > MAX_CUES:
        raise ValueError("invalid_cue_count")
    cues: list[Cue] = []
    for number, block in enumerate(blocks, 1):
        lines = block.splitlines()
        if len(lines) < 3 or lines[0].strip() != str(number):
            raise ValueError("invalid_cue_number_or_text")
        match = TIME.fullmatch(lines[1].strip())
        if not match:
            raise ValueError("invalid_timestamp")
        start = _ms(match.groups()[:4])
        end = _ms(match.groups()[4:])
        payload = tuple(line.strip() for line in lines[2:])
        if not payload or any(not line for line in payload):
            raise ValueError("empty_cue_line")
        if end <= start or (cues and start < cues[-1].end):
            raise ValueError("invalid_cue_order")
        if len(normalize(" ".join(payload)).split()) > MAX_WORDS_PER_CUE:
            raise ValueError("too_many_words_in_cue")
        if any(ord(c) < 32 for c in " ".join(payload)):
            raise ValueError("unsupported_control_character")
        if any("<" in line or ">" in line for line in payload):
            raise ValueError("unsupported_srt_markup")
        cues.append(Cue(start, end, payload))
    return cues


def parse_lesson(text: str) -> tuple[dict[str, str], list[Cue], int, bool]:
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError("missing_front_matter")
    meta: dict[str, str] = {}
    for line in lines[1:lines[1:].index("---") + 1]:
        key, sep, value = line.partition(":")
        if not sep or not key or key in meta:
            raise ValueError("invalid_or_duplicate_metadata")
        meta[key] = value.strip()
    if (any(meta.get(key) != value for key, value in REQUIRED_METADATA.items())
            or "BORRADOR" not in meta.get("status", "")
            or any(meta.get(key, "false") != "false" for key in
                   ("editorial_approved", "commercially_validated", "external_actions"))):
        raise ValueError("authorization_guard_not_closed")
    if any(text.count(section) != 1 for section in (
            "## Guion principal", "## Tres clips derivados",
            "## Fuentes y control de afirmaciones", "## Revisión editorial pendiente")):
        raise ValueError("missing_or_duplicate_editorial_section")
    try:
        narration = text.split("## Guion principal", 1)[1].split("## Tres clips derivados", 1)[0]
        sources = text.split("## Fuentes y control de afirmaciones", 1)[1].split("## Revisión editorial pendiente", 1)[0]
        checklist = text.split("## Revisión editorial pendiente", 1)[1]
    except IndexError as exc:
        raise ValueError("missing_editorial_section") from exc
    matches = list(HEADING.finditer(narration))
    blocks = []
    for index, match in enumerate(matches):
        sm, ss, em, es = map(int, match.groups())
        if ss > 59 or es > 59:
            raise ValueError("invalid_narration_timestamp")
        start, end = (sm * 60 + ss) * 1000, (em * 60 + es) * 1000
        body = normalize(narration[match.end():matches[index + 1].start() if index + 1 < len(matches) else len(narration)])
        if not body or start != (blocks[-1].end if blocks else 0) or end <= start:
            raise ValueError("invalid_narration_timeline")
        blocks.append(Cue(start, end, (body,)))
    if len(blocks) != 31 or blocks[-1].end != LESSON_DURATION:
        raise ValueError("unexpected_lesson_timeline")
    urls = set(re.findall(r"https://[^\s<>()]+", sources))
    rights_pending = any(line.strip().startswith("- [ ]") and "derech" in line.lower() for line in checklist.splitlines())
    return meta, blocks, len(urls), rights_pending


def readability(cue: Cue) -> list[str]:
    reasons = []
    duration_ms = cue.end - cue.start
    if len(cue.lines) > MAX_LINES:
        reasons.append("too_many_lines")
    if max(map(len, cue.lines)) > MAX_LINE:
        reasons.append("line_too_long")
    if duration_ms < MIN_MS or duration_ms > MAX_MS:
        reasons.append("display_duration")
    if len(normalize(cue.text)) * 1000 > MAX_CPS * duration_ms:
        reasons.append("reading_speed")
    return reasons


def match_narration(blocks: list[Cue], captions: list[Cue]) -> bool:
    # Each provisional subtitle cue belongs to one script time block. The
    # concatenated script must match exactly after whitespace normalization.
    n = 0
    for block in blocks:
        used = []
        last_end = block.start
        while n < len(captions) and captions[n].start < block.end:
            cue = captions[n]
            if cue.start != last_end or cue.end > block.end:
                return False
            last_end = cue.end
            used.append(cue.text)
            n += 1
        if last_end != block.end or normalize(" ".join(used)) != block.text:
            return False
    return n == len(captions)


def _wrap_two(words: list[str]) -> tuple[str, ...] | None:
    text = " ".join(words)
    if len(text) <= MAX_LINE:
        return (text,)
    candidates = []
    for k in range(1, len(words)):
        a, b = " ".join(words[:k]), " ".join(words[k:])
        if max(len(a), len(b)) <= MAX_LINE:
            candidates.append((abs(len(a) - len(b)), k, a, b))
    return min(candidates)[2:] if candidates else None


def reflow_cue(cue: Cue) -> list[Cue] | None:
    """Propose new cue boundaries, not measured audio synchronization.

    Preserve token sequence and the old cue's exact outside timestamps.
    Bound search by MAX_WORDS_PER_CUE. Refuse impossible constraints rather
    than truncate, rewrite or claim synchronized speech.
    """
    if not readability(cue):
        return [cue]
    words = normalize(cue.text).split()
    if not words or len(words) > MAX_WORDS_PER_CUE or any(len(w) > MAX_LINE for w in words):
        return None
    if any("<" in w or ">" in w for w in words):
        return None
    duration = cue.end - cue.start
    # Splitting must not hide an over-dense narration block by discarding
    # inter-cue spaces from the CPS numerator. Ask for editorial shortening
    # or a measured retiming when the existing text exceeds its whole window.
    if len(normalize(cue.text)) * 1000 > MAX_CPS * duration:
        return None
    weight = [0]
    for word in words:
        weight.append(weight[-1] + len(word) + 1)

    def split_at(k: int) -> int:
        return cue.start + duration * weight[k] // weight[-1]

    @lru_cache(maxsize=None)
    def best(i: int):
        if i == len(words):
            return 0, []
        options = []
        for j in range(i + 1, len(words) + 1):
            segment = words[i:j]
            if len(" ".join(segment)) > 2 * MAX_LINE + 1:
                break
            lines = _wrap_two(segment)
            next_cue = Cue(split_at(i), split_at(j), lines) if lines else None
            if next_cue is None or next_cue.end <= next_cue.start or readability(next_cue):
                continue
            tail = best(j)
            if tail is None:
                continue
            # Few cues first; then prefer natural punctuation and balanced
            # 3–5 s provisional segments. Stable tie-break by end index.
            pause_penalty = 0 if j == len(words) or words[j - 1].endswith((".", ",", ";", ":", "?", "!", "»")) else 1000
            duration_penalty = abs((next_cue.end - next_cue.start) - 4000) // 20
            score = 10000 + pause_penalty + duration_penalty + tail[0]
            options.append((score, j, [next_cue] + tail[1]))
        if not options:
            return None
        score, _, result = min(options, key=lambda x: (x[0], x[1]))
        return score, result

    result = best(0)
    return result[1] if result else None


def format_time(ms: int) -> str:
    seconds, rem = divmod(ms, 1000)
    minutes, s = divmod(seconds, 60)
    h, m = divmod(minutes, 60)
    return f"{h:02}:{m:02}:{s:02},{rem:03}"


def format_srt(captions: list[Cue]) -> str:
    return "\n\n".join(f"{i}\n{format_time(c.start)} --> {format_time(c.end)}\n" + "\n".join(c.lines)
                     for i, c in enumerate(captions, 1)) + "\n"


def _read_allowed(root: Path, relative: Path) -> tuple[str, str]:
    # Only explicit relative paths from LESSONS; reject symlink escapes, sizes
    # above the configured bound, and invalid UTF-8 before parsing anything.
    root = root.resolve(strict=True)
    path = root / relative
    if path.is_symlink() or path.resolve(strict=True) != path or not path.is_file():
        raise ValueError("unexpected_source_path")
    with path.open("rb") as f:
        data = f.read(MAX_BYTES + 1)
    if len(data) > MAX_BYTES:
        raise ValueError("source_too_large")
    return data.decode("utf-8"), hashlib.sha256(data).hexdigest()


def inspect_lesson(root: Path, lesson_id: str) -> tuple[dict, list[Cue] | None]:
    stem = LESSONS[lesson_id]
    md_path = DIRECTORY / (stem + ".md")
    srt_path = DIRECTORY / (stem + ".srt")
    md, md_hash = _read_allowed(root, md_path)
    srt, srt_hash = _read_allowed(root, srt_path)
    meta, blocks, source_count, rights_pending = parse_lesson(md)
    if meta.get("id") != lesson_id or meta.get("language") != "es-ES":
        raise ValueError("lesson_identity_or_language_mismatch")
    captions = parse_srt(srt)
    issues = [{"cue": i, "start_ms": c.start, "end_ms": c.end, "reasons": readability(c)}
              for i, c in enumerate(captions, 1) if readability(c)]
    proposed: list[Cue] = []
    unfit: list[int] = []
    for i, cue in enumerate(captions, 1):
        new = reflow_cue(cue)
        if new is None:
            unfit.append(i)
        else:
            proposed.extend(new)
    aligned = match_narration(blocks, captions)
    if unfit or not aligned:
        result = None
    else:
        if len(proposed) > MAX_CUES or not match_narration(blocks, proposed):
            raise ValueError("internal_reflow_alignment_failure")
        if any(readability(c) for c in proposed):
            raise ValueError("internal_reflow_readability_failure")
        result = proposed
    record = {
        "lesson": lesson_id,
        "public_repository_inputs": [{"path": str(md_path), "sha256": md_hash},
                                     {"path": str(srt_path), "sha256": srt_hash}],
        "narration_blocks": len(blocks),
        "captions": len(captions),
        "narration_text_and_timeline_match": aligned,
        "max_visible_line_characters": max(len(line) for c in captions for line in c.lines),
        "max_characters_per_second": round(max(len(normalize(c.text))*1000/(c.end-c.start) for c in captions), 2),
        "readability_issue_cues": len(issues),
        "readability_issues": issues,
        "unfit_original_cues": unfit,
        "reflowable_original_cues": len(captions) - len(unfit),
        "reflow_proposal_available": result is not None,
        "proposed_cues": len(result) if result is not None else None,
        "source_https_reference_count": source_count,
        "source_content_verified": False,
        "rights_checklist_pending": rights_pending,
        "rights_verified": False,
        "human_audio_sync_verified": False,
        "editorial_approved": False,
        "publication_authorized": False,
        "owner_review_required": True,
    }
    return record, result


def build_report(root: Path) -> dict:
    records = []
    errors = []
    for lesson_id in LESSONS:
        try:
            record, _ = inspect_lesson(root, lesson_id)
            records.append(record)
        except (OSError, ValueError, UnicodeError, RuntimeError) as exc:
            # Do not expose paths/errors from untrusted input.
            errors.append({"lesson": lesson_id, "error_type": type(exc).__name__})
    return {
        "task": "REGI-022",
        "mode": "offline_internal_review_only",
        "lessons_expected": len(LESSONS),
        "lessons_checked": len(records),
        "caption_issue_cues": sum(r["readability_issue_cues"] for r in records),
        "lessons_with_readability_issues": sum(bool(r["readability_issue_cues"]) for r in records),
        "approval_status": "blocked_by_human_review",
        "source_claims_verified": False,
        "publication_authorized": False,
        "sales_enabled": False,
        "external_actions": False,
        "spending_eur": 0,
        "targets": {"max_line_chars": MAX_LINE, "max_lines": MAX_LINES, "max_cps": MAX_CPS,
                    "min_display_ms": MIN_MS, "max_display_ms": MAX_MS},
        "errors": errors,
        "lessons": records,
    }


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    p.add_argument("--proposal", choices=LESSONS, help="Emit SRT to stdout only; never edit original.")
    a = p.parse_args()
    if a.proposal:
        record, proposal = inspect_lesson(a.root, a.proposal)
        if proposal is None:
            print(json.dumps({"proposal": "blocked", "unfit_original_cues": record["unfit_original_cues"],
                              "narration_text_and_timeline_match": record["narration_text_and_timeline_match"]}))
            return 2
        print(format_srt(proposal), end="")
        return 0
    result = build_report(a.root)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 2 if result["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
