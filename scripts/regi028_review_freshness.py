"""Recheck a previously recorded REGI-026 external-artifact intake, offline.

Preparing a receipt does not authenticate it. To recheck, independently resolve
the source SHA, catalog and prior receipt fingerprint from trusted records.
No execution, permission changes, GitHub updates or release approval.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import re

from regi026_deliverable_intake import (
    MAX_ARTIFACT, MAX_REPORT, MAX_CATALOG, MAX_METADATA, _bytes, _json,
    review as intake_review,
)

MAX_AGE = timedelta(days=7)
SHA256 = re.compile(r"[a-f0-9]{64}")
STAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,6})?(?:Z|\+00:00)")
RECEIPT_KEYS = {"schema_version", "source_commit", "artifact_sha256", "test_report_sha256",
                "manifest_sha256", "catalog_sha256", "reviewed_at_utc", "permission_scope", "status"}


def fingerprint(value):
    """Canonical JSON fingerprint, not signature or authentication."""
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                    ensure_ascii=False, allow_nan=False).encode("utf-8")).hexdigest()


def _clock(now):
    if now is None:
        now = datetime.now(timezone.utc)
    if type(now) is not datetime or now.tzinfo is None or now.utcoffset() != timedelta(0):
        raise ValueError("utc_clock_required")
    return now


def _receipt(record, artifact, test_report, catalog, confirmed_source_commit, now):
    validated = intake_review(record, artifact=artifact, test_report=test_report,
                              catalog=catalog, confirmed_source_commit=confirmed_source_commit)
    if validated["status"] != "human_review_required":
        raise ValueError("intake_blocked")
    return {
        "schema_version": 1, "source_commit": confirmed_source_commit,
        "artifact_sha256": validated["artifact_sha256"],
        "test_report_sha256": validated["test_report_sha256"],
        "manifest_sha256": fingerprint(record), "catalog_sha256": fingerprint(catalog),
        "reviewed_at_utc": now.isoformat(), "permission_scope": "read_evidence",
        "status": "human_review_required",
    }


def prepare_receipt(record, *, artifact, test_report, catalog, confirmed_source_commit, now=None):
    """Candidate receipt of a structural check only; independent anchoring pending."""
    receipt = _receipt(record, artifact, test_report, catalog, confirmed_source_commit, _clock(now))
    return {"receipt": receipt, "candidate_receipt_sha256": fingerprint(receipt),
            "anchored": False, "status": "pending_independent_anchor",
            "execute": False, "publish": False}


def review_freshness(record, *, artifact, test_report, catalog, receipt,
                     expected_receipt_sha256, confirmed_source_commit, now=None):
    """Checking a receipt never establishes CI authenticity or release approval."""
    issues = []
    try:
        current = _clock(now)
    except ValueError:
        current = None
        issues.append("invalid_utc_clock")
    try:
        # Reuse intake validation; never turn rejected metadata into fresh evidence.
        candidate = _receipt(record, artifact, test_report, catalog,
                             confirmed_source_commit, current or datetime.now(timezone.utc))
    except (ValueError, TypeError, RecursionError, UnicodeError):
        candidate = None
        issues.append("intake_blocked")
    if type(receipt) is not dict or set(receipt) != RECEIPT_KEYS:
        issues.append("receipt_schema")
        receipt = receipt if type(receipt) is dict else {}
    try:
        digest = fingerprint(receipt)
    except (ValueError, TypeError, RecursionError, UnicodeError):
        digest = None
    if (type(expected_receipt_sha256) is not str or not SHA256.fullmatch(expected_receipt_sha256)
            or digest != expected_receipt_sha256):
        issues.append("receipt_anchor_mismatch")
    if type(receipt.get("schema_version")) is not int or receipt["schema_version"] != 1:
        issues.append("receipt_schema")
    if receipt.get("permission_scope") != "read_evidence" or receipt.get("status") != "human_review_required":
        issues.append("receipt_scope")
    if candidate is not None:
        for key in ("source_commit", "artifact_sha256", "test_report_sha256", "manifest_sha256", "catalog_sha256"):
            if receipt.get(key) != candidate[key]:
                issues.append("changed_" + key)
    stamp = receipt.get("reviewed_at_utc")
    if type(stamp) is not str or not STAMP.fullmatch(stamp):
        issues.append("invalid_timestamp")
    elif current is not None:
        try:
            age = current - datetime.fromisoformat(stamp.replace("Z", "+00:00"))
            if age < timedelta(0):
                issues.append("future_receipt")
            elif age > MAX_AGE:
                issues.append("expired_receipt")
        except (ValueError, OverflowError):
            issues.append("invalid_timestamp")
    return {
        "schema_version": 1, "mode": "offline_external_deliverable_freshness",
        "issues": sorted(set(issues)), "status": "blocked" if issues else "human_review_required",
        "max_age_days": MAX_AGE.days, "receipt_fresh_and_consistent": not issues,
        "ci_independently_verified": False, "rights_independently_verified": False,
        "acceptance_independently_verified": False, "human_review_required": True,
        "execute": False, "publish": False, "permissions_changed": False, "ai_calls": 0,
        "external_actions": 0, "spending_eur": 0,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, required=True)
    parser.add_argument("--artifact", type=Path, required=True)
    parser.add_argument("--test-report", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--confirmed-source-commit", required=True)
    parser.add_argument("--receipt", type=Path)
    parser.add_argument("--expected-receipt-sha256")
    parser.add_argument("--prepare", action="store_true")
    args = parser.parse_args()
    if args.prepare and (args.receipt or args.expected_receipt_sha256):
        parser.error("--prepare cannot accept a prior receipt")
    if not args.prepare and (not args.receipt or not args.expected_receipt_sha256):
        parser.error("recheck requires prior receipt and independent fingerprint")
    try:
        record = _json(args.record, MAX_METADATA)
        opts = dict(artifact=_bytes(args.artifact, MAX_ARTIFACT), test_report=_bytes(args.test_report, MAX_REPORT),
                    catalog=_json(args.catalog, MAX_CATALOG), confirmed_source_commit=args.confirmed_source_commit)
        if args.prepare:
            result = prepare_receipt(record, **opts)
        else:
            result = review_freshness(record, **opts, receipt=_json(args.receipt, MAX_METADATA),
                                      expected_receipt_sha256=args.expected_receipt_sha256)
    except (ValueError, OSError, TypeError, RecursionError, UnicodeError):
        result = {"status": "blocked", "issues": ["invalid_or_unreadable_input"],
                  "execute": False, "publish": False, "human_review_required": True}
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 2 if result["status"] == "blocked" else 0


if __name__ == "__main__":
    raise SystemExit(main())
