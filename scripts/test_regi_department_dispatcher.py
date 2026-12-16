#!/usr/bin/env python3
"""Safety and integrity tests for REGI department dispatcher."""
import json
import tempfile
import unittest
from pathlib import Path
from regi_department_dispatcher import build_report, CATALOG, REGISTRY

class DispatcherTests(unittest.TestCase):
    def test_current_catalog_generates_42_department_report(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = build_report(out_dir=Path(tmp))
            self.assertEqual(report["departments_checked"], 42)
            self.assertEqual(report["agent_profiles_checked"], 33)
            self.assertEqual(report["agent_profile_coverage"]["new_profiles_listed_and_audited"], 28)
            self.assertEqual(report["agent_profile_coverage"]["existing_approved_profiles_declared"], 5)
            self.assertEqual(report["agent_profile_coverage"]["existing_profiles_individually_identified_and_audited"], 5)
            self.assertEqual(report["agent_profile_coverage"]["existing_profiles_with_incomplete_permission_schema"], 5)
            self.assertEqual(report["agent_profile_coverage"]["total_profiles_declared"], 33)
            self.assertEqual(report["agent_profile_coverage"]["total_profiles_identified_and_audited"], 33)
            self.assertEqual(len(report["departments"]), 42)
            self.assertEqual(sum(report["agent_coverage"]["new_profiles_by_department"].values()), 28)
            self.assertEqual(sum(report["agent_coverage"]["existing_profiles_by_department"].values()), 5)
            self.assertEqual(sum(report["agent_coverage"]["total_profiles_by_department"].values()), 33)
            self.assertEqual(report["agent_coverage"]["departments_with_registered_profiles"] +
                             report["agent_coverage"]["departments_without_registered_profiles"], 42)
            self.assertEqual(sum(row["registered_agent_profiles"] for row in report["departments"]), 33)
            self.assertTrue(all(row["agent_activation"] == "not_active" for row in report["departments"]))
            self.assertTrue(all(row["external_actions"] == "blocked" for row in report["departments"]))
            self.assertTrue((Path(tmp) / "regi-department-automation-report.json").is_file())
            self.assertTrue((Path(tmp) / "regi-department-automation-report.md").is_file())

    def test_report_contains_executive_readiness_and_priority_focus(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = build_report(out_dir=Path(tmp))
            readiness = report["executive_readiness"]
            self.assertEqual(
                readiness["configured_pipeline_or_audit"],
                report["automation_modes"]["scheduled_audit"] + report["automation_modes"]["existing_pipeline"],
            )
            self.assertEqual(
                readiness["owner_decision_or_approval_blocked"],
                report["automation_modes"]["blocked_owner_decision"] + report["automation_modes"]["blocked_owner_approval"],
            )
            self.assertIn("no es una puntuación", readiness["interpretation"])
            focus = {item["id"]: item for item in report["priority_focus"]}
            self.assertEqual(set(focus), {"D12", "D13"})
            self.assertEqual(focus["D12"]["automation_mode"], "manual_review")
            self.assertEqual(focus["D13"]["automation_mode"], "existing_pipeline")
            self.assertIn("propuesta", focus["D12"]["next_review_step"])
            self.assertIn("no prueba", focus["D13"]["next_review_step"])
            markdown = (Path(tmp) / "regi-department-automation-report.md").read_text(encoding="utf-8")
            self.assertIn("Resumen ejecutivo de preparación", markdown)
            self.assertIn("Prioridades iniciales", markdown)

    def test_every_department_has_a_non_executing_next_review_step(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = build_report(out_dir=Path(tmp))
            self.assertTrue(all(row["next_review_step"] for row in report["departments"]))
            self.assertTrue(all(row["external_actions"] == "blocked" for row in report["departments"]))
            self.assertTrue(all(row["agent_activation"] == "not_active" for row in report["departments"]))

    def test_catalog_has_all_42_unique_department_ids(self):
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        ids = [row["id"] for row in catalog["departments"]]
        self.assertEqual(len(ids), 42)
        self.assertEqual(len(set(ids)), 42)

    def test_registry_must_match_catalog(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            data = json.loads(REGISTRY.read_text(encoding="utf-8"))
            data["departments"].pop()
            bad.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "department_automation_registry_invalid"):
                build_report(registry_path=bad, out_dir=Path(tmp) / "out")

    def test_declared_new_agent_count_must_match_enumerated_profiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_catalog = Path(tmp) / "bad-catalog.json"
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            data["counts"]["newAgentProfiles"] = 29
            bad_catalog.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "new_agent_profile_count_mismatch"):
                build_report(catalog_path=bad_catalog, out_dir=Path(tmp) / "out")

    def test_declared_total_agent_count_must_reconcile(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_catalog = Path(tmp) / "bad-catalog.json"
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            data["counts"]["totalAgentProfiles"] = 34
            bad_catalog.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "total_agent_profile_count_mismatch"):
                build_report(catalog_path=bad_catalog, out_dir=Path(tmp) / "out")


    def test_agent_profile_with_unknown_department_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_catalog = Path(tmp) / "bad-catalog.json"
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            data["agents"][0]["departmentId"] = "D99"
            bad_catalog.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "agent_department_reference_invalid"):
                build_report(catalog_path=bad_catalog, out_dir=Path(tmp) / "out")

    def test_unknown_automation_mode_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            data = json.loads(REGISTRY.read_text(encoding="utf-8"))
            data["departments"][0]["automationMode"] = "autonomous_external_agent"
            bad.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "automation_mode_invalid"):
                build_report(registry_path=bad, out_dir=Path(tmp) / "out")


    def test_default_permissions_must_include_every_locked_capability(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_catalog = Path(tmp) / "bad-catalog.json"
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            data["rules"]["defaultPermissions"].pop("publish")
            bad_catalog.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "default_permissions_not_locked"):
                build_report(catalog_path=bad_catalog, out_dir=Path(tmp) / "out")

    def test_agents_must_remain_inactive_without_permissions(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_catalog = Path(tmp) / "bad-catalog.json"
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            data["agents"][0]["permissions"]["useAI"] = True
            bad_catalog.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "agent_permissions_not_locked"):
                build_report(catalog_path=bad_catalog, out_dir=Path(tmp) / "out")


    def test_duplicate_agent_ids_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_catalog = Path(tmp) / "bad-catalog.json"
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            data["agents"][1]["id"] = data["agents"][0]["id"]
            bad_catalog.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "agent_ids_invalid_or_duplicate"):
                build_report(catalog_path=bad_catalog, out_dir=Path(tmp) / "out")

    def test_duplicate_agent_names_are_rejected_case_insensitively(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_catalog = Path(tmp) / "bad-catalog.json"
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            data["agents"][1]["name"] = data["agents"][0]["name"].upper()
            bad_catalog.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "agent_names_invalid_or_duplicate"):
                build_report(catalog_path=bad_catalog, out_dir=Path(tmp) / "out")

    def test_agent_profile_requires_role_and_department_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_catalog = Path(tmp) / "bad-catalog.json"
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            data["agents"][0]["role"] = " "
            bad_catalog.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "agent_profile_fields_incomplete"):
                build_report(catalog_path=bad_catalog, out_dir=Path(tmp) / "out")

    def test_agent_department_name_must_match_department_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_catalog = Path(tmp) / "bad-catalog.json"
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            data["agents"][0]["department"] = "Departamento equivocado"
            bad_catalog.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "agent_department_name_mismatch"):
                build_report(catalog_path=bad_catalog, out_dir=Path(tmp) / "out")

    def test_report_contains_auditable_agent_profile_details(self):
        with tempfile.TemporaryDirectory() as tmp:
            report = build_report(out_dir=Path(tmp))
            self.assertEqual(len(report["agent_profiles"]), 33)
            self.assertEqual(report["agent_profiles"][0]["id"], "E001")
            self.assertEqual(report["agent_profiles"][0]["profile_type"], "existing_approved")
            self.assertEqual(report["agent_profiles"][0]["status"], "registered_not_active")
            self.assertEqual(report["agent_profiles"][0]["missing_permissions"], ["commit", "hire", "shareExternally"])
            self.assertEqual(report["agent_profiles"][-1]["id"], "A028")
            self.assertTrue(all(row["status"] == "registered_not_active" for row in report["agent_profiles"]))
            self.assertTrue(all(
                all(value is False for value in row["permissions"].values())
                for row in report["agent_profiles"]
            ))


    def test_existing_profile_permission_schema_must_match_declared_gaps(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_catalog = Path(tmp) / "bad-catalog.json"
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            data["existingAgentProfiles"][0]["missingPermissions"] = ["hire"]
            bad_catalog.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "existing_agent_permissions_incomplete_or_unlocked"):
                build_report(catalog_path=bad_catalog, out_dir=Path(tmp) / "out")

    def test_existing_profile_cannot_have_any_explicit_permission_enabled(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_catalog = Path(tmp) / "bad-catalog.json"
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            data["existingAgentProfiles"][0]["permissions"]["useAI"] = True
            bad_catalog.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "existing_agent_permissions_incomplete_or_unlocked"):
                build_report(catalog_path=bad_catalog, out_dir=Path(tmp) / "out")

    def test_agent_ids_must_be_unique_across_existing_and_new_profiles(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_catalog = Path(tmp) / "bad-catalog.json"
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            data["existingAgentProfiles"][0]["id"] = data["agents"][0]["id"]
            bad_catalog.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "agent_ids_invalid_or_duplicate"):
                build_report(catalog_path=bad_catalog, out_dir=Path(tmp) / "out")

    def test_existing_profile_source_must_be_verified(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad_catalog = Path(tmp) / "bad-catalog.json"
            data = json.loads(CATALOG.read_text(encoding="utf-8"))
            data["existingAgentProfiles"][0]["source"] = "unknown"
            bad_catalog.write_text(json.dumps(data), encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "existing_agent_source_unverified"):
                build_report(catalog_path=bad_catalog, out_dir=Path(tmp) / "out")

if __name__ == "__main__":
    unittest.main(verbosity=2)
