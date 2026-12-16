import unittest
from decimal import Decimal

from scripts.regi_aula_digital_revenue_calculator import estimate, parse_decimal


class RevenueCalculatorTests(unittest.TestCase):
    def test_calculates_gross_fees_refunds_reserve_and_net(self):
        result = estimate(
            Decimal("10"), 10, Decimal("10"), Decimal("0.50"),
            Decimal("5"), Decimal("20"), Decimal("3"),
        )
        self.assertEqual(result["gross_revenue_eur"], "100.00")
        self.assertEqual(result["platform_percentage_fee_eur"], "10.00")
        self.assertEqual(result["fixed_transaction_fees_eur"], "5.00")
        self.assertEqual(result["hypothetical_reserve_eur"], "16.00")
        self.assertEqual(result["net_before_setup_cost_eur"], "64.00")
        self.assertEqual(result["net_after_setup_cost_eur"], "61.00")

    def test_zero_sales_has_zero_variable_revenue(self):
        result = estimate(Decimal("12"), 0, Decimal("10"), Decimal("0.20"), Decimal("0"), Decimal("15"))
        self.assertEqual(result["gross_revenue_eur"], "0.00")
        self.assertEqual(result["net_before_setup_cost_eur"], "0.00")

    def test_full_refund_equal_to_gross_is_valid(self):
        result = estimate(Decimal("5"), 2, Decimal("0"), Decimal("0"), Decimal("10"), Decimal("0"))
        self.assertEqual(result["gross_revenue_eur"], "10.00")
        self.assertEqual(result["refunds_eur"], "10.00")
        self.assertEqual(result["net_before_setup_cost_eur"], "0.00")

    def test_refunds_cannot_exceed_gross(self):
        with self.assertRaisesRegex(ValueError, "refunds_exceed_gross_revenue"):
            estimate(Decimal("5"), 2, Decimal("0"), Decimal("0"), Decimal("10.01"), Decimal("0"))

    def test_percentages_must_be_between_zero_and_one_hundred(self):
        with self.assertRaisesRegex(ValueError, "platform_percent_out_of_range"):
            estimate(Decimal("5"), 1, Decimal("101"), Decimal("0"), Decimal("0"), Decimal("0"))
        with self.assertRaisesRegex(ValueError, "reserve_percent_out_of_range"):
            estimate(Decimal("5"), 1, Decimal("0"), Decimal("0"), Decimal("0"), Decimal("-1"))

    def test_negative_costs_and_units_fail_closed(self):
        with self.assertRaisesRegex(ValueError, "units_must_be_nonnegative_integer"):
            estimate(Decimal("5"), -1, Decimal("0"), Decimal("0"), Decimal("0"), Decimal("0"))
        with self.assertRaisesRegex(ValueError, "fixed_fee_per_sale_eur_out_of_range"):
            estimate(Decimal("5"), 1, Decimal("0"), Decimal("-0.01"), Decimal("0"), Decimal("0"))

    def test_non_numeric_and_non_finite_inputs_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "price_eur_must_be_numeric"):
            parse_decimal("price_eur", "not-a-number")
        with self.assertRaisesRegex(ValueError, "price_eur_out_of_range"):
            parse_decimal("price_eur", "NaN")


if __name__ == "__main__":
    unittest.main()
