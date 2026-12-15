import unittest
from regi_skill_primitives import spec_project, plan_work, test_change


class RegiSkillPrimitiveTests(unittest.TestCase):
    def test_spec_requires_acceptance_and_never_authorizes(self):
        with self.assertRaisesRegex(ValueError, "project_spec_missing_fields"):
            spec_project({"title": "X"})
        out = spec_project({"title": "X", "objective": "Y", "constraints": ["0 EUR"],
                            "acceptance_criteria": ["Tests pass"]})
        self.assertFalse(out["execution_authorized"])

    def test_spec_flags_prohibited_actions(self):
        out = spec_project({"title": "X", "objective": "Y", "constraints": ["safe"],
                            "acceptance_criteria": ["review"], "requested_actions": ["publish"]})
        self.assertEqual(out["status"], "needs_owner_review")
        self.assertEqual(out["blocked_actions"], ["publish"])

    def test_plan_orders_dependencies_and_never_executes(self):
        out = plan_work([{"id": "b", "title": "B", "depends_on": ["a"]},
                         {"id": "a", "title": "A"}])
        self.assertEqual([x["id"] for x in out["tasks"]], ["a", "b"])
        self.assertFalse(out["execution_authorized"])

    def test_plan_rejects_unknown_dependency_and_cycles(self):
        with self.assertRaisesRegex(ValueError, "work_plan_unknown_dependency"):
            plan_work([{"id": "a", "title": "A", "depends_on": ["missing"]}])
        with self.assertRaisesRegex(ValueError, "work_plan_dependency_cycle"):
            plan_work([{"id": "a", "title": "A", "depends_on": ["b"]},
                       {"id": "b", "title": "B", "depends_on": ["a"]}])

    def test_test_change_does_not_claim_to_run_tests(self):
        out = test_change([{"name": "unit", "status": "passed"},
                           {"name": "integration", "status": "not_run"}])
        self.assertEqual(out["status"], "not_ready")
        self.assertFalse(out["tests_executed_by_skill"])
        self.assertFalse(out["release_approved"])

    def test_test_change_rejects_unknown_status(self):
        with self.assertRaisesRegex(ValueError, "test_evidence_status_invalid"):
            test_change([{"name": "unit", "status": "green"}])


if __name__ == "__main__":
    unittest.main()
