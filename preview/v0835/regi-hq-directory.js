// Read-only HQ directory: assignments, local task records, and explicitly consulted server evidence.
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.REGI_HQ_DIRECTORY = api;
  if (!root || !root.document) return;
  const doc = root.document, view = doc.getElementById("sede3d");
  if (!view) return;
  const card = doc.createElement("div");
  card.className = "card";
  const make = (tag, text) => { const el=doc.createElement(tag); if(text)el.textContent=text; return el; };
  const select=make("select"), info=make("div"), cloudStatus=make("p","Nube: sin consulta en esta sesión.");
  const cloudButton=make("button","Consultar actividad de la nube");cloudButton.type="button";cloudButton.className="secondary";
  cloudStatus.setAttribute("aria-live","polite");cloudStatus.className="small";
  const help=make("p","Elige una sala para ver sus agentes y tareas. Una asignación no demuestra ejecución.");
  help.id="regi-hq-access-help";select.id="regi-hq-department";select.setAttribute("aria-label","Departamento de la sede");
  info.setAttribute("aria-live","polite");
  card.append(make("h3","Directorio y actividad de la sede"),help,cloudButton,cloudStatus,select,info);
  view.appendChild(card);
  let departments=[],catalogAgents=[],snapshot=null,expiryTimer=null;
  function local(key){try{const data=JSON.parse(root.localStorage.getItem(key)||"[]");return Array.isArray(data)?data:[];}catch{return [];}}
  function rows(){
    return api.summarize(departments,local("peluc_jarvis_tasks_v03"),local("peluc_jarvis_agents_v05"),catalogAgents,snapshot,Date.now());
  }
  // In-memory projection only. Never stores authorization tokens or agent drafts.
  root.REGI_HQ_ACTIVITY_ROWS=rows;
  function show(preferred) {
    const data=rows(), chosen=typeof preferred==="string"?preferred:select.value;
    select.replaceChildren(...data.map(row=>{
      const option=make("option","P"+row.floor+" · "+row.name+(row.pending.length?" ("+row.pending.length+")":""));
      option.value=row.id;return option;
    }));
    if(data.some(row=>row.id===chosen))select.value=chosen;
    const row=data.find(item=>item.id===select.value)||data[0];
    info.replaceChildren();if(!row)return;
    const title=make("p","Planta "+row.floor+" · Sala "+row.room);
    info.append(title,make("p",row.purpose),make("h4","Perfiles de agentes ("+row.agents.length+")"));
    if(!row.agents.length)info.append(make("p","No hay perfiles registrados en esta sala."));
    for(const a of row.agents){
      const wrapper=make("div");wrapper.className="item";wrapper.append(make("strong",a.name),make("p",a.statusLabel),make("p",a.pending+" tareas pendientes asignadas · "+a.completed+" completadas registradas."));
      if(a.tasks.length)wrapper.append(...a.tasks.slice(0,5).map(t=>make("p","• "+t)));
      info.append(wrapper);
    }
    info.append(make("h4","Tareas locales del departamento"),make("p",row.pending.length?row.pending.length+" pendientes · "+row.completed+" completadas.":"Sin pendientes locales · "+row.completed+" completadas."),...row.pending.slice(0,8).map(title=>make("p","• "+title)));
    info.append(make("h4","Ejecución registrada en la nube"));
    if(!row.cloud.length)info.append(make("p",snapshot?"Ninguna ejecución vinculada a esta sala en la consulta disponible.":"Sin evidencia consultada; los perfiles no se consideran ejecutándose."));
    for(const j of row.cloud){
      const wrapper=make("div");wrapper.className="item";
      wrapper.append(make("strong",j.title),make("p",j.statusLabel),make("p","Actualización registrada: "+(j.updatedAt||"fecha no informada")));
      if(j.roles.length)wrapper.append(make("p","Resultados guardados para revisión: "+j.roles.map(r=>r.label+" ("+r.mode+")").join(" · ")));
      info.append(wrapper);
    }
  }
  function notify(){show();root.dispatchEvent(new CustomEvent("regi:hq-activity-updated"));}
  function displayCloudStatus(){
    if(!snapshot)return;
    const fresh=Date.now()-snapshot.fetchedAt<api.FRESH_MS;
    const linked=rows().reduce((n,r)=>n+r.cloud.length,0);
    cloudStatus.textContent=(fresh?"Consulta realizada ":"Consulta histórica (actualiza para conocer el estado reciente) ")+new Date(snapshot.fetchedAt).toLocaleString("es-ES")+" · "+snapshot.jobs.length+" trabajos internos consultados · "+linked+" vinculados a una sala por ID de tarea · "+(snapshot.jobs.length-linked)+" sin vínculo local."+(snapshot.partial?" Consulta parcial de hasta 12 trabajos recientes.":"");
  }
  cloudButton.addEventListener("click",async()=>{
    cloudButton.disabled=true;cloudStatus.textContent="Consultando registros internos, solo lectura…";
    try{
      if(!root.REGI_CLOUD_JOBS||typeof root.getRegiAiSession!=="function")throw Error("owner_session_required");
      const client=root.REGI_CLOUD_JOBS.createClient({getToken:()=>root.getRegiAiSession()});
      const data=await client.list(), candidates=Array.isArray(data.jobs)?data.jobs.filter(j=>j&&j.scope==="internal"):[];
      // Bound the detailed read; do not query continuously or trigger execution.
      const jobs=[];
      for(const row of candidates.slice(0,12)){
        try{const detail=await client.detail(row.job_id);const projected=api.projectJob(detail.job);if(projected)jobs.push(projected);}catch{}
      }
      snapshot={fetchedAt:Date.now(),jobs,partial:candidates.length>12||jobs.length<Math.min(candidates.length,12)};
      if(expiryTimer!==null)root.clearTimeout(expiryTimer);
      expiryTimer=root.setTimeout(()=>{displayCloudStatus();notify();},api.FRESH_MS+30);
      displayCloudStatus();notify();
    }catch{
      // Do not preserve an old running indicator after a failed read.
      snapshot=null;if(expiryTimer!==null)root.clearTimeout(expiryTimer);expiryTimer=null;
      cloudStatus.textContent="No se pudo consultar la nube. Comprueba la sesión del propietario en Conexiones. No se iniciaron trabajos.";notify();
    }finally{cloudButton.disabled=false;}
  });
  select.addEventListener("change",()=>{const id=select.value;show(id);root.dispatchEvent(new CustomEvent("regi:hq-selected",{detail:{id,source:"directory"}}));});
  select.addEventListener("focus",()=>show());
  root.addEventListener("regi:hq-selected",event=>{if(event.detail?.source === "3d")show(event.detail.id);});
  root.addEventListener("regi:sede-visible",()=>{displayCloudStatus();show();});
  for(const name of ["regi:tasks-updated","regi:agents-updated"])root.addEventListener(name,()=>{if(view.classList.contains("active"))notify();});
  root.addEventListener("storage",event=>{if(["peluc_jarvis_tasks_v03","peluc_jarvis_agents_v05"].includes(event.key))notify();});
  root.fetch("./regi-org-catalog-v1.json").then(r=>r.json()).then(catalog=>{departments=catalog.departments||[];catalogAgents=[...(catalog.agents||[]),...(catalog.existingAgentProfiles||[])];notify();}).catch(()=>{info.textContent="No se pudo cargar el directorio.";});
})(typeof globalThis!=="undefined"?globalThis:this,function(){
  "use strict";
  const FRESH_MS=60000,STUCK_MS=300000;
  const list=a=>Array.isArray(a)?a.filter(x=>x&&typeof x==="object"):[];
  const clean=(v,n=180)=>String(v==null?"":v).trim().slice(0,n);
  const norm=v=>clean(v).toLocaleLowerCase("es");
  const deptMatch=(x,d)=>{const explicit=norm(x.departmentId);return explicit?explicit===norm(d.id):[x.department,x.departamento].some(v=>norm(v)!==""&&[norm(d.id),norm(d.name)].includes(norm(v)));};
  const done=t=>["completada","completado","completed","done"].includes(norm(t.status||t.estado));
  const title=t=>clean(t.text||t.title||"Sin título");
  const labels={coordinator:"Coordinación",researcher:"Investigación",content:"Contenido",quality:"Calidad"};
  const modes={offline_rules:"reglas locales",cloudflare_workers_ai:"Workers AI",gemini:"Gemini"};
  function projectJob(job){
    if(!job||job.scope!=="internal"||typeof job.job_id!=="string")return null;
    const p=job.payload||{}, status=clean(job.status,30);
    const roles=[];
    if(status==="completed"){
      for(const r of [...list(p.agentExecutions),...(p.agentExecution?[p.agentExecution]:[])]){
        if(!r||!Object.prototype.hasOwnProperty.call(labels,r.agentType)||!Object.prototype.hasOwnProperty.call(modes,r.mode)||!r.completedAt||!Number.isFinite(Date.parse(r.completedAt)))continue;
        if(!roles.some(x=>x.role===r.agentType))roles.push({role:r.agentType,label:labels[r.agentType],mode:modes[r.mode]});
      }
    }
    return {id:clean(job.job_id,100),sourceTaskId:clean(p.metadata?.sourceTaskId,120),title:clean(job.title),status,updatedAt:clean(job.updated_at,40),roles};
  }
  function summarize(departments,tasks,agents,catalogAgents,snapshot,now=Date.now()){
    const all=list(tasks), local=list(agents), planned=list(catalogAgents);
    return list(departments).map((dept,index)=>{
      const ts=all.filter(t=>deptMatch(t,dept)), pending=ts.filter(t=>!done(t)), completed=ts.filter(done);
      const byName=new Map();
      for(const a of planned.filter(a=>deptMatch(a,dept)))if(norm(a.name||a.nombre))byName.set(norm(a.name||a.nombre),{a,local:false});
      for(const a of local.filter(a=>deptMatch(a,dept)))if(norm(a.name||a.nombre))byName.set(norm(a.name||a.nombre),{a,local:true});
      const profiles=Array.from(byName.values()).map(({a,local:isLocal})=>{
        const linked=ts.filter(t=>norm(t.agentId)?norm(t.agentId)===norm(a.id):[t.agent,t.agente].some(v=>norm(v)!==""&&[norm(a.id),norm(a.name||a.nombre)].includes(norm(v))));
        const enabled=isLocal&&["active","activo","enabled","habilitado"].includes(norm(a.status||a.estado))&&a.permissions?.readTasks===true;
        return {name:clean(a.name||a.nombre),statusLabel:enabled?"Habilitado para asignaciones internas; ejecución no demostrada":isLocal?"Registrado; sin disponibilidad operativa confirmada":"Perfil de catálogo; no activo",pending:linked.filter(t=>!done(t)).length,completed:linked.filter(done).length,tasks:linked.filter(t=>!done(t)).map(title)};
      });
      const ids=new Set(ts.map(t=>clean(t.id,120)).filter(Boolean));
      const fresh=!!snapshot&&Number.isFinite(snapshot.fetchedAt)&&now>=snapshot.fetchedAt&&now-snapshot.fetchedAt<FRESH_MS;
      const cloud=list(snapshot?.jobs).filter(j=>j.sourceTaskId&&ids.has(j.sourceTaskId)).map(j=>{
        const age=now-Date.parse(j.updatedAt);
        const running=fresh&&j.status==="running"&&Number.isFinite(age)&&age>=0&&age<STUCK_MS;
        const statusLabel=running?"Trabajo interno en ejecución registrado (no confirma qué perfil está ejecutando)":j.status==="running"?"Ejecución anterior; actividad actual sin confirmar":({queued:"En cola, sin ejecución",completed:"Trabajo completado, borrador pendiente de revisión",paused:"Pausado",blocked:"Bloqueado",failed:"Fallido",cancelled:"Cancelado"})[j.status]||"Estado no confirmado";
        return {...j,running,statusLabel};
      });
      return {floor:Math.floor(index/7)+1,room:index%7+1,id:clean(dept.id),name:clean(dept.name||dept.id),purpose:clean(dept.purpose,500),pending:pending.map(title),completed:completed.length,agents:profiles,cloud,running:cloud.some(j=>j.running)};
    });
  }
  return Object.freeze({summarize,projectJob,FRESH_MS});
});
