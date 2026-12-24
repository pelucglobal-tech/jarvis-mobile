import test from "node:test";
import assert from "node:assert/strict";
import worker from "./worker.js";

const OWNER_TOKEN = "regi-owner-token-for-chat-tests-0001";

function request(body) {
  return new Request("https://regi-api.pelucglobal.workers.dev/api/ai/chat", {
    method: "POST",
    headers: {
      "Authorization": "Bearer " + OWNER_TOKEN,
      "Content-Type": "application/json"
    },
    body: JSON.stringify(body)
  });
}

test("chat confirms a real Cloudflare Workers AI inference and reports its provider", async () => {
  const calls = [];
  const env = {
    REGI_OWNER_TOKEN: OWNER_TOKEN,
    REGI_CLOUDFLARE_AI_ENABLED: "true",
    REGI_CLOUDFLARE_AI_FREE_CONFIRMED: "true",
    REGI_CLOUDFLARE_AI_MODEL: "@cf/zai-org/glm-4.7-flash",
    AI: {
      run: async (model, input) => {
        calls.push({ model, input });
        return { response: "Respuesta generada por la prueba de Workers AI." };
      }
    }
  };

  const response = await worker.fetch(request({
    provider: "cloudflare_workers_ai",
    message: "Comprueba el motor."
  }), env, {});

  assert.equal(response.status, 200);
  const data = await response.json();
  assert.equal(data.ok, true);
  assert.equal(data.mode, "cloudflare_workers_ai");
  assert.equal(data.result.provider, "cloudflare_workers_ai");
  assert.equal(data.result.model, "@cf/zai-org/glm-4.7-flash");
  assert.match(data.result.text, /prueba de Workers AI/);
  assert.equal(calls.length, 1);
  assert.equal(calls[0].model, "@cf/zai-org/glm-4.7-flash");
});

test("chat explicitly reports local fallback when the free-only gate is not confirmed", async () => {
  let calls = 0;
  const env = {
    REGI_OWNER_TOKEN: OWNER_TOKEN,
    REGI_CLOUDFLARE_AI_ENABLED: "true",
    REGI_CLOUDFLARE_AI_FREE_CONFIRMED: "false",
    AI: { run: async () => { calls++; return { response: "must not run" }; } }
  };

  const response = await worker.fetch(request({
    provider: "cloudflare_workers_ai",
    message: "No uses IA si el gate está apagado."
  }), env, {});

  assert.equal(response.status, 200);
  const data = await response.json();
  assert.equal(data.ok, true);
  assert.equal(data.mode, "offline_rules");
  assert.equal(data.result.provider, "local");
  assert.match(data.note, /No se ha realizado ninguna inferencia/);
  assert.equal(calls, 0);
});

test("chat rejects provider identity mismatches instead of silently switching providers", async () => {
  const response = await worker.fetch(request({
    provider: "chatgpt",
    message: "No cambies de proveedor."
  }), { REGI_OWNER_TOKEN: OWNER_TOKEN }, {});

  assert.equal(response.status, 403);
  const data = await response.json();
  assert.equal(data.error, "provider_blocked_by_free_only_policy");
});
