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
    if (!snapshotBuilder || typeof snapshotBuilder.buildSnapshot !== "function"
        || typeof snapshotBuilder.validateSnapshot !== "function") {
      throw new Error("complete_snapshot_builder_required");
    }

    function buildValidatedSnapshot(storage, selectedCategories) {
      const snapshot = snapshotBuilder.buildSnapshot(storage, selectedCategories);
      snapshotBuilder.validateSnapshot(snapshot);
      return snapshot;
    }

    function mergeSnapshots(existingSnapshot, selectedSnapshot) {
      snapshotBuilder.validateSnapshot(existingSnapshot);
      snapshotBuilder.validateSnapshot(selectedSnapshot);
      // Snapshots are JSON data. Clone each category so the merged review
      // object cannot mutate either source snapshot through shared references.
      const mergedCategories = JSON.parse(JSON.stringify(existingSnapshot.categories));
      for (const [category, value] of Object.entries(selectedSnapshot.categories)) {
        mergedCategories[category] = JSON.parse(JSON.stringify(value));
      }
      const merged = {
        schemaVersion: 1,
        categories: mergedCategories
      };
      snapshotBuilder.validateSnapshot(merged);
      return merged;
    }

    return Object.freeze({
      prepareUpload(storage, selectedCategories) {
        return buildValidatedSnapshot(storage, selectedCategories);
      },
      mergeSnapshots,
      upload(storage, token, expectedRevision, selectedCategories) {
        if (!Number.isSafeInteger(expectedRevision) || expectedRevision < 0
            || expectedRevision === Number.MAX_SAFE_INTEGER) {
          return Promise.reject(new Error("invalid_expected_revision"));
        }
        const snapshot = buildValidatedSnapshot(storage, selectedCategories);
        return client.push(token, expectedRevision, snapshot).then(result => {
          if (!result || result.revision !== expectedRevision + 1
              || !Number.isSafeInteger(result.revision)) {
            throw new Error("invalid_upload_revision");
          }
          return result;
        });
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
