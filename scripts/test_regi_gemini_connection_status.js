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

test("reports configured Gemini only when providers.gemini is true", async () => {
  const { value, elements, button } = await runTap({ providers: { gemini: true } });
  assert.equal(value, true);
  assert.equal(elements.geminiConnectionBadge.textContent, "Clave Gemini configurada");
  assert.match(elements.geminiConnectionInfo.textContent, /NO prueba que Gemini responda/);
  assert.equal(button.disabled, false);
});

test("does not claim Gemini is configured when its key is missing", async () => {
  const { value, elements, button } = await runTap({ providers: { gemini: false } });
  assert.equal(value, false);
  assert.equal(elements.geminiConnectionBadge.textContent, "Falta Gemini");
  assert.match(elements.geminiConnectionInfo.textContent, /falta configurar GEMINI_API_KEY/);
  assert.equal(button.disabled, false);
});

test("keeps authentication failures distinct from a missing Gemini key", async () => {
  const { value, elements, button } = await runTap(null);
  assert.equal(value, false);
  assert.notEqual(elements.geminiConnectionBadge.textContent, "Conexión autenticada");
  assert.match(elements.geminiConnectionInfo.textContent, /falló la verificación privada/);
  assert.equal(button.disabled, false);
});
