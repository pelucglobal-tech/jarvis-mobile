import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from regi_zero_cost_guard import audit, PERMISSIONS

def base():
    return {"schemaVersion":1,"budgetEUR":0,"departments":[
        {"departmentId":"D01","permissions":{p:False for p in PERMISSIONS}}],
        "services":[{"name":"local-tool","monthlyCostEUR":0,"freeTierVerified":True,"freeTierEvidence":"docs:cost-check"}]}

class ZeroCostGuardTests(unittest.TestCase):
    def test_zero_cost_documented_service_requires_owner_review(self):
        r=audit(base())
        self.assertEqual(r["summary"]["plan_status"],"owner_review_required")
        self.assertFalse(r["publishing_authorized"])
    def test_unknown_service_cost_blocks(self):
        d=base(); d["services"][0]["monthlyCostEUR"]=None
        self.assertEqual(audit(d)["summary"]["plan_status"],"blocked")
    def test_unverified_free_tier_blocks(self):
        d=base(); d["services"][0]["freeTierVerified"]=False
        self.assertEqual(audit(d)["summary"]["services_blocked"],1)
    def test_nonzero_budget_rejected(self):
        d=base(); d["budgetEUR"]=1
        with self.assertRaisesRegex(ValueError,"budget_must_be_zero"): audit(d)
    def test_any_enabled_permission_rejected(self):
        d=base(); d["departments"][0]["permissions"]["spend"]=True
        with self.assertRaisesRegex(ValueError,"privileged_permission_enabled"): audit(d)
    def test_incomplete_permission_schema_rejected(self):
        d=base(); d["departments"][0]["permissions"].pop("publish")
        with self.assertRaisesRegex(ValueError,"permission_schema_incomplete"): audit(d)
    def test_duplicate_department_rejected(self):
        d=base(); d["departments"].append(d["departments"][0])
        with self.assertRaisesRegex(ValueError,"department_id_invalid_or_duplicate"): audit(d)

if __name__=="__main__": unittest.main()
