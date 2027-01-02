/* REGI-075: strictly offline owner-control state-machine exercise.
 * No permissions, no identity proof, no persistent approvals, no side effects.
 * The only output is a fixed synthetic preview. Not a runtime action adapter.
 */
import { types } from "node:util";
const ACTION = "fixture.note.preview";
const LABELS = new Set(["fixture-note-a", "fixture-note-b", "fixture-note-c"]);
const ACK = "FIXTURE_PREVIEW_ONLY";
const DEFAULT_TTL = 30000;
const MAX_TTL = 30000;
const MAX_PROPOSALS = 16;
const invalid = () => Error("REGI075_INVALID");
const blocked = () => Error("REGI075_BLOCKED");
function ownRecord(value, required, optional = []) {
  if (!value || typeof value !== "object" || types.isProxy(value)) throw invalid();
  const proto = Object.getPrototypeOf(value);
  if (proto !== Object.prototype && proto !== null) throw invalid();
  const keys = Reflect.ownKeys(value);
  if (keys.some(key => typeof key !== "string" || (!required.includes(key) && !optional.includes(key)))
      || required.some(key => !keys.includes(key))) throw invalid();
  const out = Object.create(null);
  for (const key of keys) {
    const d = Object.getOwnPropertyDescriptor(value,key);
    if (!d || !Object.hasOwn(d,"value") || !d.enumerable) throw invalid();
    out[key] = d.value;
  }
  return out;
}
export function createFixtureControl(config = {}) {
  const options = ownRecord(config, [], ["clock","ttlMs"]);
  const clock = Object.hasOwn(options,"clock") ? options.clock : Date.now;
  const ttl = Object.hasOwn(options,"ttlMs") ? options.ttlMs : DEFAULT_TTL;
  if (typeof clock !== "function" || types.isProxy(clock)
      || !Number.isSafeInteger(ttl) || ttl < 1 || ttl > MAX_TTL) throw invalid();
  let active = null, last = null, serial = 0, closed = false, poisoned = false, busy = false;
  function destroy(reason) { closed = true; active = null; return reason; }
  function critical(fn) {
    if (busy) { poisoned = true; throw blocked(); }
    busy = true;
    try { if (poisoned || closed) throw blocked(); return fn(); }
    finally { busy = false; }
  }
  function tick() {
    let now;
    try { now = clock(); } catch { destroy("clock"); throw blocked(); }
    if (poisoned || !Number.isSafeInteger(now) || now < 0
        || now > Number.MAX_SAFE_INTEGER - MAX_TTL || (last !== null && now < last)) {
      destroy("clock"); throw blocked();
    }
    last = now;
    if (active && now >= active.expiry) active = null;
    return now;
  }
  function requireActive(id, state) {
    if (typeof id !== "string") throw invalid();
    if (!active || active.id !== id || (state && active.state !== state)) throw blocked();
    return active;
  }
  return Object.freeze({
    propose(data) {
      return critical(() => {
        const input = ownRecord(data, ["action","label"]);
        if (input.action !== ACTION || typeof input.label !== "string" || !LABELS.has(input.label)) throw invalid();
        const now = tick();
        if (active || serial >= MAX_PROPOSALS) throw blocked();
        const id = "fixture-" + (++serial);
        active = {id, label:input.label, expiry:now + ttl, state:"proposed"};
        return Object.freeze({id, action:ACTION, label:input.label, state:"proposed", expiresAt:active.expiry,
          simulated:true, identityVerified:false});
      });
    },
    confirm(id, acknowledgement) {
      return critical(() => {
        if (typeof acknowledgement !== "string" || acknowledgement !== ACK) throw invalid();
        tick(); const p = requireActive(id,"proposed"); p.state = "confirmed";
        return Object.freeze({id, state:"confirmed", simulated:true, identityVerified:false});
      });
    },
    cancel(id) {
      return critical(() => {
        tick(); requireActive(id); active = null;
        return Object.freeze({id,state:"cancelled"});
      });
    },
    preview(id) {
      return critical(() => {
        tick(); const p = requireActive(id,"confirmed"); active = null;
        return Object.freeze({id, action:ACTION, label:p.label, state:"consumed",
          result:"synthetic-preview", simulated:true, executed:false, identityVerified:false, permissionsGranted:false});
      });
    },
    revoke() {
      if (busy) { poisoned = true; throw blocked(); }
      destroy("revoked");
      return Object.freeze({state:"revoked",permissionsGranted:false});
    },
    status() {
      if (busy) { poisoned = true; throw blocked(); }
      if (closed || poisoned) return Object.freeze({state:"closed",permissionsGranted:false});
      return critical(() => {
        tick();
        return Object.freeze({state:active?.state ?? "idle",proposalCount:serial,permissionsGranted:false});
      });
    }
  });
}
