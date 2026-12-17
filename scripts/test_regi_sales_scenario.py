import csv
import json
import tempfile
import unittest
from pathlib import Path
from scripts.regi_sales_scenario import compare, build_report

BASE = {"product":"Kit digital","contribution_per_unit_eur":"6.00",
        "monthly_fixed_cost_eur":"19","unit_scenarios":"0;1;3;10"}

class SalesScenarioTests(unittest.TestCase):
    def test_computes_hypothetical_balances_and_cost_coverage(self):
        row = compare(BASE)
        self.assertEqual(row["scenarios"][0]["illustrative_balance_eur"], "-17.00")
        self.assertFalse(row["scenarios"][2]["covers_fixed_costs"])
        self.assertEqual(row["scenarios"][2]["illustrative_balance_eur"], "-1.00")
        self.assertTrue(row["scenarios"][3]["covers_fixed_costs"])

    def test_sorts_and_deduplicates_units(self):
        row = compare({**BASE, "unit_scenarios":"10;1;3;3;0"})
        self.assertEqual([x["hypothetical_units"] for x in row["scenarios"]], [0,1,3,10])

    def test_rejects_negative_and_excessive_units(self):
        for units in ("-1;2", "1000001"):
            with self.subTest(units=units), self.assertRaises(ValueError):
                compare({**BASE, "unit_scenarios":units})

    def test_rejects_negative_contribution_and_invalid_decimal(self):
        with self.assertRaises(ValueError):
            compare({**BASE, "contribution_per_unit_eur":"-2"})
        with self.assertRaises(ValueError):
            compare({**BASE, "monthly_fixed_cost_eur":"NaN"})

    def test_report_is_non_forecast_and_does_not_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); source=root/"in.csv"; output=root/"out.json"
            with source.open("w",newline="",encoding="utf-8") as handle:
                writer=csv.DictWriter(handle,fieldnames=list(BASE))
                writer.writeheader(); writer.writerow(BASE)
            report=build_report(source,output)
            self.assertFalse(report["sales_forecast"])
            self.assertFalse(report["demand_validated"])
            self.assertFalse(report["publication_authorized"])
            with self.assertRaises(ValueError):
                build_report(source,output)

    def test_rejects_missing_columns_and_empty_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); source=root/"in.csv"; output=root/"out.json"
            source.write_text("product,units\nKit,1\n",encoding="utf-8")
            with self.assertRaises(ValueError):
                build_report(source,output)

if __name__ == "__main__":
    unittest.main(verbosity=2)
