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
    revision: 3, data_json: JSON.stringify({ schemaVersion: 1, categories: { tasks: [{ id: "T-1" }] } }), updated_at: "2026-12-13T00:00:00Z"
  })));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.revision, 3);
  assert.equal(body.data.categories.tasks[0].id, "T-1");
});

test("owner can write snapshot with expected revision", async () => {
  const db = stateDb();
  const res = await worker.fetch(request("PUT", { expectedRevision: 0, data: { schemaVersion: 1, categories: { tasks: [] } } }), env(db));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.revision, 1);
});

test("stale revision is rejected", async () => {
  const res = await worker.fetch(request("PUT", { expectedRevision: 7, data: { schemaVersion: 1, categories: { tasks: [] } } }), env(stateDb()));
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
    data_json: JSON.stringify({ schemaVersion: 1, categories: { tasks: [{ secret: "must-not-leak" }] } }),
    updated_at: "2026-12-13T00:00:00Z"
  })));
  assert.equal(res.status, 500);
  assert.equal((await res.json()).error, "sync_state_invalid");
});

test("stored sync state with invalid revision is rejected on read", async () => {
  const res = await worker.fetch(request(), env(stateDb({
    revision: -1, data_json: JSON.stringify({ schemaVersion: 1, categories: { tasks: [] } }), updated_at: "2026-12-13T00:00:00Z"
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

test("owner can exchange the permanent token for a short-lived session", async () => {
  const login = new Request("https://regi-api.pelucglobal.workers.dev/api/auth/session", {
    method: "POST",
    headers: { Authorization: "Bearer " + token }
  });
  const res = await worker.fetch(login, env(stateDb()));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.ok, true);
  assert.equal(body.tokenType, "Bearer");
  assert.equal(body.expiresIn, 900);
  assert.equal(typeof body.accessToken, "string");
  assert.ok(body.accessToken.length > 32);
});

test("temporary owner session can read D1 state", async () => {
  const login = new Request("https://regi-api.pelucglobal.workers.dev/api/auth/session", {
    method: "POST",
    headers: { Authorization: "Bearer " + token }
  });
  const loginRes = await worker.fetch(login, env(stateDb()));
  const { accessToken } = await loginRes.json();
  const read = new Request("https://regi-api.pelucglobal.workers.dev/api/sync/state", {
    headers: { Authorization: "Bearer " + accessToken }
  });
  const res = await worker.fetch(read, env(stateDb({
    revision: 4, data_json: JSON.stringify({ schemaVersion: 1, categories: { tasks: [] } }), updated_at: "2026-12-14T00:00:00Z"
  })));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.revision, 4);
});

test("session endpoint rejects requests without owner token", async () => {
  const login = new Request("https://regi-api.pelucglobal.workers.dev/api/auth/session", { method: "POST" });
  const res = await worker.fetch(login, env(stateDb()));
  assert.equal(res.status, 401);
  assert.equal((await res.json()).error, "owner_authentication_required");
});

test("session endpoint rejects unsupported methods", async () => {
  const login = new Request("https://regi-api.pelucglobal.workers.dev/api/auth/session", {
    method: "GET",
    headers: { Authorization: "Bearer " + token }
  });
  const res = await worker.fetch(login, env(stateDb()));
  assert.equal(res.status, 405);
});

test("AI status remains protected by owner authentication", async () => {
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/ai/status");
  const res = await worker.fetch(req, env(stateDb()));
  assert.equal(res.status, 401);
  assert.equal((await res.json()).error, "owner_authentication_required");
});

test("AI chat remains protected by owner authentication", async () => {
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/ai/chat", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ provider: "gemini", message: "test" })
  });
  const res = await worker.fetch(req, env(stateDb()));
  assert.equal(res.status, 401);
  assert.equal((await res.json()).error, "owner_authentication_required");
});

test("disabled research endpoint still requires owner authentication", async () => {
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/research/scholar", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: "{}"
  });
  const res = await worker.fetch(req, env(stateDb()));
  assert.equal(res.status, 401);
  assert.equal((await res.json()).error, "owner_authentication_required");
});

test("empty D1 bootstrap row is exposed as a valid empty versioned snapshot", async () => {
  const res = await worker.fetch(request(), env(stateDb({
    revision: 0, data_json: "{}", updated_at: "2026-12-14T14:30:00Z"
  })));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.deepEqual(body.data, { schemaVersion: 1, categories: {} });
});

test("write rejects legacy unversioned snapshots", async () => {
  const res = await worker.fetch(request("PUT", { expectedRevision: 0, data: { tasks: [] } }), env(stateDb()));
  assert.equal(res.status, 400);
  assert.equal((await res.json()).error, "invalid_sync_snapshot");
});

test("write rejects unknown categories", async () => {
  const res = await worker.fetch(request("PUT", {
    expectedRevision: 0, data: { schemaVersion: 1, categories: { privateNotes: [] } }
  }), env(stateDb()));
  assert.equal(res.status, 400);
  assert.equal((await res.json()).error, "invalid_sync_snapshot");
});

test("read rejects malformed versioned snapshot", async () => {
  const res = await worker.fetch(request(), env(stateDb({
    revision: 1, data_json: JSON.stringify({ schemaVersion: 2, categories: {} }),
    updated_at: "2026-12-14T00:00:00Z"
  })));
  assert.equal(res.status, 500);
  assert.equal((await res.json()).error, "sync_state_invalid");
});
