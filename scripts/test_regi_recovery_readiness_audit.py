import unittest
from datetime import datetime, timezone, timedelta

from scripts.regi_recovery_readiness_audit import audit_recovery_manifest

NOW = datetime(2026, 12, 16, 12, tzinfo=timezone.utc)


def manifest():
    return {
        "backup_id": "backup-2026-12-16",
        "created_at": "2026-12-16T08:00:00Z",
        "sha256": "a" * 64,
        "size_bytes": 4096,
        "encrypted": True,
        "owner_approval": True,
        "restore_drill": {
            "tested_at": "2026-12-16T09:00:00Z",
            "result": "passed",
            "evidence_ref": "drill-report-001",
        },
    }


class RecoveryReadinessAuditTests(unittest.TestCase):
    def test_complete_metadata_is_ready_but_does_not_claim_restore_verified(self):
        report = audit_recovery_manifest(manifest(), now=NOW)
        self.assertTrue(report["metadata_ready_for_owner_review"])
        self.assertFalse(report["restore_verified"])
        self.assertFalse(report["data_accessed"])
        self.assertFalse(report["data_modified"])
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)

    def test_old_backup_is_warning_not_silent_success(self):
        data = manifest()
        data["created_at"] = (NOW - timedelta(hours=30)).isoformat()
        report = audit_recovery_manifest(data, now=NOW)
        self.assertTrue(report["metadata_ready_for_owner_review"])
        self.assertIn("backup_older_than_freshness_target", report["warnings"])

    def test_future_timestamp_blocks(self):
        data = manifest()
        data["created_at"] = (NOW + timedelta(hours=1)).isoformat()
        report = audit_recovery_manifest(data, now=NOW)
        self.assertIn("backup_timestamp_in_future", report["blockers"])

    def test_invalid_checksum_and_zero_size_block(self):
        data = manifest()
        data["sha256"] = "not-a-checksum"
        data["size_bytes"] = 0
        report = audit_recovery_manifest(data, now=NOW)
        self.assertIn("checksum_format_invalid", report["blockers"])
        self.assertIn("backup_size_invalid", report["blockers"])

    def test_unconfirmed_encryption_and_owner_approval_block(self):
        data = manifest()
        data["encrypted"] = False
        data["owner_approval"] = False
        report = audit_recovery_manifest(data, now=NOW)
        self.assertIn("encryption_not_confirmed", report["blockers"])
        self.assertIn("owner_approval_missing", report["blockers"])

    def test_failed_or_unreferenced_restore_drill_blocks(self):
        data = manifest()
        data["restore_drill"]["result"] = "failed"
        data["restore_drill"]["evidence_ref"] = ""
        report = audit_recovery_manifest(data, now=NOW)
        self.assertIn("restore_drill_not_passed", report["blockers"])
        self.assertIn("restore_drill_reference_invalid", report["blockers"])

    def test_sensitive_reference_is_rejected_without_echo(self):
        data = manifest()
        data["restore_drill"]["evidence_ref"] = "token=do-not-leak"
        report = audit_recovery_manifest(data, now=NOW)
        self.assertIn("restore_drill_reference_invalid", report["blockers"])
        self.assertNotIn("do-not-leak", str(report))

    def test_naive_clock_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "now_must_be_timezone_aware"):
            audit_recovery_manifest(manifest(), now=datetime(2026, 12, 16, 12))

    def test_invalid_manifest_shape_fails_closed(self):
        report = audit_recovery_manifest(None, now=NOW)
        self.assertFalse(report["metadata_ready_for_owner_review"])
        self.assertFalse(report["restore_verified"])


if __name__ == "__main__":
    unittest.main()
