(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.REGI_CLOUD_SYNC_SNAPSHOT = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  // Deliberately excludes finance, approvals, device profile and owner token.
  // A caller must explicitly select every category to be included.
  const CATEGORY_KEYS = Object.freeze({
    tasks: "peluc_jarvis_tasks_v03",
    departments: "peluc_jarvis_departments_v05",
    agents: "peluc_jarvis_agents_v05",
    agentProposals: "regi_agent_proposals_v1",
    memory: "peluc_jarvis_memory_v06",
    decisions: "peluc_jarvis_decisions_v06",
    ideas: "peluc_jarvis_ideas_v07",
    activity: "peluc_jarvis_activity_v07",
    objectives: "peluc_jarvis_objectives_v01",
    knowledge: "regi_knowledge_v1",
    subtaskReviews: "regi_subtask_reviews_v1",
    durableJobs: "regi_durable_jobs_v1",
    productionGate: "regi_production_gate_v1",
    productionPipeline: "regi_production_pipeline_v1"
  });
  const MAX_BYTES = 200 * 1024;
  const SENSITIVE_KEY = /token|secret|password|credential|api.?key|authorization/i;

  function hasSensitiveField(value, depth) {
    depth = depth || 0;
    if (depth > 12) return true;
    if (Array.isArray(value)) return value.some(item => hasSensitiveField(item, depth + 1));
    if (!value || typeof value !== "object") return false;
    return Object.entries(value).some(([key, child]) =>
      SENSITIVE_KEY.test(key) || hasSensitiveField(child, depth + 1)
    );
  }

  function validateSnapshot(snapshot) {
    if (!snapshot || typeof snapshot !== "object" || Array.isArray(snapshot)
        || snapshot.schemaVersion !== 1 || !snapshot.categories
        || typeof snapshot.categories !== "object" || Array.isArray(snapshot.categories)) {
      throw new Error("invalid_cloud_snapshot");
    }
    if (Object.keys(snapshot).some(key => key !== "schemaVersion" && key !== "categories")) {
      throw new Error("unknown_cloud_snapshot_field");
    }
    const names = Object.keys(snapshot.categories);
    for (const name of names) {
      if (!Object.prototype.hasOwnProperty.call(CATEGORY_KEYS, name)) {
        throw new Error("unknown_cloud_category:" + name);
      }
      const value = snapshot.categories[name];
      if (value === null || (typeof value !== "object")) {
        throw new Error("invalid_cloud_category_value:" + name);
      }
    }
    if (hasSensitiveField(snapshot)) throw new Error("sensitive_fields_blocked");
    if (new TextEncoder().encode(JSON.stringify(snapshot)).length > MAX_BYTES) {
      throw new Error("sync_payload_too_large");
    }
    return snapshot;
  }

  function buildSnapshot(storage, selectedCategories) {
    if (!storage || typeof storage.getItem !== "function") throw new Error("storage_unavailable");
    if (!Array.isArray(selectedCategories) || selectedCategories.length === 0) {
      throw new Error("explicit_category_selection_required");
    }
    const unique = [...new Set(selectedCategories)];
    if (unique.length !== selectedCategories.length) throw new Error("duplicate_category");
    const categories = {};
    for (const category of unique) {
      const key = CATEGORY_KEYS[category];
      if (!key) throw new Error("category_not_syncable:" + category);
      const raw = storage.getItem(key);
      if (raw === null || raw === undefined || raw === "") continue;
      let value;
      try { value = JSON.parse(raw); } catch { throw new Error("invalid_local_json:" + category); }
      if (hasSensitiveField(value)) throw new Error("sensitive_fields_blocked:" + category);
      categories[category] = value;
    }
    const snapshot = { schemaVersion: 1, categories };
    const bytes = new TextEncoder().encode(JSON.stringify(snapshot)).length;
    if (bytes > MAX_BYTES) throw new Error("sync_payload_too_large");
    return snapshot;
  }

  function restoreSnapshot(storage, snapshot, selectedCategories, confirmation) {
    if (confirmation !== "RESTORE_REGI_BACKUP") throw new Error("owner_restore_confirmation_required");
    if (!storage || typeof storage.getItem !== "function"
        || typeof storage.setItem !== "function" || typeof storage.removeItem !== "function") {
      throw new Error("storage_restore_unavailable");
    }
    validateSnapshot(snapshot);
    if (!Array.isArray(selectedCategories) || selectedCategories.length === 0) {
      throw new Error("explicit_restore_category_selection_required");
    }
    const unique = [...new Set(selectedCategories)];
    if (unique.length !== selectedCategories.length) throw new Error("duplicate_restore_category");
    for (const category of unique) {
      if (!Object.prototype.hasOwnProperty.call(CATEGORY_KEYS, category)) {
        throw new Error("category_not_syncable:" + category);
      }
    }
    const snapshotNames = Object.keys(snapshot.categories).sort();
    if (snapshotNames.length === 0 || JSON.stringify(snapshotNames) !== JSON.stringify([...unique].sort())) {
      throw new Error("restore_category_selection_mismatch");
    }
    const previous = unique.map(category => ({
      key: CATEGORY_KEYS[category],
      value: storage.getItem(CATEGORY_KEYS[category])
    }));
    try {
      for (const category of unique) {
        const key = CATEGORY_KEYS[category];
        storage.setItem(key, JSON.stringify(snapshot.categories[category]));
      }
      // A storage implementation may silently reject or truncate a write.
      // Treat a read-back mismatch exactly like a thrown write failure.
      for (const category of unique) {
        const key = CATEGORY_KEYS[category];
        const expected = JSON.stringify(snapshot.categories[category]);
        if (storage.getItem(key) !== expected) throw new Error("restore_write_verification_failed");
      }
    } catch (applyError) {
      let rollbackFailed = false;
      for (const item of [...previous].reverse()) {
        try {
          if (item.value === null || item.value === undefined) storage.removeItem(item.key);
          else storage.setItem(item.key, item.value);
        } catch {
          rollbackFailed = true;
        }
      }
      // Verify the complete pre-restore state, not just that rollback calls returned.
      for (const item of previous) {
        try {
          if (storage.getItem(item.key) !== item.value) rollbackFailed = true;
        } catch {
          rollbackFailed = true;
        }
      }
      if (rollbackFailed) throw new Error("restore_rollback_unverified");
      const error = new Error("restore_apply_failed_rolled_back");
      error.cause = applyError;
      throw error;
    }
    return { restoredCategories: [...unique], rollbackApplied: false };
  }

  return Object.freeze({ CATEGORY_KEYS, MAX_BYTES, hasSensitiveField, buildSnapshot, validateSnapshot, restoreSnapshot });
});
