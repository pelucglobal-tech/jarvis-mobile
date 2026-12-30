(function (root) {
  "use strict";

  const STORAGE_KEY = "regi_task_queue_v1";
  const MAX_TASKS = 100;
  const STATUSES = ["queued", "in_progress", "blocked", "completed", "cancelled"];
  const ALLOWED = {
    queued: ["in_progress", "blocked", "cancelled"],
    in_progress: ["queued", "blocked", "completed", "cancelled"],
    blocked: ["queued", "cancelled"],
    completed: [],
    cancelled: []
  };

  function createQueue(storage) {
    const store = storage || (root && root.localStorage);
    if (!store) throw new Error("storage_unavailable");

    function read() {
      let raw;
      try {
        raw = store.getItem(STORAGE_KEY);
      } catch (_) {
        throw new Error("queue_storage_unavailable");
      }
      if (!raw) return { version: 1, tasks: [] };
      let data;
      try {
        data = JSON.parse(raw);
      } catch (_) {
        throw new Error("queue_data_invalid");
      }
      if (!data || data.version !== 1 || !Array.isArray(data.tasks) || data.tasks.length > MAX_TASKS) {
        throw new Error("queue_data_invalid");
      }
      const seenIds = new Set();
      const seenSources = new Set();
      const valid = data.tasks.every(task => {
        if (!task || typeof task.id !== "string" || !task.id || task.id.length > 100 ||
            seenIds.has(task.id) || typeof task.title !== "string" || !task.title.trim() ||
            task.title.length > 120 || typeof task.description !== "string" ||
            task.description.length > 1000 || typeof task.department !== "string" ||
            task.department.length > 80 || (task.sourceTaskId !== null && task.sourceTaskId !== undefined &&
              (typeof task.sourceTaskId !== "string" || !task.sourceTaskId || task.sourceTaskId.length > 100 ||
               seenSources.has(task.sourceTaskId))) || !["internal", "external"].includes(task.scope) ||
            !STATUSES.includes(task.status) || typeof task.createdAt !== "string" ||
            Number.isNaN(Date.parse(task.createdAt)) || typeof task.updatedAt !== "string" ||
            Number.isNaN(Date.parse(task.updatedAt)) || typeof task.requiresApproval !== "boolean" ||
            !Array.isArray(task.history) || task.history.length < 1 || task.history.length > 100 ||
            !task.history.every(entry => entry && typeof entry.at === "string" &&
              !Number.isNaN(Date.parse(entry.at)) && typeof entry.event === "string" &&
              entry.event.length > 0 && entry.event.length <= 80) ||
            (task.sourceSteps !== undefined && (!Array.isArray(task.sourceSteps) || task.sourceSteps.length > 30 ||
              !task.sourceSteps.every(step => step && typeof step.text === "string" && step.text.length <= 240 && typeof step.done === "boolean"))) ||
            ["sourceSuccessCriteria", "sourceEvidence", "sourceDueDate", "sourceObjectiveId", "sourceAgent", "sourceUpdatedAt"].some(key =>
              task[key] !== undefined && (typeof task[key] !== "string" || task[key].length > (key === "sourceEvidence" ? 2000 : 240)))) return false;
        seenIds.add(task.id);
        if (task.sourceTaskId) seenSources.add(task.sourceTaskId);
        const external = task.scope === "external";
        if (task.requiresApproval !== external) return false;
        if (external) {
          if (!["pending", "approved", "rejected"].includes(task.approval)) return false;
          if (task.status === "in_progress" && task.approval !== "approved") return false;
          if (task.approval === "rejected" && task.status !== "cancelled") return false;
        } else if (task.approval !== "not_required") return false;
        return true;
      });
      if (!valid) throw new Error("queue_data_invalid");
      return data;
    }

    function write(data) {
      if (data.tasks.length > MAX_TASKS) throw new Error("queue_limit_reached");
      try {
        store.setItem(STORAGE_KEY, JSON.stringify(data));
      } catch (error) {
        if (error && (error.name === "QuotaExceededError" || error.code === 22)) {
          throw new Error("queue_storage_full");
        }
        throw error;
      }
    }

    function cleanText(value, max) {
      return String(value || "").trim().slice(0, max);
    }

    function list() {
      return read().tasks.slice().sort((a, b) => a.createdAt.localeCompare(b.createdAt));
    }

    function findBySourceTaskId(sourceTaskId) {
      if (typeof sourceTaskId !== "string" || !sourceTaskId) return null;
      return read().tasks.find(task => task.sourceTaskId === sourceTaskId) || null;
    }

    function compareSourceTask(sourceTaskId, source) {
      if (typeof sourceTaskId !== "string" || !sourceTaskId || !source || typeof source !== "object") throw new Error("source_comparison_invalid");
      const task = read().tasks.find(item => item.sourceTaskId === sourceTaskId);
      if (!task) return { found: false, changedFields: [], task: null };
      const steps = Array.isArray(source.sourceSteps) ? source.sourceSteps : [];
      const current = {
        sourceStatus: cleanText(source.sourceStatus, 40),
        priority: cleanText(source.priority, 20),
        sourceSteps: steps.slice(0, 30).map(step => ({ text: cleanText(step && step.text, 240), done: !!(step && step.done) })).filter(step => step.text),
        sourceSuccessCriteria: cleanText(source.sourceSuccessCriteria, 240),
        sourceEvidence: cleanText(source.sourceEvidence, 2000),
        sourceDueDate: cleanText(source.sourceDueDate, 40),
        sourceObjectiveId: cleanText(source.sourceObjectiveId, 100),
        sourceAgent: cleanText(source.sourceAgent, 120),
        sourceUpdatedAt: cleanText(source.sourceUpdatedAt, 40)
      };
      const fields = ["sourceStatus", "priority", "sourceSteps", "sourceSuccessCriteria", "sourceEvidence", "sourceDueDate", "sourceObjectiveId", "sourceAgent", "sourceUpdatedAt"];
      const changedFields = fields.filter(key => JSON.stringify(task[key] === undefined ? (key === "sourceSteps" ? [] : "") : task[key]) !== JSON.stringify(current[key]));
      return { found: true, changedFields, task };
    }

    function add(input) {
      if (!input || typeof input !== "object" || Array.isArray(input)) throw new Error("input_invalid");
      if (input.scope !== undefined && !["internal", "external"].includes(input.scope)) throw new Error("scope_invalid");
      if (input.title !== undefined && typeof input.title !== "string") throw new Error("title_invalid");
      if (input.sourceTaskId !== undefined && input.sourceTaskId !== null &&
          (typeof input.sourceTaskId !== "string" || !input.sourceTaskId.trim() || input.sourceTaskId.length > 100)) {
        throw new Error("source_task_id_invalid");
      }
      const title = cleanText(input.title, 120);
      if (!title) throw new Error("title_required");
      const data = read();
      if (input.sourceTaskId && data.tasks.some(task => task.sourceTaskId === input.sourceTaskId)) {
        throw new Error("source_task_already_queued");
      }
      if (data.tasks.length >= MAX_TASKS) throw new Error("queue_limit_reached");
      const scope = input && input.scope === "external" ? "external" : "internal";
      const now = new Date().toISOString();
      const id = "task_" + now.replace(/\D/g, "") + "_" + Math.random().toString(36).slice(2, 8);
      const task = {
        id,
        title,
        description: cleanText(input && input.description, 1000),
        department: cleanText(input.department, 80),
        sourceTaskId: input.sourceTaskId || null,
        sourceStatus: cleanText(input.sourceStatus, 40),
        priority: cleanText(input.priority, 20),
        sourceSteps: Array.isArray(input.sourceSteps) ? input.sourceSteps.slice(0, 30).map(step => ({ text: cleanText(step && step.text, 240), done: !!(step && step.done) })).filter(step => step.text) : [],
        sourceSuccessCriteria: cleanText(input.sourceSuccessCriteria, 240),
        sourceEvidence: cleanText(input.sourceEvidence, 2000),
        sourceDueDate: cleanText(input.sourceDueDate, 40),
        sourceObjectiveId: cleanText(input.sourceObjectiveId, 100),
        sourceAgent: cleanText(input.sourceAgent, 120),
        sourceUpdatedAt: cleanText(input.sourceUpdatedAt, 40),
        scope,
        requiresApproval: scope === "external",
        approval: scope === "external" ? "pending" : "not_required",
        status: "queued",
        createdAt: now,
        updatedAt: now,
        history: [{ at: now, event: "created" }]
      };
      data.tasks.push(task);
      write(data);
      return task;
    }

    function updateStatus(id, nextStatus) {
      if (!STATUSES.includes(nextStatus)) throw new Error("status_invalid");
      const data = read();
      const task = data.tasks.find(item => item.id === id);
      if (!task) throw new Error("task_not_found");
      if (!ALLOWED[task.status].includes(nextStatus)) throw new Error("transition_not_allowed");
      if (nextStatus === "in_progress" && task.requiresApproval && task.approval !== "approved") {
        throw new Error("owner_approval_required");
      }
      const now = new Date().toISOString();
      task.status = nextStatus;
      task.updatedAt = now;
      task.history.push({ at: now, event: "status:" + nextStatus });
      task.history = task.history.slice(-100);
      write(data);
      return task;
    }

    function setApproval(id, decision) {
      if (decision !== "approved" && decision !== "rejected") throw new Error("approval_invalid");
      const data = read();
      const task = data.tasks.find(item => item.id === id);
      if (!task) throw new Error("task_not_found");
      if (!task.requiresApproval || task.status !== "queued") throw new Error("approval_not_applicable");
      const now = new Date().toISOString();
      task.approval = decision;
      if (decision === "rejected") task.status = "cancelled";
      task.updatedAt = now;
      task.history.push({ at: now, event: "approval:" + decision });
      task.history = task.history.slice(-100);
      write(data);
      return task;
    }

    function claimNext() {
      const next = list().find(task => task.status === "queued" &&
        (!task.requiresApproval || task.approval === "approved"));
      return next ? updateStatus(next.id, "in_progress") : null;
    }

    // The UI task is the source of truth. Mirrors it into linked internal
    // records only; never creates records and never touches external ones.
    function syncFromSource(sources) {
      if (!Array.isArray(sources)) throw new Error("source_list_invalid");
      const byId = new Map(sources.filter(s => s && s.sourceTaskId).map(s => [String(s.sourceTaskId), s]));
      const data = read();
      const now = new Date().toISOString();
      let updated = 0;
      for (const task of data.tasks) {
        const source = byId.get(task.sourceTaskId);
        if (!source || task.scope !== "internal" || task.status === "cancelled") continue;
        const next = {
          sourceStatus: cleanText(source.sourceStatus, 40),
          priority: cleanText(source.priority, 20),
          sourceSteps: (Array.isArray(source.sourceSteps) ? source.sourceSteps : []).slice(0, 30)
            .map(step => ({ text: cleanText(step && step.text, 240), done: !!(step && step.done) })).filter(step => step.text),
          sourceSuccessCriteria: cleanText(source.sourceSuccessCriteria, 240),
          sourceEvidence: cleanText(source.sourceEvidence, 2000),
          sourceDueDate: cleanText(source.sourceDueDate, 40),
          sourceObjectiveId: cleanText(source.sourceObjectiveId, 100),
          sourceAgent: cleanText(source.sourceAgent, 120),
          sourceUpdatedAt: cleanText(source.sourceUpdatedAt, 40)
        };
        let status = task.status;
        // A block set in the queue is kept unless the source task is finished.
        if (next.sourceStatus === "Completada") status = "completed";
        else if (next.sourceStatus !== task.sourceStatus || task.status === "completed") {
          if (next.sourceStatus === "En proceso" && task.status !== "blocked") status = "in_progress";
          else if (next.sourceStatus === "Pendiente" && task.status !== "blocked") status = "queued";
        }
        const changed = Object.keys(next).some(key => JSON.stringify(task[key]) !== JSON.stringify(next[key]));
        if (!changed && status === task.status) continue;
        Object.assign(task, next);
        if (status !== task.status) {
          task.status = status;
          task.history.push({ at: now, event: "source:" + status });
          task.history = task.history.slice(-100);
        }
        task.updatedAt = now;
        updated++;
      }
      if (updated) write(data);
      return { updated };
    }

    return { syncFromSource, add, list, findBySourceTaskId, compareSourceTask, updateStatus, setApproval, claimNext, storageKey: STORAGE_KEY };
  }

  const api = { createQueue, storageKey: STORAGE_KEY, maxTasks: MAX_TASKS };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (root) root.REGI_TASK_QUEUE = api;
})(typeof window !== "undefined" ? window : globalThis);
