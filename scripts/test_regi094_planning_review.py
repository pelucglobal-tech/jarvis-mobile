import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import regi094_planning_review as pr
from regi_registry_evidence_audit import build_report
from regi_operations_queue import build_operations_queue

ROOT=Path(__file__).resolve().parents[1]
class PlanningReviewTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.catalog=json.loads((ROOT/pr.CATALOG).read_text())
        cls.registry=json.loads((ROOT/pr.REGISTRY).read_text())
        cls.ledger=json.loads((ROOT/pr.LEDGER).read_text())
        cls.plan=(ROOT/pr.PLAN).read_text()
        cls.status=pr.project_status(ROOT)
        cls.risk=pr.risk_audit(ROOT)
        with tempfile.TemporaryDirectory() as tmp:
            evidence=build_report(ROOT,Path(tmp))
        cls.cycle={
            "project_status_digest":{k:cls.status[k] for k in ("departments_registered","content_batches_present","shorts_in_registered_batches")},
            "risk_and_blocker_audit":{"risks_total":len(cls.risk["risks"]),"high":cls.risk["counts"]["high"],"medium":cls.risk["counts"]["medium"]},
            "owner_decision_queue":build_operations_queue(cls.catalog["departments"],cls.registry["departments"],evidence["departments"]),
            "sync_continuity":{"cross_device_verified":False,"cloud_write_performed":False}}
    def setUp(self):
        self.args=copy.deepcopy([self.catalog,self.registry,self.ledger,self.plan,self.status,self.risk,self.cycle])
    def test_real_sources_current_dependencies(self):
        checks,details=pr.planning_review(ROOT,self.cycle,self.ledger)
        self.assertTrue(all(checks.values()),checks)
        self.assertEqual(len(details["source_hashes"]),10)
        self.assertEqual(details["milestone_pending_dependencies"]["M4"],["live_model_quota_verified","live_inference_verified"])
        self.assertIn("android_pc_sync_verified",details["milestone_pending_dependencies"]["M3"])
        self.assertFalse(details["execution_authorized"])
        self.assertEqual(details["dates_committed"],0)
        self.assertIn("M4_legacy_disabled_label_vs_recorded_manual_configuration_not_live_verified",details["planning_wording_discrepancies"])
    def test_missing_plan_requirement(self):
        self.args[3]=self.plan.replace("Cuenta y plan Free confirmados","Cuenta cualquiera")
        self.assertFalse(pr.reconcile(*self.args)[0]["historical_plan_requirements_present"])
    def test_tampered_status_count_and_risk_count(self):
        self.args[6]["project_status_digest"]["content_batches_present"]+=1
        self.args[6]["risk_and_blocker_audit"]["high"]+=1
        checks,_=pr.reconcile(*self.args)
        self.assertFalse(checks["current_status_reconciled"])
        self.assertFalse(checks["current_risk_reconciled"])
    def test_premature_milestone_completion_and_runtime(self):
        self.args[4]["milestones"][2]["status"]="complete"
        self.args[4]["runtime_success_claimed"]=True
        self.assertFalse(pr.reconcile(*self.args)[0]["milestones_exact_and_no_runtime_claim"])
    def test_invalid_gate_bool_and_sync_claim(self):
        self.args[2]["gates"]["live_model_quota_verified"]["verified"]=1
        self.args[6]["sync_continuity"]["cross_device_verified"]=True
        checks,_=pr.reconcile(*self.args)
        self.assertFalse(checks["gate_schema_and_dependency_status"])
        self.assertFalse(checks["sync_pending_not_disguised_as_completion"])
    def test_queue_missing_or_permission_granted(self):
        self.args[6]["owner_decision_queue"]["queue"].pop()
        self.args[6]["owner_decision_queue"]["queue"][0]["execution_authorized"]=True
        self.assertFalse(pr.reconcile(*self.args)[0]["review_queue_matches_blocked_and_manual_departments"])
    def test_registry_d13_changed(self):
        next(r for r in self.args[1]["departments"] if r["id"]=="D13")["trigger"]="weekly"
        self.assertFalse(pr.reconcile(*self.args)[0]["d13_d31_exclusion_and_d36_schedule_intact"])
    def test_wrong_cycle_ledger_rejected(self):
        self.args[2]["gates"]["android_pc_sync_verified"]["verified"]=True
        self.assertFalse(pr.planning_review(ROOT,self.cycle,self.args[2])[0]["planning_evidence_consistent"])
    def test_source_absent_or_mutated_during_snapshot(self):
        read=pr.read
        with patch.object(pr,"read",side_effect=FileNotFoundError):
            self.assertFalse(pr.planning_review(ROOT,self.cycle,self.ledger)[0]["planning_evidence_consistent"])
        calls=[]
        def changed(root,relative):
            data=read(root,relative)
            if relative==pr.PLAN:
                calls.append(relative)
                if len(calls)>1:return data+b"changed"
            return data
        with patch.object(pr,"read",side_effect=changed):
            self.assertFalse(pr.planning_review(ROOT,self.cycle,self.ledger)[0]["sources_unchanged_during_review"])
