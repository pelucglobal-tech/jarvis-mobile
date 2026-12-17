import json
import tempfile
import unittest
import threading
from pathlib import Path
from unittest.mock import patch

from regi_internal_executor import execute, PLAN

class InternalExecutorTests(unittest.TestCase):
    def test_default_plan_contains_seven_bounded_internal_audits(self):
        operations = {item["operation"] for item in PLAN}
        self.assertEqual(
            operations,
            {"department_audit", "content_queue_review", "registry_evidence_audit", "project_status_digest", "risk_and_blocker_audit", "skill_registry_audit", "department_review_plan"}
        )
        self.assertEqual(len(PLAN), 7)

    def test_skill_registry_audit_reports_only_allowlisted_primitives(self):
        from regi_internal_executor import audit_skill_registry
        report = audit_skill_registry()
        self.assertEqual(report["skills_registered"],
                         ["plan_work", "spec_project", "test_change"])
        self.assertEqual(report["skills_callable"], 3)
        self.assertEqual(report["planner_status"], "plan_validated")
        self.assertEqual(report["validated_plan_order"], [
            "department_catalog_review", "project_status_review",
            "risk_review", "owner_summary"
        ])
        self.assertFalse(report["plan_execution_authorized"])
        self.assertFalse(report["execution_authorized"])
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)

    def test_department_review_plan_uses_real_42_department_registry(self):
        from regi_internal_executor import audit_department_review_plan
        report = audit_department_review_plan()
        self.assertEqual(report["departments_in_catalogue"], 42)
        self.assertEqual(report["departments_in_review_plan"], 42)
        self.assertEqual(report["priority_departments_first"], ["D12", "D13", "D14"])
        self.assertEqual(report["planner_status"], "plan_validated")
        self.assertFalse(report["plan_execution_authorized"])
        self.assertEqual(report["external_actions"], 0)
        self.assertEqual(report["spending_eur"], 0)

    def test_rejects_empty_plan(self):
        with self.assertRaisesRegex(ValueError, "execution_plan_invalid"):
            execute([], Path(tempfile.gettempdir()) / "unused.jsonl", "test")

    def test_rejects_unknown_operation(self):
        with self.assertRaisesRegex(ValueError, "execution_operation_not_allowlisted"):
            execute([{"task_id": "x", "operation": "publish"}], Path(tempfile.gettempdir()) / "unused.jsonl", "test")

    def test_rejects_duplicate_task_ids(self):
        plan = [{"task_id": "x", "operation": "department_audit"},
                {"task_id": "x", "operation": "content_queue_review"}]
        with self.assertRaisesRegex(ValueError, "execution_task_id_invalid_or_duplicate"):
            execute(plan, Path(tempfile.gettempdir()) / "unused.jsonl", "test")

    def test_rejects_extra_task_fields(self):
        with self.assertRaisesRegex(ValueError, "execution_task_schema_invalid"):
            execute([{"task_id": "x", "operation": "department_audit", "command": "rm -rf /"}],
                    Path(tempfile.gettempdir()) / "unused.jsonl", "test")


    def test_rejects_repeated_operation(self):
        plan = [{"task_id": "x", "operation": "department_audit"},
                {"task_id": "y", "operation": "department_audit"}]
        with self.assertRaisesRegex(ValueError, "execution_operation_duplicate"):
            execute(plan, Path(tempfile.gettempdir()) / "unused.jsonl", "test")

    def test_independent_tasks_run_concurrently(self):
        with tempfile.TemporaryDirectory() as tmp:
            barrier = threading.Barrier(2)
            def handler():
                barrier.wait(timeout=2)
                return {"ok": True}
            with patch("regi_internal_executor.HANDLERS", {
                "department_audit": handler,
                "content_queue_review": handler
            }), patch("regi_internal_executor.OUT", Path(tmp) / "out"):
                result = execute([
                    {"task_id": "a", "operation": "department_audit"},
                    {"task_id": "b", "operation": "content_queue_review"}
                ], Path(tmp) / "journal.jsonl", "parallel-test")
            self.assertEqual(result["tasks_completed"], 2)
            self.assertEqual(result["tasks_failed"], 0)

    def test_runs_only_registered_internal_handlers_and_journals(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = Path(tmp) / "journal.jsonl"
            with patch("regi_internal_executor.HANDLERS", {
                "department_audit": lambda: {"departments_checked": 42}
            }), patch("regi_internal_executor.OUT", Path(tmp) / "out"):
                result = execute([{"task_id": "audit", "operation": "department_audit"}],
                                 journal, "run-123")
            self.assertEqual(result["tasks_completed"], 1)
            self.assertEqual(result["external_actions"], 0)
            events = [json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines()]
            self.assertEqual([event["status"] for event in events], ["started", "completed"])
            event = events[-1]
            self.assertEqual(event["run_id"], "run-123")
            self.assertEqual(event["result"]["departments_checked"], 42)

    def test_caps_concurrency_at_three_workers(self):
        with tempfile.TemporaryDirectory() as tmp:
            active = 0
            maximum = 0
            lock = threading.Lock()
            release = threading.Event()
            entered = threading.Event()
            def handler():
                nonlocal active, maximum
                with lock:
                    active += 1
                    maximum = max(maximum, active)
                    if active >= 3:
                        entered.set()
                release.wait(timeout=2)
                with lock:
                    active -= 1
                return {"ok": True}
            handlers = {
                "department_audit": handler,
                "content_queue_review": handler,
                "registry_evidence_audit": handler,
                "project_status_digest": handler,
                "risk_and_blocker_audit": handler,
                "skill_registry_audit": handler,
                "department_review_plan": handler,
            }
            result_box = []
            def run():
                with patch("regi_internal_executor.HANDLERS", handlers), patch(
                    "regi_internal_executor.OUT", Path(tmp) / "out"
                ):
                    result_box.append(execute(PLAN, Path(tmp) / "journal.jsonl", "cap-test"))
            thread = threading.Thread(target=run)
            thread.start()
            self.assertTrue(entered.wait(timeout=2))
            release.set()
            thread.join(timeout=3)
            self.assertFalse(thread.is_alive())
            self.assertEqual(maximum, 3)
            self.assertEqual(result_box[0]["tasks_completed"], 7)

    def test_failure_is_recorded_and_not_retried(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = Path(tmp) / "journal.jsonl"
            with patch("regi_internal_executor.HANDLERS", {
                "department_audit": lambda: (_ for _ in ()).throw(ValueError("do not expose details"))
            }), patch("regi_internal_executor.OUT", Path(tmp) / "out"):
                with self.assertRaisesRegex(RuntimeError, "internal_execution_task_failed"):
                    execute([{"task_id": "audit", "operation": "department_audit"}],
                            journal, "run-456")
            events = [json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines()]
            self.assertEqual([event["status"] for event in events], ["started", "failed"])
            self.assertEqual(events[-1]["error_type"], "ValueError")
            self.assertNotIn("do not expose details", journal.read_text(encoding="utf-8"))

    def test_rerunning_completed_task_is_idempotent(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = Path(tmp) / "journal.jsonl"
            calls = []
            plan = [{"task_id": "audit", "operation": "department_audit"}]
            with patch("regi_internal_executor.HANDLERS", {
                "department_audit": lambda: calls.append("ran") or {"ok": True}
            }), patch("regi_internal_executor.OUT", Path(tmp) / "out"):
                first = execute(plan, journal, "same-run")
                second = execute(plan, journal, "same-run")
            self.assertEqual(first["tasks_completed"], 1)
            self.assertEqual(second["tasks_completed"], 0)
            self.assertEqual(second["tasks_skipped"], 1)
            self.assertEqual(second["events"][0]["status"], "skipped_completed")
            self.assertEqual(calls, ["ran"])
            events = [json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines()]
            self.assertEqual([event["status"] for event in events], ["started", "completed"])

    def test_interrupted_task_is_blocked_for_manual_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = Path(tmp) / "journal.jsonl"
            journal.write_text(json.dumps({
                "run_id": "interrupted-run", "task_id": "audit",
                "operation": "department_audit", "status": "started"
            }) + "\\n", encoding="utf-8")
            calls = []
            with patch("regi_internal_executor.HANDLERS", {
                "department_audit": lambda: calls.append("ran") or {"ok": True}
            }), patch("regi_internal_executor.OUT", Path(tmp) / "out"):
                with self.assertRaisesRegex(RuntimeError, "execution_task_requires_manual_review"):
                    execute([{"task_id": "audit", "operation": "department_audit"}],
                            journal, "interrupted-run")
            self.assertEqual(calls, [])

    def test_corrupt_journal_fails_closed_before_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = Path(tmp) / "journal.jsonl"
            journal.write_text("{broken\\n", encoding="utf-8")
            calls = []
            with patch("regi_internal_executor.HANDLERS", {
                "department_audit": lambda: calls.append("ran") or {"ok": True}
            }), patch("regi_internal_executor.OUT", Path(tmp) / "out"):
                with self.assertRaisesRegex(RuntimeError, "execution_journal_corrupt"):
                    execute([{"task_id": "audit", "operation": "department_audit"}],
                            journal, "corrupt-run")
            self.assertEqual(calls, [])

    def test_operation_cannot_change_for_completed_task_id(self):
        with tempfile.TemporaryDirectory() as tmp:
            journal = Path(tmp) / "journal.jsonl"
            with patch("regi_internal_executor.HANDLERS", {
                "department_audit": lambda: {"ok": True},
                "content_queue_review": lambda: {"ok": True}
            }), patch("regi_internal_executor.OUT", Path(tmp) / "out"):
                execute([{"task_id": "stable-id", "operation": "department_audit"}],
                        journal, "same-run")
                with self.assertRaisesRegex(RuntimeError, "execution_journal_operation_mismatch"):
                    execute([{"task_id": "stable-id", "operation": "content_queue_review"}],
                            journal, "same-run")


if __name__ == "__main__":
    unittest.main()
