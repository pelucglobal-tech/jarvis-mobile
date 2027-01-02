"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { summarize } = require("./regi-hq-directory.js");
const catalog = require("./regi-org-catalog-v1.json");

test("lists every department and only its pending tasks", () => {
  const first = catalog.departments[0];
  const rows = summarize(catalog.departments, [
    { text: "a", department: first.name, status: "Pendiente" },
    { text: "b", department: first.id, status: "En proceso" },
    { text: "c", department: first.name, status: "Completada" }
  ]);
  assert.equal(rows.length, 42);
  for(let i=0;i<42;i++){assert.equal(rows[i].floor,Math.floor(i/7)+1);assert.equal(rows[i].room,i%7+1);}
  assert.deepEqual(rows[0].pending, ["a", "b"]);
  assert.deepEqual(rows[1].pending, []);
});


test("directory exposes a keyboard selection and the 3D scene synchronizes both directions", () => {
  const fs = require("node:fs"), path = require("node:path");
  const directory = fs.readFileSync(path.join(__dirname,"regi-hq-directory.js"),"utf8");
  const tower = fs.readFileSync(path.join(__dirname,"regi-tower-3d.js"),"utf8");
  assert.match(directory,/make\("select"\)/);
  assert.match(directory,/source:"directory"/);
  assert.match(directory,/source === "3d"/);
  assert.match(tower,/source:"3d"/);
  assert.match(tower,/source !== "directory"/);
  assert.match(tower,/Pausar movimiento/);
  assert.match(tower,/controls\.autoRotate=!motionPaused/);
});

test("catalogued and locally assigned agents do not imply runtime activity",()=>{
  const dep=[{id:"D01",name:"Dirección"},{id:"D02",name:"Producción"}];
  const tasks=[{id:"t1",department:"D01",agent:"Sara",status:"En proceso",text:"Revisar datos"},{id:"t2",department:"Dirección",agentId:"A01",status:"Completada",text:"Informe"},{id:"t3",department:"D02",agent:"Sara",status:"Pendiente",text:"Material"}];
  const planned=[{id:"A01",name:"Sara",departmentId:"D01",status:"registered_not_active"},{id:"A02",name:"Sara",departmentId:"D02",status:"registered_not_active"}];
  const profiles=[{id:"A01",name:"Sara",department:"Dirección",status:"active",permissions:{readTasks:true}}];
  const rows=summarize(dep,tasks,profiles,planned);
  assert.equal(rows[0].agents.length,1);assert.equal(rows[0].agents[0].pending,1);assert.equal(rows[0].agents[0].completed,1);
  assert.match(rows[0].agents[0].statusLabel,/ejecución no demostrada/);assert.match(rows[1].agents[0].statusLabel,/no activo/);
  assert.equal(rows[1].agents[0].pending,1);assert.equal(rows[0].running,false);assert.equal(rows[1].running,false);
});

test("only fresh, source-ID-linked cloud work can indicate recent execution; no individual agent is inferred",()=>{
  const {projectJob,FRESH_MS}=require("./regi-hq-directory.js");
  const now=Date.parse("2026-12-30T19:00:00Z");
  const dep=[{id:"D01",name:"Dirección"},{id:"D02",name:"Producción"}];
  const tasks=[{id:"T1",department:"D01",text:"Igual"},{id:"T2",department:"D02",text:"Igual"}];
  const raw={job_id:"job1",scope:"internal",title:"Igual",status:"running",updated_at:new Date(now-3000).toISOString(),payload:{metadata:{sourceTaskId:"T1"}}};
  const running=projectJob(raw),unlinked=projectJob({...raw,job_id:"job2",payload:{metadata:{sourceTaskId:"missing"}}});
  assert.equal(projectJob({...raw,scope:"external"}),null);
  const snapshot={fetchedAt:now,jobs:[running,unlinked]};
  const rows=summarize(dep,tasks,[],[],snapshot,now+1000);
  assert.equal(rows[0].running,true);assert.match(rows[0].cloud[0].statusLabel,/no confirma qué perfil/);assert.equal(rows[1].running,false);assert.equal(rows[1].cloud.length,0);
  assert.equal(summarize(dep,tasks,[],[],snapshot,now+FRESH_MS+1)[0].running,false);
  assert.equal(summarize(dep,tasks,[],[],{fetchedAt:now,jobs:[{...running,updatedAt:new Date(now-301000).toISOString()}]},now)[0].running,false);
  assert.equal(summarize(dep,tasks,[],[],null,now)[0].running,false);
});

test("completed cloud roles are projected without copying drafts, secrets, or permissions",()=>{
  const {projectJob}=require("./regi-hq-directory.js");
  const at="2026-12-30T19:00:00Z",row={job_id:"job",scope:"internal",title:"Revisión",status:"completed",updated_at:at,payload:{metadata:{sourceTaskId:"T1"},agentExecutions:[{agentType:"quality",mode:"offline_rules",completedAt:at,text:"PRIVATE_DRAFT",permissions:{token:"PRIVATE_TOKEN"}},{agentType:"quality",mode:"offline_rules",completedAt:at},{agentType:"content",mode:"unknown",completedAt:at}]}};
  const result=projectJob(row);
  assert.deepEqual(result.roles,[{role:"quality",label:"Calidad",mode:"reglas locales"}]);assert.doesNotMatch(JSON.stringify(result),/PRIVATE_/);
  assert.equal(projectJob({...row,status:"running"}).roles.length,0);
  assert.equal(projectJob({...row,payload:{metadata:{sourceTaskId:"T1"}}}).roles.length,0);
});

test("cloud refresh is expressly read-only and bounded with an expiration",()=>{
 const source=require("node:fs").readFileSync(require("node:path").join(__dirname,"regi-hq-directory.js"),"utf8");
 assert.match(source,/cloudButton\.addEventListener\("click"/);
 assert.match(source,/await client\.list\(\)/);
 assert.match(source,/candidates\.slice\(0,12\)/);
 assert.match(source,/await client\.detail\(row\.job_id\)/);
 assert.match(source,/snapshot=null/);
 assert.doesNotMatch(source,/client\.(create|runAgent|runAgentTeam|control|recover)\(/);
});

test("owner-facing directory renders catalogued profiles and cloud status only after explicit read",async()=>{
 const vm=require("node:vm"),fs=require("node:fs"),path=require("node:path");
 const source=fs.readFileSync(path.join(__dirname,"regi-hq-directory.js"),"utf8");
 const handlers=new Map(),storage=new Map();let calls=0,expiry=null,fail=false;
 const make=tag=>({tagName:tag.toUpperCase(),children:[],textContent:"",value:"",listeners:{},classList:{contains:()=>true},setAttribute(){},addEventListener(e,fn){this.listeners[e]=fn;},append(...nodes){this.children.push(...nodes)},appendChild(n){this.children.push(n)},replaceChildren(...nodes){this.children=nodes;if(tag==="select")this.value=nodes[0]?.value||""}});
 const view=make("section");
 storage.set("peluc_jarvis_tasks_v03",JSON.stringify([{id:"T1",department:"D01",agent:"Sara",status:"Pendiente",text:"Revisar datos"}]));
 const now=Date.now();
 const sandbox={document:{getElementById:id=>id==="sede3d"?view:null,createElement:make},localStorage:{getItem:k=>storage.get(k)},fetch:async()=>({json:async()=>({departments:[{id:"D01",name:"Dirección"},{id:"D02",name:"Calidad"}],agents:[{id:"A01",name:"Sara",departmentId:"D01",status:"registered_not_active"}]})}),setTimeout:cb=>(expiry=cb,1),clearTimeout:()=>{expiry=null},getRegiAiSession:async()=>"unused-by-mock",REGI_CLOUD_JOBS:{createClient:()=>({list:async()=>{calls++;if(fail)throw Error();return {jobs:[{scope:"internal",job_id:"id"}]};},detail:async()=>({job:{scope:"internal",job_id:"id",title:"Revisar datos",status:"running",updated_at:new Date(now).toISOString(),payload:{metadata:{sourceTaskId:"T1"}}}})})},addEventListener:(e,fn)=>handlers.set(e,fn),dispatchEvent:e=>handlers.get(e.type)?.(e),CustomEvent:class{constructor(type,options={}){this.type=type;this.detail=options.detail}}};
 vm.runInNewContext(source,sandbox);
 await new Promise(resolve=>setImmediate(resolve));
 const card=view.children[0],button=card.children[2],status=card.children[3],select=card.children[4],info=card.children[5];
 const flatten=n=>[n.textContent,...n.children.flatMap(flatten)].join(" ");
 assert.equal(calls,0);assert.match(flatten(info),/Perfil de catálogo; no activo/);assert.match(flatten(info),/Revisar datos/);
 await button.listeners.click();assert.equal(calls,1);assert.match(status.textContent,/1 vinculados a una sala/);assert.match(flatten(info),/Trabajo interno en ejecución registrado/);assert.equal(sandbox.REGI_HQ_ACTIVITY_ROWS()[0].running,true);
 select.value="D02";select.listeners.change();assert.match(flatten(info),/Planta 1 · Sala 2/);assert.doesNotMatch(flatten(info),/Trabajo interno en ejecución registrado/);
 fail=true;await button.listeners.click();assert.equal(expiry,null);assert.equal(sandbox.REGI_HQ_ACTIVITY_ROWS()[0].running,false);assert.match(status.textContent,/No se pudo consultar la nube/);
});

test("HQ explicit framing accounts for live sticky nav height and preserves focus and scene",()=>{
 const vm=require("node:vm"),fs=require("node:fs"),path=require("node:path");
 const source=fs.readFileSync(path.join(__dirname,"regi-hq-loader.js"),"utf8");
 let height=81,observed=null,callback=null,scrolled=null,focused=false,changed=[];
 const node=()=>({style:{},handlers:{},classList:{toggle(){}},querySelector(){return null},setAttribute(){},addEventListener(name,fn){this.handlers[name]=fn;}});
 const host=node();host.getBoundingClientRect=()=>({top:300});host.focus=opts=>{assert.equal(opts.preventScroll,true);focused=true;};
 const nav=node();nav.getBoundingClientRect=()=>({height});const view=node();view.style.setProperty=(k,v)=>changed.push([k,v]);
 const frame=node(),art=node(),explore=node(),status=node(),canvas=node();
 const nodes={regi3dStatus:status,regiHQArt:art,regiHQExplore:explore,'regi-tower-3d':canvas,regiHQFrame:frame,nav,sede3d:view};
 const window={scrollY:150,scrollTo:opts=>{scrolled=opts;},addEventListener(){},dispatchEvent(){}};
 class ResizeObserver {constructor(fn){callback=fn;}observe(el){observed=el;}}
 vm.runInNewContext(source,{document:{querySelector:()=>host,getElementById:id=>nodes[id]},window,ResizeObserver,CustomEvent:class{}});
 assert.equal(observed,nav);assert.deepEqual(changed,[["--regi-hq-nav-offset","93px"]]);
 height=130;callback();callback();assert.deepEqual(changed.at(-1),["--regi-hq-nav-offset","142px"]);assert.equal(changed.length,2);
 frame.handlers.click();assert.equal(focused,true);assert.equal(scrolled.top,308);assert.equal(scrolled.behavior,"instant");
 assert.equal(canvas.style.display,"none","framing must not implicitly start 3D");
});

test("HQ recovered context remains in last static mode until explicit Explore",async()=>{
 const vm=require("node:vm"),fs=require("node:fs"),path=require("node:path"),source=fs.readFileSync(path.join(__dirname,"regi-hq-loader.js"),"utf8");
 const node=()=>({style:{},handlers:{},attrs:{},classList:{toggle(k,v){this[k]=v}},setAttribute(k,v){this.attrs[k]=v},addEventListener(k,f){this.handlers[k]=f}});
 const host=node(),image=node();host.querySelector=()=>image;
 const ids=Object.fromEntries(["regi3dStatus","regiHQArt","regiHQTower","regiHQCampus","regiHQExplore","regi-tower-3d"].map(k=>[k,node()]));
 const listeners={},renderModes=[];let imports=0;
 const window={addEventListener(k,f){listeners[k]=f},dispatchEvent(e){if(e.type==="regi:hq-render-mode")renderModes.push(e.detail.interactive);listeners[e.type]?.(e)}};
 class Event {constructor(type,options={}){this.type=type;this.detail=options.detail}}
 vm.runInNewContext(source.replace("await import('./regi-tower-3d.js')","await loadModel()"),{document:{querySelector:()=>host,getElementById:k=>ids[k]},window,CustomEvent:Event,loadModel:async()=>{imports++;window.dispatchEvent(new Event("regi:hq-ready"))}});
 ids.regiHQCampus.handlers.click();
 await ids.regiHQExplore.handlers.click();assert.equal(imports,1);assert.equal(renderModes.at(-1),true);
 window.dispatchEvent(new Event("regi:hq-unavailable"));assert.equal(renderModes.at(-1),false);
 window.dispatchEvent(new Event("regi:hq-context-restored"));assert.equal(renderModes.at(-1),false);assert.equal(ids["regi-tower-3d"].style.display,"none");
 assert.match(ids.regi3dStatus.textContent,/VISTA CAMPUS.*3D RECUPERADO/);assert.equal(ids.regiHQCampus.attrs["aria-pressed"],"true");
 await ids.regiHQExplore.handlers.click();assert.equal(imports,1);assert.equal(renderModes.at(-1),true);assert.equal(ids["regi-tower-3d"].style.display,"block");
});
