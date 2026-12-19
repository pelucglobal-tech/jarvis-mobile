import test from "node:test";
import assert from "node:assert/strict";
import {createRequire} from "node:module";
const require=createRequire(import.meta.url);
const {createJobEngine}=require("./regi-job-engine.js");

function setup(){
 const values=new Map();
 const storage={getItem:key=>values.has(key)?values.get(key):null,setItem:(key,value)=>values.set(key,value)};
 return createJobEngine(storage);
}

test("repeated interrupted recovery cannot exceed the configured attempt limit",()=>{
 const engine=setup();
 const job=engine.create({id:"bounded-recovery",title:"Trabajo interno",scope:"internal",steps:[{id:"s1",title:"Paso delicado",maxAttempts:2}]});
 engine.start(job.id);
 engine.claimNextStep(job.id);
 engine.recoverInterrupted(job.id,true);
 assert.equal(engine.get(job.id).steps[0].attempts,1);
 engine.start(job.id);
 engine.claimNextStep(job.id);
 engine.recoverInterrupted(job.id,true);
 assert.equal(engine.get(job.id).steps[0].attempts,2);
 engine.start(job.id);
 assert.throws(()=>engine.claimNextStep(job.id),/step_attempt_limit_reached/);
 const blocked=engine.get(job.id);
 assert.equal(blocked.status,"blocked");
 assert.equal(blocked.steps[0].status,"failed");
 assert.equal(blocked.steps[0].attempts,2);
 assert.ok(blocked.history.some(event=>event.event==="step_attempt_limit_reached"));
});

test("owner-authorized retry raises the cap by one and remains paused until started",()=>{
 const engine=setup();
 const job=engine.create({id:"owner-retry",title:"Trabajo interno",scope:"internal",steps:[{id:"s1",title:"Paso",maxAttempts:1}]});
 engine.start(job.id);
 const step=engine.claimNextStep(job.id);
 engine.failStep(job.id,step.id,"Fallo simulado");
 assert.throws(()=>engine.retryStep(job.id,step.id,false),/owner_confirmation_required/);
 const retried=engine.retryStep(job.id,step.id,true);
 assert.equal(retried.status,"paused");
 assert.equal(retried.steps[0].maxAttempts,2);
 assert.equal(retried.steps[0].status,"pending");
 engine.start(job.id);
 assert.equal(engine.claimNextStep(job.id).attempts,2);
});




test("owner can recover a running job interrupted between steps",()=>{
 const engine=setup();
 const job=engine.create({id:"interrupted-between-steps",title:"Trabajo interrumpido",scope:"internal",steps:[{id:"s1",title:"Primer paso"},{id:"s2",title:"Segundo paso"}]});
 engine.start(job.id);
 const recovered=engine.recoverInterrupted(job.id,true);
 assert.equal(recovered.status,"paused");
 assert.equal(recovered.steps.every(step=>step.status==="pending"),true);
 assert.ok(recovered.history.some(event=>event.event==="recovered_without_active_step"));
 engine.start(job.id);
 assert.equal(engine.claimNextStep(job.id).id,"s1");
});

test("external jobs cannot be restored in paused, blocked or completed states",()=>{
 for(const status of ["paused","blocked","completed","failed","running"]){
  const values=new Map();
  values.set("regi_durable_jobs_v1",JSON.stringify({version:1,jobs:[{
   id:"tampered-external-"+status,title:"Acción externa",description:"",scope:"external",
   requiresApproval:true,approval:"approved",status,
   steps:[{id:"s1",title:"Paso",status:status==="completed"?"completed":status==="running"?"running":"pending",attempts:status==="running"||status==="completed"?1:0,maxAttempts:2,output:"",evidence:"",lastError:""}],
   createdAt:new Date().toISOString(),updatedAt:new Date().toISOString(),history:[]
  }]}));
  const engine=createJobEngine({getItem:key=>values.get(key),setItem:(key,value)=>values.set(key,value)});
  assert.throws(()=>engine.list(),/job_data_invalid/,status);
 }
});

test("persisted external job marked running is rejected as invalid state",()=>{
 const key="regi_durable_jobs_v1",values=new Map();
 values.set(key,JSON.stringify({version:1,jobs:[{
  id:"tampered-external-running",title:"Acción externa",description:"",scope:"external",
  requiresApproval:true,approval:"approved",status:"running",
  steps:[{id:"s1",title:"Paso",status:"running",attempts:1,maxAttempts:2,output:"",evidence:"",lastError:""}],
  createdAt:new Date().toISOString(),updatedAt:new Date().toISOString(),history:[]
 }]}));
 const storage={getItem:k=>values.has(k)?values.get(k):null,setItem:(k,v)=>values.set(k,v)};
 const engine=createJobEngine(storage);
 assert.throws(()=>engine.list(),/job_data_invalid/);
});

test("owner approval of an external job never enables local execution",()=>{
 const engine=setup();
 const job=engine.create({id:"external-never-runs",title:"Acción externa",scope:"external",steps:[{id:"s1",title:"Contactar a terceros"}]});
 const approved=engine.approve(job.id,"approved");
 assert.equal(approved.approval,"approved");
 assert.equal(approved.status,"queued");
 assert.throws(()=>engine.start(job.id),/external_execution_disabled/);
 assert.equal(engine.get(job.id).status,"queued");
 assert.equal(engine.get(job.id).steps[0].status,"pending");
});

test("claiming a step with remaining attempts proceeds normally",()=>{
 const engine=setup();
 const job=engine.create({id:"normal-claim",title:"Trabajo interno",scope:"internal",steps:[{id:"s1",title:"Paso",maxAttempts:2}]});
 engine.start(job.id);
 const claimed=engine.claimNextStep(job.id);
 assert.equal(claimed.status,"running");
 assert.equal(claimed.attempts,1);
});
