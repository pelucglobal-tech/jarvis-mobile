"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const html = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
const from = html.indexOf("function regiTaskKey");
const source = html.slice(from, html.indexOf("async function runCommand(", from));

function load(...titles) {
  let saves = 0;
  const context = { tasks: titles.map(text => ({ text, status: "Pendiente" })),
    save: () => { saves++; return true; }, log() {}, render() {} };
  vm.createContext(context); vm.runInContext(source, context);
  return { context, ask: text => context.answerRegiTaskQuery(text), saves: () => saves };
}

test("lists pending tasks without changing anything", () => {
  const t = load("Revisar el kit", "Llamar al taller");
  assert.match(t.ask("¿Qué tengo pendiente?"), /2 tareas pendientes: Revisar el kit; Llamar al taller/);
  assert.equal(t.saves(), 0);
});
test("completes exactly one matching task, ignoring accents", () => {
  const t = load("Revisión del kit", "Otra cosa");
  assert.match(t.ask("completa la tarea revision del kit"), /Tarea completada/);
  assert.equal(t.context.tasks[0].status, "Completada");
  assert.equal(t.context.tasks[1].status, "Pendiente");
  assert.equal(t.saves(), 1);
});
test("an ambiguous, unknown or empty name changes nothing", () => {
  const t = load("Revisar el kit A", "Revisar el kit B");
  assert.match(t.ask("completa la tarea revisar el kit"), /2 tareas que coinciden/);
  assert.match(t.ask("completa la tarea pintar"), /No encuentro/);
  assert.match(t.ask("completa la tarea"), /Dime qué tarea/);
  assert.equal(t.ask("no completa la tarea revisar el kit A"), null);
  assert.equal(t.saves(), 0);
});
