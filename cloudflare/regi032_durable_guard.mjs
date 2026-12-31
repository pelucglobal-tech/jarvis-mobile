// Disabled by default. Local tests use fake D1 and callback; this cannot certify provider quota.
export const PILOT_MODEL = "@cf/zai-org/glm-4.7-flash";
const ID = /^[0-9a-f]{32}$/;
const validTime = n => Number.isSafeInteger(n) && n >= 0;
const clock = () => Date.now();
const BLOCKED = () => new Error("REGI032_PILOT_BLOCKED");
const STOPPED = () => new Error("REGI032_PILOT_STOPPED");
export function pilotConfigured(env) {
  return Boolean(env && env.REGI_CLOUDFLARE_AI_ENABLED === "true"
    && env.REGI_CLOUDFLARE_AI_FREE_CONFIRMED === "true"
    && env.REGI_CLOUDFLARE_AI_PILOT_APPROVED === "true"
    && typeof env.REGI_CLOUDFLARE_AI_LEASE_ID === "string" && ID.test(env.REGI_CLOUDFLARE_AI_LEASE_ID)
    && (env.REGI_CLOUDFLARE_AI_MODEL === undefined || env.REGI_CLOUDFLARE_AI_MODEL === PILOT_MODEL)
    && typeof env.REGI_DB?.prepare === "function" && typeof env.AI?.run === "function");
}
const READ = `SELECT lease_id,model,cap,issued_at,expires_at,last_seen,used,stopped,nonce FROM regi032_leases WHERE lease_id=?`;
const CLAIM = `UPDATE regi032_leases SET used=used+1,nonce=?,last_seen=? WHERE lease_id=? AND model=? AND typeof(cap)='integer' AND cap BETWEEN 1 AND 3 AND typeof(issued_at)='integer' AND issued_at>=0 AND typeof(expires_at)='integer' AND expires_at>issued_at AND expires_at-issued_at<=900000 AND typeof(last_seen)='integer' AND last_seen>=issued_at AND last_seen<expires_at AND last_seen<=? AND expires_at>? AND typeof(used)='integer' AND used>=0 AND used<cap AND typeof(stopped)='integer' AND stopped=0 AND nonce IS NULL`;
const FINISH = `UPDATE regi032_leases SET nonce=NULL,last_seen=? WHERE lease_id=? AND nonce=? AND stopped=0 AND last_seen<=? AND expires_at>?`;
const STOP = `UPDATE regi032_leases SET stopped=1 WHERE lease_id=?`;
function healthy(row, id, now) {
  return Boolean(row && row.lease_id === id && row.model === PILOT_MODEL
    && Number.isSafeInteger(row.cap) && row.cap >= 1 && row.cap <= 3
    && validTime(row.issued_at) && validTime(row.expires_at) && validTime(row.last_seen)
    && row.issued_at <= row.last_seen && row.last_seen <= now && now < row.expires_at
    && row.expires_at - row.issued_at <= 900000
    && Number.isSafeInteger(row.used) && row.used >= 0 && row.used < row.cap
    && row.stopped === 0 && row.nonce === null);
}
async function stop(db, id) {
  try { await db.prepare(STOP).bind(id).run(); } catch { /* fail closed; busy ticket remains */ }
}
async function changed(db, sql, ...values) {
  const result = await db.prepare(sql).bind(...values).run();
  return result?.success === true && result?.meta?.changes === 1;
}
export async function pilotAvailable(env) {
  if (!pilotConfigured(env)) return false;
  try {
    const now = clock();
    return validTime(now) && healthy(await env.REGI_DB.prepare(READ).bind(env.REGI_CLOUDFLARE_AI_LEASE_ID).first(), env.REGI_CLOUDFLARE_AI_LEASE_ID, now);
  } catch { return false; }
}
export async function runPilot(env, callback) {
  if (!pilotConfigured(env) || typeof callback !== "function") throw BLOCKED();
  const id = env.REGI_CLOUDFLARE_AI_LEASE_ID, db = env.REGI_DB;
  const now = clock();
  if (!validTime(now)) throw BLOCKED();
  // Generate a unique, persisted in-flight identifier. An ambiguous claim never calls AI.
  const nonce = globalThis.crypto?.randomUUID?.().replaceAll("-", "");
  if (!nonce || !ID.test(nonce)) throw BLOCKED();
  let claimed;
  try { claimed = await changed(db, CLAIM, nonce, now, id, PILOT_MODEL, now, now); }
  catch { await stop(db,id); throw BLOCKED(); }
  if (!claimed) throw BLOCKED();
  try {
    // Check expiry again after the database round-trip, without renewing.
    const row = await db.prepare(READ).bind(id).first();
    const before = clock();
    if (!validTime(before) || before < now || !row || row.nonce !== nonce || row.stopped !== 0
      || !validTime(row.expires_at) || before >= row.expires_at) throw STOPPED();
    const result = await callback(PILOT_MODEL);
    if (!result || typeof result !== "object" || Array.isArray(result)
      || result.ok === false || result.success === false || result.error != null || result.errors != null
      || (result.status !== undefined && result.status !== 200)
      || typeof result.text !== "string" || !result.text.trim() || result.text.length > 12000
      || (result.model !== undefined && result.model !== PILOT_MODEL)) throw STOPPED();
    const done = clock();
    if (!validTime(done) || done < before || !await changed(db, FINISH, done, id, nonce, done, done)) throw STOPPED();
    return result;
  } catch {
    await stop(db,id);
    throw STOPPED();
  }
}
