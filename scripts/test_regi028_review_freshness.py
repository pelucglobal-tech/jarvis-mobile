import copy
from datetime import datetime, timedelta, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from regi028_review_freshness import prepare_receipt, review_freshness, fingerprint

SOURCE = "b298befce12206159248aeaf6049d40a6119293e"
NOW = datetime(2026, 12, 31, 12, tzinfo=timezone.utc)
ARTIFACT = b"fixture"
REPORT = b"fixture tests, not actual CI"
H = lambda x: hashlib.sha256(x).hexdigest()


class FreshnessTests(unittest.TestCase):
    def setUp(self):
        self.catalog = {"schemaVersion": 1,
                        "departments": [{"id": "D02", "status": "registered_not_active"}],
                        "agents": [{"id": "A005", "departmentId": "D02", "status": "registered_not_active",
                                    "permissions": {"publish": False}}],
                        "existingAgentProfiles": []}
        self.record = {
            "department": "D02", "profile": "A005", "acceptance_ref": "governance/check.md",
            "rights_basis": "owner_created", "rights_ref": "governance/rights.md",
            "source_commit": SOURCE, "expected_sha256": H(ARTIFACT),
            "test_evidence": {"source_commit": SOURCE, "report_sha256": H(REPORT),
                              "evidence_ref": "evidence/report.txt", "passed": 1, "failed": 0, "total": 1},
        }
        self.opts = {"artifact": ARTIFACT, "test_report": REPORT, "catalog": self.catalog,
                     "confirmed_source_commit": SOURCE}
        proposed = prepare_receipt(self.record, **self.opts, now=NOW-timedelta(days=1))
        self.receipt = proposed["receipt"]
        self.anchor = proposed["candidate_receipt_sha256"]

    def check(self, **kw):
        base = dict(self.opts, receipt=self.receipt, expected_receipt_sha256=self.anchor, now=NOW)
        base.update(kw)
        return review_freshness(self.record, **base)

    def test_prepared_receipt_not_anchored(self):
        p = prepare_receipt(self.record, **self.opts, now=NOW)
        self.assertEqual(p["status"], "pending_independent_anchor")
        self.assertFalse(p["anchored"])

    def test_valid_is_not_verified(self):
        r = self.check()
        self.assertTrue(r["receipt_fresh_and_consistent"])
        self.assertEqual(r["status"], "human_review_required")
        for field in ("execute", "publish", "ci_independently_verified", "rights_independently_verified",
                      "acceptance_independently_verified", "permissions_changed"):
            self.assertIs(r[field], False)

    def test_anchor_mismatch(self):
        self.assertIn("receipt_anchor_mismatch", self.check(expected_receipt_sha256="0"*64)["issues"])

    def test_tampering_receipt(self):
        self.receipt["reviewed_at_utc"] = NOW.isoformat()
        self.assertIn("receipt_anchor_mismatch", self.check()["issues"])

    def test_receipt_permissions_even_with_matching_fingerprint(self):
        self.receipt["permission_scope"] = "write"
        self.assertIn("receipt_scope", self.check(expected_receipt_sha256=fingerprint(self.receipt))["issues"])

    def test_freshness_boundary(self):
        self.assertEqual(self.check(now=NOW+timedelta(days=6))["status"], "human_review_required")
        self.assertIn("expired_receipt", self.check(now=NOW+timedelta(days=6, microseconds=1))["issues"])

    def test_future(self):
        self.assertIn("future_receipt", self.check(now=NOW-timedelta(days=2))["issues"])

    def test_offset_timestamp(self):
        self.receipt["reviewed_at_utc"] = "2026-12-30T13:00:00+01:00"
        self.assertIn("invalid_timestamp", self.check(expected_receipt_sha256=fingerprint(self.receipt))["issues"])

    def test_invalid_clock(self):
        self.assertIn("invalid_utc_clock", self.check(now=NOW.replace(tzinfo=None))["issues"])
        self.assertIn("invalid_utc_clock", self.check(now=NOW.astimezone(timezone(timedelta(hours=1))))["issues"])

    def test_changed_artifact_even_with_new_manifest(self):
        self.record["expected_sha256"] = H(b"new")
        issues = self.check(artifact=b"new")["issues"]
        self.assertIn("changed_artifact_sha256", issues)
        self.assertIn("changed_manifest_sha256", issues)

    def test_changed_test_report_even_with_new_manifest(self):
        self.record["test_evidence"]["report_sha256"] = H(b"new")
        self.assertIn("changed_test_report_sha256", self.check(test_report=b"new")["issues"])

    def test_changed_manifest_without_changed_bytes(self):
        self.record["rights_ref"] = "governance/changed_rights.md"
        self.assertIn("changed_manifest_sha256", self.check()["issues"])

    def test_catalog_drift(self):
        self.catalog["title"] = "changed"
        self.assertIn("changed_catalog_sha256", self.check()["issues"])

    def test_source_commit_drift(self):
        self.record["source_commit"] = self.record["test_evidence"]["source_commit"] = "a"*40
        self.assertIn("changed_source_commit", self.check(confirmed_source_commit="a"*40)["issues"])

    def test_excluded_department_blocked_even_if_anchored(self):
        self.record["department"] = "D13"
        self.assertIn("intake_blocked", self.check()["issues"])
        with self.assertRaisesRegex(ValueError, "intake_blocked"):
            prepare_receipt(self.record, **self.opts, now=NOW)

    def test_receipt_schema_closed(self):
        self.receipt["publish"] = True
        self.assertIn("receipt_schema", self.check(expected_receipt_sha256=fingerprint(self.receipt))["issues"])

    def test_bad_timestamp(self):
        for stamp in ("2026-12-30", "2026-13-30T12:00:00Z", "2026-12-30T12:00:00"):
            self.receipt["reviewed_at_utc"] = stamp
            self.assertIn("invalid_timestamp", self.check(expected_receipt_sha256=fingerprint(self.receipt))["issues"])

    def test_cli_prepare_and_recheck(self):
        module = Path(__file__).with_name("regi028_review_freshness.py")
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            for name, value in (("record.json", self.record), ("catalog.json", self.catalog)):
                (root / name).write_text(json.dumps(value), encoding="utf-8")
            (root / "artifact.bin").write_bytes(ARTIFACT)
            (root / "report.txt").write_bytes(REPORT)
            cmd = [sys.executable, "-B", str(module), "--record", str(root / "record.json"),
                   "--artifact", str(root / "artifact.bin"), "--test-report", str(root / "report.txt"),
                   "--catalog", str(root / "catalog.json"), "--confirmed-source-commit", SOURCE]
            p = subprocess.run(cmd + ["--prepare"], capture_output=True, check=False)
            self.assertEqual(p.returncode, 0)
            proposal = json.loads(p.stdout)
            self.assertFalse(proposal["anchored"])
            (root / "receipt.json").write_text(json.dumps(proposal["receipt"]), encoding="utf-8")
            args = ["--receipt", str(root / "receipt.json"), "--expected-receipt-sha256"]
            checked = subprocess.run(cmd + args + [proposal["candidate_receipt_sha256"]],
                                     capture_output=True, check=False)
            self.assertEqual(checked.returncode, 0)
            self.assertEqual(json.loads(checked.stdout)["status"], "human_review_required")
            blocked = subprocess.run(cmd + args + ["0"*64], capture_output=True, check=False)
            self.assertEqual(blocked.returncode, 2)
            self.assertIn("receipt_anchor_mismatch", json.loads(blocked.stdout)["issues"])

    def test_record_and_receipt_not_mutated(self):
        r, receipt, catalog = copy.deepcopy(self.record), copy.deepcopy(self.receipt), copy.deepcopy(self.catalog)
        self.check()
        self.assertEqual((r, receipt, catalog), (self.record, self.receipt, self.catalog))


if __name__ == "__main__":
    unittest.main()
