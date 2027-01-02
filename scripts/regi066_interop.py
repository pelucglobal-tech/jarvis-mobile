#!/usr/bin/env python3
"""Offline integration rehearsal of exact REGI-061..065 snapshots (no merge)."""
from __future__ import annotations

import argparse
import copy
from datetime import date
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile

BASE = "42ce78e35ce8ba4776a0dbf3c83ceb350917b003"
SOURCE_COMMITS = {
    "061": "dd2d5d9846c2231f811fa3dc374e00b3dfd2ebde",
    "062": "d28111712594d91e1b8b5613416a9e02d4bf9b98",
    "063": "8b015d7969c8c8679b1243f0cad45ce6dd167703",
    "064": "0057656c0aa3375dec846996d29844a72f1cfd94",
    "065": "9a33e9aca135a8f8b9edb3c14295f185184956ef",
}
# Exact bytes read from GitHub by SHA. Source 026/033 dependencies from BASE.
# Each value = (Git blob SHA-1, local content SHA-256).
SNAPSHOTS = {
    "061": {
        "regi026_knowledge_queue.py": ("ad1684fea49b9084d244f36eab28b435db72bae1", "f7621421c10428883ba6c490734cee6cdbffe10dbe22a2521c1cff420f69cf6c"),
        "regi026_knowledge_sources.py": ("c017b21e86e5b247b9c0e272f44dc7648fda4597", "9b4715d6c210496729af258784f32ade93e827db19dc4ca7e9d53f1ac2b8eb68"),
        "regi033_review_cards.py": ("a834991717d5ac9855974af167ece34898683d6f", "f1796ea7466584e8633cfee22e46c0c8ca6435f35908b7c5881c1ae3f048a33c"),
        "regi061_knowledge_search.py": ("0fd8f7a9c038d14936802635b9998ddc1299da54", "0129f94d17892f81fc4a0e62b4b9cfe0eb07c6415c905949b56c7bd7c747e0ec"),
    },
    "062": {"regi062_inventory.py": ("9982c51b28e4c3f31db66eade9f6cb22fa2567bb", "4c1cb7f60a2fac4a8769827ee873cbc657e34b73f66703cad8e56cc3afd8ecd6")},
    "063": {"regi063_capacity.py": ("ac1df5b91bd485b89eba60a4c9183508450c3855", "d65c5836ea243af743d2056b737bb7145b1f4b331a2826814ca134b7817fc86c")},
    "064": {
        "regi064_fixture.json": ("565d661eb194b63215dcd48db175d44bf1b94a67", "51d6657f681e5ade297cc7ebbf7f53ba24cc4fd327e42de27c7530ecd6e9ba04"),
        "regi064_queue.py": ("366617b44cedbd365600f34bb56a2c414f71654c", "7b39711c8d409403977cf6a7401215e80b856909c234da528b11b19d6c18a392"),
    },
    "065": {"regi065_experiments.py": ("acd1f54a9c759fa31379e6c2668c71a6bf6b5cdb", "92e974f13b10e712c781ad18fd1f313b0c48627438f9348a050bbf193d7732ce")},
}
MAX_SNAPSHOT_BYTES = 64_000
FIXTURE_ESTIMATES = {
    "LEARN": {"units": 2, "minutes_per_unit": 12, "estimated_eur_cents": 0},
    "DOC": {"units": 1, "minutes_per_unit": 7, "estimated_eur_cents": 0},
}
# Minimal, no ambient environment credentials. Extra defensive audit hook; not
# an OS sandbox, but denies Python socket and process creation in trusted modules.
CHILD = '''
import sys, runpy
from datetime import date

def audit(event, args):
    if event.startswith("socket.") or event in {
        "subprocess.Popen", "os.system", "os.exec", "os.posix_spawn", "os.fork", "os.forkpty"
    }:
        raise RuntimeError("REGI-066: offline child denied network/process creation")

sys.addaudithook(audit)
root, clock = sys.argv[1:3]
sys.path.insert(0, root)
sys.argv = sys.argv[3:]
if clock != "-":
    import regi026_knowledge_queue as q
    frozen = date.fromisoformat(clock)
    q.utc_today = lambda: frozen
runpy.run_path(sys.argv[0], run_name="__main__")
'''


class RehearsalError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise RehearsalError(message)


def encode(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2, allow_nan=False) + "\n").encode("utf-8")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def verify_snapshots(root: Path) -> int:
    absolute = root.absolute()
    require(".." not in absolute.parts and absolute.resolve(strict=True) == absolute,
            "unsafe_snapshot_root")
    count = 0
    for series, files in SNAPSHOTS.items():
        directory = absolute / series / "scripts"
        require(directory.resolve(strict=True) == directory, "unsafe_snapshot_directory")
        require(set(p.name for p in directory.iterdir()) == set(files), "unexpected_snapshot_files")
        for name, (blob, digest) in files.items():
            path = directory / name
            require(not path.is_symlink() and path.is_file(), "unsafe_snapshot_file")
            require(path.stat().st_size <= MAX_SNAPSHOT_BYTES, "oversized_snapshot_file")
            raw = path.read_bytes()
            git_blob = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
            require(sha256(raw) == digest and git_blob == blob, "snapshot_hash_mismatch")
            count += 1
    return count


def invoke(root: Path, series: str, script: str, args: list[str], cwd: Path,
           *, clock: date | None = None, expected_exit=0):
    require(script in SNAPSHOTS[series] and script.endswith(".py"), "unknown_snapshot_script")
    directory = (root / series / "scripts").absolute()
    result = subprocess.run(
        [sys.executable, "-I", "-B", "-S", "-X", "utf8", "-c", CHILD,
         str(directory), clock.isoformat() if clock else "-", str(directory / script), *args],
        cwd=cwd,
        env={"LANG": "C.UTF-8", "LC_ALL": "C.UTF-8"},
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    require(result.returncode == expected_exit, "snapshot_exit_mismatch:" + series)
    try:
        return json.loads(result.stdout)
    except (ValueError, RecursionError):
        raise RehearsalError("snapshot_output_invalid:" + series) from None


def capacity_input(queue_report, estimates, *, window_minutes=30):
    """Adapt only explicit recommendations; never derive real costs/durations."""
    require(queue_report.get("kind") == "OFFLINE_QUEUE_PROPOSAL"
            and type(queue_report.get("reservations_made")) is int
            and queue_report["reservations_made"] == 0
            and type(queue_report.get("actions_executed")) is int
            and queue_report["actions_executed"] == 0
            and queue_report.get("evidence_authenticated") is False,
            "queue_safety_contract")
    proposals = queue_report["proposed_order"]
    require(type(proposals) is list and 0 <= len(proposals) <= 4 and len(proposals) == len(set(proposals)),
            "adapter_supports_four_distinct_priorities")
    require(type(estimates) is dict and set(estimates) == set(proposals),
            "explicit_estimate_per_proposal_required")
    require(not (set(proposals) & set(queue_report["deferred_capacity"])), "deferred_proposal_overlap")
    rows = queue_report["tasks"]
    jobs = []
    for index, key in enumerate(proposals):
        matches = [row for row in rows if row["id"] == key]
        require(len(matches) == 1, "ambiguous_proposal")
        row = matches[0]
        require(row["classification"] == "eligible" and row["recommendation"] == "proposal_only"
                and row["status"] == "queued" and row["scope"] == "internal"
                and row["reasons"] == [] and row["waiting_on"] == []
                and row["priority_rank"] == index + 1,
                "ineligible_proposal")
        require(re.fullmatch(r"[A-Z][A-Z0-9_-]{0,31}", key) is not None, "capacity_identifier_incompatible")
        estimate = estimates[key]
        require(type(estimate) is dict and set(estimate) == {
            "units", "minutes_per_unit", "estimated_eur_cents"
        }, "invalid_estimate_fields")
        jobs.append({"id": key, **estimate, "internal_offline": True, "priority": index})
    return {
        "cycle_minutes": 30, "window_minutes": window_minutes, "lanes": 1,
        "reserve_minutes": 5, "ops_per_cycle": 3, "jobs": jobs,
    }


def check_capacity(report, config):
    require(report["classification"] == "HYPOTHETICAL_CALCULATION_NOT_REAL_EXECUTION"
            and report["budget_eur_cents"] == 0
            and report["estimated_additional_cost_eur_cents"] == 0
            and report["quota_verified"] is False
            and report["actual_usage_verified"] is False
            and report["executed_units"] == 0 and report["real_external_calls"] == 0,
            "capacity_safety_contract")
    require([row["id"] for row in report["jobs"]] == [row["id"] for row in config["jobs"]],
            "capacity_job_order_mismatch")
    for result, source in zip(report["jobs"], config["jobs"]):
        require(result["requested_units"] == source["units"]
                and result["planned_units"] + result["remaining_units"] == source["units"],
                "capacity_job_accounting_mismatch")
        if source["estimated_eur_cents"] != 0:
            require(result["planned_units"] == 0, "cost_unconfirmed_plan")
    require(sum(row["planned_units"] for row in report["jobs"]) == report["planned_units"],
            "capacity_unit_total_mismatch")


def check_knowledge(result):
    require(result["complete_corpus"] is True and result["loaded_card_count"] == 45
            and result["loaded_department_count"] == 26 and result["match_count"] == 1
            and result["automatic_execution"] is False
            and result["external_sources_verified"] is False,
            "knowledge_corpus_or_safety_contract")
    item = result["results"][0]
    require(item["review_status"] == "pending_review" and item["execution_authorized"] is False
            and item["publication_authorized"] is False and item["owner_review_required"] is True
            and item["freshness"] == "within_review_window", "knowledge_review_contract")


def check_experiments(result):
    require(result["classification"] == "SYNTHETIC_OFFLINE_EXPERIMENTS"
            and result["real_actions"] == 0 and result["auto_applied"] is False
            and result["deployment"] is False and len(result["results"]) == 5,
            "experiment_safety_contract")
    require(all(row["decision"] == "PENDING_HUMAN_REVIEW" for row in result["results"]),
            "experiment_decision_contract")
    require(any(row["criterion_met"] for row in result["results"])
            and any(not row["criterion_met"] for row in result["results"]), "experiment_fixture_contract")


def write_artifacts(root, artifacts):
    entries = []
    for name, series, content in artifacts:
        raw = encode(content)
        path = root / name
        path.write_bytes(raw)
        entries.append({
            "id": name.removesuffix(".json").upper(), "version": SOURCE_COMMITS[series],
            "path": name, "sha256": sha256(raw), "declared_state": "PREPARADO",
        })
    return {"schema": 1, "entries": entries}


def inventory(root, workspace, manifest, *, expected_exit):
    path = workspace / "manifest.json"
    path.write_bytes(encode(manifest))
    report = invoke(root, "062", "regi062_inventory.py",
                    ["--root", str(workspace / "artifacts"), "--manifest", str(path)],
                    workspace, expected_exit=expected_exit)
    require(report["approval"] == "NO_EVALUADA", "inventory_must_not_approve")
    return report


def run_rehearsal(root: Path, *, reference_date: date | None = None,
                  estimates=None, window_minutes=30, fault="none"):
    root = root.absolute()
    require(fault in ("none", "absence_and_change", "duplicate"), "invalid_fixture_fault")
    checked = verify_snapshots(root)
    if estimates is None:
        estimates = copy.deepcopy(FIXTURE_ESTIMATES)
    with tempfile.TemporaryDirectory(prefix="regi066-") as directory:
        workspace = Path(directory)
        corpus = workspace / "corpus"
        corpus.mkdir()
        artifacts = workspace / "artifacts"
        artifacts.mkdir()

        queue = invoke(root, "064", "regi064_queue.py",
                       [str(root / "064/scripts/regi064_fixture.json")], workspace)
        config = capacity_input(queue, estimates, window_minutes=window_minutes)
        config_path = workspace / "capacity-input.json"
        config_path.write_bytes(encode(config))
        capacity = invoke(root, "063", "regi063_capacity.py", ["--config", str(config_path)], workspace)
        check_capacity(capacity, config)

        materialized = invoke(root, "061", "regi033_review_cards.py", [str(corpus)],
                              workspace, clock=reference_date)
        require(materialized["source_count"] == 7 and materialized["department_count"] == 26
                and materialized["card_count"] == 45
                and materialized["automatic_execution"] is False
                and materialized["external_sources_verified"] is False,
                "materialized_corpus_contract")
        search_args = [str(corpus), "service worker", "--department", "D31"]
        if reference_date:
            search_args += ["--as-of", reference_date.isoformat()]
        knowledge = invoke(root, "061", "regi061_knowledge_search.py", search_args, workspace)
        check_knowledge(knowledge)

        experiments = invoke(root, "065", "regi065_experiments.py", ["--demo"], workspace)
        check_experiments(experiments)
        manifest = write_artifacts(artifacts, [
            ("queue.json", "064", queue),
            ("capacity_input.json", "063", {
                "classification": "EXPLICIT_SYNTHETIC_ESTIMATES_NOT_REAL_USAGE",
                "config": config,
            }),
            ("capacity.json", "063", capacity),
            ("knowledge.json", "061", knowledge),
            ("experiments.json", "065", experiments),
        ])
        clean = inventory(root, workspace, manifest, expected_exit=0)
        require(clean["physical_counts"] == {"COINCIDE": 5} and clean["needs_review"] is False,
                "clean_inventory_contract")

        findings = None
        if fault == "absence_and_change":
            (artifacts / "experiments.json").unlink()
            (artifacts / "knowledge.json").write_bytes(b"synthetic alteration\n")
            findings = inventory(root, workspace, manifest, expected_exit=1)
            require(findings["physical_counts"] == {"AUSENTE": 1, "CAMBIADO": 1, "COINCIDE": 3}
                    and findings["needs_review"] is True, "fault_inventory_contract")
        elif fault == "duplicate":
            duplicate_path = artifacts / "knowledge_copy.json"
            duplicate_path.write_bytes((artifacts / "knowledge.json").read_bytes())
            altered_manifest = copy.deepcopy(manifest)
            original = next(row for row in manifest["entries"] if row["path"] == "knowledge.json")
            altered_manifest["entries"].append({**original, "id": "KNOWLEDGE_COPY", "path": duplicate_path.name})
            findings = inventory(root, workspace, altered_manifest, expected_exit=1)
            require(findings["needs_review"] is True and {"SHA_REAL", "SHA_ESPERADO"}
                    <= {row["kind"] for row in findings["duplicates"]}, "duplicate_inventory_contract")

        require(verify_snapshots(root) == checked, "post_snapshot_verification_failed")
        return {
            "kind": "OFFLINE_INTEROP_REHEARSAL_NOT_INTEGRATION",
            "source_commits": SOURCE_COMMITS,
            "snapshot_files_verified_pre_and_post": checked,
            "proposal_order": queue["proposed_order"],
            "deferred_capacity": queue["deferred_capacity"],
            "declared_queue_classifications": queue["counts"],
            "capacity_input": config,
            "planned_units": capacity["planned_units"],
            "capacity_jobs": capacity["jobs"],
            "executed_units": capacity["executed_units"],
            "reservations_made": queue["reservations_made"],
            "real_actions": experiments["real_actions"],
            "quota_verified": capacity["quota_verified"],
            "knowledge": {
                "date_mode": knowledge["date_mode"], "date": knowledge["as_of_utc_date"],
                "source_count": materialized["source_count"], "loaded_cards": knowledge["loaded_card_count"],
                "reference": knowledge["results"][0]["source_url"],
                "review_status": knowledge["results"][0]["review_status"],
            },
            "experiment_results": experiments["results"],
            "manifest": manifest,
            "clean_inventory": clean,
            "fault_fixture": fault,
            "fault_inventory": findings,
            "automatic_application": False,
            "approval": "NO_EVALUADA",
        }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot_root", type=Path)
    parser.add_argument("--reference-date", help="explicit replay; defaults to real UTC corpus generation")
    parser.add_argument("--fault", choices=("none", "absence_and_change", "duplicate"), default="none")
    parser.add_argument("--window-minutes", type=int, default=30)
    args = parser.parse_args(argv)
    try:
        reference = date.fromisoformat(args.reference_date) if args.reference_date else None
        result = run_rehearsal(args.snapshot_root, reference_date=reference,
                               fault=args.fault, window_minutes=args.window_minutes)
    except (RehearsalError, OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
        print("REGI-066: invalid, incompatible or unsafe snapshot/rehearsal; no integration applied", file=sys.stderr)
        return 2
    print(encode(result).decode("utf-8"), end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
