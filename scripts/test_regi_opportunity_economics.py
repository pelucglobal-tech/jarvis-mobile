import unittest
from scripts.regi_opportunity_economics import analyze_records

def row(**overrides):
    value = {"platform":"ExampleTasks","currency":"EUR","gross_received":"20.00",
             "fees":"2","costs":"1","hours":"2",
             "status":"completed","evidence":{"verified":True,"reference":"receipt-001"}}
    value.update(overrides)
    return value

class OpportunityEconomicsTests(unittest.TestCase):
    def test_net_hourly_rate_uses_verified_completed_records(self):
        r=analyze_records({"records":[row()]})
        self.assertTrue(r["valid"])
        self.assertEqual(r["realized"][0]["net_received"],"17.00")
        self.assertEqual(r["realized"][0]["net_per_hour"],"8.50")

    def test_estimates_never_count_as_income(self):
        r=analyze_records({"records":[row(status="estimate")]})
        self.assertEqual(r["realized"],[])
        self.assertEqual(r["estimates_excluded"],1)

    def test_unverified_completed_record_is_excluded(self):
        r=analyze_records({"records":[row(evidence={"verified":False,"reference":"x"})]})
        self.assertEqual(r["realized"],[])
        self.assertEqual(r["unverified_excluded"],1)

    def test_currency_totals_are_separate(self):
        r=analyze_records({"records":[row(),row(currency="USD",evidence={"verified":True,"reference":"receipt-002"})]})
        self.assertEqual({x["currency"] for x in r["realized"]},{"EUR","USD"})
        self.assertEqual(len(r["realized"]),2)

    def test_aggregates_same_platform_and_currency(self):
        r=analyze_records({"records":[row(),row(gross_received="10",fees="0",costs="0",hours="1",evidence={"verified":True,"reference":"receipt-002"})]})
        self.assertEqual(len(r["realized"]),1)
        self.assertEqual(r["realized"][0]["verified_records"],2)
        self.assertEqual(r["realized"][0]["net_received"],"27.00")

    def test_rejects_negative_or_nonfinite_amounts(self):
        for bad in ("-1","NaN","Infinity",True):
            with self.subTest(value=bad):
                r=analyze_records({"records":[row(gross_received=bad)]})
                self.assertFalse(r["valid"])
                self.assertEqual(r["realized"],[])

    def test_rejects_zero_hours(self):
        r=analyze_records({"records":[row(hours="0")]})
        self.assertFalse(r["valid"])
        self.assertIn("record_0:hours_invalid",r["errors"])

    def test_rejects_invalid_currency_code(self):
        r=analyze_records({"records":[row(currency="EURO")]})
        self.assertFalse(r["valid"])
        self.assertIn("record_0:currency_invalid",r["errors"])

    def test_never_spends_or_performs_external_actions(self):
        r=analyze_records({"records":[row()]})
        self.assertEqual(r["external_actions"],0)
        self.assertEqual(r["spending_eur"],0)

    def test_malformed_input_fails_closed(self):
        r=analyze_records({"records":"not-a-list"})
        self.assertFalse(r["valid"])
        self.assertIn("records_invalid",r["errors"])

if __name__ == "__main__": unittest.main()
