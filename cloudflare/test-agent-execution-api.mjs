import test from "node:test";
import assert from "node:assert/strict";
import worker from "./worker.js";

const token = "agent-test-token-".padEnd(48, "x");
const base = "https://regi-api.pelucglobal.workers.dev";
const jobId = "11111111-1111-4111-8111-111111111111";
const req = (body, auth = true) => new Request(base + "/api/agents/run", {
  method: "POST",
  headers: {
    ...(auth ? { Authorization: "Bearer " + token } : {}),
    "Content-Type": "application/json"
  },
  body: JSON.stringify(body)
});

const aiReq = (body, auth = true) => new Request(base + "/api/ai/chat", {
  method: "POST",
  headers: { ...(auth ? { Authorization: "Bearer " + token } : {}), "Content-Type": "application/json" },
  body: JSON.stringify(body)
});

const statusReq = (auth = true) => new Request(base + "/api/agents/status", {
  headers: auth ? { Authorization: "Bearer " + token } : {}
});

const teamReq = (body, auth = true) => new Request(base + "/api/agents/team-run", {
  method: "POST",
  headers: {
    ...(auth ? { Authorization: "Bearer " + token } : {}),
    "Content-Type": "application/json"
  },
  body: JSON.stringify(body)
});

function store(scope = "internal") {
  const jobs = new Map([[jobId, {
    job_id: jobId, title: "Preparar un borrador educativo", scope,
    status: "queued", approval: scope === "internal" ? "not_required" : "pending",
    payload_json: JSON.stringify({ description: "Explicar conceptos básicos de IA.", steps: [{ id: "draft", title: "Crear borrador" }], metadata: {} }),
    revision: 1
  }]]);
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
          if (sql.includes("FROM regi_jobs WHERE scope = 'internal'")) {
            return { results: [...jobs.values()].filter(row => row.scope === "internal" && row.status === "queued" && row.approval === "not_required").slice(0, values[0] || 2).map(row => ({ ...row })) };
          }
          return { results: [] };
        },
        async run() {
          if (sql.startsWith("UPDATE regi_jobs SET status = 'running'")) {
            const [updated_at, id, revision] = values;
            const row = jobs.get(id);
            if (!row || row.status !== "queued" || row.revision !== revision || row.scope !== "internal") return { success: true, meta: { changes: 0 } };
            jobs.set(id, { ...row, status: "running", revision: revision + 1, updated_at });
            return { success: true, meta: { changes: 1 } };
          }
          if (sql.startsWith("UPDATE regi_jobs SET status = 'completed'")) {
            const [payload_json, updated_at, id, revision] = values;
            const row = jobs.get(id);
            if (!row || row.status !== "running" || row.revision !== revision) return { success: true, meta: { changes: 0 } };
            jobs.set(id, { ...row, status: "completed", payload_json, revision: revision + 1, updated_at });
            return { success: true, meta: { changes: 1 } };
          }
          if (sql.startsWith("UPDATE regi_jobs SET status = 'failed'")) {
            const [updated_at, id, revision] = values;
            const row = jobs.get(id);
            if (!row || !["running", "queued"].includes(row.status) || row.revision !== revision) return { success: true, meta: { changes: 0 } };
            jobs.set(id, { ...row, status: "failed", revision: revision + 1, updated_at });
            return { success: true, meta: { changes: 1 } };
          }
          if (sql.startsWith("INSERT INTO regi_job_events")) {
            events.push({ event_type: sql.includes("'agent_team_completed'") ? "agent_team_completed" : sql.includes("'agent_completed'") ? "agent_completed" : sql.includes("'agent_team_failed'") ? "agent_team_failed" : "agent_failed", details_json: values[2] });
            return { success: true, meta: { changes: 1 } };
          }
          return { success: true, meta: { changes: 0 } };
        }
      };
      return statement;
    },
    async batch(statements) {
      const results = [];
      for (const statement of statements) results.push(await statement.run());
      return results;
    }
  };
  return { db, jobs, events };
}

const makeEnv = (s, flags = true) => ({
  REGI_OWNER_TOKEN: token, REGI_DB: s.db, GEMINI_API_KEY: "mock-key",
  ...(flags ? { REGI_AGENT_EXECUTION_ENABLED: "true", REGI_ZERO_COST_CONFIRMED: "true" } : {})
});

test("offline content agent builds a specific lesson from supplied narration and storyboard", async () => {
  const s = store();
  const original = JSON.parse(s.jobs.get(jobId).payload_json);
  original.description = "GUION ORIGINAL (AULA-017-S) LOCUCIÓN: «Activa la verificación en dos pasos para proteger tu cuenta. Guarda los códigos de recuperación en un lugar seguro.» STORYBOARD: | 0–3 s | Cuenta con candado | ¿Solo usas contraseña? | | 3–8 s | Segundo paso | Añade otra barrera |";
  original.metadata = { durationSeconds: 22, subtitleSrt: "1\n00:00:00,000 --> 00:00:03,000\n¿Solo usas contraseña?\n\n2\n00:00:03,000 --> 00:00:08,000\nAñade otra barrera\n\n3\n00:00:08,000 --> 00:00:15,000\nActiva la verificación\n\n4\n00:00:15,000 --> 00:00:22,000\nProtege la recuperación" };
  s.jobs.set(jobId, { ...s.jobs.get(jobId), payload_json: JSON.stringify(original) });
  const res = await worker.fetch(req({ jobId, agentType: "content" }), makeEnv(s, false));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.match(body.draft, /LOCUCIÓN BASE/);
  assert.match(body.draft, /Activa la verificación en dos pasos/);
  assert.match(body.draft, /0–3 s: Cuenta con candado/);
  assert.match(body.draft, /ADAPTACIÓN MULTILINGÜE/);
  assert.match(body.draft, /SUBTÍTULOS SRT ORIGINALES/);
  assert.match(body.draft, /SRT recibido: 4 bloques/);
  assert.match(body.draft, /00:00:15,000 --> 00:00:22,000/);
  assert.match(body.draft, /No implica verificación factual/);
});

test("offline agents recognize unquoted narration from source scripts", async () => {
  const s = store();
  const original = JSON.parse(s.jobs.get(jobId).payload_json);
  original.description = "GUION ORIGINAL LOCUCIÓN: Una contraseña puede filtrarse. Activa la verificación en dos pasos y guarda tus códigos de recuperación. STORYBOARD: | 0–3 s | Cuenta protegida | Añade otra barrera |";
  s.jobs.set(jobId, { ...s.jobs.get(jobId), payload_json: JSON.stringify(original) });
  const res = await worker.fetch(req({ jobId, agentType: "researcher" }), makeEnv(s, false));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.match(body.draft, /MATERIAL ANALIZADO/);
  assert.match(body.draft, /Una contraseña puede filtrarse/);
  assert.match(body.draft, /Activa la verificación en dos pasos y guarda tus códigos de recuperación/);
  assert.doesNotMatch(body.draft, /No se ha podido identificar una locución completa/);
});

test("offline quality agent identifies invalid SRT timing against Short duration", async () => {
  const s = store();
  const original = JSON.parse(s.jobs.get(jobId).payload_json);
  original.metadata = { durationSeconds: 22, subtitleSrt: "1\n00:00:00,000 --> 00:00:25,000\nTexto fuera de duración" };
  s.jobs.set(jobId, { ...s.jobs.get(jobId), payload_json: JSON.stringify(original) });
  const res = await worker.fetch(req({ jobId, agentType: "quality" }), makeEnv(s, false));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.match(body.draft, /excede la duración del Short/);
});

test("offline quality agent identifies missing sources and review gates", async () => {
  const s = store();
  const res = await worker.fetch(req({ jobId, agentType: "quality" }), makeEnv(s, false));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.match(body.draft, /Fuentes externas no consultadas/);
  assert.match(body.draft, /aprobación del propietario pendiente/);
});

test("agent endpoint requires owner authentication", async () => {
  const s = store();
  const res = await worker.fetch(req({ jobId, agentType: "content" }, false), makeEnv(s));
  assert.equal(res.status, 401);
});

test("default offline agent completes an internal task without calling any provider", async () => {
  const s = store();
  const originalFetch = globalThis.fetch;
  let calls = 0;
  globalThis.fetch = async () => { calls++; throw new Error("must not call provider"); };
  try {
    const res = await worker.fetch(req({ jobId, agentType: "content" }), makeEnv(s, false));
    const body = await res.json();
    assert.equal(res.status, 200);
    assert.equal(body.job.status, "completed");
    assert.equal(body.provider, "local");
    assert.equal(body.mode, "offline_rules");
    assert.match(body.draft, /BORRADOR EDUCATIVO ESPECÍFICO/);
    assert.equal(calls, 0);
    const saved = JSON.parse(s.jobs.get(jobId).payload_json).agentExecution;
    assert.equal(saved.mode, "offline_rules");
    assert.equal(s.jobs.get(jobId).status, "completed");
    assert.equal(s.events.at(-1).event_type, "agent_completed");
  } finally { globalThis.fetch = originalFetch; }
});

test("agent refuses external jobs even when execution flags are enabled", async () => {
  const s = store("external");
  const res = await worker.fetch(req({ jobId, agentType: "researcher" }), makeEnv(s));
  assert.equal(res.status, 403);
  assert.equal(s.jobs.get(jobId).status, "queued");
});

test("internal agent runs through mocked Gemini and persists a reviewable draft", async () => {
  const s = store();
  const originalFetch = globalThis.fetch;
  globalThis.fetch = async (_url, options) => {
    const input = JSON.parse(options.body);
    assert.equal(new URL(_url).pathname, "/v1beta/interactions");
    assert.equal(input.model, "gemini-3.8-flash");
    assert.match(input.input, /Agente asignado: content/);
    return new Response(JSON.stringify({
      model: "mock-gemini",
      output_text: "Borrador educativo de prueba."
    }), { status: 200, headers: { "Content-Type": "application/json" } });
  };
  try {
    const res = await worker.fetch(req({ jobId, agentType: "content" }), makeEnv(s));
    const body = await res.json();
    assert.equal(res.status, 200);
    assert.equal(body.job.status, "completed");
    assert.equal(body.draft, "Borrador educativo de prueba.");
    const saved = s.jobs.get(jobId);
    assert.equal(saved.status, "completed");
    assert.equal(JSON.parse(saved.payload_json).agentExecution.agentType, "content");
    assert.equal(s.events.at(-1).event_type, "agent_completed");
  } finally { globalThis.fetch = originalFetch; }
});


test("four-role team runner completes one internal job with local-only drafts and no provider calls", async () => {
  const s = store();
  const originalFetch = globalThis.fetch;
  let calls = 0;
  globalThis.fetch = async () => { calls++; throw new Error("must_not_call_provider"); };
  try {
    const res = await worker.fetch(teamReq({ jobId }), makeEnv(s, true));
    const body = await res.json();
    assert.equal(res.status, 200);
    assert.deepEqual(body.agents, ["coordinator", "researcher", "content", "quality"]);
    assert.equal(body.mode, "offline_rules");
    assert.equal(body.providerCalls, 0);
    assert.equal(body.externalActions, false);
    assert.equal(calls, 0);
    assert.equal(s.jobs.get(jobId).status, "completed");
    const saved = JSON.parse(s.jobs.get(jobId).payload_json).agentExecutions;
    assert.equal(saved.length, 4);
    assert.deepEqual(saved.map(item => item.agentType), body.agents);
    assert.deepEqual(saved.map(item => item.profileStatus), ["active_limited", "active_limited", "active_limited", "active_limited"]);
    assert.deepEqual(saved.map(item => item.profileId), ["REGI-RUNTIME-COORDINATOR", "REGI-RUNTIME-RESEARCHER", "REGI-RUNTIME-CONTENT", "REGI-RUNTIME-QUALITY"]);
    assert.ok(saved.every(item => item.permissions.useAI === false && item.permissions.externalContact === false && item.permissions.publish === false && item.permissions.spend === false && item.permissions.hire === false && item.permissions.commit === false && item.permissions.shareExternally === false));
    assert.ok(saved.every(item => item.provider === "local" && item.mode === "offline_rules" && item.text.length > 0));
    assert.equal(s.events.at(-1).event_type, "agent_team_completed");
  } finally { globalThis.fetch = originalFetch; }
});

test("four-role team runner requires owner authentication and refuses external jobs", async () => {
  const noAuthStore = store();
  const noAuth = await worker.fetch(teamReq({ jobId }, false), makeEnv(noAuthStore));
  assert.equal(noAuth.status, 401);
  const externalStore = store("external");
  const external = await worker.fetch(teamReq({ jobId }), makeEnv(externalStore));
  assert.equal(external.status, 403);
  assert.equal(externalStore.jobs.get(jobId).status, "queued");
});

test("four-role team runner rejects malformed and already completed jobs", async () => {
  const s = store();
  const bad = await worker.fetch(teamReq({ jobId: "bad" }), makeEnv(s));
  assert.equal(bad.status, 400);
  s.jobs.set(jobId, { ...s.jobs.get(jobId), status: "completed" });
  const done = await worker.fetch(teamReq({ jobId }), makeEnv(s));
  assert.equal(done.status, 409);
});

test("Gemini chat falls back to local conversation until zero-cost quota is confirmed", async () => {
  const s = store();
  const originalFetch = globalThis.fetch;
  let calls = 0;
  globalThis.fetch = async () => { calls++; return new Response(JSON.stringify({output_text:"respuesta"}), {status:200}); };
  try {
    const res = await worker.fetch(aiReq({provider:"gemini",message:"Hola REGI"}), makeEnv(s, false));
    const body = await res.json();
    assert.equal(res.status, 200);
    assert.equal(body.mode, "offline_rules");
    assert.equal(body.result.provider, "local");
    assert.match(body.result.text, /modo local/);
    assert.equal(calls, 0);
  } finally { globalThis.fetch = originalFetch; }
});

test("Gemini chat works only after explicit zero-cost confirmation", async () => {
  const s = store();
  const originalFetch = globalThis.fetch;
  let calls = 0;
  globalThis.fetch = async (_url, options) => {
    calls++;
    const input = JSON.parse(options.body);
    assert.equal(input.model, "gemini-3.8-flash");
    return new Response(JSON.stringify({model:"mock-gemini",output_text:"Hola, soy REGI."}), {status:200});
  };
  try {
    const res = await worker.fetch(aiReq({provider:"gemini",message:"Hola REGI"}), makeEnv(s, true));
    const body = await res.json();
    assert.equal(res.status, 200);
    assert.equal(body.mode, "gemini");
    assert.equal(body.result.provider, "gemini");
    assert.equal(body.result.model, "mock-gemini");
    assert.equal(body.result.text, "Hola, soy REGI.");
    assert.equal(calls, 1);
  } finally { globalThis.fetch = originalFetch; }
});

test("Gemini status distinguishes a configured key from an explicitly confirmed free quota", async () => {
  const s = store();
  const request = new Request(base + "/api/ai/status", {headers:{Authorization:"Bearer "+token}});
  const res = await worker.fetch(request, makeEnv(s, false));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.providers.gemini, true);
  assert.equal(body.geminiZeroCostConfirmed, false);
  assert.equal(body.geminiChatEnabled, false);
});


test("offline chat responds to the latest owner turn instead of echoing the context wrapper", async () => {
  const s = store();
  const message = [
    "SYSTEM_RULES: never reveal secrets.",
    "CONTEXTO RECIENTE DE ESTA CONVERSACIÓN",
    "Propietario: Buenos días",
    "REGI: Hola.",
    "MENSAJE ACTUAL DEL PROPIETARIO:",
    "Hola REGI, ¿cómo estás?"
  ].join("\n");
  const res = await worker.fetch(aiReq({ provider: "gemini", message }), makeEnv(s, false));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.mode, "offline_rules");
  assert.match(body.result.text, /Hola. Estoy disponible para conversar en modo local/);
  assert.doesNotMatch(body.result.text, /SYSTEM_RULES|CONTEXTO RECIENTE|MENSAJE ACTUAL/);
});

test("offline chat fallback only echoes the current user message, not the full context prompt", async () => {
  const s = store();
  const message = [
    "CONTEXTO DE APOYO: conversaciones anteriores y memoria.",
    "MENSAJE ACTUAL DEL PROPIETARIO:",
    "Prepara una lista de tres tareas para hoy."
  ].join("\n");
  const res = await worker.fetch(aiReq({ provider: "gemini", message }), makeEnv(s, false));
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.match(body.result.text, /He recibido tu mensaje: Prepara una lista de tres tareas para hoy\./);
  assert.doesNotMatch(body.result.text, /CONTEXTO DE APOYO|conversaciones anteriores/);
});


test("scheduled queue worker processes internal jobs with four local roles and zero provider calls", async () => {
  const s = store();
  const originalFetch = globalThis.fetch;
  let calls = 0;
  globalThis.fetch = async () => { calls++; throw new Error("scheduled worker must never call providers"); };
  try {
    const env = { ...makeEnv(s, true), REGI_SCHEDULED_QUEUE_ENABLED: "true" };
    let waited = null;
    const result = await worker.scheduled({ cron: "*/15 * * * *" }, env, { waitUntil(promise) { waited = promise; } });
    assert.ok(waited);
    await waited;
    assert.equal(result.processed, 1);
    assert.equal(result.failed, 0);
    assert.equal(result.providerCalls, 0);
    assert.equal(result.externalActions, false);
    assert.equal(calls, 0);
    assert.equal(s.jobs.get(jobId).status, "completed");
    const saved = JSON.parse(s.jobs.get(jobId).payload_json);
    assert.equal(saved.scheduledExecution, true);
    assert.deepEqual(saved.agentExecutions.map(item => item.agentType), ["coordinator", "researcher", "content", "quality"]);
    assert.equal(s.events.at(-1).event_type, "agent_team_completed");
    assert.equal(JSON.parse(s.events.at(-1).details_json).scheduled, true);
  } finally { globalThis.fetch = originalFetch; }
});

test("scheduled queue worker ignores external jobs and stays disabled unless explicitly enabled", async () => {
  const externalStore = store("external");
  const disabled = await worker.scheduled({ cron: "*/15 * * * *" }, makeEnv(externalStore, true), { waitUntil() {} });
  assert.equal(disabled.enabled, false);
  const enabled = await worker.scheduled({ cron: "*/15 * * * *" }, { ...makeEnv(externalStore, true), REGI_SCHEDULED_QUEUE_ENABLED: "true" }, { waitUntil() {} });
  assert.equal(enabled.processed, 0);
  assert.equal(externalStore.jobs.get(jobId).status, "queued");
});


test("scheduled queue worker marks malformed internal jobs failed rather than retrying them forever", async () => {
  const s = store();
  s.jobs.set(jobId, { ...s.jobs.get(jobId), payload_json: "{broken-json" });
  const result = await worker.scheduled(
    { cron: "*/15 * * * *" },
    { ...makeEnv(s, false), REGI_SCHEDULED_QUEUE_ENABLED: "true" },
    { waitUntil() {} }
  );
  assert.equal(result.failed, 1);
  assert.equal(s.jobs.get(jobId).status, "failed");
  assert.equal(s.events.at(-1).event_type, "agent_team_failed");
});


test("individual agent uses Cloudflare Workers AI only with both owner-confirmed flags", async () => {
  const s = store();
  let calls = 0;
  const env = {
    ...makeEnv(s, false),
    REGI_AGENT_EXECUTION_ENABLED: "true",
    REGI_CLOUDFLARE_AI_ENABLED: "true",
    REGI_CLOUDFLARE_AI_FREE_CONFIRMED: "true",
    AI: {
      async run(model, input) {
        calls++;
        assert.equal(model, "@cf/zai-org/glm-4.7-flash");
        assert.deepEqual(input.chat_template_kwargs, { enable_thinking: false, clear_thinking: true });
        assert.equal(input.max_completion_tokens, 700);
        assert.match(input.messages[0].content, /agente interno limitado/);
        assert.match(input.messages[0].content, /Crear materiales didácticos útiles/);
        assert.ok(input.messages[0].content.includes("\n\nSKILL OPERATIVA REGI"));
        assert.ok(!input.messages[0].content.includes("\\\\n\\\\nSKILL OPERATIVA REGI"));
        return { response: "Borrador interno asistido por Cloudflare AI." };
      }
    }
  };
  const res = await worker.fetch(req({ jobId, agentType: "content" }), env);
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.mode, "cloudflare_workers_ai");
  assert.equal(body.provider, "cloudflare_workers_ai");
  assert.equal(body.draft, "Borrador interno asistido por Cloudflare AI.");
  assert.equal(calls, 1);
  const saved = JSON.parse(s.jobs.get(jobId).payload_json).agentExecution;
  assert.equal(saved.mode, "cloudflare_workers_ai");
  assert.equal(saved.provider, "cloudflare_workers_ai");
});

test("four-agent team uses each role-specific portable skill with Cloudflare Workers AI", async () => {
  const s = store();
  let calls = 0;
  const prompts = [];
  const env = {
    ...makeEnv(s, false),
    REGI_AGENT_EXECUTION_ENABLED: "true",
    REGI_CLOUDFLARE_AI_ENABLED: "true",
    REGI_CLOUDFLARE_AI_FREE_CONFIRMED: "true",
    AI: {
      async run(model, input) {
        calls++;
        prompts.push(input.messages[0].content);
        assert.equal(model, "@cf/zai-org/glm-4.7-flash");
        assert.deepEqual(input.chat_template_kwargs, { enable_thinking: false, clear_thinking: true });
        assert.equal(input.max_completion_tokens, 700);
        assert.equal(input.messages[1].role, "user");
        return { response: "Resultado revisable del equipo." };
      }
    }
  };
  const res = await worker.fetch(teamReq({ jobId }), env);
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.mode, "cloudflare_workers_ai");
  assert.equal(body.provider, "cloudflare_workers_ai");
  assert.equal(body.providerCalls, 4);
  assert.equal(body.externalActions, false);
  assert.equal(calls, 4);
  assert.equal(body.results.length, 4);
  assert.ok(body.results.every(item => item.mode === "cloudflare_workers_ai" && item.permissions.useAI === true));
  assert.ok(prompts.some(prompt => prompt.includes("Convertir objetivos aprobados")));
  assert.ok(prompts.some(prompt => prompt.includes("Producir investigación útil")));
  assert.ok(prompts.some(prompt => prompt.includes("Crear materiales didácticos útiles")));
  assert.ok(prompts.some(prompt => prompt.includes("Detectar fallos de exactitud")));
  assert.ok(prompts.every(prompt => prompt.includes("\n\nSKILL OPERATIVA REGI")));
  assert.ok(prompts.every(prompt => !prompt.includes("\\\\n\\\\nSKILL OPERATIVA REGI")));
  const saved = JSON.parse(s.jobs.get(jobId).payload_json).agentExecutions;
  assert.equal(saved.length, 4);
  assert.ok(saved.every(item => item.provider === "cloudflare_workers_ai"));
});

test("four-agent Workers AI team executes sequentially to respect free-tier throughput", async () => {
  const s = store();
  let active = 0;
  let maxActive = 0;
  let calls = 0;
  const env = {
    ...makeEnv(s, false),
    REGI_AGENT_EXECUTION_ENABLED: "true",
    REGI_CLOUDFLARE_AI_ENABLED: "true",
    REGI_CLOUDFLARE_AI_FREE_CONFIRMED: "true",
    AI: {
      async run() {
        calls++;
        active++;
        maxActive = Math.max(maxActive, active);
        await new Promise(resolve => setTimeout(resolve, 5));
        active--;
        return { response: "Borrador secuencial de prueba." };
      }
    }
  };
  const res = await worker.fetch(teamReq({ jobId }), env);
  const body = await res.json();
  assert.equal(res.status, 200);
  assert.equal(body.providerCalls, 4);
  assert.equal(calls, 4);
  assert.equal(maxActive, 1);
  assert.equal(body.mode, "cloudflare_workers_ai");
  assert.equal(s.jobs.get(jobId).status, "completed");
});

test("agent status reports Cloudflare AI disabled by default and enabled only after both confirmations", async () => {
  const s = store();
  const off = await worker.fetch(statusReq(), makeEnv(s, false));
  const offBody = await off.json();
  assert.equal(off.status, 200);
  assert.equal(offBody.executionMode, "offline_rules");
  assert.equal(offBody.cloudflareWorkersAIExecutionEnabled, false);
  const onEnv = {
    ...makeEnv(s, false),
    REGI_AGENT_EXECUTION_ENABLED: "true",
    REGI_CLOUDFLARE_AI_ENABLED: "true",
    REGI_CLOUDFLARE_AI_FREE_CONFIRMED: "true",
    AI: { async run() { throw new Error("status must not invoke inference"); } }
  };
  const on = await worker.fetch(statusReq(), onEnv);
  const onBody = await on.json();
  assert.equal(on.status, 200);
  assert.equal(onBody.executionMode, "cloudflare_workers_ai");
  assert.equal(onBody.cloudflareWorkersAIExecutionEnabled, true);
});
