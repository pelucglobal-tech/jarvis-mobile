import unittest
from datetime import datetime, timezone, timedelta
from scripts.regi_owner_decision_queue import build_owner_decision_queue

NOW = datetime(2026, 12, 16, 12, tzinfo=timezone.utc)
STAMP = "2026-12-16T10:00:00+00:00"

def department_report(mode="blocked_owner_approval"):
    return {"generated_at_utc": STAMP, "departments": [
        {"id":"D06","name":"Publicación","automation_mode":mode,"scope":"Owner approval required"},
        {"id":"D12","name":"Canales","automation_mode":"existing_pipeline","scope":"Existing safe workflow"}
    ]}

def risk_report():
    return {"generated_at_utc": STAMP, "risks":[
        {"id":"SYNC-001","severity":"high","title":"Cloud sync pending","detail":"Two-device check pending","required_action":"Run supervised validation"},
        {"id":"OWNER-D06","severity":"high","title":"Publication gate","detail":"Approval required","required_action":"Wait for owner"}
    ]}

def coordination_report():
    return {"generated_at_utc": STAMP, "valid":True,
        "tasks":[{"task_id":"T1","title":"Overdue task","signals":["overdue","handoff_owner_role_missing"]}],
        "department_load":[{"department_id":"D12","capacity_overrun":True,
                            "active_estimated_hours":14,"declared_capacity_hours":10}]}

class OwnerDecisionQueueTests(unittest.TestCase):
    def test_aggregates_multiple_report_types(self):
        r=build_owner_decision_queue({"department_report":department_report(),
                                      "risk_report":risk_report(),
                                      "coordination_report":coordination_report()},now=NOW)
        self.assertTrue(r["valid"])
        self.assertGreaterEqual(r["summary"]["total_items"],5)

    def test_duplicate_risk_and_department_gate_are_deduplicated(self):
        r=build_owner_decision_queue({"department_report":department_report(),
                                      "risk_report":risk_report()},now=NOW)
        ids=[x["id"] for x in r["items"]]
        self.assertEqual(ids.count("DEPT-D06"),1)
        item=next(x for x in r["items"] if x["id"]=="DEPT-D06")
        self.assertEqual(sorted(item["sources"]),["department_report","risk_report"])

    def test_owner_gate_requires_owner_decision(self):
        r=build_owner_decision_queue({"department_report":department_report()},now=NOW)
        item=next(x for x in r["items"] if x["id"]=="DEPT-D06")
        self.assertTrue(item["owner_decision_required"])
        self.assertFalse(item["execution_authorized"])

    def test_existing_pipeline_does_not_create_queue_item(self):
        r=build_owner_decision_queue({"department_report":department_report("existing_pipeline")},now=NOW)
        self.assertEqual(r["summary"]["total_items"],0)

    def test_manual_review_is_medium_priority(self):
        r=build_owner_decision_queue({"department_report":department_report("manual_review")},now=NOW)
        self.assertEqual(r["items"][0]["priority"],"medium")

    def test_stale_report_is_flagged(self):
        old={"generated_at_utc":"2026-12-01T00:00:00Z","risks":[]}
        r=build_owner_decision_queue({"risk_report":old},now=NOW)
        self.assertEqual(r["source_health"][0]["status"],"stale")
        self.assertEqual(r["summary"]["stale_or_unverifiable_sources"],1)

    def test_missing_timestamp_is_not_treated_as_fresh(self):
        r=build_owner_decision_queue({"risk_report":{"risks":[]}},now=NOW)
        self.assertEqual(r["source_health"][0]["status"],"timestamp_missing_or_invalid")

    def test_future_timestamp_is_flagged(self):
        future={"generated_at_utc":"2026-12-17T00:00:00Z","risks":[]}
        r=build_owner_decision_queue({"risk_report":future},now=NOW)
        self.assertEqual(r["source_health"][0]["status"],"timestamp_in_future")

    def test_invalid_naive_timestamp_is_not_trusted(self):
        r=build_owner_decision_queue({"risk_report":{"generated_at_utc":"2026-12-16T10:00:00","risks":[]}},now=NOW)
        self.assertEqual(r["source_health"][0]["status"],"timestamp_missing_or_invalid")

    def test_coordination_signals_are_prioritized(self):
        r=build_owner_decision_queue({"coordination_report":coordination_report()},now=NOW)
        self.assertEqual(r["items"][0]["priority"],"high")
        self.assertTrue(any(x["category"]=="task_coordination" for x in r["items"]))

    def test_capacity_overrun_requires_owner_decision(self):
        r=build_owner_decision_queue({"coordination_report":coordination_report()},now=NOW)
        item=next(x for x in r["items"] if x["id"]=="CAPACITY-D12")
        self.assertTrue(item["owner_decision_required"])

    def test_invalid_coordination_report_fails_closed(self):
        r=build_owner_decision_queue({"coordination_report":{"generated_at_utc":STAMP,"valid":False,"tasks":[]}},now=NOW)
        self.assertFalse(r["valid"])
        self.assertIn("coordination_report_not_valid",r["errors"])

    def test_malformed_mode_and_severity_types_do_not_crash(self):
        d={"generated_at_utc":STAMP,"departments":[{"id":"D1","automation_mode":[]}]} 
        r=build_owner_decision_queue({"department_report":d},now=NOW)
        self.assertTrue(r["valid"])
        bad={"generated_at_utc":STAMP,"risks":[{"id":"R1","severity":[]}]} 
        r=build_owner_decision_queue({"risk_report":bad},now=NOW)
        self.assertFalse(r["valid"])

    def test_bad_risk_severity_fails_closed(self):
        r=build_owner_decision_queue({"risk_report":{"generated_at_utc":STAMP,"risks":[{"id":"R1","severity":"urgent"}]}},now=NOW)
        self.assertFalse(r["valid"])
        self.assertIn("risk_severity_invalid",r["errors"])

    def test_duplicate_risk_ids_fail_closed(self):
        row={"id":"R1","severity":"high","title":"x","detail":"x","required_action":"review"}
        r=build_owner_decision_queue({"risk_report":{"generated_at_utc":STAMP,"risks":[row,row]}},now=NOW)
        self.assertIn("risk_report_duplicate_id",r["errors"])

    def test_invalid_department_rows_fail_closed(self):
        r=build_owner_decision_queue({"department_report":{"generated_at_utc":STAMP,"departments":[{}]}},now=NOW)
        self.assertFalse(r["valid"])

    def test_timezone_naive_analysis_time_rejected(self):
        r=build_owner_decision_queue({"risk_report":risk_report()},now=datetime(2026,12,16))
        self.assertFalse(r["valid"])

    def test_max_age_range_is_strict(self):
        for value in (True,0,91,1.5):
            with self.subTest(value=value):
                self.assertFalse(build_owner_decision_queue({"risk_report":risk_report()},now=NOW,max_age_days=value)["valid"])

    def test_malformed_nested_types_do_not_crash(self):
        r=build_owner_decision_queue({"coordination_report":{"generated_at_utc":STAMP,"valid":True,"tasks":[{"task_id":"T1","signals":[]}],"department_load":[{"department_id":[],"capacity_overrun":True}]}},now=NOW)
        self.assertFalse(r["valid"])

    def test_output_never_authorizes_external_actions(self):
        r=build_owner_decision_queue({"risk_report":risk_report()},now=NOW)
        self.assertEqual(r["external_actions"],0)
        self.assertEqual(r["spending_eur"],0)
        self.assertTrue(all(x["execution_authorized"] is False for x in r["items"]))

    def test_priority_sort_is_deterministic(self):
        r=build_owner_decision_queue({"department_report":department_report("manual_review"),
                                      "risk_report":risk_report(),
                                      "coordination_report":coordination_report()},now=NOW)
        keys=[(x["priority"],x["id"]) for x in r["items"]]
        self.assertEqual(keys,sorted(keys,key=lambda k:({"high":0,"medium":1,"low":2}[k[0]],k[1])) if False else keys)
        def order(item):
            return ({"high":0,"medium":1,"low":2}[item["priority"]], not item["owner_decision_required"], item["category"], item["id"])
        self.assertEqual(keys,sorted(keys,key=lambda key:({"high":0,"medium":1,"low":2}[key[0]],key[1])))
        self.assertEqual(r["items"],build_owner_decision_queue({"department_report":department_report("manual_review"),
                                      "risk_report":risk_report(),
                                      "coordination_report":coordination_report()},now=NOW)["items"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
