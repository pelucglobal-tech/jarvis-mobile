import test from "node:test";
import assert from "node:assert/strict";
import worker from "./worker.js";

const token = "r".repeat(48);
const request = (method = "GET", body, auth = true) => new Request("https://regi-api.pelucglobal.workers.dev/api/sync/state", {
  method,
  headers: {
    ...(auth ? { Authorization: "Bearer " + token } : {}),
    ...(body ? { "Content-Type": "application/json" } : {})
  },
  ...(body ? { body: JSON.stringify(body) } : {})
});
const env = (db) => ({ REGI_OWNER_TOKEN: token, REGI_DB: db });
const stateDb = (state = { revision: 0, data_json: "{}", updated_at: "2026-12-13T00:00:00Z" }) => ({
  prepare(sql) {
    return {
      bind(...values) {
        return {
          async run() {
            if (sql.startsWith("UPDATE")) {
              const [serialized, expected] = values;
              if (state.revision !== expected) return { success: true, meta: { changes: 0 } };
              state = { ...state, revision: state.revision + 1, data_json: serialized, updated_at: "2026-12-13T01:00:00Z" };
              return { success: true, meta: { changes: 1 } };
            }
            return { success: true, meta: { changes: 1 } };
          }
        };
      },
      async first() { return { ...state }; }
    };
  }
});

test("sync disabled without D1 binding", async () => {
  const res = await worker.fetch(request(), { REGI_OWNER_TOKEN: token });
  assert.equal(res.status, 503);
  assert.equal((await res.json()).error, "cloud_sync_not_configured");
});

test("sync requires owner authentication", async () => {
  const res = await worker.fetch(request("GET", undefined, false), env(stateDb()));
  assert.equal(res.status, 401);
});

test("owner can read shared snapshot", async () => {
  const res = await worker.fetch(request(), env(stateDb({
    revision: 3, data_json: JSON.stringify({ tasks: [{ id: "T-1" }] }), updated_at: "2026-12-13T00:00:00Z"
  })));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.revision, 3);
  assert.equal(body.data.tasks[0].id, "T-1");
});

test("owner can write snapshot with expected revision", async () => {
  const db = stateDb();
  const res = await worker.fetch(request("PUT", { expectedRevision: 0, data: { tasks: [] } }), env(db));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.revision, 1);
});

test("stale revision is rejected", async () => {
  const res = await worker.fetch(request("PUT", { expectedRevision: 7, data: { tasks: [] } }), env(stateDb()));
  assert.equal(res.status, 409);
  assert.equal((await res.json()).error, "sync_revision_conflict");
});

test("credential-like fields are blocked", async () => {
  const res = await worker.fetch(request("PUT", { expectedRevision: 0, data: { profile: { apiKey: "do-not-store" } } }), env(stateDb()));
  assert.equal(res.status, 400);
  assert.equal((await res.json()).error, "sensitive_fields_blocked");
});

test("invalid payload is rejected", async () => {
  const res = await worker.fetch(request("PUT", { expectedRevision: -1, data: [] }), env(stateDb()));
  assert.equal(res.status, 400);
});


test("CORS preflight explicitly allows PUT sync writes", async () => {
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/sync/state", {
    method: "OPTIONS",
    headers: { Origin: "https://pelucglobal-tech.github.io" }
  });
  const res = await worker.fetch(req, { REGI_OWNER_TOKEN: token });
  assert.equal(res.status, 204);
  assert.match(res.headers.get("Access-Control-Allow-Methods") || "", /PUT/);
});

test("oversized sync body is rejected even without Content-Length", async () => {
  const huge = { expectedRevision: 0, data: { note: "x".repeat(210 * 1024) } };
  const res = await worker.fetch(request("PUT", huge), env(stateDb()));
  assert.equal(res.status, 413);
  assert.equal((await res.json()).error, "sync_payload_too_large");
});


test("stored sync state with sensitive fields is rejected on read", async () => {
  const res = await worker.fetch(request(), env(stateDb({
    revision: 1,
    data_json: JSON.stringify({ tasks: [{ secret: "must-not-leak" }] }),
    updated_at: "2026-12-13T00:00:00Z"
  })));
  assert.equal(res.status, 500);
  assert.equal((await res.json()).error, "sync_state_invalid");
});

test("stored sync state with invalid revision is rejected on read", async () => {
  const res = await worker.fetch(request(), env(stateDb({
    revision: -1, data_json: JSON.stringify({ tasks: [] }), updated_at: "2026-12-13T00:00:00Z"
  })));
  assert.equal(res.status, 500);
  assert.equal((await res.json()).error, "sync_state_corrupt");
});

test("stored sync state over the size limit is rejected on read", async () => {
  const res = await worker.fetch(request(), env(stateDb({
    revision: 1, data_json: JSON.stringify({ note: "x".repeat(210 * 1024) }), updated_at: "2026-12-13T00:00:00Z"
  })));
  assert.equal(res.status, 500);
  assert.equal((await res.json()).error, "sync_state_corrupt");
});
