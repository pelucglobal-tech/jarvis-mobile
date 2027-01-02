import test from "node:test";
import assert from "node:assert/strict";
import { createFixtureControl } from "./regi075_control.mjs";
const offer = {action:"fixture.note.preview",label:"fixture-note-a"};
const ack = "FIXTURE_PREVIEW_ONLY";
const fixture = (ttlMs=30000) => {let now=100;const gate=createFixtureControl({clock:()=>now,ttlMs});return {gate,set:(t)=>{now=t;}};};
test("synthetic confirmed one-shot preview, never execution or permissions",()=>{
 const {gate}=fixture(), p=gate.propose(offer);
 assert.equal(p.identityVerified,false);assert.throws(()=>gate.preview(p.id),/BLOCKED/);
 assert.equal(gate.confirm(p.id,ack).state,"confirmed");assert.throws(()=>gate.confirm(p.id,ack),/BLOCKED/);
 assert.deepEqual(gate.preview(p.id),{id:p.id,action:offer.action,label:offer.label,state:"consumed",
  result:"synthetic-preview",simulated:true,executed:false,identityVerified:false,permissionsGranted:false});
 assert.throws(()=>gate.preview(p.id),/BLOCKED/);assert.equal(gate.execute,undefined);
});
for (const action of ["delete","spend","external","production","shell.exec","demo.nota.borrar","fixture.note.delete"])
 test("forbidden action "+action,()=>assert.throws(()=>fixture().gate.propose({...offer,action}),/INVALID/));
test("only fixed synthetic labels accepted",()=>{
 const {gate}=fixture();
 for(const label of ["personal narrative",null,["fixture-note-a"],{toString(){assert.fail("coercion")}}])
  assert.throws(()=>gate.propose({...offer,label}),/INVALID/);
});
test("reject nonplain, inherited, extra and nonenumerable properties",()=>{
 const {gate}=fixture();
 for(const v of [null,[],Object.create(offer),{...offer,extra:1},
  Object.defineProperty({...offer},"label",{enumerable:false}),{...offer,[Symbol("extra")]:1}])
  assert.throws(()=>gate.propose(v),/INVALID/);
 assert.equal(gate.propose(Object.assign(Object.create(null),offer)).state,"proposed");
});
test("accessors and proxies are not evaluated",()=>{
 let effects=0; const {gate}=fixture();
 const a={action:offer.action,get label(){effects++;return offer.label;}};
 assert.throws(()=>gate.propose(a),/INVALID/);
 const p=new Proxy(offer,{get(){effects++;},ownKeys(){effects++;return [];},getPrototypeOf(){effects++;return null;}});
 assert.throws(()=>gate.propose(p),/INVALID/);assert.equal(effects,0);
});
test("primitive confirmation only, no coercion or nested state changes",()=>{
 const {gate}=fixture(), p=gate.propose(offer);let effects=0;
 const v={toString(){effects++;return ack;},valueOf(){effects++;return ack;}};
 assert.throws(()=>gate.confirm(p.id,v),/INVALID/);assert.throws(()=>gate.confirm(v,ack),/INVALID/);
 assert.equal(effects,0);assert.equal(gate.status().state,"proposed");
});
test("confirmation must bind current ID; one pending proposal",()=>{
 const {gate}=fixture(), p=gate.propose(offer);
 assert.throws(()=>gate.propose(offer),/BLOCKED/);assert.throws(()=>gate.confirm("fixture-2",ack),/BLOCKED/);
 gate.cancel(p.id);const q=gate.propose(offer);assert.throws(()=>gate.confirm(p.id,ack),/BLOCKED/);
 assert.equal(gate.confirm(q.id,ack).id,q.id);
});
test("cancel confirmed proposal and revoke permanently",()=>{
 const {gate}=fixture(), p=gate.propose(offer);
 gate.confirm(p.id,ack);gate.cancel(p.id);assert.throws(()=>gate.preview(p.id),/BLOCKED/);
 gate.revoke();assert.equal(gate.status().state,"closed");assert.throws(()=>gate.propose(offer),/BLOCKED/);
});
test("expires before and after confirmation including boundary",()=>{
 const f=fixture(10), p=f.gate.propose(offer);f.set(110);assert.throws(()=>f.gate.confirm(p.id,ack),/BLOCKED/);
 const q=f.gate.propose(offer);f.gate.confirm(q.id,ack);f.set(120);assert.throws(()=>f.gate.preview(q.id),/BLOCKED/);
});
for(const ttlMs of [NaN,Infinity,-1,0,30001,true,"30000",null])
 test("invalid lifetime "+String(ttlMs),()=>assert.throws(()=>createFixtureControl({ttlMs}),/INVALID/));
for(const invalidTime of [NaN,Infinity,-1,Number.MAX_SAFE_INTEGER,"100",99])
 test("invalid or regressed clock "+String(invalidTime),()=>{
  const f=fixture(),p=f.gate.propose(offer);f.set(invalidTime);
  assert.throws(()=>f.gate.confirm(p.id,ack),/BLOCKED/);f.set(100);
  assert.equal(f.gate.status().state,"closed");assert.throws(()=>f.gate.propose(offer),/BLOCKED/);
 });
test("clock throws fail closed",()=>{
 const gate=createFixtureControl({clock:()=>{throw Error("fixture");}});
 assert.throws(()=>gate.propose(offer),/BLOCKED/);assert.equal(gate.status().state,"closed");
});
test("reentry in test clock poisons outer transition even if caught",()=>{
 let gate;gate=createFixtureControl({clock:()=>{try{gate.status();}catch{}return 100;}});
 assert.throws(()=>gate.propose(offer),/BLOCKED/);assert.equal(gate.status().state,"closed");
});
test("configuration cannot use accessor or proxy clock",()=>{
 let effects=0;assert.throws(()=>createFixtureControl({get clock(){effects++;return ()=>100;}}),/INVALID/);
 assert.throws(()=>createFixtureControl({clock:new Proxy(()=>100,{apply(){effects++;}})}),/INVALID/);
 assert.throws(()=>createFixtureControl({clock:null}),/INVALID/);assert.equal(effects,0);
});
test("bounded proposals and no retained action queue",()=>{
 const {gate}=fixture();for(let i=0;i<16;i++){const p=gate.propose(offer);gate.cancel(p.id);}
 assert.equal(gate.status().proposalCount,16);assert.throws(()=>gate.propose(offer),/BLOCKED/);
});
