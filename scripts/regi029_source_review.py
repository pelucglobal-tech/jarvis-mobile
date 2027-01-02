"""Read-only reviewer of the curated REGI-026 corpus and its live review routes.

This checks local structure and provenance metadata, never truth of claims,
source availability, licences for reproduction or permission to execute tasks.
"""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import regi026_knowledge_queue as queue
import regi026_knowledge_sources as sources


def source_review(root: Path) -> tuple[dict[str, bool], dict]:
    checks = {
        "repository_scope_matches": False,
        "curated_corpus_loaded": False,
        "live_utc_evaluation": False,
        "evidence_ids_reconcile": False,
        "department_routes_reconcile": False,
        "eligible_unique_routes": False,
        "review_only_permissions": False,
        "input_counts_reconcile": False,
        "no_rejected_or_stale_sources": False,
    }
    detail = {
        "input_count": 0, "candidate_count": 0, "department_count": 0,
        "assignment_count": 0, "rejected_count": 0, "duplicate_count": 0,
        "stale_count": 0, "finding_codes": [],
        "external_sources_verified": False,
    }
    try:
        # Never load an alternative repository/module supplied by the caller.
        checks["repository_scope_matches"] = (
            Path(root).resolve() == Path(__file__).resolve().parents[1]
            and Path(queue.__file__).resolve().parent == Path(__file__).resolve().parent
            and Path(sources.__file__).resolve().parent == Path(__file__).resolve().parent
        )
        if not checks["repository_scope_matches"]:
            raise ValueError("repository_scope_mismatch")
        before = queue.utc_today()
        result = queue.build_public_review_queue()
        after = queue.utc_today()
        records = queue.load_document(sources.PUBLIC_SOURCE_JSON.encode("utf-8"))["records"]
        as_of = queue.parse_date(result["as_of"])
        checks["curated_corpus_loaded"] = result["source_git_blob"] == sources.PUBLIC_SOURCE_GIT_BLOB
        checks["live_utc_evaluation"] = (
            result["evaluation_mode"] == "utc_live" and before <= as_of <= after
        )

        # Reconstruct independently from the canonical validated rows. A
        # conflicting ID excludes all its variants; exact duplicates route once.
        groups = defaultdict(list)
        invalid_count = 0
        for record in records:
            try:
                entry = queue.validate(record, as_of)
            except ValueError:
                invalid_count += 1
                continue
            groups[entry["evidence_id"]].append(entry)
        expected = {}
        expected_duplicates = 0
        expected_rejected = invalid_count
        for evidence_id, variants in groups.items():
            if any(item != variants[0] for item in variants[1:]):
                expected_rejected += len(variants)
            else:
                expected[evidence_id] = variants[0]
                expected_duplicates += len(variants) - 1
        candidates = result["candidates"]
        routes = result["review_queues"]
        actual = {entry["evidence_id"]: entry for entry in candidates}
        checks["evidence_ids_reconcile"] = len(actual) == len(candidates) and actual == expected
        expected_routes = defaultdict(list)
        for evidence_id, entry in sorted(expected.items()):
            for department in entry["departments"]:
                expected_routes[department].append(evidence_id)
        checks["department_routes_reconcile"] = routes == dict(expected_routes)
        checks["eligible_unique_routes"] = (
            all(dept in queue.ELIGIBLE and dept != "D13"
                and isinstance(ids, list) and len(ids) == len(set(ids))
                for dept, ids in routes.items())
            and all(len(entry["departments"]) == len(set(entry["departments"]))
                    and all(dept in queue.ELIGIBLE and dept != "D13"
                            for dept in entry["departments"]) for entry in candidates)
        )
        checks["review_only_permissions"] = (
            result["automatic_execution"] is False
            and type(result["provider_calls"]) is int and result["provider_calls"] == 0
            and result["external_actions"] is False
            and all(entry.get("review_status") == "pending_review"
                    and entry.get("rights_mode") == "reference_only_no_copy"
                    and all(entry.get(flag) is False for flag in (
                        "auto_applied", "execution_authorized", "publication_authorized"))
                    for entry in candidates)
        )
        rejected = result["rejected"]
        duplicates = result["duplicates"]
        checks["input_counts_reconcile"] = (
            type(result["input_count"]) is int and result["input_count"] == len(records)
            and type(result["candidate_count"]) is int and result["candidate_count"] == len(candidates)
            and type(result["rejected_count"]) is int and result["rejected_count"] == len(rejected) == expected_rejected
            and type(result["duplicate_count"]) is int and result["duplicate_count"] == len(duplicates) == expected_duplicates
            and len(candidates) + len(rejected) + len(duplicates) == len(records)
        )
        stale_count = sum(row.get("reason") == "stale_observation" for row in rejected)
        checks["no_rejected_or_stale_sources"] = not rejected and expected_rejected == 0
        detail.update(input_count=len(records), candidate_count=len(candidates),
                      department_count=len(routes), assignment_count=sum(map(len, routes.values())),
                      rejected_count=len(rejected), duplicate_count=len(duplicates),
                      stale_count=stale_count)
        if rejected:
            detail["finding_codes"].append("curated_rows_rejected")
        if stale_count:
            detail["finding_codes"].append("curated_sources_stale")
    except (OSError, ValueError, UnicodeError, KeyError, TypeError, RecursionError, AttributeError):
        # Do not expose source text, identifiers, path strings or exception data.
        detail["finding_codes"].append("source_review_unavailable")
    detail["finding_codes"].extend(code for code, passed in checks.items() if not passed)
    return checks, detail
