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


test("blocks private keys, cookies, access keys and session identifiers in local snapshots", () => {
  for (const key of ["privateKey", "private_key", "clientSecret", "cookie", "sessionId", "accessKey", "refresh_token", "authHeader", "bearer"]) {
    assert.throws(() => buildSnapshot(storage({
      [CATEGORY_KEYS.memory]: JSON.stringify({ nested: [{ [key]: "must-not-sync" }] })
    }), ["memory"]), /sensitive_fields_blocked/, key);
  }
});
