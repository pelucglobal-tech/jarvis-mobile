import test from "node:test";
import assert from "node:assert/strict";
import {createRequire} from "node:module";
const require=createRequire(import.meta.url);
const {toJobInput}=require("./regi-job-task-bridge.js");

test("excludes completed steps in English and Spanish",()=>{
 const job=toJobInput({id:"task-1",text:"Preparar informe",steps:[
  {text:"Paso terminado",status:"Completada"},
  {text:"Already done",status:"done"},
  {text:"Marked done",done:true},
  {text:"Pending step",status:"Pendiente"}
 ]});
 assert.equal(job.steps.length,1);
 assert.equal(job.steps[0].title,"Pending step");
});

test("rejects a task whose steps are all completed",()=>{
 assert.throws(()=>toJobInput({id:"task-2",text:"Tarea",steps:[
  {text:"Uno",status:"Completado"},{text:"Dos",estado:"completed"}
 ]}),/source_task_has_no_pending_steps/);
});

test("supports tasks without explicit steps using a review placeholder",()=>{
 const job=toJobInput({id:"task-3",text:"Revisar oportunidad"});
 assert.equal(job.steps.length,1);
 assert.match(job.steps[0].title,/Revisar la tarea/);
});

test("recognizes completed tasks from Spanish and English status fields or completed steps",()=>{
 const bridge=require("./regi-job-task-bridge.js");
 assert.equal(bridge.isTaskCompleted({id:"a",text:"A",estado:"Completada"}),true);
 assert.equal(bridge.isTaskCompleted({id:"b",text:"B",status:"done"}),true);
 assert.equal(bridge.isTaskCompleted({id:"c",text:"C",steps:[{text:"One",status:"Completado"},{text:"Two",done:true}]}),true);
 assert.equal(bridge.isTaskCompleted({id:"d",text:"D",steps:[{text:"One",status:"Pendiente"}]}),false);
});

test("rejects completed source tasks and malformed source records",()=>{
 assert.throws(()=>toJobInput({id:"task-4",text:"Ya hecha",status:"Completada"}),/source_task_already_completed/);
 assert.throws(()=>toJobInput(null),/source_task_invalid/);
});

test("does not let a pending English status hide a completed Spanish status",()=>{
 const bridge=require("./regi-job-task-bridge.js");
 const task={id:"task-5",text:"Ya completada",status:"pending",estado:"Completada"};
 assert.equal(bridge.isTaskCompleted(task),true);
 assert.throws(()=>toJobInput(task),/source_task_already_completed/);
});

test("does not let a pending Spanish status hide a completed English status",()=>{
 const bridge=require("./regi-job-task-bridge.js");
 const task={id:"task-6",text:"Already completed",status:"completed",estado:"Pendiente"};
 assert.equal(bridge.isTaskCompleted(task),true);
 assert.throws(()=>toJobInput(task),/source_task_already_completed/);
});
