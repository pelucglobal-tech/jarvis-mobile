"""Supervised, disposable SQLite recovery rehearsal; no live queue access."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
ORIGINALS = {
    "governance/REGI_071_DEMO.json": "e567950a57d0e0ed720f90f2a273d9a108fca9f77851b5fd4141551093051104",
    "governance/REGI_071_RECUPERACION_COLA_OFFLINE.md": "df797df722a8d8d69d386e16baa273e086b0464d5a91d78ec3d2f1f9531b19b7",
    "scripts/regi071_checkpoint.py": "88c8ad0fd4b9c3c3d162816398bdb8fc63589f34247809b86b53d7e539b9aef6",
    "scripts/regi071_demo.py": "dcda48348c3a6de35dbf515fd8686bac764d461093b27ed389ee299b8a15cd2b",
    "scripts/test_regi071_checkpoint.py": "795d3c3589ca37582733d3440a69224a7e2920fa8e5fb3f62ede1e9a10ac90fa",
}
FIXTURES = {"DEMO-SUM": ("sum", [2, 4, 6]), "DEMO-DIGEST": ("digest", [1, 0, 7]),
            "DEMO-CANCEL": ("sum", [8, 9])}
MAX_ATTEMPTS = 3
COMMANDS = {
    ("init",), ("status",), ("run-one",), ("cancel", "DEMO-CANCEL"),
    ("retry", "DEMO-SUM"), ("retry", "DEMO-DIGEST"), ("retry", "DEMO-CANCEL"), ("recover",),
    ("recover", "--confirm-worker-stopped"), ("run-one", "--fault", "after_claim"),
    ("run-one", "--fault", "before_commit"), ("run-one", "--fault", "after_commit"),
    ("run-one", "--fault", "failure"),
}
CHILD = r"""
import os, runpy, sys
from pathlib import Path
script, db = map(Path, sys.argv[1:3])
safe_db = {str(db), db.as_uri() + '?mode=rw'}
safe_write = {str(db), str(db) + '-journal'}
def audit(event, args):
    if event.startswith('socket.') or event in {
        'subprocess.Popen', 'os.system', 'os.exec', 'os.posix_spawn',
        'os.fork', 'os.forkpty', 'sqlite3.load_extension', 'sqlite3.enable_load_extension'
    }:
        raise RuntimeError('REGI-090 blocked network/process/extension access')
    if event == 'sqlite3.connect' and str(args[0]) not in safe_db:
        raise RuntimeError('REGI-090 blocked foreign database')
    if event == 'open':
        path, mode, flags = args
        if isinstance(flags, int) and flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
            if str(path) not in safe_write:
                raise RuntimeError('REGI-090 blocked file writes outside disposable checkpoint')
sys.addaudithook(audit)
sys.argv = [str(script), str(db), *sys.argv[3:]]
runpy.run_path(str(script), run_name='__main__')
"""


def require(ok, code):
    if not ok:
        raise ValueError(code)


def canonical(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def verify_originals(root=ROOT):
    for name, sha in ORIGINALS.items():
        path = root / name
        require(path.resolve() == path.absolute() and path.is_file() and path.stat().st_size <= 256_000,
                "unsafe_original_path")
        require(digest(path.read_bytes()) == sha, "original_hash_mismatch")
    return len(ORIGINALS)


def verify_report(report):
    """Independently reconstruct the fixed three-fixture event state machine."""
    require(type(report) is dict and set(report) == {
        "classification", "external_actions", "real_jobs_executed", "approval",
        "max_attempts", "jobs", "synthetic_results", "events"}, "report_fields")
    require(report["classification"] == "OFFLINE_SYNTHETIC_QUEUE_NOT_REAL_EXECUTION"
            and report["approval"] == "NO_EVALUADA"
            and type(report["max_attempts"]) is int and report["max_attempts"] == MAX_ATTEMPTS
            and all(type(report[k]) is int and report[k] == 0
                    for k in ("external_actions", "real_jobs_executed")), "report_scope")
    require(type(report["events"]) is list and 3 <= len(report["events"]) <= 64,
            "event_count")
    states = {}
    for seq, row in enumerate(report["events"], 1):
        require(type(row) is dict and set(row) == {"seq", "job_id", "attempt", "event"}
                and type(row["seq"]) is int and row["seq"] == seq
                and type(row["attempt"]) is int and 0 <= row["attempt"] <= MAX_ATTEMPTS
                and row["job_id"] in FIXTURES, "event_shape")
        job, action, attempt = row["job_id"], row["event"], row["attempt"]
        if action == "queued":
            require(job not in states and attempt == 0, "queued_transition")
            states[job] = ("pending", 0)
            continue
        require(job in states, "unknown_queued_job")
        state, old_attempt = states[job]
        if action == "claimed":
            require(state == "pending" and attempt == old_attempt + 1, "claim_transition")
            states[job] = ("running", attempt)
            continue
        require(attempt == old_attempt, "stale_event_attempt")
        if action == "recover" or action == "recovered":
            require(action == "recovered" and state == "running" and attempt < MAX_ATTEMPTS,
                    "recovery_transition")
            states[job] = ("pending", attempt)
        elif action == "exhausted":
            require(state == "running" and attempt == MAX_ATTEMPTS, "exhaustion_transition")
            states[job] = ("failed", attempt)
        elif action == "committed":
            require(state == "running", "commit_transition")
            states[job] = ("complete", attempt)
        elif action == "failed_fixture":
            require(state == "running", "failure_transition")
            states[job] = ("failed", attempt)
        elif action == "retry_requested":
            require(state == "failed" and attempt < MAX_ATTEMPTS, "retry_transition")
            states[job] = ("pending", attempt)
        elif action == "cancelled":
            require(state not in ("complete", "cancelled"), "cancel_transition")
            states[job] = ("cancelled", attempt)
        else:
            raise ValueError("unexpected_event")
    require(set(states) == set(FIXTURES), "fixture_set")
    jobs = [{"id": job, "state": state, "attempts": attempt}
            for job, (state, attempt) in sorted(states.items())]
    require(canonical(jobs) == canonical(report["jobs"]), "job_state_mismatch")
    results = []
    for job, (state, attempt) in sorted(states.items()):
        if state != "complete":
            continue
        operation, values = FIXTURES[job]
        payload = {"op": operation, "value": sum(values) if operation == "sum" else digest(canonical(values))}
        results.append({"job_id": job, "attempt": attempt, "payload": payload, "sha256": digest(canonical(payload))})
    require(canonical(results) == canonical(report["synthetic_results"]), "result_mismatch")
    return report


class _Lab:
    """A fixed child-command supervisor owning an exclusive temporary directory."""
    def __init__(self):
        verify_originals()
        self._temp = tempfile.TemporaryDirectory(prefix="regi090-")
        self.directory = Path(self._temp.name)
        self.db = self.directory / "checkpoint.sqlite"
        self.exits = []

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self._temp.cleanup()

    def check_files(self):
        require(self.directory.resolve() == self.directory and self.directory.is_dir(), "unsafe_lab_path")
        for path in self.directory.iterdir():
            require(path.name in {"checkpoint.sqlite", "checkpoint.sqlite-journal"}, "unexpected_lab_file")
            mode = path.lstat()
            require(stat.S_ISREG(mode.st_mode) and mode.st_nlink == 1 and mode.st_size <= 1_000_000,
                    "unsafe_lab_file")

    def action(self, *args, expected=0):
        require(tuple(args) in COMMANDS, "unsupported_lab_command")
        self.check_files()
        if args == ("init",):
            require(not self.db.exists(), "lab_already_initialized")
        else:
            require(self.db.is_file(), "lab_not_initialized")
        # No asynchronous worker; subprocess.run reaps child on every exit.
        process = subprocess.run(
            [sys.executable, "-I", "-B", "-S", "-X", "utf8", "-c", CHILD,
             str(ROOT / "scripts/regi071_checkpoint.py"), str(self.db), *args],
            cwd=self.directory, env={"LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"},
            capture_output=True, text=True, timeout=5, check=False,
        )
        self.exits.append(process.returncode)
        require(process.returncode == expected, "unexpected_child_exit")
        self.check_files()
        if expected != 0:
            return {"exit_code": process.returncode}
        require(len(process.stdout) <= 64_000, "oversized_child_result")
        return verify_report(json.loads(process.stdout))


def reproduce():
    originals = verify_originals()
    with _Lab() as lab:
        lab.action("init")
        lab.action("cancel", "DEMO-CANCEL")
        stages = {}
        stages["crash_before_commit"] = lab.action("run-one", "--fault", "before_commit", expected=71)
        stages["checkpoint_before_commit"] = lab.action("status")
        lab.action("recover", "--confirm-worker-stopped")
        stages["crash_after_commit"] = lab.action("run-one", "--fault", "after_commit", expected=72)
        stages["checkpoint_after_commit"] = lab.action("status")
        lab.action("recover", "--confirm-worker-stopped")
        stages["failure"] = lab.action("run-one", "--fault", "failure")
        lab.action("retry", "DEMO-SUM")
        final = lab.action("run-one")
        require(lab.action("run-one") == final, "completed_checkpoint_changed")
        stages.update(final=final, replay_identical=True, final_report_sha256=digest(canonical(final)))
        generated = (json.dumps(stages, ensure_ascii=True, indent=2, sort_keys=True) + "\n").encode()
        require(generated == (ROOT / "governance/REGI_071_DEMO.json").read_bytes(), "demo_replay_mismatch")
    with _Lab() as lab:
        lab.action("init")
        for _ in range(MAX_ATTEMPTS):
            lab.action("run-one", "--fault", "after_claim", expected=70)
            lab.action("recover", expected=2)  # No implicit confirmation.
            state = lab.action("recover", "--confirm-worker-stopped")
        lab.action("retry", "DEMO-CANCEL", expected=2)
        # Alphabetical first fixture DEMO-CANCEL consumed exactly three attempts.
        exhausted = next(row for row in state["jobs"] if row["id"] == "DEMO-CANCEL")
        require(exhausted == {"id": "DEMO-CANCEL", "state": "failed", "attempts": 3}
                and not state["synthetic_results"], "exhaustion_result")
        require(lab.action("status") == state, "exhaustion_replay_changed")
        exits = list(lab.exits)
    require(verify_originals() == originals, "originals_changed")
    return {"classification": "SUPERVISED_OFFLINE_DEMO_NOT_REAL_EXECUTION",
            "original_files_verified": originals, "demo_sha256": digest(generated),
            "final_report_sha256": stages["final_report_sha256"], "replay_identical": True,
            "exit_before_commit": 71, "exit_after_commit": 72,
            "after_claim_interruptions": exits.count(70), "unconfirmed_recovery_denied": 3, "exhausted_retry_denied": True,
            "exhausted_fixture": exhausted, "synthetic_results": 2, "committed_events": 2,
            "real_jobs_executed": 0, "external_actions": 0, "approval": "NO_EVALUADA",
            "production_recovery_verified": False, "distributed_recovery_verified": False}


if __name__ == "__main__":
    if len(sys.argv) != 1:
        print("Only the fixed disposable demonstration is accepted.", file=sys.stderr)
        raise SystemExit(2)
    try:
        print(json.dumps(reproduce(), indent=2, sort_keys=True))
    except (ValueError, OSError, subprocess.SubprocessError, KeyError, TypeError):
        print("REGI-090: inconsistency in disposable rehearsal; no real queue used.", file=sys.stderr)
        raise SystemExit(2)
