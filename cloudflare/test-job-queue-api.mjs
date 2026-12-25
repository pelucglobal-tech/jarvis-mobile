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
        bind(...args) { values = args; return statement; },
        async first() {
          if (sql.includes("json_extract(payload_json")) {
            for (const row of jobs.values()) {
              try {
                if (JSON.parse(row.payload_json)?.metadata?.sourceTaskId === values[0]) return { ...row };
              } catch {}
            }
            return null;
          }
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
          if (sql.startsWith("UPDATE regi_jobs SET status = ?")) {
            const [next_status, updated_at, job_id, expected_status, expected_revision] = values;
            const row = jobs.get(job_id);
            if (!row || row.scope !== "internal" || row.status !== expected_status || row.revision !== expected_revision) {
              return { success: true, meta: { changes: 0 } };
            }
            jobs.set(job_id, { ...row, status: next_status, updated_at, revision: row.revision + 1 });
            return { success: true, meta: { changes: 1 } };
          }
          if (sql.includes("owner_job_") && sql.includes("SELECT ?, job_id")) {
            const [event_id, event_type, details_json, created_at, select_job_id, status, revision] = values;
            const row = jobs.get(select_job_id);
            if (row && row.status === status && row.revision === revision) {
              events.push({ event_id, job_id: select_job_id, event_type, details_json, created_at });
              return { success: true, meta: { changes: 1 } };
            }
            return { success: true, meta: { changes: 0 } };
          }
          if (sql.startsWith("UPDATE regi_jobs SET status = 'cancelled'")) {
            const [updated_at, job_id, expected_status, expected_revision] = values;
            const row = jobs.get(job_id);
            if (!row || row.scope !== "internal" || row.status !== expected_status ||
                !["queued", "paused"].includes(row.status) || row.revision !== expected_revision) {
              return { success: true, meta: { changes: 0 } };
            }
            jobs.set(job_id, { ...row, status: "cancelled", updated_at, revision: row.revision + 1 });
            return { success: true, meta: { changes: 1 } };
          }
          if (sql.includes("owner_cancelled_internal_job") && sql.includes("SELECT ?, job_id")) {
            const [event_id, details_json, created_at, job_id, revision] = values;
            const row = jobs.get(job_id);
            if (row && row.status === "cancelled" && row.revision === revision) {
              events.push({ event_id, job_id, event_type: "owner_cancelled_internal_job", details_json, created_at });
              return { success: true, meta: { changes: 1 } };
            }
            return { success: true, meta: { changes: 0 } };
          }
          if (sql.startsWith("UPDATE regi_jobs SET status = 'paused'")) {
            const [updated_at, job_id, expected_revision, expected_updated_at] = values;
            const row = jobs.get(job_id);
            if (!row || row.scope !== "internal" || row.status !== "running" ||
                row.revision !== expected_revision || row.updated_at !== expected_updated_at) {
              return { success: true, meta: { changes: 0 } };
            }
            jobs.set(job_id, { ...row, status: "paused", updated_at, revision: row.revision + 1 });
            return { success: true, meta: { changes: 1 } };
          }
          if (sql.includes("owner_recovered_stale_running") && sql.includes("SELECT ?, job_id")) {
            const [event_id, details_json, created_at, job_id, revision] = values;
            const row = jobs.get(job_id);
            if (row && row.status === "paused" && row.revision === revision) {
              events.push({ event_id, job_id, event_type: "owner_recovered_stale_running", details_json, created_at });
              return { success: true, meta: { changes: 1 } };
            }
            return { success: true, meta: { changes: 0 } };
          }
          if (sql.startsWith("INSERT INTO regi_jobs")) {
            const [job_id, title, scope, approval, payload_json, created_at, updated_at] = values;
            if (jobs.has(job_id)) return { success: false, meta: { changes: 0 } };
            const sourceTaskId = JSON.parse(payload_json)?.metadata?.sourceTaskId;
            if (sourceTaskId && [...jobs.values()].some(row => {
              try { return JSON.parse(row.payload_json)?.metadata?.sourceTaskId === sourceTaskId; } catch { return false; }
            })) return { success: false, meta: { changes: 0 } };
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
      for (const statement of statements) {
        const result = await statement.run();
        results.push(result);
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


test("copying the same local source task twice reuses the existing cloud job", async () => {
  const store = jobsDb();
  const payload = { ...task(), metadata: { sourceTaskId: "android-task-42" } };
  const first = await worker.fetch(req("/api/jobs", "POST", payload), env(store));
  const firstBody = await first.json();
  assert.equal(first.status, 201);
  assert.equal(firstBody.duplicate, undefined);
  const second = await worker.fetch(req("/api/jobs", "POST", payload), env(store));
  const secondBody = await second.json();
  assert.equal(second.status, 200);
  assert.equal(secondBody.duplicate, true);
  assert.equal(secondBody.job.id, firstBody.job.id);
  assert.equal(store.jobs.size, 1);
  assert.equal(store.events.length, 1);
});


test("sourceTaskId must be a non-empty bounded string", async () => {
  for (const sourceTaskId of [42, "", "bad value with spaces", "x".repeat(121)]) {
    const store = jobsDb();
    const res = await worker.fetch(req("/api/jobs", "POST", {
      ...task(), metadata: { sourceTaskId }
    }), env(store));
    assert.equal(res.status, 400);
    assert.equal((await res.json()).error, "invalid_source_task_id");
    assert.equal(store.jobs.size, 0);
  }
});

test("concurrent duplicate insert race returns the winner instead of a server error", async () => {
  const store = jobsDb();
  const originalBatch = store.db.batch;
  store.db.batch = async statements => {
    const [insertJob] = statements;
    const values = insertJob._values;
    // Simulate another device winning the unique sourceTaskId insert after
    // this request's initial lookup but before its D1 batch commits.
    const sourceTaskId = "shared-device-task-9";
    const jobId = "00000000-0000-4000-8000-000000000009";
    const timestamp = "2026-12-24T22:30:00.000Z";
    store.jobs.set(jobId, {
      job_id: jobId, title: "Ganador de la otra sesión", scope: "internal",
      status: "queued", approval: "not_required",
      payload_json: JSON.stringify({ metadata: { sourceTaskId }, steps: [] }),
      revision: 1, created_at: timestamp, updated_at: timestamp
    });
    store.events.push({ event_id: "event-race", job_id: jobId, event_type: "created",
      details_json: "{}", created_at: timestamp });
    throw new Error("UNIQUE constraint failed: idx_regi_jobs_source_task_id");
  };
  const res = await worker.fetch(req("/api/jobs", "POST", {
    ...task(), metadata: { sourceTaskId: "shared-device-task-9" }
  }), env(store));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.duplicate, true);
  assert.equal(body.job.id, "00000000-0000-4000-8000-000000000009");
  assert.equal(store.jobs.size, 1);
  store.db.batch = originalBatch;
});




test("owner controls queued internal jobs with revision checks and event history", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const id = (await created.json()).job.id;
  const paused = await worker.fetch(req("/api/jobs/" + id + "/control", "POST", { action: "pause", expectedRevision: 1 }), env(store));
  assert.equal(paused.status, 200);
  assert.deepEqual(await paused.json(), { ok: true, jobId: id, action: "pause", status: "paused", revision: 2, automaticExecution: false });
  const cancelled = await worker.fetch(req("/api/jobs/" + id + "/control", "POST", { action: "cancel", expectedRevision: 2 }), env(store));
  assert.equal(cancelled.status, 200);
  assert.equal((await cancelled.json()).status, "cancelled");
  assert.deepEqual(store.events.slice(-2).map(event => event.event_type), ["owner_job_pause", "owner_job_cancel"]);
});

test("owner controls resume and retry only their allowed internal states", async () => {
  const store = jobsDb();
  const pausedJob = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const pausedId = (await pausedJob.json()).job.id;
  store.jobs.set(pausedId, { ...store.jobs.get(pausedId), status: "paused", revision: 2 });
  const resumed = await worker.fetch(req("/api/jobs/" + pausedId + "/control", "POST", { action: "resume", expectedRevision: 2 }), env(store));
  assert.equal(resumed.status, 200);
  assert.equal((await resumed.json()).status, "queued");
  const failedJob = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const failedId = (await failedJob.json()).job.id;
  store.jobs.set(failedId, { ...store.jobs.get(failedId), status: "failed", revision: 2 });
  const retried = await worker.fetch(req("/api/jobs/" + failedId + "/control", "POST", { action: "retry", expectedRevision: 2 }), env(store));
  assert.equal(retried.status, 200);
  assert.equal((await retried.json()).status, "queued");
});

test("job controls reject stale revisions, running jobs, external jobs and unauthenticated callers", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const id = (await created.json()).job.id;
  const stale = await worker.fetch(req("/api/jobs/" + id + "/control", "POST", { action: "pause", expectedRevision: 9 }), env(store));
  assert.equal(stale.status, 409);
  assert.equal((await stale.json()).error, "job_revision_conflict");
  store.jobs.set(id, { ...store.jobs.get(id), status: "running" });
  const running = await worker.fetch(req("/api/jobs/" + id + "/control", "POST", { action: "cancel", expectedRevision: 1 }), env(store));
  assert.equal(running.status, 409);
  const external = await worker.fetch(req("/api/jobs", "POST", task("external")), env(store));
  const externalId = (await external.json()).job.id;
  const externalControl = await worker.fetch(req("/api/jobs/" + externalId + "/control", "POST", { action: "cancel", expectedRevision: 1 }), env(store));
  assert.equal(externalControl.status, 409);
  const unauth = await worker.fetch(req("/api/jobs/" + id + "/control", "POST", { action: "pause", expectedRevision: 1 }, false), env(store));
  assert.equal(unauth.status, 401);
});

test("owner can cancel a queued internal job before it executes", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const id = (await created.json()).job.id;
  const cancelled = await worker.fetch(req("/api/jobs/" + id + "/cancel", "POST", {}), env(store));
  const body = await cancelled.json();
  assert.equal(cancelled.status, 200);
  assert.equal(body.status, "cancelled");
  assert.equal(body.automaticRetry, false);
  assert.equal(store.jobs.get(id).status, "cancelled");
  assert.equal(store.events.at(-1).event_type, "owner_cancelled_internal_job");
});

test("owner can cancel a paused internal job but cannot cancel running or external jobs", async () => {
  const store = jobsDb();
  const queued = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const queuedId = (await queued.json()).job.id;
  const queuedRow = store.jobs.get(queuedId);
  store.jobs.set(queuedId, { ...queuedRow, status: "paused", revision: 2 });
  const pausedCancel = await worker.fetch(req("/api/jobs/" + queuedId + "/cancel", "POST", {}), env(store));
  assert.equal(pausedCancel.status, 200);
  const running = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const runningId = (await running.json()).job.id;
  store.jobs.set(runningId, { ...store.jobs.get(runningId), status: "running" });
  const runningCancel = await worker.fetch(req("/api/jobs/" + runningId + "/cancel", "POST", {}), env(store));
  assert.equal(runningCancel.status, 409);
  assert.equal((await runningCancel.json()).error, "job_not_cancellable");
  const external = await worker.fetch(req("/api/jobs", "POST", task("external")), env(store));
  const externalId = (await external.json()).job.id;
  const externalCancel = await worker.fetch(req("/api/jobs/" + externalId + "/cancel", "POST", {}), env(store));
  assert.equal(externalCancel.status, 409);
  assert.equal(store.jobs.get(externalId).status, "queued");
});

test("internal job cancellation requires owner authentication", async () => {
  const store = jobsDb();
  const response = await worker.fetch(req("/api/jobs/00000000-0000-4000-8000-000000000001/cancel", "POST", {}, false), env(store));
  assert.equal(response.status, 401);
});

test("owner can safely recover a stale running job by pausing it for review", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const id = (await created.json()).job.id;
  const row = store.jobs.get(id);
  store.jobs.set(id, { ...row, status: "running", revision: 2, updated_at: "2020-01-01T00:00:00.000Z" });
  const recovered = await worker.fetch(req("/api/jobs/" + id + "/recover", "POST", {}), env(store));
  const body = await recovered.json();
  assert.equal(recovered.status, 200);
  assert.equal(body.status, "paused");
  assert.equal(body.automaticRetry, false);
  assert.equal(store.jobs.get(id).status, "paused");
  assert.equal(store.events.at(-1).event_type, "owner_recovered_stale_running");
});

test("stale job recovery refuses fresh running work", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const id = (await created.json()).job.id;
  const row = store.jobs.get(id);
  store.jobs.set(id, { ...row, status: "running", revision: 2, updated_at: new Date().toISOString() });
  const recovered = await worker.fetch(req("/api/jobs/" + id + "/recover", "POST", {}), env(store));
  assert.equal(recovered.status, 409);
  assert.equal((await recovered.json()).error, "job_not_stale");
  assert.equal(store.jobs.get(id).status, "running");
});

test("stale job recovery requires owner authentication", async () => {
  const store = jobsDb();
  const recovered = await worker.fetch(req("/api/jobs/00000000-0000-4000-8000-000000000001/recover", "POST", {}, false), env(store));
  assert.equal(recovered.status, 401);
});


test("queue API computes stale-running state using server time and only for internal jobs", async () => {
  const store = jobsDb();
  const old = "00000000-0000-4000-8000-000000000101";
  const recent = "00000000-0000-4000-8000-000000000102";
  const external = "00000000-0000-4000-8000-000000000103";
  const invalidDate = "00000000-0000-4000-8000-000000000104";
  store.jobs.set(old, { job_id: old, title: "Antigua", scope: "internal", status: "running",
    approval: "not_required", revision: 1, created_at: "2020-01-01T00:00:00.000Z",
    updated_at: "2020-01-01T00:00:00.000Z", payload_json: "{}" });
  store.jobs.set(recent, { job_id: recent, title: "Reciente", scope: "internal", status: "running",
    approval: "not_required", revision: 1, created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(), payload_json: "{}" });
  store.jobs.set(external, { job_id: external, title: "Externa", scope: "external", status: "running",
    approval: "pending", revision: 1, created_at: "2020-01-01T00:00:00.000Z",
    updated_at: "2020-01-01T00:00:00.000Z", payload_json: "{}" });
  store.jobs.set(invalidDate, { job_id: invalidDate, title: "Fecha inválida", scope: "internal", status: "running",
    approval: "not_required", revision: 1, created_at: "invalid", updated_at: "invalid", payload_json: "{}" });
  const response = await worker.fetch(req("/api/jobs"), env(store));
  assert.equal(response.status, 200);
  const jobs = (await response.json()).jobs;
  assert.equal(jobs.find(job => job.job_id === old).staleRunning, true);
  assert.equal(jobs.find(job => job.job_id === recent).staleRunning, false);
  assert.equal(jobs.find(job => job.job_id === external).staleRunning, false);
  assert.equal(jobs.find(job => job.job_id === invalidDate).staleRunning, false);
});
