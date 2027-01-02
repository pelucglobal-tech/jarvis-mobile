import copy
import shutil
import tempfile
import unittest
from pathlib import Path
from regi046_rights_review import BASE,PINS,KIT,PILOT,rights_review
from regi_internal_executor import ROOT,audit_rights_clearance_preflight

class RightsReviewTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        for name in PINS:
            dst=self.root/BASE/name
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/BASE/name,dst)
        self.fixture=audit_rights_clearance_preflight()

    def review(self):
        return rights_review(self.root,self.fixture)

    def test_pinned_public_drafts_report_only_necessary_evidence(self):
        checks,details=self.review()
        self.assertTrue(all(checks.values()),checks)
        self.assertEqual(details["reference_documents_checked"],12)
        self.assertEqual(details["pending_category_count"],11)
        self.assertEqual({r["product"] for r in details["pending_categories"]},{"AD001","AULA_PILOTOS"})
        self.assertTrue(all(r["release_blocked"] and not r["rights_verified"] for r in details["pending_categories"]))
        self.assertEqual(details["release_status"],"blocked_pending_rights_evidence")
        for key in ["rights_verified","publication_authorized","private_package_reviewed","final_video_reviewed","sales_enabled","iva_verified","account_verified","checkout_verified"]:
            self.assertIs(details[key],False)

    def test_checked_box_never_inherits_reference_evidence(self):
        name=KIT+"TEXTO_FICHA_VENTA_BORRADOR.md"
        path=self.root/BASE/name
        path.write_text(path.read_text().replace("[ ] Licencias y derechos","[x] Licencias y derechos"))
        checks,details=self.review()
        self.assertFalse(checks["public_reference_documents_exact"])
        self.assertFalse(checks["all_expected_rights_declarations_and_unchecked_gates_found"])
        self.assertEqual(details["reference_evidence"][name]["status"],"blocked_changed_or_invalid")
        self.assertFalse(details["rights_verified"])

    def test_missing_and_symlink_document_is_not_read(self):
        name=PILOT+"RENDER_LOCAL_PILOTO_01.md"
        path=self.root/BASE/name
        path.unlink()
        checks,details=self.review()
        self.assertFalse(checks["public_reference_documents_exact"])
        self.assertEqual(details["reference_evidence"][name]["status"],"blocked_missing_or_oversize")
        path.symlink_to(ROOT/BASE/name)
        checks,details=self.review()
        self.assertEqual(details["reference_evidence"][name]["status"],"blocked_symlink")
        self.assertFalse(details["publishing_authorized"])

    def test_changed_draft_claim_even_with_unchanged_gate_fails(self):
        name=KIT+"GUIA_25_PLANTILLAS.md"
        path=self.root/BASE/name
        path.write_text(path.read_text()+"\nTodos los derechos han sido aprobados.\n")
        checks,details=self.review()
        self.assertFalse(checks["public_reference_documents_exact"])
        self.assertFalse(checks["all_expected_rights_declarations_and_unchecked_gates_found"])
        self.assertTrue(all(row["release_blocked"] for row in details["pending_categories"]))

    def test_fixture_cannot_be_substituted_for_actual_licence(self):
        original=copy.deepcopy(self.fixture)
        for change in ({"fixture_only":False},{"publication_authorized":True},{"status":"ready_for_owner_review"},
                       {"missing_checks":[]},{"missing_checks":[True,{}]},{"external_actions":False},{"rights_approved":True}):
            self.fixture={**original,**change}
            checks,details=self.review()
            self.assertFalse(checks["fixture_018_still_explicitly_blocked_and_not_real_asset_evidence"],change)
            self.assertFalse(details["rights_verified"])
        self.fixture=copy.deepcopy(original)
        self.fixture["checks"]["license_evidence_recorded"]=True
        self.assertFalse(self.review()[0]["fixture_018_still_explicitly_blocked_and_not_real_asset_evidence"])

if __name__=="__main__":
    unittest.main()
