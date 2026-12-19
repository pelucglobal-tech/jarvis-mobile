(function (root, factory) {
  "use strict";
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.REGI_JOB_ENGINE = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  const KEY = "regi_durable_jobs_v1", VERSION = 1, MAX_JOBS = 100, MAX_STEPS = 50;
  const JOB_STATES = ["queued", "running", "paused", "blocked", "completed", "failed", "cancelled"];
  const STEP_STATES = ["pending", "running", "completed", "failed"];
  const now = () => new Date().toISOString();
  const clean = (v, max) => String(v == null ? "" : v).trim().slice(0, max);
  const clone = value => JSON.parse(JSON.stringify(value));

  function createJobEngine(storage) {
    const store = storage || (typeof globalThis !== "undefined" ? globalThis.localStorage : null);
    if (!store) throw new Error("storage_unavailable");
    function read() {
      let raw;
      try { raw = store.getItem(KEY); } catch (_) { throw new Error("job_storage_unavailable"); }
      if (!raw) return { version: VERSION, jobs: [] };
      let data;
      try { data = JSON.parse(raw); } catch (_) { throw new Error("job_data_invalid"); }
      if (!data || data.version !== VERSION || !Array.isArray(data.jobs) || data.jobs.length > MAX_JOBS) throw new Error("job_data_invalid");
      const ids = new Set();
      for (const job of data.jobs) {
        if (!job || typeof job.id !== "string" || !job.id || ids.has(job.id) ||
            typeof job.title !== "string" || !job.title.trim() || job.title.length > 140 ||
            !["internal", "external"].includes(job.scope) || !JOB_STATES.includes(job.status) ||
            typeof job.requiresApproval !== "boolean" || job.requiresApproval !== (job.scope === "external") ||
            !["not_required", "pending", "approved", "rejected"].includes(job.approval) ||
            !Array.isArray(job.steps) || job.steps.length < 1 || job.steps.length > MAX_STEPS ||
            !Array.isArray(job.history) || job.history.length > 200) throw new Error("job_data_invalid");
        ids.add(job.id);
        if (job.scope === "internal" && job.approval !== "not_required") throw new Error("job_data_invalid");
        if (job.scope === "external" && !["pending", "approved", "rejected"].includes(job.approval)) throw new Error("job_data_invalid");
        const stepIds = new Set();
        for (const step of job.steps) {
          if (!step || typeof step.id !== "string" || !step.id || stepIds.has(step.id) ||
              typeof step.title !== "string" || !step.title.trim() || !STEP_STATES.includes(step.status) ||
              !Number.isInteger(step.attempts) || step.attempts < 0 || !Number.isInteger(step.maxAttempts) ||
              step.maxAttempts < 1 || step.maxAttempts > 5 || step.attempts > step.maxAttempts) throw new Error("job_data_invalid");
          stepIds.add(step.id);
        }
        const activeSteps = job.steps.filter(step => step.status === "running").length;
        const failedSteps = job.steps.filter(step => step.status === "failed").length;
        const allStepsCompleted = job.steps.every(step => step.status === "completed");
        if (activeSteps > 1 || (activeSteps > 0 && job.status !== "running") ||
            (job.status === "blocked" && failedSteps === 0) ||
            (job.status === "failed" && failedSteps === 0) ||
            (job.status === "completed" && !allStepsCompleted) ||
            (job.status === "cancelled" && activeSteps > 0) ||
            (job.scope === "external" && !["queued", "cancelled"].includes(job.status))) throw new Error("job_data_invalid");
      }
      return data;
    }
    function write(data) {
      if (data.jobs.length > MAX_JOBS) throw new Error("job_limit_reached");
      try { store.setItem(KEY, JSON.stringify(data)); }
      catch (error) {
        if (error && (error.name === "QuotaExceededError" || error.code === 22)) throw new Error("job_storage_full");
        throw new Error("job_storage_unavailable");
      }
    }
    function record(job, event, details) {
      job.updatedAt = now();
      job.history.push({ at: job.updatedAt, event, details: clean(details, 240) });
      job.history = job.history.slice(-200);
    }
    function exportSnapshot() {
      const jobs = clone(read().jobs);
      return {
        application: "REGI",
        format: "regi-job-backup",
        version: VERSION,
        exportedAt: now(),
        summary: summary(),
        jobs
      };
    }
    function summary() {
      const jobs = read().jobs;
      const byStatus = Object.fromEntries(JOB_STATES.map(status => [status, jobs.filter(job => job.status === status).length]));
      const steps = jobs.flatMap(job => job.steps);
      const pendingExternalApprovals = jobs.filter(job => job.scope === "external" && job.approval === "pending").length;
      const blockedJobs = byStatus.blocked;
      return {
        totalJobs: jobs.length,
        byStatus,
        totalSteps: steps.length,
        pendingSteps: steps.filter(step => step.status === "pending").length,
        runningSteps: steps.filter(step => step.status === "running").length,
        failedSteps: steps.filter(step => step.status === "failed").length,
        completedSteps: steps.filter(step => step.status === "completed").length,
        pendingExternalApprovals,
        requiresOwnerReview: blockedJobs + pendingExternalApprovals,
        executionAllowed: false
      };
    }
    function list() { return clone(read().jobs).sort((a, b) => a.createdAt.localeCompare(b.createdAt)); }
    function get(id) { const job = read().jobs.find(x => x.id === id); return job ? clone(job) : null; }
    function create(input) {
      if (!input || typeof input !== "object" || Array.isArray(input)) throw new Error("job_input_invalid");
      const title = clean(input.title, 140);
      if (!title) throw new Error("job_title_required");
      const scope = input.scope === "external" ? "external" : "internal";
      if (input.scope !== undefined && !["internal", "external"].includes(input.scope)) throw new Error("job_scope_invalid");
      if (!Array.isArray(input.steps) || !input.steps.length || input.steps.length > MAX_STEPS) throw new Error("job_steps_invalid");
      const steps = input.steps.map((s, i) => {
        if (!s || typeof s !== "object" || Array.isArray(s)) throw new Error("step_input_invalid");
        const stepTitle = clean(s.title, 180);
        if (!stepTitle) throw new Error("step_title_required");
        if (s.id !== undefined && (typeof s.id !== "string" || !s.id.trim() || s.id.trim().length > 60)) throw new Error("step_id_invalid");
        const id = s.id === undefined ? ("step_" + (i + 1)) : clean(s.id, 60);
        if (!id) throw new Error("step_id_invalid");
        return { id, title: stepTitle, status: "pending", attempts: 0,
          maxAttempts: Number.isInteger(s.maxAttempts) ? Math.max(1, Math.min(5, s.maxAttempts)) : 2,
          output: "", evidence: "", lastError: "" };
      });
      if (new Set(steps.map(s => s.id)).size !== steps.length) throw new Error("step_id_duplicate");
      const data = read();
      if (data.jobs.length >= MAX_JOBS) throw new Error("job_limit_reached");
      const stamp = now();
      if (input.id !== undefined && (typeof input.id !== "string" || !input.id.trim() || input.id.trim().length > 100)) throw new Error("job_id_invalid");
      const jobId = input.id === undefined ? ("job_" + stamp.replace(/\D/g, "") + "_" + Math.random().toString(36).slice(2, 7)) : clean(input.id, 100);
      const job = { id: jobId,
        title, description: clean(input.description, 1000), scope, requiresApproval: scope === "external",
        approval: scope === "external" ? "pending" : "not_required", status: "queued", steps,
        createdAt: stamp, updatedAt: stamp, history: [{ at: stamp, event: "created", details: "" }] };
      if (data.jobs.some(x => x.id === job.id)) throw new Error("job_id_duplicate");
      data.jobs.push(job); write(data); return clone(job);
    }
    function mutate(id, fn) {
      const data = read(), job = data.jobs.find(x => x.id === id);
      if (!job) throw new Error("job_not_found");
      fn(job); write(data); return clone(job);
    }
    function approve(id, decision) {
      if (!["approved", "rejected"].includes(decision)) throw new Error("approval_invalid");
      return mutate(id, job => {
        if (!job.requiresApproval || job.approval !== "pending" || job.status !== "queued") throw new Error("approval_not_available");
        job.approval = decision;
        if (decision === "rejected") job.status = "cancelled";
        record(job, "owner_approval_" + decision);
      });
    }
    function start(id) {
      return mutate(id, job => {
        if (job.scope !== "internal") throw new Error("external_execution_disabled");
        if (job.status !== "queued" && job.status !== "paused") throw new Error("job_cannot_start");
        if (job.requiresApproval && job.approval !== "approved") throw new Error("owner_approval_required");
        if (job.steps.some(s => s.status === "failed")) throw new Error("failed_step_requires_retry");
        job.status = "running"; record(job, "started");
      });
    }
    function claimNextStep(id) {
      let claimed = null, blockedByAttemptLimit = false;
      mutate(id, job => {
        if (job.status !== "running") throw new Error("job_not_running");
        if (job.steps.some(s => s.status === "running")) throw new Error("step_already_in_progress");
        const step = job.steps.find(s => s.status === "pending");
        if (!step) throw new Error("no_pending_steps");
        if (step.attempts >= step.maxAttempts) {
          step.status = "failed";
          step.lastError = "Límite de intentos alcanzado; requiere revisión y autorización del propietario.";
          job.status = "blocked";
          record(job, "step_attempt_limit_reached", step.id);
          record(job, "job_blocked", "No se permiten más intentos automáticos.");
          blockedByAttemptLimit = true;
          return;
        }
        step.status = "running"; step.attempts += 1; step.lastError = "";
        record(job, "step_claimed", step.id); claimed = clone(step);
      });
      if (blockedByAttemptLimit) throw new Error("step_attempt_limit_reached");
      return claimed;
    }
    function completeStep(id, stepId, result) {
      return mutate(id, job => {
        if (job.status !== "running") throw new Error("job_not_running");
        const step = job.steps.find(s => s.id === stepId);
        if (!step) throw new Error("step_not_found");
        if (step.status !== "running") throw new Error("step_not_running");
        step.status = "completed"; step.output = clean(result && result.output, 2000);
        step.evidence = clean(result && result.evidence, 1000); record(job, "step_completed", step.id);
        if (job.steps.every(s => s.status === "completed")) { job.status = "completed"; record(job, "job_completed"); }
      });
    }
    function failStep(id, stepId, reason) {
      return mutate(id, job => {
        if (job.status !== "running") throw new Error("job_not_running");
        const step = job.steps.find(s => s.id === stepId);
        if (!step) throw new Error("step_not_found");
        if (step.status !== "running") throw new Error("step_not_running");
        step.lastError = clean(reason || "Error sin detalle", 500);
        // Never retry automatically: every provider or runtime failure requires owner review.
        step.status = "failed";
        record(job, "step_failed", step.id + ": " + step.lastError);
        job.status = "blocked";
        record(job, "job_blocked", "Requiere revisión y autorización expresa del propietario");
      });
    }
    function retryStep(id, stepId, ownerConfirmed) {
      if (ownerConfirmed !== true) throw new Error("owner_confirmation_required");
      return mutate(id, job => {
        if (job.status !== "blocked") throw new Error("job_not_blocked");
        const step = job.steps.find(s => s.id === stepId);
        if (!step || step.status !== "failed") throw new Error("failed_step_not_found");
        if (step.maxAttempts >= 5) throw new Error("manual_retry_limit_reached");
        step.maxAttempts += 1; step.status = "pending"; step.lastError = ""; job.status = "paused";
        record(job, "owner_authorized_manual_retry", step.id);
      });
    }
    function pause(id, reason) {
      return mutate(id, job => {
        if (job.status !== "running") throw new Error("job_not_running");
        const active = job.steps.find(s => s.status === "running");
        if (active) active.status = "pending";
        job.status = "paused"; record(job, "paused", reason);
      });
    }
    function recoverInterrupted(id, ownerConfirmed) {
      if (ownerConfirmed !== true) throw new Error("owner_confirmation_required");
      return mutate(id, job => {
        if (job.status !== "running") throw new Error("job_not_running");
        const active = job.steps.find(s => s.status === "running");
        if (active) {
          active.status = "pending";
          record(job, "recovered_after_interruption", active.id);
        } else {
          record(job, "recovered_without_active_step", "Trabajo detenido antes de reclamar el siguiente paso.");
        }
        job.status = "paused";
      });
    }
    function cancel(id) {
      return mutate(id, job => {
        if (["completed", "cancelled"].includes(job.status)) throw new Error("job_terminal");
        const active = job.steps.find(s => s.status === "running");
        if (active) active.status = "pending";
        job.status = "cancelled"; record(job, "cancelled");
      });
    }
    return { create, list, get, summary, exportSnapshot, approve, start, claimNextStep, completeStep, failStep, retryStep, pause, recoverInterrupted, cancel,
      constants: { storageKey: KEY, maxJobs: MAX_JOBS, maxSteps: MAX_STEPS } };
  }
  return { createJobEngine };
});