"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const sandbox = { module: { exports: {} } };
vm.runInNewContext(fs.readFileSync(require.resolve("./regi-talk.js"), "utf8"), sandbox);
const { createConversation } = sandbox.module.exports;

async function talk(...phrases) {
  const ran = [], said = [];
  const conversation = createConversation({
    listen: async () => phrases.shift() || "", say: async t => said.push(t), run: async t => ran.push(t)
  });
  await conversation.start("Hola");
  return { ran, said, conversation };
}
test("questions run directly and changes need a spoken yes", async () => {
  const r = await talk("¿qué hago ahora?", "crea una tarea para llamar", "sí");
  assert.deepEqual(r.ran, ["¿qué hago ahora?", "crea una tarea para llamar"]);
});
test("anything but yes cancels the change", async () => {
  const r = await talk("completa la tarea x", "no");
  assert.deepEqual(r.ran, []);
});
test("approvals are screen only and goodbye ends the conversation", async () => {
  const r = await talk("aprueba la publicación", "adiós", "qué sabes de x");
  assert.deepEqual(r.ran, []);
  assert.equal(r.conversation.isActive(), false);
});

test("unrecognized conversation requires explicit permission to use AI", async () => {
  const r = await talk("cuéntame algo interesante", "sí");
  assert.deepEqual(r.ran, ["cuéntame algo interesante"]);
  assert.ok(r.said.some(text => text.includes("motor de IA")));
  const denied = await talk("cuéntame algo interesante", "vale");
  assert.deepEqual(denied.ran, []);
});
test("stop interrupts a pending action and sensitive text is not forwarded or repeated", async () => {
  const r = await talk("crea una tarea", "para", "sí");
  assert.deepEqual(r.ran, []);
  const s = await talk("recuerda que mi contraseña es prueba123", "sí");
  assert.deepEqual(s.ran, []);
  assert.ok(s.said.every(text => !text.includes("prueba123")));
});
test("confirmation is cancelled after silence", async () => {
  const r = await talk("crea una tarea", "", "sí");
  assert.deepEqual(r.ran, []);
  assert.ok(r.said.some(text => text.includes("cancelado")));
});
