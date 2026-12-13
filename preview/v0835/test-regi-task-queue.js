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
const linkedStorage = memoryStorage();
const linkedQueue = createQueue(linkedStorage);
const linked = linkedQueue.add({ title: "Revisar piloto", sourceTaskId: "legacy-123", sourceStatus: "Pendiente", priority: "Alta", sourceSteps: [{text:"Preparar guion",done:true},{text:"Revisar audio",done:false}], sourceSuccessCriteria:"Audio claro", sourceEvidence:"Borrador v1", sourceDueDate:"2026-12-20", sourceObjectiveId:"obj-1", sourceAgent:"Agente Aula Digital", sourceUpdatedAt:"2026-12-12T10:00:00.000Z" });
assert.equal(linkedQueue.findBySourceTaskId("legacy-123").id, linked.id);
assert.deepEqual(linked.sourceSteps,[{text:"Preparar guion",done:true},{text:"Revisar audio",done:false}]);
assert.equal(linked.sourceSuccessCriteria,"Audio claro");assert.equal(linked.sourceEvidence,"Borrador v1");assert.equal(linked.sourceDueDate,"2026-12-20");assert.equal(linked.sourceObjectiveId,"obj-1");assert.equal(linked.sourceAgent,"Agente Aula Digital");assert.equal(linked.sourceUpdatedAt,"2026-12-12T10:00:00.000Z");
assert.deepEqual(linkedQueue.list()[0].sourceSteps,linked.sourceSteps);
const unchangedSource=linkedQueue.compareSourceTask("legacy-123",{sourceStatus:"Pendiente",priority:"Alta",sourceSteps:[{text:"Preparar guion",done:true},{text:"Revisar audio",done:false}],sourceSuccessCriteria:"Audio claro",sourceEvidence:"Borrador v1",sourceDueDate:"2026-12-20",sourceObjectiveId:"obj-1",sourceAgent:"Agente Aula Digital",sourceUpdatedAt:"2026-12-12T10:00:00.000Z"});
assert.equal(unchangedSource.found,true);assert.deepEqual(unchangedSource.changedFields,[]);
const changedSource=linkedQueue.compareSourceTask("legacy-123",{sourceStatus:"En proceso",priority:"Alta",sourceSteps:[{text:"Preparar guion",done:true},{text:"Revisar audio",done:true}],sourceSuccessCriteria:"Audio claro",sourceEvidence:"Borrador v2",sourceDueDate:"2026-12-20",sourceObjectiveId:"obj-1",sourceAgent:"Agente Aula Digital",sourceUpdatedAt:"2026-12-13T10:00:00.000Z"});
assert.deepEqual(changedSource.changedFields,["sourceStatus","sourceSteps","sourceEvidence","sourceUpdatedAt"]);
assert.equal(linkedQueue.compareSourceTask("missing",{sourceStatus:"Pendiente"}).found,false);
assert.throws(()=>linkedQueue.compareSourceTask("legacy-123",null),/source_comparison_invalid/);
assert.throws(() => linkedQueue.add({ title: "Duplicada", sourceTaskId: "legacy-123" }), /source_task_already_queued/);
assert.throws(() => linkedQueue.add({ title: "Inválida", scope: "unknown" }), /scope_invalid/);
assert.throws(() => linkedQueue.add({ title: 42 }), /title_invalid/);
assert.equal(queue.claimNext().status, "in_progress");
assert.equal(queue.updateStatus(internal.id, "completed").status, "completed");

const external = queue.add({ title: "Enviar mensaje", scope: "external" });
assert.equal(queue.claimNext(), null);
assert.equal(queue.list().find(task => task.id === external.id).status, "queued");
assert.equal(queue.setApproval(external.id, "approved").approval, "approved");
assert.equal(queue.claimNext().id, external.id);
assert.equal(queue.updateStatus(external.id, "completed").status, "completed");
assert.throws(() => queue.updateStatus(external.id, "in_progress"), /transition_not_allowed/);

assert.equal(storage.getItem(storageKey) !== null, true);
assert.equal(maxTasks, 100);

const rejectedStorage = memoryStorage();
const rejectedQueue = createQueue(rejectedStorage);
const rejected = rejectedQueue.add({ title: "Publicar contenido", scope: "external" });
assert.equal(rejectedQueue.setApproval(rejected.id, "rejected").status, "cancelled");
assert.equal(rejectedQueue.claimNext(), null);

const corruptStorage = memoryStorage();
corruptStorage.setItem(storageKey, "{not-json");
assert.throws(() => createQueue(corruptStorage).list(), /queue_data_invalid/);

const invalidStorage = memoryStorage();
invalidStorage.setItem(storageKey, JSON.stringify({ version: 1, tasks: [{ id: "x", title: "x", status: "unknown" }] }));
assert.throws(() => createQueue(invalidStorage).list(), /queue_data_invalid/);


function storedTask(overrides = {}) {
  const now = new Date().toISOString();
  return {
    id: "task_valid",
    title: "Tarea válida",
    description: "",
    department: "",
    scope: "internal",
    requiresApproval: false,
    approval: "not_required",
    status: "queued",
    createdAt: now,
    updatedAt: now,
    history: [{ at: now, event: "created" }],
    ...overrides
  };
}

const malformedHistoryStorage = memoryStorage();
malformedHistoryStorage.setItem(storageKey, JSON.stringify({
  version: 1,
  tasks: [storedTask({ history: [{ at: "fecha-invalida", event: "created" }] })]
}));
assert.throws(() => createQueue(malformedHistoryStorage).list(), /queue_data_invalid/);

const approvalMismatchStorage = memoryStorage();
approvalMismatchStorage.setItem(storageKey, JSON.stringify({
  version: 1,
  tasks: [storedTask({ scope: "external", requiresApproval: false, approval: "not_required" })]
}));
assert.throws(() => createQueue(approvalMismatchStorage).list(), /queue_data_invalid/);

const duplicateIdStorage = memoryStorage();
duplicateIdStorage.setItem(storageKey, JSON.stringify({
  version: 1,
  tasks: [storedTask(), storedTask()]
}));
assert.throws(() => createQueue(duplicateIdStorage).list(), /queue_data_invalid/);

const unreadableStorage = {
  getItem: () => { throw new Error("storage denied"); },
  setItem: () => {}
};
assert.throws(() => createQueue(unreadableStorage).list(), /queue_storage_unavailable/);

const quotaStorage = {
  getItem: () => null,
  setItem: () => { const error = new Error("full"); error.name = "QuotaExceededError"; throw error; }
};
assert.throws(() => createQueue(quotaStorage).add({ title: "Guardar" }), /queue_storage_full/);


const legacyStorage = memoryStorage();
const legacyTask = storedTask();
delete legacyTask.sourceTaskId;
delete legacyTask.sourceStatus;
delete legacyTask.priority;
legacyStorage.setItem(storageKey, JSON.stringify({ version: 1, tasks: [legacyTask] }));
assert.equal(createQueue(legacyStorage).list()[0].id, "task_valid");

const fullStorage = memoryStorage();
const fullQueue = createQueue(fullStorage);
for (let i = 0; i < maxTasks; i++) fullQueue.add({ title: "Tarea " + i });
assert.equal(fullQueue.list().length, maxTasks);
assert.throws(() => fullQueue.add({ title: "Tarea adicional" }), /queue_limit_reached/);

console.log("REGI task queue: all checks passed");
