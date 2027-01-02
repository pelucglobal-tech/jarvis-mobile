"""Independent exact corpus gate for the integrated offline CLI and dashboard.

Build expected bytes from pinned curated source records (not from the input
directory or current search result). Dates here establish identity only;
search independently evaluates freshness, including explicitly historic dates.
"""
from __future__ import annotations

from collections import defaultdict
from datetime import timedelta
import hashlib
import os
from pathlib import Path
import stat
import tempfile

import regi026_knowledge_queue as queue
import regi026_knowledge_sources as sources
from regi033_review_cards import canonical_bytes, content_id
from regi061_knowledge_search import _open_directory, search

MAX_FILE = 512_000


def expected_corpus() -> tuple[dict[str, bytes], dict]:
    raw = sources.PUBLIC_SOURCE_JSON.encode("utf-8")
    sha = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if sha != sources.PUBLIC_SOURCE_GIT_BLOB:
        raise ValueError("corpus_blob_mismatch")
    doc = queue.load_document(raw)
    if set(doc) != {"schema_version", "records"} or type(doc["schema_version"]) is not int or doc["schema_version"] != 1:
        raise ValueError("invalid_corpus_schema")
    groups = defaultdict(list)
    identities = set()
    for record in doc["records"]:
        # Validation at observation establishes original content identity, not freshness today.
        row = queue.validate(record, queue.parse_date(record["observed_date"]))
        identity = row["evidence_id"]
        if identity in identities:
            raise ValueError("duplicate_source")
        identities.add(identity)
        for department in row["departments"]:
            card = {"schema_version": 1, "department_id": department, "evidence_id": identity,
                    "source_git_blob": sha,
                    **{field: row[field] for field in ("source_url", "publisher", "title", "claim", "limitation",
                                                       "observed_date", "action", "acceptance", "rights_mode")},
                    "expires_after_utc_date": (queue.parse_date(row["observed_date"]) + timedelta(days=queue.MAX_AGE_DAYS)).isoformat(),
                    "review_status": "pending_review", "owner_review_required": True,
                    "execution_authorized": False, "publication_authorized": False,
                    "external_sources_verified": False}
            groups[department].append({"card_id": content_id(card), **card})
    result = {}
    for department, cards in sorted(groups.items()):
        bundle = {"schema_version": 1, "department_id": department, "source_git_blob": sha,
                  "cards": sorted(cards, key=lambda x: x["card_id"]),
                  "automatic_execution": False, "provider_calls": 0, "external_actions": False}
        identity = content_id(bundle)
        result[f"{department}-{identity}.json"] = canonical_bytes({"bundle_id": identity, **bundle})
    if not result:
        raise ValueError("empty_corpus")
    return result, {"source_count": len(identities), "department_count": len(groups),
                    "card_count": sum(map(len, groups.values()))}


def verify_complete(directory: Path, expected: dict[str, bytes]) -> None:
    fd = _open_directory(Path(directory))
    try:
        if set(os.listdir(fd)) != set(expected):
            raise ValueError("incomplete_or_extra_corpus")
        for name, wanted in expected.items():
            f = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
            with os.fdopen(f, "rb") as stream:
                before = os.fstat(stream.fileno())
                if (not stat.S_ISREG(before.st_mode) or before.st_nlink != 1
                        or before.st_size != len(wanted) or before.st_size > MAX_FILE):
                    raise ValueError("unsafe_or_changed_corpus_file")
                raw = stream.read(len(wanted) + 1)
                after = os.fstat(stream.fileno())
                if (raw != wanted or (before.st_size, before.st_mtime_ns, before.st_ino)
                        != (after.st_size, after.st_mtime_ns, after.st_ino)):
                    raise ValueError("changed_corpus_bytes")
            named = os.stat(name, dir_fd=fd, follow_symlinks=False)
            if (named.st_dev, named.st_ino, named.st_mtime_ns) != (after.st_dev, after.st_ino, after.st_mtime_ns):
                raise ValueError("corpus_file_replaced")
        if set(os.listdir(fd)) != set(expected):
            raise ValueError("corpus_directory_changed")
    finally:
        os.close(fd)


def write_snapshot(directory: Path, expected: dict[str, bytes]) -> None:
    """Only into caller-owned private temporary directory."""
    for name, raw in expected.items():
        with (directory / name).open("xb") as file:
            file.write(raw)


def complete_searches(corpus: Path, queries: list[dict], reference_date=None) -> list[dict]:
    expected, counts = expected_corpus()
    day = reference_date if reference_date is not None else queue.utc_today()
    verify_complete(corpus, expected)
    with tempfile.TemporaryDirectory(prefix="regi088-verified-") as work:
        snapshot = Path(work)
        write_snapshot(snapshot, expected)
        hits = [search(snapshot, q["text"], department=q["department"], limit=q["limit"],
                       as_of=day) for q in queries]
        if reference_date is None:
            for hit in hits:
                hit["date_mode"] = "live_utc"
        verify_complete(snapshot, expected)
    verify_complete(corpus, expected)
    for hit in hits:
        if (hit["complete_corpus"] is not True or hit["loaded_card_count"] != counts["card_count"]
                or hit["loaded_department_count"] != counts["department_count"]
                or hit["expected_department_count"] != counts["department_count"]):
            raise ValueError("incomplete_search_result")
    return hits


def verify_recorded_searches(knowledge: dict, request: dict) -> tuple[str, str]:
    """Recompute every stored query from exact corpus bytes at its recorded date.

    Historical mode is never relabelled as live. 'live_utc' refers only to the
    reported generation date and is not an independently authenticated clock.
    """
    expected, counts = expected_corpus()
    hits = knowledge["queries"]
    queries = request["queries"]
    if len(hits) != len(queries) or not hits:
        raise ValueError("query_count_mismatch")
    if knowledge.get("source_corpus") != "REGI-033" or knowledge.get("automatic_application") is not False:
        raise ValueError("invalid_knowledge_scope")
    modes = {h["date_mode"] for h in hits}
    dates = {h["as_of_utc_date"] for h in hits}
    if len(modes) != 1 or len(dates) != 1 or not modes <= {"live_utc", "explicit_reference_date"}:
        raise ValueError("mixed_or_invalid_dates")
    mode = next(iter(modes))
    day = queue.parse_date(next(iter(dates)))
    if mode == "live_utc" and day > queue.utc_today():
        raise ValueError("future_recorded_live_date")
    with tempfile.TemporaryDirectory(prefix="regi088-replay-") as work:
        snapshot = Path(work)
        write_snapshot(snapshot, expected)
        for q, hit in zip(queries, hits):
            replay = search(snapshot, q["text"], department=q["department"], limit=q["limit"], as_of=day)
            replay["date_mode"] = mode
            if (canonical_bytes(replay) != canonical_bytes(hit)
                    or replay["complete_corpus"] is not True
                    or replay["loaded_card_count"] != counts["card_count"]
                    or replay["loaded_department_count"] != counts["department_count"]):
                raise ValueError("recorded_search_mismatch")
        verify_complete(snapshot, expected)
    return mode, day.isoformat()
