"use strict";
const test=require("node:test"),assert=require("node:assert/strict"),fs=require("node:fs"),path=require("node:path"),vm=require("node:vm");
const api=require("./regi-local-department-round.js"),catalog=require("./regi-org-catalog-v1.json");
function store(data={}){
 const values=new Map(Object.entries(data).map(([k,v])=>[k,typeof v==="string"?v:JSON.stringify(v)])), writes=[];
 return {getItem:k=>values.get(k)??null,setItem:(k,v)=>{writes.push(k);values.set(k,String(v));},writes,values};
}
const time=new Date("2026-12-30T19:00:00Z");
test("local registry mirror is identical to canonical and cache contains both local round assets",()=>{
 assert.deepEqual(require("./regi-department-registry-v1.json"),require("../../governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json"));
 const sw=fs.readFileSync(path.join(__dirname,"sw.js"),"utf8");
 assert.match(sw,/regi-local-department-round\.js/);assert.match(sw,/regi-department-registry-v1\.json/);
});
test("round emits eight bounded department checks, detects issues, exports only numbers and metadata",()=>{
 const s=store({
  peluc_jarvis_tasks_v03:[{id:"A",department:"D01",status:"Pendiente",dependsOn:["B"],dueDate:"2026-12-28",text:"PRIVATE_TITLE"},{id:"B",department:"D36",status:"Pendiente",dependsOn:["A","missing"]},{id:"B",department:"X",status:"Completada"}],
  peluc_jarvis_agents_v05:[{name:"PRIVATE_AGENT",departmentId:"D11",permissions:{spend:true}}],
  peluc_jarvis_memory_v06:[{id:"M",body:"SECRET_BODY"}],regi_knowledge_v1:[{id:"K"},{id:"K",text:"SECRET_TEXT"}],
  regi_backup_last_export_v1:"2026-12-01T10:00:00Z",peluc_jarvis_activity_v07:[{date:"now",action:"PRIVATE_ACTIVITY"}]
 });
 const r=api.run(s,catalog,time);
 assert.deepEqual(r.checks.map(x=>x.department),api.IDS);
 assert.equal(r.departmentsWithResult,8);assert.ok(r.review>=5);
 assert.equal(r.externalActions,0);assert.equal(r.providerCalls,0);assert.equal(r.spendingEUR,0);
 const value=(dept,label)=>r.checks.find(x=>x.department===dept).metrics.find(x=>x.label===label).value;
 assert.equal(value("D01","IDs duplicados"),1);assert.equal(value("D30","Permisos de riesgo marcados"),1);
 assert.equal(value("D26","IDs duplicados"),1);assert.equal(value("D36","Vencidas"),1);
 assert.equal(value("D38","Antigüedad en días"),29);
 assert.doesNotMatch(JSON.stringify(r),/PRIVATE_|SECRET_/);
 assert.deepEqual(s.writes,[]);
});
test("dependency graph detects cycles and missing dependencies; invalid/missing local stores not faked",()=>{
 const s=store({peluc_jarvis_tasks_v03:[{id:"A",dependsOn:["B"]},{id:"B",dependsOn:["A","missing"]},{id:"C",dependsOn:[]}],peluc_jarvis_memory_v06:"broken"});
 const r=api.run(s,catalog,time);
 const round=r.checks.find(x=>x.department==="D32");assert.equal(round.metrics.find(x=>x.label==="Dependencias ausentes").value,1);assert.equal(round.metrics.find(x=>x.label==="Tareas con ciclo o dependencia de ciclo").value,2);
 assert.equal(r.checks.find(x=>x.department==="D26").state,"no_comprobado");
});
test("round auto-runs once per local day, pause persists, explicit manual rerun is still allowed",()=>{
 const s=store();let r=api.execute(s,catalog,time);assert.equal(r.ran,true);assert.equal(r.saved,true);assert.deepEqual(s.writes,[api.KEY]);
 r=api.execute(s,catalog,time);assert.equal(r.ran,false);assert.equal(r.reason,"already_today");
 api.setPaused(s,true);r=api.execute(s,catalog,new Date("2026-12-31T12:00:00Z"));assert.equal(r.ran,false);assert.equal(r.reason,"paused");assert.equal(r.saved,true);
 r=api.execute(s,catalog,new Date("2026-12-31T12:00:00Z"),true);assert.equal(r.ran,true);assert.equal(r.saved,true);assert.equal(api.isPaused(s),true);
 assert.deepEqual(s.writes,[api.KEY,"regi_local_department_round_paused_v1",api.KEY]);
});
test("failed local report write is not reported as persisted",()=>{
 const s={getItem:()=>null,setItem:()=>{throw Error("quota")}};
 const r=api.execute(s,catalog,time);assert.equal(r.ran,true);assert.equal(r.saved,false);assert.equal(r.reason,"storage_unavailable");
});
test("department command view renders the genuine local round and allows pausing",async()=>{
 const source=fs.readFileSync(path.join(__dirname,"regi-department-command-center.js"),"utf8"),registry=require("./regi-department-registry-v1.json"),listeners={},elements=new Map(),storage=store();
 const make=()=>({children:[],textContent:"",innerHTML:"",value:"",listeners:{},setAttribute(){},addEventListener(e,fn){this.listeners[e]=fn;},append(...nodes){this.children.push(...nodes)},replaceChildren(...nodes){this.children=nodes;}});
 for(const key of ["regiRefreshDepartmentMap","regiDepartmentSearch","regiDepartmentMode","regiDepartmentMapList","regiDepartmentMapStatus","regiDepartmentMetrics","regiLocalDepartmentRoundResults","regiLocalDepartmentRoundStatus","regiLocalDepartmentRoundRun","regiLocalDepartmentRoundPause"])elements.set(key,make());
 const document={getElementById:id=>elements.get(id),createElement:make,addEventListener:(e,fn)=>listeners[e]=fn};
 const window={REGI_LOCAL_DEPARTMENT_ROUND:api,addEventListener(){}};
 vm.runInNewContext(source,{document,window,localStorage:storage,Date,Map,Set,fetch:async url=>({ok:true,json:async()=>url.includes("catalog")?catalog:registry})});
 listeners.DOMContentLoaded();await new Promise(r=>setImmediate(r));
 assert.equal(elements.get("regiLocalDepartmentRoundResults").children.length,8);assert.match(elements.get("regiLocalDepartmentRoundStatus").textContent,/8\/8 comprobaciones/);
 assert.equal(storage.writes.length,1);elements.get("regiLocalDepartmentRoundPause").listeners.click();assert.equal(api.isPaused(storage),true);
 assert.match(elements.get("regiLocalDepartmentRoundStatus").textContent,/pausada/);
 elements.get("regiLocalDepartmentRoundRun").listeners.click();assert.equal(storage.writes.filter(k=>k===api.KEY).length,2);
});
