"""Offline intake checks for one concrete artifact and supplied test evidence.

Unlike the executor profile reviewers, this checks actual supplied artifact/file
bytes. It does not certify CI, rights, acceptance or authorization. The caller
must verify the catalog and source commit against an authorized repository.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

MAX_ARTIFACT = 5_000_000
MAX_REPORT = 1_000_000
MAX_METADATA = 128_000
MAX_CATALOG = 1_000_000
RIGHTS = {"owner_created", "public_domain", "licensed", "permission_documented"}
RECORD_KEYS = {
    "department", "profile", "acceptance_ref", "rights_basis", "rights_ref",
    "source_commit", "expected_sha256", "test_evidence",
}
EVIDENCE_KEYS = {
    "source_commit", "report_sha256", "evidence_ref", "passed", "failed", "total",
}
SHA1 = re.compile(r"[a-f0-9]{40}")
SHA256 = re.compile(r"[a-f0-9]{64}")
DEPARTMENT = re.compile(r"D(?:0[1-9]|[1-3][0-9]|4[0-2])")
PROFILE = re.compile(r"(?:A|E)\d{3}")
RUN_REF = re.compile(
    r"https://github\.com/pelucglobal-tech/jarvis-mobile/actions/runs/[1-9]\d{0,19}(?:/job/[1-9]\d{0,19})?"
)
REPO_REF = re.compile(r"[a-zA-Z0-9._/-]{1,240}")


def _matches(pattern, value):
    return type(value) is str and bool(pattern.fullmatch(value))


def _reference(value):
    """Allow known GitHub CI links or simple explicit repo-relative paths.

    No URL queries, credentials, traversal or network resolution. Do not echo
    supplied references in the result. Presence is not verification.
    """
    if _matches(RUN_REF, value):
        return True
    if not _matches(REPO_REF, value) or value.startswith("/"):
        return False
    parts = value.split("/")
    return len(parts) >= 2 and all(part not in {"", ".", ".."} and not part.startswith(".") for part in parts)


def _valid_profile(catalog, department, profile):
    if type(catalog) is not dict or type(catalog.get("schemaVersion")) is not int or catalog["schemaVersion"] != 1:
        return False
    departments = catalog.get("departments")
    agents = catalog.get("agents")
    existing = catalog.get("existingAgentProfiles")
    if any(type(x) is not list for x in (departments, agents, existing)):
        return False
    if len(departments) > 42 or len(agents) + len(existing) > 66:
        return False
    dept = [d for d in departments if type(d) is dict and d.get("id") == department]
    profiles = [a for a in agents + existing if type(a) is dict and a.get("id") == profile]
    if len(dept) != 1 or len(profiles) != 1:
        return False
    row = profiles[0]
    perms = row.get("permissions")
    return (dept[0].get("status") == "registered_not_active"
            and row.get("departmentId") == department
            and row.get("status") == "registered_not_active"
            and type(perms) is dict and bool(perms)
            and all(value is False for value in perms.values()))


def _digest(data, maximum):
    if type(data) is not bytes or not 1 <= len(data) <= maximum:
        return None
    return hashlib.sha256(data).hexdigest()


def review(record, *, artifact, test_report, catalog, confirmed_source_commit):
    """Check structured declarations against provided bytes and catalog.

    confirmed_source_commit is an independently resolved SHA supplied by the
    caller, not one taken on trust from record. Neither that argument nor a
    matching digest authenticates the report itself; all declarations remain
    pending human validation. Never execute, mutate or publish anything.
    """
    issues = []
    if type(record) is not dict or set(record) != RECORD_KEYS:
        issues.append("record_schema")
        record = record if type(record) is dict else {}
    department, profile = record.get("department"), record.get("profile")
    valid_dept = _matches(DEPARTMENT, department) and department != "D13"
    valid_id = _matches(PROFILE, profile)
    if not valid_dept:
        issues.append("department")
    if not valid_id or not valid_dept or not _valid_profile(catalog, department, profile):
        issues.append("catalog_profile")
    if not _reference(record.get("acceptance_ref")):
        issues.append("acceptance_ref")
    if type(record.get("rights_basis")) is not str or record["rights_basis"] not in RIGHTS:
        issues.append("rights_basis")
    if not _reference(record.get("rights_ref")):
        issues.append("rights_ref")
    source = record.get("source_commit")
    if not _matches(SHA1, source) or not _matches(SHA1, confirmed_source_commit) or source != confirmed_source_commit:
        issues.append("source_commit")
    actual_sha = _digest(artifact, MAX_ARTIFACT)
    if actual_sha is None:
        issues.append("artifact")
    if not _matches(SHA256, record.get("expected_sha256")) or actual_sha != record.get("expected_sha256"):
        issues.append("artifact_digest")
    report_sha = _digest(test_report, MAX_REPORT)
    if report_sha is None:
        issues.append("test_report")
    evidence = record.get("test_evidence")
    if type(evidence) is not dict or set(evidence) != EVIDENCE_KEYS:
        issues.append("test_evidence_schema")
        evidence = evidence if type(evidence) is dict else {}
    if not _matches(SHA1, evidence.get("source_commit")) or evidence.get("source_commit") != confirmed_source_commit:
        issues.append("test_source_commit")
    if not _matches(SHA256, evidence.get("report_sha256")) or report_sha != evidence.get("report_sha256"):
        issues.append("test_report_digest")
    if not _reference(evidence.get("evidence_ref")):
        issues.append("test_evidence_ref")
    passed, failed, total = evidence.get("passed"), evidence.get("failed"), evidence.get("total")
    if not (type(passed) is int and type(failed) is int and type(total) is int
            and 1 <= total <= 1_000_000 and passed == total and failed == 0):
        issues.append("declared_test_counts")
    return {
        "schema_version": 1,
        "mode": "offline_deliverable_intake",
        "department": department if valid_dept else None,
        "profile": profile if valid_dept and valid_id and "catalog_profile" not in issues else None,
        "artifact_sha256": actual_sha, "test_report_sha256": report_sha,
        "issues": sorted(set(issues)), "status": "blocked" if issues else "human_review_required",
        "ci_independently_verified": False, "rights_independently_verified": False,
        "acceptance_independently_verified": False, "human_review_required": True,
        "execute": False, "publish": False, "permissions_changed": False,
        "external_actions": 0, "ai_calls": 0, "spending_eur": 0,
    }


def _bytes(path, maximum):
    with path.open("rb") as stream:
        return stream.read(maximum + 1)


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate_json_key")
        result[key] = value
    return result


def _constant(_):
    raise ValueError("nonfinite_json")


def _json(path, maximum):
    data = _bytes(path, maximum)
    if not data or len(data) > maximum:
        raise ValueError("json_size")
    try:
        value = json.loads(data, object_pairs_hook=_pairs, parse_constant=_constant)
        stack = [(value, 0)]
        while stack:
            node, depth = stack.pop()
            if depth > 32:
                raise ValueError("json_depth")
            if type(node) is dict:
                stack.extend((item, depth + 1) for item in node.values())
            elif type(node) is list:
                stack.extend((item, depth + 1) for item in node)
        return value
    except (ValueError, RecursionError, UnicodeError) as exc:
        raise ValueError("invalid_json") from exc


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--record", type=Path, required=True)
    parser.add_argument("--artifact", type=Path, required=True)
    parser.add_argument("--test-report", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--confirmed-source-commit", required=True)
    args = parser.parse_args()
    try:
        result = review(
            _json(args.record, MAX_METADATA),
            artifact=_bytes(args.artifact, MAX_ARTIFACT),
            test_report=_bytes(args.test_report, MAX_REPORT),
            catalog=_json(args.catalog, MAX_CATALOG),
            confirmed_source_commit=args.confirmed_source_commit,
        )
    except (OSError, ValueError, RecursionError):
        print(json.dumps({"status": "blocked", "issues": ["invalid_or_unreadable_input"],
                          "execute": False, "publish": False, "human_review_required": True}))
        return 2
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 2 if result["status"] == "blocked" else 0


if __name__ == "__main__":
    raise SystemExit(main())
