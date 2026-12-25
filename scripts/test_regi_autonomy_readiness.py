import unittest
from regi_autonomy_readiness import REQUIRED_GATES, audit


def complete_evidence():
    return {
        "schema_version": 1,
        "gates": {
            name: {
                "verified": True,
                "evidence_ref": f"test-evidence:{name}",
                "verified_at": "2026-12-25T00:00:00Z",
            }
            for name in REQUIRED_GATES
        },
    }


class AutonomyReadinessTests(unittest.TestCase):
    def test_missing_evidence_blocks_readiness(self):
        evidence = complete_evidence()
        evidence["gates"]["live_model_quota_verified"]["verified"] = False
        result = audit(evidence)
        self.assertEqual(result["readiness_status"], "blocked")
        self.assertEqual(result["gates_blocked"], 1)
        self.assertFalse(result["autonomy_enabled"])

    def test_all_evidence_only_creates_owner_review_candidate(self):
        result = audit(complete_evidence())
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
        result = audit(evidence)
        self.assertEqual(result["readiness_status"], "blocked")

    def test_evidence_reference_is_required(self):
        evidence = complete_evidence()
        evidence["gates"]["android_pc_sync_verified"]["evidence_ref"] = " "
        result = audit(evidence)
        self.assertEqual(result["readiness_status"], "blocked")

    def test_unknown_or_missing_gate_rejected(self):
        evidence = complete_evidence()
        del evidence["gates"]["cancellation_verified"]
        with self.assertRaisesRegex(ValueError, "autonomy_gate_set_incomplete"):
            audit(evidence)

    def test_never_accepts_schema_without_version(self):
        with self.assertRaisesRegex(ValueError, "autonomy_evidence_schema_invalid"):
            audit({"gates": {}})


if __name__ == "__main__":
    unittest.main(verbosity=2)
