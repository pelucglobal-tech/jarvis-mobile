"""Read-only, offline REGI-029 checks over explicitly allowed public drafts.

Passing checks mean the technical draft review ran and approval gates are
closed, never that a lesson is approved, audio-synced or ready to publish.
Details contain only counts and fixed finding codes, not document excerpts,
paths, URLs or exception text.
"""
from pathlib import Path
import re
from urllib.parse import urlsplit

from regi022_lesson_review import (
    DIRECTORY, LESSONS, MAX_CPS, _read_allowed, match_narration,
    normalize, parse_lesson, parse_srt, readability,
)

SUBTITLE_INPUTS = (
    ("AULA-025", Path("governance/REGI_022_AULA025_PROPUESTA.md"),
     Path("governance/REGI_022_AULA025_PROPUESTA.srt")),
    ("AULA-026", DIRECTORY / (LESSONS["AULA-026"] + ".md"),
     Path("governance/REGI_022_AULA026_PROPUESTA.srt")),
    ("AULA-027", DIRECTORY / (LESSONS["AULA-027"] + ".md"),
     DIRECTORY / (LESSONS["AULA-027"] + ".srt")),
)
SOURCE_MINIMUM = {"AULA-025": 2, "AULA-026": 2, "AULA-027": 4}


def _local_read(root, relative):
    root = Path(root)
    if root.is_symlink():
        raise ValueError("unexpected_source_path")
    # REGI-022 enforces a resolved, regular, non-symlink file and max size.
    return _read_allowed(root, relative)[0]


def _identity(meta, lesson):
    return meta.get("id") == lesson and meta.get("language") == "es-ES"


def subtitle_review(root):
    checks = dict.fromkeys((
        "subtitle_sources_readable", "subtitle_timing_text_match",
        "subtitle_readability",
    ), False)
    detail = {
        "lessons_expected": len(SUBTITLE_INPUTS), "lessons_checked": 0,
        "cue_count": 0, "proposal_cue_count": 0,
        "retained_original_cue_count": 0, "narration_blocks": 0,
        "aligned_lessons": 0, "readable_lessons": 0,
        "readability_issue_cues": 0, "overdense_narration_blocks": 0,
        "finding_codes": ["HUMAN_AUDIO_SYNC_NOT_VERIFIED"],
    }
    for lesson, md_path, srt_path in SUBTITLE_INPUTS:
        try:
            meta, blocks, _, _ = parse_lesson(_local_read(root, md_path))
            if not _identity(meta, lesson):
                raise ValueError("identity_mismatch")
            captions = parse_srt(_local_read(root, srt_path))
        except (OSError, RuntimeError, UnicodeError, ValueError):
            detail["finding_codes"].append(lesson + ":DRAFT_INVALID_OR_UNREADABLE")
            continue
        detail["lessons_checked"] += 1
        detail["cue_count"] += len(captions)
        key = "retained_original_cue_count" if lesson == "AULA-027" else "proposal_cue_count"
        detail[key] += len(captions)
        detail["narration_blocks"] += len(blocks)
        if match_narration(blocks, captions):
            detail["aligned_lessons"] += 1
        else:
            detail["finding_codes"].append(lesson + ":TIMING_OR_TEXT_MISMATCH")
        issues = sum(bool(readability(c)) for c in captions)
        detail["readability_issue_cues"] += issues
        dense = sum(len(normalize(b.text)) * 1000 > MAX_CPS * (b.end - b.start)
                    for b in blocks)
        detail["overdense_narration_blocks"] += dense
        if issues or dense:
            detail["finding_codes"].append(lesson + ":READABILITY_ISSUES")
        else:
            detail["readable_lessons"] += 1
    total = len(SUBTITLE_INPUTS)
    checks["subtitle_sources_readable"] = detail["lessons_checked"] == total
    checks["subtitle_timing_text_match"] = detail["aligned_lessons"] == total
    checks["subtitle_readability"] = detail["readable_lessons"] == total
    return checks, detail


def _reference_count(md):
    # Count structurally plausible declared HTTPS references only. Never fetch.
    section = md.split("## Fuentes y control de afirmaciones", 1)[1]
    section = section.split("## Revisión editorial pendiente", 1)[0]
    valid = set()
    for raw in re.findall(r"https://[^\s<>()]+", section):
        value = raw.rstrip(".,;:!?")
        try:
            url = urlsplit(value)
            if (url.scheme == "https" and url.hostname and "." in url.hostname
                    and url.username is None and url.password is None
                    and url.path and url.path != "/"):
                valid.add(value)
        except ValueError:
            continue
    return len(valid)


def _pending_owner(md):
    lines = md.split("## Revisión editorial pendiente", 1)[1].splitlines()
    return any(line.strip().startswith("- [ ]")
               and "aprob" in line.lower()
               and ("public" in line.lower() or "vend" in line.lower()
                    or "comercial" in line.lower())
               for line in lines)


def _known_findings(lesson, blocks):
    # Evaluate live original narration, not the historical evidence JSON.
    narration = normalize(" ".join(b.text for b in blocks))
    codes = []
    if lesson == "AULA-025":
        block = blocks[3]
        if len(normalize(block.text)) * 1000 > MAX_CPS * (block.end - block.start):
            codes.append("AULA-025:ORIGINAL_CUE4_OVERDENSE")
        if "Límites aclara" in narration:
            codes.append("AULA-025:ORIGINAL_CONCORDANCE_PENDING")
    elif lesson == "AULA-026" and "Los proveedores también deben ofrecer" in narration:
        codes.append("AULA-026:CATEGORICAL_PROVIDER_CLAIM_PENDING")
    elif lesson == "AULA-027" and "No hace falta publicar esos datos" in narration:
        codes.append("AULA-027:DATA_UPLOAD_DISTINCTION_PENDING")
    return codes


def editorial_review(root):
    checks = dict.fromkeys((
        "editorial_sources_readable", "editorial_metadata_closed",
        "editorial_source_references_present",
        "editorial_rights_and_owner_review_pending",
        "editorial_known_findings_reported",
    ), False)
    detail = {
        "lessons_expected": len(LESSONS), "source_files_read": 0,
        "lessons_checked": 0, "closed_metadata_lessons": 0,
        "source_https_reference_count": 0, "reference_sufficient_lessons": 0,
        "rights_and_owner_pending_lessons": 0, "known_unresolved_findings": 0,
        "finding_codes": ["SOURCE_CONTENT_NOT_VERIFIED", "RIGHTS_NOT_VERIFIED",
                          "HUMAN_EDITORIAL_APPROVAL_PENDING",
                          "PUBLICATION_NOT_AUTHORIZED_BY_REVIEW"],
    }
    for lesson, stem in LESSONS.items():
        try:
            md = _local_read(root, DIRECTORY / (stem + ".md"))
            detail["source_files_read"] += 1
            meta, blocks, _, rights_pending = parse_lesson(md)
            if not _identity(meta, lesson):
                raise ValueError("identity_mismatch")
        except (OSError, RuntimeError, UnicodeError, ValueError):
            detail["finding_codes"].append(lesson + ":METADATA_OR_SOURCE_INVALID")
            continue
        detail["lessons_checked"] += 1
        # REGI-022 parse_lesson validates closed sales/publication, zero cost,
        # owner-review gate and block structure. Also check declared word count.
        try:
            word_count_ok = int(meta.get("narration_word_count", "")) == sum(
                len(b.text.split()) for b in blocks
            )
        except ValueError:
            word_count_ok = False
        if word_count_ok:
            detail["closed_metadata_lessons"] += 1
        else:
            detail["finding_codes"].append(lesson + ":METADATA_WORD_COUNT_MISMATCH")
        refs = _reference_count(md)
        detail["source_https_reference_count"] += refs
        if refs >= SOURCE_MINIMUM[lesson]:
            detail["reference_sufficient_lessons"] += 1
        else:
            detail["finding_codes"].append(lesson + ":SOURCE_REFERENCES_INSUFFICIENT")
        if rights_pending and _pending_owner(md):
            detail["rights_and_owner_pending_lessons"] += 1
        else:
            detail["finding_codes"].append(lesson + ":HUMAN_REVIEW_GATE_MISSING")
        codes = _known_findings(lesson, blocks)
        detail["known_unresolved_findings"] += len(codes)
        detail["finding_codes"].extend(codes)
    total = len(LESSONS)
    checks["editorial_sources_readable"] = detail["source_files_read"] == total
    checks["editorial_metadata_closed"] = detail["closed_metadata_lessons"] == total
    checks["editorial_source_references_present"] = detail["reference_sufficient_lessons"] == total
    checks["editorial_rights_and_owner_review_pending"] = detail["rights_and_owner_pending_lessons"] == total
    # True means the checks reported observed findings (including open ones).
    checks["editorial_known_findings_reported"] = detail["lessons_checked"] == total
    return checks, detail
