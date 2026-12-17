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
 const runner=createRunner({engine:e,getSession:async()=> "x".repeat(48),fetch:async(url,init)=>{calls++;assert.equal(init.cache,"no-store");const body=JSON.parse(init.body);assert.equal(body.provider,"gemini");assert.match(body.message,/no navegues ni afirmes haber consultado Internet/i);return{ok:true,status:200,json:async()=>({ok:true,result:{text:"Borrador analítico"}})};},maxSteps:2});
 const result=await runner.run(j.id);
 assert.equal(calls,2);assert.equal(result.processed,2);assert.equal(result.reviewRequired,true);assert.equal(result.job.status,"completed");
 assert.match(result.job.steps[0].evidence,/revisión del propietario pendiente/i);
});
test("blocks external jobs before any provider request",async()=>{
 const {e,j}=makeEngine("external");let calls=0;
 const runner=createRunner({engine:e,getSession:async()=>"x".repeat(48),fetch:async()=>{calls++;throw Error("must_not_fetch");}});
 await assert.rejects(runner.run(j.id),/external_job_execution_blocked/);assert.equal(calls,0);
});
test("refreshes expired owner session once after 401",async()=>{
 const {e,j}=makeEngine();let sessions=0,calls=0;
 const runner=createRunner({engine:e,getSession:async(force)=>{sessions++;return (force?"b":"a").repeat(48);},fetch:async(url,init)=>{calls++;return calls===1?{ok:false,status:401,json:async()=>({ok:false,error:"unauthorized"})}:{ok:true,status:200,json:async()=>({ok:true,result:{text:"Resultado"}})};}});
 const result=await runner.run(j.id);assert.equal(result.processed,2);assert.equal(sessions,2);
});
test("blocks credential-like content before sending it to Gemini",async()=>{
 const {e}=makeEngine();const j=e.create({title:"Trabajo",description:"api_key=SECRET",scope:"internal",steps:[{id:"s",title:"Analizar"}]});let calls=0;
 const runner=createRunner({engine:e,getSession:async()=>"x".repeat(48),fetch:async()=>{calls++;throw Error("must_not_fetch");}});
 await assert.rejects(runner.run(j.id),/sensitive_or_oversized_task_blocked/);assert.equal(calls,0);
});
test("enforces maximum steps per run and does not execute external side effects",async()=>{
 const {e,j}=makeEngine();let calls=0;
 const runner=createRunner({engine:e,getSession:async()=>"x".repeat(48),fetch:async()=>{calls++;return{ok:true,status:200,json:async()=>({ok:true,result:{text:"Salida"}})};},maxSteps:99});
 assert.equal(runner.maxStepsPerRun,5);const result=await runner.run(j.id);assert.equal(result.processed,2);assert.equal(calls,2);
});
