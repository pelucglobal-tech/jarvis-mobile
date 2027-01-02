import json
import tempfile
import unittest
import threading
from pathlib import Path
from unittest.mock import patch

from regi_internal_executor import execute, PLAN, ROLE_OWNERSHIP, ROLE_NAMES, HANDLERS

# These assertions distinguish deterministic policy screening from real role-to-role execution.
class InternalExecutorTests(unittest.TestCase):
    def test_default_plan_contains_twenty_eight_bounded_internal_audits(self):
        operations = {item["operation"] for item in PLAN}
        self.assertEqual(
            operations,
            {"department_audit", "content_queue_review", "registry_evidence_audit", "project_status_digest", "risk_and_blocker_audit", "skill_registry_audit", "department_review_plan", "research_source_triage", "automated_income_screen", "education_topic_plan", "infrastructure_preflight", "cross_department_coordination", "support_triage", "privacy_preflight", "localization_quality", "channel_metrics_readiness", "accessibility_review", "rights_clearance_preflight", "claims_quality_review", "digital_product_readiness", "sync_continuity", "support_integration", "digital_product_portfolio", "zero_cost_policy", "multi_area_readiness_matrix", "owner_decision_queue", "agent_roster_reconciliation", "agent_handler_coverage"}
        )
        self.assertEqual(len(PLAN), 28)


    def test_agent_orders_include_specific_parallel_work_mandates(self):
        from regi_internal_executor import ROLE_MANDATES
        self.assertIn("Aula Digital", ROLE_MANDATES["coordinator"])
        self.assertIn("11 controles de autonomía", ROLE_MANDATES["coordinator"])
        self.assertIn("sincronización Android-PC", ROLE_MANDATES["coordinator"])
        self.assertIn("estado real de la cuenta", ROLE_MANDATES["researcher"])
        self.assertIn("backup/restauración", ROLE_MANDATES["researcher"])
        self.assertIn("AULA-027", ROLE_MANDATES["content"])
        self.assertIn("revisión del propietario", ROLE_MANDATES["content"])
        self.assertIn("11 controles", ROLE_MANDATES["quality"])
        self.assertIn("auditoría offline", ROLE_MANDATES["quality"])
        self.assertIn("D13", ROLE_MANDATES["coordinator"])
        self.assertIn("AEPD", ROLE_MANDATES["researcher"])
        self.assertIn("10.000 Neurons/día", ROLE_MANDATES["researcher"])
        self.assertIn("62 subtítulos", ROLE_MANDATES["content"])
        self.assertIn("62 subtítulos", ROLE_MANDATES["quality"])
        self.assertIn("Android-PC", ROLE_MANDATES["coordinator"])
        self.assertIn("inferencia real", ROLE_MANDATES["coordinator"])
        self.assertIn("cuota gratuita", ROLE_MANDATES["coordinator"])
        self.assertIn("cada ciclo", ROLE_MANDATES["coordinator"])
        self.assertIn("estado HTTP", ROLE_MANDATES["researcher"])
        self.assertNotIn("51827556081", ROLE_MANDATES["coordinator"])
        self.assertNotIn("19 ahead/30 behind", ROLE_MANDATES["coordinator"])
        self.assertNotIn("51825015127", ROLE_MANDATES["researcher"])

    def test_every_internal_operation_has_one_allowlisted_agent_role(self):
        self.assertEqual(set(ROLE_OWNERSHIP), set(HANDLERS))
        self.assertEqual(set(ROLE_OWNERSHIP.values()), set(ROLE_NAMES))
        self.assertEqual(len(ROLE_OWNERSHIP), 28)
        self.assertEqual({role: list(ROLE_OWNERSHIP.values()).count(role) for role in ROLE_NAMES}, {
            "coordinator": 9, "researcher": 6, "content": 6, "quality": 7
        })

    def test_executor_issues_bounded_work_orders_to_all_four_roles(self):
        from regi_internal_executor import build_agent_orders
        orders = build_agent_orders([(item["task_id"], item["operation"]) for item in PLAN])
        self.assertEqual([order["role"] for order in orders], list(ROLE_NAMES))
        self.assertEqual([len(order["assigned_tasks"]) for order in orders], [9, 6, 6, 7])
        self.assertTrue(all(order["instruction"] for order in orders))
        self.assertTrue(all(order["execution_scope"] == "fixed_offline_read_only_handlers" for order in orders))
        self.assertTrue(all(order["llm_inference_used"] is False for order in orders))
        self.assertTrue(all(order["external_actions"] == 0 for order in orders))
        self.assertTrue(all(order["spending_eur"] == 0 for order in orders))
        self.assertTrue(all(order["owner_review_required"] for order in orders))
        assigned = [task["task_id"] for order in orders for task in order["assigned_tasks"]]
        self.assertEqual(set(assigned), {item["task_id"] for item in PLAN})
        self.assertEqual(len(assigned), len(set(assigned)))

    def test_handoff_queue_routes_results_without_executing_receiving_roles(self):
        from regi_internal_executor import build_handoff_queue
        events = [
            {"task_id": "r1", "operation": "research_source_triage", "agent_role": "researcher", "status": "completed", "result": {"source_count": 3}},
            {"task_id": "c1", "operation": "education_topic_plan", "agent_role": "content", "status": "completed", "result": {"drafts": 2}},
            {"task_id": "q1", "operation": "privacy_preflight", "agent_role": "quality", "status": "completed", "result": {"safe": True}},
            {"task_id": "x1", "operation": "risk_and_blocker_audit", "agent_role": "quality", "status": "failed"},
        ]
        queue = build_handoff_queue(events)
        self.assertEqual(len(queue), 3)
        self.assertEqual([(item["from_role"], item["to_role"]) for item in queue], [
            ("researcher", "coordinator"), ("content", "quality"), ("quality", "owner_review")
        ])
        self.assertTrue(all(item["status"] == "prepared_not_executed" for item in queue))
        self.assertTrue(all(item["result_attached"] for item in queue))
        self.assertTrue(all(isinstance(item["result_sha256"], str) and len(item["result_sha256"]) == 64 for item in queue))
        self.assertTrue(all(item["owner_review_required"] for item in queue))
        self.assertTrue(all(item["external_actions"] == 0 and item["spending_eur"] == 0 for item in queue))

    def test_handoff_audit_accepts_complete_safe_queue(self):
        from regi_internal_executor import build_handoff_queue, audit_handoff_queue
        events = [
            {"task_id": "r1", "operation": "research_source_triage", "agent_role": "researcher", "status": "completed", "result": {"source_count": 3}},
            {"task_id": "c1", "operation": "education_topic_plan", "agent_role": "content", "status": "completed", "result": {"drafts": 2}},
            {"task_id": "q1", "operation": "privacy_preflight", "agent_role": "quality", "status": "completed", "result": {"safe": True}},
        ]
        queue = build_handoff_queue(events)
        audit = audit_handoff_queue(events, queue)
        self.assertEqual(audit["status"], "handoff_queue_validated")
        self.assertEqual(audit["completed_tasks"], 3)
        self.assertEqual(audit["handoffs_checked"], 3)
        self.assertEqual(audit["errors"], [])
        self.assertFalse(audit["receiving_roles_executed"])
        self.assertTrue(audit["owner_review_required"])

    def test_handoff_audit_blocks_missing_duplicate_or_executed_handoffs(self):
        from regi_internal_executor import build_handoff_queue, audit_handoff_queue
        events = [
            {"task_id": "r1", "operation": "research_source_triage", "agent_role": "researcher", "status": "completed"},
            {"task_id": "c1", "operation": "education_topic_plan", "agent_role": "content", "status": "completed"},
        ]
        queue = build_handoff_queue(events)
        tampered = [dict(queue[0]), dict(queue[0])]
        tampered[0]["status"] = "executed"
        tampered[1]["result_sha256"] = "0" * 64
        audit = audit_handoff_queue(events, tampered)
        self.assertEqual(audit["status"], "handoff_queue_blocked")
        self.assertIn("duplicate_handoff_task", audit["errors"])
        self.assertIn("handoff_coverage_mismatch", audit["errors"])
        self.assertIn("handoff_must_not_auto_execute", audit["errors"])
        self.assertIn("handoff_result_integrity_mismatch", audit["errors"])

    def test_peer_review_checks_all_completed_results_and_assigns_reviewers(self):
        from regi_internal_executor import build_peer_review_queue, audit_peer_review_queue
        events = [
            {"task_id": "c1", "operation": "education_topic_plan", "agent_role": "content",
             "status": "completed", "result": {"external_actions": 0, "spending_eur": 0,
             "publishing_authorized": False, "owner_review_required": True}},
            {"task_id": "r1", "operation": "research_source_triage", "agent_role": "researcher",
             "status": "completed", "result": {"external_actions": 0, "spending_eur": 0}},
            {"task_id": "q1", "operation": "privacy_preflight", "agent_role": "quality",
             "status": "completed", "result": {"external_actions": 0, "spending_eur": 0}},
            {"task_id": "x1", "operation": "risk_and_blocker_audit", "agent_role": "quality",
             "status": "failed"},
        ]
        queue = build_peer_review_queue(events)
        self.assertEqual(len(queue), 3)
        self.assertEqual([item["reviewer_role"] for item in queue],
                         ["researcher", "quality", "coordinator"])
        self.assertTrue(all(item["status"] == "deterministic_safety_screen_passed" for item in queue))
        self.assertTrue(all(item["result_sha256"] for item in queue))
        self.assertEqual(audit_peer_review_queue(events, queue)["status"], "deterministic_safety_screen_validated")

    def test_peer_review_blocks_unsafe_result_and_detects_tampering(self):
        from regi_internal_executor import build_peer_review_queue, audit_peer_review_queue
        events = [{
            "task_id": "c1", "operation": "education_topic_plan", "agent_role": "content",
            "status": "completed", "result": {"external_actions": 1, "spending_eur": 5,
            "publishing_authorized": True}
        }]
        queue = build_peer_review_queue(events)
        self.assertEqual(queue[0]["status"], "deterministic_safety_screen_blocked")
        self.assertIn("external_action_flagged", queue[0]["findings"])
        self.assertIn("spending_not_zero", queue[0]["findings"])
        self.assertIn("publishing_authorized_must_remain_false", queue[0]["findings"])
        events[0]["result"]["external_actions"] = 0
        audit = audit_peer_review_queue(events, queue)
        self.assertEqual(audit["status"], "deterministic_safety_screen_blocked")
        self.assertIn("peer_review_result_integrity_mismatch", audit["errors"])
        self.assertIn("peer_review_findings_mismatch", audit["errors"])
        self.assertNotEqual(queue[0]["result_sha256"], None)
        self.assertEqual(audit["reviews_checked"], 1)

    def test_peer_review_audit_detects_modified_result_fingerprint(self):
        from regi_internal_executor import build_peer_review_queue, audit_peer_review_queue
        events = [{
            "task_id": "r1", "operation": "research_source_triage", "agent_role": "researcher",
            "status": "completed", "result": {"external_actions": 0, "spending_eur": 0}
        }]
        queue = build_peer_review_queue(events)
        queue[0]["result_sha256"] = "0" * 64
        audit = audit_peer_review_queue(events, queue)
        self.assertEqual(audit["status"], "deterministic_safety_screen_blocked")
        self.assertIn("peer_review_result_integrity_mismatch", audit["errors"])

    def test_multi_area_agent_handlers_are_offline_and_owner_gated(self):
        from regi_internal_executor import (audit_research_sources, audit_income_pipeline,
            audit_education_pipeline, audit_infrastructure_readiness)
        research = audit_research_sources()
        self.assertEqual(research["fixture_records"], 3)
        self.assertEqual(research["status_counts"]["duplicate_source"], 1)
        self.assertEqual(research["status_counts"]["blocked_non_https"], 1)
        self.assertFalse(research["network_access"])
        income = audit_income_pipeline()
        self.assertEqual(income["budget_eur"], 0)
        self.assertFalse(income["income_guaranteed"])
        self.assertFalse(income["external_actions"])
        self.assertFalse(income["publishing_authorized"])
        education = audit_education_pipeline()
        self.assertEqual(education["language"], "es")
        self.assertFalse(education["publishing_authorized"])
        self.assertIsNone(education["revenue_forecast"])
        infrastructure = audit_infrastructure_readiness()
        self.assertEqual(infrastructure["fixture_status"], "owner_review_required")
        self.assertFalse(infrastructure["secrets_read"])
        self.assertFalse(infrastructure["deployment_authorized"])
        self.assertEqual(infrastructure["budget_eur"], 0)


    def test_cross_department_coordinator_blocks_release_until_owner_approval(self):
        from regi_internal_executor import audit_cross_department_coordination
        report = audit_cross_department_coordination()
        self.assertEqual(report["tasks_total"], 4)
        self.assertEqual(report["tasks_ready_for_internal_queue"], 3)
        self.assertEqual(report["tasks_blocked"], 1)
        self.assertTrue(report["blocked_release_requires_owner_approval"])
        self.assertEqual(report["mode"], "offline_plan_validation_only")
        self.assertEqual(report["budget_eur"], 0)
        self.assertFalse(report["external_actions"])
        self.assertFalse(report["publishing_authorized"])

    def test_skill_registry_audit_reports_only_allowlisted_primitives(self):
        from regi_internal_executor import audit_skill_registry
        report = audit_skill_registry()
        self.assertEqual(report["skills_registered"],
                         ["plan_work", "spec_project", "test_change"])
        self.assertEqual(report["skills_callable"], 3)
        self.assertEqual(report["portable_skills_loaded"],
                         ["content", "coordinator", "operations", "quality", "researcher"])
        self.assertEqual(report["portable_skill_count"], 5)
        self.assertFalse(report["portable_skills_execution_authorized"])
        self.assertEqual(report["planner_status"], "plan_validated")
        self.assertEqual(report["validated_plan_order"], [
            "department_catalog_review", "project_status_review",
            "risk_review", "owner_summary"
        ])
        self.assertFalse(report["plan_execution_authorized"])
        self.assertFalse(report["execution_authorized"])
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)

    def test_department_review_plan_uses_real_42_department_registry(self):
        from regi_internal_executor import audit_department_review_plan
        report = audit_department_review_plan()
        self.assertEqual(report["departments_in_catalogue"], 42)
        self.assertEqual(report["departments_in_review_plan"], 41)
        self.assertEqual(report["priority_departments_first"][:2], ["D12", "D14"])
        self.assertNotIn("D13", report["priority_departments_first"])
        self.assertEqual(report["excluded_department_ids"], ["D13"])
        self.assertEqual(report["planner_status"], "plan_validated")
        self.assertFalse(report["plan_execution_authorized"])
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)


    def test_new_multi_area_handlers_are_fixture_only_and_owner_gated(self):
        from regi_internal_executor import (audit_support_triage, audit_privacy_preflight,
            audit_localization_quality, audit_channel_metrics_readiness)
        support = audit_support_triage()
        self.assertFalse(support["message_sent"])
        self.assertTrue(support["fixture_only"])
        privacy = audit_privacy_preflight()
        self.assertEqual(privacy["status"], "blocked_missing_privacy_controls")
        self.assertFalse(privacy["personal_data_read"])
        localization = audit_localization_quality()
        self.assertEqual(localization["language"], "es")
        self.assertFalse(localization["publication_authorized"])
        metrics = audit_channel_metrics_readiness()
        self.assertEqual(metrics["status"], "blocked_missing_owner_data")
        self.assertIsNone(metrics["revenue_forecast"])
        for report in (support, privacy, localization, metrics):
            self.assertTrue(report["owner_review_required"])


    def test_new_content_safety_agents_block_missing_evidence(self):
        from regi_internal_executor import (audit_accessibility_review, audit_rights_clearance_preflight,
            audit_claims_quality_review, audit_digital_product_readiness)
        accessibility = audit_accessibility_review()
        self.assertEqual(accessibility["status"], "blocked_accessibility_gaps")
        rights = audit_rights_clearance_preflight()
        self.assertEqual(rights["status"], "blocked_rights_evidence")
        claims = audit_claims_quality_review()
        self.assertFalse(claims["claims_independently_verified"])
        product = audit_digital_product_readiness()
        self.assertEqual(product["budget_eur"], 0)
        self.assertFalse(product["sales_enabled"])
        for report in (accessibility, rights, claims, product):
            self.assertFalse(report["publication_authorized"] if "publication_authorized" in report else False)
            self.assertTrue(report["owner_review_required"])


    def test_new_operational_agents_check_sync_support_products_and_zero_cost(self):
        from regi_internal_executor import audit_sync_continuity, audit_support_integration
        from regi_internal_executor import audit_digital_product_portfolio, audit_zero_cost_policy
        sync = audit_sync_continuity()
        self.assertEqual(sync["status"], "ready_for_owner_device_test")
        self.assertEqual(sync["required_assets"], {
            "index.html": True,
            "preview/v0835/index.html": True,
            "preview/v0835/regi-cloud-sync-ui.js": True,
            "preview/v0835/manifest.webmanifest": True,
            "preview/v0835/sw.js": True,
        })
        self.assertFalse(sync["cross_device_verified"])
        self.assertFalse(sync["cloud_write_performed"])
        support = audit_support_integration()
        self.assertEqual(support["status"], "integration_pending")
        self.assertEqual(support["messages_sent"], 0)
        self.assertFalse(support["customer_data_read"])
        portfolio = audit_digital_product_portfolio()
        self.assertEqual(portfolio["products_expected"], 3)
        self.assertEqual(portfolio["products_ready"], 3)
        self.assertEqual(portfolio["missing_files"], {
            "kit-practico-ia-v1": [],
            "kit-calendario-editorial-30-dias": [],
            "kit-procesos-pequenos-negocios": [],
        })
        self.assertFalse(portfolio["sales_enabled"])
        self.assertFalse(portfolio["publishing_authorized"])
        policy = audit_zero_cost_policy()
        self.assertEqual(policy["status"], "policy_passed")
        self.assertEqual(policy["budget_eur"], 0)
        self.assertFalse(policy["secrets_read"])


    def test_multi_area_readiness_matrix_checks_all_departments_without_activation(self):
        from regi_internal_executor import audit_multi_area_readiness_matrix
        report = audit_multi_area_readiness_matrix()
        self.assertEqual(report["departments_checked"], 42)
        self.assertGreater(report["departments_with_existing_or_scheduled_automation"], 0)
        self.assertGreater(report["departments_blocked_or_waiting_for_integration"], 0)
        self.assertEqual(report["agent_profiles_activated"], 0)
        self.assertEqual(report["permission_changes"], 0)
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)
        self.assertTrue(report["owner_review_required"])



    def test_owner_decision_queue_prioritizes_blockers_and_requires_owner_review(self):
        from regi_internal_executor import audit_owner_decision_queue
        report = audit_owner_decision_queue()
        self.assertEqual(report["departments_checked"], 42)
        self.assertGreater(report["priority_1_owner_decisions"], 0)
        self.assertGreater(report["priority_2_integrations"], 0)
        self.assertGreater(report["priority_3_manual_reviews"], 0)
        self.assertEqual(report["queue_items"], sum([
            report["priority_1_owner_decisions"],
            report["priority_2_integrations"],
            report["priority_3_manual_reviews"],
        ]))
        self.assertEqual(report["agent_profiles_activated"], 0)
        self.assertEqual(report["permissions_changed"], 0)
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)
        self.assertTrue(report["owner_review_required"])
        priorities = [item["priority"] for item in report["queue"]]
        self.assertEqual(priorities, sorted(priorities))



    def test_operations_queue_excludes_d13_and_separates_owner_and_internal_review(self):
        from regi_internal_executor import audit_owner_decision_queue
        with tempfile.TemporaryDirectory() as tmp, patch("regi_internal_executor.OUT", Path(tmp)):
            report = audit_owner_decision_queue()
            output = json.loads((Path(tmp) / "regi-operations-review-queue.json").read_text(encoding="utf-8"))
            self.assertEqual(output["queue"], report["queue"])
            self.assertTrue((Path(tmp) / "regi-operations-review-queue.md").is_file())
        rows = report["queue"]
        self.assertEqual(report["excluded_department_ids"], ["D13"])
        self.assertEqual(report["departments_eligible"], 41)
        self.assertEqual(report["queue_items"] + report["repository_evidence_gap_items"]
                         + report["existing_or_scheduled_with_repository_evidence"], 41)
        self.assertNotIn("D13", {r["department_id"] for r in rows})
        self.assertEqual([r["department_id"] for r in rows if r["priority"] == 3][:3],
                         ["D12", "D14", "D41"])
        for row in rows:
            self.assertEqual(row["owner_decision_needed_now"], row["priority"] == 1)
            self.assertFalse(row["execution_authorized"])
            self.assertTrue(row["review_role"] and row["review_artifact"] and row["acceptance_criteria"] and row["scope"])
        self.assertFalse(report["runtime_success_verified"])
        self.assertFalse(report["execution_authorized"])
        self.assertEqual(report["ai_calls"], 0)

    def test_operations_queue_keeps_repository_evidence_gaps_separate_and_validates_join(self):
        from copy import deepcopy
        from regi_operations_queue import build_operations_queue
        from regi_registry_evidence_audit import build_report
        root = Path(__file__).resolve().parents[1]
        catalog = json.loads((root / "preview/v0835/regi-org-catalog-v1.json").read_text(encoding="utf-8"))["departments"]
        registry = json.loads((root / "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json").read_text(encoding="utf-8"))["departments"]
        with tempfile.TemporaryDirectory() as tmp:
            evidence = build_report(root=root, out_dir=Path(tmp))["departments"]
        missing = next(row for row in evidence if row["department_id"] == "D07")
        missing["status"] = "evidence_missing"
        snapshot = deepcopy((catalog, registry, evidence))
        result = build_operations_queue(catalog, registry, evidence)
        self.assertEqual((catalog, registry, evidence), snapshot)
        gap = next(row for row in result["repository_evidence_gap_queue"] if row["department_id"] == "D07")
        self.assertEqual(gap["evidence_status"], "evidence_missing")
        self.assertEqual(gap["automation_mode"], "existing_pipeline")
        self.assertFalse(gap["execution_authorized"])
        self.assertFalse(gap["runtime_success_verified"])
        self.assertNotIn("D07", {row["department_id"] for row in result["queue"]})
        invalid = deepcopy(evidence)
        invalid[0]["handler"] = "unrelated_handler"
        with self.assertRaisesRegex(ValueError, "operations_stale_evidence"):
            build_operations_queue(catalog, registry, invalid)
        invalid = deepcopy(evidence)
        invalid[0]["department_id"] = invalid[1]["department_id"]
        with self.assertRaisesRegex(ValueError, "operations_department_ids_mismatch"):
            build_operations_queue(catalog, registry, invalid)
        invalid = deepcopy(evidence)
        next(row for row in invalid if row["status"] == "evidence_present")["trigger_verified"] = False
        with self.assertRaisesRegex(ValueError, "operations_evidence_inconsistent"):
            build_operations_queue(catalog, registry, invalid)
        invalid = deepcopy(evidence)
        next(row for row in invalid if row["department_id"] == "D12")["status"] = "evidence_present"
        with self.assertRaisesRegex(ValueError, "operations_evidence_status_invalid"):
            build_operations_queue(catalog, registry, invalid)

    def test_agent_roster_reconciliation_maps_supported_profiles_and_keeps_unmapped_inactive(self):
        from regi_internal_executor import audit_agent_roster_reconciliation
        report = audit_agent_roster_reconciliation()
        self.assertEqual(report["departments_checked"], 42)
        self.assertEqual(report["new_profiles_expected"], 61)
        self.assertEqual(report["new_profiles_found"], 61)
        self.assertEqual(report["total_profiles_declared"], 66)
        self.assertEqual(report["profiles_mapped_to_bounded_offline_handlers"], 55)
        self.assertEqual(report["profiles_blocked_for_owner_decision"], 6)
        self.assertEqual(report["profiles_without_handler_mapping"], 0)
        self.assertEqual(
            {row["department_id"] for row in report["blocked_profiles"]}, {"D03", "D21"}
        )
        self.assertTrue(all(
            row["profile_status"] == "registered_not_active"
            and row["bounded_handlers"] == []
            for row in report["blocked_profiles"]
        ))
        self.assertTrue(all(
            row["department_id"] not in {"D03", "D21"}
            for row in report["mapped_profiles"]
        ))
        self.assertEqual(report["profile_status_counts"], {"registered_not_active": 61})
        self.assertEqual(report["agent_profiles_activated"], 0)
        self.assertEqual(report["permissions_changed"], 0)
        self.assertEqual(report["ai_calls"], 0)
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)
        self.assertTrue(report["owner_review_required"])


    def test_agent_handler_coverage_resolves_every_mapped_profile_to_allowlisted_handlers(self):
        from regi_internal_executor import audit_agent_handler_coverage, HANDLERS
        report = audit_agent_handler_coverage()
        self.assertEqual(report["status"], "coverage_passed")
        self.assertEqual(report["profiles_checked"], 61)
        self.assertEqual(report["profiles_with_bounded_handlers"], 55)
        self.assertEqual(report["profiles_blocked_for_owner_decision"], 6)
        self.assertGreater(report["handler_references_checked"], 0)
        self.assertEqual(report["unique_handlers_referenced"], 26)
        self.assertEqual(report["allowlisted_handlers_available"], len(HANDLERS))
        self.assertEqual(report["missing_handler_references"], [])
        self.assertEqual(report["agent_profiles_activated"], 0)
        self.assertEqual(report["permissions_changed"], 0)
        self.assertEqual(report["ai_calls"], 0)
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)
        self.assertTrue(report["owner_review_required"])


    def test_rejects_empty_plan(self):
        with self.assertRaisesRegex(ValueError, "execution_plan_invalid"):
            execute([], Path(tempfile.gettempdir()) / "unused.jsonl", "test")

    def test_rejects_unknown_operation(self):
        with self.assertRaisesRegex(ValueError, "execution_operation_not_allowlisted"):
            execute([{"task_id": "x", "operation": "publish"}], Path(tempfile.gettempdir()) / "unused.jsonl", "test")

    def test_rejects_duplicate_task_ids(self):
        plan = [{"task_id": "x", "operation": "department_audit"},
                {"task_id": "x", "operation": "content_queue_review"}]
        with self.assertRaisesRegex(ValueError, "execution_task_id_invalid_or_duplicate"):
            execute(plan, Path(tempfile.gettempdir()) / "unused.jsonl", "test")

    def test_rejects_extra_task_fields(self):
        with self.assertRaisesRegex(ValueError, "execution_task_schema_invalid"):
            execute([{"task_id": "x", "operation": "department_audit", "command": "rm -rf /"}],
                    Path(tempfile.gettempdir()) / "unused.jsonl", "test")


    def test_rejects_repeated_operation(self):
        plan = [{"task_id": "x", "operation": "department_audit"},
                {"task_id": "y", "operation": "department_audit"}]
        with self.assertRaisesRegex(ValueError, "execution_operation_duplicate"):
            execute(plan, Path(tempfile.gettempdir()) / "unused.jsonl", "test")

    def test_independent_tasks_run_concurrently(self):
        with tempfile.TemporaryDirectory() as tmp:
            barrier = threading.Barrier(2)
            def handler():
                barrier.wait(timeout=2)
                return {"ok": True}
            with patch("regi_internal_executor.HANDLERS", {
                "department_audit": handler,
                "content_queue_review": handler
            }), patch("regi_internal_executor.OUT", Path(tmp) / "out"):
                result = execute([
                    {"task_id": "a", "operation": "department_audit"},
                    {"task_id": "b", "operation": "content_queue_review"}
                ], Path(tmp) / "journal.jsonl", "parallel-test")
            self.assertEqual(result["tasks_completed"], 2)
            self.assertEqual(result["tasks_failed"], 0)
            self.assertEqual(result["agent_role_summary"]["coordinator"]["tasks_completed"], 1)
            self.assertEqual(result["agent_role_summary"]["content"]["tasks_completed"], 1)

    def test_current_run_cross_role_reconciliation_records_evidence(self):
        plan = [
            {"task_id": "left", "operation": "department_audit"},
            {"task_id": "right", "operation": "registry_evidence_audit"},
        ]
        for count, expected in ((42, "matched"), (41, "blocked_inconsistent_counts"),
                                (True, "blocked_invalid_count")):
            with self.subTest(count=count), tempfile.TemporaryDirectory() as tmp:
                out = Path(tmp) / "out"
                with patch("regi_internal_executor.HANDLERS", {
                    "department_audit": lambda: {"departments_checked": 42},
                    "registry_evidence_audit": lambda: {"departments_checked": count},
                }), patch("regi_internal_executor.OUT", out):
                    if expected == "matched":
                        execute(plan, Path(tmp) / "journal.jsonl", "reconcile-test")
                    else:
                        with self.assertRaisesRegex(RuntimeError, "internal_cross_role_reconciliation_failed"):
                            execute(plan, Path(tmp) / "journal.jsonl", "reconcile-test")
                summary = json.loads((out / "regi-internal-execution-summary.json").read_text())
                result = summary["cross_role_result_reconciliation"]
                self.assertEqual(result["checks"][0]["status"], expected)
                self.assertEqual(result["not_checked"], 3)
                self.assertEqual(result["blocked"], int(expected.startswith("blocked")))
                self.assertEqual([row["role"] for row in result["checks"][0]["sources"]],
                                 ["coordinator", "researcher"])
                self.assertTrue(all(len(row["result_sha256"]) == 64 for row in result["checks"][0]["sources"]))
                self.assertTrue(result["owner_review_required"])
                self.assertFalse(result["agent_activation"])

    def test_cost_department_reviews_from_real_configuration(self):
        from regi_internal_executor import audit_zero_cost_policy
        plan = [{"task_id": "cost", "operation": "zero_cost_policy"}]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "out"
            with patch("regi_internal_executor.OUT", out):
                report = execute(plan, Path(tmp) / "journal.jsonl", "cost-review")
            result = report["events"][0]["result"]["department_cost_review"]
            self.assertEqual(result["departments_reviewed"], 2)
            self.assertEqual([row["department_id"] for row in result["departments"]], ["D08", "D35"])
            self.assertEqual(result["departments"][0]["status"], "policy_checks_passed")
            self.assertEqual(result["departments"][1]["status"], "account_verification_required")
            self.assertTrue(all(not row["account_quota_verified"] for row in result["departments"][1]["providers"]))
            self.assertFalse(result["execution_authorized"])
            self.assertEqual(result["agent_profiles_activated"], 0)
            self.assertEqual(result["spending_eur"], 0)
            self.assertEqual(result["ai_calls"], 0)
            self.assertEqual(result["external_actions"], 0)
            self.assertEqual(json.loads((out / "regi-internal-execution-summary.json").read_text())
                             ["events"][0]["result"]["department_cost_review"], result)

    def test_cost_department_review_blocks_scope_mismatch_and_handles_unknown_flags(self):
        from regi_internal_executor import review_zero_cost_departments
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "governance").mkdir()
            (root / "cloudflare").mkdir()
            registry = root / "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json"
            rows = [
                {"id": "D08", "automationMode": "manual_review", "handler": "internal_cost_review"},
                {"id": "D35", "automationMode": "manual_review", "handler": "free_tier_and_cost_review"},
            ]
            registry.write_text(json.dumps({"departments": rows}))
            (root / "cloudflare/wrangler.toml").write_text('[vars]\nREGI_CLOUDFLARE_AI_ENABLED = "true"\n')
            review = review_zero_cost_departments(root, {"initialBudgetEUR": 1})
            self.assertEqual(review["departments"][0]["status"], "policy_checks_blocked")
            self.assertTrue(all(row["status"] == "configuration_needs_review"
                                for row in review["departments"][1]["providers"]))
            rows[1]["automationMode"] = "blocked_owner_decision"
            registry.write_text(json.dumps({"departments": rows}))
            with self.assertRaisesRegex(ValueError, "cost_department_scope_invalid:D35"):
                review_zero_cost_departments(root, {})

    def test_runs_only_registered_internal_handlers_and_journals(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = Path(tmp) / "journal.jsonl"
            with patch("regi_internal_executor.HANDLERS", {
                "department_audit": lambda: {"departments_checked": 42}
            }), patch("regi_internal_executor.OUT", Path(tmp) / "out"):
                result = execute([{"task_id": "audit", "operation": "department_audit"}],
                                 journal, "run-123")
            self.assertEqual(result["tasks_completed"], 1)
            self.assertEqual(result["external_actions"], 0)
            events = [json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines()]
            self.assertEqual([event["status"] for event in events], ["started", "completed"])
            event = events[-1]
            self.assertEqual(event["run_id"], "run-123")
            self.assertEqual(event["agent_role"], "coordinator")
            self.assertEqual(event["result"]["departments_checked"], 42)
            self.assertEqual(result["agent_role_summary"]["coordinator"]["tasks_completed"], 1)
            self.assertEqual(result["agent_role_summary"]["researcher"]["tasks_total"], 0)

    def test_caps_concurrency_at_three_workers(self):
        with tempfile.TemporaryDirectory() as tmp:
            active = 0
            maximum = 0
            lock = threading.Lock()
            release = threading.Event()
            entered = threading.Event()
            def handler():
                nonlocal active, maximum
                with lock:
                    active += 1
                    maximum = max(maximum, active)
                    if active >= 3:
                        entered.set()
                release.wait(timeout=2)
                with lock:
                    active -= 1
                # Provide the count fields consumed by current-run reconciliation.
                return {"ok": True, "departments_checked": 42, "new_profiles_found": 61,
                        "profiles_checked": 61, "profiles_mapped_to_bounded_offline_handlers": 55,
                        "profiles_with_bounded_handlers": 55, "profiles_blocked_for_owner_decision": 6}
            handlers = {
                "department_audit": handler,
                "content_queue_review": handler,
                "registry_evidence_audit": handler,
                "project_status_digest": handler,
                "risk_and_blocker_audit": handler,
                "skill_registry_audit": handler,
                "department_review_plan": handler,
                "research_source_triage": handler,
                "automated_income_screen": handler,
                "education_topic_plan": handler,
                "infrastructure_preflight": handler,
                "cross_department_coordination": handler,
                "support_triage": handler,
                "privacy_preflight": handler,
                "localization_quality": handler,
                "channel_metrics_readiness": handler,
                "accessibility_review": handler,
                "rights_clearance_preflight": handler,
                "claims_quality_review": handler,
                "digital_product_readiness": handler,
                "sync_continuity": handler,
                "support_integration": handler,
                "digital_product_portfolio": handler,
                "zero_cost_policy": handler,
                "multi_area_readiness_matrix": handler,
                "owner_decision_queue": handler,
                "agent_roster_reconciliation": handler,
                "agent_handler_coverage": handler,
            }
            result_box = []
            def run():
                with patch("regi_internal_executor.HANDLERS", handlers), patch(
                    "regi_internal_executor.OUT", Path(tmp) / "out"
                ), patch("regi_profile_reviewers.run_profile_reviews", return_value={"review_jobs_failed": 0}):
                    result_box.append(execute(PLAN, Path(tmp) / "journal.jsonl", "cap-test"))
            thread = threading.Thread(target=run)
            thread.start()
            self.assertTrue(entered.wait(timeout=2))
            release.set()
            thread.join(timeout=3)
            self.assertFalse(thread.is_alive())
            self.assertEqual(maximum, 3)
            self.assertEqual(result_box[0]["tasks_completed"], 28)

    def test_failure_is_recorded_and_not_retried(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = Path(tmp) / "journal.jsonl"
            with patch("regi_internal_executor.HANDLERS", {
                "department_audit": lambda: (_ for _ in ()).throw(ValueError("do not expose details"))
            }), patch("regi_internal_executor.OUT", Path(tmp) / "out"):
                with self.assertRaisesRegex(RuntimeError, "internal_execution_task_failed"):
                    execute([{"task_id": "audit", "operation": "department_audit"}],
                            journal, "run-456")
            events = [json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines()]
            self.assertEqual([event["status"] for event in events], ["started", "failed"])
            self.assertEqual(events[-1]["error_type"], "ValueError")
            self.assertNotIn("do not expose details", journal.read_text(encoding="utf-8"))


class CycleDeliveryEvidenceTests(unittest.TestCase):
    def registry(self):
        from regi_internal_executor import ROOT
        return json.loads((ROOT / "governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json").read_text())["departments"]

    def test_scopes_and_shared_department_links_are_distinct(self):
        from regi_internal_executor import build_cycle_delivery_report, FIXTURE_OPERATIONS, REPOSITORY_OPERATIONS
        self.assertEqual(FIXTURE_OPERATIONS | REPOSITORY_OPERATIONS, set(HANDLERS))
        self.assertFalse(FIXTURE_OPERATIONS & REPOSITORY_OPERATIONS)
        events = [
            {"task_id":"r1","operation":"research_source_triage","status":"completed","result":{"fixture_records":3}},
            {"task_id":"p1","operation":"digital_product_portfolio","status":"completed","result":{"products_ready":3}},
            {"task_id":"s1","operation":"sync_continuity","status":"failed"},
        ]
        report = build_cycle_delivery_report(events,self.registry())
        self.assertEqual(report["unique_tasks"],3)
        self.assertEqual(report["tasks_completed_repository_scope"],1)
        self.assertEqual(report["tasks_completed_fixture_scope"],1)
        self.assertEqual(report["tasks_failed"],1)
        self.assertEqual(report["departments_reported"],42)
        self.assertTrue(all(not row["autonomous_agent_active"] for row in report["department_evidence"]))
        excluded = next(r for r in report["department_evidence"] if r["department_id"]=="D13")
        self.assertTrue(excluded["excluded_by_owner"])
        self.assertEqual(excluded["evidence"],[])
        self.assertEqual(report["agent_profiles_activated"],0)
        self.assertEqual(report["spending_eur"],0)

    def test_real_queue_packets_remain_prepared_and_have_source(self):
        from regi_internal_executor import build_cycle_delivery_report
        item = {"department_id":"D08","priority":3,"review_kind":"internal_review",
                "review_role":"coordinator","next_step":"human_review_required",
                "acceptance_criteria":"Check evidence","execution_authorized":False}
        event = {"task_id":"q1","operation":"owner_decision_queue","status":"completed","result":{"queue":[item]}}
        report=build_cycle_delivery_report([event],self.registry())
        self.assertEqual(report["review_packets_prepared"],1)
        packet=report["review_packets"][0]
        self.assertEqual(packet["source_task_id"],"q1")
        self.assertFalse(packet["execution_authorized"])
        self.assertEqual(packet["state"],"prepared_not_executed")
        item["execution_authorized"]=True
        with self.assertRaisesRegex(ValueError,"unsafe_review_packet"):
            build_cycle_delivery_report([event],self.registry())

    def test_duplicate_task_evidence_rejected(self):
        from regi_internal_executor import build_cycle_delivery_report
        event={"task_id":"a","operation":"department_audit","status":"completed","result":{}}
        with self.assertRaisesRegex(ValueError,"duplicate_task_evidence"):
            build_cycle_delivery_report([event,event],self.registry())


class ProfileReviewExecutionTests(unittest.TestCase):
    def test_complete_real_cycle_executes_eighteen_named_bounded_reviewers(self):
        import os
        from regi_profile_reviewers import PROFILES
        from regi_internal_executor import ROOT
        cwd=Path.cwd()
        try:
            os.chdir(ROOT)  # Match the workflow's real CLI entrypoint.
            with tempfile.TemporaryDirectory() as tmp, patch("regi_internal_executor.OUT", Path(tmp)/"out"):
                from regi054_workflow_review import workflow_review
                static_checks, _ = workflow_review(ROOT)
                if all(static_checks.values()):
                    report=execute(PLAN,Path(tmp)/"journal.jsonl","profile-pilot")
                else:
                    with self.assertRaisesRegex(RuntimeError,"internal_profile_review_failed"):
                        execute(PLAN,Path(tmp)/"journal.jsonl","profile-pilot")
                    report=json.loads((Path(tmp)/"out/regi-internal-execution-summary.json").read_text())
        finally:
            os.chdir(cwd)
        reviewers=report["profile_review_execution"]
        self.assertEqual(report["tasks_completed"],28)
        self.assertEqual(reviewers["unique_profile_review_jobs_executed"],18)
        self.assertEqual(reviewers["review_jobs_passed"],18 if all(static_checks.values()) else 17)
        self.assertEqual({r["profile_id"] for r in reviewers["results"]},set(PROFILES))
        self.assertEqual(reviewers["autonomous_agents_activated"],0)
        product=next(r for r in reviewers["results"] if r["profile_id"]=="A044")
        self.assertEqual(product["department_id"],"D25")
        self.assertEqual(product["review_details"]["guide_templates_count"],25)
        self.assertEqual(len(product["review_details"]["sample_mapping"]),5)
        self.assertFalse(product["review_details"]["sales_enabled"])
        rights=next(r for r in reviewers["results"] if r["profile_id"]=="A047")
        self.assertEqual(rights["department_id"],"D28")
        self.assertEqual(rights["input_task_ids"],["REGI-INT-018"])
        self.assertEqual(rights["review_details"]["pending_category_count"],11)
        self.assertEqual(rights["review_details"]["release_status"],"blocked_pending_rights_evidence")
        self.assertFalse(rights["review_details"]["rights_verified"])
        ux=next(r for r in reviewers["results"] if r["profile_id"]=="A060")
        self.assertEqual(ux["department_id"],"D41")
        self.assertEqual(ux["input_task_ids"],["REGI-INT-017"])
        self.assertEqual(ux["review_details"]["department_count"],42)
        self.assertFalse(ux["review_details"]["wcag_compliance_verified"])
        self.assertFalse(ux["review_details"]["physical_device_verified"])
        permissions=next(r for r in reviewers["results"] if r["profile_id"]=="A033")
        self.assertEqual(permissions["department_id"],"D11")
        self.assertEqual(permissions["input_task_ids"],["REGI-INT-001","REGI-INT-027"])
        self.assertEqual(permissions["review_details"]["profiles_checked"],66)
        self.assertEqual(permissions["review_details"]["legacy_missing_permission_cells"],15)
        self.assertFalse(permissions["review_details"]["live_account_permissions_verified"])
        self.assertFalse(permissions["review_details"]["execution_authorized"])
        workflow=next(r for r in reviewers["results"] if r["profile_id"]=="A051")
        self.assertEqual(workflow["department_id"],"D32")
        self.assertEqual(workflow["input_task_ids"],["REGI-INT-003"])
        self.assertEqual(workflow["checks"],static_checks)
        self.assertEqual(workflow["status"],"review_passed" if all(static_checks.values()) else "review_failed")
        self.assertFalse(workflow["review_details"]["workflow_execution_authorized"])
        continuity=next(r for r in reviewers["results"] if r["profile_id"]=="A057")
        self.assertEqual(continuity["department_id"],"D38")
        self.assertEqual(continuity["input_task_ids"],["REGI-INT-005"])
        self.assertEqual(continuity["review_details"]["card_count"],45)
        self.assertEqual(continuity["review_details"]["detected_faults"],{"AUSENTE":1,"CAMBIADO":1,"COINCIDE":5})
        self.assertFalse(continuity["review_details"]["real_memory_recovered"])
        self.assertFalse(continuity["review_details"]["cross_device_verified"])
        documentary=next(r for r in reviewers["results"] if r["profile_id"]=="A045")
        self.assertEqual(documentary["department_id"],"D26")
        self.assertEqual(documentary["input_task_ids"],["REGI-INT-003"])
        self.assertEqual(documentary["review_details"]["stage_result_counts"],[0,1,1,2])
        self.assertFalse(documentary["review_details"]["real_queue_verified"])
        planning=next(r for r in reviewers["results"] if r["profile_id"]=="A055")
        self.assertEqual(planning["department_id"],"D36")
        self.assertEqual(planning["input_task_ids"],["REGI-INT-004","REGI-INT-005","REGI-INT-021","REGI-INT-026"])
        self.assertEqual(planning["review_details"]["milestones_reported"],6)
        self.assertFalse(planning["review_details"]["execution_authorized"])
        self.assertNotIn("A050",PROFILES)
        for row in reviewers["results"]:
            self.assertTrue(row["checks"])
            self.assertTrue(row["input_task_ids"])
            self.assertFalse(row["profile_permissions_changed"])
            self.assertFalse(row["persistent_agent_activation"])
            self.assertEqual(row["spending_eur"],0)
        from regi_profile_reviewers import run_profile_reviews
        delivery=report["cycle_delivery_evidence"]
        delivery["task_evidence"][0]["result_sha256"]="0"*64
        tampered=run_profile_reviews(root=ROOT, run_id="tampered-test",
            expected_tasks=[(t["task_id"],t["operation"]) for t in PLAN],
            events=report["events"], delivery=delivery, handoffs=report["handoff_queue"],
            peer_reviews=report["peer_review_queue"],
            catalog=json.loads((ROOT/"preview/v0835/regi-org-catalog-v1.json").read_text()),
            ledger=json.loads((ROOT/"agents/REGI_AUTONOMY_EVIDENCE_LEDGER.json").read_text()))
        self.assertEqual(tampered["review_jobs_failed"],2 if all(static_checks.values()) else 3)
        self.assertEqual(next(r for r in tampered["results"] if r["profile_id"]=="A025")["status"],"review_failed")

    def test_reviewer_flags_do_not_allow_unsafe_result(self):
        from regi_profile_reviewers import walk_flags
        self.assertEqual(walk_flags({"external_actions":False,"nested":{"spending_eur":0}}),[])
        self.assertIn("nonzero_or_unverified_spending_eur",walk_flags({"nested":{"spending_eur":1}}))
        self.assertIn("unsafe_deployment_authorized",walk_flags({"deployment_authorized":True}))
        self.assertIn("unsafe_secrets_read",walk_flags({"secrets_read":True}))


if __name__ == "__main__":
    unittest.main()
