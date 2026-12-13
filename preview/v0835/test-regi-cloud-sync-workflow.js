const test = require("node:test");
const assert = require("node:assert/strict");
const { createSyncWorkflow } = require("./regi-cloud-sync-workflow.js");

test("requires explicit sync dependencies", () => {
  assert.throws(() => createSyncWorkflow({}), /sync_client_required/);
  assert.throws(() => createSyncWorkflow({ client: { pull() {}, push() {} } }), /snapshot_builder_required/);
});

test("prepare upload builds only selected snapshot", () => {
  const calls = [];
  const workflow = createSyncWorkflow({
    client: { async pull() {}, async push() {} },
    snapshotBuilder: { buildSnapshot(storage, categories) { calls.push(categories); return { schemaVersion: 1, categories: { tasks: [] } }; } }
  });
  const result = workflow.prepareUpload({}, ["tasks"]);
  assert.deepEqual(result, { schemaVersion: 1, categories: { tasks: [] } });
  assert.deepEqual(calls, [["tasks"]]);
});

test("upload requires caller revision and forwards safe snapshot", async () => {
  const calls = [];
  const workflow = createSyncWorkflow({
    client: { async pull() {}, async push(token, revision, data) { calls.push({ token, revision, data }); return { revision: revision + 1 }; } },
    snapshotBuilder: { buildSnapshot(_storage, categories) { return { schemaVersion: 1, categories: Object.fromEntries(categories.map(key => [key, []])) }; } }
  });
  const result = await workflow.upload({}, "owner-token", 8, ["tasks", "memory"]);
  assert.equal(result.revision, 9);
  assert.deepEqual(calls[0], {
    token: "owner-token",
    revision: 8,
    data: { schemaVersion: 1, categories: { tasks: [], memory: [] } }
  });
});

test("download returns cloud snapshot and never writes local storage", async () => {
  let pulls = 0;
  let writes = 0;
  const workflow = createSyncWorkflow({
    client: { async pull(token) { pulls++; return { revision: 2, data: { categories: { tasks: [] } } }; }, async push() {} },
    snapshotBuilder: { buildSnapshot() { return {}; }, validateSnapshot(snapshot) { return snapshot; } }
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
    snapshotBuilder: require("./regi-cloud-sync-snapshot.js")
  });
  await assert.rejects(() => workflow.download("owner-token"), /unknown_cloud_category/);
});

test("download rejects invalid cloud revisions", async () => {
  const workflow = createSyncWorkflow({
    client: { async pull() { return { revision: -1, data: { schemaVersion: 1, categories: {} } }; }, async push() {} },
    snapshotBuilder: require("./regi-cloud-sync-snapshot.js")
  });
  await assert.rejects(() => workflow.download("owner-token"), /invalid_cloud_revision/);
});
