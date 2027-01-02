"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const client = require("./regi-cloud-sync-client.js");
const snapshot = require("./regi-cloud-sync-snapshot.js");

const html = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
const ui = fs.readFileSync(path.join(__dirname, "regi-cloud-sync-ui.js"), "utf8");
const voiceConversation = fs.readFileSync(path.join(__dirname, "regi-voice-conversation.js"), "utf8");
const serviceWorker = fs.readFileSync(path.join(__dirname, "sw.js"), "utf8");
const tower3d = fs.readFileSync(path.join(__dirname, "regi-tower-3d.js"), "utf8");
const orgCatalogScript = fs.readFileSync(path.join(__dirname, "regi-org-catalog.js"), "utf8");
const entryPage = fs.readFileSync(path.join(__dirname, "..", "..", "index.html"), "utf8");

test("public entry page identifies the candidate v0.8.100 app without stale labels", () => {
  assert.match(entryPage, /REGI MOBILE v0\.8\.100/);
  assert.doesNotMatch(entryPage, /v0\.8\.36/);
  assert.match(entryPage, /\.\/preview\/v0835\/index\.html/);
});

test("reviewed cloud knowledge is exposed to REGI's knowledge search without auto-applying it", () => {
  assert.match(ui, /function exposeCloudKnowledge/);
  assert.match(ui, /root\.REGI_CLOUD_KNOWLEDGE/);
  assert.match(html, /allKnowledge=\[\.\.\.knowledge,\.\.\.cloudKnowledge\]/);
  assert.match(html, /Evidencia pendiente de revisión/);
});

test("PWA checks for a newer service worker when REGI opens", () => {
  assert.match(html, /await registration\.update\(\)/);
  assert.match(html, /Keep the current active worker when offline/);
});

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

test("cloud save button reports missing modules instead of failing silently", () => {
  assert.match(ui, /No se ha activado el guardado: falta cargar/);
  assert.match(ui, /uploadButton\.disabled = true/);
  assert.match(ui, /setAttribute\("aria-disabled", "true"\)/);
});

test("cloud save button announces progress and always clears its busy state", () => {
  assert.match(ui, /Preparando el guardado de la selección/);
  assert.match(ui, /Consultando la última revisión de la nube/);
  assert.match(ui, /Subiendo la selección a la nube/);
  assert.match(ui, /removeAttribute\("aria-busy"\)/);
  assert.match(ui, /finally\s*\{[\s\S]*uploadButton\.disabled = false/);
});

test("cloud sync guidance accurately explains per-device sessions and seven-day refresh", () => {
  assert.match(html, /inicia sesión por separado en cada dispositivo/);
  assert.match(html, /token temporal rotatorio de hasta 7 días/);
  assert.match(html, /almacenamiento de sesión de esta pestaña/);
  assert.match(html, /uso real desde cada dispositivo pendiente de validación/);
  assert.doesNotMatch(html, /La sesión temporal permanece únicamente en memoria/);
});

test("owner sessions survive reload in tab storage and renew without the permanent key", () => {
  assert.match(ui, /SESSION_STORAGE_KEY/);
  assert.match(ui, /sessionStorage\.setItem/);
  assert.match(ui, /client\.refreshSession\(tokenBeingRotated\)/);
  assert.match(ui, /activeToken\(\)\.then\(\(\) => refresh\(\)\)/);
  assert.doesNotMatch(ui, /addEventListener\("pagehide"/);
  assert.doesNotMatch(ui, /localStorage\.setItem\s*\(\s*SESSION_STORAGE_KEY/);
});

test("published cloud page registers its own versioned service worker", () => {
  assert.match(html, /navigator\.serviceWorker\.register\('\.\/sw\.js'\)/);
  assert.match(html, /REGI MOBILE v0.8.100/);
});

test("organizational catalog validates the approved 61 new agent profiles", () => {
  assert.match(orgCatalogScript, /catalog\.agents\.length!==61/);
  assert.doesNotMatch(orgCatalogScript, /catalog\.agents\.length!==28/);
});

test("PWA precaches the internal agent panel and advances its owned cache version", () => {
  assert.match(html, /src="\.\/regi-agent-team-client\.js"/);
  assert.match(serviceWorker, /regi-mobile-v0\.8\.100/);
  assert.match(serviceWorker, /"\.\/regi-agent-team-client\.js"/);
  assert.match(html, /regi-department-command-center\.js/);
  assert.match(serviceWorker, /"\.\/regi-department-command-center\.js"/);
});

test("REGI constellation is read-only and wakes when Sede 3D opens", () => {
  // La constelación lee tareas reales y nunca las modifica.
  assert.match(tower3d, /REGI_HQ_DIRECTORY\.summarize/);
  assert.doesNotMatch(tower3d, /localStorage\.setItem/);
  assert.match(tower3d, /regi:sede-visible/);
  assert.match(html, /window\.dispatchEvent\(new Event\('regi:sede-visible'\)\)/);
  assert.match(html, /<section id="sede3d" class="view">[\s\S]*?class="regi-grand-atrium"/);
  assert.doesNotMatch(html.match(/<section id="inicio" class="view active">([\s\S]*?)<section id="sede3d"/)?.[1] || "", /regi-grand-atrium/);
});

test("PWA precaches every local script loaded by the app for offline operation", () => {
  const localScripts = [...html.matchAll(/<script[^>]+src="([^"]+)"/g)]
    .map(match => match[1])
    .filter(src => !/^https?:|^data:/i.test(src))
    .map(src => src.replace(/^\.\//, ""));
  const coreAssets = [...serviceWorker.matchAll(/"\.\/([^"]+)"/g)].map(match => match[1]);
  const missing = localScripts.filter(src => !coreAssets.includes(src));
  assert.deepEqual(missing, [], "every first-party app script must be included in the offline precache");
  assert.match(serviceWorker, /const CACHE_NAME = "regi-mobile-v0\.8\.100"/);
});

test("service worker removes only caches owned by REGI", () => {
  assert.ok(serviceWorker.includes('const CACHE_PREFIX = "regi-mobile-"'));
  assert.ok(serviceWorker.includes("key.startsWith(CACHE_PREFIX) && key !== CACHE_NAME"));
  assert.equal(serviceWorker.includes("key !== CACHE_NAME).map"), false,
    "cache cleanup must not delete every cache outside REGI's namespace");
});

test("local backup import is validated in read-only mode and never applied", () => {
  assert.match(ui, /regiCloudSyncBackupFile/);
  assert.match(ui, /regiCloudSyncInspectBackup/);
  assert.match(ui, /parsed\.format !== "regi-local-backup"/);
  assert.match(ui, /validateSnapshot\(parsed\.snapshot\)/);
  assert.match(ui, /file\.size > 5 \* 1024 \* 1024/);
  assert.match(ui, /No se ha restaurado, subido ni modificado ningún dato/);
  assert.doesNotMatch(ui, /localStorage\.setItem\([^\n]*parsed\.snapshot/);
});

test("owner can download a selected local backup without cloud writes or automatic restore", () => {
  assert.match(ui, /regiCloudSyncBackup/);
  assert.match(ui, /Descargar copia local seleccionada/);
  assert.match(ui, /preparePreview\(\s*localStorage, selected, root\.REGI_CLOUD_SYNC_SNAPSHOT/);
  assert.match(ui, /new Blob\(\[JSON\.stringify\(backup, null, 2\)\]/);
  assert.match(ui, /No se ha enviado nada a la nube ni se ha modificado el dispositivo/);
  assert.match(ui, /Copia local para revisión\. No restaura ni modifica datos automáticamente/);
});

test("revision conflicts tell the owner to refresh and compare without automatic retry", () => {
  assert.match(ui, /error && error\.status === 409/);
  assert.match(ui, /Conflicto de revisión/);
  assert.match(ui, /No se ha repetido la subida/);
  assert.match(ui, /Actualizar nube/);
  assert.match(ui, /compara de nuevo las categorías/);
});

test("approved-learning sync explains revision conflicts without retrying", () => {
  assert.match(voiceConversation, /error && error\.status === 409/);
  assert.match(voiceConversation, /Conflicto de revisión/);
  assert.match(voiceConversation, /No se ha repetido la subida/);
  assert.match(voiceConversation, /Actualiza la nube, compara los datos/);
});

test("cloud-synced knowledge stays pending review unless explicitly owner-approved", () => {
  assert.match(ui, /reviewStatus: explicitlyApproved \? "approved" : "pending_review"/);
  assert.match(ui, /reviewRequired: !explicitlyApproved/);
  assert.match(ui, /autoApplied: false/);
  assert.match(ui, /item\.reviewStatus === "approved"/);
  assert.match(ui, /item\.reviewRequired === false/);
  assert.match(ui, /item\.autoApplied !== true/);
});


test("cloud upload warns that selected categories are replaced as complete snapshots", () => {
  assert.match(ui, /cada categoría seleccionada se reemplazará completa/);
  assert.match(ui, /Si otro dispositivo tiene cambios distintos dentro de esas mismas categorías/);
  assert.match(ui, /Compara primero si no estás seguro/);
});


test("cloud session refresh is single-flight and ignores a refresh completed after logout", () => {
  assert.match(ui, /let refreshInFlight = null/);
  assert.match(ui, /if \(!refreshInFlight\) \{/);
  assert.match(ui, /const tokenBeingRotated = refreshToken/);
  assert.match(ui, /refreshToken !== tokenBeingRotated/);
  assert.match(ui, /\.finally\(function \(\) \{\s*refreshInFlight = null/);
});


test("an expiry callback from an older device session cannot clear a newer owner login", () => {
  assert.match(ui, /const tokenForExpiry = refreshToken/);
  assert.match(ui, /if \(refreshToken === tokenForExpiry\)\s*\{\s*clearSession\("La sesión ha caducado/);
  assert.match(ui, /A timer created for an older session must never clear a newer login/);
});


test("architectural illustration and local 3D mode are distinct and available offline", () => {
  const loader = fs.readFileSync(path.join(__dirname,"regi-hq-loader.js"),"utf8");
  assert.match(html,/regi-hq-tower-v2\.webp/);
  assert.match(loader,/regi-hq-static-tower\.webp/);
  assert.match(html,/Vista torre real/);
  assert.match(html,/Vista campus/);
  assert.match(html,/Vista arquitectónica/);
  assert.match(html,/Explorar en 3D/);
  assert.match(loader,/import\('\.\/regi-tower-3d\.js'\)/);
  assert.match(loader,/3D NO DISPONIBLE/);
  for(const name of ["regi-hq-tower-v2.webp","regi-hq-static-tower.webp","regi-hq-static-campus.webp","regi-hq-loader.js","vendor/three-regi-0.187.0.js"]) assert.ok(serviceWorker.includes(name));
  assert.doesNotMatch(html,/cdn\.jsdelivr\.net\/npm\/three/);
});

test("PWA precaches manifest launch URL and corporate emblem before first offline launch", () => {
  assert.ok(serviceWorker.includes('"./index.html?source=pwa"'));
  assert.ok(serviceWorker.includes('"./peluc-emblem.webp.b64"'));
  assert.match(serviceWorker,/const cache = await caches\.open\(CACHE_NAME\);\s*const cached = await cache\.match\(request\)/);
  assert.match(serviceWorker,/return cache\.match\("\.\/index\.html"\)/);
});
