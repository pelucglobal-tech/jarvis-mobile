#!/usr/bin/env python3
"""Offline tests for the 42-department repository evidence audit."""
import tempfile
import unittest
from pathlib import Path

from regi_registry_evidence_audit import ROOT, build_report


class RegistryEvidenceAuditTests(unittest.TestCase):
    def test_audits_all_42_departments_without_claiming_runtime_success(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = build_report(root=ROOT, out_dir=Path(tmp))
            self.assertEqual(report["departments_checked"], 42)
            self.assertGreater(report["scheduled_or_existing_handlers_checked"], 0)
            self.assertEqual(report["runtime_success_claimed"], False)
            self.assertEqual(report["external_actions"], 0)
            self.assertEqual(report["ai_calls"], 0)
            self.assertEqual(report["spending_eur"], 0)
            self.assertEqual(
                sum(report["counts"].values()), 42
            )
            self.assertTrue((Path(tmp) / "regi-registry-evidence-audit.json").is_file())
            self.assertTrue((Path(tmp) / "regi-registry-evidence-audit.md").is_file())

    def test_distinguishes_unmapped_handlers_from_missing_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = build_report(root=ROOT, out_dir=Path(tmp))
            rows = {row["handler"]: row for row in report["departments"]}
            self.assertEqual(rows["workflow_registry_audit"]["status"], "evidence_present")
            self.assertEqual(rows["governance_and_evidence_audit"]["status"], "evidence_present")
            self.assertEqual(rows["draft_metadata_for_review"]["status"], "not_executable_by_design")

    def test_detects_missing_evidence_file(self):
        import shutil
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for relative in (
                "preview/v0835/regi-org-catalog-v1.json",
                "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json",
                "scripts/regi_department_dispatcher.py",
                ".github/workflows/regi-42-department-dispatcher.yml",
            ):
                target = root / relative
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(ROOT / relative, target)
            (root / "scripts/regi_department_dispatcher.py").unlink()
            report = build_report(root=root, out_dir=root / "output")
            row = next(item for item in report["departments"] if item["handler"] == "department_health_report")
            self.assertEqual(row["status"], "evidence_missing")
            self.assertIn("scripts/regi_department_dispatcher.py", row["missing_files"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
