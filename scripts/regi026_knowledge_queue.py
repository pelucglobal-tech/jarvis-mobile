#!/usr/bin/env python3
"""REGI-026 bounded evidence queue, adapted from the reviewed REGI-006 source.

Offline only. A candidate is always pending human review; no automatic execution,
provider calls, publication or cloud sync is authorized by this module.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit

MAX_BYTES = 256 * 1024
MAX_RECORDS = 100
MAX_DEPTH = 12
MAX_AGE_DAYS = 90
ELIGIBLE = {f"D{i:02}" for i in range(1, 43)} - {"D13"}
# This first pilot limits provenance to these verified official documentation sites.
# New domains require a human-reviewed code change; this is not a network allowlist.
ALLOWED_HOSTS = {
    "developer.mozilla.org", "docs.github.com", "www.w3.org",
    "docs.python.org", "cheatsheetseries.owasp.org",
}
FIELDS = {
    "source_url", "publisher", "title", "observed_date", "source_status",
    "rights_mode", "claim", "limitation", "departments", "action", "acceptance",
}
TEXT_FIELDS = {
    "publisher": 100, "title": 180, "claim": 480, "limitation": 480,
    "action": 480, "acceptance": 480,
}
# Conservative tripwires only. Curators must exclude all personal/secret data.
SECRET_MARKERS = re.compile(
    r"(?i)(?:\b(?:password|contrase(?:ñ|n)a|api[_ -]?key|token|secret|secreto)"
    r"\s*[:=]|-----BEGIN [A-Z ]*PRIVATE KEY-----|\bBearer\s+\S+|"
    r"\b(?:ghp_|github_pat_|sk-)[A-Za-z0-9_-]{10,}|"
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b)"
)


# Prefix patterns need no word boundary: a credential may appear after ordinary
# path characters. Conservative tripwires are not a guarantee of anonymization.
SECRET_PREFIXES = re.compile(
    r"(?i)(?:gh[pousr]_|github_pat_|sk-|AIza|AKIA|ASIA|xox[baprs]-)[A-Za-z0-9_-]{10,}"
)
SECRET_PATH_SEGMENT = re.compile(
    r"(?i)(?:password|contrase(?:ñ|n)a|token|secret|secreto|api[_-]?key|credential)s?"
)
JWT_MARKER = re.compile(r"[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}")


def has_sensitive_marker(value: str) -> bool:
    return bool(SECRET_MARKERS.search(value) or SECRET_PREFIXES.search(value) or JWT_MARKER.search(value))


def plain(value: object, max_len: int) -> str:
    if not isinstance(value, str) or not value.strip() or len(value) > max_len:
        raise ValueError("invalid_text")
    if any(unicodedata.category(c).startswith("C") for c in value):
        raise ValueError("invalid_text")
    if has_sensitive_marker(value):
        raise ValueError("possible_sensitive_data")
    return " ".join(unicodedata.normalize("NFC", value).split())


def canonical_url(value: object) -> str:
    # No credentials, ports, fragments, query strings, percent-encoding or
    # non-ASCII authority/path; no network access is performed.
    if not isinstance(value, str) or len(value) > 500:
        raise ValueError("invalid_source_url")
    if not re.fullmatch(r"https://[A-Za-z0-9.-]+/[A-Za-z0-9._~/-]+/?", value):
        raise ValueError("invalid_source_url")
    parsed = urlsplit(value)
    if parsed.hostname not in ALLOWED_HOSTS or parsed.netloc.lower() != parsed.hostname:
        raise ValueError("unapproved_source_host")
    if any(p in (".", "..") for p in parsed.path.split("/")) or "//" in parsed.path:
        raise ValueError("invalid_source_path")
    if has_sensitive_marker(parsed.path) or any(SECRET_PATH_SEGMENT.fullmatch(p) for p in parsed.path.split('/')):
        raise ValueError("possible_sensitive_data")
    return f"https://{parsed.hostname}{parsed.path.rstrip('/')}"


def parse_date(value: object) -> date:
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("invalid_date")
    return date.fromisoformat(value)


def validate(record: object, as_of: date) -> dict:
    if not isinstance(record, dict) or set(record) != FIELDS:
        raise ValueError("invalid_record_fields")
    if record["source_status"] != "observed_public":
        raise ValueError("source_not_observed")
    # Only independently written paraphrases and pointers, no copied assets,
    # excerpts, license grants or assumptions of rights from public availability.
    if record["rights_mode"] != "reference_only_no_copy":
        raise ValueError("rights_not_cleared_for_reference")
    src = canonical_url(record["source_url"])
    observed = parse_date(record["observed_date"])
    elapsed = (as_of - observed).days
    if elapsed < 0:
        raise ValueError("future_observation")
    if elapsed > MAX_AGE_DAYS:
        raise ValueError("stale_observation")
    depts = record["departments"]
    if (
        not isinstance(depts, list) or not 1 <= len(depts) <= 8
        or any(not isinstance(d, str) or d not in ELIGIBLE for d in depts)
        or len(set(depts)) != len(depts)
    ):
        raise ValueError("invalid_or_excluded_department")
    normalized = {key: plain(record[key], limit) for key, limit in TEXT_FIELDS.items()}
    distinct = {normalized[k].casefold() for k in ("claim", "limitation", "action", "acceptance")}
    if len(distinct) != 4:
        raise ValueError("nonactionable_repeated_text")
    key = hashlib.sha256(
        (src + "\n" + normalized["claim"].casefold()).encode("utf-8")
    ).hexdigest()
    return {
        "evidence_id": key,
        "source_url": src,
        "observed_date": observed.isoformat(),
        "source_status": "observed_public",
        "rights_mode": "reference_only_no_copy",
        "departments": sorted(depts),
        **normalized,
        "review_status": "pending_review",
        "auto_applied": False,
        "execution_authorized": False,
        "publication_authorized": False,
    }


def build_queue(document: object, as_of: date) -> dict:
    if (not isinstance(document, dict) or set(document) != {"schema_version", "records"}
        or type(document["schema_version"]) is not int or document["schema_version"] != 1
        or not isinstance(document["records"], list)
        or not 1 <= len(document["records"]) <= MAX_RECORDS):
        raise ValueError("invalid_input_envelope")
    candidates_by_id = {}
    rejected, duplicates, conflicts = [], [], set()
    for i, record in enumerate(document["records"], 1):
        try:
            item = validate(record, as_of)
        except ValueError as exc:
            # Standardized errors only; never echo rejected contents.
            allowed = {
                "invalid_record_fields", "source_not_observed", "rights_not_cleared_for_reference",
                "invalid_source_url", "unapproved_source_host", "invalid_source_path",
                "invalid_date", "future_observation", "stale_observation",
                "invalid_or_excluded_department", "invalid_text",
                "possible_sensitive_data", "nonactionable_repeated_text",
            }
            rejected.append({"row": i, "reason": str(exc) if str(exc) in allowed else "invalid_date"})
            continue
        key = item["evidence_id"]
        if key in conflicts:
            rejected.append({"row": i, "reason": "conflicting_duplicate"})
            continue
        if key in candidates_by_id:
            previous, original_row = candidates_by_id[key]
            if previous == item:
                duplicates.append({"row": i, "original_row": original_row})
            else:
                # Conflicting duplicate is ambiguous; quarantine all versions.
                del candidates_by_id[key]
                conflicts.add(key)
                rejected.extend([{"row": original_row, "reason": "conflicting_duplicate"},
                                 {"row": i, "reason": "conflicting_duplicate"}])
                rejected.extend({"row": d["row"], "reason": "conflicting_duplicate"}
                                for d in duplicates if d["original_row"] == original_row)
                duplicates = [d for d in duplicates if d["original_row"] != original_row]
            continue
        candidates_by_id[key] = (item, i)
    candidates = sorted((v[0] for v in candidates_by_id.values()), key=lambda e: e["evidence_id"])
    queues = {}
    for item in candidates:
        for dept in item["departments"]:
            queues.setdefault(dept, []).append(item["evidence_id"])
    return {
        "schema_version": 1, "as_of": as_of.isoformat(), "input_count": len(document["records"]),
        "candidate_count": len(candidates), "duplicate_count": len(duplicates),
        "rejected_count": len(rejected), "review_queues": dict(sorted(queues.items())),
        "candidates": candidates, "duplicates": duplicates, "rejected": rejected,
        "automatic_execution": False, "provider_calls": 0, "external_actions": False,
        "rights_note": "Reference only; not a copyright license or approval to reproduce assets.",
    }


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate_json_key")
        result[key] = value
    return result


def utc_today() -> date:
    return datetime.now(timezone.utc).date()


def _reject_float(_):
    raise ValueError("unexpected_float")


def _reject_constant(_):
    raise ValueError("nonfinite_json")


def load_document(raw: bytes) -> dict:
    if not isinstance(raw, bytes):
        raise ValueError("input_not_bytes")
    if len(raw) > MAX_BYTES:
        raise ValueError("input_too_large")
    decoded = raw.decode("utf-8")
    # Scan before entering the recursive JSON decoder. Only unquoted braces
    # affect depth; escaped quotes must not terminate a string early.
    depth = 0
    in_string = False
    escaped = False
    for ch in decoded:
        if in_string:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_string = False
        elif ch == '"':
            in_string = True
        elif ch in "[{":
            depth += 1
            if depth > MAX_DEPTH:
                raise ValueError("input_too_deep")
        elif ch in "]}":
            depth -= 1
            if depth < 0:
                raise ValueError("invalid_json_brackets")
    try:
        return json.loads(decoded, object_pairs_hook=unique_pairs,
                          parse_constant=_reject_constant, parse_float=_reject_float)
    except RecursionError:
        raise ValueError("input_too_deep") from None


def read_input(path: Path):
    with path.open("rb") as handle:
        raw = handle.read(MAX_BYTES + 1)
    return load_document(raw)


def build_public_review_queue() -> dict:
    """Live UTC evaluation of the curated corpus; does not fetch or persist data."""
    from regi026_knowledge_sources import PUBLIC_SOURCE_JSON, PUBLIC_SOURCE_GIT_BLOB
    raw = PUBLIC_SOURCE_JSON.encode("utf-8")
    sha = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if sha != PUBLIC_SOURCE_GIT_BLOB:
        raise ValueError("source_blob_mismatch")
    result = build_queue(load_document(raw), utc_today())
    result["evaluation_mode"] = "utc_live"
    result["source_git_blob"] = sha
    return result


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--as-of", help="YYYY-MM-DD, only with --replay")
    parser.add_argument("--replay", action="store_true", help="Historical fixture/replay; never use as live freshness evidence")
    args = parser.parse_args(argv)
    try:
        # Never overwrite source/output; create a fresh output for each review run.
        if args.input.resolve() == args.output.resolve():
            raise ValueError("same_input_output")
        if bool(args.as_of) != args.replay:
            raise ValueError("explicit_replay_required")
        as_of = parse_date(args.as_of) if args.replay else utc_today()
        result = build_queue(read_input(args.input), as_of)
        result["evaluation_mode"] = "historical_replay" if args.replay else "utc_live"
        with args.output.open("x", encoding="utf-8") as file:
            file.write(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
        print(f"Candidates: {result['candidate_count']}; duplicates: {result['duplicate_count']}; "
              f"rejected: {result['rejected_count']}; review queues: {len(result['review_queues'])}")
        return 2 if result["rejected_count"] else 0
    except (OSError, ValueError, UnicodeError, RecursionError):
        print("REGI-026: invalid input or output unavailable; no execution authorized", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
