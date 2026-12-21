import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from regi_income_opportunity_screener import screen_opportunity
class IncomeScreenerTests(unittest.TestCase):
 def base(self): return {"kind":"educational_channel","startupCostEUR":0,"monthlyCostEUR":0,"evidence":["https://example.com/a","https://example.com/b"],"ownerFit":"education_tutorials"}
 def test_educational_channel_passes_to_owner_review(self):
  r=screen_opportunity(self.base()); self.assertEqual(r["status"],"owner_review_required"); self.assertFalse(r["income_guaranteed"])
 def test_microtasks_rejected(self):
  d=self.base(); d["kind"]="microtask"; self.assertEqual(screen_opportunity(d)["status"],"rejected_low_priority_or_high_risk")
 def test_paid_tools_blocked(self):
  d=self.base(); d["monthlyCostEUR"]=5; self.assertEqual(screen_opportunity(d)["status"],"blocked_nonzero_or_unknown_cost")
 def test_missing_sources_blocked(self):
  d=self.base(); d["evidence"]=[]; self.assertEqual(screen_opportunity(d)["status"],"blocked_insufficient_evidence")
 def test_http_source_rejected(self):
  d=self.base(); d["evidence"]=["http://example.com/a","https://example.com/b"]; self.assertEqual(screen_opportunity(d)["status"],"blocked_insufficient_evidence")
 def test_owner_fit_unknown_requires_review(self):
  d=self.base(); d["ownerFit"]="unknown"; self.assertEqual(screen_opportunity(d)["status"],"owner_review_required"); self.assertEqual(screen_opportunity(d)["reason"],"fit_not_confirmed")
 def test_unknown_kind_rejected(self):
  d=self.base(); d["kind"]="crypto"; 
  with self.assertRaisesRegex(ValueError,"opportunity_kind_unknown"): screen_opportunity(d)
if __name__=="__main__": unittest.main()
