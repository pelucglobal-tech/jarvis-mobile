from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import unittest

from regi027_quota_persistence import initialize, reserve, finish, stop

class LeaseTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.db = Path(tmp.name) / "quota.db"
        self.now = 100
        self.clock = lambda: self.now
        self.config = dict(model="fixture", allowed_models=("fixture",), cap=2,
                           expires_at=200, confirmed=True, clock=self.clock)
    def init(self, **overrides):
        return initialize(self.db, **(self.config | overrides))
    def take(self, model="fixture"):
        return reserve(self.db, model, clock=self.clock)
    def done(self, ticket, **overrides):
        return finish(self.db, ticket, **(dict(status=200, ok=True, clock=self.clock) | overrides))
    def test_bad_configuration_does_not_create_file(self):
        for bad in (dict(confirmed=1), dict(confirmed=False), dict(cap=True), dict(cap=0),
                    dict(cap=4), dict(cap=2.0), dict(expires_at="200"), dict(expires_at=100),
                    dict(expires_at=900101), dict(expires_at=1e99),
                    dict(model="other"), dict(model=" fixture"), dict(allowed_models="fixture"),
                    dict(allowed_models=("fixture",0)), dict(clock=lambda: float("nan"))):
            with self.subTest(bad=bad):
                self.assertFalse(self.init(**bad))
                self.assertFalse(self.db.exists())
    def test_missing_database_does_not_create(self):
        self.assertIsNone(self.take())
        self.assertFalse(self.done("a"*32))
        self.assertFalse(stop(self.db))
        self.assertFalse(self.db.exists())
    def test_exclusive_one_time_initialization(self):
        self.assertTrue(self.init(cap=1))
        self.assertFalse(self.init(cap=3, expires_at=300))
        t=self.take()
        self.assertIsNotNone(t)
        self.assertTrue(self.done(t))
        self.assertFalse(self.init(cap=3))
        self.assertIsNone(self.take())
    def test_atomic_persistence_and_exact_cap(self):
        self.assertTrue(self.init())
        first=self.take()
        self.assertIsNotNone(first)
        self.assertIsNone(self.take())
        self.assertTrue(self.done(first))
        second=self.take()
        self.assertIsNotNone(second)
        self.assertNotEqual(first, second)
        self.assertTrue(self.done(second))
        self.assertIsNone(self.take())
    def test_thread_race_single_ticket(self):
        self.assertTrue(self.init())
        with ThreadPoolExecutor(12) as pool:
            tickets=list(pool.map(lambda _:self.take(),range(24)))
        active=[t for t in tickets if t]
        self.assertEqual(len(active),1)
        self.assertTrue(self.done(active[0]))
        with ThreadPoolExecutor(12) as pool:
            tickets=list(pool.map(lambda _:self.take(),range(24)))
        active=[t for t in tickets if t]
        self.assertEqual(len(active),1)
        self.assertTrue(self.done(active[0]))
        self.assertIsNone(self.take())
    def test_independent_process_restart_and_cap(self):
        self.assertTrue(self.init(cap=1))
        ticket=self.take()
        self.assertIsNotNone(ticket)
        cmd=[sys.executable, "-B", "-c",
             "from regi027_quota_persistence import reserve; import sys; "
             "print(reserve(sys.argv[1],'fixture',clock=lambda:100))", str(self.db)]
        p=subprocess.run(cmd,cwd=Path(__file__).parent,capture_output=True,text=True,check=True)
        self.assertEqual(p.stdout.strip(),"None")
        self.assertTrue(self.done(ticket))
        p=subprocess.run(cmd,cwd=Path(__file__).parent,capture_output=True,text=True,check=True)
        self.assertEqual(p.stdout.strip(),"None")
    def test_independent_process_race(self):
        self.assertTrue(self.init())
        cmd=[sys.executable, "-B", "-c",
             "from regi027_quota_persistence import reserve; import sys; "
             "print(reserve(sys.argv[1],'fixture',clock=lambda:100))", str(self.db)]
        workers=[subprocess.Popen(cmd,cwd=Path(__file__).parent,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for _ in range(6)]
        results=[]
        try:
            for proc in workers:
                out,err=proc.communicate(timeout=10)
                self.assertEqual(proc.returncode,0,err)
                results.append(out.strip())
        finally:
            for proc in workers:
                if proc.poll() is None:
                    proc.kill()
                    proc.wait()
        self.assertEqual(sum(r!="None" for r in results),1)
    def test_rejected_valid_clock_updates_highwater(self):
        self.assertTrue(self.init())
        self.now=150
        self.assertIsNone(self.take("other"))
        self.now=120
        self.assertIsNone(self.take())
        self.now=150
        self.assertIsNone(self.take())
    def test_model_pinned(self):
        self.assertTrue(self.init())
        self.assertIsNone(self.take("other"))
        self.assertIsNone(self.take(" fixture"))
        self.assertIsNotNone(self.take())
    def test_stop_is_persistent(self):
        self.assertTrue(self.init())
        self.assertTrue(stop(self.db))
        self.assertTrue(stop(self.db))
        self.assertIsNone(self.take())
        self.assertFalse(self.init())
    def check_bad_finish(self, **kwargs):
        self.assertTrue(self.init())
        ticket=self.take()
        self.assertIsNotNone(ticket)
        self.assertFalse(self.done(ticket, **kwargs))
        self.assertFalse(self.done(ticket))
        self.assertIsNone(self.take())
        self.assertFalse(self.init())
    def test_403_stops(self):
        self.check_bad_finish(status=403)
    def test_429_stops(self):
        self.check_bad_finish(status=429)
    def test_string_status_stops(self):
        self.check_bad_finish(status="200")
    def test_error_stops(self):
        self.check_bad_finish(status=None, ok=False)
    def test_false_success_stops(self):
        self.check_bad_finish(ok=1)
    def test_wrong_ticket_stops(self):
        self.assertTrue(self.init())
        t=self.take()
        self.assertIsNotNone(t)
        self.assertFalse(self.done("wrong"))
        self.assertFalse(self.done(t))
        self.assertIsNone(self.take())
    def test_replay_does_not_refund(self):
        self.assertTrue(self.init(cap=1))
        t=self.take()
        self.assertIsNotNone(t)
        self.assertTrue(self.done(t))
        self.assertFalse(self.done(t))
        self.assertIsNone(self.take())
    def test_clock_rollback_stops(self):
        self.assertTrue(self.init())
        self.now=99
        self.assertIsNone(self.take())
        self.now=100
        self.assertIsNone(self.take())
    def test_malformed_clock_stops(self):
        self.assertTrue(self.init())
        self.assertIsNone(reserve(self.db,"fixture",clock=lambda:float("nan")))
        self.assertIsNone(self.take())
    def test_expiry_while_active_stops(self):
        self.assertTrue(self.init())
        t=self.take()
        self.assertIsNotNone(t)
        self.now=200
        self.assertFalse(self.done(t))
        self.now=100
        self.assertIsNone(self.take())
    def test_corrupt_file_never_overwritten(self):
        original=b"invalid sqlite"
        self.db.write_bytes(original)
        self.assertFalse(self.init())
        self.assertIsNone(self.take())
        self.assertFalse(stop(self.db))
        self.assertEqual(self.db.read_bytes(),original)
    def test_existing_empty_file_never_reinitialized(self):
        self.db.touch()
        self.assertFalse(self.init())
        self.assertIsNone(self.take())
        self.assertFalse(stop(self.db))
    def test_invalid_stored_row_denied(self):
        self.assertTrue(self.init())
        with sqlite3.connect(self.db) as con:
            con.execute("PRAGMA ignore_check_constraints=ON")
            con.execute("UPDATE lease SET used=-1")
        self.assertIsNone(self.take())
        self.assertFalse(stop(self.db))

if __name__=="__main__":
    unittest.main()
