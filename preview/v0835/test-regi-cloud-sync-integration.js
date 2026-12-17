"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const client = require("./regi-cloud-sync-client.js");
const snapshot = require("./regi-cloud-sync-snapshot.js");

const html = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
const ui = fs.readFileSync(path.join(__dirname, "regi-cloud-sync-ui.js"), "utf8");

test("published REGI page loads cloud-sync dependencies in safe order", () => {
  const files = [
    "regi-cloud-sync-snapshot.js",
    "regi-cloud-sync-client.js",
    "regi-cloud-sync-workflow.js",
    "regi-cloud-sync-preview.js",
    "regi-cloud-sync-ui.js"
  ];
  const positions = files.map(file => html.indexOf('src="./' + file + '"'));
  assert.ok(positions.every(position => position >= 0), "all cloud-sync scripts must be included");
  assert.deepEqual([...positions].sort((a, b) => a - b), positions,
    "snapshot, client, workflow, preview and UI must load in dependency order");
});

test("cloud-memory panel exposes the required owner controls and accessible status", () => {
  for (const id of [
    "regiCloudSyncOwnerToken", "regiCloudSyncLogin", "regiCloudSyncLogout",
    "regiCloudSyncRefresh", "regiCloudSyncUpload", "regiCloudSyncLiveStatus",
    "regiCloudSyncRevision", "regiCloudSyncCloudData"
  ]) assert.match(html, new RegExp('id="' + id + '"'));
  assert.match(html, /id="regiCloudSyncOwnerToken" type="password"[^>]*autocomplete="off"/);
  assert.match(html, /id="regiCloudSyncLiveStatus"[^>]*aria-live="polite"/);
});

test("visible sync categories exactly match the client and snapshot allowlists", () => {
  const values = [...html.matchAll(/class="regi-sync-category" value="([^"]+)"/g)].map(match => match[1]);
  assert.equal(new Set(values).size, values.length, "visible category values must be unique");
  assert.deepEqual([...values].sort(), [...client.ALLOWED_CATEGORIES].sort());
  assert.deepEqual([...values].sort(), Object.keys(snapshot.CATEGORY_KEYS).sort());
  for (const forbidden of ["finance", "approvals", "deviceProfile", "ownerToken"]) {
    assert.equal(values.includes(forbidden), false, forbidden + " must never be selectable for sync");
  }
  assert.doesNotMatch(html, /class="regi-sync-category"[^>]*checked/);
});

test("UI requires explicit confirmation and never applies cloud downloads to local storage", () => {
  assert.match(ui, /root\.confirm\(confirmationMessage\)/);
  assert.match(html, /La descarga se muestra aquí para revisión y no se aplica automáticamente/);
  assert.match(ui, /no se ha aplicado, subido ni modificado ningún dato/i);
  assert.doesNotMatch(ui, /localStorage\.setItem\s*\(/);
});
