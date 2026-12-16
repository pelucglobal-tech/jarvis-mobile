import unittest
from datetime import date
from scripts.regi_project_performance import review_project, review_portfolio

TODAY = date(2026, 12, 16)

def project(**changes):
    row = {
        "project_id": "P-001", "name": "Pilot",
        "target_units": 100, "actual_units": 60,
        "budget_eur": 0, "spent_eur": 0, "hours_spent": 12,
        "start_date": "2026-12-01", "due_date": "2026-12-31",
        "outcome_verified": True,
        "evidence_url": "https://example.org/evidence",
        "evidence_checked_at": "2026-12-15"
    }
    row.update(changes)
    return row

class ProjectPerformanceTests(unittest.TestCase):
    def test_computes_progress_schedule_and_efficiency(self):
        r = review_project(project(), today=TODAY)
        self.assertEqual(r["progress_pct"], 60)
        self.assertEqual(r["time_elapsed_pct"], 50)
        self.assertEqual(r["schedule_variance_pp"], 10)
        self.assertEqual(r["hours_per_actual_unit"], 0.2)
        self.assertEqual(r["status"], "on_track")

    def test_over_budget_is_high_priority_review_signal(self):
        r = review_project(project(budget_eur=20, spent_eur=21), today=TODAY)
        self.assertEqual(r["status"], "over_budget")
        self.assertIn("budget_exceeded", r["review_signals"])

    def test_zero_budget_with_zero_spend_is_valid(self):
        r = review_project(project(), today=TODAY)
        self.assertEqual(r["budget_used_pct"], 0)
        self.assertNotIn("zero_budget_overrun", r["review_signals"])

    def test_zero_budget_with_spend_is_flagged(self):
        r = review_project(project(spent_eur=1), today=TODAY)
        self.assertEqual(r["status"], "over_budget")
        self.assertIn("zero_budget_overrun", r["review_signals"])

    def test_stale_evidence_never_counts_as_verified(self):
        r = review_project(project(evidence_checked_at="2026-10-01"), today=TODAY)
        self.assertEqual(r["status"], "needs_evidence")

    def test_non_https_evidence_is_rejected(self):
        r = review_project(project(evidence_url="http://example.org/evidence"), today=TODAY)
        self.assertEqual(r["status"], "needs_evidence")

    def test_progress_lag_is_detected(self):
        r = review_project(project(actual_units=10), today=TODAY)
        self.assertEqual(r["status"], "behind_schedule")

    def test_progress_ahead_is_detected(self):
        r = review_project(project(actual_units=90), today=TODAY)
        self.assertEqual(r["status"], "ahead_of_schedule")

    def test_impossible_dates_block_analysis(self):
        r = review_project(project(start_date="2026-02-31"), today=TODAY)
        self.assertEqual(r["status"], "blocked")

    def test_future_start_date_blocks_analysis(self):
        r = review_project(project(start_date="2027-01-01", due_date="2027-02-01"), today=TODAY)
        self.assertEqual(r["status"], "blocked")

    def test_nonfinite_and_boolean_numbers_are_rejected(self):
        for changes in ({"spent_eur": float("nan")}, {"target_units": float("inf")}, {"hours_spent": True}):
            with self.subTest(changes=changes):
                self.assertEqual(review_project(project(**changes), today=TODAY)["status"], "blocked")

    def test_duplicate_project_ids_are_flagged(self):
        r = review_portfolio({"projects": [project(), project(name="Second")]}, today=TODAY)
        self.assertFalse(r["valid"])
        self.assertIn("duplicate_project_id", r["errors"])

    def test_portfolio_ranks_blockers_first(self):
        r = review_portfolio({"projects": [project(name="Good"), project(name="Bad", target_units=0)]}, today=TODAY)
        self.assertEqual(r["projects"][0]["name"], "Bad")

    def test_never_authorizes_project_actions_or_spending(self):
        r = review_portfolio({"projects": [project()]}, today=TODAY)
        self.assertEqual(r["external_actions"], 0)
        self.assertEqual(r["spending_eur"], 0)
        self.assertFalse(r["projects"][0]["start_pause_funding_authorized"])

    def test_invalid_portfolio_fails_closed(self):
        r = review_portfolio({"projects": {}}, today=TODAY)
        self.assertFalse(r["valid"])
        self.assertIn("project_portfolio_invalid", r["errors"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
