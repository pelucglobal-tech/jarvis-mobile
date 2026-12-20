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

test("agent endpoint requires owner authentication", async () => {
  const s = store();
  const res = await worker.fetch(req({ jobId, agentType: "content" }, false), makeEnv(s));
  assert.equal(res.status, 401);
});

test("agent endpoint is locked by default and makes no provider request", async () => {
  const s = store();
  const originalFetch = globalThis.fetch;
  let calls = 0;
  globalThis.fetch = async () => { calls++; throw new Error("must not call provider"); };
  try {
    const res = await worker.fetch(req({ jobId, agentType: "content" }), makeEnv(s, false));
    assert.equal(res.status, 423);
    assert.equal(calls, 0);
    assert.equal(s.jobs.get(jobId).status, "queued");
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
