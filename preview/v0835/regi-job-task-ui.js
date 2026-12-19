(function(root){
 "use strict";
 if(!root||!root.document)return;
 const SOURCE_KEY="peluc_jarvis_tasks_v03";
 const byId=id=>root.document.getElementById(id);
 const escapeHtml=value=>String(value==null?"":value).replace(/[&<>"']/g,ch=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[ch]));
 function init(){
  if(!root.REGI_JOB_ENGINE||!root.REGI_JOB_TASK_BRIDGE)return;
  const anchor=byId("regiSupervisedQueue");
  if(!anchor||byId("regiDurableJobPanel"))return;
  const panel=root.document.createElement("div");
  panel.className="item";
  panel.id="regiDurableJobPanel";
  panel.innerHTML='<strong>Motor de trabajos recuperables</strong>'+
   '<p class="small">Convierte una tarea existente en un seguimiento por pasos con puntos de control. Solo registra el avance que tú confirmes; no ejecuta tareas, no activa agentes y no realiza acciones externas. Completar este seguimiento tampoco completa automáticamente la tarea original.</p>'+
   '<label for="regiDurableTaskSelect">Tarea pendiente</label><select id="regiDurableTaskSelect"><option value="">Cargando tareas…</option></select>'+
   '<div class="actions"><button type="button" class="primary" data-job-action="prepare">Preparar seguimiento</button><button type="button" class="secondary" data-job-action="refresh">Actualizar</button><button type="button" class="secondary" data-job-action="backup">Descargar copia de seguridad</button></div>'+
   '<p id="regiDurableJobStatus" class="small" aria-live="polite">Seguimientos guardados en este dispositivo.</p>'+
   '<div id="regiDurableJobList"></div>';
  anchor.insertAdjacentElement("afterend",panel);
  panel.addEventListener("click",handleClick);
  root.addEventListener("storage",event=>{if(event.key===SOURCE_KEY||event.key===root.REGI_JOB_ENGINE.createJobEngine(root.localStorage).constants.storageKey)render();});
  render();
 }
 function engine(){return root.REGI_JOB_ENGINE.createJobEngine(root.localStorage);}
 function sourceTasks(){
  let value=[];try{value=JSON.parse(root.localStorage.getItem(SOURCE_KEY)||"[]");}catch(_){throw new Error("No se pudieron leer las tareas locales.");}
  if(!Array.isArray(value))throw new Error("El registro de tareas no tiene un formato válido.");
  return value;
 }
 function setStatus(message){const el=byId("regiDurableJobStatus");if(el)el.textContent=message;}
 function render(){
  const select=byId("regiDurableTaskSelect"),list=byId("regiDurableJobList");
  if(!select||!list)return;
  try{
   const tasks=sourceTasks(),e=engine(),jobs=e.list(),existing=new Set(jobs.map(j=>j.id));
   const overview=e.summary(),by=overview.byStatus;
   const overviewHtml='<div class="item" style="margin-bottom:10px"><strong>Resumen operativo local</strong><p class="small">Total: '+overview.totalJobs+' · Preparados: '+by.queued+' · En seguimiento: '+by.running+' · Pausados: '+by.paused+' · Bloqueados: '+by.blocked+' · Completados: '+by.completed+'</p><p class="small">Pasos pendientes: '+overview.pendingSteps+' · En revisión: '+overview.runningSteps+' · Fallidos: '+overview.failedSteps+' · Aprobaciones externas pendientes: '+overview.pendingExternalApprovals+'</p><p class="small">Revisión del propietario necesaria: '+overview.requiresOwnerReview+'. Este panel informa; no autoriza ni ejecuta trabajos.</p></div>';
   const previous=select.value;
   const available=tasks.filter(t=>t&&t.id&&t.text&&!["completada","completado","completed","done"].includes(String(t.status||"").toLowerCase()));
   select.innerHTML='<option value="">Selecciona una tarea pendiente</option>'+available.map(t=>{
    let id="";try{id=root.REGI_JOB_TASK_BRIDGE.toJobInput(t).id;}catch(_){id="";}
    const already=id&&existing.has(id);
    return '<option value="'+escapeHtml(t.id)+'">'+escapeHtml(t.text)+(already?" · seguimiento creado":"")+'</option>';
   }).join("");
   if(previous&&[...select.options].some(o=>o.value===previous))select.value=previous;
   if(!jobs.length){list.innerHTML=overviewHtml+'<p class="small">Todavía no hay seguimientos recuperables. Preparar uno no inicia el trabajo: solo guarda su estructura.</p>';return;}
   list.innerHTML=overviewHtml+jobs.slice().reverse().map(job=>{
    const active=job.steps.find(s=>s.status==="running");
    const pending=job.steps.find(s=>s.status==="pending");
    const steps=job.steps.map(step=>{
     const evidence=step.status==="running"?'<label for="regiJobEvidence_'+escapeHtml(job.id)+'_'+escapeHtml(step.id)+'">Resultado o evidencia revisada</label><textarea id="regiJobEvidence_'+escapeHtml(job.id)+'_'+escapeHtml(step.id)+'" rows="2" maxlength="1000" placeholder="Describe qué has comprobado. No incluyas claves ni datos sensibles."></textarea><button type="button" class="primary" data-job-action="complete-step" data-job-id="'+escapeHtml(job.id)+'" data-step-id="'+escapeHtml(step.id)+'">Guardar punto de control</button>':"";
     return '<div class="small" style="padding:8px 0;border-top:1px solid rgba(145,177,207,.18)"><strong>'+escapeHtml(step.title)+'</strong> · '+escapeHtml(root.REGI_JOB_TASK_BRIDGE.stepLabel(step.status))+(step.attempts?' · intentos: '+step.attempts:'')+evidence+'</div>';
    }).join("");
    let actions="";
    if(job.status==="queued"||job.status==="paused")actions+='<button type="button" class="primary" data-job-action="start" data-job-id="'+escapeHtml(job.id)+'">Iniciar seguimiento</button>';
    if(job.status==="running"&&!active&&pending)actions+='<button type="button" class="primary" data-job-action="claim" data-job-id="'+escapeHtml(job.id)+'">Revisar siguiente paso</button>';
    if(job.status==="running"&&active)actions+='<button type="button" class="secondary" data-job-action="recover" data-job-id="'+escapeHtml(job.id)+'">Recuperar tras interrupción</button>';
    if(job.status==="running")actions+='<button type="button" class="secondary" data-job-action="pause" data-job-id="'+escapeHtml(job.id)+'">Pausar</button>';
    if(!["completed","cancelled"].includes(job.status))actions+='<button type="button" class="secondary" data-job-action="cancel" data-job-id="'+escapeHtml(job.id)+'">Cancelar seguimiento</button>';
    return '<article class="item" style="margin-top:10px"><strong>'+escapeHtml(job.title)+'</strong><p class="small">'+escapeHtml(root.REGI_JOB_TASK_BRIDGE.statusLabel(job.status))+' · '+job.steps.filter(s=>s.status==="completed").length+'/'+job.steps.length+' pasos confirmados</p>'+steps+'<div class="actions">'+actions+'</div></article>';
   }).join("");
  }catch(error){list.innerHTML='<p class="small">No se pudo mostrar el motor: '+escapeHtml(error.message||"error local")+'</p>';setStatus("Comprueba el almacenamiento del navegador y conserva una copia de seguridad.");}
 }
 function handleClick(event){
  const button=event.target.closest("button[data-job-action]");if(!button)return;
  const action=button.dataset.jobAction;
  try{
   const e=engine();
   if(action==="refresh"){render();setStatus("Seguimientos actualizados.");return;}
   if(action==="backup"){
    if(typeof root.Blob!=="function"||!root.URL||typeof root.URL.createObjectURL!=="function")throw new Error("La descarga de copias no está disponible en este navegador.");
    const snapshot=e.exportSnapshot();
    const blob=new root.Blob([JSON.stringify(snapshot,null,2)],{type:"application/json;charset=utf-8"});
    const url=root.URL.createObjectURL(blob),link=root.document.createElement("a");
    link.href=url;link.download="regi-copia-trabajos-"+new Date().toISOString().slice(0,10)+".json";
    link.style.display="none";root.document.body.appendChild(link);
    let downloaded=false;
    try{link.click();downloaded=true;}
    finally{
     link.remove();
     if(downloaded&&typeof root.setTimeout==="function")root.setTimeout(()=>root.URL.revokeObjectURL(url),1500);
     else root.URL.revokeObjectURL(url);
    }
    setStatus("Copia descargada. Guárdala en un lugar privado: puede contener títulos, resultados y evidencias de tus trabajos.");
    return;
   }
   if(action==="prepare"){
    const id=byId("regiDurableTaskSelect")?.value;if(!id){setStatus("Selecciona primero una tarea.");return;}
    const task=sourceTasks().find(t=>String(t.id)===String(id));if(!task)throw new Error("La tarea ya no existe.");
    const input=root.REGI_JOB_TASK_BRIDGE.toJobInput(task);
    if(e.get(input.id)){setStatus("Esta tarea ya tiene un seguimiento. No se ha duplicado.");render();return;}
    e.create(input);setStatus("Seguimiento preparado y guardado. No se ha iniciado ni ejecutado ningún trabajo.");render();return;
   }
   const jobId=button.dataset.jobId;
   if(action==="start"){e.start(jobId);setStatus("Seguimiento iniciado. REGI no ejecuta los pasos; debes registrar cada avance.");}
   else if(action==="claim"){const step=e.claimNextStep(jobId);setStatus("Paso en revisión: "+step.title+". Registra el resultado cuando lo hayas comprobado.");}
   else if(action==="complete-step"){
    const stepId=button.dataset.stepId,field=byId("regiJobEvidence_"+jobId+"_"+stepId),evidence=(field?.value||"").trim();
    if(!evidence){setStatus("Escribe el resultado o evidencia antes de guardar el punto de control.");return;}
    e.completeStep(jobId,stepId,{output:evidence,evidence});setStatus("Punto de control guardado. La tarea original no se ha marcado como completada.");
   }
   else if(action==="recover"){
    if(!root.confirm("¿Confirmas recuperar este seguimiento interrumpido? El paso activo volverá a pendiente y el seguimiento quedará pausado; no se ejecutará nada automáticamente."))return;
    e.recoverInterrupted(jobId,true);setStatus("Interrupción recuperada. El seguimiento está pausado y requiere que revises el siguiente paso.");
   }
   else if(action==="pause"){e.pause(jobId,"Pausado manualmente por el propietario.");setStatus("Seguimiento pausado y listo para reanudar.");}
   else if(action==="cancel"){if(!root.confirm("¿Cancelar este seguimiento local? No se borrará la tarea original."))return;e.cancel(jobId);setStatus("Seguimiento cancelado; la tarea original se conserva.");}
   render();
  }catch(error){setStatus("No se pudo completar la operación: "+(error.message||"error local"));render();}
 }
 if(root.document.readyState==="loading")root.document.addEventListener("DOMContentLoaded",init,{once:true});else init();
})(typeof window!=="undefined"?window:null);