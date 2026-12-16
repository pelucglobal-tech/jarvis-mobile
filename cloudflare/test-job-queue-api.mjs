import test from "node:test";
import assert from "node:assert/strict";
import worker from "./worker.js";

const token = "q".repeat(48);
const base = "https://regi-api.pelucglobal.workers.dev";
const req = (path, method = "GET", body, auth = true) => new Request(base + path, {
  method,
  headers: {
    ...(auth ? { Authorization: "Bearer " + token } : {}),
    ...(body !== undefined ? { "Content-Type": "application/json" } : {})
  },
  ...(body !== undefined ? { body: JSON.stringify(body) } : {})
});

function jobsDb() {
  const jobs = new Map();
  const events = [];
  const db = {
    prepare(sql) {
      let values = [];
      const statement = {
        sql,
        bind(...args) { values = args; return statement; },
        async first() {
          if (sql.includes("FROM regi_jobs WHERE job_id = ?")) {
            const row = jobs.get(values[0]);
            return row ? { ...row } : null;
          }
          return null;
        },
        async all() {
          if (sql.includes("FROM regi_jobs ORDER BY")) {
            return { results: [...jobs.values()].map(({ payload_json, ...row }) => row) };
          }
          if (sql.includes("FROM regi_job_events")) {
            return { results: events.filter(e => e.job_id === values[0]).map(e => ({
              event_type: e.event_type, details_json: e.details_json, created_at: e.created_at
            })) };
          }
          return { results: [] };
        },
        async run() {
          if (sql.startsWith("INSERT INTO regi_jobs")) {
            const [job_id, title, scope, approval, payload_json, created_at, updated_at] = values;
            if (jobs.has(job_id)) return { success: false, meta: { changes: 0 } };
            jobs.set(job_id, { job_id, title, scope, status: "queued", approval, payload_json, revision: 1, created_at, updated_at });
            return { success: true, meta: { changes: 1 } };
          }
          if (sql.startsWith("UPDATE regi_jobs SET approval")) {
            const [approval, status, updated_at, job_id, expected_revision] = values;
            const row = jobs.get(job_id);
            if (!row || row.revision !== expected_revision || row.scope !== "external" ||
                row.status !== "queued" || row.approval !== "pending") {
              return { success: true, meta: { changes: 0 } };
            }
            jobs.set(job_id, { ...row, approval, status, updated_at, revision: row.revision + 1 });
            return { success: true, meta: { changes: 1 } };
          }
          if (sql.includes(" SELECT ?, job_id, ?,") && sql.includes("FROM regi_jobs")) {
            const [event_id, event_type, created_at, job_id, revision] = values;
            const row = jobs.get(job_id);
            if (row && row.revision === revision) {
              events.push({ event_id, job_id, event_type, details_json: "{}", created_at });
              return { success: true, meta: { changes: 1 } };
            }
            return { success: true, meta: { changes: 0 } };
          }
          if (sql.startsWith("INSERT INTO regi_job_events")) {
            if (sql.includes("'created'")) {
              const [event_id, job_id, created_at] = values;
              events.push({ event_id, job_id, event_type: "created", details_json: "{}", created_at });
            } else {
              const [event_id, job_id, event_type, details_json, created_at] = values;
              events.push({ event_id, job_id, event_type, details_json, created_at });
            }
            return { success: true, meta: { changes: 1 } };
          }
          return { success: true, meta: { changes: 0 } };
        }
      };
      return statement;
    },
    async batch(statements) {
      // Model D1's sequential atomic batch for the tested approval update + event append.
      const snapshot = new Map([...jobs].map(([key, value]) => [key, { ...value }]));
      const eventCount = events.length;
      const results = [];
      let previousChanges = null;
      for (const statement of statements) {
        if (statement.sql.includes("changes() = 1") && previousChanges !== 1) {
          results.push({ success: true, meta: { changes: 0 } });
          continue;
        }
        const result = await statement.run();
        results.push(result);
        previousChanges = result.meta?.changes ?? null;
        if (!result.success) {
          jobs.clear();
          for (const [key, value] of snapshot) jobs.set(key, value);
          events.splice(eventCount);
          break;
        }
      }
      return results;
    }
  };
  return { db, jobs, events };
}

const env = store => ({ REGI_OWNER_TOKEN: token, REGI_DB: store.db });
const task = (scope = "internal") => ({
  title: "Revisar oportunidades",
  scope,
  steps: [{ id: "research", title: "Analizar fuentes públicas" }]
});

test("jobs endpoint requires owner authentication", async () => {
  const store = jobsDb();
  const res = await worker.fetch(req("/api/jobs", "GET", undefined, false), env(store));
  assert.equal(res.status, 401);
});

test("owner can create and list an internal queued job", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const body = await created.json();
  assert.equal(created.status, 201);
  assert.equal(body.job.scope, "internal");
  assert.equal(body.job.approval, "not_required");
  assert.equal(body.job.status, "queued");
  assert.equal(store.events.length, 1);
  const listed = await worker.fetch(req("/api/jobs"), env(store));
  assert.equal(listed.status, 200);
  assert.equal((await listed.json()).jobs.length, 1);
});

test("external job remains queued pending owner approval", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task("external")), env(store));
  const body = await created.json();
  assert.equal(created.status, 201);
  assert.equal(body.job.status, "queued");
  assert.equal(body.job.approval, "pending");
  const row = store.jobs.get(body.job.id);
  assert.equal(row.status, "queued");
});

test("owner approval records decision but does not execute external job", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task("external")), env(store));
  const body = await created.json();
  const approved = await worker.fetch(req("/api/jobs/" + body.job.id + "/approve", "POST", { decision: "approved" }), env(store));
  const approval = await approved.json();
  assert.equal(approved.status, 200);
  assert.equal(approval.approval, "approved");
  assert.equal(approval.status, "queued");
  assert.equal(store.jobs.get(body.job.id).status, "queued");
  assert.equal(store.events.at(-1).event_type, "owner_approval_approved");
});

test("owner can reject an external job and it is cancelled", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task("external")), env(store));
  const id = (await created.json()).job.id;
  const rejected = await worker.fetch(req("/api/jobs/" + id + "/approve", "POST", { decision: "rejected" }), env(store));
  const body = await rejected.json();
  assert.equal(rejected.status, 200);
  assert.equal(body.status, "cancelled");
  assert.equal(store.jobs.get(id).approval, "rejected");
});

test("job payload rejects credential-like fields", async () => {
  const store = jobsDb();
  const payload = { ...task(), metadata: { accessToken: "must-not-store" } };
  const res = await worker.fetch(req("/api/jobs", "POST", payload), env(store));
  assert.equal(res.status, 400);
  assert.equal((await res.json()).error, "sensitive_fields_blocked");
  assert.equal(store.jobs.size, 0);
});

test("job payload rejects malformed steps and unknown fields", async () => {
  const store = jobsDb();
  const noSteps = await worker.fetch(req("/api/jobs", "POST", { title: "Empty", steps: [] }), env(store));
  assert.equal(noSteps.status, 400);
  const unknown = await worker.fetch(req("/api/jobs", "POST", { ...task(), command: "run shell" }), env(store));
  assert.equal(unknown.status, 400);
  assert.equal(store.jobs.size, 0);
});

test("job detail returns payload and append-only event history", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const id = (await created.json()).job.id;
  const detail = await worker.fetch(req("/api/jobs/" + id), env(store));
  const body = await detail.json();
  assert.equal(detail.status, 200);
  assert.equal(body.job.payload.steps[0].id, "research");
  assert.equal(body.job.events[0].event_type, "created");
});

test("unknown job returns 404", async () => {
  const store = jobsDb();
  const res = await worker.fetch(req("/api/jobs/00000000-0000-4000-8000-000000000000"), env(store));
  assert.equal(res.status, 404);
});

test("oversized job body is rejected without Content-Length", async () => {
  const store = jobsDb();
  const request = new Request(base + "/api/jobs", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify({ title: "Oversized", steps: [{ title: "x" }], metadata: { note: "x".repeat(20 * 1024) } })
  });
  const res = await worker.fetch(request, env(store));
  assert.equal(res.status, 413);
  assert.equal((await res.json()).error, "job_payload_too_large");
  assert.equal(store.jobs.size, 0);
});

test("approval fails closed when the audit event is not recorded", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task("external")), env(store));
  const id = (await created.json()).job.id;
  const originalBatch = store.db.batch.bind(store.db);
  store.db.batch = async statements => {
    const results = await originalBatch(statements);
    return [results[0], { success: true, meta: { changes: 0 } }];
  };
  const response = await worker.fetch(req("/api/jobs/" + id + "/approve", "POST", { decision: "approved" }), env(store));
  assert.equal(response.status, 503);
  assert.equal((await response.json()).error, "job_audit_event_not_recorded");
});

test("approval audit insert is guarded by the immediately preceding successful update", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task("external")), env(store));
  const id = (await created.json()).job.id;
  const originalPrepare = store.db.prepare.bind(store.db);
  const statements = [];
  store.db.prepare = sql => {
    if (sql.includes("INSERT INTO regi_job_events") && sql.includes("SELECT ?, job_id, ?") && sql.includes("changes() = 1")) statements.push(sql);
    return originalPrepare(sql);
  };
  const response = await worker.fetch(req("/api/jobs/" + id + "/approve", "POST", { decision: "approved" }), env(store));
  assert.equal(response.status, 200);
  assert.equal(statements.length, 1);
  assert.match(statements[0], /WHERE changes\(\) = 1 AND job_id = \? AND revision = \?/);
});
