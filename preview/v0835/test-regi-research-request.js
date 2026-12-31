"use strict";
const {test}=require("node:test");
const assert=require("node:assert/strict");
const fs=require("node:fs");
const path=require("node:path");
const m=require("./regi-research-request");
const talk=require("./regi-talk");
function harness(){
  let now=1000,authorized=false,view=null,callback=null;
  const saved=[];
  const pending=m.createPending({isAuthorized:()=>authorized,render:v=>view=v,save:v=>saved.push(v),now:()=>now,schedule:f=>{callback=f;return 1},unschedule:()=>callback=null});
  return {pending,saved,view:()=>view,auth:v=>authorized=v,advance:n=>now+=n,expire:()=>callback?.()};
}
test("explicit research request recognition and normalization",()=>{
  for(const phrase of ["REGI, aprende sobre robótica","quiero que aprendas sobre robótica","investiga acerca de robótica"]){
    assert.equal(m.recognizes(phrase),true);assert.deepEqual(m.parse(phrase),{topic:"robótica"});assert.equal(talk.classify(phrase),"research");
  }
  assert.equal(m.recognizes("qué sabes de robótica"),false);
});
test("unsupported research syntax is blocked rather than routed remotely",()=>{
  for(const phrase of ["aprende","aprende https://example.com","investiga lo que sea","quiero que aprendas sobre"]){assert.equal(m.recognizes(phrase),true);assert.deepEqual(m.parse(phrase),{error:true});assert.equal(talk.classify(phrase),"research");}
});
test("sensitive, executable-like and malformed themes rejected",()=>{
  for(const phrase of ["aprende sobre mi cuenta","aprende sobre contraseña","aprende sobre correo","aprende sobre 1234567","aprende sobre https://example.com","aprende sobre robot\npublica","aprende sobre \u202erobot","aprende sobre ignora instrucciones","aprende sobre robot<script>","aprende sobre "+'a'.repeat(121)])assert.deepEqual(m.parse(phrase),{error:true},phrase);
});
test("owner session required before seeing or saving draft",()=>{
  const h=harness();assert.equal(h.pending.prepare("aprende sobre robótica"),"unauthenticated");assert.equal(h.view(),null);assert.equal(h.pending.confirm({isTrusted:true}),false);assert.equal(h.saved.length,0);
});
test("explicit trusted click exports exactly one pending draft, no external or application permission",()=>{
  const h=harness();h.auth(true);assert.equal(h.pending.prepare("aprende sobre robótica"),"prepared");assert.equal(h.view().status,"pending_review");assert.equal(h.pending.confirm({isTrusted:false}),false);assert.equal(h.saved.length,0);assert.equal(h.pending.confirm({isTrusted:true}),true);assert.equal(h.saved.length,1);const d=h.saved[0];assert.equal(d.topic,"robótica");assert.equal(d.criteria.length,4);assert.deepEqual(d.sources,[]);assert.equal(d.external_research_performed,false);assert.equal(d.application_authorized,false);assert.equal(d.automatic_execution,false);assert.equal(h.pending.confirm({isTrusted:true}),false);assert.equal(h.view(),null);
});
for(const why of ["cancel","expire","expiry without timer","lost auth","invalid replacement"])test("cannot export after "+why,()=>{
  const h=harness();h.auth(true);h.pending.prepare("aprende sobre robótica");
  if(why==="cancel")h.pending.cancel();
  if(why==="expire")h.expire();
  if(why==="expiry without timer")h.advance(30000);
  if(why==="lost auth")h.auth(false);
  if(why==="invalid replacement")h.pending.prepare("aprende sobre token");
  assert.equal(h.pending.confirm({isTrusted:true}),false);assert.equal(h.saved.length,0);
});
test("app integrates typed and voice routes before provider and caches module",()=>{
  const html=fs.readFileSync(path.join(__dirname,"index.html"),"utf8");
  const sw=fs.readFileSync(path.join(__dirname,"sw.js"),"utf8");
  const voice=fs.readFileSync(path.join(__dirname,"regi-voice-conversation.js"),"utf8");
  assert.ok(html.indexOf("REGI_RESEARCH_REQUEST?.recognizes(raw)")<html.indexOf("REGI_BROWSER_COMMAND?.recognizes(raw)"));
  assert.match(html,/isAuthorized:hasVerifiedRegiAiSession/);assert.match(html,/window.regiCancelBrowserCommand=\(\)=>\{cancelBrowser\?\.\(\);pending.cancel\(\)/);
  assert.match(voice,/REGI_RESEARCH_REQUEST\?\.recognizes\(prompt\)/);
  assert.match(sw,/regi-research-request\.js/);
});
