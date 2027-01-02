import {test} from "node:test";
import assert from "node:assert/strict";
import {createOfflineGuard} from "./regi026_inference_guard.mjs";
const valid = {model:"fixture",allowedModels:["fixture"],limit:3,expiresAt:200,confirmed:true,clock:()=>100};
const reply = {ok:true,text:"mock result",status:200};
for (const [name, overrides] of [
  ["confirmation", {confirmed:false}],
  ["model allowlist", {model:"other"}],
  ["trusted list required", {allowedModels:undefined}],
  ["limit", {limit:Number.MAX_SAFE_INTEGER}],
  ["expiry", {expiresAt:1e99}],
  ["lease duration", {expiresAt:900101}],
  ["expired", {expiresAt:100}],
  ["invalid initial clock", {clock:()=>NaN}],
]) test("blocks invalid "+name,()=>{
  let calls=0;
  assert.throws(()=>createOfflineGuard({...valid,...overrides},()=>{calls++;return reply}),/BLOCKED/);
  assert.equal(calls,0);
});
test("rejects changing-invalid clock before dispatch", async()=>{
  let tick=0,calls=0;
  const run=createOfflineGuard({...valid,clock:()=>++tick===1?100:NaN},()=>{calls++;return reply});
  await assert.rejects(run("fixture","x"),/BLOCKED/);
  await assert.rejects(run("fixture","x"),/BLOCKED/);
  assert.equal(calls,0);
});
test("rejects clock rollback and stale lease", async()=>{
  let now=100,calls=0;
  const run=createOfflineGuard({...valid,clock:()=>now},()=>{calls++;return reply});
  now=99;
  await assert.rejects(run("fixture","x"),/BLOCKED/);
  assert.equal(calls,0);
  now=100;
  const r=createOfflineGuard({...valid,clock:()=>now},()=>{calls++;return reply});
  now=200;
  await assert.rejects(r("fixture","x"),/BLOCKED/);
  assert.equal(calls,0);
});
test("binds exact allowed model, trims no input, and caps at 3",async()=>{
  let calls=0;
  const run=createOfflineGuard(valid,(model,input)=>{
    assert.equal(model,"fixture");assert.equal(input,"x");calls++;return reply;
  });
  await assert.rejects(run("unapproved","x"),/BLOCKED/);
  await assert.rejects(run("fixture","x".repeat(8001)),/BLOCKED/);
  for(let i=0;i<3;i++) assert.deepEqual(await run("fixture","x"),{ok:true,text:"mock result"});
  await assert.rejects(run("fixture","x"),/BLOCKED/);
  assert.equal(calls,3);
});
for (const bad of [undefined,null,{"status":"429"},{"status":403},{"status":429},{ok:false},{success:false,errors:[{code:429}]},{ok:true,text:"x",status:429},{ok:true,text:"x",errors:[{}]},{ok:true,text:" "},{ok:true,text:"x".repeat(12001)}]) test("stops malformed or error result "+String(JSON.stringify(bad)).slice(0,70),async()=>{
  let calls=0;
  const run=createOfflineGuard(valid,()=>{calls++;return bad});
  await assert.rejects(run("fixture","x"),/PROVIDER_STOP/);
  await assert.rejects(run("fixture","x"),/BLOCKED/);
  assert.equal(calls,1);
});
test("serial dispatch and permanent stop after provider error",async()=>{
  let calls=0,release;
  const run=createOfflineGuard(valid,()=>{calls++;return new Promise(r=>release=r)});
  const first=run("fixture","x");
  await assert.rejects(run("fixture","x"),/BLOCKED/);
  release({status:429});
  await assert.rejects(first,/PROVIDER_STOP/);
  await assert.rejects(run("fixture","x"),/BLOCKED/);
  assert.equal(calls,1);
});
test("does not leak provider exception",async()=>{
  const run=createOfflineGuard(valid,()=>{throw Error("private provider details")});
  await assert.rejects(run("fixture","x"),{message:"REGI017_PROVIDER_STOP"});
});
test("discard result if lease expired while awaiting",async()=>{
  let now=100,calls=0;
  const run=createOfflineGuard({...valid,clock:()=>now},()=>{calls++;now=200;return reply});
  await assert.rejects(run("fixture","x"),/PROVIDER_STOP/);
  await assert.rejects(run("fixture","x"),/BLOCKED/);
  assert.equal(calls,1);
});
