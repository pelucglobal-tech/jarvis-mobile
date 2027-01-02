#!/usr/bin/env python3
"""Materialize immutable, pending offline review cards for the curated corpus.

No network, provider calls, publication, task execution or memory mutation.
"""
from __future__ import annotations

import argparse
from datetime import timedelta
import hashlib
import json
import os
from pathlib import Path
import secrets
import stat
import sys

import regi026_knowledge_queue as queue
import regi026_knowledge_sources as sources


def canonical_bytes(value: object) -> bytes:
    return (json.dumps(value, ensure_ascii=False, sort_keys=True,
                       separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def content_id(value: object) -> str:
    return hashlib.sha256(canonical_bytes(value)).hexdigest()


def build_review_cards() -> dict[str, dict]:
    """Fail closed unless live output exactly reconciles with the curated corpus."""
    before = queue.utc_today()
    raw = sources.PUBLIC_SOURCE_JSON.encode("utf-8")
    sha = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    if sha != sources.PUBLIC_SOURCE_GIT_BLOB:
        raise ValueError("source_blob_mismatch")
    live = queue.build_public_review_queue()
    after = queue.utc_today()
    as_of = queue.parse_date(live["as_of"])
    if not before <= as_of <= after:
        raise ValueError("not_live")
    expected = queue.build_queue(queue.load_document(raw), as_of)
    expected.update(evaluation_mode="utc_live", source_git_blob=sha)
    # Strict equality on canonical bytes, including Boolean vs integer distinctions.
    if canonical_bytes(live) != canonical_bytes(expected):
        raise ValueError("queue_does_not_reconcile")
    if live["rejected_count"] or live["duplicate_count"] or not live["candidates"]:
        raise ValueError("queue_requires_curation")
    candidates = {row["evidence_id"]: row for row in live["candidates"]}
    if len(candidates) != len(live["candidates"]):
        raise ValueError("duplicate_evidence_id")
    routed = set()
    result = {}
    for department, identities in sorted(live["review_queues"].items()):
        if department not in queue.ELIGIBLE or department == "D13":
            raise ValueError("excluded_department")
        cards = []
        for identity in identities:
            row = candidates[identity]
            pair = (department, identity)
            if (pair in routed or department not in row["departments"]
                    or row["review_status"] != "pending_review"
                    or row["rights_mode"] != "reference_only_no_copy"
                    or any(row[flag] is not False for flag in (
                        "auto_applied", "execution_authorized", "publication_authorized"))):
                raise ValueError("unsafe_or_duplicate_route")
            routed.add(pair)
            card = {
                "schema_version": 1,
                "department_id": department,
                "evidence_id": identity,
                "source_git_blob": sha,
                **{key: row[key] for key in ("source_url", "publisher", "title",
                                            "claim", "limitation", "observed_date",
                                            "action", "acceptance", "rights_mode")},
                "expires_after_utc_date": (
                    queue.parse_date(row["observed_date"]) + timedelta(days=queue.MAX_AGE_DAYS)
                ).isoformat(),
                "review_status": "pending_review",
                "owner_review_required": True,
                "execution_authorized": False,
                "publication_authorized": False,
                "external_sources_verified": False,
            }
            cards.append({"card_id": content_id(card), **card})
        bundle = {"schema_version": 1, "department_id": department,
                  "source_git_blob": sha, "cards": sorted(cards, key=lambda row: row["card_id"]),
                  "automatic_execution": False, "provider_calls": 0, "external_actions": False}
        result[department] = {"bundle_id": content_id(bundle), **bundle}
    if routed != {(dept, identity) for identity, row in candidates.items() for dept in row["departments"]}:
        raise ValueError("routes_incomplete")
    return result


def _open_directory(path: Path) -> int:
    # Traverse using no-follow directory descriptors. Reject '..' instead of
    # resolving it, and reject symlinks in any path component.
    absolute = path.absolute()
    if ".." in absolute.parts:
        raise ValueError("unsafe_output_path")
    flags = os.O_DIRECTORY | os.O_RDONLY | os.O_NOFOLLOW
    fd = os.open(absolute.anchor, flags)
    try:
        for component in absolute.parts[1:]:
            next_fd = os.open(component, flags, dir_fd=fd)
            os.close(fd)
            fd = next_fd
        return fd
    except BaseException:
        os.close(fd)
        raise


def _existing_matches(fd: int, name: str, raw: bytes) -> bool:
    try:
        file_fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    except FileNotFoundError:
        return False
    with os.fdopen(file_fd, "rb") as handle:
        if not stat.S_ISREG(os.fstat(handle.fileno()).st_mode) or handle.read(len(raw) + 1) != raw:
            raise ValueError("output_collision")
    return True


def _publish(fd: int, name: str, raw: bytes) -> bool:
    if _existing_matches(fd, name, raw):
        return False
    temporary = ".regi033-" + secrets.token_hex(16)
    tmp_fd = os.open(temporary, os.O_CREAT | os.O_EXCL | os.O_WRONLY | os.O_NOFOLLOW,
                     0o600, dir_fd=fd)
    try:
        with os.fdopen(tmp_fd, "wb") as file:
            file.write(raw)
            file.flush()
            os.fsync(file.fileno())
        # Atomic no-clobber publication in the same directory.
        try:
            os.link(temporary, name, src_dir_fd=fd, dst_dir_fd=fd, follow_symlinks=False)
        except FileExistsError:
            if _existing_matches(fd, name, raw):
                return False
            raise ValueError("output_collision") from None
        return True
    finally:
        os.unlink(temporary, dir_fd=fd)


def materialize(output_directory: Path) -> dict:
    bundles = build_review_cards()
    files = {f"{dept}-{bundle['bundle_id']}.json": canonical_bytes(bundle)
             for dept, bundle in bundles.items()}
    fd = _open_directory(output_directory)
    try:
        # Validate collisions before publishing anything. Concurrent changes
        # are still checked again at publication; retries never overwrite.
        for name, raw in files.items():
            _existing_matches(fd, name, raw)
        created = sum(_publish(fd, name, raw) for name, raw in files.items())
    finally:
        os.close(fd)
    return {
        "source_count": len({card["evidence_id"] for b in bundles.values() for card in b["cards"]}),
        "department_count": len(bundles),
        "card_count": sum(len(b["cards"]) for b in bundles.values()),
        "files_created": created,
        "files_reused": len(files) - created,
        "external_sources_verified": False,
        "automatic_execution": False,
    }


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output_directory", type=Path, help="existing local directory, no symlinks")
    args = parser.parse_args(argv)
    try:
        print(json.dumps(materialize(args.output_directory), sort_keys=True))
        return 0
    except (OSError, ValueError, TypeError, KeyError, UnicodeError, RecursionError, AttributeError):
        print("REGI-033: invalid, stale or unsafe input/output; no execution authorized", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
