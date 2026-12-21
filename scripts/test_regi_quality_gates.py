import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from regi_quality_gates import accessibility_review,sync_conflict_review,release_gate
class QualityGateTests(unittest.TestCase):
 def test_accessibility_blocks_missing_captions(self):
  r=accessibility_review({"title":"Guion","language":"es","durationSeconds":20,"contrastChecked":True,"humanReview":True})
  self.assertIn("captions_missing",r["issues"])
 def test_accessibility_complete_still_needs_owner_review(self):
  r=accessibility_review({"title":"Guion","captions":"texto","language":"es","durationSeconds":20,"contrastChecked":True,"humanReview":True})
  self.assertEqual(r["status"],"owner_review_required"); self.assertFalse(r["publishing_authorized"])
 def test_sync_conflict_never_overwrites(self):
  r=sync_conflict_review({"schemaVersion":1,"revision":2,"payloadHash":"a"},{"schemaVersion":1,"revision":3,"payloadHash":"b"})
  self.assertEqual(r["status"],"conflict_requires_owner_choice"); self.assertFalse(r["overwrite"])
 def test_sync_schema_mismatch_blocked(self):
  self.assertEqual(sync_conflict_review({"schemaVersion":1},{"schemaVersion":2})["status"],"blocked_schema_mismatch")
 def test_matching_snapshots(self):
  r=sync_conflict_review({"schemaVersion":1,"revision":1,"payloadHash":"a"},{"schemaVersion":1,"revision":1,"payloadHash":"a"})
  self.assertEqual(r["status"],"snapshots_match")
 def test_release_gate_requires_everything(self):
  r=release_gate({"testsPassed":True})
  self.assertIn("ownerApproved",r["missingEvidence"]); self.assertFalse(r["publishing_authorized"])
 def test_release_ready_is_not_publish_permission(self):
  e={k:True for k in ("testsPassed","rightsReviewed","privacyReviewed","accessibilityReviewed","ownerApproved")}
  r=release_gate(e); self.assertEqual(r["status"],"ready_for_explicit_release_confirmation")
  self.assertFalse(r["publishing_authorized"])
if __name__=="__main__": unittest.main()
