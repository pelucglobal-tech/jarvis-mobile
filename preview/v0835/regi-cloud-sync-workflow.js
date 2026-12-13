(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.REGI_CLOUD_SYNC_WORKFLOW = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";

  function createSyncWorkflow(dependencies) {
    const client = dependencies && dependencies.client;
    const snapshotBuilder = dependencies && dependencies.snapshotBuilder;
    if (!client || typeof client.pull !== "function" || typeof client.push !== "function") {
      throw new Error("sync_client_required");
    }
    if (!snapshotBuilder || typeof snapshotBuilder.buildSnapshot !== "function") {
      throw new Error("snapshot_builder_required");
    }

    return Object.freeze({
      prepareUpload(storage, selectedCategories) {
        return snapshotBuilder.buildSnapshot(storage, selectedCategories);
      },
      upload(storage, token, expectedRevision, selectedCategories) {
        const snapshot = snapshotBuilder.buildSnapshot(storage, selectedCategories);
        return client.push(token, expectedRevision, snapshot);
      },
      download(token) {
        // Returns cloud data only. Applying it to localStorage is deliberately
        // a separate owner-reviewed operation and is not performed here.
        return client.pull(token).then(result => {
          if (!result || !Number.isSafeInteger(result.revision) || result.revision < 0) {
            throw new Error("invalid_cloud_revision");
          }
          snapshotBuilder.validateSnapshot(result.data);
          return result;
        });
      }
    });
  }

  return Object.freeze({ createSyncWorkflow });
});
