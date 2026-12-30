"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const { createQueue } = require("./regi-task-queue.js");
const html = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
const from = html.indexOf("function parseRegiTaskCommand");
const source = html.slice(from, html.indexOf("async function runCommand(", from));

function load(saveOk = true) {
  const values = {};
  const queue = createQueue({ getItem: k => values[k] ?? null, setItem: (k, v) => { values[k] = v; } });
  const context = { tasks: [], getRegiSupervisedQueue: () => queue,
    syncSupervisedQueue() {}, renderSupervisedQueuePanel() {} };
  context.addTask = text => { if (saveOk) context.tasks.unshift({ id: "a1", text, status: "Pendiente" }); return saveOk; };
  vm.createContext(context); vm.runInContext(source, context);
  return { context, queue };
}

test("understands spoken and typed task phrases", () => {
  const { context } = load();
  for (const phrase of ["crea tarea: revisar el kit", "Crea la tarea revisar el kit.",
    "REGI, crea una tarea para revisar el kit", "añade tarea revisar el kit", "apunta una tarea de revisar el kit"]) {
    assert.equal(context.parseRegiTaskCommand(phrase), "revisar el kit", phrase);
  }
  assert.equal(context.parseRegiTaskCommand("crea tarea"), "");
  for (const other of ["crea tareas semanales", "¿cómo creo una tarea?", "no crees la tarea", "estado"]) {
    assert.equal(context.parseRegiTaskCommand(other), null, other);
  }
});
test("creating a task links one queue record and claims no execution", () => {
  const { context, queue } = load();
  assert.match(context.createTaskFromCommand("revisar el kit"), /no se ha ejecutado/);
  assert.equal(queue.list().length, 1);
  assert.equal(queue.list()[0].sourceTaskId, "a1");
});
test("a failed save creates no queue record", () => {
  const { context, queue } = load(false);
  assert.match(context.createTaskFromCommand("x"), /No se pudo guardar/);
  assert.equal(queue.list().length, 0);
});
