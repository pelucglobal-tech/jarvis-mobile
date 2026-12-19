import test from "node:test";
import assert from "node:assert/strict";
import { createRequire } from "node:module";
const require=createRequire(import.meta.url);
const {createClient}=require("./regi-cloud-jobs-client.js");
const token="s".repeat(48);
function response(body,status=200){return {ok:status>=200&&status<300,status,json:async()=>body};}
test("lists cloud jobs with a temporary owner session and no persistent token handling",async()=>{
 let seen;
 const client=createClient({getToken:async()=>token,fetch:async(url,init)=>{seen={url,init};return response({ok:true,jobs:[]});}});
 const result=await client.list();
 assert.deepEqual(result.jobs,[]);
 assert.equal(seen.init.headers.Authorization,"Bearer "+token);
 assert.equal(seen.init.cache,"no-store");
 assert.equal(seen.init.credentials,"omit");
 assert.equal(seen.init.method,"GET");
});
test("supports bounded cloud queue pagination cursors",async()=>{
 let seenUrl;
 const client=createClient({getToken:async()=>token,fetch:async(url)=>{seenUrl=url;return response({ok:true,jobs:[],hasMore:true,nextCursor:{beforeUpdatedAt:"2026-12-17T10:00:00.000Z",beforeJobId:"00000000-0000-4000-8000-000000000001"}});}});
 const result=await client.list({limit:25,beforeUpdatedAt:"2026-12-17T10:00:00.000Z",beforeJobId:"00000000-0000-4000-8000-000000000001"});
 assert.match(seenUrl,/limit=25/);assert.match(seenUrl,/beforeUpdatedAt=/);assert.match(seenUrl,/beforeJobId=/);
 assert.equal(result.hasMore,true);
});

test("creates only internal jobs with normalized step fields",async()=>{
 let payload;
 const client=createClient({getToken:async()=>token,fetch:async(url,init)=>{payload=JSON.parse(init.body);return response({ok:true,job:{id:"00000000-0000-4000-8000-000000000001"}} ,201);}});
 await client.create({title:"Investigar",description:"Interno",scope:"internal",metadata:{sourceTaskId:"local-task-42"},steps:[{id:"s1",title:"Consultar fuentes"}]});
 assert.equal(payload.scope,"internal");
 assert.deepEqual(payload.steps,[{id:"s1",title:"Consultar fuentes"}]);
 assert.deepEqual(payload.metadata,{sourceTaskId:"local-task-42"});
});
test("rejects malformed source task identifiers before network access",()=>{
 const client=createClient({getToken:async()=>token,fetch:async()=>{throw new Error("must_not_fetch");}});
 assert.throws(()=>client.create({title:"Task",scope:"internal",metadata:{sourceTaskId:"bad id"},steps:[{title:"Step"}]}),/invalid_source_task_id/);
});

test("sends revision-checked owner controls only from the allowlist",async()=>{
 let payload,url;
 const client=createClient({getToken:async()=>token,fetch:async(u,init)=>{url=u;payload=JSON.parse(init.body);return response({ok:true,status:"paused",revision:2});}});
 await client.control("00000000-0000-4000-8000-000000000001","pause",1);
 assert.match(url,/\/control$/);
 assert.deepEqual(payload,{action:"pause",expectedRevision:1});
 assert.throws(()=>client.control("00000000-0000-4000-8000-000000000001","execute",1),/invalid_job_control/);
});
test("rejects failed authentication and stale API responses",async()=>{
 const client=createClient({getToken:async()=>"short",fetch:async()=>{throw new Error("must_not_fetch");}});
 await assert.rejects(client.list(),/owner_session_required/);
 const failing=createClient({getToken:async()=>token,fetch:async()=>response({ok:false,error:"job_revision_conflict"},409)});
 await assert.rejects(failing.list(),/job_revision_conflict/);
});

test("rejects invalid cloud queue pagination limits before network access",()=>{
 let calls=0;
 const client=createClient({getToken:async()=>token,fetch:async()=>{calls++;throw new Error("must_not_fetch");}});
 for(const limit of [0,-1,101,1.5,"25",NaN]){
  assert.throws(()=>client.list({limit}),/invalid_job_list_limit/);
 }
 assert.equal(calls,0);
});

test("rejects incomplete or malformed cloud queue cursors before network access",()=>{
 let calls=0;
 const client=createClient({getToken:async()=>token,fetch:async()=>{calls++;throw new Error("must_not_fetch");}});
 assert.throws(()=>client.list({beforeUpdatedAt:"2026-12-17T10:00:00.000Z"}),/invalid_job_list_cursor/);
 assert.throws(()=>client.list({beforeJobId:"00000000-0000-4000-8000-000000000001"}),/invalid_job_list_cursor/);
 assert.throws(()=>client.list({beforeUpdatedAt:"not-a-date",beforeJobId:"00000000-0000-4000-8000-000000000001"}),/invalid_job_list_cursor/);
 assert.throws(()=>client.list({beforeUpdatedAt:"2026-12-17T10:00:00.000Z",beforeJobId:"bad-id"}),/invalid_job_list_cursor/);
 assert.equal(calls,0);
});
