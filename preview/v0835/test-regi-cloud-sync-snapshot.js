const test = require("node:test");
const assert = require("node:assert/strict");
const { buildSnapshot, CATEGORY_KEYS, MAX_BYTES } = require("./regi-cloud-sync-snapshot.js");

function storage(values) {
  return { getItem(key) { return Object.prototype.hasOwnProperty.call(values, key) ? values[key] : null; } };
}

test("requires explicit category selection", () => {
  assert.throws(() => buildSnapshot(storage({}), []), /explicit_category_selection_required/);
  assert.throws(() => buildSnapshot(storage({}), null), /explicit_category_selection_required/);
});

test("copies only selected allowlisted categories", () => {
  const snapshot = buildSnapshot(storage({
    [CATEGORY_KEYS.tasks]: JSON.stringify([{ id: "T1" }]),
    [CATEGORY_KEYS.departments]: JSON.stringify([{ id: "D1" }]),
    [CATEGORY_KEYS.finance]: JSON.stringify([{ amount: 10 }]),
    regi_owner_token_v1: "owner-secret",
    regi_device_profile_v1: JSON.stringify({ id: "device-1" })
  }), ["tasks"]);
  assert.deepEqual(snapshot, { schemaVersion: 1, categories: { tasks: [{ id: "T1" }] } });
  assert.equal(Object.hasOwn(snapshot.categories, "finance"), false);
  assert.equal(Object.hasOwn(snapshot.categories, "deviceProfile"), false);
});

test("rejects unknown and duplicate categories", () => {
  assert.throws(() => buildSnapshot(storage({}), ["finance"]), /category_not_syncable/);
  assert.throws(() => buildSnapshot(storage({}), ["tasks", "tasks"]), /duplicate_category/);
});

test("rejects malformed local JSON", () => {
  assert.throws(() => buildSnapshot(storage({ [CATEGORY_KEYS.tasks]: "{" }), ["tasks"]), /invalid_local_json/);
});

test("blocks nested credentials and tokens", () => {
  assert.throws(() => buildSnapshot(storage({
    [CATEGORY_KEYS.memory]: JSON.stringify({ notes: [{ accessToken: "secret" }] })
  }), ["memory"]), /sensitive_fields_blocked/);
});

test("enforces the 200 KB payload limit", () => {
  assert.throws(() => buildSnapshot(storage({
    [CATEGORY_KEYS.tasks]: JSON.stringify({ note: "x".repeat(MAX_BYTES) })
  }), ["tasks"]), /sync_payload_too_large/);
});

test("omits categories not present on this device", () => {
  assert.deepEqual(buildSnapshot(storage({}), ["tasks", "memory"]), {
    schemaVersion: 1,
    categories: {}
  });
});

test("validateSnapshot rejects primitive category values", () => {
  const { validateSnapshot } = require("./regi-cloud-sync-snapshot.js");
  for (const invalidValue of [null, "unexpected", 42, true]) {
    assert.throws(
      () => validateSnapshot({ schemaVersion: 1, categories: { tasks: invalidValue } }),
      /invalid_cloud_category_value/
    );
  }
});

test("validateSnapshot accepts object and array category values", () => {
  const { validateSnapshot } = require("./regi-cloud-sync-snapshot.js");
  assert.doesNotThrow(() => validateSnapshot({
    schemaVersion: 1,
    categories: { tasks: [{ id: "T1" }], memory: { notes: [] } }
  }));
});


function mutableStorage(initial, failOnWriteKey) {
  const values = { ...initial };
  let failureTriggered = false;
  return {
    values,
    getItem(key) { return Object.prototype.hasOwnProperty.call(values, key) ? values[key] : null; },
    setItem(key, value) {
      if (key === failOnWriteKey && !failureTriggered) { failureTriggered = true; throw new Error("simulated_storage_write_failure"); }
      values[key] = String(value);
    },
    removeItem(key) { delete values[key]; }
  };
}

test("restore requires an explicit owner confirmation and exact selected categories", () => {
  const { restoreSnapshot } = require("./regi-cloud-sync-snapshot.js");
  const target = mutableStorage({ [CATEGORY_KEYS.tasks]: '[{"id":"old"}]' });
  const snapshot = { schemaVersion: 1, categories: { tasks: [{ id: "restored" }] } };
  assert.throws(() => restoreSnapshot(target, snapshot, ["tasks"], "no"), /owner_restore_confirmation_required/);
  assert.throws(() => restoreSnapshot(target, snapshot, ["tasks", "memory"], "RESTORE_REGI_BACKUP"), /restore_category_selection_mismatch/);
  assert.equal(target.getItem(CATEGORY_KEYS.tasks), '[{"id":"old"}]');
});

test("restore applies only the exact allowlisted category after confirmation", () => {
  const { restoreSnapshot } = require("./regi-cloud-sync-snapshot.js");
  const target = mutableStorage({
    [CATEGORY_KEYS.tasks]: '[{"id":"old"}]',
    [CATEGORY_KEYS.memory]: '{"private":"untouched"}'
  });
  const result = restoreSnapshot(
    target,
    { schemaVersion: 1, categories: { tasks: [{ id: "restored" }] } },
    ["tasks"],
    "RESTORE_REGI_BACKUP"
  );
  assert.deepEqual(result, { restoredCategories: ["tasks"], rollbackApplied: false });
  assert.equal(target.getItem(CATEGORY_KEYS.tasks), '[{"id":"restored"}]');
  assert.equal(target.getItem(CATEGORY_KEYS.memory), '{"private":"untouched"}');
});

test("restore rolls back every selected category after a partial write failure", () => {
  const { restoreSnapshot } = require("./regi-cloud-sync-snapshot.js");
  const target = mutableStorage({
    [CATEGORY_KEYS.tasks]: '[{"id":"old-task"}]',
    [CATEGORY_KEYS.memory]: '{"old":"memory"}'
  }, CATEGORY_KEYS.memory);
  const snapshot = {
    schemaVersion: 1,
    categories: { tasks: [{ id: "new-task" }], memory: { new: "memory" } }
  };
  assert.throws(
    () => restoreSnapshot(target, snapshot, ["tasks", "memory"], "RESTORE_REGI_BACKUP"),
    /restore_apply_failed_rolled_back/
  );
  assert.equal(target.getItem(CATEGORY_KEYS.tasks), '[{"id":"old-task"}]');
  assert.equal(target.getItem(CATEGORY_KEYS.memory), '{"old":"memory"}');
});

test("restore rejects sensitive or unknown snapshot content before any write", () => {
  const { restoreSnapshot } = require("./regi-cloud-sync-snapshot.js");
  const target = mutableStorage({ [CATEGORY_KEYS.tasks]: '[{"id":"safe"}]' });
  assert.throws(() => restoreSnapshot(
    target, { schemaVersion: 1, categories: { tasks: { apiKey: "secret" } } },
    ["tasks"], "RESTORE_REGI_BACKUP"
  ), /sensitive_fields_blocked/);
  assert.equal(target.getItem(CATEGORY_KEYS.tasks), '[{"id":"safe"}]');
});


test("isolated export-to-restore round trip reproduces only selected data", () => {
  const { restoreSnapshot, validateSnapshot } = require("./regi-cloud-sync-snapshot.js");
  const source = mutableStorage({
    [CATEGORY_KEYS.tasks]: JSON.stringify([{ id: "fixture-1", title: "Test only" }]),
    [CATEGORY_KEYS.memory]: JSON.stringify({ keepLocal: true })
  });
  const backup = buildSnapshot(source, ["tasks"]);
  assert.deepEqual(validateSnapshot(backup), backup);
  const target = mutableStorage({
    [CATEGORY_KEYS.tasks]: JSON.stringify([{ id: "old" }]),
    [CATEGORY_KEYS.memory]: JSON.stringify({ privateLocal: "unchanged" })
  });
  restoreSnapshot(target, backup, ["tasks"], "RESTORE_REGI_BACKUP");
  assert.deepEqual(JSON.parse(target.getItem(CATEGORY_KEYS.tasks)), [{ id: "fixture-1", title: "Test only" }]);
  assert.deepEqual(JSON.parse(target.getItem(CATEGORY_KEYS.memory)), { privateLocal: "unchanged" });
});

test("restore fails closed when rollback itself cannot write", () => {
  const { restoreSnapshot } = require("./regi-cloud-sync-snapshot.js");
  const values = {
    [CATEGORY_KEYS.tasks]: '[{"id":"old-task"}]',
    [CATEGORY_KEYS.memory]: '{"old":"memory"}'
  };
  const target = {
    getItem(key) { return Object.prototype.hasOwnProperty.call(values, key) ? values[key] : null; },
    setItem(key, value) {
      if (key === CATEGORY_KEYS.memory) throw new Error("persistent_storage_failure");
      values[key] = String(value);
    },
    removeItem(key) { delete values[key]; }
  };
  assert.throws(
    () => restoreSnapshot(target, {
      schemaVersion: 1,
      categories: { tasks: [{ id: "new-task" }], memory: { new: "memory" } }
    }, ["tasks", "memory"], "RESTORE_REGI_BACKUP"),
    /restore_rollback_unverified/
  );
});


test("restore detects silent write failure and verifies rollback", () => {
  const { restoreSnapshot } = require("./regi-cloud-sync-snapshot.js");
  const values = {
    [CATEGORY_KEYS.tasks]: '[{"id":"old-task"}]',
    [CATEGORY_KEYS.memory]: '{"old":"memory"}'
  };
  const target = {
    getItem(key) { return Object.prototype.hasOwnProperty.call(values, key) ? values[key] : null; },
    setItem(key, value) {
      if (key === CATEGORY_KEYS.memory) return; // Simulate storage silently dropping a write.
      values[key] = String(value);
    },
    removeItem(key) { delete values[key]; }
  };
  assert.throws(() => restoreSnapshot(target, {
    schemaVersion: 1,
    categories: { tasks: [{ id: "new-task" }], memory: { new: "memory" } }
  }, ["tasks", "memory"], "RESTORE_REGI_BACKUP"), /restore_apply_failed_rolled_back/);
  assert.equal(target.getItem(CATEGORY_KEYS.tasks), '[{"id":"old-task"}]');
  assert.equal(target.getItem(CATEGORY_KEYS.memory), '{"old":"memory"}');
});

test("restore reports unverified rollback when a prior value cannot be recovered", () => {
  const { restoreSnapshot } = require("./regi-cloud-sync-snapshot.js");
  const values = {
    [CATEGORY_KEYS.tasks]: '[{"id":"old-task"}]',
    [CATEGORY_KEYS.memory]: '{"old":"memory"}'
  };
  let failMemory = false;
  const target = {
    getItem(key) { return Object.prototype.hasOwnProperty.call(values, key) ? values[key] : null; },
    setItem(key, value) {
      if (key === CATEGORY_KEYS.memory) {
        if (failMemory) throw new Error("persistent_memory_failure");
        failMemory = true;
        return;
      }
      values[key] = String(value);
    },
    removeItem(key) { delete values[key]; }
  };
  assert.throws(() => restoreSnapshot(target, {
    schemaVersion: 1,
    categories: { tasks: [{ id: "new-task" }], memory: { new: "memory" } }
  }, ["tasks", "memory"], "RESTORE_REGI_BACKUP"), /restore_rollback_unverified/);
});
