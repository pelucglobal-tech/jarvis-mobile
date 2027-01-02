"""Reproduce local interruption/recovery with actual child-process termination."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile

SCRIPT = Path(__file__).with_name("regi071_checkpoint.py").resolve()


def reproduce():
    with tempfile.TemporaryDirectory(prefix="regi071-") as tmp:
        db = Path(tmp) / "checkpoint.sqlite"
        def action(*args, expected=0):
            p = subprocess.run([sys.executable, "-B", str(SCRIPT), str(db), *args],
                               capture_output=True, text=True, timeout=5)
            if p.returncode != expected:
                raise RuntimeError(f"Unexpected {p.returncode}; expected {expected}")
            return json.loads(p.stdout) if expected == 0 else {"exit_code": p.returncode}
        stages = {}
        action("init")
        action("cancel", "DEMO-CANCEL")
        stages["crash_before_commit"] = action("run-one", "--fault", "before_commit", expected=71)
        stages["checkpoint_before_commit"] = action("status")
        action("recover", "--confirm-worker-stopped")
        stages["crash_after_commit"] = action("run-one", "--fault", "after_commit", expected=72)
        stages["checkpoint_after_commit"] = action("status")
        action("recover", "--confirm-worker-stopped")
        stages["failure"] = action("run-one", "--fault", "failure")
        action("retry", "DEMO-SUM")
        final = action("run-one")
        replay = action("run-one")
        if replay != final:
            raise RuntimeError("Completed checkpoint changed on replay")
        stages["final"] = final
        stages["replay_identical"] = True
        stages["final_report_sha256"] = hashlib.sha256(
            json.dumps(final, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()
        return stages


if __name__ == "__main__":
    print(json.dumps(reproduce(), ensure_ascii=True, indent=2, sort_keys=True))
