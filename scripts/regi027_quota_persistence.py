"""REGI-027: local SQLite lease experiment. NO provider/D1 access or real quota claim.

The caller, database path and clock are a trusted offline test harness. A
lease can only be initialized once per new file. The module never dispatches
inference and has no automatic renewal, refund, recovery or provider adapter.
"""
from contextlib import closing
from pathlib import Path
import os
import re
import sqlite3
import time
import uuid

MAX_CAP = 3
MAX_LEASE_MS = 15 * 60 * 1000
MAX_TIME = 253402300799999
SCHEMA = """CREATE TABLE lease (
 id INTEGER PRIMARY KEY CHECK(id=1),
 version INTEGER NOT NULL CHECK(version=1),
 model TEXT NOT NULL CHECK(length(model)>0),
 cap INTEGER NOT NULL CHECK(cap BETWEEN 1 AND 3),
 issued INTEGER NOT NULL,
 expires INTEGER NOT NULL CHECK(expires>issued AND expires-issued<=900000),
 last_seen INTEGER NOT NULL CHECK(last_seen>=issued AND last_seen<expires),
 used INTEGER NOT NULL CHECK(used BETWEEN 0 AND cap),
 stopped INTEGER NOT NULL CHECK(stopped IN (0,1)),
 ticket TEXT CHECK(ticket IS NULL OR (length(ticket)=32 AND used>0))
)"""
SELECT = "SELECT version,model,cap,issued,expires,last_seen,used,stopped,ticket FROM lease WHERE id=1"
TICKET = re.compile(r"[0-9a-f]{32}\Z")

def _valid_time(value):
    return type(value) is int and 0 <= value <= MAX_TIME

def _read_clock(clock):
    try:
        now = clock()
        return now if _valid_time(now) else None
    except Exception:
        return None

def now_utc_ms():
    return time.time_ns() // 1_000_000

def _open_existing(db):
    # mode=rw cannot silently create a fresh quota database after restart.
    return sqlite3.connect(Path(db).absolute().as_uri() + "?mode=rw", uri=True, timeout=5)

def _valid_model(model):
    return type(model) is str and 0 < len(model) <= 200 and model == model.strip()

def _row(con):
    rows = con.execute(SELECT).fetchall()
    if len(rows) != 1:
        return None
    version, model, cap, issued, expiry, seen, used, stopped, ticket = rows[0]
    if (type(version) is not int or version != 1 or not _valid_model(model)
        or type(cap) is not int or not 1 <= cap <= MAX_CAP
        or not all(_valid_time(x) for x in (issued, expiry, seen))
        or not issued <= seen < expiry or expiry - issued > MAX_LEASE_MS
        or type(used) is not int or not 0 <= used <= cap
        or type(stopped) is not int or stopped not in (0, 1)
        or (ticket is not None and (type(ticket) is not str or TICKET.fullmatch(ticket) is None or used < 1))):
        return None
    return rows[0]

def initialize(db, *, model, allowed_models, cap, expires_at, confirmed=False, clock=now_utc_ms):
    now = _read_clock(clock)
    if (confirmed is not True or not _valid_model(model)
        or type(allowed_models) not in (tuple, list)
        or not all(_valid_model(item) for item in allowed_models)
        or model not in allowed_models or type(cap) is not int or not 1 <= cap <= MAX_CAP
        or now is None or not _valid_time(expires_at)
        or not 0 < expires_at - now <= MAX_LEASE_MS):
        return False
    try:
        # Never overwrite or reinitialize an existing file, even one whose
        # initialization was interrupted. Manual review is needed then.
        fd = os.open(db, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        os.close(fd)
        with closing(_open_existing(db)) as con, con:
            con.execute("BEGIN IMMEDIATE")
            con.execute(SCHEMA)
            con.execute("INSERT INTO lease VALUES (1,1,?,?,?,?,?,0,0,NULL)",
                        (model, cap, now, expires_at, now))
        return True
    except (OSError, sqlite3.Error, TypeError, ValueError):
        return False

def _stop(con):
    con.execute("UPDATE lease SET stopped=1 WHERE id=1")

def reserve(db, model, *, clock=now_utc_ms):
    """Persist one ticket before a hypothetical operation; no operation runs."""
    try:
        with closing(_open_existing(db)) as con, con:
            con.execute("BEGIN IMMEDIATE")
            row = _row(con)
            if row is None:
                return None
            _, pinned_model, cap, _, expires, seen, used, stopped, ticket = row
            now = _read_clock(clock)
            if now is None or now < seen or now >= expires:
                _stop(con)
                return None
            con.execute("UPDATE lease SET last_seen=? WHERE id=1", (now,))
            if stopped or ticket is not None or not _valid_model(model) or model != pinned_model or used >= cap:
                return None
            ticket = uuid.uuid4().hex
            con.execute("UPDATE lease SET ticket=?,used=used+1,last_seen=? WHERE id=1", (ticket, now))
            return ticket
    except (OSError, sqlite3.Error, TypeError, ValueError):
        return None

def finish(db, ticket, *, status=None, ok=False, clock=now_utc_ms):
    """A trusted offline adapter can resolve the active ticket. Errors stop."""
    try:
        with closing(_open_existing(db)) as con, con:
            con.execute("BEGIN IMMEDIATE")
            row = _row(con)
            if row is None:
                return False
            _, _, _, _, expires, seen, _, stopped, active = row
            if stopped or active is None:
                return False
            now = _read_clock(clock)
            if (type(ticket) is not str or ticket != active or now is None
                or now < seen or now >= expires or ok is not True
                or type(status) is not int or status != 200):
                _stop(con)
                return False
            con.execute("UPDATE lease SET ticket=NULL,last_seen=? WHERE id=1", (now,))
            return True
    except (OSError, sqlite3.Error, TypeError, ValueError):
        return False

def stop(db):
    """Stop durably; missing or corrupt databases stay fail-closed."""
    try:
        with closing(_open_existing(db)) as con, con:
            con.execute("BEGIN IMMEDIATE")
            if _row(con) is None:
                return False
            _stop(con)
            return True
    except (OSError, sqlite3.Error, TypeError, ValueError):
        return False
