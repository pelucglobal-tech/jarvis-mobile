#!/usr/bin/env python3
"""Read-only lexical search over local REGI-033 bundles; no inference or network."""
from __future__ import annotations

import argparse
from datetime import date, datetime, timedelta, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata

import regi026_knowledge_queue as queue
import regi026_knowledge_sources as sources
from regi033_review_cards import canonical_bytes, content_id

MAX_FILE_BYTES = 256 * 1024
MAX_BUNDLES = 42
MAX_RESULTS = 25
BUNDLE_NAME = re.compile(r"(D\d{2})-([a-f0-9]{64})\.json")
TEXT_FIELDS = {
    "title": 6, "claim": 4, "publisher": 3, "action": 2,
    "acceptance": 2, "limitation": 1,
}
CARD_FIELDS = {
    "schema_version", "department_id", "evidence_id", "source_git_blob",
    "source_url", "publisher", "title", "claim", "limitation", "observed_date",
    "action", "acceptance", "rights_mode", "expires_after_utc_date", "review_status",
    "owner_review_required", "execution_authorized", "publication_authorized",
    "external_sources_verified", "card_id",
}
BUNDLE_FIELDS = {
    "schema_version", "department_id", "source_git_blob", "cards", "bundle_id",
    "automatic_execution", "provider_calls", "external_actions",
}
STOP_WORDS = set("a al con de del el en es la las lo los o para por que se un una y".split())


def tokenize(value: str) -> set[str]:
    without_accents = "".join(
        c for c in unicodedata.normalize("NFKD", value.casefold())
        if not unicodedata.combining(c)
    )
    return set(re.findall(r"[^\W_]+", without_accents))


def query_terms(query: object) -> tuple[str, ...]:
    cleaned = queue.plain(query, 160)
    terms = tokenize(cleaned) - STOP_WORDS
    if not terms or len(terms) > 10 or any(len(term) > 60 for term in terms):
        raise ValueError("invalid_query")
    return tuple(sorted(terms))


def _known_sources() -> dict[str, dict]:
    raw = sources.PUBLIC_SOURCE_JSON.encode("utf-8")
    sha = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if sha != sources.PUBLIC_SOURCE_GIT_BLOB:
        raise ValueError("corpus_blob_mismatch")
    document = queue.load_document(raw)
    if set(document) != {"schema_version", "records"} or document["schema_version"] != 1:
        raise ValueError("unsupported_corpus")
    # Validate each record at its recorded observation, not today: expiration
    # is intentionally evaluated for search, and must not hide old references.
    known = {}
    for record in document["records"]:
        row = queue.validate(record, queue.parse_date(record["observed_date"]))
        if row["evidence_id"] in known:
            raise ValueError("duplicate_source")
        known[row["evidence_id"]] = row
    if not known:
        raise ValueError("empty_source_corpus")
    return known


def _check_identity(value: dict, key: str) -> None:
    content = {k: v for k, v in value.items() if k != key}
    if value[key] != content_id(content):
        raise ValueError("identity_mismatch")


def _checked_card(card: object, department: str, known: dict[str, dict]) -> dict:
    if not isinstance(card, dict) or set(card) != CARD_FIELDS:
        raise ValueError("invalid_card_fields")
    if type(card["schema_version"]) is not int or card["schema_version"] != 1:
        raise ValueError("invalid_card_version")
    _check_identity(card, "card_id")
    row = known.get(card["evidence_id"])
    if row is None or department not in row["departments"] or card["department_id"] != department:
        raise ValueError("unknown_or_misrouted_evidence")
    if card["source_git_blob"] != sources.PUBLIC_SOURCE_GIT_BLOB:
        raise ValueError("invalid_source_blob")
    if (
        card["review_status"] != "pending_review"
        or card["owner_review_required"] is not True
        or any(card[flag] is not False for flag in (
            "execution_authorized", "publication_authorized", "external_sources_verified"
        ))
    ):
        raise ValueError("unsafe_review_flags")
    for field in ("source_url", "publisher", "title", "claim", "limitation",
                  "observed_date", "action", "acceptance", "rights_mode"):
        if card[field] != row[field]:
            raise ValueError("card_source_mismatch")
    expires = (queue.parse_date(row["observed_date"]) + timedelta(days=queue.MAX_AGE_DAYS)).isoformat()
    if card["expires_after_utc_date"] != expires:
        raise ValueError("invalid_expiration")
    return card


def _checked_bundle(bundle: object, name: str, known: dict[str, dict]) -> list[dict]:
    match = BUNDLE_NAME.fullmatch(name)
    if not match or not isinstance(bundle, dict) or set(bundle) != BUNDLE_FIELDS:
        raise ValueError("invalid_bundle")
    department, filename_id = match.groups()
    if (
        department not in queue.ELIGIBLE or bundle["department_id"] != department
        or bundle["bundle_id"] != filename_id
        or type(bundle["schema_version"]) is not int or bundle["schema_version"] != 1
        or bundle["source_git_blob"] != sources.PUBLIC_SOURCE_GIT_BLOB
        or bundle["automatic_execution"] is not False
        or type(bundle["provider_calls"]) is not int or bundle["provider_calls"] != 0
        or bundle["external_actions"] is not False
        or not isinstance(bundle["cards"], list)
        or not 1 <= len(bundle["cards"]) <= len(known)
    ):
        raise ValueError("unsafe_bundle")
    _check_identity(bundle, "bundle_id")
    cards = [_checked_card(card, department, known) for card in bundle["cards"]]
    expected = {identity for identity, row in known.items() if department in row["departments"]}
    actual = [card["evidence_id"] for card in cards]
    if len(actual) != len(set(actual)) or set(actual) != expected:
        raise ValueError("incomplete_or_duplicate_bundle")
    return cards


def _open_directory(path: Path) -> int:
    absolute = path.absolute()
    if ".." in absolute.parts:
        raise ValueError("unsafe_directory")
    flags = os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW
    descriptor = os.open(absolute.anchor, flags)
    try:
        for component in absolute.parts[1:]:
            next_descriptor = os.open(component, flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = next_descriptor
        return descriptor
    except BaseException:
        os.close(descriptor)
        raise


def _read_bundle(fd: int, name: str) -> object:
    file_fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    with os.fdopen(file_fd, "rb") as handle:
        info = os.fstat(handle.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_size > MAX_FILE_BYTES:
            raise ValueError("unsafe_bundle_file")
        raw = handle.read(MAX_FILE_BYTES + 1)
    if len(raw) > MAX_FILE_BYTES:
        raise ValueError("oversized_bundle")
    bundle = json.loads(raw.decode("utf-8"), object_pairs_hook=queue.unique_pairs,
                        parse_float=queue._reject_float, parse_constant=queue._reject_constant)
    # Producer writes canonical UTF-8 bytes. Reject other encodings or changes.
    if canonical_bytes(bundle) != raw:
        raise ValueError("noncanonical_bundle")
    return bundle


def load_cards(directory: Path) -> tuple[list[dict], int]:
    known = _known_sources()
    expected_departments = {dept for row in known.values() for dept in row["departments"]}
    fd = _open_directory(directory)
    try:
        names = sorted(os.listdir(fd))
        if not 1 <= len(names) <= MAX_BUNDLES:
            raise ValueError("invalid_bundle_count")
        departments = set()
        cards = []
        for name in names:
            match = BUNDLE_NAME.fullmatch(name)
            if not match or match[1] in departments:
                raise ValueError("unexpected_or_duplicate_bundle")
            departments.add(match[1])
            cards.extend(_checked_bundle(_read_bundle(fd, name), name, known))
        if set(os.listdir(fd)) != set(names):
            raise ValueError("directory_changed")
    finally:
        os.close(fd)
    return cards, len(expected_departments)


def search(directory: Path, query: str, *, department: str | None = None,
           as_of: date | None = None, include_expired: bool = False,
           limit: int = 10) -> dict:
    terms = set(query_terms(query))
    if department is not None and department not in queue.ELIGIBLE:
        raise ValueError("invalid_department")
    if type(limit) is not int or not 1 <= limit <= MAX_RESULTS:
        raise ValueError("invalid_limit")
    if type(include_expired) is not bool:
        raise ValueError("invalid_expiration_filter")
    explicit_date = as_of is not None
    if as_of is None:
        as_of = datetime.now(timezone.utc).date()
    if type(as_of) is not date:
        raise ValueError("invalid_evaluation_date")
    cards, expected_departments = load_cards(directory)
    departments = {card["department_id"] for card in cards}
    if any(queue.parse_date(card["observed_date"]) > as_of for card in cards):
        raise ValueError("future_observation")
    scoped = [card for card in cards if department is None or card["department_id"] == department]
    expired_count = sum(queue.parse_date(card["expires_after_utc_date"]) < as_of for card in scoped)
    by_evidence = {}
    for card in scoped:
        expired = queue.parse_date(card["expires_after_utc_date"]) < as_of
        if expired and not include_expired:
            continue
        matching_fields = {
            field: terms & tokenize(card[field]) for field in TEXT_FIELDS
        }
        if set().union(*matching_fields.values()) != terms:
            continue
        score = sum(TEXT_FIELDS[field] * len(matches) for field, matches in matching_fields.items())
        key = card["evidence_id"]
        if key not in by_evidence:
            by_evidence[key] = {
                "evidence_id": key,
                "score": score,
                "matched_fields": sorted(field for field, matches in matching_fields.items() if matches),
                "department_ids": [],
                "card_ids": [],
                **{field: card[field] for field in (
                    "source_url", "publisher", "title", "observed_date", "expires_after_utc_date",
                    "claim", "limitation", "action", "acceptance", "review_status", "rights_mode",
                    "owner_review_required", "external_sources_verified",
                )},
                "freshness": "expired_reference_only" if expired else "within_review_window",
                "execution_authorized": False,
                "publication_authorized": False,
            }
        result = by_evidence[key]
        result["department_ids"].append(card["department_id"])
        result["card_ids"].append(card["card_id"])
    results = sorted(by_evidence.values(), key=lambda row: (
        row["freshness"] == "expired_reference_only", -row["score"], row["evidence_id"]
    ))
    for result in results:
        result["department_ids"].sort()
        result["card_ids"].sort()
    return {
        "mode": "offline_lexical_search",
        "as_of_utc_date": as_of.isoformat(),
        "date_mode": "explicit_reference_date" if explicit_date else "live_utc",
        "department_filter": department,
        "loaded_card_count": len(cards),
        "loaded_department_count": len(departments),
        "expected_department_count": expected_departments,
        "complete_corpus": len(departments) == expected_departments,
        "scoped_card_count": len(scoped),
        "expired_scoped_card_count": expired_count,
        "expired_included": include_expired,
        "match_count": len(results),
        "returned_count": min(len(results), limit),
        "results": results[:limit],
        "external_sources_verified": False,
        "automatic_execution": False,
        "note": "Recorded references only; no new facts, authorization or application. Human review required.",
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path, help="dedicated REGI-033 bundle directory")
    parser.add_argument("query", help="lexical keywords; all significant words must match")
    parser.add_argument("--department", help="e.g. D31")
    parser.add_argument("--as-of", help="explicit UTC reference date YYYY-MM-DD; default current UTC")
    parser.add_argument("--include-expired", action="store_true", help="label expired references; not revalidate")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args(argv)
    try:
        report = search(args.directory, args.query, department=args.department,
                        as_of=queue.parse_date(args.as_of) if args.as_of is not None else None,
                        include_expired=args.include_expired, limit=args.limit)
        print(json.dumps(report, ensure_ascii=False, sort_keys=True))
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, RecursionError, AttributeError):
        print("REGI-061: invalid or unsafe input; no source or action authorized", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
