(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.REGI_BACKUP_TRANSACTION = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  const FORBIDDEN_KEY = /token|secret|password|credential|api.?key|authorization|device.?profile/i;

  function hasSensitiveField(value, depth = 0) {
    if (depth > 12) return true;
    if (Array.isArray(value)) return value.some(item => hasSensitiveField(item, depth + 1));
    if (!value || typeof value !== "object") return false;
    return Object.entries(value).some(([key, child]) =>
      (FORBIDDEN_KEY.test(key) && !(key === "tokensUsed" && typeof child === "number")) || hasSensitiveField(child, depth + 1)
    );
  }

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
      try {
        const parsed = JSON.parse(entry.value);
        if (hasSensitiveField(parsed)) throw new Error("backup_sensitive_fields_blocked");
      } catch (error) {
        if (error && error.message === "backup_sensitive_fields_blocked") throw error;
        // Plain string settings are allowed; malformed JSON remains a string.
      }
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
    return { restoredKeys: entries.map(({ key }) => key), rollbackAttempted: false, rollbackVerified: null };
  }
  function restoreLegacyBackup(storage, backup, categoryKeys, settingKeys) {
    if (!backup || typeof backup !== "object" || Array.isArray(backup)
        || !backup.data || typeof backup.data !== "object" || Array.isArray(backup.data)) {
      throw new Error("backup_format_invalid");
    }
    if (backup.app && !["REGI MOBILE", "JARVIS MOBILE"].includes(backup.app)) {
      throw new Error("backup_app_mismatch");
    }
    if (!Number.isInteger(backup.schemaVersion) || backup.schemaVersion < 1) {
      throw new Error("backup_schema_version_invalid");
    }
    if (backup.schemaVersion > 7) throw new Error("backup_version_too_new");
    if (!categoryKeys || typeof categoryKeys !== "object" || Array.isArray(categoryKeys)
        || !Array.isArray(settingKeys)) throw new Error("backup_allowlist_invalid");
    const categoryEntries = Object.entries(categoryKeys);
    const allowedKeys = [...categoryEntries.map(([, key]) => key), ...settingKeys];
    if (allowedKeys.some(key => typeof key !== "string" || !key)
        || new Set(allowedKeys).size !== allowedKeys.length) throw new Error("backup_allowlist_invalid");
    const entries = [];
    for (const [category, key] of categoryEntries) {
      if (Object.prototype.hasOwnProperty.call(backup.data, key)) {
        if (!Array.isArray(backup.data[key])) throw new Error("backup_category_invalid:" + category);
        entries.push({ key, value: JSON.stringify(backup.data[key]) });
      }
    }
    const settings = backup.settings && typeof backup.settings === "object" && !Array.isArray(backup.settings)
      ? backup.settings : {};
    for (const key of settingKeys) {
      if (Object.prototype.hasOwnProperty.call(settings, key)) {
        const value = typeof settings[key] === "string" ? settings[key] : JSON.stringify(settings[key]);
        if (typeof value !== "string") throw new Error("backup_setting_invalid:" + key);
        entries.push({ key, value });
      }
    }
    if (!entries.length) throw new Error("backup_no_compatible_data");
    return applyBackupTransaction(storage, entries, allowedKeys);
  }

  return Object.freeze({ applyBackupTransaction, restoreLegacyBackup });
});
