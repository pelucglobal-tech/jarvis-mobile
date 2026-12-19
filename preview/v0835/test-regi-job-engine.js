"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { createJobEngine } = require("./regi-job-engine");
function memory() { const data = new Map(); return { getItem: k => data.has(k) ? data.get(k) : null, setItem: (k,v) => data.set(k,v) }; }
function make(engine, extra={}) { return engine.create({ title:"Prueba de trabajo", steps:[{id:"a",title:"Investigar",maxAttempts:2},{id:"b",title:"Preparar borrador"}], ...extra }); }

test("crea un trabajo interno sin exigir autorización", () => { const e=createJobEngine(memory()); const j=make(e); assert.equal(j.status,"queued"); assert.equal(j.approval,"not_required"); });
test("exportSnapshot creates a read-only portable backup with jobs and summary", () => {
  const storage=memory(),e=createJobEngine(storage),job=make(e);
  const before=e.list();
  const backup=e.exportSnapshot();
  assert.equal(backup.application,"REGI");
  assert.equal(backup.format,"regi-job-backup");
  assert.equal(backup.version,1);
  assert.ok(Number.isFinite(Date.parse(backup.exportedAt)));
  assert.equal(backup.summary.totalJobs,1);
  assert.deepEqual(backup.jobs,before);
  assert.deepEqual(e.list(),before);
  assert.equal(storage.getItem("regi_durable_jobs_v1")!==null,true);
});
test("summary ofrece un recuento de solo lectura y marca revisiones pendientes", () => {
  const e=createJobEngine(memory());
  const normal=make(e);
  const external=make(e,{scope:"external"});
  const blocked=make(e);
  e.start(blocked.id);
  e.claimNextStep(blocked.id);
  e.failStep(blocked.id,"a","requiere revisión");
  const before=e.list();
  const report=e.summary();
  assert.equal(report.totalJobs,3);
  assert.equal(report.byStatus.queued,2);
  assert.equal(report.byStatus.blocked,1);
  assert.equal(report.totalSteps,6);
  assert.equal(report.failedSteps,1);
  assert.equal(report.pendingExternalApprovals,1);
  assert.equal(report.requiresOwnerReview,2);
  assert.equal(report.executionAllowed,false);
  assert.deepEqual(e.list(),before);
  assert.equal(e.get(normal.id).status,"queued");
  assert.equal(e.get(external.id).approval,"pending");
});
test("bloquea siempre la ejecución local de trabajos externos", () => { const e=createJobEngine(memory()); const j=make(e,{scope:"external"}); assert.throws(()=>e.start(j.id),/external_execution_disabled/); assert.equal(e.get(j.id).status,"queued"); });
test("la aprobación externa registra la decisión pero nunca inicia la ejecución", () => { const e=createJobEngine(memory()); const j=make(e,{scope:"external"}); const approved=e.approve(j.id,"approved"); assert.equal(approved.approval,"approved"); assert.equal(approved.status,"queued"); assert.throws(()=>e.start(j.id),/external_execution_disabled/); });
test("rechazo del propietario cancela el trabajo externo", () => { const e=createJobEngine(memory()); const j=make(e,{scope:"external"}); assert.equal(e.approve(j.id,"rejected").status,"cancelled"); });
test("checkpoint conserva pasos terminados al recuperar el motor", () => { const s=memory(),e=createJobEngine(s),j=make(e); e.start(j.id); e.claimNextStep(j.id); e.completeStep(j.id,"a",{output:"Informe listo",evidence:"fuente local"}); const restarted=createJobEngine(s).get(j.id); assert.equal(restarted.steps[0].status,"completed"); assert.equal(restarted.steps[1].status,"pending"); });
test("trabajo termina solo cuando todos los pasos se completan", () => { const e=createJobEngine(memory()),j=make(e); e.start(j.id); e.claimNextStep(j.id); e.completeStep(j.id,"a"); assert.equal(e.get(j.id).status,"running"); e.claimNextStep(j.id); assert.equal(e.completeStep(j.id,"b").status,"completed"); });
test("bloquea cualquier fallo y nunca reintenta automáticamente", () => { const e=createJobEngine(memory()),j=make(e); e.start(j.id); e.claimNextStep(j.id); const after=e.failStep(j.id,"a","fallo temporal"); assert.equal(after.status,"blocked"); assert.equal(after.steps[0].status,"failed"); assert.equal(after.steps[0].attempts,1); assert.throws(()=>e.start(j.id),/job_cannot_start|failed_step_requires_retry/); assert.throws(()=>e.claimNextStep(j.id),/job_not_running/); });
test("tras un fallo solo continúa después de reintento manual autorizado", () => { const e=createJobEngine(memory()),j=make(e); e.start(j.id); e.claimNextStep(j.id); const failed=e.failStep(j.id,"a","primer fallo"); assert.equal(failed.status,"blocked"); const retried=e.retryStep(j.id,"a",true); assert.equal(retried.status,"paused"); assert.equal(retried.steps[0].maxAttempts,3); assert.equal(e.start(j.id).status,"running"); const second=e.claimNextStep(j.id); assert.equal(second.id,"a"); assert.equal(second.attempts,2); });
test("no permite saltar pasos ni completar uno no reclamado", () => { const e=createJobEngine(memory()),j=make(e); e.start(j.id); assert.throws(()=>e.completeStep(j.id,"a"),/step_not_running/); assert.throws(()=>e.completeStep(j.id,"b"),/step_not_running/); });
test("pausar devuelve paso activo a pendiente para reanudar", () => { const e=createJobEngine(memory()),j=make(e); e.start(j.id); e.claimNextStep(j.id); const paused=e.pause(j.id,"esperando revisión"); assert.equal(paused.status,"paused"); assert.equal(paused.steps[0].status,"pending"); assert.equal(e.start(j.id).status,"running"); });
test("rechaza identificadores duplicados de pasos", () => { const e=createJobEngine(memory()); assert.throws(()=>e.create({title:"Duplicado",steps:[{id:"x",title:"uno"},{id:"x",title:"dos"}]}),/step_id_duplicate/); });
test("rechaza datos persistidos corruptos", () => { const s=memory(); s.setItem("regi_durable_jobs_v1","{mal"); assert.throws(()=>createJobEngine(s).list(),/job_data_invalid/); });
test("rechaza estados persistidos incoherentes y pasos activos simultáneos", () => {
  const completedStore=memory(),completedEngine=createJobEngine(completedStore);
  const completedJob=make(completedEngine);
  const completedData=JSON.parse(completedStore.getItem("regi_durable_jobs_v1"));
  completedData.jobs[0].status="completed";
  completedStore.setItem("regi_durable_jobs_v1",JSON.stringify(completedData));
  assert.throws(()=>createJobEngine(completedStore).list(),/job_data_invalid/);

  const concurrentStore=memory(),concurrentEngine=createJobEngine(concurrentStore);
  const concurrentJob=make(concurrentEngine);
  const concurrentData=JSON.parse(concurrentStore.getItem("regi_durable_jobs_v1"));
  concurrentData.jobs[0].status="running";
  concurrentData.jobs[0].steps[0].status="running";
  concurrentData.jobs[0].steps[0].attempts=1;
  concurrentData.jobs[0].steps[1].status="running";
  concurrentData.jobs[0].steps[1].attempts=1;
  concurrentStore.setItem("regi_durable_jobs_v1",JSON.stringify(concurrentData));
  assert.throws(()=>createJobEngine(concurrentStore).list(),/job_data_invalid/);
});
test("rechaza identificadores de paso vacíos o mal formados antes de guardar", () => {
  const e=createJobEngine(memory());
  assert.throws(()=>e.create({title:"ID vacío",steps:[{id:"   ",title:"Paso"}]}),/step_id_invalid/);
  assert.throws(()=>e.create({title:"ID demasiado largo",steps:[{id:"x".repeat(61),title:"Paso"}]}),/step_id_invalid/);
  assert.throws(()=>e.create({title:"IDs normalizados duplicados",steps:[{id:"paso",title:"Uno"},{id:" paso ",title:"Dos"}]}),/step_id_duplicate/);
  assert.equal(e.list().length,0);
});
test("rechaza identificadores de trabajo vacíos o demasiado largos", () => {
  const e=createJobEngine(memory());
  assert.throws(()=>e.create({id:"   ",title:"ID vacío",steps:[{title:"Paso"}]}),/job_id_invalid/);
  assert.throws(()=>e.create({id:"x".repeat(101),title:"ID largo",steps:[{title:"Paso"}]}),/job_id_invalid/);
  assert.equal(e.list().length,0);
});
test("exige confirmación del propietario para reintento manual", () => { const e=createJobEngine(memory()),j=make(e); e.start(j.id); e.claimNextStep(j.id); e.failStep(j.id,"a","fallo"); assert.throws(()=>e.retryStep(j.id,"a",false),/owner_confirmation_required/); const retried=e.retryStep(j.id,"a",true); assert.equal(retried.status,"paused"); assert.equal(retried.steps[0].maxAttempts,3); assert.ok(retried.history.some(h=>h.event==="owner_authorized_manual_retry")); });
test("limita los reintentos manuales autorizados", () => { const e=createJobEngine(memory()),j=make(e); let x=j; for(let n=0;n<5;n++){ if(x.status==="queued"||x.status==="paused") e.start(j.id); e.claimNextStep(j.id); x=e.failStep(j.id,"a","fallo "+n); if(x.status==="blocked"){ if(x.steps[0].maxAttempts<5) x=e.retryStep(j.id,"a",true); else break; } } assert.equal(x.steps[0].maxAttempts,5); assert.throws(()=>e.retryStep(j.id,"a",true),/manual_retry_limit_reached/); });
test("cancelación registra estado terminal", () => { const e=createJobEngine(memory()),j=make(e); assert.equal(e.cancel(j.id).status,"cancelled"); });

test("allows only one active step per job to prevent concurrent claims", () => {
  const e=createJobEngine(memory()),j=make(e);
  e.start(j.id);
  const first=e.claimNextStep(j.id);
  assert.equal(first.id,"a");
  assert.throws(()=>e.claimNextStep(j.id),/step_already_in_progress/);
  assert.equal(e.get(j.id).steps.filter(step=>step.status==="running").length,1);
  e.completeStep(j.id,"a",{output:"revisado"});
  assert.equal(e.claimNextStep(j.id).id,"b");
});

test("recovers an interrupted running step only after owner confirmation", () => {
  const s=memory(),e=createJobEngine(s),j=make(e);
  e.start(j.id);
  e.claimNextStep(j.id);
  assert.throws(()=>e.recoverInterrupted(j.id,false),/owner_confirmation_required/);
  const recovered=e.recoverInterrupted(j.id,true);
  assert.equal(recovered.status,"paused");
  assert.equal(recovered.steps[0].status,"pending");
  assert.equal(recovered.steps[0].attempts,1);
  assert.ok(recovered.history.some(h=>h.event==="recovered_after_interruption"));
  const restarted=createJobEngine(s);
  assert.equal(restarted.get(j.id).status,"paused");
  assert.equal(restarted.start(j.id).status,"running");
  assert.equal(restarted.claimNextStep(j.id).id,"a");
});
test("recovers a job interrupted between steps and keeps it paused", () => {
  const e=createJobEngine(memory()),j=make(e);
  assert.throws(()=>e.recoverInterrupted(j.id,true),/job_not_running/);
  e.start(j.id);
  const recovered=e.recoverInterrupted(j.id,true);
  assert.equal(recovered.status,"paused");
  assert.ok(recovered.history.some(event=>event.event==="recovered_without_active_step"));
  assert.equal(e.start(j.id).status,"running");
});

test("preview UI exposes explicit owner-confirmed recovery for interrupted work", () => {
  const ui = fs.readFileSync(path.join(__dirname, "regi-job-task-ui.js"), "utf8");
  assert.match(ui, /data-job-action="recover"/);
  assert.match(ui, /e\.recoverInterrupted\(jobId,true\)/);
  assert.match(ui, /root\.confirm\(/);
  assert.match(ui, /no se ejecutará nada automáticamente/i);
  assert.match(ui, /data-job-action="backup"/);
  assert.match(ui, /e\.exportSnapshot\(\)/);
  assert.match(ui, /root\.setTimeout\(\(\)=>root\.URL\.revokeObjectURL\(url\),1500\)/);
  assert.match(ui, /puede contener títulos, resultados y evidencias/i);
});
