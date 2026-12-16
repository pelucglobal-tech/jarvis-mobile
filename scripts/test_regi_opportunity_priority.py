import unittest
from datetime import date
from scripts.regi_opportunity_priority import rank_opportunities, score_opportunity

def candidate(**changes):
    item={"name":"Sample Platform","spain_eligibility":True,"startup_cost_eur":0,
          "availability":"open","language_match":True,"payment_method_verified":True,
          "compensation_terms_verified":True,"hours_per_week":8,
          "evidence_url":"https://example.org/workers",
          "evidence_summary":"Official worker page describes Spain eligibility and payment terms.",
          "checked_at":"2026-12-10"}
    item.update(changes)
    return item

TODAY=date(2026,12,16)

class OpportunityPriorityTests(unittest.TestCase):
    def test_complete_evidence_is_priority_review_not_automatic_approval(self):
        r=score_opportunity(candidate(),today=TODAY)
        self.assertEqual(r["tier"],"priority_review")
        self.assertEqual(r["score"],100)
        self.assertFalse(r["application_authorized"])

    def test_not_eligible_from_spain_is_hard_block(self):
        r=score_opportunity(candidate(spain_eligibility=False),today=TODAY)
        self.assertEqual(r["tier"],"blocked")
        self.assertIn("not_eligible_from_spain",r["hard_blocks"])

    def test_any_startup_cost_blocks_zero_budget_plan(self):
        r=score_opportunity(candidate(startup_cost_eur=0.01),today=TODAY)
        self.assertEqual(r["tier"],"blocked")

    def test_language_requirement_failure_blocks(self):
        r=score_opportunity(candidate(language_match=False),today=TODAY)
        self.assertIn("language_requirement_not_met",r["hard_blocks"])

    def test_closed_opportunity_blocked(self):
        r=score_opportunity(candidate(availability="closed"),today=TODAY)
        self.assertIn("opportunity_marked_closed",r["hard_blocks"])

    def test_waitlist_is_not_open(self):
        r=score_opportunity(candidate(availability="waitlist"),today=TODAY)
        self.assertEqual(r["tier"],"needs_verification")
        self.assertIn("availability_not_confirmed_open",r["review_reasons"])

    def test_project_dependent_is_not_guaranteed_work(self):
        r=score_opportunity(candidate(availability="project_dependent"),today=TODAY)
        self.assertIn("project_allocation_not_guaranteed",r["review_reasons"])

    def test_stale_evidence_lowers_to_verification(self):
        r=score_opportunity(candidate(checked_at="2026-10-01"),today=TODAY)
        self.assertIn("evidence_stale",r["review_reasons"])
        self.assertNotEqual(r["tier"],"priority_review")

    def test_missing_payment_verification_requires_review(self):
        r=score_opportunity(candidate(payment_method_verified=False),today=TODAY)
        self.assertIn("payment_method_not_verified",r["review_reasons"])

    def test_future_date_requires_review(self):
        r=score_opportunity(candidate(checked_at="2027-01-01"),today=TODAY)
        self.assertIn("evidence_date_in_future",r["review_reasons"])

    def test_malformed_and_nonfinite_numeric_fields_fail_closed(self):
        for changes in ({"startup_cost_eur":float("nan")},{"startup_cost_eur":float("inf")},{"hours_per_week":float("nan")},{"availability":[]}):
            with self.subTest(changes=changes):
                r=score_opportunity(candidate(**changes),today=TODAY)
                self.assertNotEqual(r["tier"],"priority_review")

    def test_ranking_is_deterministic(self):
        r=rank_opportunities({"opportunities":[candidate(name="B",payment_method_verified=False),candidate(name="A")]},today=TODAY)
        self.assertEqual([x["name"] for x in r["ranked"]],["A","B"])

    def test_duplicate_names_flag_catalog(self):
        r=rank_opportunities({"opportunities":[candidate(),candidate()]},today=TODAY)
        self.assertFalse(r["valid"])
        self.assertIn("duplicate_opportunity_name",r["errors"])

    def test_never_applies_contacts_or_spends(self):
        r=rank_opportunities({"opportunities":[candidate()]},today=TODAY)
        self.assertEqual(r["external_actions"],0)
        self.assertEqual(r["spending_eur"],0)
        self.assertFalse(r["ranked"][0]["application_authorized"])

    def test_invalid_catalog_fails_closed(self):
        r=rank_opportunities({"opportunities":{}},today=TODAY)
        self.assertFalse(r["valid"])
        self.assertIn("opportunity_catalog_invalid",r["errors"])

if __name__ == "__main__": unittest.main()
