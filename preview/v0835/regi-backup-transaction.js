(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.REGI_BACKUP_TRANSACTION = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  const FORBIDDEN_KEY = /token|secret|password|credential|api.?key|authorization|device.?profile/i;

  function applyBackupTransaction(storage, entries, allowedKeys) {
    if (!storage || typeof storage.getItem !== "function"
        || typeof storage.setItem !== "function" || typeof storage.removeItem !== "function") {
      throw new Error("backup_storage_unavailable");
    }
    if (!Array.isArray(entries) || entries.length === 0 || !Array.isArray(allowedKeys)) {
      throw new Error("backup_entries_and_allowlist_required");
    }
    const allow = new Set(allowedKeys);
    const seen = new Set();
    for (const entry of entries) {
      if (!entry || typeof entry.key !== "string" || !allow.has(entry.key)
          || FORBIDDEN_KEY.test(entry.key)) throw new Error("backup_key_not_allowed");
      if (seen.has(entry.key)) throw new Error("backup_duplicate_key");
      if (typeof entry.value !== "string") throw new Error("backup_value_must_be_serialized");
      seen.add(entry.key);
    }
    const previous = entries.map(({ key }) => ({ key, value: storage.getItem(key) }));
    try {
      for (const entry of entries) storage.setItem(entry.key, entry.value);
      // Verify inside the transaction so a silent write failure also triggers rollback.
      for (const entry of entries) {
        if (storage.getItem(entry.key) !== entry.value) throw new Error("backup_write_verification_failed");
      }
    } catch (writeError) {
      let rollbackFailed = false;
      for (const item of [...previous].reverse()) {
        try {
          if (item.value === null || item.value === undefined) storage.removeItem(item.key);
          else storage.setItem(item.key, item.value);
        } catch { rollbackFailed = true; }
      }
      for (const item of previous) {
        try {
          if (storage.getItem(item.key) !== item.value) rollbackFailed = true;
        } catch { rollbackFailed = true; }
      }
      if (rollbackFailed) throw new Error("backup_rollback_unverified");
      const error = new Error("backup_apply_failed_rolled_back");
      error.cause = writeError;
      throw error;
    }
    return { restoredKeys: entries.map(({ key }) => key), rollbackVerified: false };
  }
  return Object.freeze({ applyBackupTransaction });
});
