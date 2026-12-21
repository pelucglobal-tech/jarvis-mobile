import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from regi_cross_department_review_agents import review

def sample():
    return {
        "schemaVersion": 1, "departmentId": "D12", "itemId": "draft-001",
        "claims": [{"text": "Claim to review", "sources": [
            {"url": "https://example.org/report", "excerpt": "Relevant passage"}
        ]}],
        "assets": [{"assetId": "image-1", "rightsBasis": "owner_created", "evidenceRef": "asset-register:1"}]
    }

class ReviewAgentTests(unittest.TestCase):
    def test_complete_records_still_require_owner_review(self):
        report = review(sample())
        self.assertEqual(report["summary"]["release_recommendation"], "owner_review_required")
        self.assertEqual(report["summary"]["claims_with_sources"], 1)
        self.assertFalse(report["publishing_authorized"])
        self.assertEqual(report["spending_eur"], 0)

    def test_missing_claim_sources_block(self):
        data = sample()
        data["claims"][0]["sources"] = []
        self.assertEqual(review(data)["summary"]["release_recommendation"], "blocked")

    def test_http_and_empty_excerpt_are_not_evidence(self):
        data = sample()
        data["claims"][0]["sources"] = [{"url": "http://example.org", "excerpt": "text"}]
        self.assertEqual(review(data)["summary"]["claims_blocked"], 1)

    def test_unknown_rights_basis_blocks(self):
        data = sample()
        data["assets"][0]["rightsBasis"] = "probably_fair_use"
        self.assertEqual(review(data)["summary"]["assets_blocked"], 1)
        self.assertEqual(review(data)["summary"]["release_recommendation"], "blocked")

    def test_missing_rights_evidence_blocks(self):
        data = sample()
        data["assets"][0]["evidenceRef"] = ""
        self.assertEqual(review(data)["summary"]["assets_blocked"], 1)

    def test_invalid_department_rejected(self):
        data = sample()
        data["departmentId"] = "D99"
        with self.assertRaises(ValueError):
            review(data)

    def test_bad_schema_rejected(self):
        data = sample()
        data["schemaVersion"] = 2
        with self.assertRaises(ValueError):
            review(data)

if __name__ == "__main__":
    unittest.main()
