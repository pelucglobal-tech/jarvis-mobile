-- REGI durable job queue (owner-scoped).
-- Safe, additive migration: does not modify existing sync snapshots or records.
-- Apply through the reviewed deploy workflow only after the API handlers are merged.
CREATE TABLE IF NOT EXISTS regi_jobs (
  job_id TEXT PRIMARY KEY,
  title TEXT NOT NULL CHECK (length(title) BETWEEN 1 AND 140),
  scope TEXT NOT NULL CHECK (scope IN ('internal', 'external')),
  status TEXT NOT NULL CHECK (status IN ('queued', 'running', 'paused', 'blocked', 'completed', 'failed', 'cancelled')),
  approval TEXT NOT NULL CHECK (approval IN ('not_required', 'pending', 'approved', 'rejected')),
  payload_json TEXT NOT NULL CHECK (json_valid(payload_json)),
  revision INTEGER NOT NULL DEFAULT 1 CHECK (revision >= 1),
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  CHECK ((scope = 'internal' AND approval = 'not_required') OR
         (scope = 'external' AND approval IN ('pending', 'approved', 'rejected'))),
  CHECK (scope != 'external' OR status != 'running' OR approval = 'approved'),
  CHECK (approval != 'rejected' OR status = 'cancelled')
);

CREATE INDEX IF NOT EXISTS idx_regi_jobs_status_updated
  ON regi_jobs(status, updated_at);

CREATE TABLE IF NOT EXISTS regi_job_events (
  event_id TEXT PRIMARY KEY,
  job_id TEXT NOT NULL,
  event_type TEXT NOT NULL CHECK (length(event_type) BETWEEN 1 AND 80),
  details_json TEXT NOT NULL DEFAULT '{}' CHECK (json_valid(details_json)),
  created_at TEXT NOT NULL,
  FOREIGN KEY (job_id) REFERENCES regi_jobs(job_id) ON DELETE RESTRICT
);

CREATE INDEX IF NOT EXISTS idx_regi_job_events_job_created
  ON regi_job_events(job_id, created_at);

-- Deliberately no cron/consumer trigger here: durable storage is not permission
-- to execute jobs. A separate allowlisted worker and owner approval gate are required.

-- Enforce the event journal's append-only property at the database layer.
CREATE TRIGGER IF NOT EXISTS trg_regi_job_events_no_update
BEFORE UPDATE ON regi_job_events
BEGIN
  SELECT RAISE(ABORT, 'regi_job_events_are_append_only');
END;

CREATE TRIGGER IF NOT EXISTS trg_regi_job_events_no_delete
BEFORE DELETE ON regi_job_events
BEGIN
  SELECT RAISE(ABORT, 'regi_job_events_are_append_only');
END;

-- Preserve job identity and enforce monotonic revision changes at the database layer.
CREATE TRIGGER IF NOT EXISTS trg_regi_jobs_identity_immutable
BEFORE UPDATE ON regi_jobs
WHEN NEW.job_id != OLD.job_id
  OR NEW.scope != OLD.scope
  OR NEW.created_at != OLD.created_at
BEGIN
  SELECT RAISE(ABORT, 'regi_job_identity_is_immutable');
END;

CREATE TRIGGER IF NOT EXISTS trg_regi_jobs_revision_increment
BEFORE UPDATE ON regi_jobs
WHEN NEW.revision != OLD.revision + 1
BEGIN
  SELECT RAISE(ABORT, 'regi_job_revision_must_increment');
END;

-- Retain job records so their audit history cannot be orphaned or erased.
CREATE TRIGGER IF NOT EXISTS trg_regi_jobs_no_delete
BEFORE DELETE ON regi_jobs
BEGIN
  SELECT RAISE(ABORT, 'regi_jobs_are_retained');
END;
