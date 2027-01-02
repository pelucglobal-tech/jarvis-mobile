import copy
import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from regi064_queue import MAX_INPUT, MAX_TASKS, plan, read_input

HERE = Path(__file__).parent


def task(id_, **kwargs):
    result = {"id": id_, "work_key": id_.lower(), "owner": "ALPHA",
              "status": "queued", "scope": "internal", "urgency": 1, "due": None,
              "depends_on": [], "evidence": "none", "evidence_ref": None}
    result.update(kwargs)
    return result


def complete(id_, **kwargs):
    return task(id_, status="complete", evidence="verified", evidence_ref="FIXTURE-EVIDENCE",
                **kwargs)


def snapshot(*tasks, slots=None):
    return {"as_of": "2027-01-02", "owner_slots": {"ALPHA": 2, "BETA": 1} if slots is None else slots,
            "tasks": list(tasks)}


def rows(result):
    return {t["id"]: t for t in result["tasks"]}


class QueueTests(unittest.TestCase):
    def test_empty_snapshot(self):
        result = plan(snapshot())
        self.assertEqual(result["tasks"], [])
        self.assertEqual(result["proposed_order"], [])
        self.assertEqual(result["reservations_made"], 0)

    def test_verified_dependency_releases(self):
        result = plan(snapshot(complete("A"), task("B", depends_on=["A"])))
        self.assertEqual(result["proposed_order"], ["B"])
        self.assertEqual(rows(result)["A"]["classification"], "declared_complete")

    def test_prepared_is_not_completion(self):
        t = task("A", status="complete", evidence="prepared", evidence_ref="FIXTURE")
        result = plan(snapshot(t, task("B", depends_on=["A"])))
        self.assertIn("completion_evidence_not_verified", rows(result)["A"]["reasons"])
        self.assertIn("blocked_dependency:A", rows(result)["B"]["reasons"])

    def test_verified_queued_conflict(self):
        result = plan(snapshot(task("A", evidence="verified", evidence_ref="FIXTURE")))
        self.assertIn("status_evidence_conflict", rows(result)["A"]["reasons"])
        self.assertEqual(result["proposed_order"], [])

    def test_waiting_dependency(self):
        result = plan(snapshot(task("A"), task("B", depends_on=["A"])))
        self.assertEqual(result["proposed_order"], ["A"])
        self.assertEqual(rows(result)["B"]["classification"], "waiting_dependency")
        self.assertEqual(rows(result)["B"]["waiting_on"], ["A"])

    def test_complete_dep_pending_is_inconsistent(self):
        result = plan(snapshot(task("A"), complete("B", depends_on=["A"]),
                               task("C", depends_on=["B"])))
        self.assertIn("status_dependency_conflict:A", rows(result)["B"]["reasons"])
        self.assertIn("blocked_dependency:B", rows(result)["C"]["reasons"])

    def test_missing_dependency_transitive(self):
        result = plan(snapshot(task("C", depends_on=["B"]), task("B", depends_on=["A"]),
                               task("A", depends_on=["MISSING"])))
        record = rows(result)
        self.assertIn("missing_dependency:MISSING", record["A"]["reasons"])
        self.assertIn("blocked_dependency:A", record["B"]["reasons"])
        self.assertIn("blocked_dependency:B", record["C"]["reasons"])
        self.assertFalse(result["proposed_order"])

    def test_self_loop(self):
        result = plan(snapshot(task("A", depends_on=["A"])))
        self.assertEqual(result["cycles"], [["A"]])
        self.assertIn("dependency_cycle", rows(result)["A"]["reasons"])

    def test_cycle_component_and_descendant(self):
        result = plan(snapshot(task("A", depends_on=["B"]), task("B", depends_on=["C"]),
                               task("C", depends_on=["A"]), task("D", depends_on=["C"]),
                               task("E", depends_on=["D"])))
        self.assertEqual(result["cycles"], [["A", "B", "C"]])
        for member in "ABC":
            self.assertIn("dependency_cycle", rows(result)[member]["reasons"])
        self.assertIn("blocked_dependency:C", rows(result)["D"]["reasons"])
        self.assertIn("blocked_dependency:D", rows(result)["E"]["reasons"])

    def test_overlapping_cycles_scc(self):
        result = plan(snapshot(task("A", depends_on=["B"]), task("B", depends_on=["A","C"]),
                               task("C", depends_on=["B"]), task("D", depends_on=["E"]),
                               task("E", depends_on=["D"])))
        self.assertEqual(result["cycles"], [["A","B","C"], ["D","E"]])

    def test_duplicate_ids_and_ambiguous_dependency(self):
        result = plan(snapshot(task("A"), task("A", work_key="other"),
                               task("B", depends_on=["A"])))
        self.assertEqual(result["duplicate_ids"], ["A"])
        duplicates = [r for r in result["tasks"] if r["id"] == "A"]
        self.assertEqual(len(duplicates), 2)
        self.assertTrue(all("duplicate_id" in r["reasons"] for r in duplicates))
        self.assertIn("ambiguous_dependency:A", rows(result)["B"]["reasons"])

    def test_duplicate_work_key_even_completed(self):
        result = plan(snapshot(complete("A"), task("B", work_key="a"),
                               task("C", depends_on=["A"])))
        self.assertEqual(result["duplicate_work_keys"], ["a"])
        self.assertTrue(all("duplicate_work_key" in rows(result)[x]["reasons"] for x in "AB"))
        self.assertIn("blocked_dependency:A", rows(result)["C"]["reasons"])

    def test_scope_and_explicit_block(self):
        result = plan(snapshot(task("A", scope="external"),
                               task("B", scope="approval_required"),
                               task("C", status="blocked")))
        self.assertFalse(result["proposed_order"])
        self.assertIn("scope_not_internal", rows(result)["A"]["reasons"])
        self.assertIn("scope_not_internal", rows(result)["B"]["reasons"])
        self.assertIn("declared_blocked", rows(result)["C"]["reasons"])

    def test_in_progress_consumes_capacity(self):
        result = plan(snapshot(task("ACTIVE", status="in_progress"), task("A"), task("B"),
                               slots={"ALPHA": 2}))
        self.assertEqual(result["capacity"]["ALPHA"]["free_slots"], 1)
        self.assertEqual(result["proposed_order"], ["A"])
        self.assertEqual(result["deferred_capacity"], ["B"])
        self.assertEqual(rows(result)["ACTIVE"]["classification"], "declared_in_progress")

    def test_inconsistent_active_still_consumes(self):
        result = plan(snapshot(task("A", status="in_progress", depends_on=["MISSING"]),
                               task("B"), slots={"ALPHA": 1}))
        self.assertEqual(result["capacity"]["ALPHA"]["free_slots"], 0)
        self.assertEqual(rows(result)["A"]["classification"], "blocked")
        self.assertIn("no_free_slot", rows(result)["B"]["reasons"])

    def test_unknown_owner_never_gets_slot(self):
        result = plan(snapshot(task("A", owner="UNKNOWN"), slots={}))
        self.assertIn("owner_availability_unknown", rows(result)["A"]["reasons"])
        self.assertIsNone(result["capacity"]["UNKNOWN"]["free_slots"])

    def test_zero_and_over_capacity(self):
        result = plan(snapshot(task("ACTIVE", status="in_progress"),
                               task("A"), slots={"ALPHA": 0}))
        self.assertTrue(result["capacity"]["ALPHA"]["over_capacity"])
        self.assertFalse(result["proposed_order"])

    def test_rank_urgency_date_evidence_and_slots(self):
        data = snapshot(task("LOW", urgency=0, due="2026-01-01"),
                        task("OVER", urgency=3, due="2026-12-31"),
                        task("TODAY", urgency=3, due="2027-01-02"),
                        task("EVIDENCE", urgency=3, due="2027-01-02", evidence="prepared",
                             evidence_ref="FIXTURE"),
                        task("FUTURE", urgency=3, due="2027-01-03"),
                        task("NODATE", urgency=3),
                        task("BETTER", urgency=3, due="2027-01-02", owner="BETA",
                             evidence="prepared", evidence_ref="FIXTURE"),
                        slots={"ALPHA": 8, "BETA": 9})
        self.assertEqual(plan(data)["proposed_order"],
                         ["OVER","BETTER","EVIDENCE","TODAY","FUTURE","NODATE","LOW"])

    def test_deterministic_with_reordered_tasks_and_dependencies(self):
        data = snapshot(complete("A"), complete("B"), task("C", depends_on=["A","B"]),
                        task("D"), task("E", owner="BETA"))
        clone = copy.deepcopy(data)
        random.Random(42).shuffle(clone["tasks"])
        for t in clone["tasks"]:
            t["depends_on"].reverse()
        self.assertEqual(plan(data), plan(clone))
        self.assertEqual(data["tasks"][2]["depends_on"], ["A","B"])

    def test_input_not_modified_and_no_execution(self):
        data = snapshot(task("A"))
        clone = copy.deepcopy(data)
        result = plan(data)
        self.assertEqual(data, clone)
        self.assertEqual(result["actions_executed"], 0)
        self.assertEqual(result["reservations_made"], 0)
        self.assertFalse(result["evidence_authenticated"])

    def test_bad_date(self):
        for value in ["2027-02-29", "20270102", "2027-1-02", True]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                plan(snapshot(task("A", due=value)))

    def test_bad_urgency(self):
        for value in [True, -1, 4, "1", 1.0]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                plan(snapshot(task("A", urgency=value)))

    def test_invalid_capacity(self):
        for value in [-1, True, 101, 2.5]:
            with self.subTest(value=value), self.assertRaises(ValueError):
                plan(snapshot(task("A"), slots={"ALPHA": value}))

    def test_extra_field_and_bad_id(self):
        for t in [task("A", unexpected="no"), task("../PRIVATE"), task("A", work_key="../key")]:
            with self.subTest(task=t), self.assertRaises(ValueError):
                plan(snapshot(t))

    def test_invalid_dependency_shapes(self):
        for deps in ["A", ["A","A"], [None], ["../A"]]:
            with self.subTest(deps=deps), self.assertRaises(ValueError):
                plan(snapshot(task("B", depends_on=deps)))

    def test_evidence_ref_validation(self):
        for t in [task("A", evidence_ref="orphan"), task("A", evidence="prepared"),
                  task("A", evidence="prepared", evidence_ref="https://invalid/path")]:
            with self.subTest(task=t), self.assertRaises(ValueError):
                plan(snapshot(t))

    def test_task_limit(self):
        with self.assertRaises(ValueError):
            plan(snapshot(*[task("T" + str(i)) for i in range(MAX_TASKS + 1)]))

    def test_json_duplicate_keys_and_invalid_values(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"test.json"
            for value in [b'{"as_of":"2027-01-02","as_of":"2027-01-03"}',
                          b'{"a":NaN}', b'{"a":Infinity}', b'\xff', b'{']:
                p.write_bytes(value)
                with self.subTest(value=value), self.assertRaises(ValueError):
                    read_input(p)

    def test_input_byte_limit(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"test.json"
            p.write_bytes(b' ' * (MAX_INPUT+1))
            with self.assertRaises(ValueError):
                read_input(p)

    def test_cli_valid_and_invalid(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td)/"test.json"
            p.write_text(json.dumps(snapshot(task("A"))), encoding="utf-8")
            cmd = [sys.executable, str(HERE/"regi064_queue.py"), str(p)]
            good = subprocess.run(cmd, capture_output=True, check=True, text=True)
            self.assertEqual(json.loads(good.stdout)["proposed_order"], ["A"])
            p.write_bytes(b'{"broken": true}')
            bad = subprocess.run(cmd, capture_output=True, text=True)
            self.assertEqual(bad.returncode, 2)
            self.assertEqual(bad.stdout, "")

    def test_public_fixture(self):
        result = plan(read_input(HERE/"regi064_fixture.json"))
        self.assertEqual(result["proposed_order"], ["LEARN", "DOC"])
        self.assertEqual(result["deferred_capacity"], ["TRAIN"])
        self.assertEqual(result["cycles"], [["LOOP_A", "LOOP_B"]])
        self.assertEqual(result["duplicate_work_keys"], ["same-work"])
        self.assertEqual(result["duplicate_ids"], ["AMBIG"])
        self.assertEqual(result["counts"], {"blocked":9, "declared_complete":1,
                                           "declared_in_progress":1, "eligible":3,
                                           "unavailable":1, "waiting_dependency":1})


if __name__ == "__main__":
    unittest.main()
