import json
import unittest
from pathlib import Path

from regi_autonomy_evidence_report import DEFAULT_LEDGER, build_report


class AutonomyEvidenceReportTests(unittest.TestCase):
    def test_current_ledger_keeps_unproven_gates_blocked(self):
        ledger = json.loads(DEFAULT_LEDGER.read_text(encoding="utf-8"))
        report = build_report(ledger)
        self.assertEqual(report["gates_total"], 11)
        self.assertEqual(report["gates_evidence_recorded"], 8)
        self.assertEqual(report["gates_blocked"], 3)
        self.assertEqual(report["readiness_status"], "blocked")
        self.assertFalse(report["autonomy_enabled"])
        self.assertFalse(report["agents_activated"])
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)

    def test_browser_restore_evidence_does_not_close_other_gates(self):
        ledger = json.loads(DEFAULT_LEDGER.read_text(encoding="utf-8"))
        gate = ledger["gates"]["backup_restore_verified"]
        self.assertTrue(gate["verified"])
        self.assertIn("52934016867", gate["evidence_ref"])
        self.assertIn("15/15", gate["reason"])
        self.assertEqual({name for name, row in ledger["gates"].items() if not row["verified"]},
            {"live_model_quota_verified", "live_inference_verified", "android_pc_sync_verified"})
        report = build_report(ledger)
        self.assertFalse(report["autonomy_enabled"])
        self.assertFalse(report["agents_activated"])

    def test_report_never_treats_an_unverified_gate_as_pass(self):
        ledger = json.loads(DEFAULT_LEDGER.read_text(encoding="utf-8"))
        ledger["gates"]["android_pc_sync_verified"]["verified"] = False
        report = build_report(ledger)
        self.assertEqual(report["readiness_status"], "blocked")
        self.assertEqual(report["gates_blocked"], 3)

    def test_missing_reason_does_not_change_gate_state(self):
        ledger = json.loads(DEFAULT_LEDGER.read_text(encoding="utf-8"))
        ledger["gates"]["live_model_quota_verified"].pop("reason")
        report = build_report(ledger)
        self.assertEqual(report["gates_blocked"], 3)


if __name__ == "__main__":
    unittest.main(verbosity=2)
