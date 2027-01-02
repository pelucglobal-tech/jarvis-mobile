"""Offline linter and reservation proposal tool for the shared REGI register.

It never makes a network request or updates GitHub. A caller must fetch the
current file, verify its blob SHA and use GitHub's compare-and-swap file update.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import itertools
import json
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROW_ID = re.compile(r"REGI-\d{3}")
UTC_STAMP = r"\d{4}-\d{2}-\d{2} \d{2}:\d{2} UTC"
RESERVATION = re.compile(
    rf"EN CURSO; (ChatGPT|Nexo); ({UTC_STAMP}); vence (\d{{2}}:\d{{2}}) UTC; rama `([^\n`]+)`; archivos previstos (.+)"
)
STATES = ("POR TOMAR", "EN CURSO", "VERIFICADO", "PREPARADO", "BLOQUEADO", "CANCELADO")
MAX_BYTES = 500_000


@dataclass(frozen=True)
class Row:
    line_index: int
    task_id: str
    priority: str
    departments: str
    delivery: str
    responsible: str
    state: str


def blob_sha(text: str) -> str:
    data = text.encode("utf-8")
    return hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def utc_stamp(text: str) -> datetime:
    return datetime.strptime(text, "%Y-%m-%d %H:%M UTC").replace(tzinfo=timezone.utc)


def parse(text: str) -> list[Row]:
    if len(text.encode("utf-8")) > MAX_BYTES:
        raise ValueError("register_too_large")
    rows = []
    seen = set()
    for i, line in enumerate(text.splitlines()):
        if not re.match(r"^\|\s*REGI-", line):
            continue
        if not line.endswith("|"):
            raise ValueError(f"unclosed_row:{i + 1}")
        fields = [part.strip() for part in line[1:-1].split("|")]
        if len(fields) != 6:
            raise ValueError(f"invalid_columns:{i + 1}")
        tid, priority, depts, delivery, responsible, state = fields
        if not ROW_ID.fullmatch(tid) or tid in seen:
            raise ValueError(f"invalid_or_duplicate_id:{tid}")
        if priority not in {"P0", "P1", "P2"} or not depts or not delivery or not responsible:
            raise ValueError(f"invalid_metadata:{tid}")
        if not any(state == s or state.startswith(s + ";") or state.startswith(s + ":") or state.startswith(s + " ") or state.startswith(s + "/") for s in STATES):
            raise ValueError(f"unknown_state:{tid}")
        seen.add(tid)
        rows.append(Row(i, tid, priority, depts, delivery, responsible, state))
    if not rows:
        raise ValueError("no_task_rows")
    return rows


def path_pattern_ok(value: str) -> bool:
    # Only ordinary repo-relative paths/globs, no traversal or absolute paths.
    return bool(re.fullmatch(r"[a-zA-Z0-9._/*?+-]+", value)) and not value.startswith("/") and not any(
        p in {"", ".", ".."} for p in value.split("/")
    )


def overlap(a: str, b: str) -> bool:
    # Exact/ancestor paths and literal-to-glob are definite; two globs with
    # a shared compatible literal prefix are conservative possible conflicts.
    if a == b or a.startswith(b + "/") or b.startswith(a + "/"):
        return True
    if fnmatch.fnmatchcase(a, b) or fnmatch.fnmatchcase(b, a):
        return True
    pa = re.split(r"[*?]", a, maxsplit=1)[0]
    pb = re.split(r"[*?]", b, maxsplit=1)[0]
    # When both scopes contain wildcards, an empty literal prefix means
    # the scope could intersect any other path; fail closed. For nonempty
    # prefixes keep the existing conservative shared-prefix policy.
    if (pa != a and not pa) or (pb != b and not pb):
        return True
    return bool(pa and pb and ((pa.startswith(pb) and pb != b) or (pb.startswith(pa) and pa != a)))


def audit(text: str, now: datetime) -> dict:
    if now.tzinfo is None or now.utcoffset() != timedelta(0):
        raise ValueError("as_of_must_be_utc")
    rows = parse(text)
    findings = []
    active = []
    ready = []
    for row in rows:
        tid = row.task_id
        if re.search(r"(?<![A-Za-z0-9])D13(?![A-Za-z0-9])", row.departments) and not row.state.startswith("CANCELADO"):
            findings.append({"severity": "error", "id": tid, "code": "excluded_department"})
        if row.state.startswith("POR TOMAR") and not re.search(r"(?<![A-Za-z0-9])D13(?![A-Za-z0-9])", row.departments):
            ready.append({"id": tid, "priority": row.priority})
        if not row.state.startswith("EN CURSO"):
            continue
        match = RESERVATION.fullmatch(row.state)
        if not match:
            findings.append({"severity": "error", "id": tid, "code": "unparseable_reservation"})
            continue
        assignee, start_text, until_text, branch, planned = match.groups()
        try:
            start = utc_stamp(start_text)
            end_clock = datetime.strptime(until_text, "%H:%M")
        except ValueError:
            findings.append({"severity": "error", "id": tid, "code": "invalid_timestamp"})
            continue
        end = start.replace(hour=end_clock.hour, minute=end_clock.minute)
        if end < start:
            end += timedelta(days=1)
        if end <= start or end - start > timedelta(hours=4):
            findings.append({"severity": "error", "id": tid, "code": "invalid_reservation_duration"})
        if now < start:
            findings.append({"severity": "error", "id": tid, "code": "reservation_in_future"})
        if now >= end:
            findings.append({"severity": "warning", "id": tid, "code": "expired_review_required"})
        if branch != f"work/{assignee.lower()}/{tid}":
            findings.append({"severity": "error", "id": tid, "code": "branch_mismatch"})
        paths = re.findall(r"`([^`]+)`", planned.split(";", 1)[0])
        if not paths or len(set(paths)) != len(paths) or any(not path_pattern_ok(p) for p in paths):
            findings.append({"severity": "error", "id": tid, "code": "invalid_path_scope"})
        if now < end:
            active.append({"id": tid, "assignee": assignee, "branch": branch, "expires": end.isoformat(), "paths": paths})
    for a, b in itertools.combinations(active, 2):
        for pa, pb in itertools.product(a["paths"], b["paths"]):
            if overlap(pa, pb):
                findings.append({"severity": "warning", "id": a["id"], "other": b["id"], "code": "possible_file_overlap", "paths": [pa, pb]})
    return {"schema_version": 1, "blob_sha": blob_sha(text), "as_of": now.isoformat(),
            "task_count": len(rows), "ready": sorted(ready, key=lambda x: (x["priority"], x["id"])),
            "active": active, "findings": findings, "remote_changes": False}


def propose_reservation(text: str, *, expected_sha: str, task_id: str, assignee: str,
                        now: datetime, minutes: int, paths: list[str]) -> str:
    if blob_sha(text) != expected_sha:
        raise ValueError("stale_blob_sha_re_fetch")
    if assignee not in {"ChatGPT", "Nexo"} or not 1 <= minutes <= 240 or now.second or now.microsecond:
        raise ValueError("invalid_reservation_parameters")
    if not paths or any(not path_pattern_ok(p) for p in paths) or len(set(paths)) != len(paths):
        raise ValueError("invalid_path_scope")
    report = audit(text, now)
    if report["findings"]:
        raise ValueError("resolve_register_findings_before_reserving")
    row = next((r for r in parse(text) if r.task_id == task_id), None)
    if not row or not row.state.startswith("POR TOMAR") or re.search(r"(?<![A-Za-z0-9])D13(?![A-Za-z0-9])", row.departments):
        raise ValueError("task_not_available")
    if any(overlap(a, b) for r in report["active"] for a, b in itertools.product(paths, r["paths"])):
        raise ValueError("possible_file_overlap")
    expiry = now + timedelta(minutes=minutes)
    branch = f"work/{assignee.lower()}/{task_id}"
    replacement = (
        f"EN CURSO; {assignee}; {now:%Y-%m-%d %H:%M} UTC; vence {expiry:%H:%M} UTC; "
        f"rama `{branch}`; archivos previstos " + ", ".join(f"`{p}`" for p in paths) + "; sin producción"
    )
    lines = text.splitlines(keepends=True)
    old = lines[row.line_index]
    # Replace final status cell only; preserve line endings and other rows.
    start = old.rfind("|", 0, old.rfind("|")) + 1
    end = old.rfind("|")
    lines[row.line_index] = old[:start] + " " + replacement + " " + old[end:]
    return "".join(lines)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("register", type=Path)
    p.add_argument("--as-of", help="YYYY-MM-DD HH:MM UTC (default now)")
    p.add_argument("--reserve")
    p.add_argument("--assignee", choices=["ChatGPT", "Nexo"])
    p.add_argument("--expected-sha")
    p.add_argument("--minutes", type=int, default=240)
    p.add_argument("--path", action="append", default=[])
    args = p.parse_args()
    now = utc_stamp(args.as_of) if args.as_of else datetime.now(timezone.utc).replace(second=0, microsecond=0)
    # Preserve exact bytes (including CRLF) for Git blob SHA.
    text = args.register.read_bytes().decode("utf-8")
    try:
        if args.reserve:
            print(propose_reservation(text, expected_sha=args.expected_sha, task_id=args.reserve,
                                      assignee=args.assignee, now=now, minutes=args.minutes, paths=args.path), end="")
        else:
            report = audit(text, now)
            print(json.dumps(report, ensure_ascii=False, indent=2))
            if report["findings"]:
                raise SystemExit(2)
    except ValueError as exc:
        p.exit(2, f"ERROR: {exc}\n")


if __name__ == "__main__":
    main()
