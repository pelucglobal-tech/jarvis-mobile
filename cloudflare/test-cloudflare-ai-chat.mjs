import test from "node:test";
import assert from "node:assert/strict";
import worker from "./worker.js";

const token = "cloudflare-ai-test-token-".padEnd(48, "x");
const url = "https://regi-api.pelucglobal.workers.dev/api/ai/chat";
const request = (body, auth = true) => new Request(url, {
  method: "POST",
  headers: {
    ...(auth ? { Authorization: "Bearer " + token } : {}),
    "Content-Type": "application/json"
  },
  body: JSON.stringify(body)
});
const baseEnv = () => ({
  REGI_OWNER_TOKEN: token,
  REGI_ZERO_COST_CONFIRMED: "false",
  REGI_CLOUDFLARE_AI_ENABLED: "false",
  REGI_CLOUDFLARE_AI_FREE_CONFIRMED: "false"
});

test("Workers AI stays disabled and returns local chat without inference by default", async () => {
  let calls = 0;
  const env = {
    ...baseEnv(),
    AI: { async run() { calls++; throw new Error("must_not_run"); } }
  };
  const response = await worker.fetch(request({
    provider: "cloudflare_workers_ai",
    message: "Hola REGI, organiza mi trabajo."
  }), env, {});
  const data = await response.json();
  assert.equal(response.status, 200);
  assert.equal(data.mode, "offline_rules");
  assert.equal(data.result.provider, "local");
  assert.match(data.note, /permanece desactivado/);
  assert.equal(calls, 0);
});

test("Workers AI requires owner authentication", async () => {
  const response = await worker.fetch(request({
    provider: "cloudflare_workers_ai",
    message: "Hola"
  }, false), baseEnv(), {});
  assert.equal(response.status, 401);
});

test("Workers AI runs only after both explicit zero-cost flags and binding are present", async () => {
  let calls = 0;
  let received;
  const env = {
    ...baseEnv(),
    REGI_CLOUDFLARE_AI_ENABLED: "true",
    REGI_CLOUDFLARE_AI_FREE_CONFIRMED: "true",
    AI: {
      async run(model, input) {
        calls++;
        received = { model, input };
        return { response: "Hola. Soy REGI y estoy lista para ayudarte." };
      }
    }
  };
  const response = await worker.fetch(request({
    provider: "cloudflare_workers_ai",
    message: "Hola REGI"
  }), env, {});
  const data = await response.json();
  assert.equal(response.status, 200);
  assert.equal(data.mode, "cloudflare_workers_ai");
  assert.equal(data.result.provider, "cloudflare_workers_ai");
  assert.equal(data.result.model, "@cf/zai-org/glm-4.7-flash");
  assert.match(data.result.text, /Soy REGI/);
  assert.equal(calls, 1);
  assert.equal(received.model, "@cf/zai-org/glm-4.7-flash");
  assert.equal(received.input.messages[1].content, "Hola REGI");
  assert.match(received.input.messages[0].content, /Convertir objetivos aprobados/);
  assert.ok(received.input.messages[0].content.includes("\n\nSKILL OPERATIVA REGI"));
  assert.ok(!received.input.messages[0].content.includes("\\\\n\\\\nSKILL OPERATIVA REGI"));
  assert.match(received.input.messages[0].content, /No gastar, comprar, publicar, contactar/);
  assert.equal(received.input.max_completion_tokens, 700);
  assert.deepEqual(received.input.chat_template_kwargs, { enable_thinking: false, clear_thinking: true });
});

test("Workers AI reports unavailable when flags are on but binding is missing", async () => {
  const env = {
    ...baseEnv(),
    REGI_CLOUDFLARE_AI_ENABLED: "true",
    REGI_CLOUDFLARE_AI_FREE_CONFIRMED: "true"
  };
  const response = await worker.fetch(request({
    provider: "cloudflare_workers_ai",
    message: "Hola"
  }), env, {});
  const data = await response.json();
  assert.equal(response.status, 200);
  assert.equal(data.mode, "offline_rules");
  assert.equal(data.result.provider, "local");
});
