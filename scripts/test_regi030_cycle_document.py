"""Fresh real-cycle report and adversarial tampering tests."""
import copy
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from regi_internal_executor import ROOT, PLAN, execute
from regi030_cycle_document import render_cycle, main


class ReportTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cwd=Path.cwd()
        try:
            os.chdir(ROOT)
            with tempfile.TemporaryDirectory() as tmp, patch("regi_internal_executor.OUT",Path(tmp)/"out"):
                # Document tests exercise the clean-report contract with an
                # explicitly synthetic A051 result; actual unsafe workflow
                # evidence remains tested in the executor and dedicated suite.
                from regi054_workflow_review import workflow_review
                if not all(workflow_review(ROOT)[0].values()):
                    with patch("regi054_workflow_review.workflow_review", return_value=(
                        {"synthetic_clean_workflow_fixture":True},{"fixture_only":True})):
                        cls.report=execute(PLAN,Path(tmp)/"journal.jsonl","doc-20261231T120000123456Z")
                else:
                    cls.report=execute(PLAN,Path(tmp)/"journal.jsonl","doc-20261231T120000123456Z")
        finally:
            os.chdir(cwd)
    def test_real_cycle_document(self):
        result=render_cycle(self.report,"a"*40)
        self.assertIn("Operaciones completadas: 28",result)
        self.assertIn("Revisiones deterministas correctas: 15",result)
        self.assertIn("A044: integridad y correspondencia",result)
        self.assertEqual(len([s for s in result.splitlines() if s.startswith("| D") and s[3:5].isdigit()]),42)
        self.assertIn("| D13 | 0 | 0 | Excluido por propietario | — |",result)
        self.assertIn("No acredita cuota de proveedor",result)
    def reject(self, mutate):
        value=copy.deepcopy(self.report)
        mutate(value)
        with self.assertRaises(ValueError):
            render_cycle(value,"a"*40)
    def test_wrong_schema(self):
        self.reject(lambda x:x.update(worker="other"))
    def test_unsafe_flags(self):
        self.reject(lambda x:x.update(ai_calls=1))
        self.reject(lambda x:x.update(spending_eur=False))
    def test_partial(self):
        self.reject(lambda x:x.update(events=x["events"][:-1]))
    def test_department_fake_count(self):
        self.reject(lambda x:x["cycle_delivery_evidence"]["department_evidence"][0].update(related_repository_results=100))
    def test_packet_execution(self):
        self.reject(lambda x:x["cycle_delivery_evidence"]["review_packets"][0].update(state="executed"))
    def test_blocked_a051_never_renders_green_report(self):
        def mutate(x):
            row=next(r for r in x["profile_review_execution"]["results"] if r["profile_id"]=="A051")
            row["status"]="review_failed"
            x["profile_review_execution"]["review_jobs_passed"]=14
            x["profile_review_execution"]["review_jobs_failed"]=1
        self.reject(mutate)
    def test_profile_hash_tamper(self):
        self.reject(lambda x:x["profile_review_execution"]["results"][0].update(review_output_sha256="0"*64))
    def test_profile_wrong_dept(self):
        self.reject(lambda x:x["profile_review_execution"]["results"][0].update(department_id="D13"))
    def test_profile_changed_permission(self):
        self.reject(lambda x:x["profile_review_execution"]["results"][0].update(persistent_agent_activation=True))
    def test_existing_output_refused_before_execution(self):
        cwd=Path.cwd()
        try:
            os.chdir(ROOT)
            with tempfile.TemporaryDirectory() as tmp,patch("regi030_cycle_document.execute",side_effect=AssertionError):
                dest=Path(tmp)/"existing.md"
                dest.write_text("unchanged")
                self.assertEqual(main(["--reference","a"*40,"--output",str(dest)]),1)
                self.assertEqual(dest.read_text(),"unchanged")
        finally:
            os.chdir(cwd)
    def test_output_never_contains_raw_evidence_or_unvalidated_ref(self):
        with self.assertRaises(ValueError):
            render_cycle(self.report,"# forged")
        text=render_cycle(self.report,"a"*40)
        self.assertNotIn("result_sha256",text)
        self.assertNotIn("https://",text)
    def test_non_document_run_rejected(self):
        self.reject(lambda x:x.update(run_id="wrong"))


if __name__=="__main__":
    unittest.main()
