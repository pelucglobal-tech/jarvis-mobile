(function(root,factory){
  "use strict";
  const api=factory();
  if(typeof module==="object"&&module.exports)module.exports=api;
  if(root)root.REGI_JOB_TASK_BRIDGE=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(){
  "use strict";
  const clean=(v,max)=>String(v==null?"":v).trim().slice(0,max);
  const completed=v=>["completada","completado","completed","done"].includes(clean(v,30).toLowerCase());
  const taskCompleted=task=>completed(task.status)||completed(task.estado);
  const stepCompleted=step=>!!step&&typeof step==="object"&&(step.done===true||completed(step.status)||completed(step.estado));
  function toJobInput(task){
    if(!task||typeof task!=="object"||Array.isArray(task))throw new Error("source_task_invalid");
    const sourceId=clean(task.id,100),title=clean(task.text||task.title,140);
    if(!sourceId)throw new Error("source_task_id_required");
    if(!title)throw new Error("source_task_title_required");
    if(taskCompleted(task))throw new Error("source_task_already_completed");
    const sourceSteps=Array.isArray(task.steps)?task.steps:[];
    const pending=sourceSteps.filter(s=>s&& !stepCompleted(s));
    if(sourceSteps.length&&!pending.length)throw new Error("source_task_has_no_pending_steps");
    if(pending.length>50)throw new Error("source_task_too_many_steps");
    const steps=(pending.length?pending:[{text:"Revisar la tarea y registrar el resultado",done:false}]).map((step,index)=>{
      const stepTitle=clean(typeof step==="string"?step:step.text||step.title,180);
      if(!stepTitle)throw new Error("source_step_title_required");
      return {id:"step_"+(index+1),title:stepTitle,maxAttempts:2};
    });
    const details=[
      task.department?"Departamento: "+clean(task.department,80):"",
      task.successCriteria?"Criterio de éxito: "+clean(task.successCriteria,500):"",
      task.dueDate?"Fecha límite registrada: "+clean(task.dueDate,40):""
    ].filter(Boolean).join("\n");
    return {
      id:"task_"+sourceId.slice(0,90),
      title,
      description:("Seguimiento interno de la tarea REGI "+sourceId+(details?"\n"+details:"")).slice(0,1000),
      scope:"internal",
      steps
    };
  }
  function isTaskCompleted(task){
    if(!task||typeof task!=="object"||Array.isArray(task))return false;
    if(taskCompleted(task))return true;
    const steps=Array.isArray(task.steps)?task.steps:[];
    return steps.length>0&&steps.every(stepCompleted);
  }
  function statusLabel(status){
    return ({queued:"Preparado",running:"En seguimiento",paused:"Pausado",blocked:"Bloqueado",completed:"Seguimiento completado",failed:"Fallido",cancelled:"Cancelado"})[status]||"Estado desconocido";
  }
  function stepLabel(status){
    return ({pending:"Pendiente",running:"En revisión",completed:"Completado",failed:"Fallido"})[status]||"Desconocido";
  }
  return {toJobInput,isTaskCompleted,statusLabel,stepLabel};
});
