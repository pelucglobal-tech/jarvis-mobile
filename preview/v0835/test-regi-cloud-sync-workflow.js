"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { createSyncWorkflow } = require("./regi-cloud-sync-workflow.js");
const realSnapshotBuilder = require("./regi-cloud-sync-snapshot.js");

function validBuilder() {
  return {
    buildSnapshot(_storage, categories) {
      if (!Array.isArray(categories) || categories.length === 0) throw new Error("explicit_category_selection_required");
      return { schemaVersion: 1, categories: Object.fromEntries(categories.map(name => [name, []])) };
    },
    validateSnapshot(snapshot) {
      if (!snapshot || snapshot.schemaVersion !== 1 || !snapshot.categories || typeof snapshot.categories !== "object" || Array.isArray(snapshot.categories)) {
        throw new Error("invalid_cloud_snapshot");
      }
      return snapshot;
    }
  };
}

test("requires explicit sync dependencies and a complete snapshot validator", () => {
  assert.throws(() => createSyncWorkflow({}), /sync_client_required/);
  assert.throws(() => createSyncWorkflow({ client: { pull() {}, push() {} } }), /complete_snapshot_builder_required/);
  assert.throws(() => createSyncWorkflow({ client: { pull() {}, push() {} }, snapshotBuilder: { buildSnapshot() {} } }), /complete_snapshot_builder_required/);
});

test("prepare upload builds and validates only the selected snapshot", () => {
  const calls = [];
  const builder = validBuilder();
  const originalValidate = builder.validateSnapshot;
  builder.validateSnapshot = value => { calls.push("validate"); return originalValidate(value); };
  const workflow = createSyncWorkflow({
    client: { async pull() {}, async push() {} },
    snapshotBuilder: { ...builder, buildSnapshot(storage, categories) { calls.push(categories); return builder.buildSnapshot(storage, categories); }, validateSnapshot: builder.validateSnapshot }
  });
  const result = workflow.prepareUpload({}, ["tasks"]);
  assert.deepEqual(result, { schemaVersion: 1, categories: { tasks: [] } });
  assert.deepEqual(calls, [["tasks"], "validate"]);
});


test("mergeSnapshots updates selected categories and preserves unselected cloud data", () => {
  const workflow = createSyncWorkflow({
    client: { async pull() {}, async push() {} },
    snapshotBuilder: realSnapshotBuilder
  });
  const merged = workflow.mergeSnapshots(
    { schemaVersion: 1, categories: { tasks: [{ id: "old" }], memory: [{ id: "keep" }], ideas: [{ id: "also-keep" }] } },
    { schemaVersion: 1, categories: { tasks: [{ id: "new" }] } }
  );
  assert.deepEqual(merged.categories, {
    tasks: [{ id: "new" }],
    memory: [{ id: "keep" }],
    ideas: [{ id: "also-keep" }]
  });
});

test("mergeSnapshots rejects malformed or unsafe snapshots", () => {
  const workflow = createSyncWorkflow({
    client: { async pull() {}, async push() {} },
    snapshotBuilder: realSnapshotBuilder
  });
  assert.throws(() => workflow.mergeSnapshots(
    { schemaVersion: 1, categories: { finance: [] } },
    { schemaVersion: 1, categories: { tasks: [] } }
  ), /unknown_cloud_category/);
  assert.throws(() => workflow.mergeSnapshots(
    { schemaVersion: 1, categories: { tasks: [] } },
    { schemaVersion: 1, categories: { memory: [{ api_key: "blocked" }] } }
  ), /sensitive_fields_blocked/);
});

test("upload validates snapshot before network and checks monotonic revision", async () => {
  const calls = [];
  const builder = validBuilder();
  const workflow = createSyncWorkflow({
    client: { async pull() {}, async push(token, revision, data) { calls.push({ token, revision, data }); return { revision: revision + 1 }; } },
    snapshotBuilder: builder
  });
  const result = await workflow.upload({}, "owner-token", 8, ["tasks", "memory"]);
  assert.equal(result.revision, 9);
  assert.deepEqual(calls[0], {
    token: "owner-token",
    revision: 8,
    data: { schemaVersion: 1, categories: { tasks: [], memory: [] } }
  });
  await assert.rejects(() => workflow.upload({}, "owner-token", -1, ["tasks"]), /invalid_expected_revision/);
});

test("upload rejects invalid snapshots before calling the client", async () => {
  let pushes = 0;
  const workflow = createSyncWorkflow({
    client: { async pull() {}, async push() { pushes++; return { revision: 1 }; } },
    snapshotBuilder: {
      buildSnapshot() { return { schemaVersion: 1, categories: { finance: [] } }; },
      validateSnapshot() { throw new Error("unknown_cloud_category:finance"); }
    }
  });
  assert.throws(() => workflow.upload({}, "owner-token", 0, ["tasks"]), /unknown_cloud_category/);
  assert.equal(pushes, 0);
});

test("upload rejects a server revision that does not increment exactly once", async () => {
  const workflow = createSyncWorkflow({
    client: { async pull() {}, async push() { return { revision: 7 }; } },
    snapshotBuilder: validBuilder()
  });
  await assert.rejects(() => workflow.upload({}, "owner-token", 8, ["tasks"]), /invalid_upload_revision/);
});

test("download returns validated cloud snapshot and never writes local storage", async () => {
  let pulls = 0;
  let writes = 0;
  const workflow = createSyncWorkflow({
    client: { async pull() { pulls++; return { revision: 2, data: { schemaVersion: 1, categories: { tasks: [] } } }; }, async push() {} },
    snapshotBuilder: realSnapshotBuilder
  });
  const result = await workflow.download("owner-token");
  assert.equal(pulls, 1);
  assert.equal(writes, 0);
  assert.equal(result.revision, 2);
  assert.deepEqual(result.data.categories.tasks, []);
});

test("download rejects unknown or malformed cloud snapshots", async () => {
  const workflow = createSyncWorkflow({
    client: { async pull() { return { revision: 1, data: { schemaVersion: 1, categories: { finances: [] } } }; }, async push() {} },
    snapshotBuilder: realSnapshotBuilder
  });
  await assert.rejects(() => workflow.download("owner-token"), /unknown_cloud_category/);
});

test("download rejects invalid cloud revisions", async () => {
  const workflow = createSyncWorkflow({
    client: { async pull() { return { revision: -1, data: { schemaVersion: 1, categories: {} } }; }, async push() {} },
    snapshotBuilder: realSnapshotBuilder
  });
  await assert.rejects(() => workflow.download("owner-token"), /invalid_cloud_revision/);
});

test("mergeSnapshots does not mutate either source snapshot", () => {
  const workflow = createSyncWorkflow({
    client: { async pull() {}, async push() {} },
    snapshotBuilder: realSnapshotBuilder
  });
  const cloud = { schemaVersion: 1, categories: { tasks: [{ id: "cloud" }], memory: [{ id: "preserve" }] } };
  const local = { schemaVersion: 1, categories: { tasks: [{ id: "local" }] } };
  const cloudBefore = JSON.stringify(cloud);
  const localBefore = JSON.stringify(local);
  const merged = workflow.mergeSnapshots(cloud, local);
  assert.deepEqual(merged.categories, {
    tasks: [{ id: "local" }],
    memory: [{ id: "preserve" }]
  });
  assert.equal(JSON.stringify(cloud), cloudBefore);
  assert.equal(JSON.stringify(local), localBefore);
  assert.notEqual(merged, cloud);
  assert.notEqual(merged.categories, cloud.categories);
});

test("upload surfaces revision conflicts without retrying or repeating writes", async () => {
  let writeAttempts = 0;
  const conflict = Object.assign(new Error("sync_revision_conflict"), { status: 409 });
  const workflow = createSyncWorkflow({
    client: {
      async pull() { return { revision: 3, data: { schemaVersion: 1, categories: {} } }; },
      async push() { writeAttempts++; throw conflict; }
    },
    snapshotBuilder: realSnapshotBuilder
  });
  await assert.rejects(
    () => workflow.upload({ getItem() { return null; } }, "temporary-session", 3, ["tasks"]),
    error => error.message === "sync_revision_conflict" && error.status === 409
  );
  assert.equal(writeAttempts, 1);
});


test("two-device concurrent edits fail closed on stale revision and preserve unselected cloud categories", async () => {
  let state = {
    revision: 7,
    data: {
      schemaVersion: 1,
      categories: {
        tasks: [{ id: "shared-task", title: "Versión inicial" }],
        memory: [{ id: "memory-keep", note: "No sobrescribir" }]
      }
    }
  };
  let writeAttempts = 0;
  const clientForDevice = () => ({
    async pull() {
      return { revision: state.revision, data: JSON.parse(JSON.stringify(state.data)) };
    },
    async push(_token, expectedRevision, data) {
      writeAttempts++;
      if (expectedRevision !== state.revision) {
        throw Object.assign(new Error("sync_revision_conflict"), { status: 409 });
      }
      state = { revision: state.revision + 1, data: JSON.parse(JSON.stringify(data)) };
      return { revision: state.revision };
    }
  });
  const androidClient = clientForDevice();
  const pcClient = clientForDevice();
  const android = createSyncWorkflow({ client: androidClient, snapshotBuilder: realSnapshotBuilder });
  const pc = createSyncWorkflow({ client: pcClient, snapshotBuilder: realSnapshotBuilder });
  const androidBase = await android.download("android-session");
  const pcBase = await pc.download("pc-session");
  assert.equal(androidBase.revision, 7);
  assert.equal(pcBase.revision, 7);

  const androidStorage = {
    getItem(key) {
      if (key === realSnapshotBuilder.CATEGORY_KEYS.tasks) {
        return JSON.stringify([{ id: "shared-task", title: "Cambio desde Android" }]);
      }
      return null;
    }
  };
  const pcStorage = {
    getItem(key) {
      if (key === realSnapshotBuilder.CATEGORY_KEYS.tasks) {
        return JSON.stringify([{ id: "shared-task", title: "Cambio desde PC" }]);
      }
      return null;
    }
  };

  const androidSelected = android.prepareUpload(androidStorage, ["tasks"]);
  const androidMerged = android.mergeSnapshots(androidBase.data, androidSelected);
  const androidWrite = await androidClient.push("android-session", androidBase.revision, androidMerged);
  assert.equal(androidWrite.revision, 8);
  assert.deepEqual(state.data.categories.memory, [{ id: "memory-keep", note: "No sobrescribir" }]);

  const pcSelectedFromStaleBase = pc.prepareUpload(pcStorage, ["tasks"]);
  const pcStaleMerged = pc.mergeSnapshots(pcBase.data, pcSelectedFromStaleBase);
  await assert.rejects(
    () => pcClient.push("pc-session", pcBase.revision, pcStaleMerged),
    error => error.message === "sync_revision_conflict" && error.status === 409
  );
  assert.equal(writeAttempts, 2, "stale write must not be retried automatically");
  assert.equal(state.data.categories.tasks[0].title, "Cambio desde Android");

  const latest = await pc.download("pc-session");
  const reviewedLocalSelection = pc.prepareUpload(pcStorage, ["tasks"]);
  const reviewedMerge = pc.mergeSnapshots(latest.data, reviewedLocalSelection);
  assert.deepEqual(reviewedMerge.categories.memory, [{ id: "memory-keep", note: "No sobrescribir" }]);
  assert.equal(reviewedMerge.categories.tasks[0].title, "Cambio desde PC");
  const resolved = await pcClient.push("pc-session", latest.revision, reviewedMerge);
  assert.equal(resolved.revision, 9);
  assert.equal(state.data.categories.tasks[0].title, "Cambio desde PC");
  assert.deepEqual(state.data.categories.memory, [{ id: "memory-keep", note: "No sobrescribir" }]);
  assert.equal(writeAttempts, 3);
});
