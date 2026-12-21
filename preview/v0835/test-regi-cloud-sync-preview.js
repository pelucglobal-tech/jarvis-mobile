"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const preview = require("./regi-cloud-sync-preview.js");
const snapshotBuilder = require("./regi-cloud-sync-snapshot.js");

function makeStorage(values) {
  const reads = [];
  let writes = 0;
  return {
    reads,
    get writes() { return writes; },
    getItem(key) { reads.push(key); return Object.hasOwn(values, key) ? values[key] : null; },
    setItem() { writes++; }
  };
}

test("prepares readable preview with the real allowlisted snapshot builder", () => {
  const storage = makeStorage({
    [snapshotBuilder.CATEGORY_KEYS.tasks]: JSON.stringify([{ id: "T1", title: "Tarea" }]),
    regi_owner_token_v1: "must-never-be-read"
  });
  const result = preview.preparePreview(storage, ["tasks"], snapshotBuilder);
  assert.equal(result.categoryCount, 1);
  assert.match(result.json, /Tarea/);
  assert.equal(result.byteLength, new TextEncoder().encode(JSON.stringify(result.snapshot)).length);
  assert.deepEqual(result.snapshot, { schemaVersion: 1, categories: { tasks: [{ id: "T1", title: "Tarea" }] } });
  assert.equal(storage.reads.includes("regi_owner_token_v1"), false);
});

test("preview deeply freezes nested snapshot data after generating the review JSON", () => {
  const storage = makeStorage({
    [snapshotBuilder.CATEGORY_KEYS.tasks]: JSON.stringify([
      { id: "T2", details: { labels: ["reviewed"] } }
    ])
  });
  const result = preview.preparePreview(storage, ["tasks"], snapshotBuilder);
  assert.equal(Object.isFrozen(result), true);
  assert.equal(Object.isFrozen(result.snapshot), true);
  assert.equal(Object.isFrozen(result.snapshot.categories), true);
  assert.equal(Object.isFrozen(result.snapshot.categories.tasks), true);
  assert.equal(Object.isFrozen(result.snapshot.categories.tasks[0].details.labels), true);
  assert.throws(() => result.snapshot.categories.tasks[0].details.labels.push("tamper"), TypeError);
  assert.match(result.json, /reviewed/);
  assert.doesNotMatch(result.json, /tamper/);
  assert.equal(storage.writes, 0);
});

test("rejects empty or missing explicit category selection", () => {
  const storage = makeStorage({});
  assert.throws(() => preview.preparePreview(storage, [], snapshotBuilder), /explicit_category_selection_required/);
  assert.throws(() => preview.preparePreview(storage, null, snapshotBuilder), /explicit_category_selection_required/);
});

test("requires a complete snapshot builder", () => {
  assert.throws(() => preview.preparePreview({}, ["tasks"], null), /snapshot_builder_required/);
  assert.throws(() => preview.preparePreview({}, ["tasks"], { buildSnapshot() {} }), /snapshot_builder_required/);
});

test("rejects nested sensitive data through the real snapshot validator", () => {
  const storage = makeStorage({
    [snapshotBuilder.CATEGORY_KEYS.memory]: JSON.stringify({ notes: [{ accessToken: "secret" }] })
  });
  assert.throws(() => preview.preparePreview(storage, ["memory"], snapshotBuilder), /sensitive_fields_blocked/);
});

test("rejects malformed local JSON and categories outside the allowlist", () => {
  const malformed = makeStorage({ [snapshotBuilder.CATEGORY_KEYS.tasks]: "{" });
  assert.throws(() => preview.preparePreview(malformed, ["tasks"], snapshotBuilder), /invalid_local_json/);
  assert.throws(() => preview.preparePreview(makeStorage({}), ["finance"], snapshotBuilder), /category_not_syncable/);
});

test("does not mutate storage, call fetch, or read unselected categories", () => {
  let requests = 0;
  const storage = makeStorage({
    [snapshotBuilder.CATEGORY_KEYS.tasks]: '{"safe":true}',
    [snapshotBuilder.CATEGORY_KEYS.memory]: '{"private":"not-selected"}'
  });
  const result = preview.preparePreview(storage, ["tasks"], snapshotBuilder);
  assert.equal(storage.writes, 0);
  assert.equal(requests, 0);
  assert.deepEqual(storage.reads, [snapshotBuilder.CATEGORY_KEYS.tasks]);
  assert.deepEqual(result.snapshot.categories.tasks, { safe: true });
});

test("rejects payloads exceeding the shared 200 KB safety limit", () => {
  const storage = makeStorage({
    [snapshotBuilder.CATEGORY_KEYS.tasks]: JSON.stringify({ note: "x".repeat(snapshotBuilder.MAX_BYTES) })
  });
  assert.throws(() => preview.preparePreview(storage, ["tasks"], snapshotBuilder), /sync_payload_too_large/);
});

test("owner UI exposes exactly the allowlisted sync categories and loads modules in dependency order", () => {
  const html = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
  const checkboxes = [...html.matchAll(/class="regi-sync-category" value="([^"]+)"/g)].map(match => match[1]);
  assert.deepEqual(checkboxes.sort(), Object.keys(snapshotBuilder.CATEGORY_KEYS).sort());
  assert.ok(html.indexOf('src="./regi-cloud-sync-snapshot.js"') < html.indexOf('src="./regi-cloud-sync-preview.js"'));
  assert.ok(html.includes("REGI_CLOUD_SYNC_PREVIEW.preparePreview"));
  assert.ok(html.includes("No se ha enviado nada."));
  const ui = fs.readFileSync(path.join(__dirname, "regi-cloud-sync-ui.js"), "utf8");
  assert.ok(ui.includes("Comparar memoria local y nube"));
  assert.ok(ui.includes("REGI_CLOUD_SYNC_PREVIEW.compareSnapshots"));
  assert.ok(ui.includes("no se ha aplicado, subido ni modificado ningún dato."));
  assert.ok(ui.includes("activeToken()"));
  assert.equal(checkboxes.includes("finance"), false);
  assert.equal(checkboxes.includes("approvals"), false);
});

test("compares selected local and cloud categories without mutating or writing", () => {
  const local = {
    schemaVersion: 1,
    categories: {
      tasks: [{ id: "local-1" }],
      memory: [{ id: "same" }]
    }
  };
  const cloud = {
    schemaVersion: 1,
    categories: {
      tasks: [{ id: "cloud-1" }],
      memory: [{ id: "same" }],
      ideas: [{ id: "unselected" }]
    }
  };
  const localBefore = JSON.stringify(local);
  const cloudBefore = JSON.stringify(cloud);
  const result = preview.compareSnapshots(local, cloud, ["tasks", "memory"], snapshotBuilder);
  assert.deepEqual(result.categories.map(item => item.status), ["different", "identical"]);
  assert.equal(result.identical, false);
  assert.equal(result.writesPerformed, 0);
  assert.equal(JSON.stringify(local), localBefore);
  assert.equal(JSON.stringify(cloud), cloudBefore);
});

test("comparison ignores object property order but preserves array order", () => {
  const local = { schemaVersion: 1, categories: { memory: [{ first: 1, second: 2 }], tasks: [{ id: "a" }, { id: "b" }] } };
  const cloud = { schemaVersion: 1, categories: { tasks: [{ id: "a" }, { id: "b" }], memory: [{ second: 2, first: 1 }] } };
  const result = preview.compareSnapshots(local, cloud, ["memory", "tasks"], snapshotBuilder);
  assert.deepEqual(result.categories.map(item => item.status), ["identical", "identical"]);
  cloud.categories.tasks.reverse();
  const reorderedArray = preview.compareSnapshots(local, cloud, ["tasks"], snapshotBuilder);
  assert.equal(reorderedArray.categories[0].status, "different");
});

test("prepares a restore plan with local backup and no writes", () => {
  const local = { schemaVersion: 1, categories: { tasks: [{ id: "local" }], memory: [{ id: "keep-local" }] } };
  const cloud = { schemaVersion: 1, categories: { tasks: [{ id: "cloud" }], memory: [{ id: "cloud-memory" }], ideas: [{ id: "not-selected" }] } };
  const localBefore = JSON.stringify(local);
  const cloudBefore = JSON.stringify(cloud);
  const plan = preview.prepareRestorePlan(local, cloud, ["tasks", "memory"], snapshotBuilder);
  assert.deepEqual(plan.backupSnapshot.categories, { tasks: [{ id: "local" }], memory: [{ id: "keep-local" }] });
  assert.deepEqual(plan.restoreSnapshot.categories, { tasks: [{ id: "cloud" }], memory: [{ id: "cloud-memory" }] });
  assert.equal(plan.writesPerformed, 0);
  assert.equal(plan.applied, false);
  assert.equal(JSON.stringify(local), localBefore);
  assert.equal(JSON.stringify(cloud), cloudBefore);
});

test("restore plan refuses missing cloud categories and invalid selections", () => {
  const local = { schemaVersion: 1, categories: { tasks: [] } };
  const cloud = { schemaVersion: 1, categories: {} };
  const cloudWithTasks = { schemaVersion: 1, categories: { tasks: [] } };
  assert.throws(() => preview.prepareRestorePlan(local, cloud, ["tasks"], snapshotBuilder), /cloud_category_missing/);
  assert.throws(() => preview.prepareRestorePlan(local, cloud, [], snapshotBuilder), /explicit_category_selection_required/);
  assert.throws(() => preview.prepareRestorePlan(local, cloudWithTasks, ["finance"], snapshotBuilder), /category_not_syncable/);
  assert.throws(() => preview.prepareRestorePlan(local, cloudWithTasks, ["tasks", "tasks"], snapshotBuilder), /duplicate_category_selection/);
});

test("restore plan deeply freezes independent backups and selected cloud data", () => {
  const local = {
    schemaVersion: 1,
    categories: { tasks: [{ id: "local", details: { labels: ["local"] } }], ideas: [{ id: "local-idea" }] }
  };
  const cloud = {
    schemaVersion: 1,
    categories: { tasks: [{ id: "cloud", details: { labels: ["cloud"] } }], ideas: [{ id: "cloud-idea" }] }
  };
  const plan = preview.prepareRestorePlan(local, cloud, ["tasks"], snapshotBuilder);

  assert.equal(Object.isFrozen(plan), true);
  assert.equal(Object.isFrozen(plan.categories), true);
  assert.equal(Object.isFrozen(plan.backupSnapshot), true);
  assert.equal(Object.isFrozen(plan.backupSnapshot.categories), true);
  assert.equal(Object.isFrozen(plan.backupSnapshot.categories.tasks), true);
  assert.equal(Object.isFrozen(plan.backupSnapshot.categories.tasks[0].details.labels), true);
  assert.equal(Object.isFrozen(plan.restoreSnapshot.categories.tasks[0].details.labels), true);
  assert.deepEqual(Object.keys(plan.backupSnapshot.categories), ["tasks"]);
  assert.deepEqual(Object.keys(plan.restoreSnapshot.categories), ["tasks"]);

  local.categories.tasks[0].details.labels.push("mutated-local");
  cloud.categories.tasks[0].details.labels.push("mutated-cloud");
  assert.deepEqual(plan.backupSnapshot.categories.tasks[0].details.labels, ["local"]);
  assert.deepEqual(plan.restoreSnapshot.categories.tasks[0].details.labels, ["cloud"]);
  assert.throws(() => plan.restoreSnapshot.categories.tasks[0].details.labels.push("tamper"), TypeError);
  assert.throws(() => { plan.categories[0] = "memory"; }, TypeError);
});

test("comparison requires explicit allowlisted categories and valid snapshots", () => {
  const valid = { schemaVersion: 1, categories: { tasks: [] } };
  assert.throws(() => preview.compareSnapshots(valid, valid, [], snapshotBuilder), /explicit_category_selection_required/);
  assert.throws(() => preview.compareSnapshots(valid, valid, ["finance"], snapshotBuilder), /category_not_syncable/);
  assert.throws(() => preview.compareSnapshots(valid, valid, ["tasks", "tasks"], snapshotBuilder), /duplicate_category_selection/);
  assert.throws(() => preview.compareSnapshots(valid, { schemaVersion: 9, categories: {} }, ["tasks"], snapshotBuilder), /invalid_cloud_snapshot/);
});
