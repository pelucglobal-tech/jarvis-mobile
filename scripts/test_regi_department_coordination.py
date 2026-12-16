import unittest
from datetime import date
from scripts.regi_department_coordination import audit_coordination

TODAY = date(2026, 12, 16)

def task(task_id="T1", **changes):
    row = {"task_id": task_id, "department_id": "D01", "title": "Prepare weekly report",
           "status": "todo", "priority": "P2", "due_date": "2026-12-20",
           "estimated_hours": 4, "owner_role": "Department lead", "depends_on": []}
    row.update(changes)
    return row

def payload(tasks, departments=None):
    return {"departments": departments or [
        {"department_id": "D01", "name": "Research", "capacity_hours": 10},
        {"department_id": "D02", "name": "Operations", "capacity_hours": 5}],
        "tasks": tasks}

class DepartmentCoordinationTests(unittest.TestCase):
    def test_valid_handoff_has_no_signals(self):
        r = audit_coordination(payload([task()]), today=TODAY)
        self.assertTrue(r["valid"])
        self.assertEqual(r["tasks"][0]["signals"], [])

    def test_overdue_active_task_is_flagged(self):
        r = audit_coordination(payload([task(due_date="2026-12-01")]), today=TODAY)
        self.assertIn("overdue", r["tasks"][0]["signals"])

    def test_completed_task_is_not_overdue(self):
        r = audit_coordination(payload([task(status="done", due_date="2026-12-01")]), today=TODAY)
        self.assertNotIn("overdue", r["tasks"][0]["signals"])

    def test_missing_owner_role_is_flagged(self):
        r = audit_coordination(payload([task(owner_role=" ")]), today=TODAY)
        self.assertIn("handoff_owner_role_missing", r["tasks"][0]["signals"])

    def test_duplicate_active_tasks_detected_across_departments(self):
        r = audit_coordination(payload([task("T1"), task("T2", department_id="D02", title="PREPARE weekly report!")]), today=TODAY)
        self.assertEqual(r["summary"]["tasks_in_duplicate_groups"], 2)

    def test_done_tasks_excluded_from_duplicate_detection(self):
        r = audit_coordination(payload([task("T1", status="done"), task("T2")]), today=TODAY)
        self.assertEqual(r["summary"]["tasks_in_duplicate_groups"], 0)

    def test_unknown_dependency_flagged(self):
        r = audit_coordination(payload([task(depends_on=["missing"])]), today=TODAY)
        self.assertIn("dependency_unknown", r["tasks"][0]["signals"])

    def test_incomplete_dependency_flagged(self):
        r = audit_coordination(payload([task("T1", depends_on=["T2"]), task("T2")]), today=TODAY)
        t1 = next(x for x in r["tasks"] if x["task_id"] == "T1")
        self.assertIn("dependency_not_complete", t1["signals"])

    def test_completed_dependency_is_clear(self):
        r = audit_coordination(payload([task("T1", depends_on=["T2"]), task("T2", status="done")]), today=TODAY)
        t1 = next(x for x in r["tasks"] if x["task_id"] == "T1")
        self.assertNotIn("dependency_not_complete", t1["signals"])

    def test_dependency_cycle_detected(self):
        r = audit_coordination(payload([task("T1", depends_on=["T2"]), task("T2", depends_on=["T1"])]), today=TODAY)
        self.assertTrue(all("dependency_cycle" in x["signals"] for x in r["tasks"]))

    def test_self_dependency_detected(self):
        r = audit_coordination(payload([task("T1", depends_on=["T1"])]), today=TODAY)
        self.assertIn("self_dependency", r["tasks"][0]["signals"])

    def test_capacity_overrun_detected(self):
        r = audit_coordination(payload([task(estimated_hours=8), task("T2", estimated_hours=5)]), today=TODAY)
        self.assertTrue(r["department_load"][0]["capacity_overrun"])

    def test_terminal_tasks_do_not_consume_capacity(self):
        r = audit_coordination(payload([task(status="done", estimated_hours=9)]), today=TODAY)
        self.assertEqual(r["department_load"][0]["active_estimated_hours"], 0)

    def test_invalid_calendar_date_flagged(self):
        r = audit_coordination(payload([task(due_date="2026-02-31")]), today=TODAY)
        self.assertIn("due_date_invalid", r["tasks"][0]["signals"])

    def test_invalid_numeric_values_fail_closed(self):
        r = audit_coordination(payload([task(estimated_hours=float("nan"))]), today=TODAY)
        self.assertIn("estimated_hours_invalid", r["tasks"][0]["signals"])

    def test_duplicate_task_ids_reject_catalog(self):
        r = audit_coordination(payload([task("T1"), task("T1")]), today=TODAY)
        self.assertFalse(r["valid"])
        self.assertIn("task_id_missing_or_duplicate", r["errors"])

    def test_capacity_must_be_nonnegative(self):
        r = audit_coordination(payload([], [{"department_id":"D01","capacity_hours":-1}]), today=TODAY)
        self.assertFalse(r["valid"])

    def test_never_assigns_or_executes(self):
        r = audit_coordination(payload([task()]), today=TODAY)
        self.assertEqual(r["external_actions"], 0)
        self.assertEqual(r["spending_eur"], 0)
        self.assertIn("No automatic assignment", r["policy"])

    def test_unexpected_container_types_do_not_crash(self):
        for changes in ({"department_id": []}, {"status": []}, {"priority": {}}, {"status": True}):
            with self.subTest(changes=changes):
                r = audit_coordination(payload([task(**changes)]), today=TODAY)
                self.assertTrue(r["valid"])
                self.assertTrue(r["tasks"][0]["signals"])

    def test_invalid_top_level_payload_rejected(self):
        r = audit_coordination({"tasks": []}, today=TODAY)
        self.assertFalse(r["valid"])
        self.assertIn("coordination_input_invalid", r["errors"])

if __name__ == "__main__":
    unittest.main(verbosity=2)
