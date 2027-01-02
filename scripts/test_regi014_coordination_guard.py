from datetime import datetime, timezone
import unittest

from regi014_coordination_guard import audit, blob_sha, overlap, parse, propose_reservation

NOW = datetime(2026, 12, 31, 8, 40, tzinfo=timezone.utc)
PREFIX = "# Register\n\n"
ROW1 = "| REGI-001 | P0 | D07 | A | ChatGPT | POR TOMAR; sin reserva |\n"
ROW2 = "| REGI-002 | P1 | D31 | B | Nexo | EN CURSO; Nexo; 2026-12-31 08:33 UTC; vence 12:33 UTC; rama `work/nexo/REGI-002`; archivos previstos `scripts/other.py`; sin producción |\n"
ROW3 = "| REGI-003 | P2 | D13 | C | Ninguno | CANCELADO/excluido |\n"
BASE = PREFIX + ROW1 + ROW2 + ROW3


class GuardTests(unittest.TestCase):
    def proposal(self, text=BASE, sha=None, task="REGI-001", paths=None, minutes=240, now=NOW):
        return propose_reservation(text, expected_sha=sha or blob_sha(text), task_id=task,
                                   assignee="ChatGPT", now=now, minutes=minutes,
                                   paths=paths or ["scripts/new.py"])

    def test_audit_and_priority(self):
        report = audit(BASE, NOW)
        self.assertEqual(report["ready"], [{"id": "REGI-001", "priority": "P0"}])
        self.assertEqual(len(report["active"]), 1)
        self.assertFalse(report["findings"])
        self.assertFalse(report["remote_changes"])

    def test_reservation_replaces_only_status(self):
        out = self.proposal()
        self.assertEqual(out.splitlines()[3], ROW2.strip())
        self.assertTrue(out.endswith(ROW3))
        self.assertEqual(audit(out, NOW)["active"][0]["id"], "REGI-001")
        self.assertIn("work/chatgpt/REGI-001", out)
        self.assertNotIn("POR TOMAR", out)

    def test_crlf_and_blob_sha(self):
        text = BASE.replace("\n", "\r\n")
        out = self.proposal(text)
        self.assertEqual(out.count("\r\n"), text.count("\r\n"))
        self.assertNotEqual(blob_sha(text), blob_sha(BASE))
        self.assertIn(ROW2.replace("\n", "\r\n"), out)

    def test_stale_sha_rejected(self):
        with self.assertRaisesRegex(ValueError, "stale_blob"):
            self.proposal(sha="0"*40)

    def test_duplicate_id(self):
        with self.assertRaisesRegex(ValueError, "duplicate_id"):
            parse(BASE + ROW1)

    def test_bad_columns(self):
        with self.assertRaisesRegex(ValueError, "invalid_columns"):
            parse(BASE + "| REGI-009 | P1 | D07 |\n")

    def test_expired_not_free(self):
        now = datetime(2026, 12, 31, 13, 0, tzinfo=timezone.utc)
        self.assertEqual(audit(BASE, now)["findings"][0]["code"], "expired_review_required")
        with self.assertRaisesRegex(ValueError, "resolve_register_findings"):
            self.proposal(now=now)

    def test_branch_mismatch(self):
        text = BASE.replace("work/nexo/REGI-002", "main")
        self.assertEqual(audit(text, NOW)["findings"][0]["code"], "branch_mismatch")

    def test_excluded_department_not_reservable(self):
        text = BASE.replace("CANCELADO/excluido", "POR TOMAR")
        self.assertEqual(audit(text, NOW)["findings"][0]["code"], "excluded_department")
        with self.assertRaises(ValueError):
            self.proposal(text, task="REGI-003")

    def test_active_task_not_reservable(self):
        with self.assertRaisesRegex(ValueError, "task_not_available"):
            self.proposal(task="REGI-002")

    def test_scope_overlap(self):
        self.assertTrue(overlap("scripts/new.py", "scripts/*.py"))
        self.assertTrue(overlap("scripts", "scripts/new.py"))
        self.assertTrue(overlap("scripts/regi*.py", "scripts/regi001_*"))
        self.assertFalse(overlap("scripts/regi002_*", "scripts/regi006_*"))
        with self.assertRaisesRegex(ValueError, "possible_file_overlap"):
            self.proposal(paths=["scripts/*.py"])

    def test_overlap_audit(self):
        out = self.proposal().replace("scripts/new.py", "scripts/*.py")
        self.assertTrue(any(f["code"] == "possible_file_overlap" for f in audit(out, NOW)["findings"]))

    def test_invalid_path_and_duration(self):
        for path in ["../secret", "/absolute", "scripts//a"]:
            with self.assertRaisesRegex(ValueError, "invalid_path"):
                self.proposal(paths=[path])
        with self.assertRaisesRegex(ValueError, "parameters"):
            self.proposal(minutes=241)

    def test_midnight_rollover(self):
        text = PREFIX + ROW1
        now = datetime(2026, 12, 31, 23, 45, tzinfo=timezone.utc)
        out = self.proposal(text, now=now, minutes=60)
        result = audit(out, now)
        self.assertEqual(result["active"][0]["expires"], "2027-01-01T00:45:00+00:00")

    def test_leading_wildcard_conservative_overlap(self):
        self.assertTrue(overlap("*.py", "scripts/regi*"))
        self.assertTrue(overlap("?cripts/*", "scripts/regi*"))

    def test_unknown_state_suffix_rejected(self):
        with self.assertRaisesRegex(ValueError, "unknown_state"):
            parse(BASE.replace("POR TOMAR;", "POR TOMARFALSO;"))

    def test_duplicate_active_paths_rejected(self):
        text = BASE.replace("`scripts/other.py`", "`scripts/other.py`, `scripts/other.py`")
        self.assertTrue(any(f["code"] == "invalid_path_scope" for f in audit(text, NOW)["findings"]))

    def test_exclusion_with_separator(self):
        text = BASE.replace("D13 |", "D13,D07 |").replace("CANCELADO/excluido", "POR TOMAR")
        self.assertTrue(any(f["code"] == "excluded_department" for f in audit(text, NOW)["findings"]))
        with self.assertRaises(ValueError):
            self.proposal(text, task="REGI-003")

    def test_malformed_active_reservation_fails_closed(self):
        text = BASE.replace("vence 12:33 UTC", "sin vencimiento")
        self.assertEqual(audit(text, NOW)["findings"][0]["code"], "unparseable_reservation")


if __name__ == "__main__":
    unittest.main()
