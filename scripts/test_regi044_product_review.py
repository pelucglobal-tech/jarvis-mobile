import copy
import shutil
import tempfile
import unittest
from pathlib import Path

from regi044_product_review import BASE, BASELINES, KIT, product_review
from regi_internal_executor import ROOT, audit_digital_product_portfolio


class ProductReviewerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        for name in BASELINES:
            path = self.root / BASE / name
            path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / BASE / name, path)
        self.evidence = audit_digital_product_portfolio()

    def review(self):
        return product_review(self.root, self.evidence)

    def test_exact_repository_content(self):
        checks, details = self.review()
        self.assertTrue(all(checks.values()), checks)
        self.assertEqual(details["guide_templates_count"], 25)
        self.assertEqual(details["sample_templates_count"], 5)
        self.assertEqual(details["prepared_case_count"], 25)
        self.assertEqual([x["guide"] for x in details["sample_mapping"]], [1,6,11,17,18])
        for key in ["rights_verified", "sales_enabled", "iva_verified", "checkout_verified", "account_verified", "publication_authorized", "template_runtime_tests_executed"]:
            self.assertIs(details[key],False)

    def test_same_heading_count_changed_content_cannot_inherit_mapping(self):
        path = self.root / BASE / (KIT+"MUESTRA_GRATUITA_5_PLANTILLAS.md")
        path.write_text(path.read_text().replace("No decidas por mí.", "Decide por mí."))
        checks, details = self.review()
        self.assertFalse(checks["reference_assets_exact"])
        self.assertFalse(checks["sample_adaptations_match_pinned_reference"])
        self.assertEqual(details["sample_mapping"],[])
        self.assertEqual(details["file_evidence"][KIT+"MUESTRA_GRATUITA_5_PLANTILLAS.md"]["status"],"blocked_changed")

    def test_missing_and_symlink_are_blocked(self):
        name=KIT+"GUIA_25_PLANTILLAS.md"
        path=self.root / BASE / name
        path.unlink()
        checks,details=self.review()
        self.assertFalse(checks["reference_assets_exact"])
        self.assertFalse(checks["guide_25_unique_numbered_templates"])
        path.symlink_to(ROOT / BASE / name)
        checks,details=self.review()
        self.assertEqual(details["file_evidence"][name]["status"],"blocked_symlink")

    def test_inconsistent_or_authorizing_portfolio_result_fails(self):
        for key,value in [("products_ready",2),("publishing_authorized",True),("sales_enabled",True),("budget_eur",1),("owner_review_required",False)]:
            previous=copy.deepcopy(self.evidence)
            self.evidence[key]=value
            checks,_=self.review()
            self.assertFalse(checks["current_cycle_portfolio_evidence_reconciled"],key)
            self.evidence=previous

    def test_modified_other_portfolio_csv_fails(self):
        name="kit-calendario-editorial-30-dias/IDEAS_EJEMPLO.csv"
        (self.root/BASE/name).write_text("a,b\n1,2\n")
        checks,details=self.review()
        self.assertFalse(checks["reference_assets_exact"])
        self.assertFalse(checks["portfolio_csvs_have_rows"])
        self.assertEqual(details["file_evidence"][name]["status"],"blocked_changed")

if __name__=="__main__":
    unittest.main()
