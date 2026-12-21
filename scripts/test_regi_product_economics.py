import csv
import json
import tempfile
import unittest
from pathlib import Path
from scripts.regi_product_economics import calculate, build_report

BASE = {"product":"Kit digital","price_eur":"10","variable_cost_eur":"1",
        "platform_fee_pct":"10","fixed_fee_eur":"0.50","tax_reserve_pct":"20",
        "monthly_fixed_cost_eur":"0"}

class ProductEconomicsTests(unittest.TestCase):
    def test_calculates_contribution_and_break_even(self):
        row = calculate({**BASE, "monthly_fixed_cost_eur":"17"})
        self.assertEqual(row["platform_fee_estimate_eur"], "1.50")
        self.assertEqual(row["contribution_before_reserve_eur"], "7.50")
        self.assertEqual(row["tax_reserve_estimate_eur"], "1.50")
        self.assertEqual(row["estimated_contribution_eur"], "6.00")
        self.assertEqual(row["units_to_cover_monthly_fixed_cost"], 3)

    def test_non_positive_contribution_has_no_break_even(self):
        row = calculate({**BASE, "price_eur":"1", "variable_cost_eur":"2"})
        self.assertIsNone(row["units_to_cover_monthly_fixed_cost"])
        self.assertFalse(row["unit_economics_positive"])

    def test_rejects_percentages_outside_range(self):
        with self.assertRaises(ValueError):
            calculate({**BASE, "platform_fee_pct":"101"})

    def test_rejects_negative_costs(self):
        with self.assertRaises(ValueError):
            calculate({**BASE, "fixed_fee_eur":"-1"})

    def test_rejects_non_finite_values(self):
        with self.assertRaises(ValueError):
            calculate({**BASE, "price_eur":"NaN"})

    def test_report_is_explicitly_non_authorizing_and_no_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, output = root/"input.csv", root/"report.json"
            with source.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(BASE))
                writer.writeheader()
                writer.writerow(BASE)
            build_report(source, output)
            data = json.loads(output.read_text(encoding="utf-8"))
            self.assertFalse(data["sales_forecast"])
            self.assertFalse(data["publication_authorized"])
            self.assertFalse(data["spending_authorized"])
            with self.assertRaises(ValueError):
                build_report(source, output)

    def test_rejects_missing_columns_and_empty_scenarios(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source, output = root/"input.csv", root/"report.json"
            source.write_text("product,price_eur\nKit,10\n", encoding="utf-8")
            with self.assertRaises(ValueError):
                build_report(source, output)

if __name__ == "__main__":
    unittest.main(verbosity=2)
