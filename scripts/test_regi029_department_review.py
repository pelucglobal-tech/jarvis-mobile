"""Reconcile synthetic evidence, fail on inflation and unauthorized execution."""
import copy
import unittest
from regi029_department_review import department_review
from regi_internal_executor import PLAN, build_cycle_delivery_report


class DepartmentReviewTests(unittest.TestCase):
    def setUp(self):
        self.events = [{"task_id": p["task_id"], "operation":p["operation"],
                        "status":"completed", "result":{}} for p in PLAN]
        queue = next(e for e in self.events if e["operation"]=="owner_decision_queue")
        queue["result"] = {"queue":[{"department_id":"D02","priority":"P1","review_kind":"editorial",
            "review_role":"quality","next_step":"review","acceptance_criteria":"check",
            "execution_authorized":False}]}
        registry = [{"id":f"D{i:02}","automationMode":"manual_review"} for i in range(1,43)]
        self.delivery = build_cycle_delivery_report(self.events,registry)
    def check(self, key, mutation):
        mutated = copy.deepcopy(self.delivery)
        mutation(mutated)
        checks, _ = department_review(self.events,mutated)
        self.assertIs(checks[key],False)
    def test_valid(self):
        checks,details = department_review(self.events,self.delivery)
        self.assertTrue(all(checks.values()))
        self.assertEqual(details["unique_tasks"],28)
        self.assertEqual(details["independent_department_executions_claimed"],0)
    def test_duplicate_department(self):
        self.check("complete_unique_department_map",lambda d:d["department_evidence"].append(d["department_evidence"][0]))
    def test_inflated_scope(self):
        self.check("repository_fixture_scope_reconciled",lambda d:d.__setitem__("tasks_completed_repository_scope",100))
    def test_department_count_inflation(self):
        self.check("department_projection_and_exclusions",lambda d:d["department_evidence"][0].__setitem__("related_repository_results",100))
    def test_excluded_department_not_activated(self):
        self.check("department_projection_and_exclusions",lambda d:d["department_evidence"][12].__setitem__("excluded_by_owner",False))
    def test_packet_not_executed(self):
        self.check("packets_exact_source_and_not_executed",lambda d:d["review_packets"][0].__setitem__("state","executed"))
    def test_packet_cannot_change_acceptance_criteria(self):
        self.check("packets_exact_source_and_not_executed",lambda d:d["review_packets"][0].__setitem__("acceptance_criteria","approve automatically"))
    def test_forged_hash(self):
        self.check("distinct_actual_tasks_reconciled",lambda d:d["task_evidence"][0].__setitem__("result_sha256","0"*64))
    def test_no_spending_claim(self):
        self.check("no_activation_or_side_effect_claims",lambda d:d.__setitem__("spending_eur",1))
