"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { createJobEngine } = require("./regi-job-engine");
function memory() { const data = new Map(); return { getItem: k => data.has(k) ? data.get(k) : null, setItem: (k,v) => data.set(k,v) }; }
function make(engine, extra={}) { return engine.create({ title:"Prueba de trabajo", steps:[{id:"a",title:"Investigar",maxAttempts:2},{id:"b",title:"Preparar borrador"}], ...extra }); }

test("crea un trabajo interno sin exigir autorización", () => { const e=createJobEngine(memory()); const j=make(e); assert.equal(j.status,"queued"); assert.equal(j.approval,"not_required"); });
test("bloquea el inicio de trabajos externos sin aprobación", () => { const e=createJobEngine(memory()); const j=make(e,{scope:"external"}); assert.throws(()=>e.start(j.id),/owner_approval_required/); });
test("permite iniciar trabajo externo tras aprobación explícita", () => { const e=createJobEngine(memory()); const j=make(e,{scope:"external"}); e.approve(j.id,"approved"); assert.equal(e.start(j.id).status,"running"); });
test("rechazo del propietario cancela el trabajo externo", () => { const e=createJobEngine(memory()); const j=make(e,{scope:"external"}); assert.equal(e.approve(j.id,"rejected").status,"cancelled"); });
test("checkpoint conserva pasos terminados al recuperar el motor", () => { const s=memory(),e=createJobEngine(s),j=make(e); e.start(j.id); e.claimNextStep(j.id); e.completeStep(j.id,"a",{output:"Informe listo",evidence:"fuente local"}); const restarted=createJobEngine(s).get(j.id); assert.equal(restarted.steps[0].status,"completed"); assert.equal(restarted.steps[1].status,"pending"); });
test("trabajo termina solo cuando todos los pasos se completan", () => { const e=createJobEngine(memory()),j=make(e); e.start(j.id); e.claimNextStep(j.id); e.completeStep(j.id,"a"); assert.equal(e.get(j.id).status,"running"); e.claimNextStep(j.id); assert.equal(e.completeStep(j.id,"b").status,"completed"); });
test("reintenta automáticamente dentro del máximo configurado", () => { const e=createJobEngine(memory()),j=make(e); e.start(j.id); e.claimNextStep(j.id); const after=e.failStep(j.id,"a","fallo temporal"); assert.equal(after.status,"running"); assert.equal(after.steps[0].status,"pending"); assert.equal(after.steps[0].attempts,1); });
test("bloquea al agotar intentos y no continúa automáticamente", () => { const e=createJobEngine(memory()),j=make(e); e.start(j.id); e.claimNextStep(j.id); e.failStep(j.id,"a","primer fallo"); e.claimNextStep(j.id); const after=e.failStep(j.id,"a","segundo fallo"); assert.equal(after.status,"blocked"); assert.throws(()=>e.start(j.id),/job_cannot_start|failed_step_requires_retry/); });
test("no permite saltar pasos ni completar uno no reclamado", () => { const e=createJobEngine(memory()),j=make(e); e.start(j.id); assert.throws(()=>e.completeStep(j.id,"a"),/step_not_running/); assert.throws(()=>e.completeStep(j.id,"b"),/step_not_running/); });
test("pausar devuelve paso activo a pendiente para reanudar", () => { const e=createJobEngine(memory()),j=make(e); e.start(j.id); e.claimNextStep(j.id); const paused=e.pause(j.id,"esperando revisión"); assert.equal(paused.status,"paused"); assert.equal(paused.steps[0].status,"pending"); assert.equal(e.start(j.id).status,"running"); });
test("rechaza identificadores duplicados de pasos", () => { const e=createJobEngine(memory()); assert.throws(()=>e.create({title:"Duplicado",steps:[{id:"x",title:"uno"},{id:"x",title:"dos"}]}),/step_id_duplicate/); });
test("rechaza datos persistidos corruptos", () => { const s=memory(); s.setItem("regi_durable_jobs_v1","{mal"); assert.throws(()=>createJobEngine(s).list(),/job_data_invalid/); });
test("exige confirmación del propietario para reintento manual", () => { const e=createJobEngine(memory()),j=make(e); e.start(j.id); e.claimNextStep(j.id); e.failStep(j.id,"a","uno"); e.claimNextStep(j.id); e.failStep(j.id,"a","dos"); assert.throws(()=>e.retryStep(j.id,"a",false),/owner_confirmation_required/); const retried=e.retryStep(j.id,"a",true); assert.equal(retried.status,"paused"); assert.equal(retried.steps[0].maxAttempts,3); assert.ok(retried.history.some(h=>h.event==="owner_authorized_manual_retry")); });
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
test("does not recover a job without an active interrupted step", () => {
  const e=createJobEngine(memory()),j=make(e);
  assert.throws(()=>e.recoverInterrupted(j.id,true),/job_not_running/);
  e.start(j.id);
  assert.throws(()=>e.recoverInterrupted(j.id,true),/no_interrupted_step/);
});

test("preview UI exposes explicit owner-confirmed recovery for interrupted work", () => {
  const ui = fs.readFileSync(path.join(__dirname, "regi-job-task-ui.js"), "utf8");
  assert.match(ui, /data-job-action="recover"/);
  assert.match(ui, /e\.recoverInterrupted\(jobId,true\)/);
  assert.match(ui, /root\.confirm\(/);
  assert.match(ui, /no se ejecutará nada automáticamente/i);
});

test("pausing at the attempt limit blocks the job for owner-authorized retry", () => {
  const e=createJobEngine(memory()),j=make(e);
  e.start(j.id); e.claimNextStep(j.id); e.failStep(j.id,"a","first attempt");
  e.claimNextStep(j.id);
  const paused=e.pause(j.id,"interrupted at final attempt");
  assert.equal(paused.status,"blocked");
  assert.equal(paused.steps[0].status,"failed");
  assert.equal(paused.steps[0].attempts,2);
  assert.throws(()=>e.start(j.id),/job_cannot_start|failed_step_requires_retry/);
  const retried=e.retryStep(j.id,"a",true);
  assert.equal(retried.status,"paused");
  assert.equal(retried.steps[0].maxAttempts,3);
});

test("recovering at the attempt limit blocks instead of allowing unlimited retries", () => {
  const e=createJobEngine(memory()),j=make(e);
  e.start(j.id); e.claimNextStep(j.id); e.failStep(j.id,"a","first attempt");
  e.claimNextStep(j.id);
  const recovered=e.recoverInterrupted(j.id,true);
  assert.equal(recovered.status,"blocked");
  assert.equal(recovered.steps[0].status,"failed");
  assert.equal(recovered.steps[0].attempts,2);
  assert.ok(recovered.history.some(h=>h.event==="step_attempt_limit_reached"));
  assert.throws(()=>e.retryStep(j.id,"a",false),/owner_confirmation_required/);
  assert.equal(e.retryStep(j.id,"a",true).status,"paused");
});
