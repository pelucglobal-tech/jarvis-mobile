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

test("runs only a fixed internal agent role through the authenticated agent endpoint",async()=>{
 let seen;
 const client=createClient({getToken:async()=>token,fetch:async(url,init)=>{seen={url,init};return response({ok:true,job:{status:"completed"},draft:"Borrador interno"});}});
 const result=await client.runAgent("00000000-0000-4000-8000-000000000001","content");
 assert.equal(result.draft,"Borrador interno");
 assert.match(seen.url,/\/api\/agents\/run$/);
 assert.equal(seen.init.method,"POST");
 assert.equal(seen.init.cache,"no-store");
 assert.equal(seen.init.headers.Authorization,"Bearer "+token);
 assert.deepEqual(JSON.parse(seen.init.body),{jobId:"00000000-0000-4000-8000-000000000001",agentType:"content"});
});

test("surfaces the production zero-cost lock without retrying or hiding the API error",async()=>{
 const client=createClient({getToken:async()=>token,fetch:async()=>response({ok:false,error:"agent_execution_locked",message:"Cuota gratuita no verificada."},423)});
 await assert.rejects(client.runAgent("00000000-0000-4000-8000-000000000001","researcher"),error=>error.status===423&&error.code==="agent_execution_locked"&&/Cuota gratuita/.test(error.message));
});

test("rejects unknown agent roles before network access",async()=>{
 const client=createClient({getToken:async()=>token,fetch:async()=>{throw new Error("must_not_fetch");}});
 await assert.rejects(client.runAgent("00000000-0000-4000-8000-000000000001","publisher"),/invalid_agent_run_request/);
});


test("runs the fixed four-role local team through the authenticated team endpoint",async()=>{
 let seen;
 const client=createClient({getToken:async()=>token,fetch:async(url,init)=>{seen={url,init};return response({ok:true,agents:["coordinator","researcher","content","quality"],mode:"offline_rules",providerCalls:0,externalActions:false});}});
 const result=await client.runAgentTeam("00000000-0000-4000-8000-000000000001");
 assert.deepEqual(result.agents,["coordinator","researcher","content","quality"]);
 assert.equal(result.mode,"offline_rules");
 assert.equal(result.providerCalls,0);
 assert.match(seen.url,/\/api\/agents\/team-run$/);
 assert.equal(seen.init.method,"POST");
 assert.equal(seen.init.cache,"no-store");
 assert.equal(seen.init.headers.Authorization,"Bearer "+token);
 assert.deepEqual(JSON.parse(seen.init.body),{jobId:"00000000-0000-4000-8000-000000000001"});
});

test("rejects malformed team jobs before network access",async()=>{
 const client=createClient({getToken:async()=>token,fetch:async()=>{throw new Error("must_not_fetch");}});
 await assert.rejects(client.runAgentTeam("not-a-job"),/invalid_agent_team_request/);
});


test("recovers a stale job only through the authenticated owner recovery endpoint",async()=>{
 let seen;
 const client=createClient({getToken:async()=>token,fetch:async(url,init)=>{seen={url,init};return response({ok:true,status:"paused",automaticRetry:false});}});
 const result=await client.recover("00000000-0000-4000-8000-000000000001");
 assert.equal(result.automaticRetry,false);
 assert.match(seen.url,/\/00000000-0000-4000-8000-000000000001\/recover$/);
 assert.equal(seen.init.method,"POST");
 assert.equal(seen.init.headers.Authorization,"Bearer "+token);
 assert.deepEqual(JSON.parse(seen.init.body),{});
});

test("rejects malformed recovery job identifiers before network access",()=>{
 const client=createClient({getToken:async()=>token,fetch:async()=>{throw new Error("must_not_fetch");}});
 assert.throws(()=>client.recover("not-a-job"),/invalid_job_id/);
});
