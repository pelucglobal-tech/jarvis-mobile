import json
import unittest
from pathlib import Path

from regi_autonomy_evidence_report import DEFAULT_LEDGER, build_report


class AutonomyEvidenceReportTests(unittest.TestCase):
    def test_current_ledger_keeps_unproven_gates_blocked(self):
        ledger = json.loads(DEFAULT_LEDGER.read_text(encoding="utf-8"))
        report = build_report(ledger)
        self.assertEqual(report["gates_total"], 11)
        self.assertEqual(report["gates_evidence_recorded"], 7)
        self.assertEqual(report["gates_blocked"], 4)
        self.assertEqual(report["readiness_status"], "blocked")
        self.assertFalse(report["autonomy_enabled"])
        self.assertFalse(report["agents_activated"])
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)

    def test_report_never_treats_an_unverified_gate_as_pass(self):
        ledger = json.loads(DEFAULT_LEDGER.read_text(encoding="utf-8"))
        ledger["gates"]["android_pc_sync_verified"]["verified"] = False
        report = build_report(ledger)
        self.assertEqual(report["readiness_status"], "blocked")
        self.assertEqual(report["gates_blocked"], 4)

    def test_missing_reason_does_not_change_gate_state(self):
        ledger = json.loads(DEFAULT_LEDGER.read_text(encoding="utf-8"))
        ledger["gates"]["live_model_quota_verified"].pop("reason")
        report = build_report(ledger)
        self.assertEqual(report["gates_blocked"], 4)


if __name__ == "__main__":
    unittest.main(verbosity=2)
