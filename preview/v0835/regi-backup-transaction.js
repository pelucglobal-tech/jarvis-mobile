(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.REGI_BACKUP_TRANSACTION = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  const FORBIDDEN_KEY = /token|secret|password|credential|api.?key|authorization|device.?profile/i;

  const NESTED_CREDENTIAL_KEY = /token|secret|password|credential|api.?key|authorization|contras[eñ]na|contraseña|clave.?privada|private.?key|device.?profile/i;
  const SAFE_COUNTERS = new Set(["tokensUsed","tokenCount","inputTokens","outputTokens","totalTokens"]);

  function assertSafeNested(value, depth = 0) {
    if (depth > 64) throw new Error("La copia contiene una estructura demasiado profunda.");
    if (!value || typeof value !== "object") return;
    if (Array.isArray(value)) {
      for (const item of value) assertSafeNested(item, depth + 1);
      return;
    }
    for (const [key, child] of Object.entries(value)) {
      if (["__proto__","prototype","constructor"].includes(key)) throw new Error("La copia contiene un campo no permitido.");
      const counter = SAFE_COUNTERS.has(key) && typeof child === "number" && Number.isFinite(child) && child >= 0;
      if (NESTED_CREDENTIAL_KEY.test(key) && !counter) throw new Error("La copia contiene campos sensibles anidados. No se transferirán credenciales.");
      assertSafeNested(child, depth + 1);
    }
  }

  function validateBackupPayload(payload, allowedDataKeys, allowedSettingKeys) {
    if (!payload || !Number.isInteger(payload.schemaVersion) || payload.schemaVersion < 1 || payload.schemaVersion > 7) {
      throw new Error("Versión de esquema de copia no válida o no compatible.");
    }
    for (const key of allowedDataKeys) {
      if (Object.prototype.hasOwnProperty.call(payload.data || {}, key)) assertSafeNested(payload.data[key]);
    }
    for (const key of allowedSettingKeys) {
      if (Object.prototype.hasOwnProperty.call(payload.settings || {}, key)) assertSafeNested(payload.settings[key]);
    }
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
      seen.add(entry.key);
    }
    const previous = entries.map(({ key }) => ({ key, value: storage.getItem(key) }));
    try {
      for (const entry of entries) storage.setItem(entry.key, entry.value);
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
  return Object.freeze({ applyBackupTransaction, validateBackupPayload });
});
