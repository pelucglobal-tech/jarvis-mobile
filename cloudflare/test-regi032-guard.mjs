import test from "node:test";
import assert from "node:assert/strict";
import { pilotConfigured,pilotAvailable,runPilot,PILOT_MODEL } from "./regi032_durable_guard.mjs";
import {makePilotFixture} from "./regi032_test_fixture.mjs";
const ok = async model => ({model,text:"fixture"});
for(const [field,value] of [
  ["REGI_CLOUDFLARE_AI_ENABLED",true],["REGI_CLOUDFLARE_AI_FREE_CONFIRMED","false"],
  ["REGI_CLOUDFLARE_AI_PILOT_APPROVED",undefined],["REGI_CLOUDFLARE_AI_LEASE_ID","A".repeat(32)],
  ["REGI_CLOUDFLARE_AI_LEASE_ID","a".repeat(33)],["REGI_CLOUDFLARE_AI_MODEL","unproved"],
  ["REGI_DB",null],["AI",null]
]) test("reject config "+field,async()=>{
  let calls=0; const f=makePilotFixture(undefined,{[field]:value});
  assert.equal(pilotConfigured(f.env),false);assert.equal(await pilotAvailable(f.env),false);
  await assert.rejects(runPilot(f.env,()=>{calls++;return ok()}));assert.equal(calls,0);
});
for(const [field,value] of [["cap",4],["cap","2"],["used",3],["stopped",1],["last_seen",Date.now()+1000000],
  ["nonce","b".repeat(32)],["expires_at",Date.now()-1],["expires_at",Date.now()+3600000],["model","other"]])
test("blocks invalid row "+field,async()=>{
  let calls=0;const f=makePilotFixture();f.state.row[field]=value;
  assert.equal(await pilotAvailable(f.env),false);await assert.rejects(runPilot(f.env,()=>{calls++;return ok()}));
  assert.equal(calls,0);
});
test("three charged reservations max, no refund",async()=>{
  const f=makePilotFixture();assert.equal(await pilotAvailable(f.env),true);
  for(let i=1;i<=3;i++){assert.deepEqual(await runPilot(f.env,ok),{model:PILOT_MODEL,text:"fixture"});assert.equal(f.state.row.used,i);}
  assert.equal(await pilotAvailable(f.env),false);await assert.rejects(runPilot(f.env,ok));
});
test("claim pending blocks concurrent calls before callback resolves",async()=>{
  const f=makePilotFixture();let release,entered;
  const queued=new Promise(r=>entered=r);
  const a=runPilot(f.env,()=>{entered();return new Promise(r=>release=r)});
  await queued;assert.equal(await pilotAvailable(f.env),false);
  await assert.rejects(runPilot(f.env,()=>assert.fail("second call")));
  release({text:"fixture"});await a;assert.equal(f.state.row.used,1);
});
for(const bad of [null,{}, {text:" "},{text:"x",status:403},{text:"x",status:429},{text:"x",status:"200"},
  {text:"x",ok:false},{text:"x",model:"other"},{text:"x",errors:[]}])
test("malformed/error response stops "+JSON.stringify(bad),async()=>{
  const f=makePilotFixture();await assert.rejects(runPilot(f.env,async()=>bad),/STOPPED/);
  assert.equal(f.state.row.stopped,1);await assert.rejects(runPilot(f.env,()=>assert.fail("stopped")));
});
test("callback throws and error is redacted",async()=>{
  const f=makePilotFixture();await assert.rejects(runPilot(f.env,()=>{throw Error("sensitive")}),{message:"REGI032_PILOT_STOPPED"});
  assert.equal(f.state.row.stopped,1);
});
test("read error prevents callback",async()=>{
  const f=makePilotFixture();f.state.errors.read=true;
  assert.equal(await pilotAvailable(f.env),false);await assert.rejects(runPilot(f.env,()=>assert.fail("read failed")));
  assert.equal(f.state.row.stopped,1);
});
test("claim failure closes lease before callback",async()=>{
  const f=makePilotFixture();f.state.errors.claim=true;
  await assert.rejects(runPilot(f.env,()=>assert.fail("claim failed")));assert.equal(f.state.row.stopped,1);
});
test("finish failure prevents result and future calls even if STOP fails",async()=>{
  const f=makePilotFixture();f.state.errors.finish=f.state.errors.stop=true;
  await assert.rejects(runPilot(f.env,ok));assert.equal(f.state.row.used,1);assert.notEqual(f.state.row.nonce,null);
  await assert.rejects(runPilot(f.env,()=>assert.fail("busy")));
});
test("missing row and no automatic initialization",async()=>{
  const f=makePilotFixture();f.state.row=null;assert.equal(await pilotAvailable(f.env),false);
  await assert.rejects(runPilot(f.env,()=>assert.fail("missing")));
  assert.equal(f.state.row,null);
});
test("candidate config and deploy do not provision a lease or approve pilot",async()=>{
  const {readFile}=await import("node:fs/promises");
  const config=await readFile(new URL("./wrangler.toml",import.meta.url),"utf8");
  const deploy=await readFile(new URL("../.github/workflows/deploy-regi-worker.yml",import.meta.url),"utf8");
  assert.doesNotMatch(config,/REGI_CLOUDFLARE_AI_PILOT_APPROVED\s*=\s*"true"/);
  assert.doesNotMatch(config,/REGI_CLOUDFLARE_AI_LEASE_ID\s*=/);
  assert.doesNotMatch(deploy,/regi032-lease-schema|REGI_CLOUDFLARE_AI_LEASE_ID/);
});
