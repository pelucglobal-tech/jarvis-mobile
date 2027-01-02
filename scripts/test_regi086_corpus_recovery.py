import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from regi086_corpus_recovery import recovery_review, fingerprints, verify_clean, verify_complete_corpus, CLI_FILES
from regi_internal_executor import ROOT,audit_risks_and_blockers
from regi033_review_cards import materialize
from regi069_cli import run_request,demo_request

class CorpusRecoveryTests(unittest.TestCase):
    def test_real_chain_rehearsal_with_recovery(self):
        checks,details=recovery_review(ROOT,audit_risks_and_blockers())
        self.assertTrue(all(checks.values()),checks)
        self.assertEqual(details["source_count"],7)
        self.assertEqual(details["card_count"],45)
        self.assertEqual(details["corpus_files"],26)
        self.assertEqual(details["origin_files"],24)
        self.assertEqual(details["cli_files"],10)
        self.assertEqual(details["detected_faults"],{"AUSENTE":1,"CAMBIADO":1,"COINCIDE":5})
        self.assertEqual(len(details["dashboard_html_sha256"]),64)
        self.assertFalse(details["real_memory_recovered"])
        self.assertFalse(details["cloud_write_performed"])
        self.assertFalse(details["cross_device_verified"])

    def test_unknown_root_cannot_be_used_to_execute_fixture(self):
        with tempfile.TemporaryDirectory() as tmp,patch("regi086_corpus_recovery.materialize",side_effect=AssertionError):
            checks,details=recovery_review(Path(tmp),{})
        self.assertFalse(checks["actual_repository_scope"])
        self.assertFalse(details["execution_authorized"])

    def test_fingerprints_reject_missing_extra_or_symlink(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp);(directory/"a.json").write_text("{}")
            self.assertEqual(len(fingerprints(directory,{"a.json"})),1)
            with self.assertRaises(ValueError):fingerprints(directory,{"a.json","b.json"})
            (directory/"b.json").write_text("{}")
            with self.assertRaises(ValueError):fingerprints(directory,{"a.json"})
            (directory/"b.json").unlink()
            (directory/"b.json").symlink_to(directory/"a.json")
            with self.assertRaises(OSError):fingerprints(directory,{"a.json","b.json"})

    def test_complete_corpus_gate_rejects_an_independently_missing_bundle(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory=Path(tmp);materialize(directory)
            reference=fingerprints(directory)
            self.assertEqual(len(verify_complete_corpus(directory,reference)[0]),45)
            first=next(iter(reference))
            (directory/first).unlink()
            with self.assertRaisesRegex(ValueError,"unexpected_rehearsal_files"):
                verify_complete_corpus(directory,reference)

    def test_tampering_against_fresh_baseline_and_missing_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp);corpus=root/"corpus";corpus.mkdir();materialize(corpus)
            cli=root/"cli";run_request(demo_request(),corpus,cli)
            original=fingerprints(cli,CLI_FILES)
            self.assertTrue(verify_clean(cli))
            (cli/"knowledge.json").write_text("{}")
            self.assertNotEqual(fingerprints(cli,CLI_FILES),original)
            self.assertFalse(verify_clean(cli))
            (cli/"status.json").unlink()
            with self.assertRaises(OSError):verify_clean(cli)

    def test_invalid_risk_result_is_not_review_pass(self):
        checks,_=recovery_review(ROOT,{"risks_total":True,"high":0,"medium":0})
        self.assertFalse(checks["current_risk_result_scope"])

if __name__=="__main__":
    unittest.main()
