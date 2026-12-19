(function(root,factory){
 "use strict";
 const api=factory();
 if(typeof module==="object"&&module.exports)module.exports=api;
 if(root)root.REGI_AI_JOB_RUNNER=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(){
 "use strict";
 const DEFAULT_ENDPOINT="https://regi-api.pelucglobal.workers.dev/api/ai/chat";
 const MAX_STEPS_PER_RUN=5,MAX_PROMPT_CHARS=8000,MAX_OUTPUT_CHARS=2000;
 const SENSITIVE=/(?:api[_ -]?key|access[_ -]?token|refresh[_ -]?token|password|passwd|secret|private[_ -]?key)\s*[:=]\s*\S+/i;
 function createRunner(options){
  options=options||{};
  const engine=options.engine;
  const getSession=options.getSession;
  const fetchImpl=options.fetch||(typeof fetch==="function"?fetch.bind(globalThis):null);
  const endpoint=options.endpoint||DEFAULT_ENDPOINT;
  const maxSteps=Math.min(MAX_STEPS_PER_RUN,Math.max(1,Number(options.maxSteps)||MAX_STEPS_PER_RUN));
  const zeroCostConfirmed=options.zeroCostConfirmed===true;
  if(!engine||!getSession||!fetchImpl)throw new Error("runner_dependencies_missing");
  const active=new Set();
  async function ask(prompt){
   let token=await getSession(false);
   for(let attempt=0;attempt<2;attempt++){
    if(typeof token!=="string"||token.length<32||token.length>4096)throw new Error("owner_session_invalid");
    const response=await fetchImpl(endpoint,{method:"POST",headers:{"Authorization":"Bearer "+token,"Content-Type":"application/json","Accept":"application/json"},cache:"no-store",credentials:"omit",redirect:"error",body:JSON.stringify({provider:"gemini",message:prompt})});
    let data;try{data=await response.json();}catch(_){throw new Error("invalid_ai_response");}
    if(response.status===401&&attempt===0){token=await getSession(true);continue;}
    if(!response.ok||data?.ok!==true)throw new Error(data?.message||data?.error||"ai_request_failed");
    const output=String(data.result?.text||"").trim().slice(0,MAX_OUTPUT_CHARS);
    if(!output)throw new Error("ai_empty_output");
    if(SENSITIVE.test(output))throw new Error("sensitive_ai_output_blocked");
    return output;
   }
   throw new Error("owner_session_expired");
  }
  function buildPrompt(job,step,completed){
   const parts=[job.title,job.description,step.title,...completed.map((x,i)=>"Resultado del paso "+(i+1)+": "+x.output)].join("\n\n");
   if(parts.length>MAX_PROMPT_CHARS||SENSITIVE.test(parts))throw new Error("sensitive_or_oversized_task_blocked");
   return [
    "Eres REGI, asistente interno de PELUC GLOBAL GROUP. Realiza únicamente análisis, planificación, redacción o revisión intelectual dentro de esta solicitud.",
    "REGLAS OBLIGATORIAS: no navegues ni afirmes haber consultado Internet; no inventes fuentes ni datos; no envíes mensajes, no contactes personas, no publiques, no compres, no gastes dinero, no contrates, no aceptes compromisos, no modifiques sistemas ni ejecutes código. No solicites ni reveles credenciales. Si faltan datos, indícalo claramente. Distingue hechos aportados, inferencias y propuestas.",
    "La salida será un borrador de trabajo para revisión del propietario. No declares verificada una afirmación que no puedas comprobar.",
    "Tarea: "+job.title,
    "Descripción: "+job.description,
    "Paso actual: "+step.title,
    completed.length?"Contexto de pasos anteriores:\n"+completed.map((x,i)=>"Paso "+(i+1)+": "+x.output).join("\n\n"):"",
    "Responde en español, de forma estructurada y concreta, con límites y dudas explícitos. Máximo 1800 caracteres."
   ].filter(Boolean).join("\n\n").slice(0,MAX_PROMPT_CHARS);
  }
  async function run(jobId){
   if(!zeroCostConfirmed)throw new Error("zero_cost_provider_not_verified");
   if(active.has(jobId))throw new Error("job_already_running");
   active.add(jobId);
   try{
    let job=engine.get(jobId);
    if(!job)throw new Error("job_not_found");
    if(job.scope!=="internal")throw new Error("external_job_execution_blocked");
    if(!["queued","paused"].includes(job.status))throw new Error("job_not_runnable");
    if(job.steps.some(s=>s.status==="failed"))throw new Error("failed_step_requires_owner_review");
    engine.start(jobId);
    let processed=0;
    while(processed<maxSteps){
     job=engine.get(jobId);
     if(job.status!=="running")break;
     if(job.steps.every(s=>s.status==="completed"))break;
     const step=engine.claimNextStep(jobId);
     try{
      const previous=job.steps.filter(s=>s.status==="completed");
      const prompt=buildPrompt(job,step,previous);
      const output=await ask(prompt);
      engine.completeStep(jobId,step.id,{output,evidence:"Borrador generado por Gemini; no se ha consultado Internet. Revisión del propietario pendiente."});
      processed++;
     }catch(error){
      const current=engine.get(jobId);
      const activeStep=current?.steps.find(s=>s.id===step.id);
      if(activeStep?.status==="running")engine.failStep(jobId,step.id,String(error.message||error));
      const after=engine.get(jobId);
      if(after?.status==="running")engine.pause(jobId,"Interrumpido por error; requiere revisión antes de continuar.");
      throw error;
     }
    }
    job=engine.get(jobId);
    // If the per-run step budget is exhausted, persist a resumable paused state.
    // Leaving the job as "running" with no active step would strand it after a bounded run.
    if(job.status==="running"&&!job.steps.every(s=>s.status==="completed")){
     engine.pause(jobId,"Límite de pasos por ejecución alcanzado; continúa pausado hasta que el propietario reanude.");
     job=engine.get(jobId);
    }
    return {job,processed,reviewRequired:true,note:"Contenido generado por IA; no verificado externamente. Requiere revisión del propietario."};
   }finally{active.delete(jobId);}
  }
  return Object.freeze({run,maxStepsPerRun:maxSteps});
 }
 return Object.freeze({createRunner,MAX_STEPS_PER_RUN});
});