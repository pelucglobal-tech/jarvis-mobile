"""Read-only readiness audit for REGI backup and recovery evidence.

A passing report is not proof that a restore works. This module checks supplied
metadata only; it never reads cloud storage, decrypts, writes, or restores data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SHA256 = re.compile(r"^[0-9a-f]{64}$")
SENSITIVE = re.compile(
    r"(token|secret|password|credential|api.?key|authorization|private.?key|"
    r"cookie|session|access.?key|refresh.?token|bearer)",
    re.IGNORECASE,
)


def _parse_time(value: Any) -> datetime | None:
    if not isinstance(value, str) or not value.strip():
        return None
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if parsed.tzinfo is None:
            return None
        return parsed.astimezone(timezone.utc)
    except ValueError:
        return None


def audit_recovery_manifest(manifest: Any, now: datetime | None = None,
                            max_age_hours: int = 24) -> dict[str, Any]:
    """Evaluate a recovery manifest without exposing its values or touching backups."""
    blockers: list[str] = []
    warnings: list[str] = []
    if not isinstance(manifest, dict):
        return {
            "metadata_ready_for_owner_review": False,
            "restore_verified": False,
            "blockers": ["manifest_invalid"],
            "warnings": [],
            "data_accessed": False,
            "data_modified": False,
        }

    backup_id = manifest.get("backup_id")
    if (not isinstance(backup_id, str) or not backup_id.strip()
            or len(backup_id.strip()) > 100 or SENSITIVE.search(backup_id)):
        blockers.append("backup_id_invalid")

    created = _parse_time(manifest.get("created_at"))
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        raise ValueError("now_must_be_timezone_aware")
    if created is None:
        blockers.append("backup_timestamp_invalid")
    else:
        age = (current.astimezone(timezone.utc) - created).total_seconds() / 3600
        if age < 0:
            blockers.append("backup_timestamp_in_future")
        elif age > max_age_hours:
            warnings.append("backup_older_than_freshness_target")

    digest = manifest.get("sha256")
    if not isinstance(digest, str) or not SHA256.fullmatch(digest):
        blockers.append("checksum_format_invalid")

    size = manifest.get("size_bytes")
    if isinstance(size, bool) or not isinstance(size, int) or size <= 0:
        blockers.append("backup_size_invalid")

    if manifest.get("encrypted") is not True:
        blockers.append("encryption_not_confirmed")

    if manifest.get("owner_approval") is not True:
        blockers.append("owner_approval_missing")

    drill = manifest.get("restore_drill")
    if not isinstance(drill, dict):
        blockers.append("restore_drill_evidence_missing")
    else:
        drill_time = _parse_time(drill.get("tested_at"))
        if drill_time is None:
            blockers.append("restore_drill_timestamp_invalid")
        elif created and drill_time < created:
            warnings.append("restore_drill_predates_this_backup")
        if drill.get("result") != "passed":
            blockers.append("restore_drill_not_passed")
        reference = drill.get("evidence_ref")
        if (not isinstance(reference, str) or not reference.strip()
                or len(reference) > 200 or SENSITIVE.search(reference)):
            blockers.append("restore_drill_reference_invalid")

    return {
        "metadata_ready_for_owner_review": not blockers,
        # Metadata alone cannot prove a restore. A separate controlled drill is needed.
        "restore_verified": False,
        "blockers": blockers,
        "warnings": warnings,
        "freshness_target_hours": max_age_hours,
        "data_accessed": False,
        "data_modified": False,
        "external_actions": 0,
        "spending_eur": 0,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit REGI recovery metadata")
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        payload = json.loads(args.manifest.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError):
        print(json.dumps({"metadata_ready_for_owner_review": False,
                          "restore_verified": False,
                          "blockers": ["manifest_unreadable"]}))
        return 2
    report = audit_recovery_manifest(payload)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["metadata_ready_for_owner_review"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
