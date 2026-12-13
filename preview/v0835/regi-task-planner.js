(function(root,factory){
 const api=factory();
 if(typeof module==="object"&&module.exports)module.exports=api;
 if(root)root.REGI_TASK_PLANNER=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(){
 "use strict";
 function analyzeTask(task,today){
  const t=task&&typeof task==="object"?task:{};
  const status=String(t.status||t.estado||"Pendiente").trim().toLowerCase();
  const completed=["completada","completado","completed"].includes(status);
  const priority=String(t.priority||t.prioridad||"Media").trim().toLowerCase();
  const due=String(t.dueDate||"").trim();
  const todayKey=String(today||new Date().toISOString().slice(0,10));
  const validDue=/^\\d{4}-\\d{2}-\\d{2}$/.test(due)&&!Number.isNaN(Date.parse(due+"T00:00:00Z"));
  const overdue=!completed&&validDue&&due<todayKey;
  const steps=Array.isArray(t.steps)?t.steps:[];
  const pendingSteps=steps.filter(step=>step&&step.done!==true).length;
  const missing=[];
  if(!String(t.department||t.departamento||"").trim())missing.push("asignar departamento");
  if(!steps.length)missing.push("definir pasos");
  if(!String(t.successCriteria||"").trim())missing.push("definir criterio de éxito");
  const warnings=[];
  if(!String(t.agent||t.agente||"").trim())warnings.push("sin agente asignado");
  if(!due)warnings.push("sin fecha límite");
  if(!String(t.evidence||"").trim()&&!completed)warnings.push("sin evidencia registrada");
  if(completed)return {state:"completed",label:"Completada",missing:[],warnings:[],pendingSteps:0,overdue:false};
  const state=missing.length?"needs_definition":pendingSteps>0?"steps_pending":"ready_for_review";
  const label=state==="needs_definition"?"Falta definir":state==="steps_pending"?"Pasos pendientes":"Lista para revisión";
  return {state,label,missing,warnings,pendingSteps,overdue};
 }
 function summarize(tasks,today){
  const rows=(Array.isArray(tasks)?tasks:[]).map((task,index)=>({task,index,analysis:analyzeTask(task,today)}));
  return {
   total:rows.length,
   open:rows.filter(x=>x.analysis.state!=="completed").length,
   needsDefinition:rows.filter(x=>x.analysis.state==="needs_definition").length,
   stepsPending:rows.filter(x=>x.analysis.state==="steps_pending").length,
   readyForReview:rows.filter(x=>x.analysis.state==="ready_for_review").length,
   overdue:rows.filter(x=>x.analysis.overdue).length,
   rows
  };
 }
 return {analyzeTask,summarize};
});