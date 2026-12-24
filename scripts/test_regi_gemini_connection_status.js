"use strict";
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const test = require("node:test");
const assert = require("node:assert/strict");

const html = fs.readFileSync(path.join(__dirname, "../preview/v0835/index.html"), "utf8");
const start = html.indexOf("async function regiConnectionTap(button)");
const end = html.indexOf("\nasync function checkGeminiConnectionFromButton", start);
if (start < 0 || end < 0) throw new Error("regiConnectionTap_not_found");
const source = html.slice(start, end) + "\nthis.regiConnectionTap = regiConnectionTap;";

async function runTap(result) {
  const elements = {
    geminiConnectionBadge: { textContent: "" },
    geminiConnectionInfo: { textContent: "" },
    ownerTokenStatus: { textContent: "" }
  };
  const sandbox = {
    document: { getElementById: id => elements[id] || null },
    fetch: async () => ({ ok: true, status: 200, json: async () => ({ ok: true }) }),
    getRegiOwnerToken: () => "a".repeat(64),
    checkGeminiConnection: async () => result,
    String
  };
  vm.runInNewContext(source, sandbox);
  const button = { disabled: false, textContent: "Comprobar conexión" };
  const value = await sandbox.regiConnectionTap(button);
  return { value, elements, button };
}

test("reports Cloudflare Workers AI active only when the backend enables it", async () => {
  const { value, elements, button } = await runTap({
    providers: { cloudflareWorkersAI: true, gemini: false },
    cloudflareWorkersAIEnabled: true,
    geminiChatEnabled: false
  });
  assert.equal(value, true);
  assert.equal(elements.geminiConnectionBadge.textContent, "Cloudflare AI activo");
  assert.match(elements.geminiConnectionInfo.textContent, /límite Workers Free/);
  assert.match(elements.geminiConnectionInfo.textContent, /no se ha habilitado facturación/);
  assert.equal(button.disabled, false);
});

test("keeps REGI in local mode when no provider is enabled", async () => {
  const { value, elements, button } = await runTap({
    providers: { cloudflareWorkersAI: true, gemini: false },
    cloudflareWorkersAIEnabled: false,
    geminiChatEnabled: false
  });
  assert.equal(value, false);
  assert.equal(elements.geminiConnectionBadge.textContent, "Modo local seguro");
  assert.match(elements.geminiConnectionInfo.textContent, /no habilita ahora ningún proveedor generativo/);
  assert.equal(button.disabled, false);
});

test("does not claim a provider is active when private status cannot be verified", async () => {
  const { value, elements, button } = await runTap(null);
  assert.equal(value, false);
  assert.notEqual(elements.geminiConnectionBadge.textContent, "Cloudflare AI activo");
  assert.notEqual(elements.geminiConnectionBadge.textContent, "Gemini activo");
  assert.equal(button.disabled, false);
});
