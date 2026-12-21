"""Deterministic, read-only release readiness gate for REGI content projects.

This module prepares a review report only. It never publishes, uploads, contacts,
spends money, or changes project records.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

REQUIRED_CHECKS = (
    "owner_approval",
    "rights_verified",
    "safety_reviewed",
    "content_qa_passed",
    "metadata_reviewed",
)
SENSITIVE_KEY = re.compile(
    r"(token|secret|password|credential|api.?key|authorization|private.?key|"
    r"cookie|session|access.?key|bank|iban|account.?number)",
    re.IGNORECASE,
)


def _safe_evidence(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    value = value.strip()
    return bool(value) and len(value) <= 200 and not SENSITIVE_KEY.search(value)


def evaluate_release(project: Any) -> dict[str, Any]:
    """Return blockers and warnings without echoing submitted evidence values."""
    if not isinstance(project, dict):
        return {
            "ready_for_owner_review": False,
            "project_id_valid": False,
            "blockers": ["project_record_invalid"],
            "warnings": [],
            "checks": {},
            "external_actions": 0,
            "spending_eur": 0,
        }

    project_id = project.get("project_id")
    id_valid = (
        isinstance(project_id, str)
        and bool(project_id.strip())
        and len(project_id.strip()) <= 80
        and not SENSITIVE_KEY.search(project_id)
    )
    approvals = project.get("checks")
    evidence = project.get("evidence")
    approvals = approvals if isinstance(approvals, dict) else {}
    evidence = evidence if isinstance(evidence, dict) else {}

    blockers: list[str] = []
    warnings: list[str] = []
    results: dict[str, dict[str, bool]] = {}

    if not id_valid:
        blockers.append("project_id_invalid")

    for check in REQUIRED_CHECKS:
        approved = approvals.get(check) is True
        evidence_valid = _safe_evidence(evidence.get(check))
        results[check] = {
            "approved": approved,
            "evidence_reference_valid": evidence_valid,
        }
        if not approved:
            blockers.append(f"{check}_not_approved")
        elif not evidence_valid:
            blockers.append(f"{check}_evidence_missing_or_invalid")

    status = project.get("content_status", "draft")
    if status not in ("draft", "review", "approved_for_owner_decision"):
        warnings.append("content_status_unrecognized")

    # This gate never grants publication permission. Even a clean report
    # means only that the package is ready for the owner's final review.
    ready = not blockers
    return {
        "project_id_valid": id_valid,
        "ready_for_owner_review": ready,
        "publication_authorized": False,
        "blockers": blockers,
        "warnings": warnings,
        "checks": results,
        "external_actions": 0,
        "spending_eur": 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit REGI content release readiness")
    parser.add_argument("project_json", type=Path)
    args = parser.parse_args()
    try:
        project = json.loads(args.project_json.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        print(json.dumps({"ready_for_owner_review": False, "blockers": ["input_unreadable"]}))
        return 2
    report = evaluate_release(project)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ready_for_owner_review"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
