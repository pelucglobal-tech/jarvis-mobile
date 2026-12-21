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
            if (!row || row.status !== "running" || row.revision !== revision) return { success: true, meta: { changes: 0 } };
            jobs.set(id, { ...row, status: "failed", revision: revision + 1, updated_at });
            return { success: true, meta: { changes: 1 } };
          }
          if (sql.startsWith("INSERT INTO regi_job_events")) {
            events.push({ event_type: sql.includes("'agent_completed'") ? "agent_completed" : "agent_failed", details_json: values[2] });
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
