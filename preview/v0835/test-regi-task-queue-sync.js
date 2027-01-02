"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { createQueue } = require("./regi-task-queue.js");

function setup(scope) {
  const values = {}; let writes = 0;
  const queue = createQueue({ getItem: k => values[k] ?? null, setItem: (k, v) => { writes++; values[k] = v; } });
  queue.add({ title: "Ficticia", sourceTaskId: "1", sourceStatus: "Pendiente", scope });
  const sync = (sourceStatus, id = "1") => queue.syncFromSource([{ sourceTaskId: id, sourceStatus, priority: "Alta" }]);
  return { queue, sync, status: () => queue.list()[0].status, writes: () => writes };
}

test("linked record follows the source task, including reopening", () => {
  const t = setup();
  for (const [source, expected] of [["En proceso", "in_progress"], ["Completada", "completed"], ["Pendiente", "queued"]]) {
    t.sync(source); assert.equal(t.status(), expected);
  }
});
test("repeating a sync writes nothing and creates nothing", () => {
  const t = setup(); t.sync("En proceso"); const before = t.writes();
  assert.deepEqual(t.sync("En proceso"), { updated: 0 });
  t.sync("Pendiente", "otra");
  assert.equal(t.writes(), before); assert.equal(t.queue.list().length, 1);
});
test("a queue block survives edits until the source is completed", () => {
  const t = setup(); t.queue.updateStatus(t.queue.list()[0].id, "blocked");
  t.sync("En proceso"); assert.equal(t.status(), "blocked");
  t.sync("Completada"); assert.equal(t.status(), "completed");
});
test("external records are never changed by sync", () => {
  const t = setup("external"); t.sync("En proceso");
  assert.equal(t.status(), "queued"); assert.equal(t.queue.list()[0].approval, "pending");
});
