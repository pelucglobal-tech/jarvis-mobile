/* Bounded local department round. Uses only this browser's documented stores;
 * emits aggregate evidence, never dispatches external work or activates AI. */
(function(root,factory){
 const api=factory();if(typeof module==="object"&&module.exports)module.exports=api;if(root)root.REGI_LOCAL_DEPARTMENT_ROUND=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(){
 "use strict";
 const KEY="regi_local_department_round_v1",PAUSE="regi_local_department_round_paused_v1",VERSION=1,MAX=5000;
 const TASKS="peluc_jarvis_tasks_v03",AGENTS="peluc_jarvis_agents_v05",MEMORY="peluc_jarvis_memory_v06",KNOWLEDGE="regi_knowledge_v1",QUEUE="regi_task_queue_v1",BACKUP="regi_backup_last_export_v1",ACTIVITY="peluc_jarvis_activity_v07";
 const IDS=["D01","D11","D26","D30","D32","D36","D38","D42"];
 const norm=v=>String(v==null?"":v).trim().toLowerCase();
 const obj=x=>x&&typeof x==="object"&&!Array.isArray(x);
 const id=x=>String(x==null?"":x).trim();
 const isDone=t=>["completada","completado","completed","done","cancelada","cancelado","cancelled"].includes(norm(t.status||t.estado));
 function records(storage,key){
  try{const raw=storage.getItem(key);if(!raw)return {ok:true,rows:[],absent:true};
   const parsed=JSON.parse(raw);if(!Array.isArray(parsed)||parsed.length>MAX||parsed.some(x=>!obj(x)))return {ok:false,rows:[]};return {ok:true,rows:parsed,absent:false};
  }catch{return {ok:false,rows:[]};}
 }
 function duplicateStats(rows){const seen=new Set();let duplicates=0,missing=0;
  for(const entry of rows){const key=id(entry.id);if(!key){missing++;continue;}if(seen.has(key))duplicates++;seen.add(key);}
  return {duplicates,missing,seen};
 }
 const metric=(label,value)=>({label,value});
 const check=(department,title,state,metrics,detail)=>({department,title,state,metrics,detail});
 function run(storage,catalog,clock=new Date()){
  if(!storage||typeof storage.getItem!=="function"||!Array.isArray(catalog?.departments)||catalog.departments.length!==42||
     new Set(catalog.departments.map(d=>d.id)).size!==42||IDS.some(dept=>!catalog.departments.some(d=>d.id===dept)))throw Error("department_round_inputs_invalid");
  if(!(clock instanceof Date)||!Number.isFinite(+clock))throw Error("department_round_date_invalid");
  const stamp=clock.toISOString(),today=[clock.getFullYear(),String(clock.getMonth()+1).padStart(2,"0"),String(clock.getDate()).padStart(2,"0")].join("-");
  const t=records(storage,TASKS),a=records(storage,AGENTS),m=records(storage,MEMORY),k=records(storage,KNOWLEDGE),log=records(storage,ACTIVITY);
  const c=[];
  const unknown=(dept,title,why)=>check(dept,title,"no_comprobado",[],why);
  const ts=duplicateStats(t.rows);
  const deptNames=new Set(catalog.departments.flatMap(d=>[norm(d.id),norm(d.name)]));
  const open=t.rows.filter(x=>!isDone(x)),badDept=open.filter(x=>!deptNames.has(norm(x.department||x.departamento||x.departmentId))).length;
  if(!t.ok)c.push(unknown("D01","Coordinación de tareas","No se pudo leer el registro local."));
  else c.push(check("D01","Coordinación de tareas",ts.duplicates||ts.missing||badDept?"revisar":"completado",[metric("Tareas leídas",t.rows.length),metric("IDs duplicados",ts.duplicates),metric("Sin ID",ts.missing),metric("Pendientes sin departamento reconocido",badDept)],"Identidad y asignación del catálogo; no modifica tareas."));
  if(!a.ok)c.push(unknown("D11","Personas y perfiles","Registro local ilegible."));
  else {
   const named=a.rows.filter(x=>norm(x.name||x.nombre)),names=new Set(named.map(x=>norm(x.name||x.nombre))),invalid=a.rows.filter(x=>!deptNames.has(norm(x.departmentId||x.department||x.departamento))).length;
   c.push(check("D11","Personas y perfiles",invalid||named.length!==a.rows.length||names.size!==named.length?"revisar":"completado",[metric("Perfiles locales",a.rows.length),metric("Nombres duplicados",named.length-names.size),metric("Sin nombre",a.rows.length-named.length),metric("Departamento no reconocido",invalid)],"Solo comprueba registros; no activa perfiles."));
  }
  if(!m.ok||!k.ok)c.push(unknown("D26","Gestión del conocimiento","Memoria o conocimiento ilegibles."));
  else {const ms=duplicateStats(m.rows),ks=duplicateStats(k.rows);c.push(check("D26","Gestión del conocimiento",ms.duplicates||ks.duplicates?"revisar":"completado",[metric("Memorias",m.rows.length),metric("Conocimientos",k.rows.length),metric("IDs duplicados",ms.duplicates+ks.duplicates),metric("Registros sin ID",ms.missing+ks.missing)],"No copia títulos, cuerpos ni datos sensibles; los registros históricos sin ID se cuentan aparte."));}
  if(!a.ok)c.push(unknown("D30","Control de permisos","No se pudo auditar el registro de agentes."));
  else {
   const dangerous=["useAI","externalContact","publish","spend","hire","commit","shareExternally"];
   const flagged=a.rows.filter(x=>dangerous.some(p=>x.permissions?.[p]===true)).length,unknownPerm=a.rows.filter(x=>!obj(x.permissions)||dangerous.some(p=>typeof x.permissions[p]!=="boolean")).length;
   c.push(check("D30","Control de permisos",flagged||unknownPerm?"revisar":"completado",[metric("Perfiles revisados",a.rows.length),metric("Permisos de riesgo marcados",flagged),metric("Permisos de riesgo incompletos",unknownPerm)],"Señala registros para revisión; no concede, revoca ni verifica autorizaciones externas."));
  }
  if(!t.ok)c.push(unknown("D32","Automatización y dependencias","Registro local de tareas ilegible."));
  else {
   let dangling=0,self=0;const graph=new Map();for(const x of t.rows){const key=id(x.id),deps=Array.isArray(x.dependsOn)?x.dependsOn.map(id).filter(Boolean):[];for(const d of deps){if(d===key)self++;if(!ts.seen.has(d))dangling++;}if(key)graph.set(key,deps.filter(d=>ts.seen.has(d)));}
   // Bounded topological removal. Remaining nodes are cycles or depend on a cycle.
   const remaining=new Map(),edges=new Map();for(const [key,deps] of graph){const unique=[...new Set(deps)];remaining.set(key,unique.length);for(const d of unique){if(!edges.has(d))edges.set(d,[]);edges.get(d).push(key);}}
   const ready=[...remaining].filter(([,n])=>n===0).map(([key])=>key);let cleared=0;for(let i=0;i<ready.length;i++){cleared++;for(const next of edges.get(ready[i])||[]){const count=remaining.get(next)-1;remaining.set(next,count);if(count===0)ready.push(next);}}
   let queued=null,queueReadable=true;try{const raw=storage.getItem(QUEUE);if(raw){const q=JSON.parse(raw);if(q.version!==1||!Array.isArray(q.tasks)||q.tasks.length>100)queueReadable=false;else queued=q.tasks.filter(x=>x?.status==="queued").length;}}catch{queueReadable=false;}
   const cycle=graph.size-cleared;
   c.push(check("D32","Automatización y dependencias",dangling||self||cycle||!queueReadable?"revisar":"completado",[metric("Dependencias ausentes",dangling),metric("Autorreferencias",self),metric("Tareas con ciclo o dependencia de ciclo",cycle),metric("Cola interna registrada",queued??"no disponible")],"Comprueba grafo y cola local; no ejecuta las tareas en cola."));
  }
  if(!t.ok)c.push(unknown("D36","Gestión de proyectos","Registro local de tareas ilegible."));
  else {const overdue=open.filter(x=>/^\d{4}-\d{2}-\d{2}$/.test(String(x.dueDate||""))&&String(x.dueDate)<today).length,unassigned=open.filter(x=>!norm(x.agent||x.agente||x.agentId)).length,noEvidence=t.rows.filter(x=>isDone(x)&&!norm(x.evidence)).length;
   c.push(check("D36","Gestión de proyectos",overdue||unassigned||noEvidence?"revisar":"completado",[metric("Pendientes",open.length),metric("Vencidas",overdue),metric("Sin responsable",unassigned),metric("Terminadas sin evidencia",noEvidence)],"Resultados de registros locales, no de actividad del servidor."));
  }
  let backup="",readBackup=true;try{backup=storage.getItem(BACKUP)||"";}catch{readBackup=false;}
  const age=clock.getTime()-Date.parse(backup),known=readBackup&&Number.isFinite(age)&&age>=0;
  c.push(!readBackup?unknown("D38","Riesgos y continuidad","Marca de exportación inaccesible."):check("D38","Riesgos y continuidad",known&&age<=7*86400000?"completado":"revisar",[metric("Última exportación registrada",known?new Date(backup).toISOString():"no comprobada"),metric("Antigüedad en días",known?Math.floor(age/86400000):"no comprobada")],"La fecha de exportación no confirma que la copia pueda restaurarse."));
  if(!log.ok)c.push(unknown("D42","Auditoría y transparencia","Historial local ilegible."));
  else {const incomplete=log.rows.filter(x=>!norm(x.date||x.at)||!norm(x.action||x.event)).length;c.push(check("D42","Auditoría y transparencia",incomplete?"revisar":"completado",[metric("Eventos locales",log.rows.length),metric("Eventos sin fecha o acción",incomplete)],"Solo cuenta metadatos de eventos, sin copiar sus descripciones."));}
  return {version:VERSION,scope:"auditoria_local_no_ia",generatedAt:stamp,day:today,checks:c,departmentsWithResult:c.filter(x=>x.state!=="no_comprobado").length,review:c.filter(x=>x.state==="revisar").length,incomplete:c.filter(x=>x.state==="no_comprobado").length,externalActions:0,providerCalls:0,spendingEUR:0};
 }
 function read(storage){try{const x=JSON.parse(storage.getItem(KEY)||"null");if(!x||x.version!==VERSION||x.scope!=="auditoria_local_no_ia"||!Array.isArray(x.checks)||x.checks.length!==IDS.length||x.checks.some((v,i)=>!obj(v)||v.department!==IDS[i]||!["completado","revisar","no_comprobado"].includes(v.state)||!Array.isArray(v.metrics)||v.metrics.length>8||v.metrics.some(m=>!obj(m)||typeof m.label!=="string"||!["string","number"].includes(typeof m.value))))return null;return x;}catch{return null;}}
 function isPaused(storage){try{return storage.getItem(PAUSE)==="true";}catch{return true;}}
 function setPaused(storage,paused){storage.setItem(PAUSE,paused?"true":"false");return isPaused(storage);}
 function execute(storage,catalog,clock=new Date(),manual=false){
  if(!manual&&isPaused(storage)){const prior=read(storage);return {report:prior,ran:false,saved:!!prior,reason:"paused"};}
  const today=[clock.getFullYear(),String(clock.getMonth()+1).padStart(2,"0"),String(clock.getDate()).padStart(2,"0")].join("-");
  const previous=read(storage);if(!manual&&previous?.day===today)return {report:previous,ran:false,saved:true,reason:"already_today"};
  const report=run(storage,catalog,clock);let saved=false;try{storage.setItem(KEY,JSON.stringify(report));saved=read(storage)?.generatedAt===report.generatedAt;}catch{}
  return {report,ran:true,saved,reason:saved?"completed":"storage_unavailable"};
 }
 return Object.freeze({run,execute,read,isPaused,setPaused,IDS,KEY});
});
