import copy
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from regi026_deliverable_intake import review

H = lambda value: hashlib.sha256(value).hexdigest()
SOURCE = "d1675ebace19005cd7c6fdef74c27379de614da2"
ARTIFACT = b"example artifact"
REPORT = b"fixture only, no genuine CI claim"


def fixture_catalog():
    return {"schemaVersion": 1,
            "departments": [{"id": "D02", "status": "registered_not_active"}],
            "agents": [{"id": "A005", "departmentId": "D02",
                        "status": "registered_not_active", "permissions": {"publish": False}}],
            "existingAgentProfiles": []}


class IntakeTests(unittest.TestCase):
    def setUp(self):
        self.catalog = fixture_catalog()
        self.record = {
            "department": "D02", "profile": "A005", "acceptance_ref": "governance/acceptance.md",
            "rights_basis": "owner_created", "rights_ref": "governance/rights.md",
            "source_commit": SOURCE, "expected_sha256": H(ARTIFACT),
            "test_evidence": {"source_commit": SOURCE, "report_sha256": H(REPORT),
                              "evidence_ref": "test-evidence/fixture.txt",
                              "passed": 3, "failed": 0, "total": 3},
        }

    def check(self, record=None, **extra):
        opts = dict(artifact=ARTIFACT, test_report=REPORT, catalog=self.catalog,
                    confirmed_source_commit=SOURCE)
        opts.update(extra)
        return review(self.record if record is None else record, **opts)

    def test_valid_is_not_verified(self):
        r = self.check()
        self.assertEqual(r["status"], "human_review_required")
        self.assertFalse(r["issues"])
        for flag in ("execute", "publish", "ci_independently_verified", "rights_independently_verified",
                     "acceptance_independently_verified", "permissions_changed"):
            self.assertIs(r[flag], False)
        self.assertTrue(r["human_review_required"])

    def test_excluded_department(self):
        self.record["department"] = "D13"
        self.assertIn("department", self.check()["issues"])

    def test_unknown_profile(self):
        self.record["profile"] = "A999"
        self.assertIn("catalog_profile", self.check()["issues"])

    def test_mismatched_profile(self):
        self.catalog["agents"][0]["departmentId"] = "D07"
        self.assertIn("catalog_profile", self.check()["issues"])

    def test_duplicate_profile(self):
        self.catalog["existingAgentProfiles"].append(self.catalog["agents"][0])
        self.assertIn("catalog_profile", self.check()["issues"])

    def test_active_permission_rejected(self):
        self.catalog["agents"][0]["permissions"]["publish"] = True
        self.assertIn("catalog_profile", self.check()["issues"])

    def test_non_false_permission_rejected(self):
        self.catalog["agents"][0]["permissions"]["publish"] = 0
        self.assertIn("catalog_profile", self.check()["issues"])

    def test_tampered_artifact(self):
        self.assertIn("artifact_digest", self.check(artifact=b"changed")["issues"])

    def test_oversize_artifact(self):
        self.assertIn("artifact", self.check(artifact=b"x" * 5_000_001)["issues"])

    def test_tampered_test_report(self):
        self.assertIn("test_report_digest", self.check(test_report=b"changed")["issues"])

    def test_oversize_test_report(self):
        self.assertIn("test_report", self.check(test_report=b"x" * 1_000_001)["issues"])

    def test_arbitrary_valid_commit(self):
        self.record["source_commit"] = "a" * 40
        self.assertIn("source_commit", self.check()["issues"])

    def test_wrong_report_commit(self):
        self.record["test_evidence"]["source_commit"] = "a" * 40
        self.assertIn("test_source_commit", self.check()["issues"])

    def test_no_boolean_test_counts(self):
        self.record["test_evidence"]["passed"] = True
        self.assertIn("declared_test_counts", self.check()["issues"])

    def test_failed_or_incomplete_tests(self):
        for passed, failed, total in ((0, 0, 0), (1, 1, 2), (1, 0, 2), (4, 0, 3)):
            self.record["test_evidence"].update(passed=passed, failed=failed, total=total)
            self.assertIn("declared_test_counts", self.check()["issues"])

    def test_rights_reference_required(self):
        self.record["rights_ref"] = ""
        self.assertIn("rights_ref", self.check()["issues"])

    def test_rights_basis_allowlist(self):
        self.record["rights_basis"] = "unknown"
        self.assertIn("rights_basis", self.check()["issues"])

    def test_untrusted_reference_ignored(self):
        for invalid in ("https://user:pass@github.com/x", "../../secret", "/etc/passwd",
                        "https://github.com/pelucglobal-tech/jarvis-mobile/actions/runs/123?token=redacted"):
            self.record["rights_ref"] = invalid
            r = self.check()
            self.assertIn("rights_ref", r["issues"])
            self.assertNotIn(invalid, json.dumps(r))

    def test_unknown_fields_fail_closed(self):
        self.record["publish_authorized"] = True
        r = self.check()
        self.assertIn("record_schema", r["issues"])
        self.assertFalse(r["publish"])

    def test_invalid_input_types(self):
        self.assertIn("record_schema", self.check(record=[])["issues"])
        self.record["profile"] = ["A005"]
        self.assertIn("catalog_profile", self.check()["issues"])

    def test_cli_valid_and_invalid(self):
        module = Path(__file__).with_name("regi026_deliverable_intake.py")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            files = {f"{key}.json": json.dumps(value).encode()
                     for key, value in (("record", self.record), ("catalog", self.catalog))}
            files.update({"artifact.bin": ARTIFACT, "report.txt": REPORT})
            for filename, data in files.items():
                (root / filename).write_bytes(data)
            cmd = [sys.executable, "-B", str(module), "--record", str(root / "record.json"),
                   "--artifact", str(root / "artifact.bin"), "--test-report", str(root / "report.txt"),
                   "--catalog", str(root / "catalog.json"), "--confirmed-source-commit", SOURCE]
            ok = subprocess.run(cmd, capture_output=True, check=False)
            self.assertEqual(ok.returncode, 0)
            self.assertEqual(json.loads(ok.stdout)["status"], "human_review_required")
            for malformed in (b'{"x":1,"x":2}', b'[' * 5000 + b']' * 5000, b'{"a":NaN}'):
                (root / "record.json").write_bytes(malformed)
                denied = subprocess.run(cmd, capture_output=True, check=False)
                self.assertEqual(denied.returncode, 2)
                self.assertEqual(json.loads(denied.stdout)["issues"], ["invalid_or_unreadable_input"])


if __name__ == "__main__":
    unittest.main()
