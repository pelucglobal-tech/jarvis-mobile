"use strict";
const assert=require("node:assert/strict");
const planner=require("./regi-task-planner.js");
const today="2026-12-13";
let a=planner.analyzeTask({status:"Pendiente",priority:"Alta",dueDate:"2026-12-12",department:"Aula",steps:[{text:"Guion",done:false}],successCriteria:"Guion revisado"},today);
assert.equal(a.state,"steps_pending");assert.equal(a.overdue,true);assert.equal(a.pendingSteps,1);assert.deepEqual(a.missing,[]);
a=planner.analyzeTask({status:"Pendiente",agent:"Agente",steps:[],successCriteria:"Listo"},today);
assert.equal(a.state,"needs_definition");assert.deepEqual(a.missing,["asignar departamento","definir pasos"]);assert.ok(a.warnings.includes("sin fecha límite"));
a=planner.analyzeTask({status:"Completada",dueDate:"2026-01-01"},today);
assert.equal(a.state,"completed");assert.equal(a.overdue,false);
a=planner.analyzeTask({status:"En proceso",department:"I+D",steps:[{text:"Investigar",done:true}],successCriteria:"Informe",dueDate:"2026-12-14"},today);
assert.equal(a.state,"ready_for_review");assert.equal(a.overdue,false);
const summary=planner.summarize([
 {status:"Pendiente",department:"A",steps:[],successCriteria:""},
 {status:"Completada"},
 {status:"En proceso",department:"B",steps:[{done:false}],successCriteria:"X",dueDate:"2026-12-12"}
],today);
assert.equal(summary.total,3);assert.equal(summary.open,2);assert.equal(summary.needsDefinition,1);assert.equal(summary.overdue,1);
console.log("Task planner tests: 5 scenarios passed");
