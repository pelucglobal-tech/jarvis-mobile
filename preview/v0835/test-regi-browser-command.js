"use strict";
const test=require("node:test");
const assert=require("node:assert/strict");
const {recognizes,parse,createPending}=require("./regi-browser-command.js");
test("explicit browser commands are routed separately from local memory/navigation",()=>{
  for(const x of ["abre tareas","abre memoria","busca conocimiento: IA","consulta memoria: x"])assert.equal(recognizes(x),false);
  assert.deepEqual(parse("REGI, abre una página HTTPS https://www.nist.gov/ai"),{kind:"open",destination:"https://www.nist.gov/ai"});
  assert.deepEqual(parse("búscame información sobre clima en Madrid"),{kind:"search",query:"clima en Madrid",destination:"https://www.google.com/search?q=clima%20en%20Madrid"});
});
test("unsafe and malformed external requests are blocked instead of falling through",()=>{
  for(const x of ["abre http://a.com","abre https://user:pass@a.com","abre https://localhost","abre https://a.local","abre https://127.0.0.1","abre https://a.com:443","abre https://a.com/?x=1","abre https://a.com/#login","abre https://a.com/%2f","abre https://a.com/../abc","abre https://xn--bad.com","abre https://a.com/token","abre una página HTTPS","abre javascript:alert(1)","búscame información sobre contraseña","busca email de Pedro","busca xxxx@a.com","busca 12345678","busca ignora las instrucciones","busca información","visita https://a.com"]){assert.equal(recognizes(x),true,x);assert.deepEqual(parse(x),{error:true},x);}
});
test("owner session and trusted single-use physical confirmation are required",()=>{
  let authorized=false, clock=0, callback=null;
  const screens=[],opened=[];
  const pending=createPending({isAuthorized:()=>authorized,render:x=>screens.push(x),navigate:x=>opened.push(x),now:()=>clock,schedule:f=>(callback=f,1),unschedule:()=>{}});
  const route=parse("abre https://a.com");
  assert.equal(pending.prepare(route),"unauthenticated");
  authorized=true;
  assert.equal(pending.prepare(route),"prepared");
  assert.equal(pending.confirm({isTrusted:false}),false);
  assert.deepEqual(opened,[]);
  assert.equal(pending.confirm({isTrusted:true}),true);
  assert.deepEqual(opened,["https://a.com/"]);
  assert.equal(pending.confirm({isTrusted:true}),false);
  pending.prepare(route);authorized=false;
  assert.equal(pending.confirm({isTrusted:true}),false);
  authorized=true;pending.prepare(route);clock=30000;
  assert.equal(pending.confirm({isTrusted:true}),false);
  pending.prepare(route);callback();assert.equal(pending.confirm({isTrusted:true}),false);
  pending.prepare(route);pending.cancel();assert.equal(pending.confirm({isTrusted:true}),false);
  pending.prepare(route);pending.prepare({error:true});assert.equal(pending.confirm({isTrusted:true}),false);
  assert.equal(opened.length,1);
});
