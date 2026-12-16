import unittest
from datetime import date
from scripts.regi_zero_budget_tool_gate import evaluate_tool, evaluate_catalog

def good(**changes):
    item={"name":"Example Tool","pricing_status":"free","payment_card_required":False,
          "trial_only":False,"recurring_cost":"0","source_url":"https://example.com/pricing",
          "evidence":"Pricing page states free plan with no card required.",
          "checked_at":"2026-12-10"}
    item.update(changes)
    return item

class ZeroBudgetToolGateTests(unittest.TestCase):
    def test_current_free_no_card_is_only_a_review_candidate(self):
        r=evaluate_tool(good(),today=date(2026,12,16))
        self.assertEqual(r["decision"],"eligible_for_owner_review")
        self.assertTrue(r["eligible_for_owner_review"])
        self.assertFalse(r["adoption_authorized"])

    def test_paid_plan_blocked(self):
        r=evaluate_tool(good(pricing_status="paid",recurring_cost="9.99"),today=date(2026,12,16))
        self.assertEqual(r["decision"],"blocked_paid_tool")

    def test_positive_cost_blocks_even_if_label_says_free(self):
        r=evaluate_tool(good(recurring_cost="0.01"),today=date(2026,12,16))
        self.assertEqual(r["decision"],"blocked_paid_tool")

    def test_card_required_free_plan_blocked(self):
        r=evaluate_tool(good(payment_card_required=True),today=date(2026,12,16))
        self.assertEqual(r["decision"],"blocked_card_required")

    def test_integer_truthy_card_flag_is_not_accepted_as_boolean(self):
        r=evaluate_tool(good(payment_card_required=1),today=date(2026,12,16))
        self.assertIn("payment_card_requirement_invalid",r["reasons"])

    def test_trial_not_mistaken_for_free_tier(self):
        r=evaluate_tool(good(pricing_status="trial",trial_only=True),today=date(2026,12,16))
        self.assertEqual(r["decision"],"blocked_trial_only")

    def test_stale_evidence_requires_review(self):
        r=evaluate_tool(good(checked_at="2026-10-01"),today=date(2026,12,16))
        self.assertIn("pricing_evidence_stale",r["reasons"])
        self.assertFalse(r["eligible_for_owner_review"])

    def test_future_evidence_date_rejected(self):
        r=evaluate_tool(good(checked_at="2027-01-01"),today=date(2026,12,16))
        self.assertIn("evidence_date_in_future",r["reasons"])

    def test_non_https_pricing_source_rejected(self):
        r=evaluate_tool(good(source_url="http://example.com/pricing"),today=date(2026,12,16))
        self.assertIn("pricing_source_invalid",r["reasons"])

    def test_missing_evidence_rejected(self):
        r=evaluate_tool(good(evidence=""),today=date(2026,12,16))
        self.assertIn("pricing_evidence_missing_or_invalid",r["reasons"])

    def test_duplicate_tool_names_flag_catalog(self):
        r=evaluate_catalog({"tools":[good(),good()]},today=date(2026,12,16))
        self.assertFalse(r["valid"])
        self.assertIn("duplicate_tool_name",r["errors"])

    def test_no_purchase_or_external_action_possible(self):
        r=evaluate_catalog({"tools":[good()]},today=date(2026,12,16))
        self.assertFalse(r["purchase_authorized"])
        self.assertFalse(r["adoption_authorized"])
        self.assertEqual(r["spending_eur"],0)
        self.assertEqual(r["external_actions"],0)

    def test_invalid_catalog_fails_closed(self):
        r=evaluate_catalog({"tools":{}},today=date(2026,12,16))
        self.assertFalse(r["valid"])
        self.assertIn("tool_catalog_invalid",r["errors"])

if __name__ == "__main__": unittest.main()
