(function(root,factory){
 "use strict";
 const api=factory();
 if(typeof module==="object"&&module.exports)module.exports=api;
 if(root)root.REGI_CLOUD_JOBS=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(){
 "use strict";
 const DEFAULT_ENDPOINT="https://regi-api.pelucglobal.workers.dev/api/jobs";
 function createClient(options){
  options=options||{};
  const fetchImpl=options.fetch||(typeof fetch==="function"?fetch.bind(globalThis):null);
  const getToken=options.getToken;
  const endpoint=options.endpoint||DEFAULT_ENDPOINT;
  if(!fetchImpl||typeof getToken!=="function")throw new Error("cloud_jobs_dependencies_missing");
  async function request(path,method,body){
   const token=await getToken();
   if(typeof token!=="string"||token.length<32)throw new Error("owner_session_required");
   const headers={Authorization:"Bearer "+token,Accept:"application/json"};
   const init={method:method||"GET",headers,cache:"no-store",credentials:"omit",redirect:"error"};
   if(body!==undefined){headers["Content-Type"]="application/json";init.body=JSON.stringify(body);}
   const response=await fetchImpl(endpoint+path,init);
   let data;try{data=await response.json();}catch(_){throw new Error("invalid_cloud_jobs_response");}
   if(!response.ok||data?.ok!==true){const error=new Error(data?.message||data?.error||"cloud_jobs_request_failed");error.status=response.status;throw error;}
   return data;
  }
  async function runAgentTeam(jobId){
   if(!/^[a-f0-9-]{36}$/i.test(String(jobId)))throw new Error("invalid_agent_team_request");
   const token=await getToken();
   if(typeof token!=="string"||token.length<32)throw new Error("owner_session_required");
   const teamEndpoint=endpoint.replace(/\/api\/jobs\/?$/,"/api/agents/team-run");
   const response=await fetchImpl(teamEndpoint,{
    method:"POST",
    headers:{Authorization:"Bearer "+token,Accept:"application/json","Content-Type":"application/json"},
    cache:"no-store",credentials:"omit",redirect:"error",
    body:JSON.stringify({jobId})
   });
   let data;try{data=await response.json();}catch(_){throw new Error("invalid_agent_team_response");}
   if(!response.ok||data?.ok!==true){const error=new Error(data?.message||data?.error||"agent_team_run_failed");error.status=response.status;error.code=data?.error;throw error;}
   return data;
  }
  async function runAgent(jobId,agentType){
   if(!/^[a-f0-9-]{36}$/i.test(String(jobId))||!["coordinator","researcher","content","quality"].includes(agentType))throw new Error("invalid_agent_run_request");
   const token=await getToken();
   if(typeof token!=="string"||token.length<32)throw new Error("owner_session_required");
   const agentEndpoint=endpoint.replace(/\/api\/jobs\/?$/,"/api/agents/run");
   const response=await fetchImpl(agentEndpoint,{
    method:"POST",
    headers:{Authorization:"Bearer "+token,Accept:"application/json","Content-Type":"application/json"},
    cache:"no-store",credentials:"omit",redirect:"error",
    body:JSON.stringify({jobId,agentType})
   });
   let data;try{data=await response.json();}catch(_){throw new Error("invalid_agent_response");}
   if(!response.ok||data?.ok!==true){const error=new Error(data?.message||data?.error||"agent_run_failed");error.status=response.status;error.code=data?.error;throw error;}
   return data;
  }
  return Object.freeze({
   runAgent,
   runAgentTeam,
   list(){return request("","GET");},
   detail(id){if(!/^[a-f0-9-]{36}$/i.test(String(id)))throw new Error("invalid_job_id");return request("/"+encodeURIComponent(id),"GET");},
   recover(id){if(!/^[a-f0-9-]{36}$/i.test(String(id)))throw new Error("invalid_job_id");return request("/"+encodeURIComponent(id)+"/recover","POST",{});},
   create(job){
    if(!job||typeof job!=="object"||job.scope!=="internal"||!Array.isArray(job.steps)||!job.steps.length)throw new Error("invalid_internal_job");
    const sourceTaskId=job.metadata?.sourceTaskId;
    if(sourceTaskId!==undefined&&(typeof sourceTaskId!=="string"||!/^[A-Za-z0-9._:-]{1,120}$/.test(sourceTaskId)))throw new Error("invalid_source_task_id");
    const payload={title:String(job.title||"").slice(0,140),description:String(job.description||"").slice(0,1000),scope:"internal",steps:job.steps.map((s,i)=>({id:String(s.id||("step_"+(i+1))).slice(0,60),title:String(s.title||"").slice(0,180)}))};
    if(sourceTaskId)payload.metadata={sourceTaskId};
    return request("","POST",payload);
   },
   control(id,action,expectedRevision){
    if(!/^[a-f0-9-]{36}$/i.test(String(id))||!["pause","resume","cancel","retry"].includes(action)||!Number.isSafeInteger(expectedRevision)||expectedRevision<1)throw new Error("invalid_job_control");
    return request("/"+encodeURIComponent(id)+"/control","POST",{action,expectedRevision});
   }
  });
 }
 return Object.freeze({createClient,DEFAULT_ENDPOINT});
});