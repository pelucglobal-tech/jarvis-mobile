import copy
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from regi071_checkpoint import FIXTURES, MAX_ATTEMPTS, MAX_JOBS, Queue, QueueError, digest, init_database

SCRIPT = Path(__file__).with_name("regi071_checkpoint.py").resolve()


class RecoveryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.db = Path(self.temp.name) / "checkpoint.sqlite"
        init_database(self.db)
        self.job = copy.deepcopy(FIXTURES[0])

    def fixture(self):
        with Queue(self.db) as q:
            q.enqueue(self.job)

    def cli(self, *args, expected=0):
        proc = subprocess.run([sys.executable, "-B", str(SCRIPT), str(self.db), *args],
                              capture_output=True, text=True, timeout=5)
        self.assertEqual(proc.returncode, expected, proc.stderr)
        return json.loads(proc.stdout) if expected == 0 else None

    def report(self):
        with Queue(self.db) as q:
            return q.report()

    def states(self):
        return {r["id"]: r["state"] for r in self.report()["jobs"]}

    def test_refuse_existing_file_and_preserve_bytes(self):
        initial = self.db.read_bytes()
        with self.assertRaises(QueueError):
            init_database(self.db)
        self.assertEqual(initial, self.db.read_bytes())

    def test_empty_init_reports_no_execution(self):
        self.assertEqual(self.report()["real_jobs_executed"], 0)
        self.assertEqual(self.report()["external_actions"], 0)
        self.assertFalse(self.report()["jobs"])

    def test_duplicate_enqueue_no_event(self):
        with Queue(self.db) as q:
            self.assertTrue(q.enqueue(self.job))
            self.assertFalse(q.enqueue(self.job))
            self.assertEqual(len(q.report()["events"]), 1)

    def test_duplicate_id_other_input_rejected(self):
        self.fixture()
        with Queue(self.db) as q:
            with self.assertRaises(QueueError):
                q.enqueue(dict(self.job, values=[99]))
            self.assertEqual(len(q.report()["jobs"]), 1)

    def test_invalid_fixtures(self):
        invalid = [dict(self.job, op="execute"), dict(self.job, id="../real"),
                   dict(self.job, id="ACTUAL"), dict(self.job, values=[True]),
                   dict(self.job, values=[100001]), dict(self.job, values=[]),
                   dict(self.job, values=[1]*65), dict(self.job, command="no")]
        with Queue(self.db) as q:
            for job in invalid:
                with self.subTest(job=job):
                    with self.assertRaises(QueueError):
                        q.enqueue(job)
            self.assertFalse(q.report()["jobs"])

    def test_bound_job_count(self):
        with Queue(self.db) as q:
            for i in range(MAX_JOBS):
                q.enqueue(dict(self.job, id=f"DEMO-{i}"))
            with self.assertRaises(QueueError):
                q.enqueue(self.job)
            self.assertEqual(len(q.report()["jobs"]), MAX_JOBS)

    def test_claim_checkpoint_persistent(self):
        self.fixture()
        with Queue(self.db) as q:
            claim = q.claim()
            self.assertEqual(claim["attempt"], 1)
        self.assertEqual(self.states()[self.job["id"]], "running")
        with Queue(self.db) as q:
            self.assertIsNone(q.claim())

    def test_result_atomic_and_idempotent(self):
        self.fixture()
        with Queue(self.db) as q:
            claim = q.claim()
            self.assertTrue(q.finish(claim))
            self.assertFalse(q.finish(claim))
            r = q.report()
            self.assertEqual(r["synthetic_results"][0]["payload"]["value"], 12)
            self.assertEqual(r["synthetic_results"][0]["sha256"], digest({"op":"sum","value":12}))
            self.assertEqual([x["event"] for x in r["events"]], ["queued","claimed","committed"])
        self.assertEqual(self.states()[self.job["id"]], "complete")

    def test_actual_crash_after_claim_then_resume(self):
        self.fixture()
        self.cli("run-one", "--fault", "after_claim", expected=70)
        self.assertEqual(self.states()[self.job["id"]], "running")
        self.assertFalse(self.report()["synthetic_results"])
        self.cli("recover", "--confirm-worker-stopped")
        self.cli("run-one")
        self.assertEqual(self.report()["jobs"][0]["attempts"], 2)
        self.assertEqual(len(self.report()["synthetic_results"]), 1)

    def test_actual_crash_before_commit_rolls_back(self):
        self.fixture()
        self.cli("run-one", "--fault", "before_commit", expected=71)
        r = self.report()
        self.assertEqual(r["jobs"][0]["state"], "running")
        self.assertFalse(r["synthetic_results"])
        self.assertNotIn("committed", [x["event"] for x in r["events"]])
        self.cli("recover", "--confirm-worker-stopped")
        self.cli("run-one")
        self.assertEqual(len(self.report()["synthetic_results"]), 1)

    def test_actual_crash_after_commit_does_not_repeat(self):
        self.fixture()
        self.cli("run-one", "--fault", "after_commit", expected=72)
        first = self.report()
        self.assertEqual(first["jobs"][0]["state"], "complete")
        self.cli("recover", "--confirm-worker-stopped")
        self.cli("run-one")
        self.assertEqual(first, self.report())

    def test_recover_requires_explicit_confirmation(self):
        self.fixture()
        with Queue(self.db) as q:
            q.claim()
            with self.assertRaises(QueueError):
                q.recover()
            self.assertEqual(q.report()["jobs"][0]["state"], "running")
        self.cli("recover", expected=2)

    def test_recovered_claim_fenced(self):
        self.fixture()
        with Queue(self.db) as q:
            old = q.claim()
            self.assertEqual(q.recover(worker_stopped=True), 1)
            new = q.claim()
            self.assertEqual(new["attempt"], 2)
            with self.assertRaises(QueueError):
                q.finish(old)
            self.assertTrue(q.finish(new))

    def test_fenced_between_connections(self):
        self.fixture()
        with Queue(self.db) as worker, Queue(self.db) as admin:
            claim = worker.claim()
            self.assertIsNone(admin.claim())
            admin.cancel(self.job["id"])
            with self.assertRaises(QueueError):
                worker.finish(claim)
        self.assertFalse(self.report()["synthetic_results"])

    def test_explicit_failure_retry(self):
        self.fixture()
        self.cli("run-one", "--fault", "failure")
        self.assertEqual(self.states()[self.job["id"]], "failed")
        self.cli("run-one")
        self.assertEqual(self.states()[self.job["id"]], "failed")
        self.cli("retry", self.job["id"])
        self.cli("run-one")
        self.assertEqual(self.report()["jobs"][0]["attempts"], 2)
        self.assertEqual(self.states()[self.job["id"]], "complete")

    def test_failure_max_attempts(self):
        self.fixture()
        with Queue(self.db) as q:
            for i in range(MAX_ATTEMPTS):
                c = q.claim()
                q.fail(c)
                if i < MAX_ATTEMPTS - 1:
                    q.retry(self.job["id"])
            with self.assertRaises(QueueError):
                q.retry(self.job["id"])
            self.assertIsNone(q.claim())
            self.assertEqual(q.report()["jobs"][0]["attempts"], MAX_ATTEMPTS)

    def test_interruption_exhausts_attempts(self):
        self.fixture()
        with Queue(self.db) as q:
            for _ in range(MAX_ATTEMPTS):
                self.assertIsNotNone(q.claim())
                self.assertEqual(q.recover(worker_stopped=True), 1)
            self.assertEqual(q.report()["jobs"][0]["state"], "failed")
            self.assertIsNone(q.claim())
            self.assertEqual(q.report()["events"][-1]["event"], "exhausted")

    def test_cancel_pending_idempotent(self):
        self.fixture()
        with Queue(self.db) as q:
            self.assertTrue(q.cancel(self.job["id"]))
            self.assertFalse(q.cancel(self.job["id"]))
            self.assertIsNone(q.claim())
            self.assertEqual(len(q.report()["events"]), 2)

    def test_cancel_running_then_recover(self):
        self.fixture()
        with Queue(self.db) as q:
            claim = q.claim()
            self.assertTrue(q.cancel(self.job["id"]))
            self.assertEqual(q.recover(worker_stopped=True), 0)
            with self.assertRaises(QueueError):
                q.finish(claim)
            self.assertFalse(q.report()["synthetic_results"])

    def test_completed_not_cancelled(self):
        self.fixture()
        with Queue(self.db) as q:
            q.finish(q.claim())
            with self.assertRaises(QueueError):
                q.cancel(self.job["id"])
            self.assertEqual(len(q.report()["synthetic_results"]), 1)

    def test_modified_claim_rejected(self):
        self.fixture()
        with Queue(self.db) as q:
            claim = q.claim()
            altered = copy.deepcopy(claim)
            altered["job"]["values"] = [999]
            with self.assertRaises(QueueError):
                q.finish(altered)
            q.finish(claim)

    def test_report_detects_result_tamper(self):
        self.fixture()
        with Queue(self.db) as q:
            q.finish(q.claim())
        with sqlite3.connect(self.db) as con:
            con.execute("UPDATE results SET sha256='fake'")
        with Queue(self.db) as q:
            with self.assertRaises(QueueError):
                q.report()

    def test_unknown_checkpoint(self):
        wrong = self.db.with_name("wrong.sqlite")
        with sqlite3.connect(wrong) as con:
            con.execute("CREATE TABLE unrelated(a)")
        with self.assertRaises(QueueError):
            Queue(wrong)

    def test_symlink_checkpoint_rejected(self):
        path = self.db.with_name("link.sqlite")
        path.symlink_to(self.db)
        with self.assertRaises(QueueError):
            Queue(path)

    def test_cli_seed_refused_duplicate_and_reopen(self):
        self.db = self.db.with_name("seeded.sqlite")
        r = self.cli("init")
        self.assertEqual(len(r["jobs"]), 3)
        self.cli("init", expected=2)
        self.assertEqual(r, self.cli("status"))

    def test_demo_matches_committed_fixture(self):
        from regi071_demo import reproduce
        evidence = SCRIPT.parents[1] / "governance" / "REGI_071_DEMO.json"
        expected = json.loads(evidence.read_text(encoding="utf-8"))
        self.assertEqual(reproduce(), expected)

    def test_fixture_order_deterministic(self):
        with Queue(self.db) as q:
            for job in FIXTURES:
                q.enqueue(job)
            order = []
            while c := q.claim():
                order.append(c["job"]["id"])
                q.finish(c)
            self.assertEqual(order, sorted(j["id"] for j in FIXTURES))
            self.assertEqual(len(q.report()["synthetic_results"]), 3)

if __name__ == "__main__":
    unittest.main()
