"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const transaction = require("./regi-backup-transaction.js");

const html = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
const start = html.indexOf("function importBackup(){");
const end = html.indexOf("\nlet regiInstallPrompt", start);
if (start < 0 || end < 0) throw new Error("REGI importBackup function not found");
const importSource = html.slice(start, end) + "\nthis.importBackup = importBackup;";

function harness({ backup, initial, confirmResult = true, storageOptions = {} }) {
  const values = { ...initial };
  const alerts = [];
  const logs = [];
  let reloads = 0;
  let confirms = 0;
  const writeCounts = Object.create(null);
  const storage = {
    getItem(key) { return Object.hasOwn(values, key) ? values[key] : null; },
    setItem(key, value) {
      const count = (writeCounts[key] || 0) + 1;
      writeCounts[key] = count;
      if (storageOptions.silentCorruptKey === key && count === 1) {
        values[key] = "corrupted-by-storage";
        return;
      }
      if (storageOptions.failOnceKey === key && count === 1) {
        throw new Error("simulated_storage_write_failure");
      }
      if (storageOptions.failRollbackKey === key && count > 1) {
        throw new Error("simulated_rollback_failure");
      }
      values[key] = String(value);
    },
    removeItem(key) { delete values[key]; }
  };
  class FakeFileReader {
    readAsText(file) {
      this.result = file.content;
      this.onload();
    }
  }
  const context = {
    document: { getElementById: () => ({ files: [{ content: JSON.stringify(backup) }] }) },
    FileReader: FakeFileReader,
    localStorage: storage,
    REGI_BACKUP_TRANSACTION: transaction,
    window: { REGI_BACKUP_TRANSACTION: transaction },
    KEYS: { tasks: "peluc_jarvis_tasks_v03", memory: "peluc_jarvis_memory_v06" },
    BACKUP_SETTING_KEYS: ["regi_voice_rate_v1"],
    confirm() { confirms += 1; return confirmResult; },
    alert(message) { alerts.push(String(message)); },
    log(...args) { logs.push(args); },
    location: { reload() { reloads += 1; } }
  };
  vm.runInNewContext(importSource, context, { timeout: 1000 });
  context.importBackup();
  return { values, alerts, logs, reloads, confirms };
}
function validBackup(overrides = {}) {
  return {
    app: "REGI MOBILE",
    schemaVersion: 7,
    exportedAt: "2026-12-25T10:00:00.000Z",
    data: {
      peluc_jarvis_tasks_v03: [{ id: "synthetic-task" }],
      peluc_jarvis_memory_v06: [{ id: "synthetic-memory" }]
    },
    settings: { regi_voice_rate_v1: 1.2 },
    ...overrides
  };
}

test("actual importBackup handler restores allowlisted categories and settings only", () => {
  const result = harness({
    backup: validBackup(),
    initial: {
      peluc_jarvis_tasks_v03: "old-tasks",
      peluc_jarvis_memory_v06: "keep-unselected",
      regi_voice_rate_v1: "1",
      regi_device_profile_v1: "keep-device-profile"
    }
  });
  assert.equal(result.values.peluc_jarvis_tasks_v03, '[{"id":"synthetic-task"}]');
  assert.equal(result.values.peluc_jarvis_memory_v06, '[{"id":"synthetic-memory"}]');
  assert.equal(result.values.regi_voice_rate_v1, "1.2");
  assert.equal(result.values.regi_device_profile_v1, "keep-device-profile");
  assert.equal(result.reloads, 1);
  assert.match(result.alerts.at(-1), /Copia restaurada y verificada/);
});

test("cancelled owner confirmation performs no writes", () => {
  const result = harness({
    backup: validBackup(),
    initial: { peluc_jarvis_tasks_v03: "old" },
    confirmResult: false
  });
  assert.equal(result.values.peluc_jarvis_tasks_v03, "old");
  assert.equal(result.reloads, 0);
  assert.equal(result.confirms, 1);
});

test("invalid schema is rejected by the UI path before any storage mutation", () => {
  const result = harness({
    backup: validBackup({ schemaVersion: 0 }),
    initial: { peluc_jarvis_tasks_v03: "old" }
  });
  assert.equal(result.values.peluc_jarvis_tasks_v03, "old");
  assert.equal(result.reloads, 0);
  assert.match(result.alerts.at(-1), /backup_schema_version_invalid/);
});

test("partial storage failure rolls all selected keys back through the UI handler", () => {
  const result = harness({
    backup: validBackup(),
    initial: {
      peluc_jarvis_tasks_v03: "old-tasks",
      peluc_jarvis_memory_v06: "old-memory",
      regi_voice_rate_v1: "1"
    },
    storageOptions: { failOnceKey: "peluc_jarvis_memory_v06" }
  });
  assert.equal(result.values.peluc_jarvis_tasks_v03, "old-tasks");
  assert.equal(result.values.peluc_jarvis_memory_v06, "old-memory");
  assert.equal(result.values.regi_voice_rate_v1, "1");
  assert.equal(result.reloads, 0);
  assert.match(result.alerts.at(-1), /backup_apply_failed_rolled_back/);
});

test("silent write corruption is detected and rolled back through the UI handler", () => {
  const result = harness({
    backup: validBackup(),
    initial: {
      peluc_jarvis_tasks_v03: "old-tasks",
      peluc_jarvis_memory_v06: "old-memory"
    },
    storageOptions: { silentCorruptKey: "peluc_jarvis_memory_v06" }
  });
  assert.equal(result.values.peluc_jarvis_tasks_v03, "old-tasks");
  assert.equal(result.values.peluc_jarvis_memory_v06, "old-memory");
  assert.equal(result.reloads, 0);
  assert.match(result.alerts.at(-1), /backup_apply_failed_rolled_back/);
});

test("unverified rollback is surfaced as a critical UI error and does not reload", () => {
  const result = harness({
    backup: validBackup(),
    initial: {
      peluc_jarvis_tasks_v03: "old-tasks",
      peluc_jarvis_memory_v06: "old-memory"
    },
    storageOptions: {
      silentCorruptKey: "peluc_jarvis_memory_v06",
      failRollbackKey: "peluc_jarvis_memory_v06"
    }
  });
  assert.equal(result.reloads, 0);
  assert.match(result.alerts.at(-1), /backup_rollback_unverified/);
  assert.match(result.alerts.at(-1), /detén el uso de REGI/);
});
