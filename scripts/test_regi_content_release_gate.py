import unittest

from scripts.regi_content_release_gate import REQUIRED_CHECKS, evaluate_release


def valid_project():
    return {
        "project_id": "AULA-001",
        "content_status": "review",
        "checks": {name: True for name in REQUIRED_CHECKS},
        "evidence": {name: f"review-record-{index}" for index, name in enumerate(REQUIRED_CHECKS)},
    }


class ContentReleaseGateTests(unittest.TestCase):
    def test_complete_package_is_ready_only_for_owner_review(self):
        report = evaluate_release(valid_project())
        self.assertTrue(report["ready_for_owner_review"])
        self.assertFalse(report["publication_authorized"])
        self.assertEqual(report["blockers"], [])
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)

    def test_missing_approval_blocks_release(self):
        project = valid_project()
        project["checks"]["rights_verified"] = False
        report = evaluate_release(project)
        self.assertFalse(report["ready_for_owner_review"])
        self.assertIn("rights_verified_not_approved", report["blockers"])

    def test_approval_without_evidence_is_not_enough(self):
        project = valid_project()
        project["evidence"]["safety_reviewed"] = ""
        report = evaluate_release(project)
        self.assertIn("safety_reviewed_evidence_missing_or_invalid", report["blockers"])

    def test_sensitive_evidence_reference_is_rejected_without_echo(self):
        project = valid_project()
        project["evidence"]["owner_approval"] = "api_token=do-not-print"
        report = evaluate_release(project)
        self.assertIn("owner_approval_evidence_missing_or_invalid", report["blockers"])
        self.assertNotIn("do-not-print", str(report))

    def test_non_boolean_approval_does_not_pass(self):
        project = valid_project()
        project["checks"]["content_qa_passed"] = "yes"
        report = evaluate_release(project)
        self.assertIn("content_qa_passed_not_approved", report["blockers"])

    def test_invalid_project_shape_fails_closed(self):
        report = evaluate_release(["not", "an", "object"])
        self.assertFalse(report["ready_for_owner_review"])
        self.assertEqual(report["external_actions"], 0)

    def test_invalid_project_identifier_blocks(self):
        project = valid_project()
        project["project_id"] = "   "
        report = evaluate_release(project)
        self.assertIn("project_id_invalid", report["blockers"])

    def test_unrecognized_status_warns_but_never_authorizes_publication(self):
        project = valid_project()
        project["content_status"] = "published"
        report = evaluate_release(project)
        self.assertTrue(report["ready_for_owner_review"])
        self.assertIn("content_status_unrecognized", report["warnings"])
        self.assertFalse(report["publication_authorized"])


if __name__ == "__main__":
    unittest.main()
