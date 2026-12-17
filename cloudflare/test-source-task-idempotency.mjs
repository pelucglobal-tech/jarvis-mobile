import test from "node:test";
import assert from "node:assert/strict";
import worker from "./worker.js";

const token="r".repeat(48),base="https://regi-api.pelucglobal.workers.dev";
const request=(body)=>new Request(base+"/api/jobs",{method:"POST",headers:{Authorization:"Bearer "+token,"Content-Type":"application/json"},body:JSON.stringify(body)});
function database(){
 const jobs=new Map(),events=[];
 const db={
  prepare(sql){let values=[];const stmt={
   bind(...args){values=args;return stmt;},
   async first(){
    if(sql.includes("json_extract(payload_json, '$.metadata.sourceTaskId')")){
     for(const row of jobs.values()){const payload=JSON.parse(row.payload_json);if(payload.metadata?.sourceTaskId===values[0])return {...row};}
    }
    return null;
   },
   async run(){
    if(sql.startsWith("INSERT INTO regi_jobs")){
     const [job_id,title,scope,approval,payload_json,created_at,updated_at]=values;
     const payload=JSON.parse(payload_json),sourceId=payload.metadata?.sourceTaskId;
     if(sourceId&&[...jobs.values()].some(row=>JSON.parse(row.payload_json).metadata?.sourceTaskId===sourceId))return {success:false,meta:{changes:0}};
     jobs.set(job_id,{job_id,title,scope,status:"queued",approval,payload_json,revision:1,created_at,updated_at});
     return {success:true,meta:{changes:1}};
    }
    if(sql.startsWith("INSERT INTO regi_job_events")){
     const [event_id,job_id,created_at]=values;events.push({event_id,job_id,event_type:"created",created_at});return {success:true,meta:{changes:1}};
    }
    return {success:true,meta:{changes:0}};
   }
  };return stmt;},
  async batch(statements){const snapshot=new Map(jobs),count=events.length;const results=[];for(const stmt of statements){const result=await stmt.run();results.push(result);if(!result.success){jobs.clear();for(const [k,v] of snapshot)jobs.set(k,v);events.splice(count);break;}}return results;}
 };
 return {db,jobs,events};
}
const env=store=>({REGI_OWNER_TOKEN:token,REGI_DB:store.db});
const payload={title:"Analizar oportunidad",scope:"internal",description:"Seguimiento interno",steps:[{id:"s1",title:"Revisar información"}],metadata:{sourceTaskId:"local-task-42"}};

test("duplicate source-task submissions return the existing job without a second event",async()=>{
 const store=database();
 const first=await worker.fetch(request(payload),env(store)),firstBody=await first.json();
 const second=await worker.fetch(request(payload),env(store)),secondBody=await second.json();
 assert.equal(first.status,201);assert.equal(firstBody.duplicate,false);
 assert.equal(second.status,200);assert.equal(secondBody.duplicate,true);
 assert.equal(secondBody.job.id,firstBody.job.id);
 assert.equal(store.jobs.size,1);assert.equal(store.events.length,1);
});

test("sourceTaskId rejects malformed identifiers before storage",async()=>{
 const store=database(),bad={...payload,metadata:{sourceTaskId:"task id with spaces"}};
 const response=await worker.fetch(request(bad),env(store));
 assert.equal(response.status,400);assert.equal((await response.json()).error,"invalid_source_task_id");
 assert.equal(store.jobs.size,0);
});
