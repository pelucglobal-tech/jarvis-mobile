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
