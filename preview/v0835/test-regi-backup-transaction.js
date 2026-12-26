const test = require("node:test");
const assert = require("node:assert/strict");
const { applyBackupTransaction } = require("./regi-backup-transaction.js");

function memoryStorage(initial = {}, options = {}) {
  const values = { ...initial };
  let writeFailed = false;
  return {
    values,
    getItem(key) { return Object.hasOwn(values, key) ? values[key] : null; },
    setItem(key, value) {
      if (options.failWriteKey === key && !writeFailed) {
        writeFailed = true;
        throw new Error("simulated_write_failure");
      }
      if (options.failEveryWriteKey === key) throw new Error("persistent_write_failure");
      values[key] = String(value);
    },
    removeItem(key) {
      if (options.failRemoveKey === key) throw new Error("simulated_remove_failure");
      delete values[key];
    }
  };
}

test("allows numeric tokensUsed metrics but continues blocking credential tokens", () => {
  const storage = memoryStorage();
  const safe = [{ key: "tasks", value: JSON.stringify([{ id: "fixture", tokensUsed: 42 }]) }];
  assert.doesNotThrow(() => applyBackupTransaction(storage, safe, ["tasks"]));
  assert.equal(JSON.parse(storage.getItem("tasks"))[0].tokensUsed, 42);
  const unsafe = [{ key: "tasks", value: JSON.stringify([{ id: "fixture", ownerToken: "must-not-restore" }]) }];
  assert.throws(() => applyBackupTransaction(storage, unsafe, ["tasks"]), /backup_sensitive_fields_blocked/);
});

test("applies only allowlisted serialized keys and verifies writes", () => {
  const storage = memoryStorage({ tasks: "old", memory: "private" });
  const result = applyBackupTransaction(storage, [{ key: "tasks", value: '[{"id":"fixture"}]' }], ["tasks", "memory"]);
  assert.deepEqual(result, { restoredKeys: ["tasks"], rollbackAttempted: false, rollbackVerified: null });
  assert.equal(storage.getItem("tasks"), '[{"id":"fixture"}]');
  assert.equal(storage.getItem("memory"), "private");
});

test("rejects unknown, sensitive and device-profile keys before writes", () => {
  const storage = memoryStorage({ tasks: "unchanged" });
  for (const key of ["finance", "owner_token", "device_profile"]) {
    assert.throws(() => applyBackupTransaction(storage, [{ key, value: "x" }], ["tasks"]), /backup_key_not_allowed/);
  }
  assert.equal(storage.getItem("tasks"), "unchanged");
});

test("rejects duplicate keys and non-string values", () => {
  const storage = memoryStorage();
  assert.throws(() => applyBackupTransaction(storage, [{ key: "tasks", value: "a" }, { key: "tasks", value: "b" }], ["tasks"]), /backup_duplicate_key/);
  assert.throws(() => applyBackupTransaction(storage, [{ key: "tasks", value: { id: 1 } }], ["tasks"]), /backup_value_must_be_serialized/);
});

test("rolls back a partial write and verifies every previous value", () => {
  const storage = memoryStorage({ tasks: "old-task", memory: "old-memory" }, { failWriteKey: "memory" });
  assert.throws(() => applyBackupTransaction(storage, [{ key: "tasks", value: "new-task" }, { key: "memory", value: "new-memory" }], ["tasks", "memory"]), /backup_apply_failed_rolled_back/);
  assert.equal(storage.getItem("tasks"), "old-task");
  assert.equal(storage.getItem("memory"), "old-memory");
});

test("restores absent keys to absent during rollback", () => {
  const storage = memoryStorage({ tasks: "old" }, { failWriteKey: "memory" });
  assert.throws(() => applyBackupTransaction(storage, [{ key: "tasks", value: "new" }, { key: "memory", value: "new-memory" }], ["tasks", "memory"]), /backup_apply_failed_rolled_back/);
  assert.equal(storage.getItem("tasks"), "old");
  assert.equal(storage.getItem("memory"), null);
});

test("fails closed when rollback cannot be verified", () => {
  const storage = memoryStorage({ tasks: "old-task", memory: "old-memory" }, { failWriteKey: "memory", failEveryWriteKey: "tasks" });
  assert.throws(() => applyBackupTransaction(storage, [{ key: "tasks", value: "new-task" }, { key: "memory", value: "new-memory" }], ["tasks", "memory"]), /backup_rollback_unverified/);
});

test("requires explicit entries and storage methods", () => {
  assert.throws(() => applyBackupTransaction({}, [{ key: "tasks", value: "x" }], ["tasks"]), /backup_storage_unavailable/);
  assert.throws(() => applyBackupTransaction(memoryStorage(), [], ["tasks"]), /backup_entries_and_allowlist_required/);
});


test("rolls back a storage write that silently fails verification", () => {
  const values = { tasks: "old-task", memory: "old-memory" };
  const storage = {
    getItem(key) { return Object.hasOwn(values, key) ? values[key] : null; },
    setItem(key, value) {
      if (key === "memory") return;
      values[key] = String(value);
    },
    removeItem(key) { delete values[key]; }
  };
  assert.throws(() => applyBackupTransaction(storage, [
    { key: "tasks", value: "new-task" },
    { key: "memory", value: "new-memory" }
  ], ["tasks", "memory"]), /backup_apply_failed_rolled_back/);
  assert.deepEqual(values, { tasks: "old-task", memory: "old-memory" });
});

test("fails closed when silent write failure is followed by unverified rollback", () => {
  const values = { tasks: "old-task", memory: "old-memory" };
  let failRollback = false;
  const storage = {
    getItem(key) { return Object.hasOwn(values, key) ? values[key] : null; },
    setItem(key, value) {
      if (key === "memory") {
        if (failRollback) throw new Error("rollback_write_failed");
        failRollback = true;
        return;
      }
      values[key] = String(value);
    },
    removeItem(key) { delete values[key]; }
  };
  assert.throws(() => applyBackupTransaction(storage, [
    { key: "tasks", value: "new-task" },
    { key: "memory", value: "new-memory" }
  ], ["tasks", "memory"]), /backup_rollback_unverified/);
});


test("restores a REGI MOBILE schema-7 backup through category and settings allowlists", () => {
  const values = { tasks: "old-tasks", memory: "old-memory", profile: "keep-profile" };
  const storage = {
    getItem(key) { return Object.hasOwn(values, key) ? values[key] : null; },
    setItem(key, value) { values[key] = String(value); },
    removeItem(key) { delete values[key]; }
  };
  const result = require("./regi-backup-transaction.js").restoreLegacyBackup(storage, {
    app: "REGI MOBILE",
    schemaVersion: 7,
    data: { tasks: [{ id: "restored" }], memory: [] },
    settings: { regi_voice_rate_v1: 1.1, ignored_setting: "must-not-write" }
  }, { tasks: "tasks", memory: "memory" }, ["regi_voice_rate_v1"]);
  assert.deepEqual(result.restoredKeys, ["tasks", "memory", "regi_voice_rate_v1"]);
  assert.equal(values.tasks, '[{"id":"restored"}]');
  assert.equal(values.memory, "[]");
  assert.equal(values.regi_voice_rate_v1, "1.1");
  assert.equal(values.profile, "keep-profile");
  assert.equal(values.ignored_setting, undefined);
});


test("accepts the known legacy schema-4 backup format", () => {
  const values = { tasks: "old" };
  const storage = {
    getItem(key) { return Object.hasOwn(values, key) ? values[key] : null; },
    setItem(key, value) { values[key] = String(value); },
    removeItem(key) { delete values[key]; }
  };
  const result = require("./regi-backup-transaction.js").restoreLegacyBackup(storage, {
    app: "JARVIS MOBILE", schemaVersion: 4, data: { tasks: [{ id: "legacy" }] }
  }, { tasks: "tasks" }, []);
  assert.equal(values.tasks, '[{"id":"legacy"}]');
  assert.equal(result.rollbackAttempted, false);
  assert.equal(result.rollbackVerified, null);
});

test("rejects missing, non-integer and non-positive backup schema versions before writes", () => {
  const values = { tasks: "unchanged" };
  const storage = {
    getItem(key) { return Object.hasOwn(values, key) ? values[key] : null; },
    setItem(key, value) { values[key] = String(value); },
    removeItem(key) { delete values[key]; }
  };
  for (const schemaVersion of [undefined, 0, -1, 1.5, "4", "unknown", null]) {
    const backup = { app: "REGI MOBILE", data: { tasks: [] } };
    if (schemaVersion !== undefined) backup.schemaVersion = schemaVersion;
    assert.throws(() => require("./regi-backup-transaction.js").restoreLegacyBackup(
      storage, backup, { tasks: "tasks" }, []
    ), /backup_schema_version_invalid/);
  }
  assert.equal(values.tasks, "unchanged");
});

test("rejects malformed or future REGI backups before touching storage", () => {
  const values = { tasks: "unchanged" };
  const storage = {
    getItem(key) { return Object.hasOwn(values, key) ? values[key] : null; },
    setItem(key, value) { values[key] = String(value); },
    removeItem(key) { delete values[key]; }
  };
  const keys = { tasks: "tasks" };
  assert.throws(() => require("./regi-backup-transaction.js").restoreLegacyBackup(storage, {
    app: "REGI MOBILE", schemaVersion: 8, data: { tasks: [] }
  }, keys, []), /backup_version_too_new/);
  assert.throws(() => require("./regi-backup-transaction.js").restoreLegacyBackup(storage, {
    app: "OTHER", schemaVersion: 7, data: { tasks: [] }
  }, keys, []), /backup_app_mismatch/);
  assert.throws(() => require("./regi-backup-transaction.js").restoreLegacyBackup(storage, {
    app: "REGI MOBILE", schemaVersion: 7, data: { tasks: "not-an-array" }
  }, keys, []), /backup_category_invalid/);
  assert.equal(values.tasks, "unchanged");
});


test("blocks nested credentials and tokens in restored category values", () => {
  const values = { tasks: "unchanged" };
  const storage = {
    getItem(key) { return Object.hasOwn(values, key) ? values[key] : null; },
    setItem(key, value) { values[key] = String(value); },
    removeItem(key) { delete values[key]; }
  };
  assert.throws(() => applyBackupTransaction(storage, [
    { key: "tasks", value: JSON.stringify([{ id: "x", metadata: { apiKey: "do-not-restore" } }]) }
  ], ["tasks"]), /backup_sensitive_fields_blocked/);
  assert.equal(values.tasks, "unchanged");
});
