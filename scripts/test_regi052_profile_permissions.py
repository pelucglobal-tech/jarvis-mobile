import copy
import json
import shutil
import tempfile
import unittest
from pathlib import Path
from regi052_profile_permissions import CATALOG,REGISTRY,expected_reviewer_registry,inventory_review,reviewer_identity_checks
from regi_internal_executor import ROOT,audit_departments,audit_agent_roster_reconciliation

class ProfileInventoryTests(unittest.TestCase):
    def setUp(self):
        temp=tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root=Path(temp.name)
        for rel in (CATALOG,REGISTRY):
            dst=self.root/rel
            dst.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(ROOT/rel,dst)
        self.catalog=json.loads((self.root/CATALOG).read_text())
        self.registry=json.loads((self.root/REGISTRY).read_text())
        self.reviewers=expected_reviewer_registry()
        self.department_result=audit_departments()
        self.roster=audit_agent_roster_reconciliation()

    def save(self):
        (self.root/CATALOG).write_text(json.dumps(self.catalog))
        (self.root/REGISTRY).write_text(json.dumps(self.registry))

    def review(self):
        return inventory_review(self.root,self.catalog,self.reviewers,self.department_result,self.roster)

    def test_real_catalogue_and_registry(self):
        checks,details=self.review()
        self.assertTrue(all(checks.values()),checks)
        self.assertEqual(details["profiles_checked"],66)
        self.assertEqual(details["reviewer_registry_count"],16)
        self.assertEqual(details["legacy_missing_permission_cells"],15)
        self.assertEqual(details["excluded_legacy_profile"],"E002")
        self.assertFalse(details["live_account_permissions_verified"])
        self.assertFalse(details["execution_authorized"])
        self.assertFalse(details["persistent_agent_activation"])

    def test_duplicate_profile_or_dept_invalid(self):
        self.catalog["agents"][2]["id"]=self.catalog["agents"][1]["id"]
        self.save()
        self.assertFalse(self.review()[0]["exact_unique_catalogue_and_registry_ids"])

    def test_explicit_default_and_new_permission_deny(self):
        self.catalog["rules"]["defaultPermissions"]["useAI"]=0
        self.catalog["agents"][0]["permissions"].pop("hire")
        self.save()
        checks,_=self.review()
        self.assertFalse(checks["default_permissions_exact_denied"])
        self.assertFalse(checks["all_61_new_profile_permissions_exact_denied"])

    def test_missing_legacy_permissions_are_not_assumed_denied_or_granted(self):
        self.catalog["existingAgentProfiles"][0]["missingPermissions"].remove("hire")
        self.catalog["existingAgentProfiles"][1]["permissions"]["hire"]=True
        self.save()
        self.assertFalse(self.review()[0]["all_5_legacy_profiles_missing_permissions_explicitly_ungranted"])

    def test_reviewer_identity_and_exact_operation_allowlist(self):
        pid="A033"
        bad=copy.deepcopy(self.reviewers)
        bad[pid]=("D11","publish")
        self.assertFalse(reviewer_identity_checks(self.catalog,bad))
        self.reviewers=bad
        self.assertFalse(self.review()[0]["16_fixed_reviewer_identities_and_operations_exact"])
        self.reviewers=expected_reviewer_registry()
        profile=next(x for x in self.catalog["agents"] if x["id"]==pid)
        profile["permissions"].pop("spend")
        self.assertFalse(reviewer_identity_checks(self.catalog,self.reviewers))
        profile["permissions"]["spend"]=False
        profile["name"]="Identidad cambiada"
        self.assertFalse(reviewer_identity_checks(self.catalog,self.reviewers))

    def test_d13_and_other_gated_reviewer_departments(self):
        next(x for x in self.registry["departments"] if x["id"]=="D13")["trigger"]="weekly"
        next(x for x in self.registry["departments"] if x["id"]=="D11")["automationMode"]="blocked_owner_decision"
        self.save()
        checks,_=self.review()
        self.assertFalse(checks["excluded_d13_legacy_profile_not_eligible"])
        self.assertFalse(checks["reviewers_in_eligible_departments_only"])

    def test_blocked_d31_is_not_admitted_as_reviewer(self):
        changed=copy.deepcopy(self.reviewers)
        changed["A050"]=("D31","corpus_integrity_recovery_review")
        self.assertFalse(reviewer_identity_checks(self.catalog,changed))
        self.assertNotIn("A050",expected_reviewer_registry())

    def test_cycle_evidence_and_passed_catalog_are_checked_against_disk(self):
        self.roster["mapped_profiles"][0]["department_id"]="D42"
        self.catalog["agents"][0]["name"]="Nombre de entrada distinto"
        checks,_=self.review()
        self.assertFalse(checks["current_cycle_roster_matches_actual_catalogue"])
        self.assertFalse(checks["actual_catalogue_matches_executor_input"])

    def test_symlink_and_duplicate_json_key_rejected(self):
        path=self.root/CATALOG
        path.unlink()
        path.symlink_to(ROOT/CATALOG)
        with self.assertRaisesRegex(ValueError,"profile_source_symlink"):
            self.review()
        path.unlink()
        path.write_text('{"agents":[],"agents":[]}')
        with self.assertRaisesRegex(ValueError,"profile_source_duplicate_json_key"):
            self.review()

if __name__=="__main__":
    unittest.main()
