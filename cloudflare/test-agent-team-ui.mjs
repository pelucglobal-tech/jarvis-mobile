import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const ui = await readFile(new URL("../preview/v0835/regi-agent-team-client.js", import.meta.url), "utf8");
const index = await readFile(new URL("../preview/v0835/index.html", import.meta.url), "utf8");

test("REGI exposes an authenticated internal team runner in the agents view", () => {
  assert.match(index, /regi-agent-team-client\.js/);
  assert.match(ui, /regiInternalTeamPanel/);
  assert.match(ui, /getRegiAiSession/);
  assert.match(ui, /\/api\/jobs/);
  assert.match(ui, /\/api\/agents\/team-run/);
});

test("internal team runner accepts only owner-triggered local or confirmed Cloudflare AI execution", () => {
  assert.match(ui, /scope:\s*"internal"/);
  assert.match(ui, /executionPolicy:\s*"owner_triggered_internal_only"/);
  assert.match(ui, /\["offline_rules", "cloudflare_workers_ai"\]\.includes\(execution\.mode\)/);
  assert.match(ui, /execution\.providerCalls !== \(execution\.mode === "cloudflare_workers_ai" \? 4 : 0\)/);
  assert.match(ui, /expectedAgents = \["coordinator", "researcher", "content", "quality"\]/);
  assert.match(ui, /results\.length !== 4/);
  assert.match(ui, /runtimeProfiles\.length !== 4/);
  assert.match(ui, /results\.some\(item => item\?\.mode !== execution\.mode/);
  assert.match(ui, /runtimeProfiles\.some\(profile => !profile\?\.id \|\| profile\.status !== "active_limited"\)/);
  assert.match(ui, /execution\.externalActions\s*!==\s*false/);
  assert.match(ui, /Al ejecutar, el servidor selecciona Workers AI solo si confirma el modo gratuito/);
  assert.doesNotMatch(ui, /Los cuatro roles trabajan en modo local;/);
  assert.doesNotMatch(ui, /\/api\/ai\/chat/);
  assert.doesNotMatch(ui, /GEMINI_API_KEY|REGI_OWNER_TOKEN\s*=/);
});

test("mission report export records actual provider mode and keeps external actions disabled", () => {
  assert.match(ui, /regiExportAgentMissionReport/);
  assert.match(ui, /format: "regi-internal-agent-mission-report"/);
  assert.match(ui, /executionMode: executionMeta\?\.mode === "cloudflare_workers_ai" \? "cloudflare_workers_ai" : "offline_rules"/);
  assert.match(ui, /externalActions: false/);
  assert.match(ui, /providerCalls: Number\(executionMeta\?\.providerCalls \|\| 0\)/);
  assert.match(ui, /runtimeProfiles:/);
  assert.match(ui, /results: \(Array\.isArray\(results\)/);
  assert.match(ui, /No acredita validación factual ni aprobación editorial/);
  assert.match(ui, /Cloudflare Workers AI/);
  assert.match(ui, /execution\.externalActions !== false/);
  assert.match(ui, /URL\.createObjectURL\(blob\)/);
});

test("agent runtime monitor recognizes confirmed Cloudflare Workers AI without treating it as unknown", () => {
  assert.match(ui, /cloudflareWorkersAIExecutionEnabled/);
  assert.match(ui, /mode === "cloudflare_workers_ai" && cloudflareEnabled/);
  assert.match(ui, /Workers AI confirmado para tareas manuales/);
  assert.match(ui, /La cola programada continúa en modo local/);
});

test("agent results are inserted as text, not interpreted as HTML", () => {
  assert.match(ui, /body\.textContent\s*=\s*String\(result\.text/);
  assert.doesNotMatch(ui, /innerHTML\s*=\s*String\(result\.text/);
});


test("REGI exposes an owner-authenticated enqueue path for the scheduled internal worker", () => {
  assert.match(ui, /regiQueueInternalTeam/);
  assert.match(ui, /async function enqueueTeam/);
  assert.match(ui, /scheduledExecutionRequested: true/);
  assert.match(ui, /Añadir a cola automática/);
  assert.match(ui, /cada 15 minutos/);
  assert.match(ui, /scheduledQueueWorker/);
});

test("owner can enqueue all six eligible workstreams while explicitly excluding D13", () => {
  assert.match(ui, /MULTI_AREA_MISSIONS = \[/);
  for (const id of ["platform", "research", "operations", "opportunities", "products", "distribution"]) {
    assert.match(ui, new RegExp('id: "' + id + '"'));
  }
  assert.match(ui, /async function enqueueAllWorkstreams/);
  assert.match(ui, /regiQueueAllWorkstreams/);
  assert.match(ui, /Activar las seis líneas de trabajo/);
  assert.match(ui, /excludedDepartment: "D13"/);
  assert.match(ui, /scheduled_offline_internal_only/);
  assert.match(ui, /scope: "internal"/);
  assert.ok(ui.includes("No significa trabajo 24/7"));
  assert.match(ui, /D13\/microtareas queda fuera/);
});

import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const ui = await readFile(new URL("../preview/v0835/regi-agent-team-client.js", import.meta.url), "utf8");
const index = await readFile(new URL("../preview/v0835/index.html", import.meta.url), "utf8");

test("REGI exposes an authenticated internal team runner in the agents view", () => {
  assert.match(index, /regi-agent-team-client\.js/);
  assert.match(ui, /regiInternalTeamPanel/);
  assert.match(ui, /getRegiAiSession/);
  assert.match(ui, /\/api\/jobs/);
  assert.match(ui, /\/api\/agents\/team-run/);
});

test("internal team runner accepts only owner-triggered local or confirmed Cloudflare AI execution", () => {
  assert.match(ui, /scope:\s*"internal"/);
  assert.match(ui, /executionPolicy:\s*"owner_triggered_internal_only"/);
  assert.match(ui, /\["offline_rules", "cloudflare_workers_ai"\]\.includes\(execution\.mode\)/);
  assert.match(ui, /execution\.providerCalls !== \(execution\.mode === "cloudflare_workers_ai" \? 4 : 0\)/);
  assert.match(ui, /expectedAgents = \["coordinator", "researcher", "content", "quality"\]/);
  assert.match(ui, /results\.length !== 4/);
  assert.match(ui, /runtimeProfiles\.length !== 4/);
  assert.match(ui, /results\.some\(item => item\?\.mode !== execution\.mode/);
  assert.match(ui, /runtimeProfiles\.some\(profile => !profile\?\.id \|\| profile\.status !== "active_limited"\)/);
  assert.match(ui, /execution\.externalActions\s*!==\s*false/);
  assert.match(ui, /Al ejecutar, el servidor selecciona Workers AI solo si confirma el modo gratuito/);
  assert.doesNotMatch(ui, /Los cuatro roles trabajan en modo local;/);
  assert.doesNotMatch(ui, /\/api\/ai\/chat/);
  assert.doesNotMatch(ui, /GEMINI_API_KEY|REGI_OWNER_TOKEN\s*=/);
});

test("mission report export records actual provider mode and keeps external actions disabled", () => {
  assert.match(ui, /regiExportAgentMissionReport/);
  assert.match(ui, /format: "regi-internal-agent-mission-report"/);
  assert.match(ui, /executionMode: executionMeta\?\.mode === "cloudflare_workers_ai" \? "cloudflare_workers_ai" : "offline_rules"/);
  assert.match(ui, /externalActions: false/);
  assert.match(ui, /providerCalls: Number\(executionMeta\?\.providerCalls \|\| 0\)/);
  assert.match(ui, /runtimeProfiles:/);
  assert.match(ui, /results: \(Array\.isArray\(results\)/);
  assert.match(ui, /No acredita validación factual ni aprobación editorial/);
  assert.match(ui, /Cloudflare Workers AI/);
  assert.match(ui, /execution\.externalActions !== false/);
  assert.match(ui, /URL\.createObjectURL\(blob\)/);
});

test("agent runtime monitor recognizes confirmed Cloudflare Workers AI without treating it as unknown", () => {
  assert.match(ui, /cloudflareWorkersAIExecutionEnabled/);
  assert.match(ui, /mode === "cloudflare_workers_ai" && cloudflareEnabled/);
  assert.match(ui, /Workers AI confirmado para tareas manuales/);
  assert.match(ui, /La cola programada continúa en modo local/);
});

test("agent results are inserted as text, not interpreted as HTML", () => {
  assert.match(ui, /body\.textContent\s*=\s*String\(result\.text/);
  assert.doesNotMatch(ui, /innerHTML\s*=\s*String\(result\.text/);
});


test("REGI exposes an owner-authenticated enqueue path for the scheduled internal worker", () => {
  assert.match(ui, /regiQueueInternalTeam/);
  assert.match(ui, /async function enqueueTeam/);
  assert.match(ui, /scheduledExecutionRequested: true/);
  assert.match(ui, /Añadir a cola automática/);
  assert.match(ui, /cada 15 minutos/);
  assert.match(ui, /scheduledQueueWorker/);
});

test("owner can inspect internal queue read-only and recover completed results", () => {
  assert.match(ui, /async function refreshAgentQueue/);
  assert.match(ui, /regiRefreshAgentQueue/);
  assert.match(ui, /Actualizar cola y resultados/);
  assert.match(ui, /apiGet\("\/api\/jobs", token\)/);
  assert.match(ui, /scope === "internal"/);
  assert.match(ui, /status === "completed"/);
  assert.match(ui, /Ver resultados/);
  assert.match(ui, /La consulta es de solo lectura y no ejecuta tareas/);
  assert.doesNotMatch(ui, /setInterval\(/);
});


const cloudJobsUi = await readFile(new URL("../preview/v0835/regi-cloud-jobs-ui.js", import.meta.url), "utf8");

test("cloud jobs panel does not mislabel Workers AI execution as deterministic local free mode", () => {
  assert.match(cloudJobsUi, /modo que confirme el servidor/);
  assert.match(cloudJobsUi, /Workers AI si está habilitado y autorizado/);
  assert.match(cloudJobsUi, /El servidor selecciona el modo permitido/);
  assert.match(cloudJobsUi, /result\.mode\|\|"no informado"/);
  assert.match(cloudJobsUi, /result\.providerCalls\|\|0/);
  assert.doesNotMatch(cloudJobsUi, /modo local determinista sin coste/i);
  assert.doesNotMatch(cloudJobsUi, /0 llamadas a proveedores/);
});


test("team execution confirmation accurately describes server-selected provider mode", () => {
  assert.match(cloudJobsUi, /El servidor seleccionará el modo permitido/);
  assert.match(cloudJobsUi, /proveedor y las llamadas realizadas/);
  assert.doesNotMatch(cloudJobsUi, /Trabajarán en modo local determinista, sin llamadas a IA/);
});


test("cloud jobs UI exposes safe recovery only for stale running internal jobs", () => {
  assert.match(cloudJobsUi, /staleRunning=job\.staleRunning===true/);
  assert.match(cloudJobsUi, /data-cloud-jobs="recover"/);
  assert.match(cloudJobsUi, /client\(\)\.recover\(id\)/);
  assert.match(cloudJobsUi, /No se volverá a ejecutar automáticamente/);
});

  assert.match(ui, /async function refreshAgentQueue/);
  assert.match(ui, /regiRefreshAgentQueue/);
  assert.match(ui, /Actualizar cola y resultados/);
  assert.match(ui, /apiGet\("\/api\/jobs", token\)/);
  assert.match(ui, /scope === "internal"/);
  assert.match(ui, /status === "completed"/);
  assert.match(ui, /Ver resultados/);
  assert.match(ui, /La consulta es de solo lectura y no ejecuta tareas/);
  assert.doesNotMatch(ui, /setInterval\(/);
});


const cloudJobsUi = await readFile(new URL("../preview/v0835/regi-cloud-jobs-ui.js", import.meta.url), "utf8");

test("cloud jobs panel does not mislabel Workers AI execution as deterministic local free mode", () => {
  assert.match(cloudJobsUi, /modo que confirme el servidor/);
  assert.match(cloudJobsUi, /Workers AI si está habilitado y autorizado/);
  assert.match(cloudJobsUi, /El servidor selecciona el modo permitido/);
  assert.match(cloudJobsUi, /result\.mode\|\|"no informado"/);
  assert.match(cloudJobsUi, /result\.providerCalls\|\|0/);
  assert.doesNotMatch(cloudJobsUi, /modo local determinista sin coste/i);
  assert.doesNotMatch(cloudJobsUi, /0 llamadas a proveedores/);
});


test("team execution confirmation accurately describes server-selected provider mode", () => {
  assert.match(cloudJobsUi, /El servidor seleccionará el modo permitido/);
  assert.match(cloudJobsUi, /proveedor y las llamadas realizadas/);
  assert.doesNotMatch(cloudJobsUi, /Trabajarán en modo local determinista, sin llamadas a IA/);
});


test("cloud jobs UI exposes safe recovery only for stale running internal jobs", () => {
  assert.match(cloudJobsUi, /staleRunning=job\.staleRunning===true/);
  assert.match(cloudJobsUi, /data-cloud-jobs="recover"/);
  assert.match(cloudJobsUi, /client\(\)\.recover\(id\)/);
  assert.match(cloudJobsUi, /No se volverá a ejecutar automáticamente/);
});
