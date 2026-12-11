"use strict";
const assert = require("node:assert/strict");
const { createQueue, storageKey, maxTasks } = require("./regi-task-queue.js");

function memoryStorage() {
  const values = new Map();
  return {
    getItem: key => values.has(key) ? values.get(key) : null,
    setItem: (key, value) => values.set(key, value)
  };
}

const storage = memoryStorage();
const queue = createQueue(storage);
const internal = queue.add({ title: "Revisar subtítulos", department: "Aula Digital" });
assert.equal(queue.list().length, 1);
assert.equal(queue.claimNext().status, "in_progress");
assert.equal(queue.updateStatus(internal.id, "completed").status, "completed");

const external = queue.add({ title: "Enviar mensaje", scope: "external" });
assert.throws(() => queue.claimNext(), /owner_approval_required|transition_not_allowed/);
assert.equal(queue.list().find(task => task.id === external.id).status, "queued");
assert.equal(queue.setApproval(external.id, "approved").approval, "approved");
assert.equal(queue.claimNext().id, external.id);
assert.throws(() => queue.updateStatus(external.id, "queued"), /transition_not_allowed/);

assert.equal(storage.getItem(storageKey) !== null, true);
assert.equal(maxTasks, 100);
console.log("REGI task queue: all checks passed");
