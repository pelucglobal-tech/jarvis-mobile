"use strict";
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const test = require("node:test");
const assert = require("node:assert/strict");

const html = fs.readFileSync(path.join(__dirname, "../preview/v0835/index.html"), "utf8");
const start = html.indexOf("function buildRegiConversationPrompt(");
const end = html.indexOf("\nlet regiConversationHistory", start);
if (start < 0 || end < 0) throw new Error("regi_conversation_prompt_not_found");
const source = html.slice(start, end) + "\nthis.buildRegiConversationPrompt = buildRegiConversationPrompt;";
const sandbox = {};
vm.runInNewContext(source, sandbox);
const build = sandbox.buildRegiConversationPrompt;

test("combines recent conversation with owner-selected knowledge", () => {
  const prompt = build("¿Qué habíamos decidido sobre Aula Digital?", [
    { user: "Prioriza Aula Digital", assistant: "Es la primera prioridad." }
  ], [{ item: { title: "Plan Aula Digital", category: "Empresa", body: "Canal educativo automatizado.", source: "Plan interno" } }]);
  assert.match(prompt, /Prioriza Aula Digital/);
  assert.match(prompt, /Es la primera prioridad/);
  assert.match(prompt, /Plan Aula Digital/);
  assert.match(prompt, /Canal educativo automatizado/);
  assert.match(prompt, /¿Qué habíamos decidido sobre Aula Digital\?/);
});

test("clearly labels pending evidence instead of presenting it as verified fact", () => {
  const prompt = build("Resume lo aprendido", [], [{ item: { title: "Fuente nueva", body: "Dato por comprobar", reviewStatus: "pending_review" } }]);
  assert.match(prompt, /EVIDENCIA PENDIENTE DE REVISIÓN/);
  assert.match(prompt, /distingue evidencia pendiente de hechos verificados/);
});

test("does not include memory when owner has not enabled it", () => {
  const prompt = build("Hola", [], []);
  assert.equal(prompt, "Hola");
});

test("keeps the complete prompt within the 8000-character API limit", () => {
  const history = Array.from({ length: 6 }, (_, i) => ({ user: "u".repeat(900) + i, assistant: "a".repeat(1100) + i }));
  const memories = Array.from({ length: 3 }, (_, i) => ({ item: { title: "k".repeat(180), category: "cat", source: "s".repeat(240), body: "b".repeat(1000), reviewStatus: "pending_review" } }));
  const prompt = build("x".repeat(5000), history, memories);
  assert.ok(prompt.length <= 8000, "prompt length was " + prompt.length);
  assert.ok(prompt.endsWith("x".repeat(5000)));
});

test("preserves a full-length current message and drops context first", () => {
  const current = "m".repeat(8000);
  assert.equal(build(current, [{ user: "old", assistant: "context" }], [{ item: { title: "memory" } }]), current);
});
