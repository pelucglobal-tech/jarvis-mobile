#!/usr/bin/env python3
"""Offline tests for the read-only financial ledger audit."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from regi_financial_ledger_audit import audit_ledger


class FinancialLedgerAuditTests(unittest.TestCase):
    def movement(self, **overrides):
        row = {
            "id": "m-1", "date": "2026-12-16", "type": "income",
            "project": "Aula Digital", "amount": "100.00", "currency": "EUR",
            "status": "confirmed", "evidenceValidated": True, "ownerApproved": False,
        }
        row.update(overrides)
        return row

    def test_only_confirmed_evidenced_movements_are_counted(self):
        result = audit_ledger({"movements": [
            self.movement(),
            self.movement(id="pending", status="pending", amount="900"),
        ]})
        self.assertEqual(result["totals_by_currency"]["EUR"]["income"], "100.00")
        self.assertEqual(result["confirmed_count"], 1)
        self.assertEqual(result["pending_count"], 1)

    def test_expenses_require_explicit_owner_approval(self):
        result = audit_ledger({"movements": [
            self.movement(id="expense", type="expense", ownerApproved=False)
        ]})
        self.assertEqual(result["confirmed_count"], 0)
        self.assertIn("expense_missing_owner_approval",
                      [item["code"] for item in result["issues"]])

    def test_missing_evidence_is_never_counted_as_confirmed(self):
        result = audit_ledger({"movements": [
            self.movement(evidenceValidated=False)
        ]})
        self.assertEqual(result["confirmed_count"], 0)
        self.assertIn("confirmed_movement_missing_validated_evidence",
                      [item["code"] for item in result["issues"]])

    def test_net_is_separated_by_currency_and_deducts_fees_expenses_refunds(self):
        result = audit_ledger({"movements": [
            self.movement(id="income", amount="120"),
            self.movement(id="fee", type="fee", amount="5"),
            self.movement(id="expense", type="expense", amount="10", ownerApproved=True),
            self.movement(id="refund", type="refund", amount="3"),
            self.movement(id="usd", currency="USD", amount="50"),
        ]})
        self.assertEqual(result["totals_by_currency"]["EUR"]["net"], "102.00")
        self.assertEqual(result["totals_by_currency"]["USD"]["net"], "50.00")
        self.assertEqual(result["confirmed_count"], 5)

    def test_invalid_dates_amounts_and_duplicate_ids_are_reported(self):
        result = audit_ledger({"movements": [
            self.movement(date="2026-02-31"),
            self.movement(id="negative", amount="-1"),
            self.movement(id="duplicate"),
            self.movement(id="duplicate"),
        ]})
        codes = [item["code"] for item in result["issues"]]
        self.assertIn("movement_date_invalid", codes)
        self.assertIn("movement_amount_invalid", codes)
        self.assertIn("duplicate_movement_id", codes)
        self.assertEqual(result["confirmed_count"], 1)

    def test_sensitive_fields_are_flagged_and_never_echoed(self):
        result = audit_ledger({"movements": [self.movement()], "apiKey": "do-not-print"})
        self.assertIn("sensitive_field_detected", [item["code"] for item in result["issues"]])
        self.assertNotIn("do-not-print", str(result))

    def test_pending_expenses_do_not_require_or_imply_approval(self):
        result = audit_ledger({"movements": [
            self.movement(type="expense", status="pending", ownerApproved=False)
        ]})
        self.assertEqual(result["confirmed_count"], 0)
        self.assertEqual(result["issues"], [])

    def test_non_object_and_malformed_ledger_fail_closed(self):
        self.assertFalse(audit_ledger([])["valid"])
        self.assertFalse(audit_ledger({"movements": {}})["valid"])
        result = audit_ledger({"movements": ["not-a-record"]})
        self.assertIn("movement_not_object", [item["code"] for item in result["issues"]])


if __name__ == "__main__":
    unittest.main()
