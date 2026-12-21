const test = require("node:test");
const assert = require("node:assert/strict");
const { createCloudSyncClient, hasSensitiveField, MAX_BYTES } = require("./regi-cloud-sync-client.js");
const token = "t".repeat(48);

function fakeFetch(handler) {
  const calls = [];
  const fetch = async (url, init) => {
    calls.push({ url, init });
    return handler(url, init);
  };
  return { fetch, calls };
}
function response(body, status = 200) {
  return { ok: status >= 200 && status < 300, status, async json() { return body; } };
}

test("pull reads owner-only snapshot without persisting token", async () => {
  const f = fakeFetch(async () => response({ ok: true, revision: 4, updatedAt: "now", data: { schemaVersion: 1, categories: { tasks: [] } } }));
  const client = createCloudSyncClient({ fetch: f.fetch });
  const result = await client.pull(token);
  assert.equal(result.revision, 4);
  assert.deepEqual(result.data, { schemaVersion: 1, categories: { tasks: [] } });
  assert.equal(f.calls[0].init.method, "GET");
  assert.equal(f.calls[0].init.headers.Authorization, "Bearer " + token);
  assert.equal(f.calls[0].init.credentials, "omit");
});

test("push sends expected revision and safe snapshot", async () => {
  const f = fakeFetch(async () => response({ ok: true, revision: 5, updatedAt: "now" }));
  const client = createCloudSyncClient({ fetch: f.fetch });
  const result = await client.push(token, 4, { schemaVersion: 1, categories: { tasks: [{ id: "T1" }] } });
  assert.equal(result.revision, 5);
  assert.equal(f.calls[0].init.method, "PUT");
  assert.deepEqual(JSON.parse(f.calls[0].init.body), { expectedRevision: 4, data: { schemaVersion: 1, categories: { tasks: [{ id: "T1" }] } } });
});

test("missing owner token is blocked before network", async () => {
  const f = fakeFetch(async () => response({ ok: true }));
  const client = createCloudSyncClient({ fetch: f.fetch });
  await assert.rejects(client.pull("short"), /owner_token_required/);
  assert.equal(f.calls.length, 0);
});

test("exhausted maximum revision is rejected before network", async () => {
  const f = fakeFetch(async () => response({ ok: true, revision: 0 }));
  const client = createCloudSyncClient({ fetch: f.fetch });
  await assert.rejects(
    client.push(token, Number.MAX_SAFE_INTEGER, { schemaVersion: 1, categories: { tasks: [] } }),
    /invalid_expected_revision/
  );
  assert.equal(f.calls.length, 0);
});

test("credential fields are rejected before network", async () => {
  const f = fakeFetch(async () => response({ ok: true }));
  const client = createCloudSyncClient({ fetch: f.fetch });
  await assert.rejects(client.push(token, 0, { schemaVersion: 1, categories: { tasks: [{ apiKey: "x" }] } }), /sensitive_fields_blocked/);
  assert.equal(f.calls.length, 0);
  assert.equal(hasSensitiveField({ nested: [{ password: "x" }] }), true);
});

test("invalid revision and non-object snapshots are rejected", async () => {
  const client = createCloudSyncClient({ fetch: fakeFetch(async () => response({ ok: true })).fetch });
  await assert.rejects(client.push(token, -1, {}), /invalid_expected_revision/);
  await assert.rejects(client.push(token, 0, []), /invalid_sync_data/);
});

test("oversized snapshot is rejected before network", async () => {
  const f = fakeFetch(async () => response({ ok: true }));
  const client = createCloudSyncClient({ fetch: f.fetch });
  await assert.rejects(client.push(token, 0, { schemaVersion: 1, categories: { tasks: ["x".repeat(MAX_BYTES)] } }), /sync_payload_too_large/);
  assert.equal(f.calls.length, 0);
});

test("revision conflict is surfaced to caller", async () => {
  const f = fakeFetch(async () => response({ ok: false, error: "sync_revision_conflict" }, 409));
  const client = createCloudSyncClient({ fetch: f.fetch });
  await assert.rejects(client.push(token, 2, { schemaVersion: 1, categories: { tasks: [] } }), error => error.message === "sync_revision_conflict" && error.status === 409);
});

test("malformed server response is rejected", async () => {
  const f = fakeFetch(async () => ({ ok: true, status: 200, async json() { throw new Error("bad json"); } }));
  const client = createCloudSyncClient({ fetch: f.fetch });
  await assert.rejects(client.pull(token), /invalid_sync_response/);
});

test("owner can exchange permanent token for a short-lived session without persistence", async () => {
  const f = fakeFetch(async (url, init) => {
    assert.equal(url, "https://regi-api.pelucglobal.workers.dev/api/auth/session");
    assert.equal(init.method, "POST");
    assert.equal(init.headers.Authorization, "Bearer " + token);
    assert.equal(init.credentials, "omit");
    return response({ ok: true, accessToken: "s".repeat(80), refreshToken: "r".repeat(80), expiresIn: 900, refreshExpiresIn: 604800 });
  });
  const client = createCloudSyncClient({ fetch: f.fetch });
  const session = await client.createSession(token);
  assert.equal(session.accessToken.length, 80);
  assert.equal(session.expiresIn, 900);
  assert.equal(session.refreshToken.length, 80);
  assert.equal(session.refreshExpiresIn, 604800);
  assert.equal(f.calls.length, 1);
});

test("refresh exchange rotates access and refresh tokens using the refresh endpoint", async () => {
  const f = fakeFetch(async (url, init) => {
    assert.equal(url, "https://regi-api.pelucglobal.workers.dev/api/auth/refresh");
    assert.equal(init.method, "POST");
    assert.equal(init.headers.Authorization, "Bearer " + "r".repeat(80));
    assert.equal(init.credentials, "omit");
    return response({ ok: true, accessToken: "a".repeat(80), refreshToken: "b".repeat(80), expiresIn: 900, refreshExpiresIn: 604800 });
  });
  const client = createCloudSyncClient({ fetch: f.fetch });
  const session = await client.refreshSession("r".repeat(80));
  assert.equal(session.accessToken, "a".repeat(80));
  assert.equal(session.refreshToken, "b".repeat(80));
  assert.equal(session.refreshExpiresIn, 604800);
  assert.equal(f.calls.length, 1);
});

test("session exchange rejects invalid token before network", async () => {
  const f = fakeFetch(async () => response({ ok: true }));
  const client = createCloudSyncClient({ fetch: f.fetch });
  await assert.rejects(client.createSession("short"), /owner_token_required/);
  assert.equal(f.calls.length, 0);
});

test("session exchange rejects malformed or long-lived session responses", async () => {
  const f = fakeFetch(async () => response({ ok: true, accessToken: "s".repeat(80), expiresIn: 3600 }));
  const client = createCloudSyncClient({ fetch: f.fetch });
  await assert.rejects(client.createSession(token), /session_request_failed/);
});

test("unversioned and unknown-category snapshots are rejected before network", async () => {
  const f = fakeFetch(async () => response({ ok: true, revision: 1 }));
  const client = createCloudSyncClient({ fetch: f.fetch });
  await assert.rejects(client.push(token, 0, { tasks: [] }), /invalid_sync_snapshot/);
  await assert.rejects(client.push(token, 0, { schemaVersion: 1, categories: { privateNotes: [] } }), /unknown_sync_category/);
  assert.equal(f.calls.length, 0);
});

test("pull rejects malformed versioned snapshot and invalid revision", async () => {
  const badSnapshot = createCloudSyncClient({ fetch: fakeFetch(async () =>
    response({ ok: true, revision: 1, data: { schemaVersion: 1, categories: { unknown: [] } } })).fetch });
  await assert.rejects(badSnapshot.pull(token), /unknown_sync_category/);
  const badRevision = createCloudSyncClient({ fetch: fakeFetch(async () =>
    response({ ok: true, revision: -1, data: { schemaVersion: 1, categories: {} } })).fetch });
  await assert.rejects(badRevision.pull(token), /invalid_sync_revision/);
});

test("push rejects a server revision that does not increment exactly once", async () => {
  const client = createCloudSyncClient({ fetch: fakeFetch(async () =>
    response({ ok: true, revision: 8 })).fetch });
  await assert.rejects(client.push(token, 4, { schemaVersion: 1, categories: { tasks: [] } }), /invalid_sync_revision/);
});


test("client rejects unexpected top-level snapshot fields before network", async () => {
  const f = fakeFetch(async () => response({ ok: true }));
  const client = createCloudSyncClient({ fetch: f.fetch });
  await assert.rejects(
    client.push(token, 0, { schemaVersion: 1, categories: { tasks: [] }, deviceProfile: { id: "device" } }),
    /unknown_sync_snapshot_field/
  );
  assert.equal(f.calls.length, 0);
});

test("client rejects primitive category values before network", async () => {
  const f = fakeFetch(async () => response({ ok: true, revision: 1 }));
  const client = createCloudSyncClient({ fetch: f.fetch });
  for (const invalidValue of [null, "unexpected", 42, true]) {
    await assert.rejects(
      client.push(token, 0, { schemaVersion: 1, categories: { tasks: invalidValue } }),
      /invalid_sync_category_value/
    );
  }
  assert.equal(f.calls.length, 0);
});

test("client rejects primitive category values returned by cloud", async () => {
  const client = createCloudSyncClient({ fetch: fakeFetch(async () =>
    response({ ok: true, revision: 1, data: { schemaVersion: 1, categories: { tasks: "unexpected" } } })).fetch });
  await assert.rejects(client.pull(token), /invalid_sync_category_value/);
});
