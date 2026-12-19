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
          if (sql.includes("FROM regi_jobs WHERE job_id = ?")) {
            const row = jobs.get(values[0]);
            return row ? { ...row } : null;
          }
          return null;
        },
        async all() {
          if (sql.includes("FROM regi_jobs")) {
            let rows=[...jobs.values()];
            if(sql.includes("WHERE updated_at < ? OR")){
              const [before1,before2,beforeId,limit]=values;
              rows=rows.filter(row=>row.updated_at<before1||(row.updated_at===before2&&row.job_id<beforeId));
              rows.sort((a,b)=>b.updated_at.localeCompare(a.updated_at)||b.job_id.localeCompare(a.job_id));
              rows=rows.slice(0,limit);
            }else if(sql.includes("ORDER BY updated_at DESC")){
              rows.sort((a,b)=>b.updated_at.localeCompare(a.updated_at)||b.job_id.localeCompare(a.job_id));
              rows=rows.slice(0,values[0]);
            }
            return { results: rows.map(({ payload_json, ...row }) => ({ ...row, source_task_id: (() => { try { return JSON.parse(payload_json||"{}").metadata?.sourceTaskId || null; } catch { return null; } })() })) };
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
          if (sql.startsWith("UPDATE regi_jobs SET status")) {
            const [status, updated_at, job_id, expected_revision, previous_status] = values;
            const row = jobs.get(job_id);
            if (!row || row.revision !== expected_revision || row.status !== previous_status) {
              return { success: true, meta: { changes: 0 } };
            }
            jobs.set(job_id, { ...row, status, updated_at, revision: row.revision + 1 });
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
            let event_id, event_type, details_json, created_at, job_id, revision;
            if (values.length === 6) {
              [event_id, event_type, details_json, created_at, job_id, revision] = values;
            } else {
              [event_id, event_type, created_at, job_id, revision] = values;
              details_json = "{}";
            }
            const row = jobs.get(job_id);
            if (row && row.revision === revision) {
              events.push({ event_id, job_id, event_type, details_json, created_at });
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
  const listedBody = await listed.json();
  assert.equal(listedBody.jobs.length, 1);
  assert.equal(listedBody.jobs[0].source_task_id, null);
});

test("cloud queue list returns stable bounded pages without skipping equal timestamps",async()=>{
 const store=jobsDb();
 for(const sourceTaskId of ["page-a","page-b","page-c"]){
  const response=await worker.fetch(req("/api/jobs","POST",{...task(),metadata:{sourceTaskId}}),env(store));
  assert.equal(response.status,201);
 }
 const first=await worker.fetch(req("/api/jobs?limit=2"),env(store));
 const firstBody=await first.json();
 assert.equal(first.status,200);assert.equal(firstBody.jobs.length,2);assert.equal(firstBody.hasMore,true);
 assert.ok(firstBody.nextCursor.beforeUpdatedAt);assert.ok(firstBody.nextCursor.beforeJobId);
 const cursor=new URLSearchParams(firstBody.nextCursor);
 const second=await worker.fetch(req("/api/jobs?limit=2&beforeUpdatedAt="+encodeURIComponent(firstBody.nextCursor.beforeUpdatedAt)+"&beforeJobId="+encodeURIComponent(firstBody.nextCursor.beforeJobId)),env(store));
 const secondBody=await second.json();
 assert.equal(second.status,200);assert.equal(secondBody.jobs.length,1);assert.equal(secondBody.hasMore,false);
 assert.equal(new Set([...firstBody.jobs,...secondBody.jobs].map(job=>job.job_id)).size,3);
 assert.ok([...firstBody.jobs,...secondBody.jobs].every(job=>/^page-[abc]$/.test(job.source_task_id)));
});

test("cloud queue list rejects malformed and excessive pagination parameters",async()=>{
 const store=jobsDb();
 for(const query of ["/api/jobs?limit=0","/api/jobs?limit=101","/api/jobs?beforeJobId=00000000-0000-4000-8000-000000000001","/api/jobs?limit=nope"]){
  const response=await worker.fetch(req(query),env(store));
  assert.equal(response.status,400);
  assert.equal((await response.json()).error,"invalid_job_list_cursor");
 }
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

test("job payload rejects private and signing key fields", async () => {
  for (const field of ["privateKey", "signing_key"]) {
    const store = jobsDb();
    const res = await worker.fetch(req("/api/jobs", "POST", {
      ...task(), metadata: { [field]: "must-not-store" }
    }), env(store));
    assert.equal(res.status, 400);
    assert.equal((await res.json()).error, "sensitive_fields_blocked");
    assert.equal(store.jobs.size, 0);
  }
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

test("job control requires owner authentication and POST", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const id = (await created.json()).job.id;
  const unauthenticated = await worker.fetch(req("/api/jobs/" + id + "/control", "POST", {
    action: "pause", expectedRevision: 1
  }, false), env(store));
  assert.equal(unauthenticated.status, 401);
  const wrongMethod = await worker.fetch(req("/api/jobs/" + id + "/control", "GET"), env(store));
  assert.equal(wrongMethod.status, 405);
  assert.equal(store.jobs.get(id).status, "queued");
});

test("owner can pause and resume an internal job with revisioned audit events", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const id = (await created.json()).job.id;
  const paused = await worker.fetch(req("/api/jobs/" + id + "/control", "POST", {
    action: "pause", expectedRevision: 1
  }), env(store));
  const pausedBody = await paused.json();
  assert.equal(paused.status, 200);
  assert.equal(pausedBody.status, "paused");
  assert.equal(pausedBody.revision, 2);
  assert.equal(store.events.at(-1).event_type, "owner_pause");
  assert.equal(JSON.parse(store.events.at(-1).details_json).executionStarted, false);

  const resumed = await worker.fetch(req("/api/jobs/" + id + "/control", "POST", {
    action: "resume", expectedRevision: 2
  }), env(store));
  assert.equal(resumed.status, 200);
  assert.equal((await resumed.json()).status, "queued");
  assert.equal(store.jobs.get(id).revision, 3);
});

test("owner can cancel a queued job but cannot mark it running or completed", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const id = (await created.json()).job.id;
  const forbidden = await worker.fetch(req("/api/jobs/" + id + "/control", "POST", {
    action: "complete", expectedRevision: 1
  }), env(store));
  assert.equal(forbidden.status, 400);
  const cancelled = await worker.fetch(req("/api/jobs/" + id + "/control", "POST", {
    action: "cancel", expectedRevision: 1
  }), env(store));
  assert.equal(cancelled.status, 200);
  assert.equal((await cancelled.json()).status, "cancelled");
  assert.equal(store.jobs.get(id).status, "cancelled");
});

test("external job cannot be resumed until owner approval is recorded", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task("external")), env(store));
  const id = (await created.json()).job.id;
  await worker.fetch(req("/api/jobs/" + id + "/control", "POST", {
    action: "pause", expectedRevision: 1
  }), env(store));
  const resume = await worker.fetch(req("/api/jobs/" + id + "/control", "POST", {
    action: "resume", expectedRevision: 2
  }), env(store));
  assert.equal(resume.status, 403);
  assert.equal((await resume.json()).error, "owner_approval_required");
  assert.equal(store.jobs.get(id).status, "paused");
});

test("job control rejects stale revisions and malformed actions", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const id = (await created.json()).job.id;
  const stale = await worker.fetch(req("/api/jobs/" + id + "/control", "POST", {
    action: "pause", expectedRevision: 99
  }), env(store));
  assert.equal(stale.status, 409);
  assert.equal((await stale.json()).error, "job_revision_conflict");
  const invalid = await worker.fetch(req("/api/jobs/" + id + "/control", "POST", {
    action: "execute", expectedRevision: 1
  }), env(store));
  assert.equal(invalid.status, 400);
  assert.equal(store.jobs.get(id).status, "queued");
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

test("chunked oversized job body is cancelled before D1 state changes", async () => {
  const store = jobsDb();
  let cancelled = false;
  const stream = new ReadableStream({
    start(controller) { controller.enqueue(new TextEncoder().encode(JSON.stringify({
      title: "Oversized", steps: [{ title: "x" }], metadata: { note: "x".repeat(20 * 1024) }
    }))); },
    cancel() { cancelled = true; }
  });
  const request = new Request(base + "/api/jobs", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: stream,
    duplex: "half"
  });
  const response = await worker.fetch(request, env(store));
  assert.equal(response.status, 413);
  assert.equal((await response.json()).error, "job_payload_too_large");
  assert.equal(store.jobs.size, 0);
  assert.equal(cancelled, true);
  assert.equal(request.body.locked, false);
});

test("job payload rejects invalid UTF-8 before storing anything", async () => {
  const store = jobsDb();
  const stream = new ReadableStream({
    start(controller) { controller.enqueue(new Uint8Array([0xc3, 0x28])); controller.close(); }
  });
  const request = new Request(base + "/api/jobs", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: stream,
    duplex: "half"
  });
  const response = await worker.fetch(request, env(store));
  assert.equal(response.status, 400);
  assert.equal((await response.json()).error, "invalid_json");
  assert.equal(store.jobs.size, 0);
});


test("chunked oversized job-control body is cancelled before D1 state changes and releases its stream lock", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const id = (await created.json()).job.id;
  let cancelled = false;
  const stream = new ReadableStream({
    start(controller) { controller.enqueue(new TextEncoder().encode("x".repeat(5 * 1024))); },
    cancel() { cancelled = true; }
  });
  const request = new Request(base + "/api/jobs/" + id + "/control", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: stream,
    duplex: "half"
  });
  const response = await worker.fetch(request, env(store));
  assert.equal(response.status, 413);
  assert.equal((await response.json()).error, "job_payload_too_large");
  assert.equal(store.jobs.get(id).status, "queued");
  assert.equal(cancelled, true);
  assert.doesNotThrow(() => request.body.getReader().releaseLock());
});

test("job-control body rejects invalid UTF-8 before any state change", async () => {
  const store = jobsDb();
  const created = await worker.fetch(req("/api/jobs", "POST", task()), env(store));
  const id = (await created.json()).job.id;
  const stream = new ReadableStream({
    start(controller) { controller.enqueue(new Uint8Array([0xc3, 0x28])); controller.close(); }
  });
  const request = new Request(base + "/api/jobs/" + id + "/control", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: stream,
    duplex: "half"
  });
  const response = await worker.fetch(request, env(store));
  assert.equal(response.status, 400);
  assert.equal((await response.json()).error, "invalid_json");
  assert.equal(store.jobs.get(id).status, "queued");
});

test("AI chat rejects oversized chunked request bodies before provider access", async () => {
  const store = jobsDb();
  let cancelled = false;
  const stream = new ReadableStream({
    start(controller) { controller.enqueue(new TextEncoder().encode(JSON.stringify({provider:"gemini",message:"x".repeat(20*1024)}))); },
    cancel() { cancelled = true; }
  });
  const request = new Request(base + "/api/ai/chat", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: stream,
    duplex: "half"
  });
  const response = await worker.fetch(request, { ...env(store), GEMINI_API_KEY: "test-key" });
  assert.equal(response.status, 413);
  assert.equal((await response.json()).error, "message_payload_too_large");
  assert.equal(cancelled, true);
  assert.equal(request.body.locked, false);
});

test("AI chat rejects malformed UTF-8 before provider access", async () => {
  const store = jobsDb();
  const stream = new ReadableStream({
    start(controller) { controller.enqueue(new Uint8Array([0xc3, 0x28])); controller.close(); }
  });
  const request = new Request(base + "/api/ai/chat", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: stream,
    duplex: "half"
  });
  const response = await worker.fetch(request, { ...env(store), GEMINI_API_KEY: "test-key" });
  assert.equal(response.status, 400);
  assert.equal((await response.json()).error, "invalid_json");
  assert.equal(request.body.locked, false);
});



test("AI gateway stays server-side disabled by default and never contacts Gemini",async()=>{
 const store=jobsDb();
 const originalFetch=globalThis.fetch;
 let providerCalls=0;
 globalThis.fetch=async()=>{providerCalls++;throw new Error("Provider must not be contacted");};
 try {
  const response=await worker.fetch(req("/api/ai/chat","POST",{provider:"gemini",message:"Prepara un resumen."}),{...env(store),GEMINI_API_KEY:"configured-test-key"});
  const body=await response.json();
  assert.equal(response.status,403);
  assert.equal(body.error,"zero_cost_provider_not_verified");
  assert.match(body.message,/coste cero/);
  assert.equal(providerCalls,0);
 } finally {
  globalThis.fetch=originalFetch;
 }
});

test("AI status reports the server-side default-off execution gate",async()=>{
 const store=jobsDb();
 const response=await worker.fetch(req("/api/ai/status"),{...env(store),GEMINI_API_KEY:"configured-test-key"});
 const body=await response.json();
 assert.equal(response.status,200);
 assert.equal(body.providers.gemini,true);
 assert.equal(body.aiExecutionEnabled,false);
});

test("AI gateway remains blocked unless the explicit zero-cost server flag is true",async()=>{
 const store=jobsDb();
 const response=await worker.fetch(req("/api/ai/chat","POST",{provider:"gemini",message:"No llamar al proveedor."}),{...env(store),GEMINI_API_KEY:"configured-test-key",REGI_AI_ZERO_COST_CONFIRMED:"false"});
 assert.equal(response.status,403);
 assert.equal((await response.json()).error,"zero_cost_provider_not_verified");
});
