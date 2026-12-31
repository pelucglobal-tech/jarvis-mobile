"use strict";
const {test}=require("node:test");
const assert=require("node:assert/strict");
const vm=require("node:vm");
const fs=require("node:fs");
const path=require("node:path");
const source=fs.readFileSync(path.join(__dirname,"sw.js"),"utf8");
const scope="https://example.test/preview/v0835/";
function harness(){
 const handlers={},written=[],installs=[],reads=[];
 let offline=false;
 const cache={
   addAll:async requests=>installs.push(...requests),
   put:async (req,res)=>written.push({url:req.url,text:await res.text()}),
   match:async req=>{reads.push(typeof req==="string"?req:req.url);return new Response("known precached bytes");}
 };
 const ctx={URL,Request,Response,caches:{open:async()=>cache,keys:async()=>[],match:cache.match},
  self:{location:{origin:new URL(scope).origin},registration:{scope},addEventListener:(name,fn)=>handlers[name]=fn,skipWaiting:async()=>{},clients:{claim:async()=>{}}},
  fetch:async req=>{if(offline)throw Error("offline");return new Response("network bytes",{headers:{"Cache-Control":"no-store"}})}};
 vm.runInNewContext(source,ctx);
 return {written,installs,reads,offline:()=>offline=true,
   install:async()=>{let waiting;handlers.install({waitUntil:p=>waiting=p});await waiting;},
   dispatch:async (url,options={})=>{let response;const waits=[];handlers.fetch({request:new Request(new URL(url,scope),options),respondWith:p=>response=p,waitUntil:p=>waits.push(p)});if(!response)return {intercepted:false};const r=await response;await Promise.all(waits);return {intercepted:true,text:await r.text()};}
 };
}
test("arbitrary same-origin GET and query are not intercepted or cached",async()=>{
 const h=harness();
 for(const target of ["./__private_fixture__","./index.html?private=fixture","../../private.html","https://other.example.test/","./icon.svg?nonce=fixture"])assert.deepEqual(await h.dispatch(target),{intercepted:false},target);
 assert.deepEqual(h.written,[]);
});
test("authorization, range and non-GET do not touch static cache",async()=>{
 const h=harness();
 for(const options of [{headers:{Authorization:"Bearer fixture-only"}},{headers:{Range:"bytes=0-1"}},{method:"POST"}])assert.deepEqual(await h.dispatch("./icon.svg",options),{intercepted:false});
 assert.deepEqual(h.written,[]);
});
test("precache only exact known assets using no credentials and no redirects",async()=>{
 const h=harness();await h.install();assert.ok(h.installs.length>25);
 assert.ok(h.installs.every(r=>r instanceof Request&&r.credentials==="omit"&&r.redirect==="error"&&r.url.startsWith(scope)));
 assert.ok(h.installs.some(r=>r.url===scope+"index.html?source=pwa"));
 assert.ok(h.installs.some(r=>r.url===scope+"peluc-emblem.webp.b64"));
});
test("online static response cannot overwrite precache; offline still returns approved cached bytes",async()=>{
 const h=harness();
 assert.deepEqual(await h.dispatch("./icon.svg"),{intercepted:true,text:"network bytes"});
 assert.deepEqual(h.written,[]);
 h.offline();
 assert.deepEqual(await h.dispatch("./index.html?source=pwa"),{intercepted:true,text:"known precached bytes"});
 assert.deepEqual(h.reads,[scope+"index.html?source=pwa"]);
});
