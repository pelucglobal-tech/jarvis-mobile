import copy
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

from regi090_supervisor import ROOT, ORIGINALS, CHILD, _Lab, reproduce, verify_report, verify_originals


class SupervisorTests(unittest.TestCase):
    def source_report(self):
        return json.loads((ROOT / "governance/REGI_071_DEMO.json").read_bytes())["final"]

    def test_exact_demo_and_exhaustion(self):
        result = reproduce()
        self.assertEqual(result["demo_sha256"], ORIGINALS["governance/REGI_071_DEMO.json"])
        self.assertTrue(result["replay_identical"])
        self.assertEqual(result["after_claim_interruptions"], 3)
        self.assertEqual(result["unconfirmed_recovery_denied"], 3)
        self.assertTrue(result["exhausted_retry_denied"])
        self.assertEqual(result["real_jobs_executed"], 0)

    def test_semantically_impossible_events_rejected(self):
        for mutate in [
            lambda r: r["events"][5].update(event="committed"),  # no valid later retry
            lambda r: r["events"][6].update(attempt=1),
            lambda r: r["events"][1].update(job_id="REAL-TASK"),
            lambda r: r["events"][0].update(seq=True),
            lambda r: r["events"].append(copy.deepcopy(r["events"][-1])),
        ]:
            report = self.source_report()
            mutate(report)
            with self.assertRaises(ValueError):
                verify_report(report)

    def test_tampered_result_and_zero_boolean_rejected(self):
        report = self.source_report()
        report["synthetic_results"][1]["payload"]["value"] = 13
        with self.assertRaises(ValueError): verify_report(report)
        report = self.source_report()
        report["real_jobs_executed"] = False
        with self.assertRaises(ValueError): verify_report(report)

    def test_original_hash_tamper(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            for name in ORIGINALS:
                dst = root/name; dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT/name, dst)
            self.assertEqual(verify_originals(root), 5)
            (root/"scripts/regi071_checkpoint.py").write_text("# tampered")
            with self.assertRaises(ValueError): verify_originals(root)

    def test_lab_rejects_non_demo_command_and_foreign_symlink(self):
        with tempfile.TemporaryDirectory() as work, _Lab() as lab:
            target = Path(work)/"foreign.sqlite"; target.write_bytes(b"untouchable")
            with self.assertRaises(ValueError): lab.action("cancel", "REAL")
            lab.db.symlink_to(target)
            with self.assertRaises(ValueError): lab.action("init")
            self.assertEqual(target.read_bytes(), b"untouchable")

    def test_audit_blocks_foreign_database_network_process_and_write(self):
        with tempfile.TemporaryDirectory() as work:
            path = Path(work)
            probe = path/"probe.py"
            probe.write_text("""import json, socket, sqlite3, subprocess, sys
from pathlib import Path
root = Path(__file__).parent
checks = []
for action in (
    lambda: sqlite3.connect(root / 'foreign.sqlite'),
    lambda: socket.socket(),
    lambda: subprocess.Popen([sys.executable, '-c', 'raise SystemExit(99)']),
    lambda: (root / 'foreign.txt').write_text('must not exist'),
):
    try:
        action()
    except RuntimeError as err:
        checks.append(str(err).startswith('REGI-090 blocked'))
    else:
        checks.append(False)
print(json.dumps(checks))
""")
            proc = subprocess.run([sys.executable, "-I", "-B", "-S", "-X", "utf8", "-c",
                                   CHILD, str(probe), str(path/"checkpoint.sqlite")],
                                  cwd=path, env={"LANG":"C.UTF-8", "LC_ALL":"C.UTF-8"},
                                  capture_output=True, text=True, timeout=5)
            self.assertEqual(proc.returncode, 0)
            self.assertEqual(json.loads(proc.stdout), [True]*4)
            self.assertFalse((path/"foreign.sqlite").exists())
            self.assertFalse((path/"foreign.txt").exists())


if __name__ == "__main__":
    unittest.main()
