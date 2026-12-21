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

test("keeps the current message intact when no history exists", () => {
  assert.equal(build("Hola REGI", []), "Hola REGI");
});

test("adds recent turns as context while retaining the current message", () => {
  const prompt = build("¿Qué habíamos decidido?", [
    { user: "Quiero priorizar Aula Digital", assistant: "Queda como prioridad." }
  ]);
  assert.match(prompt, /Quiero priorizar Aula Digital/);
  assert.match(prompt, /Queda como prioridad/);
  assert.match(prompt, /¿Qué habíamos decidido\?/);
});

test("bounds the prompt to the API's 8000-character limit", () => {
  const history = Array.from({ length: 6 }, (_, i) => ({
    user: "u".repeat(1200) + i,
    assistant: "a".repeat(1600) + i
  }));
  const prompt = build("x".repeat(8000), history);
  assert.equal(prompt.length, 8000);
});

test("drops old context first when the current message needs the full budget", () => {
  const prompt = build("x".repeat(8000), [
    { user: "old private detail", assistant: "old answer" }
  ]);
  assert.equal(prompt, "x".repeat(8000));
});
