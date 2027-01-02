"""Offline recovery fixture: local SQLite only, no real task handlers."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3

SCHEMA = "REGI071-FIXTURE-V1"
MAX_JOBS = 100
MAX_ATTEMPTS = 3
ID = re.compile(r"DEMO-[A-Z0-9-]{1,32}\Z")
STATES = ("pending", "running", "complete", "failed", "cancelled")
FIXTURES = [
    {"id": "DEMO-SUM", "op": "sum", "values": [2, 4, 6]},
    {"id": "DEMO-DIGEST", "op": "digest", "values": [1, 0, 7]},
    {"id": "DEMO-CANCEL", "op": "sum", "values": [8, 9]},
]
DDL = (
    "CREATE TABLE meta (name TEXT PRIMARY KEY, value TEXT NOT NULL)",
    """CREATE TABLE jobs (id TEXT PRIMARY KEY, payload TEXT NOT NULL,
       state TEXT NOT NULL CHECK(state IN ('pending','running','complete','failed','cancelled')),
       attempts INTEGER NOT NULL CHECK(attempts BETWEEN 0 AND 3))""",
    """CREATE TABLE results (job_id TEXT PRIMARY KEY REFERENCES jobs(id), attempt INTEGER NOT NULL,
       payload TEXT NOT NULL, sha256 TEXT NOT NULL)""",
    """CREATE TABLE events (seq INTEGER PRIMARY KEY AUTOINCREMENT, job_id TEXT NOT NULL REFERENCES jobs(id),
       attempt INTEGER NOT NULL, event TEXT NOT NULL)""",
)


class QueueError(ValueError):
    """Invalid or conflicting operation; caller should not retry blindly."""


def encode(value):
    return json.dumps(value, ensure_ascii=True, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(encode(value).encode("utf-8")).hexdigest()


def validate_id(value):
    if type(value) is not str or not ID.fullmatch(value):
        raise QueueError("identificador de fixture inválido")


def validate_job(job):
    if type(job) is not dict or set(job) != {"id", "op", "values"}:
        raise QueueError("solo se admiten campos id, op, values")
    validate_id(job["id"])
    if job["op"] not in ("sum", "digest"):
        raise QueueError("operación no ficticia o desconocida")
    values = job["values"]
    if type(values) is not list or not 1 <= len(values) <= 64:
        raise QueueError("lista de 1 a 64 enteros")
    if any(type(n) is not int or not -100_000 <= n <= 100_000 for n in values):
        raise QueueError("entero fuera de límites")
    return encode(job)


def synthetic_result(job):
    validate_job(job)
    if job["op"] == "sum":
        return {"op": "sum", "value": sum(job["values"])}
    return {"op": "digest", "value": digest(job["values"])}


def init_database(path, *, fixtures=()):
    """Create a new checkpoint; refuse any pre-existing file (even empty)."""
    fixtures = list(fixtures)
    if len(fixtures) > MAX_JOBS:
        raise QueueError("fixtures iniciales excesivos")
    validated = [validate_job(job) for job in fixtures]
    if len({job["id"] for job in fixtures}) != len(fixtures):
        raise QueueError("fixtures iniciales duplicados")
    path = Path(path)
    try:
        # Atomic exclusive creation; mode applies only to newly created demo file.
        fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
    except FileExistsError as exc:
        raise QueueError("checkpoint ya existe; no se sobrescribe") from exc
    conn = sqlite3.connect(path)
    try:
        conn.execute("PRAGMA journal_mode=DELETE")
        conn.execute("PRAGMA synchronous=FULL")
        conn.execute("BEGIN IMMEDIATE")
        for stmt in DDL:
            conn.execute(stmt)
        conn.execute("INSERT INTO meta VALUES('schema',?)", (SCHEMA,))
        for job, raw in zip(fixtures, validated):
            conn.execute("INSERT INTO jobs VALUES(?,?,?,0)", (job["id"],raw,"pending"))
            conn.execute("INSERT INTO events(job_id,attempt,event) VALUES(?,0,'queued')",(job["id"],))
        conn.commit()
    except BaseException:
        conn.rollback()
        # Leave failed checkpoint for inspection; do not silently delete it.
        raise
    finally:
        conn.close()


class Queue:
    """Local trusted SQLite checkpoint. Explicit recovery only after worker stopped."""
    def __init__(self, path):
        path = Path(path)
        # Restricts accidental access, not an OS sandbox or TOCTOU proof.
        if path.is_symlink() or not path.is_file():
            raise QueueError("checkpoint local regular requerido; inicialícelo primero")
        self.conn = sqlite3.connect(path.resolve().as_uri() + "?mode=rw", uri=True, timeout=3.0,
                                    isolation_level=None)
        self.conn.row_factory = sqlite3.Row
        try:
            self.conn.execute("PRAGMA foreign_keys=ON")
            self.conn.execute("PRAGMA synchronous=FULL")
            row = self.conn.execute("SELECT value FROM meta WHERE name='schema'").fetchone()
            if row is None or row["value"] != SCHEMA:
                raise QueueError("checkpoint de otra aplicación o versión")
        except (sqlite3.Error, QueueError) as exc:
            self.conn.close()
            raise QueueError("checkpoint inválido") from exc

    def close(self):
        self.conn.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    @contextmanager
    def tx(self):
        self.conn.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.conn.commit()
        except BaseException:
            self.conn.rollback()
            raise

    def _event(self, job_id, attempt, event):
        self.conn.execute("INSERT INTO events(job_id,attempt,event) VALUES(?,?,?)",
                          (job_id, attempt, event))

    def _job(self, job_id):
        validate_id(job_id)
        row = self.conn.execute("SELECT * FROM jobs WHERE id=?", (job_id,)).fetchone()
        if row is None:
            raise QueueError("fixture no existente")
        return row

    def enqueue(self, job):
        raw = validate_job(job)
        with self.tx():
            existing = self.conn.execute("SELECT payload FROM jobs WHERE id=?", (job["id"],)).fetchone()
            if existing is not None:
                if existing["payload"] != raw:
                    raise QueueError("identidad reutilizada con otra entrada")
                return False
            count = self.conn.execute("SELECT COUNT(*) FROM jobs").fetchone()[0]
            if count >= MAX_JOBS:
                raise QueueError("límite de fixtures")
            self.conn.execute("INSERT INTO jobs VALUES(?,?,?,0)", (job["id"], raw, "pending"))
            self._event(job["id"], 0, "queued")
            return True

    def claim(self):
        """One durable attempt. A running job is not implicitly recovered."""
        with self.tx():
            row = self.conn.execute(
                "SELECT * FROM jobs WHERE state='pending' AND attempts < ? ORDER BY id LIMIT 1",
                (MAX_ATTEMPTS,)).fetchone()
            if row is None:
                return None
            attempt = row["attempts"] + 1
            self.conn.execute("UPDATE jobs SET state='running',attempts=? WHERE id=?",
                              (attempt, row["id"]))
            self._event(row["id"], attempt, "claimed")
            return {"job": json.loads(row["payload"]), "attempt": attempt}

    def finish(self, claim, *, crash=None):
        """Commit result + state + event atomically; stale attempt cannot finish."""
        if crash not in (None, "before_commit", "after_commit"):
            raise QueueError("modo de interrupción desconocido")
        result = synthetic_result(claim["job"])
        job_id = claim["job"]["id"]
        attempt = claim["attempt"]
        if type(attempt) is not int:
            raise QueueError("intento inválido")
        with self.tx():
            row = self._job(job_id)
            if row["payload"] != validate_job(claim["job"]) or row["attempts"] != attempt:
                raise QueueError("claim obsoleto o modificado")
            if row["state"] == "complete":
                stored = self.conn.execute("SELECT * FROM results WHERE job_id=?", (job_id,)).fetchone()
                if (stored is None or stored["attempt"] != attempt or stored["payload"] != encode(result)
                        or stored["sha256"] != digest(result)):
                    raise QueueError("checkpoint incoherente")
                return False
            if row["state"] != "running":
                raise QueueError("claim sin estado running")
            self.conn.execute("INSERT INTO results VALUES(?,?,?,?)",
                              (job_id, attempt, encode(result), digest(result)))
            self.conn.execute("UPDATE jobs SET state='complete' WHERE id=?", (job_id,))
            self._event(job_id, attempt, "committed")
            if crash == "before_commit":
                os._exit(71)  # Actual abrupt termination; SQLite rolls back.
        if crash == "after_commit":
            os._exit(72)  # Durable result already exists.
        return True

    def fail(self, claim):
        """Record injected synthetic failure; manual retry required."""
        job_id, attempt = claim["job"]["id"], claim["attempt"]
        with self.tx():
            row = self._job(job_id)
            if (type(attempt) is not int or row["state"] != "running" or row["attempts"] != attempt or
                    row["payload"] != validate_job(claim["job"])):
                raise QueueError("claim no activo")
            self.conn.execute("UPDATE jobs SET state='failed' WHERE id=?", (job_id,))
            self._event(job_id, attempt, "failed_fixture")

    def retry(self, job_id):
        with self.tx():
            row = self._job(job_id)
            if row["state"] != "failed" or row["attempts"] >= MAX_ATTEMPTS:
                raise QueueError("retry no permitido o límite agotado")
            self.conn.execute("UPDATE jobs SET state='pending' WHERE id=?", (job_id,))
            self._event(job_id, row["attempts"], "retry_requested")

    def recover(self, *, worker_stopped=False):
        if worker_stopped is not True:
            raise QueueError("confirme que no queda un worker anterior activo")
        with self.tx():
            rows = self.conn.execute("SELECT * FROM jobs WHERE state='running' ORDER BY id").fetchall()
            for row in rows:
                state = "pending" if row["attempts"] < MAX_ATTEMPTS else "failed"
                self.conn.execute("UPDATE jobs SET state=? WHERE id=?", (state, row["id"]))
                self._event(row["id"], row["attempts"], "recovered" if state == "pending" else "exhausted")
            return len(rows)

    def cancel(self, job_id):
        """No result is committed after cancellation; completed effects are not undone."""
        with self.tx():
            row = self._job(job_id)
            if row["state"] == "cancelled":
                return False
            if row["state"] == "complete":
                raise QueueError("no se cancela un resultado ya confirmado")
            self.conn.execute("UPDATE jobs SET state='cancelled' WHERE id=?", (job_id,))
            self._event(job_id, row["attempts"], "cancelled")
            return True

    def report(self):
        # A consistent read snapshot while other connections may write.
        self.conn.execute("BEGIN")
        try:
            rows = self.conn.execute("SELECT * FROM jobs ORDER BY id").fetchall()
            results = self.conn.execute("SELECT * FROM results ORDER BY job_id").fetchall()
            events = self.conn.execute("SELECT * FROM events ORDER BY seq").fetchall()
            by_id = {r["job_id"]: r for r in results}
            if {r["id"] for r in rows if r["state"] == "complete"} != set(by_id):
                raise QueueError("estados y resultados no coinciden")
            for row in rows:
                val = synthetic_result(json.loads(row["payload"]))
                if row["state"] == "complete":
                    stored = by_id[row["id"]]
                    if (stored["payload"] != encode(val) or stored["sha256"] != digest(val)
                            or stored["attempt"] != row["attempts"]):
                        raise QueueError("resultado o huella no coincide")
            output = {"classification": "OFFLINE_SYNTHETIC_QUEUE_NOT_REAL_EXECUTION",
                      "external_actions": 0, "real_jobs_executed": 0, "approval": "NO_EVALUADA",
                      "max_attempts": MAX_ATTEMPTS,
                      "jobs": [{k: row[k] for k in ("id","state","attempts")} for row in rows],
                      "synthetic_results": [dict(row, payload=json.loads(row["payload"])) for row in results],
                      "events": [dict(row) for row in events]}
            self.conn.commit()
            return output
        except BaseException:
            self.conn.rollback()
            raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkpoint", type=Path)
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("init")
    run = actions.add_parser("run-one")
    run.add_argument("--fault", choices=("after_claim", "before_commit", "after_commit", "failure"))
    rec = actions.add_parser("recover")
    rec.add_argument("--confirm-worker-stopped", action="store_true")
    for action in ("cancel", "retry"):
        actions.add_parser(action).add_argument("job_id")
    actions.add_parser("status")
    args = parser.parse_args(argv)
    try:
        if args.action == "init":
            init_database(args.checkpoint, fixtures=FIXTURES)
        with Queue(args.checkpoint) as q:
            if args.action == "run-one":
                claim = q.claim()
                if claim is not None:
                    if args.fault == "after_claim":
                        os._exit(70)
                    if args.fault == "failure":
                        q.fail(claim)
                    else:
                        q.finish(claim, crash=args.fault)
            elif args.action == "recover":
                q.recover(worker_stopped=args.confirm_worker_stopped)
            elif args.action == "cancel":
                q.cancel(args.job_id)
            elif args.action == "retry":
                q.retry(args.job_id)
            print(json.dumps(q.report(), indent=2, sort_keys=True, ensure_ascii=False))
        return 0
    except (QueueError, sqlite3.Error, OSError, TypeError):
        parser.exit(2, "REGI-071: operación no permitida o checkpoint no válido; conservar evidencia.\n")


if __name__ == "__main__":
    raise SystemExit(main())
