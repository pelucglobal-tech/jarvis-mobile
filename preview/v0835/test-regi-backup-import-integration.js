"use strict";
// Runs the real importBackup() from index.html against a fake browser storage.
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const transaction = require("./regi-backup-transaction.js");
const html = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
const line = prefix => html.split("\n").find(l => l.startsWith(prefix));
const source = ["const KEYS=", "const BACKUP_SETTING_KEYS=", "function importBackup()"].map(line).join("\n");
const TASKS = "peluc_jarvis_tasks_v03";
const MEMORY = "peluc_jarvis_memory_v06";

function run(fault) {
  const values = { [TASKS]: '["old-task"]', [MEMORY]: '["old-memory"]', untouched: "keep" };
  const alerts = []; let reloads = 0; let copies = 0; let memoryWrites = 0;
  const localStorage = {
    getItem: k => Object.hasOwn(values, k) ? values[k] : null,
    setItem(k, v) {
      if (k === MEMORY) {
        memoryWrites++;
        if (fault === "once" && memoryWrites === 1) throw new Error("quota");
        if (fault === "always") throw new Error("quota");
        if (fault === "silent" && memoryWrites === 1) return;
      }
      values[k] = String(v);
    },
    removeItem: k => { delete values[k]; }
  };
  const file = JSON.stringify({ app: "REGI MOBILE", schemaVersion: 7,
    data: { [TASKS]: ["new-task"], [MEMORY]: ["new-memory"] } });
  class FileReader { readAsText() { this.result = file; this.onload(); } }
  const selectedFile = {};
  const context = {
    localStorage, FileReader, window: { REGI_BACKUP_TRANSACTION: transaction },
    document: { getElementById: () => ({ files: [selectedFile] }) },
    confirm: () => true, exportBackup: () => { copies++; }, alert: m => alerts.push(m), location: { reload: () => reloads++ }
  };
  vm.createContext(context);
  vm.runInContext(source + "\nimportBackup();", context);
  const beforeConfirmation = {task: values[TASKS], memory: values[MEMORY], reloads, copies};
  if (fault !== "not-confirmed") vm.runInContext("importBackup();", context);
  return { values, alerts, reloads, copies, beforeConfirmation };
}

test("import replaces only included categories", () => {
  const r = run();
  assert.equal(r.values[TASKS], '["new-task"]');
  assert.equal(r.values[MEMORY], '["new-memory"]');
  assert.equal(r.values.untouched, "keep");
  assert.equal(r.reloads, 1);
  assert.equal(r.copies, 1);
});
for (const fault of ["once", "silent"]) {
  test("import rolls back after a " + fault + " write failure", () => {
    const r = run(fault);
    assert.equal(r.values[TASKS], '["old-task"]');
    assert.equal(r.values[MEMORY], '["old-memory"]');
    assert.match(r.alerts.at(-1), /recuperado y comprobado/);
    assert.equal(r.reloads, 0);
  });
}
test("import reports an unverified rollback instead of claiming success", () => {
  const r = run("always");
  assert.match(r.alerts.at(-1), /ATENCIÓN/);
  assert.equal(r.reloads, 0);
});


test("export request alone never writes or reloads; restoration needs a second action", () => {
  const r = run("not-confirmed");
  assert.deepEqual(r.beforeConfirmation, {task:'["old-task"]',memory:'["old-memory"]',reloads:0,copies:1});
  assert.equal(r.reloads, 0);
  assert.match(r.alerts[0], /Aún no se ha cambiado ningún dato/);
});
