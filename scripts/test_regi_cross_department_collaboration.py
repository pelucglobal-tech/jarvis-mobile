import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from regi_cross_department_collaboration import build_report, WORKSTREAMS

ROOT = Path(__file__).resolve().parents[1]

class CollaborationMapTests(unittest.TestCase):
    def test_all_departments_are_covered_gated_or_excluded(self):
        report = build_report()
        self.assertEqual(report["departments_checked"], 42)
        self.assertEqual(report["departments_covered_by_workstreams"], 32)
        self.assertEqual(len(report["owner_gated_departments"]), 8)
        self.assertEqual(report["excluded_departments"][0]["id"], "D13")
        self.assertEqual(report["unassigned_departments"], [])

    def test_microtasks_never_enter_a_workstream(self):
        self.assertNotIn("D13", {d for group in WORKSTREAMS.values() for d in group})

    def test_child_safety_departments_remain_gated(self):
        report = build_report()
        gated = {row["id"] for row in report["owner_gated_departments"]}
        self.assertIn("D03", gated)
        self.assertIn("D21", gated)

    def test_no_permissions_or_external_actions_are_granted(self):
        report = build_report()
        self.assertEqual(report["agent_profiles_activated"], 0)
        self.assertEqual(report["permissions_changed"], 0)
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)
        self.assertFalse(report["publication_authorized"])

    def test_invalid_catalog_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "catalog.json"
            bad.write_text('{"schemaVersion":1,"departments":[]}', encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "department_catalog_invalid"):
                build_report(catalog_path=bad)

if __name__ == "__main__":
    unittest.main()
