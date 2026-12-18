import test from "node:test";
import assert from "node:assert/strict";
import {createRequire} from "node:module";
const require=createRequire(import.meta.url);
const {createJobEngine}=require("./regi-job-engine.js");
const {createRunner}=require("./regi-ai-job-runner.js");
function storage(){const m=new Map();return{getItem:k=>m.get(k)||null,setItem:(k,v)=>m.set(k,v)};}
function makeEngine(scope="internal"){const e=createJobEngine(storage());const j=e.create({title:"Preparar informe",description:"Analizar opciones",scope,steps:[{id:"s1",title:"Evaluar criterios"},{id:"s2",title:"Redactar conclusiones"}]});return{e,j};}
test("runs a bounded internal job step-by-step and stores review-required output",async()=>{
 const {e,j}=makeEngine();let calls=0;
 const runner=createRunner({engine:e,zeroCostConfirmed:true,getSession:async()=> "x".repeat(48),fetch:async(url,init)=>{calls++;assert.equal(init.cache,"no-store");const body=JSON.parse(init.body);assert.equal(body.provider,"gemini");assert.match(body.message,/no navegues ni afirmes haber consultado Internet/i);return{ok:true,status:200,json:async()=>({ok:true,result:{text:"Borrador analítico"}})};},maxSteps:2});
 const result=await runner.run(j.id);
 assert.equal(calls,2);assert.equal(result.processed,2);assert.equal(result.reviewRequired,true);assert.equal(result.job.status,"completed");
 assert.match(result.job.steps[0].evidence,/revisión del propietario pendiente/i);
});
test("blocks external jobs before any provider request",async()=>{
 const {e,j}=makeEngine("external");let calls=0;
 const runner=createRunner({engine:e,zeroCostConfirmed:true,getSession:async()=>"x".repeat(48),fetch:async()=>{calls++;throw Error("must_not_fetch");}});
 await assert.rejects(runner.run(j.id),/external_job_execution_blocked/);assert.equal(calls,0);
});
test("refreshes expired owner session once after 401",async()=>{
 const {e,j}=makeEngine();let sessions=0,calls=0;
 const runner=createRunner({engine:e,zeroCostConfirmed:true,getSession:async(force)=>{sessions++;return (force?"b":"a").repeat(48);},fetch:async(url,init)=>{calls++;return calls===1?{ok:false,status:401,json:async()=>({ok:false,error:"unauthorized"})}:{ok:true,status:200,json:async()=>({ok:true,result:{text:"Resultado"}})};}});
 const result=await runner.run(j.id);assert.equal(result.processed,2);assert.equal(sessions,3);
});
test("blocks credential-like content before sending it to Gemini",async()=>{
 const {e}=makeEngine();const j=e.create({title:"Trabajo",description:"api_key=SECRET",scope:"internal",steps:[{id:"s",title:"Analizar"}]});let calls=0;
 const runner=createRunner({engine:e,zeroCostConfirmed:true,getSession:async()=>"x".repeat(48),fetch:async()=>{calls++;throw Error("must_not_fetch");}});
 await assert.rejects(runner.run(j.id),/sensitive_or_oversized_task_blocked/);assert.equal(calls,0);
});
test("enforces maximum steps per run and does not execute external side effects",async()=>{
 const {e,j}=makeEngine();let calls=0;
 const runner=createRunner({engine:e,zeroCostConfirmed:true,getSession:async()=>"x".repeat(48),fetch:async()=>{calls++;return{ok:true,status:200,json:async()=>({ok:true,result:{text:"Salida"}})};},maxSteps:99});
 assert.equal(runner.maxStepsPerRun,5);const result=await runner.run(j.id);assert.equal(result.processed,2);assert.equal(calls,2);
});

test("blocks failed provider steps until the owner explicitly authorizes a retry",async()=>{
 const {e,j}=makeEngine();let calls=0;
 const runner=createRunner({engine:e,zeroCostConfirmed:true,getSession:async()=>"x".repeat(48),fetch:async()=>{calls++;return{ok:false,status:503,json:async()=>({ok:false,error:"provider_unavailable"})};}});
 await assert.rejects(runner.run(j.id),/provider_unavailable/);
 const blocked=e.get(j.id);assert.equal(blocked.status,"blocked");assert.equal(blocked.steps[0].status,"failed");
 await assert.rejects(runner.run(j.id),/job_not_runnable/);
 assert.equal(calls,1);
 assert.throws(()=>e.retryStep(j.id,"s1",false),/owner_confirmation_required/);
 e.retryStep(j.id,"s1",true);assert.equal(e.get(j.id).status,"paused");
 const retryRunner=createRunner({engine:e,zeroCostConfirmed:true,getSession:async()=>"x".repeat(48),fetch:async()=>({ok:true,status:200,json:async()=>({ok:true,result:{text:"Reintento revisable"}})})});
 const result=await retryRunner.run(j.id);assert.equal(result.job.status,"completed");
});
test("interrupted running steps require explicit owner recovery before another run",async()=>{
 const {e,j}=makeEngine();e.start(j.id);e.claimNextStep(j.id);
 let calls=0;
 const runner=createRunner({engine:e,zeroCostConfirmed:true,getSession:async()=>"x".repeat(48),fetch:async()=>{calls++;return{ok:true,status:200,json:async()=>({ok:true,result:{text:"Paso recuperado con revisión"}})};}});
 await assert.rejects(runner.run(j.id),/job_not_runnable/);assert.equal(calls,0);
 assert.throws(()=>e.recoverInterrupted(j.id,false),/owner_confirmation_required/);
 e.recoverInterrupted(j.id,true);assert.equal(e.get(j.id).status,"paused");
 const resumed=await runner.run(j.id);assert.equal(resumed.job.status,"completed");assert.equal(calls,2);
});

test("does not call Gemini unless zero-cost operation has been explicitly verified",async()=>{
 const {e,j}=makeEngine();let calls=0;
 const runner=createRunner({engine:e,getSession:async()=>"x".repeat(48),fetch:async()=>{calls++;throw Error("must_not_fetch");}});
 await assert.rejects(runner.run(j.id),/zero_cost_provider_not_verified/);
 assert.equal(calls,0);assert.equal(e.get(j.id).status,"queued");
});


test("rejects malformed or missing temporary owner sessions before network access",async()=>{
 const {e,j}=makeEngine();let calls=0;
 const runner=createRunner({engine:e,zeroCostConfirmed:true,getSession:async()=>"short",fetch:async()=>{calls++;throw Error("must_not_fetch");}});
 await assert.rejects(runner.run(j.id),/owner_session_invalid/);
 assert.equal(calls,0);assert.equal(e.get(j.id).status,"blocked");
 assert.equal(e.get(j.id).steps[0].status,"failed");
});

test("rejects credential-like AI output before storing it in local job history",async()=>{
 const {e,j}=makeEngine();let calls=0;
 const runner=createRunner({engine:e,zeroCostConfirmed:true,getSession:async()=>"x".repeat(48),fetch:async()=>{calls++;return{ok:true,status:200,json:async()=>({ok:true,result:{text:"password: leaked-example"}})};}});
 await assert.rejects(runner.run(j.id),/sensitive_ai_output_blocked/);
 assert.equal(calls,1);
 const saved=e.get(j.id);
 assert.equal(saved.steps[0].status,"failed");
 assert.equal(saved.steps[0].output,"");
 assert.equal(saved.status,"blocked");
});

test("rejects overlapping runs for the same job in one runner instance",async()=>{
 const {e,j}=makeEngine();let release;let entered;
 const waiting=new Promise(resolve=>{entered=resolve;});
 const pending=new Promise(resolve=>{release=resolve;});
 const runner=createRunner({engine:e,zeroCostConfirmed:true,getSession:async()=>"x".repeat(48),fetch:async()=>{entered();await pending;return{ok:true,status:200,json:async()=>({ok:true,result:{text:"Resultado controlado"}})};},maxSteps:1});
 const first=runner.run(j.id);await waiting;
 await assert.rejects(runner.run(j.id),/job_already_running/);
 release();const result=await first;assert.equal(result.processed,1);
});

test("pauses cleanly at the per-run step limit so the owner can resume later",async()=>{
 const e=createJobEngine(storage());
 const j=e.create({title:"Trabajo de seis pasos",description:"Lote largo",scope:"internal",steps:Array.from({length:6},(_,i)=>({id:"s"+(i+1),title:"Paso "+(i+1)}))});
 let calls=0;
 const makeRunner=()=>createRunner({engine:e,zeroCostConfirmed:true,getSession:async()=>"x".repeat(48),fetch:async()=>{calls++;return{ok:true,status:200,json:async()=>({ok:true,result:{text:"Borrador "+calls}})};},maxSteps:5});
 const first=await makeRunner().run(j.id);
 assert.equal(first.processed,5);
 assert.equal(first.job.status,"paused");
 assert.equal(first.job.steps.filter(s=>s.status==="completed").length,5);
 assert.equal(first.job.steps[5].status,"pending");
 const second=await makeRunner().run(j.id);
 assert.equal(second.processed,1);
 assert.equal(second.job.status,"completed");
 assert.equal(calls,6);
});
