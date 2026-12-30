"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { think } = require("./regi-brain.js");
const today = "2026-12-29";

test("remembers facts but refuses secrets", () => {
  assert.equal(think("Recuerda que el taller abre a las 9", {}, today).remember.body, "el taller abre a las 9");
  assert.equal(think("recuerda que mi contraseña es abc", {}, today).remember, undefined);
});
test("answers from saved memory and admits when it has nothing", () => {
  const data = { memory: [{ body: "El taller abre a las 9", createdAt: "2026-12-01T10:00:00Z" }] };
  assert.match(think("¿Qué sabes del taller?", data, today).reply, /abre a las 9.*2026-12-01/);
  assert.match(think("qué sabes de barcos", data, today).reply, /No tengo nada/);
});
test("recommends the overdue task first and explains why", () => {
  const data = { tasks: [{ text: "alta", priority: "Alta" }, { text: "vieja", dueDate: "2026-12-20" }, { text: "hecha", status: "Completada" }] };
  assert.match(think("¿Qué hago ahora?", data, today).reply, /vieja.*vencida/);
  assert.match(think("ponme al día", data, today).reply, /2 pendientes.*1 vencidas/);
});
test("ignores other phrases", () => {
  assert.equal(think("crea una tarea para revisar", {}, today), null);
});


test("refuses credential formats without a label and never repeats their content", () => {
  const sample = 'ghp_' + 'X'.repeat(36);
  const rawToken = 'a'.repeat(64);
  for (const secret of [sample, rawToken, '-----BEGIN PRIVATE KEY-----', 'eyJ'+'A'.repeat(10)+'.'+'B'.repeat(12)+'.'+'C'.repeat(12)]) {
    const r = think('recuerda que '+secret, {}, today);
    assert.equal(r.remember, undefined);
    assert.ok(!r.reply.includes(secret));
  }
  assert.equal(think('recuerda que hay una reunión el viernes', {}, today).remember.body, 'hay una reunión el viernes');
});
