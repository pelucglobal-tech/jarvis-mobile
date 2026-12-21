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

-- A local task may be copied to the shared queue only once, even if two devices
-- submit it concurrently. Jobs without a sourceTaskId remain unaffected.
CREATE UNIQUE INDEX IF NOT EXISTS idx_regi_jobs_source_task_id
  ON regi_jobs(json_extract(payload_json, '$.metadata.sourceTaskId'))
  WHERE json_extract(payload_json, '$.metadata.sourceTaskId') IS NOT NULL
    AND json_extract(payload_json, '$.metadata.sourceTaskId') != '';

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
