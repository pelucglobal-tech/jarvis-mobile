(function(root){
 "use strict";
 if(!root||!root.document)return;
 const byId=id=>root.document.getElementById(id);
 const esc=v=>String(v==null?"":v).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
 function getEngine(){if(!root.REGI_JOB_ENGINE)throw new Error("Motor local de trabajos no cargado.");return root.REGI_JOB_ENGINE.createJobEngine(root.localStorage);}
 function getRunner(){return root.REGI_AI_JOB_RUNNER.createRunner({engine:getEngine(),getSession:force=>root.getRegiAiSession(!!force)});}
 function localTasks(){let value=[];try{value=JSON.parse(root.localStorage.getItem("peluc_jarvis_tasks_v03")||"[]");}catch(_){throw new Error("No se pudieron leer las tareas locales.");}return Array.isArray(value)?value:[];}
 function status(message){const el=byId("regiAiJobRunnerStatus");if(el)el.textContent=message;}
 function init(){
  const anchor=byId("regiSupervisedQueue");if(!anchor||byId("regiAiJobRunnerPanel"))return;
  const panel=root.document.createElement("section");panel.className="item";panel.id="regiAiJobRunnerPanel";
  panel.innerHTML='<strong>Ejecución interna supervisada con IA</strong><p class="small">REGI puede desarrollar borradores de análisis, planes y revisiones con Gemini en pasos limitados. Solo trabajos internos. No navega por Internet, no usa herramientas externas ni realiza acciones en nombre de la empresa. Los resultados requieren revisión del propietario y se guardan en este navegador.</p><label for="regiAiJobSource">Tarea interna para preparar</label><select id="regiAiJobSource"><option value="">Selecciona una tarea pendiente</option></select><div class="actions"><button type="button" class="secondary" data-ai-job="create">Preparar trabajo de IA</button><button type="button" class="secondary" data-ai-job="refresh">Actualizar trabajos</button></div><p id="regiAiJobRunnerStatus" class="small" aria-live="polite">La ejecución no comienza hasta que pulses Ejecutar.</p><div id="regiAiJobRunnerList"></div>';
  anchor.insertAdjacentElement("afterend",panel);panel.addEventListener("click",handle);root.addEventListener("storage",e=>{if(e.key==="peluc_jarvis_tasks_v03")fillTasks();});fillTasks();render();
 }
 function fillTasks(){
  const select=byId("regiAiJobSource");if(!select)return;const previous=select.value;
  const list=localTasks().filter(t=>t&&t.id&&(t.text||t.title)&&!["completada","completado","completed","done"].includes(String(t.status||t.estado||"").toLowerCase()));
  select.innerHTML='<option value="">Selecciona una tarea pendiente</option>'+list.map(t=>'<option value="'+esc(t.id)+'">'+esc(t.text||t.title)+'</option>').join("");
  if(list.some(t=>String(t.id)===previous))select.value=previous;
 }
 function render(){
  const host=byId("regiAiJobRunnerList");if(!host)return;
  try{
   const jobs=getEngine().list();
   host.innerHTML=jobs.length?jobs.map(job=>{
    const outputs=job.steps.map(s=>'<div class="item"><strong>'+esc(s.title)+'</strong><span class="tag">'+esc(s.status)+'</span>'+(s.output?'<p class="small">'+esc(s.output)+'</p>':'')+(s.evidence?'<p class="small">'+esc(s.evidence)+'</p>':'')+(s.lastError?'<p class="small">Error: '+esc(s.lastError)+'</p>':'')+'</div>').join("");
    const runnable=job.scope==="internal"&&["queued","paused"].includes(job.status)&&!job.steps.some(s=>s.status==="failed");
    return '<article class="item"><strong>'+esc(job.title)+'</strong><p class="small">Estado: '+esc(job.status)+' · '+esc(job.scope)+' · '+job.steps.filter(s=>s.status==="completed").length+'/'+job.steps.length+' pasos</p>'+outputs+(runnable?'<button type="button" class="primary" data-ai-job="run" data-id="'+esc(job.id)+'">Ejecutar con Gemini</button>':'')+(job.status==="completed"?'<p class="small"><strong>Finalizado: revisión del propietario pendiente.</strong></p>':'')+'</article>';
   }).join(""):'<p class="small">Todavía no hay trabajos de IA preparados.</p>';
  }catch(e){host.textContent="Motor local no disponible: "+String(e.message||e);}
 }
 async function handle(event){
  const button=event.target.closest("button[data-ai-job]");if(!button)return;
  const action=button.dataset.aiJob;button.disabled=true;
  try{
   if(action==="refresh"){fillTasks();render();status("Lista local actualizada.");return;}
   if(action==="create"){
    const id=byId("regiAiJobSource")?.value;if(!id)throw new Error("Selecciona una tarea pendiente.");
    const task=localTasks().find(t=>String(t.id)===String(id));if(!task)throw new Error("La tarea ya no existe.");
    const input=root.REGI_JOB_TASK_BRIDGE.toJobInput(task);
    const job=getEngine().create(input);status("Trabajo preparado en este dispositivo. Aún no se ha ejecutado. ID: "+job.id);render();return;
   }
   if(action==="run"){
    const id=button.dataset.id;if(!root.confirm("¿Iniciar ahora el análisis interno con Gemini? Puede consumir cuota gratuita. No realizará acciones externas y el resultado necesitará tu revisión."))return;
    status("REGI está trabajando en pasos internos…");const result=await getRunner().run(id);
    status("Trabajo terminado: "+result.processed+" pasos procesados. El contenido requiere tu revisión.");render();return;
   }
  }catch(e){status("No se pudo completar: "+String(e.message||e).slice(0,200));render();}
  finally{button.disabled=false;}
 }
 if(root.document.readyState==="loading")root.document.addEventListener("DOMContentLoaded",init,{once:true});else init();
})(typeof window!=="undefined"?window:null);