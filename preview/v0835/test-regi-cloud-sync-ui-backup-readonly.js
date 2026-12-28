const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

const uiPath = path.join(__dirname, "regi-cloud-sync-ui.js");
const source = fs.readFileSync(uiPath, "utf8");

test("verifying a selected backup is read-only and never invokes restore", () => {
  const marker = 'inspectBackupButton.addEventListener("click", async function () {';
  const start = source.indexOf(marker);
  assert.notEqual(start, -1, "backup verification handler must exist");

  const close = source.indexOf("\n    });", start);
  assert.notEqual(close, -1, "backup verification handler must be closed");
  const handler = source.slice(start, close);

  assert.match(handler, /await file\.text\(\)/);
  assert.match(handler, /REGI_CLOUD_SYNC_SNAPSHOT\.validateSnapshot\(parsed\.snapshot\)/);
  assert.match(handler, /Copia verificada en modo de solo lectura/);
  assert.doesNotMatch(handler, /restoreSnapshot\s*\(/);
  assert.doesNotMatch(handler, /\.setItem\s*\(|\.removeItem\s*\(/);
  assert.doesNotMatch(handler, /\bfetch\s*\(/);
  assert.doesNotMatch(handler, /uploadSnapshot|workflow\.upload|client\.upload/i);
});


test("restore UI is separate from read-only verification and requires explicit confirmation", () => {
  assert.match(source, /regiCloudSyncRestoreBackup/);
  assert.match(source, /restoreBackupButton\.addEventListener\("click"/);
  assert.match(source, /snapshotApi\.restoreSnapshot\(/);
  assert.match(source, /root\.confirm\(message\)/);
  assert.match(source, /ATENCIÓN: vas a RESTAURAR/);
  assert.match(source, /La nube no se ha modificado/);
  assert.match(source, /restore_rollback_failed/);
  assert.match(source, /restore_apply_failed_rolled_back/);
});


test("restore rejects oversized files before parsing JSON", () => {
  const marker = 'restoreBackupButton.addEventListener("click", async function () {';
  const start = source.indexOf(marker);
  assert.notEqual(start, -1, "restore handler must exist");
  const close = source.indexOf("\n    });", start);
  assert.notEqual(close, -1, "restore handler must be closed");
  const handler = source.slice(start, close);
  const sizeGuard = handler.indexOf("file.size > 5 * 1024 * 1024");
  const parse = handler.indexOf("JSON.parse(await file.text())");
  assert.ok(sizeGuard >= 0 && parse > sizeGuard,
    "5 MB size guard must run before reading and parsing the file");
});

test("restore validates the allowlist and snapshot before asking for confirmation", () => {
  const marker = 'restoreBackupButton.addEventListener("click", async function () {';
  const start = source.indexOf(marker);
  const close = source.indexOf("\n    });", start);
  const handler = source.slice(start, close);
  const allowlist = handler.indexOf("Object.prototype.hasOwnProperty.call(allowed, name)");
  const validation = handler.indexOf("snapshotApi.validateSnapshot(parsed.snapshot)");
  const confirmation = handler.indexOf("root.confirm(message)");
  const apply = handler.indexOf("snapshotApi.restoreSnapshot(");
  assert.ok(allowlist >= 0 && validation > allowlist,
    "category allowlist and snapshot validation must run before confirmation");
  assert.ok(confirmation > validation && apply > confirmation,
    "owner confirmation must occur after validation and before any restore write");
});

test("restore handler is local-only and cancellation returns before applying data", () => {
  const marker = 'restoreBackupButton.addEventListener("click", async function () {';
  const start = source.indexOf(marker);
  const close = source.indexOf("\n    });", start);
  const handler = source.slice(start, close);
  assert.doesNotMatch(handler, /\\bfetch\\s*\\(/);
  assert.doesNotMatch(handler, /workflow\\.upload|client\\.push|uploadSnapshot/i);
  const cancellation = handler.indexOf("if (typeof root.confirm");
  const cancelReturn = handler.indexOf("return;", cancellation);
  const apply = handler.indexOf("snapshotApi.restoreSnapshot(");
  assert.ok(cancellation >= 0 && cancelReturn > cancellation && apply > cancelReturn,
    "declining confirmation must return before restoreSnapshot is called");
});
