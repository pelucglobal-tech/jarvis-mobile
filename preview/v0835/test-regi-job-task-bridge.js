"use strict";
const test=require("node:test");
const assert=require("node:assert/strict");
const bridge=require("./regi-job-task-bridge");

test("convierte tarea REGI con pasos pendientes a trabajo interno",()=>{
 const j=bridge.toJobInput({id:"abc-123",text:"Preparar guion",department:"Aula Digital",successCriteria:"Guion revisado",steps:[{text:"Investigar",done:false},{text:"Escribir",done:false}]});
 assert.equal(j.id,"task_abc-123");assert.equal(j.scope,"internal");assert.equal(j.steps.length,2);assert.match(j.description,/Guion revisado/);
});
test("no incluye pasos ya completados",()=>{
 const j=bridge.toJobInput({id:"x",text:"Tarea",steps:[{text:"Hecho",done:true},{text:"Pendiente",done:false}]});
 assert.equal(j.steps.length,1);assert.equal(j.steps[0].title,"Pendiente");
});
test("crea paso de revisión cuando la tarea no tiene pasos definidos",()=>{
 const j=bridge.toJobInput({id:"x",text:"Tarea sin pasos"});
 assert.equal(j.steps.length,1);assert.match(j.steps[0].title,/registrar el resultado/);
});
test("rechaza tarea sin identificador",()=>assert.throws(()=>bridge.toJobInput({text:"Tarea"}),/source_task_id_required/));
test("rechaza tarea sin título",()=>assert.throws(()=>bridge.toJobInput({id:"x"}),/source_task_title_required/));
test("rechaza tarea principal completada",()=>assert.throws(()=>bridge.toJobInput({id:"x",text:"Tarea",status:"Completada"}),/source_task_already_completed/));
test("rechaza tarea cuyos pasos ya están todos completados",()=>assert.throws(()=>bridge.toJobInput({id:"x",text:"Tarea",steps:[{text:"Uno",done:true}]}),/source_task_has_no_pending_steps/));
test("limita el número de pasos pendientes",()=>{
 const steps=Array.from({length:51},(_,i)=>({text:"Paso "+i,done:false}));
 assert.throws(()=>bridge.toJobInput({id:"x",text:"Tarea",steps}),/source_task_too_many_steps/);
});
test("limita el texto de los pasos y el título",()=>{
 const j=bridge.toJobInput({id:"x",text:"T".repeat(200),steps:[{text:"P".repeat(220)}]});
 assert.equal(j.title.length,140);assert.equal(j.steps[0].title.length,180);
});
test("los trabajos generados son siempre de seguimiento interno",()=>{
 const j=bridge.toJobInput({id:"x",text:"Enviar una propuesta",steps:[{text:"Preparar borrador"}]});
 assert.equal(j.scope,"internal");assert.equal(j.description.includes("Enviar una propuesta"),false);
});
test("etiquetas de estado conocidas",()=>{
 assert.equal(bridge.statusLabel("running"),"En seguimiento");
 assert.equal(bridge.stepLabel("completed"),"Completado");
});
test("rechaza una tarea inválida no objeto",()=>assert.throws(()=>bridge.toJobInput(null),/source_task_invalid/));
