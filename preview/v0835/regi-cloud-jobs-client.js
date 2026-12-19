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
  return Object.freeze({
   list(options){
    options=options===undefined?{}:options;
    if(!options||typeof options!=="object"||Array.isArray(options))throw new Error("invalid_job_list_options");
    const params=new URLSearchParams();
    if(options.limit!==undefined){
     if(!Number.isInteger(options.limit)||options.limit<1||options.limit>100)throw new Error("invalid_job_list_limit");
     params.set("limit",String(options.limit));
    }
    const hasUpdated=options.beforeUpdatedAt!==undefined;
    const hasId=options.beforeJobId!==undefined;
    if(hasUpdated!==hasId)throw new Error("invalid_job_list_cursor");
    if(hasUpdated){
     const updatedAt=String(options.beforeUpdatedAt);
     const jobId=String(options.beforeJobId);
     if(updatedAt.length>40||!Number.isFinite(Date.parse(updatedAt))||!/^[a-f0-9-]{36}$/i.test(jobId))throw new Error("invalid_job_list_cursor");
     params.set("beforeUpdatedAt",updatedAt);
     params.set("beforeJobId",jobId);
    }
    const query=params.toString();
    return request(query?"?"+query:"","GET");
   },
   detail(id){if(!/^[a-f0-9-]{36}$/i.test(String(id)))throw new Error("invalid_job_id");return request("/"+encodeURIComponent(id),"GET");},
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