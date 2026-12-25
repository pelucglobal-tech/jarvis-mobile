"""Build a fail-closed autonomy readiness report from the reviewed evidence ledger."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from regi_autonomy_readiness import audit


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_LEDGER = ROOT / "agents" / "REGI_AUTONOMY_EVIDENCE_LEDGER.json"
DEFAULT_OUTPUT = ROOT / "output" / "regi-autonomy-readiness.json"


def build_report(ledger: dict) -> dict:
    gates = ledger.get("gates")
    if not isinstance(gates, dict):
        raise ValueError("autonomy_evidence_ledger_gates_invalid")
    evidence = {"schema_version": ledger.get("schema_version"), "gates": gates}
    report = audit(evidence)
    reasons = {
        name: item.get("reason", "")
        for name, item in gates.items()
        if isinstance(item, dict)
    }
    report["generated_at_utc"] = ledger.get("generated_at_utc")
    report["evidence_policy"] = ledger.get("evidence_policy", "")
    report["gate_reasons"] = reasons
    report["evidence_refs_are_not_independently_verified"] = True
    return report


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--ledger", type=Path, default=DEFAULT_LEDGER)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    ledger = json.loads(args.ledger.read_text(encoding="utf-8"))
    report = build_report(ledger)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(json.dumps({
        "readiness_status": report["readiness_status"],
        "gates_total": report["gates_total"],
        "gates_evidence_recorded": report["gates_evidence_recorded"],
        "gates_blocked": report["gates_blocked"],
        "autonomy_enabled": report["autonomy_enabled"],
        "agents_activated": report["agents_activated"],
        "output": str(args.output),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
