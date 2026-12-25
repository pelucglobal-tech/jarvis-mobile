"""Fail-closed evidence gate for REGI autonomy readiness; never activates autonomy."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any

REQUIRED_GATES = (
    "live_model_quota_verified",
    "live_inference_verified",
    "durable_queue_verified",
    "crash_recovery_verified",
    "cancellation_verified",
    "audit_log_verified",
    "least_privilege_verified",
    "owner_approval_gate_verified",
    "idempotency_verified",
    "backup_restore_verified",
    "android_pc_sync_verified",
)
MAX_EVIDENCE_AGE = timedelta(days=30)
MAX_FUTURE_SKEW = timedelta(minutes=5)


def audit(evidence: dict[str, Any], *, now: datetime | None = None) -> dict[str, Any]:
    """Evaluate supplied evidence. Evidence is not permission and never enables actions.

    Evidence timestamps must be timezone-aware, no more than 30 days old, and
    cannot be materially in the future. This offline audit does not verify that
    evidence_ref points to genuine evidence.
    """
    if not isinstance(evidence, dict) or evidence.get("schema_version") != 1:
        raise ValueError("autonomy_evidence_schema_invalid")
    gates = evidence.get("gates")
    if not isinstance(gates, dict) or set(gates) != set(REQUIRED_GATES):
        raise ValueError("autonomy_gate_set_incomplete")

    reference_time = now or datetime.now(timezone.utc)
    if reference_time.tzinfo is None or reference_time.utcoffset() is None:
        raise ValueError("autonomy_audit_clock_timezone_required")

    results = []
    for name in REQUIRED_GATES:
        item = gates[name]
        if not isinstance(item, dict):
            raise ValueError("autonomy_gate_evidence_invalid")
        verified = item.get("verified") is True
        reference = item.get("evidence_ref")
        timestamp = item.get("verified_at")
        timestamp_valid = False
        if isinstance(timestamp, str):
            try:
                parsed = datetime.fromisoformat(timestamp.replace("Z", "+00:00"))
                if parsed.tzinfo is not None and parsed.utcoffset() is not None:
                    age = reference_time - parsed.astimezone(timezone.utc)
                    timestamp_valid = -MAX_FUTURE_SKEW <= age <= MAX_EVIDENCE_AGE
            except ValueError:
                pass
        passed = (
            verified
            and isinstance(reference, str)
            and bool(reference.strip())
            and timestamp_valid
        )
        results.append({
            "gate": name,
            "status": "evidence_recorded" if passed else "blocked_missing_or_invalid_evidence",
        })

    blocked = sum(item["status"] != "evidence_recorded" for item in results)
    return {
        "schema_version": 1,
        "agent": "REGI_AUTONOMY_READINESS_AUDIT",
        "mode": "evidence_audit_only",
        "readiness_status": "blocked" if blocked else "candidate_for_owner_review",
        "gates_total": len(results),
        "gates_evidence_recorded": len(results) - blocked,
        "gates_blocked": blocked,
        "gates": results,
        "autonomy_enabled": False,
        "agents_activated": False,
        "permissions_changed": False,
        "owner_review_required": True,
        "external_actions": 0,
        "spending_eur": 0,
        "limitations": [
            "Evidence references are not independently verified by this offline audit.",
            "Evidence older than 30 days or materially future-dated is rejected.",
            "Passing every gate only creates a candidate for explicit owner review.",
            "This tool never enables persistent execution, model calls, permissions, or external actions.",
        ],
    }
