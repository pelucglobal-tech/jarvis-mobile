import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import regi092_document_review as dr
from regi090_supervisor import reproduce

ROOT=Path(__file__).resolve().parents[1]
REGISTRY={"departments_checked":42,"evidence_present":18,"declared_not_verified":10,"evidence_missing":4,"trigger_not_verified":1}

class DocumentReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.demo=json.loads((ROOT/dr.DEMO).read_bytes())
        cls.actual=reproduce()

    def test_real_document_review(self):
        checks,details=dr.document_review(ROOT,REGISTRY)
        self.assertTrue(all(checks.values()),checks)
        self.assertEqual(details["original_files_checked"],5)
        self.assertEqual(details["stage_result_counts"],[0,1,1,2])
        self.assertFalse(details["real_queue_verified"])

    def test_corrupt_missing_and_symlink_prevent_supervisor_call(self):
        for kind in ("missing","changed","linked"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)
                for rel in (*dr.ORIGINS,dr.SUPERVISOR):
                    dst=root/rel
                    dst.parent.mkdir(parents=True,exist_ok=True)
                    dst.write_bytes((ROOT/rel).read_bytes())
                bad=root/dr.DEMO
                if kind=="missing":
                    bad.unlink()
                elif kind=="changed":
                    bad.write_bytes(b"{}")
                else:
                    bad.unlink()
                    bad.symlink_to(ROOT/dr.DEMO)
                with patch("regi090_supervisor.reproduce") as run:
                    self.assertFalse(dr.document_review(root,REGISTRY)[0]["documentary_chain_verified"])
                    run.assert_not_called()

    def test_pinned_supervisor_changed(self):
        with patch.object(dr,"SUPERVISOR_SHA","0"*64), patch("regi090_supervisor.reproduce") as run:
            self.assertFalse(dr.document_review(ROOT,REGISTRY)[0]["documentary_chain_verified"])
            run.assert_not_called()

    def test_discrepant_stage_events_or_results(self):
        for field in ("events","synthetic_results"):
            demo=copy.deepcopy(self.demo)
            demo["checkpoint_before_commit"][field]=copy.deepcopy(demo["final"][field])
            checks,_=dr.reconcile(demo,self.actual,REGISTRY)
            self.assertFalse(all(checks.values()))

    def test_discrepant_exit_or_hash(self):
        for key,val in (("crash_before_commit",{"exit_code":72}),("final_report_sha256","0"*64),("replay_identical",1)):
            demo=copy.deepcopy(self.demo)
            demo[key]=val
            self.assertFalse(dr.reconcile(demo,self.actual,REGISTRY)[0]["exit_and_final_digest_match"])

    def test_supervisor_scope_or_result_adversarial(self):
        for key,val in (("synthetic_results",3),("real_jobs_executed",False),("external_actions",1),("production_recovery_verified",True),("unconfirmed_recovery_denied",2)):
            actual={**self.actual,key:val}
            self.assertFalse(dr.reconcile(self.demo,actual,REGISTRY)[0]["actual_supervisor_summary_exact"])

    def test_unrelated_or_invalid_cycle_evidence(self):
        self.assertFalse(dr.reconcile(self.demo,self.actual,{})[0]["cycle_registry_evidence_scope"])
        self.assertFalse(dr.reconcile(self.demo,self.actual,{**REGISTRY,"departments_checked":True})[0]["cycle_registry_evidence_scope"])
