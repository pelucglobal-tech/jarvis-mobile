// REGI-017: offline-only experiment. Not a Worker gate or proof of quota.
// Configuration and mock binding MUST come from a trusted local test harness.
const MAX_TEST_CALLS = 3;
const MAX_LEASE_MS = 15 * 60 * 1000;
const MAX_INPUT = 8000;
const MAX_OUTPUT = 12000;
const blocked = () => Error("REGI017_BLOCKED");
const providerStop = () => Error("REGI017_PROVIDER_STOP");
function validTime(value) { return Number.isSafeInteger(value) && value >= 0; }
function readTime(clock) {
  if (typeof clock !== "function") throw blocked();
  let time;
  try { time = clock(); } catch { throw blocked(); }
  if (!validTime(time)) throw blocked();
  return time;
}
function validReply(reply) {
  if (!reply || typeof reply !== "object" || Array.isArray(reply)) return false;
  const keys = Object.keys(reply);
  return keys.every(key => ["ok", "text", "status"].includes(key))
    && reply.ok === true
    && (reply.status === undefined || reply.status === 200)
    && typeof reply.text === "string"
    && reply.text.trim().length > 0
    && reply.text.length <= MAX_OUTPUT;
}
export function createOfflineGuard({model, allowedModels, limit, expiresAt, confirmed=false, clock=Date.now}={}, fakeBinding) {
  if (confirmed !== true
      || typeof fakeBinding !== "function"
      || typeof model !== "string"
      || !model.trim() || model !== model.trim()
      || !Array.isArray(allowedModels)
      || !allowedModels.every(item => typeof item === "string" && item.trim() && item === item.trim())
      || !allowedModels.includes(model)
      || !Number.isSafeInteger(limit) || limit < 1 || limit > MAX_TEST_CALLS
      || !validTime(expiresAt)) throw blocked();
  const issuedAt = readTime(clock);
  if (expiresAt <= issuedAt || expiresAt - issuedAt > MAX_LEASE_MS) throw blocked();
  let lastTime = issuedAt, used = 0, stopped = false, inFlight = false;
  function verifyTime() {
    try {
      const now = readTime(clock);
      if (now < lastTime || now >= expiresAt) throw blocked();
      lastTime = now;
    } catch (error) {
      stopped = true;
      throw error;
    }
  }
  return async function run(requestedModel, input) {
    if (stopped || inFlight || used >= limit || requestedModel !== model
        || typeof input !== "string" || !input.trim() || input.length > MAX_INPUT) throw blocked();
    verifyTime();
    // Serial dispatch: a quota error can stop all subsequent calls, not merely
    // calls which have not yet consumed the count.
    inFlight = true;
    used++;
    try {
      const result = await fakeBinding(model, input);
      verifyTime();
      if (!validReply(result)) throw providerStop();
      return {ok: true, text: result.text};
    } catch {
      stopped = true;
      // Do not surface arbitrary provider error text or credentials.
      throw providerStop();
    } finally { inFlight = false; }
  };
}
