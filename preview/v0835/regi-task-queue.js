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
      const raw = store.getItem(STORAGE_KEY);
      if (!raw) return { version: 1, tasks: [] };
      const data = JSON.parse(raw);
      if (!data || data.version !== 1 || !Array.isArray(data.tasks) || data.tasks.length > MAX_TASKS) {
        throw new Error("queue_data_invalid");
      }
      const valid = data.tasks.every(task =>
        task && typeof task.id === "string" && typeof task.title === "string" &&
        STATUSES.includes(task.status) && typeof task.createdAt === "string" &&
        typeof task.updatedAt === "string" && Array.isArray(task.history) &&
        typeof task.requiresApproval === "boolean" &&
        (task.approval === "pending" || task.approval === "approved" ||
         task.approval === "rejected" || task.approval === "not_required")
      );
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

    function add(input) {
      const title = cleanText(input && input.title, 120);
      if (!title) throw new Error("title_required");
      const data = read();
      if (data.tasks.length >= MAX_TASKS) throw new Error("queue_limit_reached");
      const scope = input && input.scope === "external" ? "external" : "internal";
      const now = new Date().toISOString();
      const id = "task_" + now.replace(/\D/g, "") + "_" + Math.random().toString(36).slice(2, 8);
      const task = {
        id,
        title,
        description: cleanText(input && input.description, 1000),
        department: cleanText(input && input.department, 80),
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
      write(data);
      return task;
    }

    function claimNext() {
      const next = list().find(task => task.status === "queued" &&
        (!task.requiresApproval || task.approval === "approved"));
      return next ? updateStatus(next.id, "in_progress") : null;
    }

    return { add, list, updateStatus, setApproval, claimNext, storageKey: STORAGE_KEY };
  }

  const api = { createQueue, storageKey: STORAGE_KEY, maxTasks: MAX_TASKS };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  if (root) root.REGI_TASK_QUEUE = api;
})(typeof window !== "undefined" ? window : globalThis);
