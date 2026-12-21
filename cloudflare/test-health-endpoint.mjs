import test from "node:test";
import assert from "node:assert/strict";
import worker from "./worker.js";

test("public health reports configured capabilities without exposing secrets", async () => {
  const owner = "owner-secret-value";
  const gemini = "gemini-secret-value";
  const response = await worker.fetch(
    new Request("https://regi-api.pelucglobal.workers.dev/api/health"),
    { REGI_DB: {}, REGI_OWNER_TOKEN: owner, GEMINI_API_KEY: gemini },
    {}
  );
  assert.equal(response.status, 200);
  const data = await response.json();
  assert.equal(data.ok, true);
  assert.equal(data.service, "REGI API");
  assert.deepEqual(data.capabilities, {
    databaseConfigured: true,
    ownerAuthenticationConfigured: true,
    geminiConfigured: true,
    agentExecutionMode: "offline_rules"
  });
  const serialized = JSON.stringify(data);
  assert.equal(serialized.includes(owner), false);
  assert.equal(serialized.includes(gemini), false);
});

test("health reports missing configuration without failing public liveness", async () => {
  const response = await worker.fetch(
    new Request("https://regi-api.pelucglobal.workers.dev/api/health"),
    {},
    {}
  );
  assert.equal(response.status, 200);
  const data = await response.json();
  assert.deepEqual(data.capabilities, {
    databaseConfigured: false,
    ownerAuthenticationConfigured: false,
    geminiConfigured: false,
    agentExecutionMode: "offline_rules"
  });
});

test("health endpoint remains GET-only", async () => {
  const response = await worker.fetch(
    new Request("https://regi-api.pelucglobal.workers.dev/api/health", { method: "POST" }),
    {},
    {}
  );
  assert.equal(response.status, 405);
});
