/**
 * REGI API — Gemini-only gateway with owner authentication
 * Version: 0.3.0
 *
 * Provider credentials and owner token are Cloudflare Worker secrets.
 * No keys are exposed to the browser. No autonomous external actions.
 */

const VERSION = "0.4.0";
const ALLOWED_ORIGINS = new Set([
  "https://pelucglobal-tech.github.io",
]);

const SYSTEM_RULES = [
  "Eres un motor especializado que trabaja para REGI, coordinador de PELUC GLOBAL GROUP.",
  "El propietario conserva siempre la decisión final.",
  "No realices compras, gastos, publicaciones, contactos externos, contrataciones ni compromisos.",
  "Prepara análisis y propuestas; no afirmes haber ejecutado acciones externas.",
  "Separa hechos, supuestos y recomendaciones. Responde en español salvo que te pidan otro idioma."
].join(" ");

function corsHeaders(origin) {
  const headers = {
    "Vary": "Origin",
    "Access-Control-Allow-Methods": "GET, PUT, POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization",
    "Access-Control-Max-Age": "86400",
  };
  if (origin && ALLOWED_ORIGINS.has(origin)) {
    headers["Access-Control-Allow-Origin"] = origin;
  }
  return headers;
}

function json(data, status = 200, origin = "") {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
      "Referrer-Policy": "no-referrer",
      ...corsHeaders(origin),
    },
  });
}

function configured(env, name) {
  return typeof env[name] === "string" && env[name].length > 0;
}

function constantTimeEqual(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

function base64UrlEncode(bytes) {
  let binary = "";
  for (const byte of bytes) binary += String.fromCharCode(byte);
  return btoa(binary).replace(/=/g, "").replace(/\+/g, "-").replace(/\//g, "_");
}

function base64UrlDecode(value) {
  const normalized = value.replace(/-/g, "+").replace(/_/g, "/");
  const binary = atob(normalized + "=".repeat((4 - normalized.length % 4) % 4));
  return Uint8Array.from(binary, char => char.charCodeAt(0));
}

async function sessionKey(ownerToken, usage) {
  const material = await crypto.subtle.importKey(
    "raw", new TextEncoder().encode(ownerToken),
    { name: "HMAC", hash: "SHA-256" }, false, usage
  );
  return material;
}

async function createSessionToken(ownerToken) {
  const payload = base64UrlEncode(new TextEncoder().encode(JSON.stringify({
    typ: "regi-owner-session",
    exp: Math.floor(Date.now() / 1000) + 15 * 60
  })));
  const key = await sessionKey(ownerToken, ["sign"]);
  const signature = new Uint8Array(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(payload)));
  return payload + "." + base64UrlEncode(signature);
}

async function isValidSessionToken(token, ownerToken) {
  if (typeof token !== "string" || token.length > 1024) return false;
  const parts = token.split(".");
  if (parts.length !== 2) return false;
  try {
    const payloadBytes = base64UrlDecode(parts[0]);
    const payload = JSON.parse(new TextDecoder().decode(payloadBytes));
    if (payload?.typ !== "regi-owner-session"
        || !Number.isSafeInteger(payload.exp)
        || payload.exp <= Math.floor(Date.now() / 1000)
        || payload.exp > Math.floor(Date.now() / 1000) + 16 * 60) return false;
    const key = await sessionKey(ownerToken, ["verify"]);
    return await crypto.subtle.verify("HMAC", key, base64UrlDecode(parts[1]), new TextEncoder().encode(parts[0]));
  } catch {
    return false;
  }
}

function authorizedOwnerToken(request, ownerToken) {
  const header = request.headers.get("Authorization") || "";
  const supplied = header.startsWith("Bearer ") ? header.slice(7) : "";
  return constantTimeEqual(supplied, ownerToken);
}

async function authorized(request, env) {
  const expected = env.REGI_OWNER_TOKEN;
  if (!expected || expected.length < 32) return false;
  const header = request.headers.get("Authorization") || "";
  const supplied = header.startsWith("Bearer ") ? header.slice(7) : "";
  if (constantTimeEqual(supplied, expected)) return true;
  return await isValidSessionToken(supplied, expected);
}


const MAX_SYNC_BYTES = 200 * 1024;
const SYNC_CATEGORIES = new Set([
  "tasks", "departments", "agents", "agentProposals", "memory",
  "decisions", "ideas", "activity", "objectives", "knowledge",
  "subtaskReviews", "durableJobs", "productionGate", "productionPipeline"
]);

function isValidSyncSnapshot(value) {
  if (!value || typeof value !== "object" || Array.isArray(value)
      || value.schemaVersion !== 1
      || !value.categories || typeof value.categories !== "object"
      || Array.isArray(value.categories)) return false;
  if (Object.keys(value).some(key => key !== "schemaVersion" && key !== "categories")) return false;
  return Object.entries(value.categories).every(([key, categoryValue]) =>
    SYNC_CATEGORIES.has(key) && categoryValue !== null && typeof categoryValue === "object"
  );
}

function containsSensitiveField(value, depth = 0) {
  if (depth > 12) return true;
  if (Array.isArray(value)) return value.some(item => containsSensitiveField(item, depth + 1));
  if (!value || typeof value !== "object") return false;
  return Object.entries(value).some(([key, child]) =>
    /token|secret|password|credential|api.?key|authorization/i.test(key)
      || containsSensitiveField(child, depth + 1)
  );
}

async function readJsonBodyLimited(request, maxBytes) {
  const declaredLength = Number(request.headers.get("Content-Length") || 0);
  if (declaredLength > maxBytes) return { error: "too_large" };
  if (!request.body) return { error: "invalid_json" };
  const reader = request.body.getReader();
  const decoder = new TextDecoder("utf-8", { fatal: true });
  let total = 0;
  let raw = "";
  try {
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      total += value.byteLength;
      if (total > maxBytes) {
        try { await reader.cancel("body_too_large"); } catch {}
        return { error: "too_large" };
      }
      raw += decoder.decode(value, { stream: true });
    }
    raw += decoder.decode();
    try { return { value: JSON.parse(raw) }; }
    catch { return { error: "invalid_json" }; }
  } catch {
    try { await reader.cancel("body_read_failed"); } catch {}
    return { error: "invalid_json" };
  } finally {
    try { reader.releaseLock(); } catch {}
  }
}

async function handleSync(request, env, origin) {
  if (request.method !== "GET" && request.method !== "PUT") {
    return json({ ok: false, error: "method_not_allowed" }, 405, origin);
  }
  if (!await authorized(request, env)) {
    return json({ ok: false, error: "owner_authentication_required" }, 401, origin);
  }
  if (!env.REGI_DB || typeof env.REGI_DB.prepare !== "function") {
    return json({
      ok: false,
      error: "cloud_sync_not_configured",
      message: "La sincronización compartida está preparada, pero falta crear y vincular la base de datos D1."
    }, 503, origin);
  }

  if (request.method === "GET") {
    const row = await env.REGI_DB.prepare(
      "SELECT revision, data_json, updated_at FROM regi_sync_state WHERE id = 1"
    ).first();
    if (!row) return json({ ok: false, error: "sync_state_not_initialized" }, 503, origin);
    if (!Number.isSafeInteger(row.revision) || row.revision < 0
        || typeof row.data_json !== "string"
        || new TextEncoder().encode(row.data_json).length > MAX_SYNC_BYTES) {
      return json({ ok: false, error: "sync_state_corrupt" }, 500, origin);
    }
    let data;
    try { data = JSON.parse(row.data_json); } catch {
      return json({ ok: false, error: "sync_state_corrupt" }, 500, origin);
    }
    // The initial D1 bootstrap row may contain {}. Expose it as an empty
    // versioned snapshot so the owner can perform the first reviewed upload.
    if (data && typeof data === "object" && !Array.isArray(data)
        && Object.keys(data).length === 0) {
      data = { schemaVersion: 1, categories: {} };
    }
    if (!isValidSyncSnapshot(data) || containsSensitiveField(data)) {
      return json({ ok: false, error: "sync_state_invalid" }, 500, origin);
    }
    return json({ ok: true, revision: row.revision, updatedAt: row.updated_at, data }, 200, origin);
  }

  const declaredLength = Number(request.headers.get("Content-Length") || 0);
  if (declaredLength > MAX_SYNC_BYTES) {
    return json({ ok: false, error: "sync_payload_too_large" }, 413, origin);
  }
  let rawBody;
  try { rawBody = await request.text(); } catch {
    return json({ ok: false, error: "invalid_json" }, 400, origin);
  }
  if (new TextEncoder().encode(rawBody).length > MAX_SYNC_BYTES) {
    return json({ ok: false, error: "sync_payload_too_large" }, 413, origin);
  }
  let body;
  try { body = JSON.parse(rawBody); } catch {
    return json({ ok: false, error: "invalid_json" }, 400, origin);
  }
  if (!body || Object.keys(body).some(key => key !== "expectedRevision" && key !== "data")
      || !Number.isSafeInteger(body.expectedRevision) || body.expectedRevision < 0
      || body.expectedRevision === Number.MAX_SAFE_INTEGER
      || !body.data || typeof body.data !== "object" || Array.isArray(body.data)) {
    return json({ ok: false, error: "invalid_sync_payload" }, 400, origin);
  }
  if (containsSensitiveField(body.data)) {
    return json({
      ok: false,
      error: "sensitive_fields_blocked",
      message: "No se sincronizan contraseñas, tokens, claves ni credenciales."
    }, 400, origin);
  }
  if (!isValidSyncSnapshot(body.data)) {
    return json({
      ok: false,
      error: "invalid_sync_snapshot",
      message: "La copia debe usar schemaVersion 1 y categorías admitidas por REGI."
    }, 400, origin);
  }
  const serialized = JSON.stringify(body.data);
  if (new TextEncoder().encode(serialized).length > MAX_SYNC_BYTES) {
    return json({ ok: false, error: "sync_payload_too_large" }, 413, origin);
  }

  const result = await env.REGI_DB.prepare(
    "UPDATE regi_sync_state SET revision = revision + 1, data_json = ?, updated_at = strftime('%Y-%m-%dT%H:%M:%fZ', 'now') WHERE id = 1 AND revision = ?"
  ).bind(serialized, body.expectedRevision).run();
  if (!result?.success) return json({ ok: false, error: "sync_write_failed" }, 503, origin);
  if (result.meta?.changes !== 1) {
    return json({ ok: false, error: "sync_revision_conflict" }, 409, origin);
  }
  const row = await env.REGI_DB.prepare(
    "SELECT revision, updated_at FROM regi_sync_state WHERE id = 1"
  ).first();
  return json({ ok: true, revision: row.revision, updatedAt: row.updated_at }, 200, origin);
}


const MAX_JOB_BYTES = 16 * 1024;
const MAX_JOB_STEPS = 20;
const JOB_SCOPES = new Set(["internal", "external"]);
const JOB_STATUSES = new Set(["queued", "running", "paused", "blocked", "completed", "failed", "cancelled"]);

function hasSensitiveJobField(value, depth = 0) {
  if (depth > 8) return true;
  if (Array.isArray(value)) return value.some(item => hasSensitiveJobField(item, depth + 1));
  if (!value || typeof value !== "object") return false;
  return Object.entries(value).some(([key, child]) =>
    /token|secret|password|credential|api.?key|authorization/i.test(key)
      || hasSensitiveJobField(child, depth + 1)
  );
}

function cleanJobText(value, max) {
  return typeof value === "string" ? value.trim().replace(/\s+/g, " ").slice(0, max) : "";
}

async function handleJobs(request, env, origin, jobId = null, approvalAction = false) {
  if (!await authorized(request, env)) {
    return json({ ok: false, error: "owner_authentication_required" }, 401, origin);
  }
  if (!env.REGI_DB || typeof env.REGI_DB.prepare !== "function") {
    return json({ ok: false, error: "job_storage_not_configured" }, 503, origin);
  }

  async function readBoundedJson(maxBytes) {
    const declaredLength = Number(request.headers.get("Content-Length") || 0);
    if (declaredLength > maxBytes) return { error: "too_large" };
    const raw = await request.text();
    if (new TextEncoder().encode(raw).length > maxBytes) return { error: "too_large" };
    try { return { value: JSON.parse(raw) }; }
    catch { return { error: "invalid_json" }; }
  }

  if (approvalAction) {
    if (request.method !== "POST") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
    const parsed = await readBoundedJson(4096);
    if (parsed.error === "too_large") return json({ ok: false, error: "job_payload_too_large" }, 413, origin);
    if (parsed.error) return json({ ok: false, error: parsed.error }, 400, origin);
    const body = parsed.value;
    if (!body || Object.keys(body).length !== 1 || !["approved", "rejected"].includes(body.decision)) {
      return json({ ok: false, error: "invalid_approval_decision" }, 400, origin);
    }
    const current = await env.REGI_DB.prepare(
      "SELECT job_id, scope, status, approval, revision FROM regi_jobs WHERE job_id = ?"
    ).bind(jobId).first();
    if (!current) return json({ ok: false, error: "job_not_found" }, 404, origin);
    if (current.scope !== "external" || current.status !== "queued" || current.approval !== "pending") {
      return json({ ok: false, error: "approval_not_available" }, 409, origin);
    }
    const nextStatus = body.decision === "rejected" ? "cancelled" : "queued";
    const timestamp = new Date().toISOString();
    const eventId = crypto.randomUUID();
    const results = await env.REGI_DB.batch([
      env.REGI_DB.prepare(
        "UPDATE regi_jobs SET approval = ?, status = ?, revision = revision + 1, updated_at = ? WHERE job_id = ? AND revision = ? AND scope = 'external' AND status = 'queued' AND approval = 'pending'"
      ).bind(body.decision, nextStatus, timestamp, jobId, current.revision),
      env.REGI_DB.prepare(
        "INSERT INTO regi_job_events(event_id, job_id, event_type, details_json, created_at) SELECT ?, job_id, ?, '{}', ? FROM regi_jobs WHERE job_id = ? AND revision = ?"
      ).bind(eventId, "owner_approval_" + body.decision, timestamp, jobId, current.revision + 1)
    ]);
    if (!results?.[0]?.success || results[0].meta?.changes !== 1) {
      return json({ ok: false, error: "job_revision_conflict" }, 409, origin);
    }
    return json({ ok: true, jobId, status: nextStatus, approval: body.decision, note: "La aprobación registra la decisión del propietario; no ejecuta la tarea." }, 200, origin);
  }

  if (jobId) {
    if (request.method !== "GET") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
    const row = await env.REGI_DB.prepare(
      "SELECT job_id, title, scope, status, approval, payload_json, revision, created_at, updated_at FROM regi_jobs WHERE job_id = ?"
    ).bind(jobId).first();
    if (!row) return json({ ok: false, error: "job_not_found" }, 404, origin);
    let payload;
    try { payload = JSON.parse(row.payload_json); } catch { return json({ ok: false, error: "job_record_corrupt" }, 500, origin); }
    const events = await env.REGI_DB.prepare(
      "SELECT event_type, details_json, created_at FROM regi_job_events WHERE job_id = ? ORDER BY created_at ASC LIMIT 200"
    ).bind(jobId).all();
    return json({ ok: true, job: { ...row, payload, events: events.results || [] } }, 200, origin);
  }

  if (request.method === "GET") {
    const url = new URL(request.url);
    const rawLimit = url.searchParams.get("limit");
    const limit = rawLimit === null ? 50 : Number(rawLimit);
    const beforeUpdatedAt = url.searchParams.get("beforeUpdatedAt");
    const beforeJobId = url.searchParams.get("beforeJobId");
    if (!Number.isInteger(limit) || limit < 1 || limit > 100 ||
        ((beforeUpdatedAt === null) !== (beforeJobId === null)) ||
        (beforeUpdatedAt !== null && (beforeUpdatedAt.length > 40 ||
          !Number.isFinite(Date.parse(beforeUpdatedAt)) ||
          !/^[a-f0-9-]{36}$/i.test(beforeJobId)))) {
      return json({ ok: false, error: "invalid_job_list_cursor" }, 400, origin);
    }
    const query = beforeUpdatedAt === null
      ? "SELECT job_id, title, scope, status, approval, revision, created_at, updated_at, json_extract(payload_json, '$.metadata.sourceTaskId') AS source_task_id FROM regi_jobs ORDER BY updated_at DESC, job_id DESC LIMIT ?"
      : "SELECT job_id, title, scope, status, approval, revision, created_at, updated_at, json_extract(payload_json, '$.metadata.sourceTaskId') AS source_task_id FROM regi_jobs WHERE updated_at < ? OR (updated_at = ? AND job_id < ?) ORDER BY updated_at DESC, job_id DESC LIMIT ?";
    const statement = env.REGI_DB.prepare(query);
    const rows = (beforeUpdatedAt === null
      ? await statement.bind(limit + 1).all()
      : await statement.bind(beforeUpdatedAt, beforeUpdatedAt, beforeJobId, limit + 1).all()).results || [];
    const hasMore = rows.length > limit;
    const jobs = rows.slice(0, limit);
    const last = jobs[jobs.length - 1];
    const nextCursor = hasMore && last
      ? { beforeUpdatedAt: last.updated_at, beforeJobId: last.job_id }
      : null;
    return json({ ok: true, jobs, hasMore, nextCursor }, 200, origin);
  }
  if (request.method !== "POST") return json({ ok: false, error: "method_not_allowed" }, 405, origin);

  const parsed = await readBoundedJson(MAX_JOB_BYTES);
  if (parsed.error === "too_large") return json({ ok: false, error: "job_payload_too_large" }, 413, origin);
  if (parsed.error) return json({ ok: false, error: parsed.error }, 400, origin);
  const body = parsed.value;
  if (!body || Object.keys(body).some(key => !["title", "description", "scope", "steps", "metadata"].includes(key))) {
    return json({ ok: false, error: "invalid_job_fields" }, 400, origin);
  }
  const title = cleanJobText(body.title, 140);
  const description = cleanJobText(body.description, 1000);
  const scope = body.scope === undefined ? "internal" : body.scope;
  if (!title || !JOB_SCOPES.has(scope) || !Array.isArray(body.steps)
      || body.steps.length < 1 || body.steps.length > MAX_JOB_STEPS
      || (body.metadata !== undefined && (!body.metadata || typeof body.metadata !== "object" || Array.isArray(body.metadata)))) {
    return json({ ok: false, error: "invalid_job_definition" }, 400, origin);
  }
  if (hasSensitiveJobField(body)) return json({ ok: false, error: "sensitive_fields_blocked" }, 400, origin);
  const sourceTaskId = body.metadata?.sourceTaskId;
  if (sourceTaskId !== undefined &&
      (typeof sourceTaskId !== "string" || !/^[A-Za-z0-9._:-]{1,120}$/.test(sourceTaskId))) {
    return json({ ok: false, error: "invalid_source_task_id" }, 400, origin);
  }
  async function findExistingSourceTask() {
    if (!sourceTaskId) return null;
    return env.REGI_DB.prepare(
      "SELECT job_id, title, scope, status, approval, payload_json, revision, created_at, updated_at FROM regi_jobs WHERE json_extract(payload_json, '$.metadata.sourceTaskId') = ? LIMIT 1"
    ).bind(sourceTaskId).first();
  }
  const existingSourceTask = await findExistingSourceTask();
  if (existingSourceTask) {
    let existingPayload = {};
    try { existingPayload = JSON.parse(existingSourceTask.payload_json); } catch { return json({ ok: false, error: "job_record_corrupt" }, 500, origin); }
    return json({
      ok: true, duplicate: true,
      job: { id: existingSourceTask.job_id, title: existingSourceTask.title, scope: existingSourceTask.scope,
        status: existingSourceTask.status, approval: existingSourceTask.approval,
        createdAt: existingSourceTask.created_at, steps: existingPayload.steps || [] },
      note: "Esta tarea de origen ya está guardada en la cola persistente; no se ha creado un duplicado."
    }, 200, origin);
  }
  const steps = [];
  const stepIds = new Set();
  for (let index = 0; index < body.steps.length; index++) {
    const step = body.steps[index];
    if (!step || typeof step !== "object" || Array.isArray(step)
        || Object.keys(step).some(key => !["id", "title"].includes(key))) {
      return json({ ok: false, error: "invalid_job_step" }, 400, origin);
    }
    const stepTitle = cleanJobText(step.title, 180);
    const stepId = cleanJobText(step.id || ("step_" + (index + 1)), 60);
    if (!stepTitle || !stepId || stepIds.has(stepId)) return json({ ok: false, error: "invalid_or_duplicate_step" }, 400, origin);
    stepIds.add(stepId);
    steps.push({ id: stepId, title: stepTitle, status: "pending" });
  }
  const payload = { description, steps, metadata: body.metadata || {} };
  const serialized = JSON.stringify(payload);
  if (new TextEncoder().encode(serialized).length > MAX_JOB_BYTES) {
    return json({ ok: false, error: "job_payload_too_large" }, 413, origin);
  }

  const jobIdNew = crypto.randomUUID();
  const timestamp = new Date().toISOString();
  const approval = scope === "external" ? "pending" : "not_required";
  const eventId = crypto.randomUUID();
  let results;
  try {
    results = await env.REGI_DB.batch([
      env.REGI_DB.prepare(
        "INSERT INTO regi_jobs(job_id,title,scope,status,approval,payload_json,revision,created_at,updated_at) VALUES(?,?,?,'queued',?,?,1,?,?)"
      ).bind(jobIdNew, title, scope, approval, serialized, timestamp, timestamp),
      env.REGI_DB.prepare(
        "INSERT INTO regi_job_events(event_id,job_id,event_type,details_json,created_at) VALUES(?,?, 'created', '{}', ?)"
      ).bind(eventId, jobIdNew, timestamp)
    ]);
  } catch (error) {
    // The unique JSON index closes the race when two devices submit the same source task concurrently.
    const duplicate = await findExistingSourceTask();
    if (duplicate) {
      let duplicatePayload = {};
      try { duplicatePayload = JSON.parse(duplicate.payload_json); } catch { return json({ ok: false, error: "job_record_corrupt" }, 500, origin); }
      return json({
        ok: true, duplicate: true,
        job: { id: duplicate.job_id, title: duplicate.title, scope: duplicate.scope, status: duplicate.status,
          approval: duplicate.approval, createdAt: duplicate.created_at, steps: duplicatePayload.steps || [] },
        note: "Esta tarea de origen ya está guardada en la cola persistente; no se ha creado un duplicado."
      }, 200, origin);
    }
    return json({ ok: false, error: "job_create_failed" }, 503, origin);
  }
  if (!results?.every(result => result?.success)) return json({ ok: false, error: "job_create_failed" }, 503, origin);
  return json({
    ok: true, duplicate: false,
    job: { id: jobIdNew, title, scope, status: "queued", approval, createdAt: timestamp, steps },
    note: "Tarea guardada en la cola persistente. El almacenamiento no inicia su ejecución."
  }, 201, origin);
}

async function handleJobControl(request, env, origin, jobId) {
  if (request.method !== "POST") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
  if (!await authorized(request, env)) {
    return json({ ok: false, error: "owner_authentication_required" }, 401, origin);
  }
  if (!env.REGI_DB || typeof env.REGI_DB.prepare !== "function") {
    return json({ ok: false, error: "job_storage_not_configured" }, 503, origin);
  }
  const parsed = await readJsonBodyLimited(request, 4096);
  if (parsed.error === "too_large") {
    return json({ ok: false, error: "job_payload_too_large" }, 413, origin);
  }
  if (parsed.error) return json({ ok: false, error: "invalid_json" }, 400, origin);
  const body = parsed.value;
  if (!body || Array.isArray(body) || typeof body !== "object"
      || Object.keys(body).some(key => !["action", "expectedRevision"].includes(key))
      || !Number.isSafeInteger(body.expectedRevision) || body.expectedRevision < 1
      || !["pause", "resume", "cancel", "retry"].includes(body.action)) {
    return json({ ok: false, error: "invalid_job_control" }, 400, origin);
  }
  const current = await env.REGI_DB.prepare(
    "SELECT job_id, scope, status, approval, revision FROM regi_jobs WHERE job_id = ?"
  ).bind(jobId).first();
  if (!current) return json({ ok: false, error: "job_not_found" }, 404, origin);
  if (current.revision !== body.expectedRevision) {
    return json({ ok: false, error: "job_revision_conflict" }, 409, origin);
  }
  const transitions = {
    pause: { from: ["queued"], to: "paused" },
    resume: { from: ["paused"], to: "queued" },
    cancel: { from: ["queued", "paused", "blocked", "failed"], to: "cancelled" },
    retry: { from: ["failed"], to: "queued" },
  };
  const transition = transitions[body.action];
  if (!transition.from.includes(current.status)) {
    return json({ ok: false, error: "job_transition_not_allowed" }, 409, origin);
  }
  if ((body.action === "resume" || body.action === "retry")
      && current.scope === "external" && current.approval !== "approved") {
    return json({ ok: false, error: "owner_approval_required" }, 403, origin);
  }
  const nextRevision = current.revision + 1;
  if (!Number.isSafeInteger(nextRevision)) {
    return json({ ok: false, error: "job_revision_exhausted" }, 409, origin);
  }
  const timestamp = new Date().toISOString();
  const eventId = crypto.randomUUID();
  const details = JSON.stringify({
    action: body.action, previousStatus: current.status, newStatus: transition.to,
    revision: nextRevision, executionStarted: false,
  });
  const results = await env.REGI_DB.batch([
    env.REGI_DB.prepare(
      "UPDATE regi_jobs SET status = ?, revision = revision + 1, updated_at = ? WHERE job_id = ? AND revision = ? AND status = ?"
    ).bind(transition.to, timestamp, jobId, body.expectedRevision, current.status),
    env.REGI_DB.prepare(
      "INSERT INTO regi_job_events(event_id, job_id, event_type, details_json, created_at) SELECT ?, job_id, ?, ?, ? FROM regi_jobs WHERE job_id = ? AND revision = ?"
    ).bind(eventId, "owner_" + body.action, details, timestamp, jobId, nextRevision)
  ]);
  if (!results?.[0]?.success || results[0].meta?.changes !== 1
      || !results?.[1]?.success || results[1].meta?.changes !== 1) {
    return json({ ok: false, error: "job_revision_conflict" }, 409, origin);
  }
  return json({
    ok: true, jobId, status: transition.to, revision: nextRevision,
    note: "Control registrado. Esta operación no inicia la ejecución de la tarea."
  }, 200, origin);
}

async function readProviderError(response) {
  try {
    const data = await response.json();
    return data?.error?.message || data?.message || "El proveedor rechazó la solicitud.";
  } catch {
    return "El proveedor devolvió una respuesta no válida.";
  }
}

async function askGeminiOnly(env, message) {
  // Try the general Flash model first; fall back to Flash-Lite only on capacity errors.
  const primaryModel = env.GEMINI_MODEL || "gemini-3.7-flash";
  const models = [...new Set([primaryModel, "gemini-3.5-flash-lite"])];
  let lastError = null;

  for (const model of models) {
    let response;
    try {
      response = await fetch("https://generativelanguage.googleapis.com/v1beta/interactions", {
        method: "POST",
        headers: {
          "x-goog-api-key": env.GEMINI_API_KEY,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          model,
          input: SYSTEM_RULES + "\n\nSolicitud del propietario: " + message,
          generation_config: { thinking_level: "low", max_output_tokens: 800 },
          store: false,
        }),
        // Keep each attempt short enough to allow the fallback before the browser gives up.
        signal: AbortSignal.timeout(18000),
      });
    } catch (error) {
      lastError = error;
      const timedOut = error?.name === "TimeoutError" || /timeout|aborted/i.test(String(error?.message || ""));
      if (timedOut && model !== models[models.length - 1]) continue;
      throw lastError;
    }

    if (!response.ok) {
      const detail = await readProviderError(response);
      lastError = new Error(detail);
      lastError.status = response.status;
      const retryable = [408, 429, 500, 502, 503, 504].includes(response.status)
        || /high demand|overloaded|capacity|temporarily unavailable|resource exhausted|timeout/i.test(detail);
      if (retryable && model !== models[models.length - 1]) continue;
      throw lastError;
    }

    const data = await response.json();
    const output = data.output_text || (data.steps || [])
      .filter(step => step.type === "model_output")
      .flatMap(step => step.content || [])
      .filter(part => part.type === "text")
      .map(part => part.text || "")
      .join("\n");
    if (!output) throw new Error("Gemini no devolvió texto.");
    return { provider: "gemini", model: data.model || model, text: output };
  }

  throw lastError || new Error("Gemini no está disponible temporalmente.");
}


async function askGemini(env, message) {
  // Free-only safeguard: never switch to another provider automatically.
  // If Gemini's free quota or capacity is unavailable, stop and report the error.
  return await askGeminiOnly(env, message);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin") || "";

    if (origin && !ALLOWED_ORIGINS.has(origin)) {
      return json({ ok: false, error: "origin_not_allowed" }, 403, "");
    }

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders(origin) });
    }

    if (url.pathname === "/" || url.pathname === "/api/health") {
      if (request.method !== "GET") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
      return json({
        ok: true,
        service: "REGI API",
        version: VERSION,
        status: "gemini_only_gateway_ready",
        message: "Pasarela limitada a Gemini. Los proveedores con coste potencial están bloqueados.",
      }, 200, origin);
    }

    if (url.pathname === "/api/auth/session") {
      if (request.method !== "POST") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
      const ownerToken = env.REGI_OWNER_TOKEN;
      if (!ownerToken || ownerToken.length < 32 || !await authorizedOwnerToken(request, ownerToken)) {
        return json({ ok: false, error: "owner_authentication_required" }, 401, origin);
      }
      const accessToken = await createSessionToken(ownerToken);
      return json({
        ok: true,
        accessToken,
        tokenType: "Bearer",
        expiresIn: 900,
        note: "Sesión temporal de 15 minutos. No guardar en almacenamiento persistente."
      }, 200, origin);
    }

    if (url.pathname === "/api/jobs") {
      try { return await handleJobs(request, env, origin); }
      catch { return json({ ok: false, error: "job_storage_unavailable" }, 503, origin); }
    }

    const jobControlMatch = url.pathname.match(/^\/api\/jobs\/([a-f0-9-]{36})\/control$/i);
    if (jobControlMatch) {
      try { return await handleJobControl(request, env, origin, jobControlMatch[1]); }
      catch { return json({ ok: false, error: "job_storage_unavailable" }, 503, origin); }
    }

    const jobMatch = url.pathname.match(/^\/api\/jobs\/([a-f0-9-]{36})(\/approve)?$/i);
    if (jobMatch) {
      try { return await handleJobs(request, env, origin, jobMatch[1], Boolean(jobMatch[2])); }
      catch { return json({ ok: false, error: "job_storage_unavailable" }, 503, origin); }
    }

    if (url.pathname === "/api/sync/state") {
      try { return await handleSync(request, env, origin); }
      catch { return json({ ok: false, error: "sync_storage_unavailable" }, 503, origin); }
    }

    if (url.pathname === "/api/ai/status") {
      if (request.method !== "GET") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
      if (!await authorized(request, env)) {
        return json({ ok: false, error: "owner_authentication_required" }, 401, origin);
      }
      return json({
        ok: true,
        ownerAuthenticationConfigured: true,
        providers: {
          gemini: configured(env, "GEMINI_API_KEY"),
        },
        note: "Solo se informa del proveedor permitido; la configuración no garantiza cuota ni disponibilidad.",
      }, 200, origin);
    }

    if (url.pathname === "/api/ai/chat") {
      if (request.method !== "POST") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
      if (!await authorized(request, env)) {
        return json({ ok: false, error: "owner_authentication_required" }, 401, origin);
      }
      let body;
      try { body = await request.json(); } catch {
        return json({ ok: false, error: "invalid_json" }, 400, origin);
      }
      const provider = body?.provider;
      const message = typeof body?.message === "string" ? body.message.trim() : "";
      // Free-only safeguard: block paid-provider routes even if secrets exist.
      if (provider !== "gemini") {
        return json({
          ok: false,
          error: "provider_blocked_by_free_only_policy",
          message: "REGI no permite proveedores que puedan generar cargos. Solo se permite Gemini; verifica su cuota gratuita antes de usarlo.",
          allowed: ["gemini"]
        }, 403, origin);
      }
      if (!message || message.length > 8000) {
        return json({ ok: false, error: "message_must_be_between_1_and_8000_characters" }, 400, origin);
      }
      const keyName = "GEMINI_API_KEY";
      if (!configured(env, keyName)) {
        return json({ ok: false, error: "provider_not_configured", provider }, 409, origin);
      }
      try {
        const result = await askGemini(env, message);
        return json({ ok: true, result }, 200, origin);
      } catch (error) {
        return json({
          ok: false,
          error: "provider_request_failed",
          provider,
          message: String(error?.message || "Error del proveedor").slice(0, 300),
        }, 502, origin);
      }
    }

    if (url.pathname === "/api/research/scholar") {
      // Free-only safeguard: ScholarAI may require paid API usage.
      // Keep the endpoint disabled until a verified zero-cost plan is confirmed.
      if (request.method !== "POST") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
      if (!await authorized(request, env)) {
        return json({ ok: false, error: "owner_authentication_required" }, 401, origin);
      }
      return json({
        ok: false,
        error: "provider_blocked_by_free_only_policy",
        message: "La búsqueda ScholarAI está desactivada para proteger el presupuesto de 0 €. REGI no enviará consultas a servicios con coste no verificado."
      }, 403, origin);
    }

    if (url.pathname === "/api/google/status") {
      if (request.method !== "GET") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
      return json({
        ok: true,
        provider: "google",
        connected: false,
        capabilities: { drive: false, sheets: false },
        message: "Google Drive y Sheets OAuth todavía no están configurados.",
      }, 200, origin);
    }

    return json({ ok: false, error: "not_found" }, 404, origin);
  },
};

test("AI chat rejects oversized chunked request bodies before provider access", async () => {
  const store = jobsDb();
  let cancelled = false;
  const stream = new ReadableStream({
    start(controller) { controller.enqueue(new TextEncoder().encode(JSON.stringify({provider:"gemini",message:"x".repeat(20*1024)}))); },
    cancel() { cancelled = true; }
  });
  const request = new Request(base + "/api/ai/chat", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: stream,
    duplex: "half"
  });
  const response = await worker.fetch(request, { ...env(store), GEMINI_API_KEY: "test-key" });
  assert.equal(response.status, 413);
  assert.equal((await response.json()).error, "message_payload_too_large");
  assert.equal(cancelled, true);
  assert.equal(request.body.locked, false);
});

test("AI chat rejects malformed UTF-8 before provider access", async () => {
  const store = jobsDb();
  const stream = new ReadableStream({
    start(controller) { controller.enqueue(new Uint8Array([0xc3, 0x28])); controller.close(); }
  });
  const request = new Request(base + "/api/ai/chat", {
    method: "POST",
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" },
    body: stream,
    duplex: "half"
  });
  const response = await worker.fetch(request, { ...env(store), GEMINI_API_KEY: "test-key" });
  assert.equal(response.status, 400);
  assert.equal((await response.json()).error, "invalid_json");
  assert.equal(request.body.locked, false);
});

