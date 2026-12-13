-- REGI shared state: one owner-scoped JSON snapshot.
-- Apply only after creating a D1 database and binding it as REGI_DB.
CREATE TABLE IF NOT EXISTS regi_sync_state (
  id INTEGER PRIMARY KEY CHECK (id = 1),
  revision INTEGER NOT NULL DEFAULT 0,
  data_json TEXT NOT NULL DEFAULT '{}',
  updated_at TEXT NOT NULL
);

INSERT OR IGNORE INTO regi_sync_state (id, revision, data_json, updated_at)
VALUES (1, 0, '{}', strftime('%Y-%m-%dT%H:%M:%fZ', 'now'));
