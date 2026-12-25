import unittest
from datetime import datetime, timezone
from regi_autonomy_readiness import REQUIRED_GATES, audit


NOW = datetime(2026, 12, 25, 12, 0, tzinfo=timezone.utc)


def complete_evidence(timestamp="2026-12-25T11:00:00Z"):
    return {
        "schema_version": 1,
        "gates": {
            name: {
                "verified": True,
                "evidence_ref": f"test-evidence:{name}",
                "verified_at": timestamp,
            }
            for name in REQUIRED_GATES
        },
    }


class AutonomyReadinessTests(unittest.TestCase):
    def test_missing_evidence_blocks_readiness(self):
        evidence = complete_evidence()
        evidence["gates"]["live_model_quota_verified"]["verified"] = False
        result = audit(evidence, now=NOW)
        self.assertEqual(result["readiness_status"], "blocked")
        self.assertEqual(result["gates_blocked"], 1)
        self.assertFalse(result["autonomy_enabled"])

    def test_all_evidence_only_creates_owner_review_candidate(self):
        result = audit(complete_evidence(), now=NOW)
        self.assertEqual(result["readiness_status"], "candidate_for_owner_review")
        self.assertEqual(result["gates_evidence_recorded"], len(REQUIRED_GATES))
        self.assertTrue(result["owner_review_required"])
        self.assertFalse(result["autonomy_enabled"])
        self.assertFalse(result["agents_activated"])
        self.assertFalse(result["permissions_changed"])
        self.assertEqual(result["external_actions"], 0)
        self.assertEqual(result["spending_eur"], 0)

    def test_invalid_or_missing_timestamp_blocks_gate(self):
        evidence = complete_evidence()
        evidence["gates"]["backup_restore_verified"]["verified_at"] = "yesterday"
        result = audit(evidence, now=NOW)
        self.assertEqual(result["readiness_status"], "blocked")

    def test_naive_timestamp_blocks_gate(self):
        result = audit(complete_evidence("2026-12-25T11:00:00"), now=NOW)
        self.assertEqual(result["readiness_status"], "blocked")

    def test_stale_evidence_older_than_30_days_blocks_gate(self):
        result = audit(complete_evidence("2026-11-24T11:59:59Z"), now=NOW)
        self.assertEqual(result["readiness_status"], "blocked")
        self.assertEqual(result["gates_blocked"], len(REQUIRED_GATES))

    def test_future_dated_evidence_blocks_gate(self):
        result = audit(complete_evidence("2026-12-25T12:06:00Z"), now=NOW)
        self.assertEqual(result["readiness_status"], "blocked")

    def test_evidence_reference_is_required(self):
        evidence = complete_evidence()
        evidence["gates"]["android_pc_sync_verified"]["evidence_ref"] = " "
        result = audit(evidence, now=NOW)
        self.assertEqual(result["readiness_status"], "blocked")

    def test_unknown_or_missing_gate_rejected(self):
        evidence = complete_evidence()
        del evidence["gates"]["cancellation_verified"]
        with self.assertRaisesRegex(ValueError, "autonomy_gate_set_incomplete"):
            audit(evidence, now=NOW)

    def test_never_accepts_schema_without_version(self):
        with self.assertRaisesRegex(ValueError, "autonomy_evidence_schema_invalid"):
            audit({"gates": {}}, now=NOW)

    def test_audit_clock_must_be_timezone_aware(self):
        with self.assertRaisesRegex(ValueError, "autonomy_audit_clock_timezone_required"):
            audit(complete_evidence(), now=datetime(2026, 12, 25, 12, 0))


if __name__ == "__main__":
    unittest.main(verbosity=2)
