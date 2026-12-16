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

test("maximum safe revision is rejected before D1 update", async () => {
  let updateCalls = 0;
  const db = {
    prepare(sql) {
      return {
        bind() {
          return {
            async run() { if (sql.startsWith("UPDATE")) updateCalls++; return { success: true, meta: { changes: 1 } }; },
            async first() { return { revision: 0, data_json: "{}", updated_at: "2026-12-15T00:00:00Z" }; }
          };
        }
      };
    }
  };
  const res = await worker.fetch(request("PUT", {
    expectedRevision: Number.MAX_SAFE_INTEGER,
    data: { schemaVersion: 1, categories: { tasks: [] } }
  }), env(db));
  assert.equal(res.status, 400);
  assert.equal((await res.json()).error, "invalid_sync_payload");
  assert.equal(updateCalls, 0);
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


const aiRequest = (body, auth = true, method = "POST") => new Request("https://regi-api.pelucglobal.workers.dev/api/ai/chat", {
  method,
  headers: {
    ...(auth ? { Authorization: "Bearer " + token } : {}),
    ...(body !== undefined ? { "Content-Type": "application/json" } : {})
  },
  ...(body !== undefined ? { body: typeof body === "string" ? body : JSON.stringify(body) } : {})
});

test("AI chat blocks non-Gemini providers before contacting any provider", async () => {
  const previousFetch = globalThis.fetch;
  let called = false;
  globalThis.fetch = async () => { called = true; throw new Error("provider must not be contacted"); };
  try {
    const res = await worker.fetch(aiRequest({ provider: "openai", message: "hello" }), {
      REGI_OWNER_TOKEN: token, GEMINI_API_KEY: "configured-test-key"
    });
    assert.equal(res.status, 403);
    assert.equal((await res.json()).error, "provider_blocked_by_free_only_policy");
    assert.equal(called, false);
  } finally {
    globalThis.fetch = previousFetch;
  }
});

test("AI chat rejects missing Gemini key without a provider request", async () => {
  const previousFetch = globalThis.fetch;
  let called = false;
  globalThis.fetch = async () => { called = true; throw new Error("provider must not be contacted"); };
  try {
    const res = await worker.fetch(aiRequest({ provider: "gemini", message: "hola" }), {
      REGI_OWNER_TOKEN: token
    });
    assert.equal(res.status, 409);
    assert.equal((await res.json()).error, "provider_not_configured");
    assert.equal(called, false);
  } finally {
    globalThis.fetch = previousFetch;
  }
});

test("AI chat sends an authenticated Gemini request and returns mocked output", async () => {
  const previousFetch = globalThis.fetch;
  let captured;
  globalThis.fetch = async (url, options) => {
    captured = { url: String(url), options };
    return new Response(JSON.stringify({
      model: "gemini-test-model",
      output_text: "Respuesta simulada de REGI."
    }), { status: 200, headers: { "Content-Type": "application/json" } });
  };
  try {
    const res = await worker.fetch(aiRequest({ provider: "gemini", message: "  prepara un resumen  " }), {
      REGI_OWNER_TOKEN: token, GEMINI_API_KEY: "mock-only-key"
    });
    const body = await res.json();
    assert.equal(res.status, 200);
    assert.equal(body.ok, true);
    assert.equal(body.result.provider, "gemini");
    assert.equal(body.result.model, "gemini-test-model");
    assert.equal(body.result.text, "Respuesta simulada de REGI.");
    assert.equal(captured.url, "https://generativelanguage.googleapis.com/v1beta/interactions");
    assert.equal(captured.options.method, "POST");
    assert.equal(captured.options.headers["x-goog-api-key"], "mock-only-key");
    const payload = JSON.parse(captured.options.body);
    assert.match(payload.input, /prepara un resumen/);
    assert.equal(payload.store, false);
    assert.equal(payload.generation_config.max_output_tokens, 800);
  } finally {
    globalThis.fetch = previousFetch;
  }
});

test("AI chat rejects malformed, empty, and oversized messages", async () => {
  const envWithKey = { REGI_OWNER_TOKEN: token, GEMINI_API_KEY: "mock-only-key" };
  const malformed = await worker.fetch(aiRequest("{not-json"), envWithKey);
  assert.equal(malformed.status, 400);
  const empty = await worker.fetch(aiRequest({ provider: "gemini", message: "  " }), envWithKey);
  assert.equal(empty.status, 400);
  const oversized = await worker.fetch(aiRequest({ provider: "gemini", message: "x".repeat(8001) }), envWithKey);
  assert.equal(oversized.status, 400);
});

test("AI chat rejects oversized raw JSON bodies before contacting Gemini", async () => {
  const previousFetch = globalThis.fetch;
  let providerCalled = false;
  globalThis.fetch = async () => { providerCalled = true; throw new Error("provider must not be contacted"); };
  try {
    const oversizedBody = JSON.stringify({ provider: "gemini", message: "x".repeat(45 * 1024) });
    const req = new Request("https://regi-api.pelucglobal.workers.dev/api/ai/chat", {
      method: "POST",
      headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
      body: oversizedBody
    });
    const response = await worker.fetch(req, {
      REGI_OWNER_TOKEN: token, GEMINI_API_KEY: "mock-only-key"
    });
    assert.equal(response.status, 413);
    assert.equal((await response.json()).error, "ai_request_too_large");
    assert.equal(providerCalled, false);
  } finally {
    globalThis.fetch = previousFetch;
  }
});

test("oversized streaming AI body is cancelled before full buffering", async () => {
  let cancelled = false;
  const stream = new ReadableStream({
    pull(controller) { controller.enqueue(new Uint8Array(41 * 1024)); },
    cancel() { cancelled = true; }
  });
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/ai/chat", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: stream,
    duplex: "half"
  });
  const previousFetch = globalThis.fetch;
  globalThis.fetch = async () => { throw new Error("provider must not be contacted"); };
  try {
    const response = await worker.fetch(req, {
      REGI_OWNER_TOKEN: token, GEMINI_API_KEY: "mock-only-key"
    });
    assert.equal(response.status, 413);
    assert.equal((await response.json()).error, "ai_request_too_large");
    assert.equal(cancelled, true);
  } finally {
    globalThis.fetch = previousFetch;
  }
});

test("AI chat rejects unsupported HTTP methods", async () => {
  const res = await worker.fetch(aiRequest(undefined, true, "GET"), { REGI_OWNER_TOKEN: token });
  assert.equal(res.status, 405);
});


test("temporary owner session can read AI status without the permanent owner token", async () => {
  const login = new Request("https://regi-api.pelucglobal.workers.dev/api/auth/session", {
    method: "POST",
    headers: { Authorization: "Bearer " + token }
  });
  const loginResponse = await worker.fetch(login, env(stateDb()));
  const loginBody = await loginResponse.json();
  assert.equal(loginResponse.status, 200);
  assert.equal(loginBody.expiresIn, 900);
  assert.equal(typeof loginBody.accessToken, "string");
  assert.notEqual(loginBody.accessToken, token);

  const statusRequest = new Request("https://regi-api.pelucglobal.workers.dev/api/ai/status", {
    headers: { Authorization: "Bearer " + loginBody.accessToken }
  });
  const statusResponse = await worker.fetch(statusRequest, {
    REGI_OWNER_TOKEN: token,
    GEMINI_API_KEY: "mock-only-key"
  });
  const statusBody = await statusResponse.json();
  assert.equal(statusResponse.status, 200);
  assert.equal(statusBody.ownerAuthenticationConfigured, true);
  assert.equal(statusBody.providers.gemini, true);
});

test("temporary owner session can use the mocked Gemini chat gateway", async () => {
  const login = new Request("https://regi-api.pelucglobal.workers.dev/api/auth/session", {
    method: "POST",
    headers: { Authorization: "Bearer " + token }
  });
  const loginResponse = await worker.fetch(login, env(stateDb()));
  const { accessToken } = await loginResponse.json();
  const previousFetch = globalThis.fetch;
  let providerCalled = false;
  globalThis.fetch = async (url, options) => {
    providerCalled = true;
    assert.equal(String(url), "https://generativelanguage.googleapis.com/v1beta/interactions");
    assert.equal(options.headers["x-goog-api-key"], "mock-only-key");
    return new Response(JSON.stringify({
      model: "gemini-session-test",
      output_text: "Respuesta de sesión simulada."
    }), { status: 200, headers: { "Content-Type": "application/json" } });
  };
  try {
    const chat = new Request("https://regi-api.pelucglobal.workers.dev/api/ai/chat", {
      method: "POST",
      headers: {
        Authorization: "Bearer " + accessToken,
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ provider: "gemini", message: "Comprueba la sesión" })
    });
    const response = await worker.fetch(chat, {
      REGI_OWNER_TOKEN: token,
      GEMINI_API_KEY: "mock-only-key"
    });
    const body = await response.json();
    assert.equal(response.status, 200);
    assert.equal(body.result.text, "Respuesta de sesión simulada.");
    assert.equal(providerCalled, true);
  } finally {
    globalThis.fetch = previousFetch;
  }
});

test("AI endpoints reject malformed temporary session tokens", async () => {
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/ai/status", {
    headers: { Authorization: "Bearer not-a-valid-session" }
  });
  const res = await worker.fetch(req, { REGI_OWNER_TOKEN: token, GEMINI_API_KEY: "mock-only-key" });
  assert.equal(res.status, 401);
});


test("temporary owner session can write and read back a reviewed snapshot in mocked D1", async () => {
  const db = stateDb();
  const runtime = env(db);
  const login = new Request("https://regi-api.pelucglobal.workers.dev/api/auth/session", {
    method: "POST",
    headers: { Authorization: "Bearer " + token }
  });
  const loginResponse = await worker.fetch(login, runtime);
  const { accessToken } = await loginResponse.json();
  assert.equal(loginResponse.status, 200);

  const snapshot = {
    schemaVersion: 1,
    categories: { tasks: [{ id: "REGI-SYNC-TEST", title: "Prueba simulada" }] }
  };
  const write = new Request("https://regi-api.pelucglobal.workers.dev/api/sync/state", {
    method: "PUT",
    headers: {
      Authorization: "Bearer " + accessToken,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ expectedRevision: 0, data: snapshot })
  });
  const writeResponse = await worker.fetch(write, runtime);
  const writeBody = await writeResponse.json();
  assert.equal(writeResponse.status, 200);
  assert.equal(writeBody.revision, 1);

  const read = new Request("https://regi-api.pelucglobal.workers.dev/api/sync/state", {
    headers: { Authorization: "Bearer " + accessToken }
  });
  const readResponse = await worker.fetch(read, runtime);
  const readBody = await readResponse.json();
  assert.equal(readResponse.status, 200);
  assert.equal(readBody.revision, 1);
  assert.deepEqual(readBody.data, snapshot);
});

test("temporary owner session cannot overwrite a newer mocked D1 revision", async () => {
  const db = stateDb({
    revision: 2,
    data_json: JSON.stringify({ schemaVersion: 1, categories: { tasks: [] } }),
    updated_at: "2026-12-15T00:00:00Z"
  });
  const runtime = env(db);
  const login = new Request("https://regi-api.pelucglobal.workers.dev/api/auth/session", {
    method: "POST",
    headers: { Authorization: "Bearer " + token }
  });
  const { accessToken } = await (await worker.fetch(login, runtime)).json();
  const write = new Request("https://regi-api.pelucglobal.workers.dev/api/sync/state", {
    method: "PUT",
    headers: {
      Authorization: "Bearer " + accessToken,
      "Content-Type": "application/json"
    },
    body: JSON.stringify({
      expectedRevision: 1,
      data: { schemaVersion: 1, categories: { tasks: [{ id: "STALE" }] } }
    })
  });
  const response = await worker.fetch(write, runtime);
  assert.equal(response.status, 409);
  assert.equal((await response.json()).error, "sync_revision_conflict");
});


test("write rejects primitive category values", async () => {
  for (const invalidValue of [null, "unexpected", 42, true]) {
    const res = await worker.fetch(request("PUT", {
      expectedRevision: 0,
      data: { schemaVersion: 1, categories: { tasks: invalidValue } }
    }), env(stateDb()));
    assert.equal(res.status, 400);
    assert.equal((await res.json()).error, "invalid_sync_snapshot");
  }
});

test("write rejects unexpected request envelope fields", async () => {
  const res = await worker.fetch(request("PUT", {
    expectedRevision: 0,
    data: { schemaVersion: 1, categories: { tasks: [] } },
    overwrite: true
  }), env(stateDb()));
  assert.equal(res.status, 400);
  assert.equal((await res.json()).error, "invalid_sync_payload");
});

test("read rejects stored primitive category values", async () => {
  const res = await worker.fetch(request(), env(stateDb({
    revision: 1,
    data_json: JSON.stringify({ schemaVersion: 1, categories: { tasks: "not-an-array" } }),
    updated_at: "2026-12-15T00:00:00Z"
  })));
  assert.equal(res.status, 500);
  assert.equal((await res.json()).error, "sync_state_invalid");
});


test("sync body reader stops oversized chunked bodies without Content-Length", async () => {
  let cancelled = false;
  const chunks = [new Uint8Array(180 * 1024), new Uint8Array(40 * 1024)];
  let index = 0;
  const stream = new ReadableStream({
    pull(controller) {
      if (index < chunks.length) controller.enqueue(chunks[index++]);
      else controller.close();
    },
    cancel() { cancelled = true; }
  }, { highWaterMark: 0 });
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/sync/state", {
    method: "PUT", headers: { Authorization: "Bearer " + token }, body: stream, duplex: "half"
  });
  const res = await worker.fetch(req, env(stateDb()));
  assert.equal(res.status, 413);
  assert.equal((await res.json()).error, "sync_payload_too_large");
  assert.equal(cancelled, true);
});


test("sync body reader accepts a body exactly at the byte limit", async () => {
  const maxBytes = 200 * 1024;
  const exactBody = " ".repeat(maxBytes - 2) + "{}";
  assert.equal(new TextEncoder().encode(exactBody).byteLength, maxBytes);
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/sync/state", {
    method: "PUT",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: exactBody
  });
  const res = await worker.fetch(req, env(stateDb()));
  // The byte guard must allow the exact limit; the empty payload is then rejected by schema validation.
  assert.equal(res.status, 400);
  assert.equal((await res.json()).error, "invalid_sync_payload");
});

test("sync body reader rejects invalid UTF-8 safely", async () => {
  const stream = new ReadableStream({
    start(controller) { controller.enqueue(new Uint8Array([0xc3, 0x28])); controller.close(); }
  });
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/sync/state", {
    method: "PUT", headers: { Authorization: "Bearer " + token }, body: stream, duplex: "half"
  });
  const res = await worker.fetch(req, env(stateDb()));
  assert.equal(res.status, 400);
  assert.equal((await res.json()).error, "invalid_json");
});


test("durable job endpoint rejects oversized streamed bodies before database writes", async () => {
  let dbCalls = 0;
  const db = {
    prepare() {
      dbCalls++;
      return { bind() { dbCalls++; return { async run() { dbCalls++; return { success: true, meta: { changes: 1 } }; } }; } };
    }
  };
  const chunks = [new Uint8Array(12 * 1024), new Uint8Array(8 * 1024)];
  let index = 0;
  let cancelled = false;
  const stream = new ReadableStream({
    pull(controller) {
      if (index < chunks.length) controller.enqueue(chunks[index++]);
      else controller.close();
    },
    cancel() { cancelled = true; }
  }, { highWaterMark: 0 });
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: stream,
    duplex: "half"
  });
  const res = await worker.fetch(req, { REGI_OWNER_TOKEN: token, REGI_DB: db });
  assert.equal(res.status, 413);
  assert.equal((await res.json()).error, "job_payload_too_large");
  assert.equal(dbCalls, 0);
  assert.equal(cancelled, true);
});


test("sync body reader rejects an oversized declared Content-Length before reading the stream", async () => {
  let pulls = 0;
  const stream = new ReadableStream({
    pull(controller) {
      pulls++;
      controller.enqueue(new TextEncoder().encode("{}"));
    }
  }, { highWaterMark: 0 });
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/sync/state", {
    method: "PUT",
    headers: {
      Authorization: "Bearer " + token,
      "Content-Type": "application/json",
      "Content-Length": String(200 * 1024 + 1)
    },
    body: stream,
    duplex: "half"
  });
  const res = await worker.fetch(req, env(stateDb()));
  assert.equal(res.status, 413);
  assert.equal((await res.json()).error, "sync_payload_too_large");
  assert.equal(pulls, 0);
});


function approvalTestDb(currentJob) {
  const calls = { selects: 0, batches: 0, batchValues: null };
  const db = {
    prepare(sql) {
      return {
        bind(...values) {
          return {
            async first() {
              calls.selects++;
              assert.match(sql, /^SELECT job_id, scope, status, approval, revision FROM regi_jobs/);
              assert.equal(values[0], currentJob.job_id);
              return { ...currentJob };
            },
            sql,
            values
          };
        }
      };
    },
    async batch(statements) {
      calls.batches++;
      calls.batchValues = statements.map(statement => ({ sql: statement.sql, values: statement.values }));
      return [
        { success: true, meta: { changes: 1 } },
        { success: true, meta: { changes: 1 } }
      ];
    }
  };
  return { db, calls };
}

test("owner approval records an external job decision but does not execute the job", async () => {
  const jobId = "11111111-2222-4333-8444-555555555555";
  const { db, calls } = approvalTestDb({
    job_id: jobId, scope: "external", status: "queued", approval: "pending", revision: 3
  });
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs/" + jobId + "/approve", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify({ decision: "approved" })
  });
  const res = await worker.fetch(req, env(db));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.status, "queued");
  assert.equal(body.approval, "approved");
  assert.match(body.note, /no ejecuta la tarea/);
  assert.equal(calls.selects, 1);
  assert.equal(calls.batches, 1);
  assert.equal(calls.batchValues[0].values[0], "approved");
  assert.equal(calls.batchValues[0].values[1], "queued");
  assert.equal(calls.batchValues[0].values[3], jobId);
  assert.equal(calls.batchValues[0].values[4], 3);
  assert.match(calls.batchValues[1].values[1], /owner_approval_approved/);
});

test("owner approval returns unavailable when the atomic D1 batch throws", async () => {
  const jobId = "eeeeeeee-ffff-4000-8000-222222222222";
  const { db } = approvalTestDb({
    job_id: jobId, scope: "external", status: "queued", approval: "pending", revision: 5
  });
  db.batch = async () => { throw new Error("audit_insert_constraint_failed"); };
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs/" + jobId + "/approve", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify({ decision: "approved" })
  });
  const res = await worker.fetch(req, env(db));
  assert.equal(res.status, 503);
  assert.equal((await res.json()).error, "job_storage_unavailable");
});


test("owner approval fails closed unless the audit event insert is confirmed", async () => {
  const jobId = "dddddddd-eeee-4fff-8000-111111111111";
  const batchOutcomes = [
    [{ success: true, meta: { changes: 1 } }, { success: true, meta: { changes: 0 } }],
    [{ success: true, meta: { changes: 1 } }, { success: false, meta: { changes: 0 } }],
    [{ success: true, meta: { changes: 1 } }, { success: true }],
    [{ success: true, meta: { changes: 1 } }]
  ];
  for (const outcome of batchOutcomes) {
    const { db } = approvalTestDb({
      job_id: jobId, scope: "external", status: "queued", approval: "pending", revision: 4
    });
    db.batch = async () => outcome;
    const req = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs/" + jobId + "/approve", {
      method: "POST",
      headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
      body: JSON.stringify({ decision: "approved" })
    });
    const res = await worker.fetch(req, env(db));
    assert.equal(res.status, 503);
    assert.equal((await res.json()).error, "job_audit_event_not_recorded");
  }
});


test("owner rejection fails closed unless its audit event insert is confirmed", async () => {
  const jobId = "cccccccc-dddd-4eee-8fff-000000000001";
  const batchOutcomes = [
    [{ success: true, meta: { changes: 1 } }, { success: true, meta: { changes: 0 } }],
    [{ success: true, meta: { changes: 1 } }, { success: false, meta: { changes: 0 } }],
    [{ success: true, meta: { changes: 1 } }, { success: true }],
    [{ success: true, meta: { changes: 1 } }]
  ];
  for (const outcome of batchOutcomes) {
    const { db } = approvalTestDb({
      job_id: jobId, scope: "external", status: "queued", approval: "pending", revision: 6
    });
    db.batch = async () => outcome;
    const req = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs/" + jobId + "/approve", {
      method: "POST",
      headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
      body: JSON.stringify({ decision: "rejected" })
    });
    const res = await worker.fetch(req, env(db));
    assert.equal(res.status, 503);
    assert.equal((await res.json()).error, "job_audit_event_not_recorded");
  }
});


test("owner rejection cancels a queued external job without executing it", async () => {
  const jobId = "aaaaaaaa-bbbb-4ccc-8ddd-eeeeeeeeeeee";
  const { db, calls } = approvalTestDb({
    job_id: jobId, scope: "external", status: "queued", approval: "pending", revision: 8
  });
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs/" + jobId + "/approve", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify({ decision: "rejected" })
  });
  const res = await worker.fetch(req, env(db));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.status, "cancelled");
  assert.equal(body.approval, "rejected");
  assert.match(body.note, /no ejecuta la tarea/);
  assert.equal(calls.selects, 1);
  assert.equal(calls.batches, 1);
  assert.equal(calls.batchValues[0].values[0], "rejected");
  assert.equal(calls.batchValues[0].values[1], "cancelled");
  assert.equal(calls.batchValues[0].values[3], jobId);
  assert.equal(calls.batchValues[0].values[4], 8);
  assert.match(calls.batchValues[1].values[1], /owner_approval_rejected/);
});


test("external job approval requires owner authentication before reading the database", async () => {
  let dbCalls = 0;
  const db = { prepare() { dbCalls++; throw new Error("database must not be queried"); } };
  const jobId = "11111111-2222-4333-8444-555555555555";
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs/" + jobId + "/approve", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ decision: "approved" })
  });
  const res = await worker.fetch(req, { REGI_OWNER_TOKEN: token, REGI_DB: db });
  assert.equal(res.status, 401);
  assert.equal((await res.json()).error, "owner_authentication_required");
  assert.equal(dbCalls, 0);
});

test("external job approval rejects unsupported methods without querying the database", async () => {
  let dbCalls = 0;
  const db = { prepare() { dbCalls++; throw new Error("database must not be queried"); } };
  const jobId = "11111111-2222-4333-8444-555555555555";
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs/" + jobId + "/approve", {
    method: "GET",
    headers: { Authorization: "Bearer " + token }
  });
  const res = await worker.fetch(req, { REGI_OWNER_TOKEN: token, REGI_DB: db });
  assert.equal(res.status, 405);
  assert.equal((await res.json()).error, "method_not_allowed");
  assert.equal(dbCalls, 0);
});

test("external job approval rejects malformed and ambiguous decisions before querying the database", async () => {
  let dbCalls = 0;
  const db = { prepare() { dbCalls++; throw new Error("database must not be queried"); } };
  const jobId = "11111111-2222-4333-8444-555555555555";
  const invalidBodies = [
    "{not-json",
    JSON.stringify({ decision: "maybe" }),
    JSON.stringify({ decision: "approved", executeNow: true }),
    JSON.stringify([{ decision: "approved" }]),
    "null"
  ];
  for (const body of invalidBodies) {
    const req = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs/" + jobId + "/approve", {
      method: "POST",
      headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
      body
    });
    const res = await worker.fetch(req, env(db));
    assert.equal(res.status, 400);
    const payload = await res.json();
    assert.ok(["invalid_json", "invalid_approval_decision"].includes(payload.error));
  }
  assert.equal(dbCalls, 0);
});


function jobCreationTestDb() {
  const calls = { prepared: [], batches: 0, statements: [] };
  const db = {
    prepare(sql) {
      calls.prepared.push(sql);
      return {
        bind(...values) { return { sql, values }; }
      };
    },
    async batch(statements) {
      calls.batches++;
      calls.statements = statements.map(statement => ({ sql: statement.sql, values: statement.values }));
      return statements.map(() => ({ success: true, meta: { changes: 1 } }));
    }
  };
  return { db, calls };
}

test("external job creation stores a pending approval and never starts execution", async () => {
  const { db, calls } = jobCreationTestDb();
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify({
      title: "Investigar una oportunidad",
      description: "Preparar un análisis para revisión",
      scope: "external",
      steps: [{ id: "research", title: "Revisar fuentes públicas" }]
    })
  });
  const res = await worker.fetch(req, env(db));
  const body = await res.json();
  assert.equal(res.status, 201);
  assert.equal(body.job.scope, "external");
  assert.equal(body.job.status, "queued");
  assert.equal(body.job.approval, "pending");
  assert.equal(body.job.steps[0].status, "pending");
  assert.match(body.note, /no inicia su ejecución/);
  assert.equal(calls.batches, 1);
  assert.equal(calls.statements.length, 2);
  assert.match(calls.statements[0].sql, /^INSERT INTO regi_jobs/);
  assert.match(calls.statements[1].sql, /^INSERT INTO regi_job_events/);
  assert.equal(calls.prepared.some(sql => /\b(?:UPDATE|DELETE)\b/i.test(sql)), false);
});

test("job creation blocks credential-like fields nested inside metadata before database access", async () => {
  let dbCalls = 0;
  const db = {
    prepare() { dbCalls++; throw new Error("database must not be queried"); }
  };
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify({
      title: "Tarea segura",
      scope: "internal",
      steps: [{ title: "Revisar" }],
      metadata: { project: { integration: { apiKey: "never-store-this" } } }
    })
  });
  const res = await worker.fetch(req, env(db));
  assert.equal(res.status, 400);
  assert.equal((await res.json()).error, "sensitive_fields_blocked");
  assert.equal(dbCalls, 0);
});

test("job creation rejects excessively nested metadata before database access", async () => {
  let dbCalls = 0;
  const db = {
    prepare() { dbCalls++; throw new Error("database must not be queried"); }
  };
  let metadata = { value: "safe" };
  for (let depth = 0; depth < 10; depth++) metadata = { nested: metadata };
  const req = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: JSON.stringify({
      title: "Tarea profunda",
      scope: "internal",
      steps: [{ title: "Revisar" }],
      metadata
    })
  });
  const res = await worker.fetch(req, env(db));
  assert.equal(res.status, 400);
  assert.equal((await res.json()).error, "sensitive_fields_blocked");
  assert.equal(dbCalls, 0);
});


test("concurrent owner decisions create exactly one revision and one audit event", async () => {
  const jobId = "bbbbbbbb-cccc-4ddd-8eee-ffffffffffff";
  const state = {
    job: { job_id: jobId, scope: "external", status: "queued", approval: "pending", revision: 12 },
    events: [],
    selects: 0
  };
  let releaseSelects;
  const bothSelects = new Promise(resolve => { releaseSelects = resolve; });
  const db = {
    prepare(sql) {
      return {
        bind(...values) {
          return {
            async first() {
              const snapshot = { ...state.job };
              state.selects++;
              if (state.selects === 2) releaseSelects();
              await bothSelects;
              return snapshot;
            },
            sql,
            values
          };
        }
      };
    },
    async batch(statements) {
      // Model D1's sequential statements in one atomic batch. changes() reflects
      // the immediately preceding UPDATE, so a losing revision cannot journal.
      const update = statements[0];
      const event = statements[1];
      assert.match(update.sql, /^UPDATE regi_jobs SET/);
      assert.match(event.sql, /WHERE changes\(\) = 1 AND job_id = \? AND revision = \?/);
      const [approval, status, updatedAt, targetId, expectedRevision] = update.values;
      let changed = 0;
      if (state.job.job_id === targetId
          && state.job.revision === expectedRevision
          && state.job.scope === "external"
          && state.job.status === "queued"
          && state.job.approval === "pending") {
        state.job = { ...state.job, approval, status, revision: state.job.revision + 1, updated_at: updatedAt };
        changed = 1;
      }
      let eventChanges = 0;
      if (changed === 1) {
        const [eventId, eventType, createdAt, eventJobId, eventRevision] = event.values;
        if (state.job.job_id === eventJobId && state.job.revision === eventRevision) {
          state.events.push({ eventId, eventType, createdAt });
          eventChanges = 1;
        }
      }
      return [
        { success: true, meta: { changes: changed } },
        { success: true, meta: { changes: eventChanges } }
      ];
    }
  };
  const makeRequest = decision => new Request(
    "https://regi-api.pelucglobal.workers.dev/api/jobs/" + jobId + "/approve",
    {
      method: "POST",
      headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
      body: JSON.stringify({ decision })
    }
  );
  const responses = await Promise.all([
    worker.fetch(makeRequest("approved"), env(db)),
    worker.fetch(makeRequest("rejected"), env(db))
  ]);
  const bodies = await Promise.all(responses.map(response => response.json()));
  assert.deepEqual(responses.map(response => response.status).sort(), [200, 409]);
  assert.equal(state.selects, 2);
  assert.equal(state.job.revision, 13);
  assert.equal(state.events.length, 1);
  assert.equal(state.events[0].eventType, "owner_approval_" + state.job.approval);
  assert.ok(bodies.some(body => body.error === "job_revision_conflict"));
});

test("job list and detail endpoints require owner authentication before database access", async () => {
  let dbCalls = 0;
  const db = {
    prepare() { dbCalls++; throw new Error("database must not be queried"); }
  };
  const jobId = "cccccccc-dddd-4eee-8fff-000000000000";
  for (const path of ["/api/jobs", "/api/jobs/" + jobId]) {
    const req = new Request("https://regi-api.pelucglobal.workers.dev" + path, {
      method: "GET"
    });
    const res = await worker.fetch(req, { REGI_OWNER_TOKEN: token, REGI_DB: db });
    assert.equal(res.status, 401);
    assert.equal((await res.json()).error, "owner_authentication_required");
  }
  assert.equal(dbCalls, 0);
});

test("owner approval is unavailable for internal, non-queued, or already-decided jobs", async () => {
  const cases = [
    { scope: "internal", status: "queued", approval: "not_required", revision: 1 },
    { scope: "external", status: "running", approval: "pending", revision: 2 },
    { scope: "external", status: "queued", approval: "approved", revision: 3 },
    { scope: "external", status: "cancelled", approval: "rejected", revision: 4 }
  ];
  for (const [index, current] of cases.entries()) {
    const jobId = "dddddddd-eeee-4fff-8000-" + String(index + 1).padStart(12, "0");
    const { db, calls } = approvalTestDb({ job_id: jobId, ...current });
    const req = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs/" + jobId + "/approve", {
      method: "POST",
      headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
      body: JSON.stringify({ decision: "approved" })
    });
    const res = await worker.fetch(req, env(db));
    assert.equal(res.status, 409);
    assert.equal((await res.json()).error, "approval_not_available");
    assert.equal(calls.selects, 1);
    assert.equal(calls.batches, 0);
  }
});

test("job list and event history use deterministic tie-break ordering", async () => {
  const statements = [];
  const jobId = "eeeeeeee-ffff-4000-8111-222222222222";
  const db = {
    prepare(sql) {
      statements.push(sql);
      const statement = {
        async all() { return { results: [] }; },
        async first() {
          return {
            job_id: jobId,
            title: "Revisión",
            scope: "internal",
            status: "queued",
            approval: "not_required",
            payload_json: JSON.stringify({ description: "", steps: [], metadata: {} }),
            revision: 1,
            created_at: "2026-12-16T00:00:00.000Z",
            updated_at: "2026-12-16T00:00:00.000Z"
          };
        }
      };
      return { ...statement, bind() { return statement; } };
    }
  };
  const listRequest = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs", {
    method: "GET",
    headers: { Authorization: "Bearer " + token }
  });
  const listResponse = await worker.fetch(listRequest, env(db));
  assert.equal(listResponse.status, 200);
  assert.match(statements[0], /ORDER BY updated_at DESC, job_id ASC LIMIT 100/);

  statements.length = 0;
  const detailRequest = new Request("https://regi-api.pelucglobal.workers.dev/api/jobs/" + jobId, {
    method: "GET",
    headers: { Authorization: "Bearer " + token }
  });
  const detailResponse = await worker.fetch(detailRequest, env(db));
  assert.equal(detailResponse.status, 200);
  assert.match(statements[1], /ORDER BY created_at ASC, event_id ASC LIMIT 200/);
});

test("job list and detail endpoints reject unsupported methods without database queries", async () => {
  let dbCalls = 0;
  const db = {
    prepare() { dbCalls++; throw new Error("unsupported method must not query D1"); }
  };
  const jobId = "ffffffff-aaaa-4bbb-8ccc-111111111111";
  const cases = [
    { path: "/api/jobs", method: "PUT" },
    { path: "/api/jobs", method: "DELETE" },
    { path: "/api/jobs/" + jobId, method: "POST" },
    { path: "/api/jobs/" + jobId, method: "PATCH" },
    { path: "/api/jobs/" + jobId, method: "DELETE" }
  ];
  for (const item of cases) {
    const req = new Request("https://regi-api.pelucglobal.workers.dev" + item.path, {
      method: item.method,
      headers: { Authorization: "Bearer " + token }
    });
    const res = await worker.fetch(req, env(db));
    assert.equal(res.status, 405, item.method + " " + item.path);
    assert.equal((await res.json()).error, "method_not_allowed");
  }
  assert.equal(dbCalls, 0);
});


test("bounded JSON reader releases request stream locks after oversized and interrupted bodies", async () => {
  const oversizedStream = new ReadableStream({
    pull(controller) { controller.enqueue(new Uint8Array(41 * 1024)); },
    cancel() {}
  });
  const oversizedRequest = new Request("https://regi-api.pelucglobal.workers.dev/api/ai/chat", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: oversizedStream,
    duplex: "half"
  });
  const oversizedResponse = await worker.fetch(oversizedRequest, {
    REGI_OWNER_TOKEN: token, GEMINI_API_KEY: "mock-only-key"
  });
  assert.equal(oversizedResponse.status, 413);
  const oversizedReader = oversizedRequest.body.getReader();
  oversizedReader.releaseLock();

  const interruptedStream = new ReadableStream({
    pull(controller) { controller.error(new Error("client disconnected")); }
  });
  const interruptedRequest = new Request("https://regi-api.pelucglobal.workers.dev/api/ai/chat", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: interruptedStream,
    duplex: "half"
  });
  const interruptedResponse = await worker.fetch(interruptedRequest, {
    REGI_OWNER_TOKEN: token, GEMINI_API_KEY: "mock-only-key"
  });
  assert.equal(interruptedResponse.status, 400);
  assert.equal((await interruptedResponse.json()).error, "invalid_json");
  const interruptedReader = interruptedRequest.body.getReader();
  interruptedReader.releaseLock();
});
