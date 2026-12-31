import test from "node:test";
import assert from "node:assert/strict";
import worker from "./worker.js";
import { makePilotFixture } from "./regi032_test_fixture.mjs";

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
    geminiExecutionEnabled: false,
    cloudflareWorkersAIBindingConfigured: false,
    cloudflareWorkersAIExecutionEnabled: false,
    agentExecutionMode: "offline_rules",
    scheduledQueueEnabled: false,
    scheduledAgentExecutionMode: "offline_rules"
  });
  const serialized = JSON.stringify(data);
  assert.equal(serialized.includes(owner), false);
  assert.equal(serialized.includes(gemini), false);
});

test("health reports an available mocked durable pilot without implying scheduled AI", async () => {
  const response = await worker.fetch(
    new Request("https://regi-api.pelucglobal.workers.dev/api/health"),
    {
      ...makePilotFixture().env,
      REGI_AGENT_EXECUTION_ENABLED: "true",
      REGI_SCHEDULED_QUEUE_ENABLED: "true",
      AI: { run: async () => ({ response: "not called by health" }) }
    },
    {}
  );
  assert.equal(response.status, 200);
  const data = await response.json();
  assert.equal(data.status, "ready");
  assert.equal(data.capabilities.agentExecutionMode, "cloudflare_workers_ai");
  assert.equal(data.capabilities.cloudflareWorkersAIBindingConfigured, true);
  assert.equal(data.capabilities.cloudflareWorkersAIExecutionEnabled, true);
  assert.equal(data.capabilities.scheduledQueueEnabled, true);
  assert.equal(data.capabilities.scheduledAgentExecutionMode, "offline_rules");
});

test("health does not enable Gemini from a key alone", async () => {
  const response = await worker.fetch(
    new Request("https://regi-api.pelucglobal.workers.dev/api/health"),
    {
      REGI_AGENT_EXECUTION_ENABLED: "true",
      GEMINI_API_KEY: "configured-but-not-approved"
    },
    {}
  );
  const data = await response.json();
  assert.equal(data.capabilities.geminiConfigured, true);
  assert.equal(data.capabilities.geminiExecutionEnabled, false);
  assert.equal(data.capabilities.agentExecutionMode, "offline_rules");
});

test("health endpoint remains GET-only", async () => {
  const response = await worker.fetch(
    new Request("https://regi-api.pelucglobal.workers.dev/api/health", { method: "POST" }),
    {},
    {}
  );
  assert.equal(response.status, 405);
});


test("health never treats legacy flags as durable pilot availability", async () => {
  const res=await worker.fetch(new Request("https://regi-api.pelucglobal.workers.dev/api/health"),
    {REGI_AGENT_EXECUTION_ENABLED:"true",REGI_CLOUDFLARE_AI_ENABLED:"true",REGI_CLOUDFLARE_AI_FREE_CONFIRMED:"true",AI:{async run(){throw Error("forbidden");}}});
  const body=await res.json();
  assert.equal(body.capabilities.cloudflareWorkersAIExecutionEnabled,false);
  assert.equal(body.capabilities.agentExecutionMode,"offline_rules");
});
