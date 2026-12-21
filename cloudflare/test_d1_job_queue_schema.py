#!/usr/bin/env python3
"""SQLite contract tests for REGI's additive durable job queue schema."""
import pathlib
import sqlite3
import unittest

SCHEMA = pathlib.Path(__file__).with_name("d1-regi-job-queue-schema.sql").read_text(encoding="utf-8")


class DurableJobSchemaTests(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect(":memory:")
        self.db.execute("PRAGMA foreign_keys = ON")
        self.db.executescript(SCHEMA)

    def tearDown(self):
        self.db.close()

    def insert_job(self, **overrides):
        row = {
            "job_id": "job-1", "title": "Investigación interna", "scope": "internal",
            "status": "queued", "approval": "not_required", "payload_json": "{}",
            "revision": 1, "created_at": "2026-12-15T00:00:00Z",
            "updated_at": "2026-12-15T00:00:00Z",
        }
        row.update(overrides)
        self.db.execute(
            """INSERT INTO regi_jobs
            (job_id,title,scope,status,approval,payload_json,revision,created_at,updated_at)
            VALUES (:job_id,:title,:scope,:status,:approval,:payload_json,:revision,:created_at,:updated_at)""",
            row,
        )

    def test_internal_job_needs_no_approval(self):
        self.insert_job()
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM regi_jobs").fetchone()[0], 1)

    def test_external_running_job_requires_approval(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.insert_job(scope="external", status="running", approval="pending")

    def test_external_queued_job_can_wait_for_owner(self):
        self.insert_job(scope="external", approval="pending")
        self.assertEqual(self.db.execute("SELECT approval FROM regi_jobs").fetchone()[0], "pending")

    def test_rejected_external_job_must_be_cancelled(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.insert_job(scope="external", approval="rejected", status="queued")

    def test_job_events_are_append_only_by_contract_and_reference_existing_job(self):
        self.insert_job()
        self.db.execute(
            "INSERT INTO regi_job_events(event_id,job_id,event_type,details_json,created_at) VALUES(?,?,?,?,?)",
            ("evt-1", "job-1", "created", "{}", "2026-12-15T00:00:00Z"),
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO regi_job_events(event_id,job_id,event_type,details_json,created_at) VALUES(?,?,?,?,?)",
                ("evt-2", "missing-job", "started", "{}", "2026-12-15T00:00:00Z"),
            )

    def test_job_event_updates_are_rejected(self):
        self.insert_job()
        self.db.execute(
            "INSERT INTO regi_job_events(event_id,job_id,event_type,details_json,created_at) VALUES(?,?,?,?,?)",
            ("evt-immutable", "job-1", "created", "{}", "2026-12-15T00:00:00Z"),
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("UPDATE regi_job_events SET event_type='tampered' WHERE event_id='evt-immutable'")

    def test_job_event_deletes_are_rejected(self):
        self.insert_job()
        self.db.execute(
            "INSERT INTO regi_job_events(event_id,job_id,event_type,details_json,created_at) VALUES(?,?,?,?,?)",
            ("evt-retain", "job-1", "created", "{}", "2026-12-15T00:00:00Z"),
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("DELETE FROM regi_job_events WHERE event_id='evt-retain'")

    def test_duplicate_source_task_ids_are_rejected(self):
        self.insert_job(payload_json='{"metadata":{"sourceTaskId":"local-task-42"}}')
        with self.assertRaises(sqlite3.IntegrityError):
            self.insert_job(job_id="job-2", payload_json='{"metadata":{"sourceTaskId":"local-task-42"}}')

    def test_jobs_without_source_task_ids_can_coexist(self):
        self.insert_job(payload_json='{"metadata":{}}')
        self.insert_job(job_id="job-2", payload_json='{"metadata":{}}')
        self.assertEqual(self.db.execute("SELECT COUNT(*) FROM regi_jobs").fetchone()[0], 2)

    def test_duplicate_job_ids_are_rejected(self):
        self.insert_job()
        with self.assertRaises(sqlite3.IntegrityError):
            self.insert_job()


    def test_job_cannot_be_deleted_while_audit_events_reference_it(self):
        self.insert_job()
        self.db.execute(
            "INSERT INTO regi_job_events(event_id,job_id,event_type,details_json,created_at) VALUES(?,?,?,?,?)",
            ("evt-protect-parent", "job-1", "created", "{}", "2026-12-15T00:00:00Z"),
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute("DELETE FROM regi_jobs WHERE job_id='job-1'")


    def test_job_payload_must_be_valid_json(self):
        with self.assertRaises(sqlite3.IntegrityError):
            self.insert_job(payload_json="{not-json")

    def test_audit_event_details_must_be_valid_json(self):
        self.insert_job()
        with self.assertRaises(sqlite3.IntegrityError):
            self.db.execute(
                "INSERT INTO regi_job_events(event_id,job_id,event_type,details_json,created_at) VALUES(?,?,?,?,?)",
                ("evt-invalid-json", "job-1", "created", "{not-json", "2026-12-15T00:00:00Z"),
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
