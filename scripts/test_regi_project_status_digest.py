import tempfile
import unittest
from pathlib import Path
from regi_project_status_digest import ROOT, project_status, risk_audit

class ProjectAndRiskTests(unittest.TestCase):
    def test_project_status_is_read_only_and_covers_42_departments(self):
        with tempfile.TemporaryDirectory() as tmp:
            report=project_status(ROOT,Path(tmp))
            self.assertEqual(report["departments_registered"],42)
            self.assertEqual(report["agent_profiles_active"],0)
            self.assertEqual(report["external_actions"],0)
            self.assertEqual(report["ai_calls"],0)
            self.assertEqual(report["spending_eur"],0)
            self.assertFalse(report["runtime_success_claimed"])
            milestone = next(item for item in report["milestones"] if item["id"] == "M4")
            self.assertIn("provider_disabled_until_zero_cost_quota_verified", milestone["status"])
            self.assertTrue((Path(tmp)/"regi-project-status-digest.md").is_file())
    def test_risk_audit_flags_integrations_and_owner_gates_without_secrets(self):
        with tempfile.TemporaryDirectory() as tmp:
            report=risk_audit(ROOT,Path(tmp))
            titles=" ".join(item["title"] for item in report["risks"])
            self.assertIn("Integración pendiente",titles)
            self.assertIn("Acciones externas bloqueadas",titles)
            ai_risk = next(item for item in report["risks"] if item["id"] == "AI-001")
            self.assertIn("desactivadas", ai_risk["detail"])
            self.assertIn("Mantener el proveedor desactivado", ai_risk["required_action"])
            self.assertFalse(report["secrets_read"])
            self.assertEqual(report["external_actions"],0)
            self.assertEqual(report["spending_eur"],0)
            self.assertTrue((Path(tmp)/"regi-risk-blocker-audit.json").is_file())

if __name__ == "__main__":
    unittest.main(verbosity=2)
