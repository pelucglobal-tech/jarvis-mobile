(function(root){
 "use strict";
 if(!root||!root.document)return;
 const SOURCE_KEY="peluc_jarvis_tasks_v03",API="https://regi-api.pelucglobal.workers.dev/api/jobs";
 const byId=id=>root.document.getElementById(id);
 const esc=v=>String(v==null?"":v).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
 const labels={queued:"En cola · no ejecutándose",paused:"Pausado",running:"En ejecución",blocked:"Bloqueado",failed:"Fallido",completed:"Completado",cancelled:"Cancelado"};
 function client(){
  if(!root.REGI_CLOUD_JOBS||typeof root.getRegiAiSession!=="function")throw new Error("La sesión segura de REGI no está disponible. Inicia sesión en Conexiones.");
  return root.REGI_CLOUD_JOBS.createClient({endpoint:API,getToken:()=>root.getRegiAiSession()});
 }
 function tasks(){
  let data=[];try{data=JSON.parse(root.localStorage.getItem(SOURCE_KEY)||"[]");}catch(_){throw new Error("No se pudieron leer las tareas locales.");}
  return Array.isArray(data)?data:[];
 }
 function status(message){const el=byId("regiCloudJobsStatus");if(el)el.textContent=message;}
 function init(){
  const anchor=byId("regiSupervisedQueue");if(!anchor||byId("regiCloudJobsPanel"))return;
  const panel=root.document.createElement("section");panel.className="item";panel.id="regiCloudJobsPanel";
  panel.innerHTML='<strong>Cola persistente en la nube</strong><p class="small">Trabajos internos guardados en D1. La ejecución manual usa el modo que confirme el servidor: reglas locales o Workers AI si está habilitado y autorizado. Gemini y las acciones externas permanecen bloqueados. Requiere sesión autenticada del propietario.</p><label for="regiCloudJobsTask">Crear trabajo interno desde una tarea local</label><select id="regiCloudJobsTask"><option value="">Selecciona una tarea pendiente</option></select><div class="actions"><button type="button" class="primary" data-cloud-jobs="create">Guardar en la nube</button><button type="button" class="secondary" data-cloud-jobs="refresh">Actualizar cola</button></div><p id="regiCloudJobsStatus" class="small" aria-live="polite">Aún no se ha consultado la cola remota.</p><div id="regiCloudJobsList"></div>';
  anchor.insertAdjacentElement("afterend",panel);panel.addEventListener("click",handle);root.addEventListener("storage",e=>{if(e.key===SOURCE_KEY)fillTasks();});fillTasks();refresh();
 }
 function fillTasks(){
  const select=byId("regiCloudJobsTask");if(!select)return;
  const previous=select.value;
  const available=tasks().filter(t=>t&&t.id&&(t.text||t.title)&&!(root.REGI_JOB_TASK_BRIDGE&&root.REGI_JOB_TASK_BRIDGE.isCompleted(t)));
  select.innerHTML='<option value="">Selecciona una tarea pendiente</option>'+available.map(t=>'<option value="'+esc(t.id)+'">'+esc(t.text)+'</option>').join("");
  if(available.some(t=>String(t.id)===previous))select.value=previous;
 }
 function render(jobs){
  const host=byId("regiCloudJobsList");if(!host)return;
  if(!jobs.length){host.innerHTML='<p class="small">La cola remota está vacía.</p>';return;}
  host.innerHTML=jobs.map(job=>{
   const id=esc(job.job_id),revision=Number(job.revision);
   const updatedAt=Date.parse(job.updated_at||"");
   const staleRunning=job.status==="running"&&job.scope==="internal"&&Number.isFinite(updatedAt)&&(Date.now()-updatedAt)>=300000;
   let actions="";
   if(job.status==="queued")actions+='<button type="button" class="secondary" data-cloud-jobs="pause" data-id="'+id+'" data-revision="'+revision+'">Pausar</button>';
   if(staleRunning)actions+='<button type="button" class="secondary" data-cloud-jobs="recover" data-id="'+id+'">Recuperar tarea bloqueada</button><p class="small">Sin actividad durante al menos cinco minutos. La recuperación solo la pausa y registra el evento; nunca la reejecuta automáticamente.</p>';
   else if(job.status==="running")actions+='<p class="small">En ejecución reciente. La recuperación manual aparecerá si supera cinco minutos sin actualización.</p>';
   if(job.status==="queued"&&job.scope==="internal")actions+='<div class="actions"><select id="regiCloudAgentType_'+id+'" aria-label="Agente IA"><option value="coordinator">Coordinador</option><option value="researcher">Investigación</option><option value="content">Contenido</option><option value="quality">Calidad</option></select><button type="button" class="primary" data-cloud-jobs="run-agent" data-id="'+id+'">Ejecutar agente interno</button></div><p class="small">El servidor selecciona el modo permitido (reglas locales o Workers AI autorizado). No llama a Gemini ni publica contenido.</p>';
   if(job.status==="queued"&&job.scope==="internal")actions+='<button type="button" class="primary" data-cloud-jobs="run-team" data-id="'+id+'">Ejecutar equipo de 4 agentes</button><p class="small">Coordinación, investigación, contenido y calidad. El servidor informa del proveedor realmente utilizado; Gemini y acciones externas permanecen bloqueados.</p>';
   if(job.status==="paused")actions+='<button type="button" class="primary" data-cloud-jobs="resume" data-id="'+id+'" data-revision="'+revision+'">Reanudar</button>';
   if(job.status==="failed")actions+='<button type="button" class="secondary" data-cloud-jobs="retry" data-id="'+id+'" data-revision="'+revision+'">Reintentar</button>';
   if(["queued","paused","blocked","failed"].includes(job.status))actions+='<button type="button" class="secondary" data-cloud-jobs="cancel" data-id="'+id+'" data-revision="'+revision+'">Cancelar</button>';
   return '<article class="item" style="margin-top:8px"><strong>'+esc(job.title)+'</strong><p class="small">'+esc(labels[job.status]||job.status)+' · '+esc(job.scope)+' · revisión '+revision+'</p><button type="button" class="secondary" data-cloud-jobs="detail" data-id="'+id+'">Ver historial y pasos</button><div class="actions">'+actions+'</div><div class="small" id="regiCloudJobDetail_'+id+'"></div></article>';
  }).join("");
 }
 async function refresh(){
  try{const data=await client().list();render(data.jobs||[]);status("Cola actualizada desde la nube · "+(data.jobs||[]).length+" trabajos.");}
  catch(e){status("No se pudo consultar la cola: "+String(e.message||e).slice(0,180));}
 }
 async function handle(event){
  const button=event.target.closest("button[data-cloud-jobs]");if(!button)return;
  const action=button.dataset.cloudJobs;button.disabled=true;
  try{
   if(action==="refresh"){await refresh();return;}
   if(action==="create"){
    const id=byId("regiCloudJobsTask")?.value;if(!id)throw new Error("Selecciona una tarea pendiente.");
    const task=tasks().find(t=>String(t.id)===String(id));if(!task)throw new Error("La tarea local ya no existe.");
    const input=root.REGI_JOB_TASK_BRIDGE.toJobInput(task);
    input.metadata={sourceTaskId:String(task.id)};
    const result=await client().create(input);
    status(result.duplicate
      ?"Esta tarea ya estaba guardada en la nube. No se creó un duplicado. ID: "+result.job.id
      :"Trabajo guardado en la cola persistente. Estado: en cola; no se ha ejecutado. ID: "+result.job.id);
    await refresh();return;
   }
   const id=button.dataset.id;
   if(action==="run-agent"){
    const agentType=byId("regiCloudAgentType_"+id)?.value;
    if(!agentType)throw new Error("Selecciona un agente.");
    status("Solicitando ejecución interna al agente "+agentType+"…");
    const result=await client().runAgent(id,agentType);
    status("Agente "+agentType+" terminó el borrador · modo "+String(result.mode||"no informado")+" · llamadas al proveedor "+Number(result.providerCalls||0)+". Resultado guardado para revisión.");
    await refresh();return;
   }
   if(action==="run-team"){
    if(!root.confirm("¿Ejecutar los cuatro roles internos sobre esta tarea? El servidor seleccionará el modo permitido y devolverá el proveedor y las llamadas realizadas. No se permiten Gemini, acciones externas ni publicaciones. Los cuatro borradores quedarán pendientes de tu revisión."))return;
    status("Ejecutando equipo interno: coordinación, investigación, contenido y calidad…");
    const result=await client().runAgentTeam(id);
    status("Equipo completado: "+(result.agents||[]).length+" agentes · modo "+String(result.mode||"no informado")+" · llamadas al proveedor "+Number(result.providerCalls||0)+". Revisa los cuatro resultados.");
    await refresh();return;
   }

   if(action==="detail"){
    const data=await client().detail(id),job=data.job,host=byId("regiCloudJobDetail_"+id);
    if(host){const steps=job.payload?.steps||[];const events=job.events||[];const agent=job.payload?.agentExecution;host.innerHTML='<p>Descripción: '+esc(job.payload?.description||"Sin descripción")+'</p><p>Pasos: '+steps.map(s=>esc(s.title)+" ("+esc(s.status)+")").join(" · ")+'</p>'+(agent?'<p><strong>Borrador del agente '+esc(agent.agentType)+' · '+esc(agent.model)+' · '+esc(agent.mode||'gemini')+'</strong></p><pre class="small" style="white-space:pre-wrap">'+esc(agent.text)+'</pre>':"")+(Array.isArray(job.payload?.agentExecutions)?job.payload.agentExecutions.map(a=>'<p><strong>'+esc(a.agentType)+' · '+esc(a.model)+' · '+esc(a.mode)+'</strong></p><pre class="small" style="white-space:pre-wrap">'+esc(a.text)+'</pre>').join(''):"")+'<p>Historial: '+events.map(e=>esc(e.event_type)+" · "+esc(e.created_at)).join(" | ")+'</p>';}
    status("Detalle e historial cargados desde D1.");return;
   }
   if(action==="recover"){
    if(!root.confirm("¿Recuperar esta tarea interna sin actividad durante al menos cinco minutos? Se pausará y quedará registrada para revisión. No se volverá a ejecutar automáticamente."))return;
    const result=await client().recover(id);
    status("Tarea recuperada y pausada · "+String(result.status||"paused")+". No se ha reejecutado.");await refresh();return;
   }
   const revision=Number(button.dataset.revision);
   if(action==="cancel"&&!root.confirm("¿Cancelar este trabajo de la nube? La operación no borra la tarea original."))return;
   if(action==="retry"&&!root.confirm("¿Reintentar este trabajo fallido? Solo se cambia su estado a en cola; no se inicia su ejecución."))return;
   const result=await client().control(id,action,revision);
   status("Control registrado: "+action+". Nuevo estado: "+result.status+". No se ha iniciado ninguna ejecución.");await refresh();
  }catch(e){status("No se pudo completar la operación: "+String(e.message||e).slice(0,180));if(e.status===409)status("La revisión cambió en otro dispositivo. Actualiza la cola antes de volver a intentarlo.");}
  finally{button.disabled=false;}
 }
 if(root.document.readyState==="loading")root.document.addEventListener("DOMContentLoaded",init,{once:true});else init();
})(typeof window!=="undefined"?window:null);