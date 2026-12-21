import unittest

from regi_content_safety_agents import (
    accessibility_review,
    claims_quality_review,
    digital_product_readiness,
    rights_clearance_preflight,
)


class ContentSafetyAgentTests(unittest.TestCase):
    def test_accessibility_requires_all_four_explicit_boolean_checks(self):
        item = {
            "captions_present": True,
            "contrast_checked": True,
            "plain_language": True,
            "alt_text_present": True,
        }
        report = accessibility_review(item)
        self.assertEqual(report["status"], "ready_for_owner_review")
        self.assertEqual(report["missing_checks"], [])
        self.assertFalse(report["publication_authorized"])
        self.assertEqual(report["external_actions"], 0)
        self.assertTrue(report["owner_review_required"])

    def test_accessibility_fails_closed_for_false_or_truthy_non_boolean_values(self):
        item = {
            "captions_present": True,
            "contrast_checked": 1,
            "plain_language": "yes",
            "alt_text_present": False,
        }
        report = accessibility_review(item)
        self.assertEqual(report["status"], "blocked_accessibility_gaps")
        self.assertEqual(
            set(report["missing_checks"]),
            {"contrast_checked", "plain_language", "alt_text_present"},
        )
        self.assertFalse(report["publication_authorized"])

    def test_accessibility_rejects_missing_or_unexpected_fields(self):
        with self.assertRaisesRegex(ValueError, "accessibility_schema_invalid"):
            accessibility_review({"captions_present": True})
        with self.assertRaisesRegex(ValueError, "accessibility_schema_invalid"):
            accessibility_review({
                "captions_present": True, "contrast_checked": True,
                "plain_language": True, "alt_text_present": True, "publish": True,
            })

    def test_rights_clearance_requires_all_evidence_and_never_downloads_assets(self):
        report = rights_clearance_preflight({
            "assets_original_or_licensed": True,
            "license_evidence_recorded": True,
            "music_rights_checked": True,
        })
        self.assertEqual(report["status"], "ready_for_owner_review")
        self.assertFalse(report["assets_downloaded"])
        self.assertFalse(report["publication_authorized"])
        self.assertEqual(report["external_actions"], 0)
        self.assertTrue(report["owner_review_required"])

    def test_rights_clearance_blocks_partial_or_non_boolean_evidence(self):
        report = rights_clearance_preflight({
            "assets_original_or_licensed": True,
            "license_evidence_recorded": "yes",
            "music_rights_checked": False,
        })
        self.assertEqual(report["status"], "blocked_rights_evidence")
        self.assertEqual(
            set(report["missing_checks"]),
            {"license_evidence_recorded", "music_rights_checked"},
        )
        self.assertFalse(report["publication_authorized"])

    def test_claims_review_never_claims_independent_verification(self):
        report = claims_quality_review({
            "claims_listed": 3,
            "sources_attached": True,
            "high_impact_claims_checked": True,
        })
        self.assertEqual(report["status"], "ready_for_editorial_review")
        self.assertFalse(report["claims_independently_verified"])
        self.assertFalse(report["publication_authorized"])
        self.assertTrue(report["owner_review_required"])

    def test_claims_review_blocks_missing_evidence_and_zero_claims(self):
        report = claims_quality_review({
            "claims_listed": 2,
            "sources_attached": False,
            "high_impact_claims_checked": True,
        })
        self.assertEqual(report["status"], "blocked_claim_evidence")
        self.assertIn("sources_attached", report["missing_checks"])
        empty = claims_quality_review({
            "claims_listed": 0,
            "sources_attached": True,
            "high_impact_claims_checked": True,
        })
        self.assertEqual(empty["status"], "blocked_claim_evidence")

    def test_claims_review_rejects_negative_boolean_and_non_integer_counts(self):
        for value in (-1, True, 1.5, "2"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "claims_count_invalid"):
                    claims_quality_review({
                        "claims_listed": value,
                        "sources_attached": True,
                        "high_impact_claims_checked": True,
                    })

    def test_digital_product_readiness_requires_all_controls_and_never_enables_sales(self):
        report = digital_product_readiness({
            "problem_defined": True,
            "sample_prepared": True,
            "zero_cost_checked": True,
            "terms_and_tax_reviewed": True,
        })
        self.assertEqual(report["status"], "ready_for_owner_review")
        self.assertEqual(report["budget_eur"], 0)
        self.assertFalse(report["store_created"])
        self.assertFalse(report["price_set"])
        self.assertFalse(report["sales_enabled"])
        self.assertTrue(report["owner_review_required"])

    def test_digital_product_readiness_blocks_missing_controls(self):
        report = digital_product_readiness({
            "problem_defined": True,
            "sample_prepared": False,
            "zero_cost_checked": True,
            "terms_and_tax_reviewed": False,
        })
        self.assertEqual(report["status"], "blocked_product_readiness")
        self.assertEqual(
            set(report["missing_checks"]),
            {"sample_prepared", "terms_and_tax_reviewed"},
        )
        self.assertFalse(report["sales_enabled"])

    def test_digital_product_readiness_rejects_extra_fields(self):
        with self.assertRaisesRegex(ValueError, "digital_product_schema_invalid"):
            digital_product_readiness({
                "problem_defined": True, "sample_prepared": True,
                "zero_cost_checked": True, "terms_and_tax_reviewed": True,
                "publish_now": True,
            })


if __name__ == "__main__":
    unittest.main(verbosity=2)
