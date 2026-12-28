"use strict";

const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const test = require("node:test");
const assert = require("node:assert/strict");

const html = fs.readFileSync(path.join(__dirname, "../preview/v0835/index.html"), "utf8");
const start = html.indexOf("let regiAiSession=null;");
const end = html.indexOf("\nfunction saveAIProvider()", start);
if (start < 0 || end < 0) throw new Error("regi_ai_session_source_not_found");
const source = html.slice(start, end)
  + "\nthis.getRegiAiSession = getRegiAiSession;"
  + "\nthis.readRegiAiSession = () => regiAiSession;";

function harness(options = {}) {
  const calls = [];
  const writes = [];
  let now = 1_800_000_000_000;
  const ownerToken = "owner-secret-never-persist-this-token";
  const responses = [...(options.responses || [])];
  const sandbox = {
    Date: { now: () => now },
    getRegiOwnerToken: () => ownerToken,
    localStorage: {
      setItem(...args) { writes.push(["localStorage", ...args]); },
      getItem() { return null; }
    },
    sessionStorage: {
      setItem(...args) { writes.push(["sessionStorage", ...args]); },
      getItem() { return null; }
    },
    fetch: async (url, init) => {
      calls.push({ url, init });
      const next = responses.shift() || {
        ok: true,
        json: async () => ({ ok: true, accessToken: "short-lived-access-token-000000000000", expiresIn: 900 })
      };
      return next;
    }
  };
  vm.runInNewContext(source, sandbox);
  return {
    sandbox, calls, writes,
    advance(ms) { now += ms; }
  };
}

test("issues a short-lived session using the owner token without persisting either token", async () => {
  const h = harness();
  const token = await h.sandbox.getRegiAiSession();
  assert.equal(token, "short-lived-access-token-000000000000");
  assert.equal(h.calls.length, 1);
  assert.equal(h.calls[0].url, "https://regi-api.pelucglobal.workers.dev/api/auth/session");
  assert.equal(h.calls[0].init.headers.Authorization, "Bearer owner-secret-never-persist-this-token");
  assert.equal(h.calls[0].init.credentials, "omit");
  assert.equal(h.calls[0].init.cache, "no-store");
  assert.equal(h.calls[0].init.redirect, "error");
  assert.deepEqual(h.writes, []);
});

test("reuses the in-memory session while more than 30 seconds remain", async () => {
  const h = harness();
  const first = await h.sandbox.getRegiAiSession();
  const second = await h.sandbox.getRegiAiSession();
  assert.equal(first, second);
  assert.equal(h.calls.length, 1);
  assert.deepEqual(h.writes, []);
});

test("renews the session before its 15-minute expiry", async () => {
  const h = harness();
  const first = await h.sandbox.getRegiAiSession();
  h.advance(871_000);
  const second = await h.sandbox.getRegiAiSession();
  assert.equal(first, "short-lived-access-token-000000000000");
  assert.equal(second, "short-lived-access-token-000000000000");
  assert.equal(h.calls.length, 2);
});

test("rejects malformed or non-15-minute session responses", async () => {
  const h = harness({ responses: [{
    ok: true,
    json: async () => ({ ok: true, accessToken: "short", expiresIn: 86_400 })
  }] });
  await assert.rejects(h.sandbox.getRegiAiSession(), /session_request_failed/);
  assert.equal(h.sandbox.readRegiAiSession(), null);
  assert.deepEqual(h.writes, []);
});

test("does not cache a rejected session response", async () => {
  const h = harness({ responses: [{
    ok: false,
    json: async () => ({ ok: false, error: "owner_authentication_required" })
  }] });
  await assert.rejects(h.sandbox.getRegiAiSession(), /owner_authentication_required/);
  assert.equal(h.sandbox.readRegiAiSession(), null);
  assert.deepEqual(h.writes, []);
});
