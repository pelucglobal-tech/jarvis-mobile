(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.REGI_CLOUD_SYNC = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  const DEFAULT_ENDPOINT = "https://regi-api.pelucglobal.workers.dev/api/sync/state";
  const MAX_BYTES = 200 * 1024;
  const sensitiveKey = /token|secret|password|credential|api.?key|authorization/i;
  const ALLOWED_CATEGORIES = new Set([
    "tasks", "departments", "agents", "agentProposals", "memory",
    "decisions", "ideas", "activity", "objectives", "knowledge",
    "subtaskReviews", "durableJobs", "productionGate", "productionPipeline"
  ]);

  function validateSnapshot(snapshot) {
    if (!snapshot || typeof snapshot !== "object" || Array.isArray(snapshot)
        || snapshot.schemaVersion !== 1 || !snapshot.categories
        || typeof snapshot.categories !== "object" || Array.isArray(snapshot.categories)) {
      throw new Error("invalid_sync_snapshot");
    }
    if (Object.keys(snapshot).some(key => key !== "schemaVersion" && key !== "categories")) {
      throw new Error("unknown_sync_snapshot_field");
    }
    for (const [category, categoryValue] of Object.entries(snapshot.categories)) {
      if (!ALLOWED_CATEGORIES.has(category)) throw new Error("unknown_sync_category:" + category);
      if (categoryValue === null || typeof categoryValue !== "object") {
        throw new Error("invalid_sync_category_value:" + category);
      }
    }
    if (hasSensitiveField(snapshot)) throw new Error("sensitive_fields_blocked");
    if (new TextEncoder().encode(JSON.stringify(snapshot)).length > MAX_BYTES) {
      throw new Error("sync_payload_too_large");
    }
    return snapshot;
  }

  function hasSensitiveField(value, depth) {
    depth = depth || 0;
    if (depth > 12) return true;
    if (Array.isArray(value)) return value.some(item => hasSensitiveField(item, depth + 1));
    if (!value || typeof value !== "object") return false;
    return Object.entries(value).some(([key, child]) =>
      sensitiveKey.test(key) || hasSensitiveField(child, depth + 1)
    );
  }

  function createCloudSyncClient(options) {
    options = options || {};
    const fetchImpl = options.fetch || (typeof fetch === "function" ? fetch.bind(globalThis) : null);
    const endpoint = options.endpoint || DEFAULT_ENDPOINT;
    const sessionEndpoint = options.sessionEndpoint || endpoint.replace("/api/sync/state", "/api/auth/session");
    const refreshEndpoint = options.refreshEndpoint || endpoint.replace("/api/sync/state", "/api/auth/refresh");
    if (!fetchImpl) throw new Error("fetch_unavailable");

    async function request(method, token, body) {
      if (typeof token !== "string" || token.length < 32) throw new Error("owner_token_required");
      const headers = { Authorization: "Bearer " + token, Accept: "application/json" };
      const init = { method, headers, cache: "no-store", credentials: "omit", redirect: "error" };
      if (body !== undefined) {
        headers["Content-Type"] = "application/json";
        init.body = JSON.stringify(body);
        if (new TextEncoder().encode(init.body).length > MAX_BYTES) throw new Error("sync_payload_too_large");
      }
      const response = await fetchImpl(endpoint, init);
      let result;
      try { result = await response.json(); } catch { throw new Error("invalid_sync_response"); }
      if (!response.ok || result?.ok !== true) {
        const error = new Error(result?.error || "sync_request_failed");
        error.status = response.status;
        throw error;
      }
      return result;
    }

    async function createSession(ownerToken) {
      if (typeof ownerToken !== "string" || ownerToken.length < 32) throw new Error("owner_token_required");
      const response = await fetchImpl(sessionEndpoint, {
        method: "POST",
        headers: { Authorization: "Bearer " + ownerToken, Accept: "application/json" },
        cache: "no-store",
        credentials: "omit",
        redirect: "error"
      });
      let result;
      try { result = await response.json(); } catch { throw new Error("invalid_session_response"); }
      if (!response.ok || result?.ok !== true || typeof result.accessToken !== "string"
          || result.accessToken.length < 32 || typeof result.refreshToken !== "string"
          || result.refreshToken.length < 32 || result.expiresIn !== 900
          || result.refreshExpiresIn !== 604800) {
        const error = new Error(result?.error || "session_request_failed");
        error.status = response.status;
        throw error;
      }
      return Object.freeze({
        accessToken: result.accessToken,
        refreshToken: result.refreshToken,
        expiresIn: result.expiresIn,
        refreshExpiresIn: result.refreshExpiresIn
      });
    }

    async function refreshSession(refreshToken) {
      if (typeof refreshToken !== "string" || refreshToken.length < 32) throw new Error("refresh_token_required");
      const response = await fetchImpl(refreshEndpoint, {
        method: "POST",
        headers: { Authorization: "Bearer " + refreshToken, Accept: "application/json" },
        cache: "no-store",
        credentials: "omit",
        redirect: "error"
      });
      let result;
      try { result = await response.json(); } catch { throw new Error("invalid_refresh_response"); }
      if (!response.ok || result?.ok !== true || typeof result.accessToken !== "string"
          || result.accessToken.length < 32 || typeof result.refreshToken !== "string"
          || result.refreshToken.length < 32 || result.expiresIn !== 900
          || result.refreshExpiresIn !== 604800) {
        const error = new Error(result?.error || "session_refresh_failed");
        error.status = response.status;
        throw error;
      }
      return Object.freeze({
        accessToken: result.accessToken,
        refreshToken: result.refreshToken,
        expiresIn: result.expiresIn,
        refreshExpiresIn: result.refreshExpiresIn
      });
    }

    return Object.freeze({
      createSession,
      refreshSession,
      pull(token) {
        return request("GET", token).then(result => {
          if (!Number.isSafeInteger(result.revision) || result.revision < 0) {
            throw new Error("invalid_sync_revision");
          }
          validateSnapshot(result.data);
          return { revision: result.revision, updatedAt: result.updatedAt, data: result.data };
        });
      },
      push(token, expectedRevision, data) {
        if (!Number.isSafeInteger(expectedRevision) || expectedRevision < 0 || expectedRevision === Number.MAX_SAFE_INTEGER) {
          return Promise.reject(new Error("invalid_expected_revision"));
        }
        if (!data || typeof data !== "object" || Array.isArray(data)) {
          return Promise.reject(new Error("invalid_sync_data"));
        }
        try { validateSnapshot(data); }
        catch (error) { return Promise.reject(error); }
        return request("PUT", token, { expectedRevision, data }).then(result => {
          if (!Number.isSafeInteger(result.revision) || result.revision !== expectedRevision + 1) {
            throw new Error("invalid_sync_revision");
          }
          return { revision: result.revision, updatedAt: result.updatedAt };
        });
      }
    });
  }

  return Object.freeze({ createCloudSyncClient, hasSensitiveField, validateSnapshot, ALLOWED_CATEGORIES, MAX_BYTES });
});
