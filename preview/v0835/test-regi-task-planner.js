"use strict";const assert=require("node:assert/strict");const p=require("./regi-task-planner.js");const today="2026-12-13",context={departments:[{name:"Aula Digital"},{name:"I+D"}],agents:[{name:"Agente Aula",department:"Aula Digital"},{name:"Agente I+D",department:"I+D"}],objectives:[{id:"obj-1",title:"Piloto",status:"Activo"},{id:"obj-2",title:"Pausa",status:"En pausa"}]};let a=p.analyzeTask({status:"Pendiente",dueDate:"2026-12-12",department:"Aula Digital",agent:"Agente Aula",steps:[{text:"Guion",done:false}],successCriteria:"Guion revisado",evidence:"Borrador",objectiveId:"obj-1"},today,context);assert.equal(a.state,"steps_pending");assert.equal(a.overdue,true);assert.equal(a.pendingSteps,1);assert.deepEqual(a.missing,[]);assert.deepEqual(a.warnings,[]);a=p.analyzeTask({status:"Pendiente",agent:"Agente Aula",steps:[],successCriteria:"Listo"},today,context);assert.equal(a.state,"needs_definition");assert.deepEqual(a.missing,["asignar departamento","definir pasos"]);assert.ok(a.warnings.includes("sin fecha límite"));a=p.analyzeTask({status:"Completada",dueDate:"2026-01-01"},today,context);assert.equal(a.state,"completed");assert.equal(a.overdue,false);const tasks=[{id:"A",text:"Investigar",status:"Pendiente",steps:[{done:true}],successCriteria:"Notas"},{id:"B",text:"Informe",status:"Pendiente",department:"Aula Digital",steps:[{done:false}],successCriteria:"Informe",dependsOn:["A"]}];a=p.analyzeTask(tasks[1],today,{...context,tasks});assert.equal(a.state,"blocked_dependencies");assert.deepEqual(a.blockedDependencies,["Investigar"]);tasks[0].status="Completada";a=p.analyzeTask(tasks[1],today,{...context,tasks});assert.equal(a.state,"steps_pending");const cycle=[{id:"A",dependsOn:["B"]},{id:"B",dependsOn:["A"]}];assert.equal(p.dependencyCycle("A",cycle),true);assert.equal(p.validateDependencies(cycle[0],cycle).valid,false);assert.equal(p.validateDependencies({id:"C",dependsOn:["missing"]},cycle).valid,false);a=p.analyzeTask({status:"En proceso",department:"I+D",agent:"Agente Aula",steps:[{done:true}],successCriteria:"Informe",dueDate:"2026-12-14",objectiveId:"obj-2"},today,context);assert.equal(a.state,"ready_for_review");assert.ok(a.warnings.includes("el agente pertenece a otro departamento"));assert.ok(a.warnings.includes("el objetivo vinculado está en pausa"));a=p.analyzeTask({status:"Pendiente",department:"Desconocido",agent:"Fantasma",steps:[{done:false}],successCriteria:"X",dueDate:"fecha",objectiveId:"missing"},today,context);assert.ok(a.warnings.includes("el departamento asignado no está registrado"));assert.ok(a.warnings.includes("el agente asignado no está registrado"));assert.ok(a.warnings.includes("la fecha límite no tiene un formato válido"));assert.ok(a.warnings.includes("el objetivo vinculado ya no existe"));const s=p.summarize([{status:"Pendiente",department:"Aula Digital",steps:[],successCriteria:""},{status:"Completada"},{status:"En proceso",department:"I+D",steps:[{done:false}],successCriteria:"X",dueDate:"2026-12-12"}],today,context);assert.equal(s.total,3);assert.equal(s.open,2);assert.equal(s.needsDefinition,1);assert.equal(s.overdue,1);const ranked=[{id:"pre",text:"Tarea previa",status:"Pendiente",priority:"Baja",department:"Aula Digital",steps:[{done:false}],successCriteria:"Completar",dueDate:"2026-12-20"},{id:"blocked",text:"Tarea dependiente",status:"Pendiente",priority:"Alta",department:"Aula Digital",steps:[{done:false}],successCriteria:"Publicar",dueDate:"2026-12-14",dependsOn:["pre"]},{id:"free",text:"Tarea disponible",status:"Pendiente",priority:"Alta",department:"Aula Digital",steps:[{done:false}],successCriteria:"Revisar",dueDate:"2026-12-15"}];let order=p.rankTasks(ranked,today,context);assert.deepEqual(order.map(x=>x.task.id),["free","pre","blocked"]);assert.equal(order[2].blocked,true);assert.match(order[2].recommendation,/No iniciar/);ranked[0].status="Completada";order=p.rankTasks(ranked,today,context);assert.deepEqual(order.map(x=>x.task.id),["blocked","free"]);assert.equal(order[0].blocked,false);const cyclic=[{id:"x",status:"Pendiente",department:"Aula Digital",steps:[{done:false}],successCriteria:"X",dependsOn:["y"]},{id:"y",status:"Pendiente",department:"Aula Digital",steps:[{done:false}],successCriteria:"Y",dependsOn:["x"]}];order=p.rankTasks(cyclic,today,context);assert.equal(order.every(x=>x.blocked),true);const workloadAgents=[{name:"Agente A",department:"Aula Digital",status:"active",permissions:{readTasks:true}},{name:"Agente B",department:"Aula Digital",status:"active",permissions:{readTasks:true}},{name:"Agente C",department:"I+D",status:"active",permissions:{readTasks:true}}];const workloadDepartments=[{name:"Aula Digital"},{name:"I+D"}];const workloadTasks=[{id:"a1",text:"Carga A",status:"Pendiente",priority:"Alta",department:"Aula Digital",agent:"Agente A",dueDate:"2026-12-12"},{id:"b1",text:"Carga B",status:"Pendiente",priority:"Baja",department:"Aula Digital",agent:"Agente B"},{id:"new1",text:"Sin asignar uno",status:"Pendiente",priority:"Alta",department:"Aula Digital",dueDate:"2026-12-15"},{id:"new2",text:"Sin asignar dos",status:"Pendiente",priority:"Baja",department:"Aula Digital"},{id:"orphan",text:"Sin agente de I+D",status:"Pendiente",priority:"Media",department:"I+D"},{id:"done",text:"Terminada",status:"Completada",priority:"Alta",department:"Aula Digital"}];const report=p.workloadReport(workloadDepartments,workloadAgents,workloadTasks,today);assert.equal(report.departments[0].openTasks,4);assert.equal(report.departments[0].unassignedTasks,2);assert.equal(report.departments[0].weightedLoad,9);assert.equal(report.agents[0].weightedLoad,4);assert.equal(report.agents[1].weightedLoad,1);assert.equal(report.suggestions[0].agent,"Agente B");assert.equal(report.suggestions[1].agent,"Agente A");assert.equal(report.suggestions[2].agent,"Agente C");assert.match(report.suggestions[0].reason,/sin aplicar/);assert.equal(workloadTasks[2].agent,undefined);const noAgent=p.workloadReport(workloadDepartments,[],[{id:"n",text:"Sin responsable",status:"Pendiente",department:"I+D"}],today);assert.equal(noAgent.suggestions[0].agent,null);assert.match(noAgent.suggestions[0].reason,/No hay agentes/);const stalled=p.stalledTaskReport([{id:"old",text:"Antigua",status:"Pendiente",createdAt:"2026-12-01T10:00:00Z",updatedAt:"2026-12-01T10:00:00Z",department:"Aula Digital",agent:"Agente Aula",steps:[{done:false}],successCriteria:"X"},{id:"recent",status:"Pendiente",createdAt:"2026-12-12T10:00:00Z",updatedAt:"2026-12-12T10:00:00Z"},{id:"blocked-old",text:"Bloqueada",status:"Pendiente",createdAt:"2026-12-01T00:00:00Z",updatedAt:"2026-12-01T00:00:00Z",department:"Aula Digital",agent:"Agente Aula",steps:[{done:false}],successCriteria:"X",dependsOn:["prev"]},{id:"done-old",status:"Completada",createdAt:"2026-12-01T00:00:00Z",updatedAt:"2026-12-01T00:00:00Z"},{id:"unknown",status:"Pendiente"},{id:"future",status:"Pendiente",updatedAt:"2026-12-20T00:00:00Z"} ,{id:"activity-new",status:"Pendiente",createdAt:"2026-12-01T00:00:00Z",updatedAt:"2026-12-01T00:00:00Z",executionLog:[{at:"2026-12-12T00:00:00Z"}]}],"2026-12-13",3,{...context,tasks:[{id:"prev",text:"Previo",status:"Pendiente"}]});assert.deepEqual(stalled.stalled.map(x=>x.task.id),["blocked-old","old"]);assert.equal(stalled.stalled[0].causes[0],"Depende de tareas previas pendientes");assert.equal(stalled.unknown[0].task.id,"unknown");assert.equal(stalled.futureTimestamps[0].task.id,"future");assert.equal(stalled.stalled.some(x=>x.task.id==="activity-new"),false);assert.equal(stalled.stalled.some(x=>x.task.id==="done-old"),false);const objectiveTasks=[{id:"ot1",text:"Guion",status:"Completada",department:"Aula Digital",objectiveId:"o1"},{id:"ot2",text:"Edición",status:"Pendiente",department:"Aula Digital",objectiveId:"o1",steps:[{done:false}],successCriteria:"Vídeo revisado",dependsOn:["pre"]},{id:"pre",text:"Preparar recursos",status:"Pendiente",department:"Aula Digital",steps:[{done:false}],successCriteria:"Recursos listos"},{id:"ot3",text:"Tarea de otro departamento",status:"Pendiente",department:"I+D",objectiveId:"o2"}];const objectiveReport=p.departmentObjectiveReport([{name:"Aula Digital"}],[{id:"o1",title:"Piloto Aula Digital",department:"Aula Digital",status:"Activo",dueDate:"2026-12-20"},{id:"o2",title:"Objetivo vencido",department:"Desconocido",status:"Activo",dueDate:"2026-12-12"},{id:"o3",title:"Sin tareas",department:"Aula Digital",status:"Activo"},{id:"o4",title:"Pausado",department:"Aula Digital",status:"En pausa"},{id:"o5",title:"Cerrado",department:"Aula Digital",status:"Completado"}],objectiveTasks,today,{...context,tasks:objectiveTasks});assert.equal(objectiveReport.total,5);assert.equal(objectiveReport.critical,1);assert.equal(objectiveReport.attention,1);assert.equal(objectiveReport.informational,3);const pilot=objectiveReport.rows.find(x=>x.id==="o1");assert.equal(pilot.alertLevel,"attention");assert.ok(pilot.alertReasons.some(x=>x.includes("bloqueadas")));assert.equal(pilot.progressPercent,50);assert.equal(pilot.completedTasks,1);assert.equal(pilot.blockedTasks,1);const overdueObjective=objectiveReport.rows.find(x=>x.id==="o2");assert.equal(overdueObjective.objectiveOverdue,true);assert.equal(overdueObjective.alertLevel,"critical");assert.ok(overdueObjective.alertReasons.length>0);assert.equal(overdueObjective.departmentKnown,false);assert.equal(overdueObjective.crossDepartmentTasks,1);assert.equal(objectiveReport.rows.find(x=>x.id==="o3").progressPercent,null);assert.equal(objectiveReport.rows.find(x=>x.id==="o3").dataStatus,"sin_datos");assert.match(objectiveReport.rows.find(x=>x.id==="o3").recommendation,/Vincular tareas/);assert.match(objectiveReport.rows.find(x=>x.id==="o4").recommendation,/pausa/);assert.equal(objectiveReport.rows.find(x=>x.id==="o4").alertLevel,"informational");assert.equal(objectiveReport.rows.find(x=>x.id==="o5").progressPercent,null);assert.equal(objectiveReport.rows.find(x=>x.id==="o5").openTasks,0);assert.equal(objectiveTasks[1].status,"Pendiente");
const inactiveOnly=p.workloadReport([{name:"Aula Digital"}],[{name:"Agente registrado",department:"Aula Digital",status:"registered_not_active",permissions:{readTasks:false,editTasks:false,useAI:false,externalContact:false,publish:false,spend:false}}],[{id:"pending-inactive",text:"No asignar",status:"Pendiente",department:"Aula Digital"}],today);
assert.equal(inactiveOnly.departments[0].agents,1);
assert.equal(inactiveOnly.departments[0].availableAgents,0);
assert.equal(inactiveOnly.suggestions[0].agent,null);
assert.match(inactiveOnly.suggestions[0].reason,/No hay agentes activos y habilitados/);
assert.equal(inactiveOnly.agents[0].available,false);
assert.equal(inactiveOnly.agents[0].openTasks,0);
const explicitActivation=p.workloadReport([{name:"Aula Digital"}],[
 {name:"Agente activo",department:"Aula Digital",status:"active",permissions:{readTasks:true,editTasks:false,useAI:false,externalContact:false,publish:false,spend:false}},
 {name:"Agente legado",department:"Aula Digital"}
],[{id:"pending-active",text:"Propuesta segura",status:"Pendiente",department:"Aula Digital"}],today);
assert.equal(explicitActivation.agents[0].available,true);
assert.equal(explicitActivation.agents[1].available,false);
assert.equal(explicitActivation.suggestions[0].agent,"Agente activo");
assert.match(explicitActivation.agents[1].unavailableReason,/activación expresa/);
const nonTaskPermission=p.workloadReport([{name:"Aula Digital"}],[{name:"Solo finanzas",department:"Aula Digital",status:"active",permissions:{spend:true,publish:false,readTasks:false,editTasks:false}}],[{id:"task-no-permission",text:"No asignar",status:"Pendiente",department:"Aula Digital"}],today);
assert.equal(nonTaskPermission.agents[0].available,false);
assert.equal(nonTaskPermission.suggestions[0].agent,null);
assert.match(nonTaskPermission.agents[0].unavailableReason,/permiso de lectura o edición de tareas/);

console.log("Task planner tests: workload, stalled-task and department-objective recommendations passed");
const resumeQueue=[
 {id:"q1",sourceTaskId:"active",status:"in_progress",sourceStatus:"En proceso",priority:"Alta",sourceSteps:[{text:"Guion",done:false}],sourceSuccessCriteria:"Guion listo",sourceEvidence:"",sourceDueDate:"2026-12-20",sourceObjectiveId:"",sourceAgent:"Agente Aula",sourceUpdatedAt:"2026-12-10T00:00:00Z"},
 {id:"q2",sourceTaskId:"queued",status:"queued"},
 {id:"q3",sourceTaskId:"blocked",status:"blocked"},
 {id:"q4",sourceTaskId:"missing",status:"in_progress"},
 {id:"q5",sourceTaskId:"done",status:"in_progress"},
 {id:"q6",sourceTaskId:"active2",status:"in_progress",sourceStatus:"En proceso",priority:"Alta",sourceSteps:[{text:"Paso",done:false}],sourceSuccessCriteria:"OK",sourceEvidence:"",sourceDueDate:"",sourceObjectiveId:"",sourceAgent:"Agente Aula",sourceUpdatedAt:"2026-12-13T00:00:00Z"},
 {id:"q7",sourceTaskId:"cancel",status:"cancelled"},
 {id:"q8",sourceTaskId:"no-date",status:"in_progress"},
 {id:"q9",sourceTaskId:"future-date",status:"in_progress"}
];
const resumeTasks=[
 {id:"active",text:"Tarea activa",status:"En proceso",priority:"Alta",department:"Aula Digital",agent:"Agente Aula",steps:[{text:"Guion",done:false}],successCriteria:"Guion listo",updatedAt:"2026-12-09T00:00:00Z",dependsOn:[]},
 {id:"queued",text:"Aún no iniciada",status:"Pendiente"},
 {id:"blocked",text:"Bloqueada",status:"Pendiente"},
 {id:"done",text:"Ya acabada",status:"Completada"},
 {id:"active2",text:"Actividad reciente",status:"En proceso",priority:"Alta",department:"Aula Digital",agent:"Agente Aula",steps:[{text:"Paso",done:false}],successCriteria:"OK",updatedAt:"2026-12-13T00:00:00Z"},
 {id:"no-date",text:"Sin actividad registrada",status:"En proceso",createdAt:"2026-12-01T00:00:00Z",steps:[]},
 {id:"future-date",text:"Fecha futura",status:"En proceso",updatedAt:"2026-12-14T00:00:00Z",steps:[]}
];
const resume=p.resumeTaskReport(resumeTasks,resumeQueue,today,3,context);
assert.equal(resume.total,8);assert.equal(resume.readyForReview,4);assert.equal(resume.notStarted,1);assert.equal(resume.blocked,2);
assert.equal(resume.rows.find(x=>x.item.id==="q1").kind,"resume_review");
assert.ok(resume.rows.find(x=>x.item.id==="q1").changedFields.includes("updatedAt"));
assert.equal(resume.rows.find(x=>x.item.id==="q2").kind,"not_started");
assert.equal(resume.rows.find(x=>x.item.id==="q3").kind,"blocked");
assert.equal(resume.rows.find(x=>x.item.id==="q4").kind,"missing_source");
assert.equal(resume.rows.find(x=>x.item.id==="q5").kind,"source_completed");
assert.equal(resume.rows.find(x=>x.item.id==="q6").ageDays,0);
assert.equal(resume.rows.find(x=>x.item.id==="q8").ageDays,null);
assert.ok(resume.rows.find(x=>x.item.id==="q8").reasons.some(x=>x.includes("No hay una fecha fiable")));
assert.equal(resume.rows.find(x=>x.item.id==="q9").ageDays,-1);
assert.ok(resume.rows.find(x=>x.item.id==="q9").reasons.some(x=>x.includes("fecha futura")));
assert.equal(resume.rows.some(x=>x.item.id==="q7"),false);
assert.equal(resume.rows.every(x=>x.safeToResume===false),true);
assert.equal(resume.duplicateSourceLinks,0);
const integrityQueue=[
 {id:"dup-a",sourceTaskId:"active",status:"in_progress"},
 {id:"dup-b",sourceTaskId:" active ",status:"running"},
 {id:"unknown",sourceTaskId:"active2",status:"mystery"},
 {id:"unlinked",status:"running"}
];
const integrity=p.resumeTaskReport(resumeTasks,integrityQueue,today,3,context);
assert.equal(integrity.duplicateSourceLinks,1);
assert.equal(integrity.integrityIssueCount,4);
assert.ok(integrity.rows.find(x=>x.item.id==="dup-a").queueIntegrityIssues.some(x=>x.includes("varias entradas")));
assert.ok(integrity.rows.find(x=>x.item.id==="unknown").queueIntegrityIssues.some(x=>x.includes("no reconocido")));
assert.ok(integrity.rows.find(x=>x.item.id==="unlinked").queueIntegrityIssues.some(x=>x.includes("Falta el identificador")));
assert.equal(integrity.rows.every(x=>x.safeToResume===false),true);
assert.equal(integrity.duplicateQueueIds,0);
assert.equal(integrity.safeToResume,false);
const duplicateQueueIds=p.resumeTaskReport(resumeTasks,[
 {id:"same-entry",sourceTaskId:"active",status:"paused"},
 {id:"same-entry",sourceTaskId:"active2",status:"failed"},
 {sourceTaskId:"no-date",status:"running"}
],today,3,context);
assert.equal(duplicateQueueIds.duplicateQueueIds,1);
assert.ok(duplicateQueueIds.rows.find(x=>x.item.id==="same-entry").queueIntegrityIssues.some(x=>x.includes("identificador de esta entrada")));
assert.ok(duplicateQueueIds.rows.find(x=>!x.item.id).queueIntegrityIssues.some(x=>x.includes("no tiene identificador propio")));
assert.equal(duplicateQueueIds.requiresOwnerReview,true);
assert.equal(duplicateQueueIds.safeToResume,false);
const normalizedQueue=p.resumeTaskReport(resumeTasks,[
 {id:"queued-spaces",sourceTaskId:"active",status:" QUEUED "},
 {id:"blocked-spaces",sourceTaskId:"active",status:" BLOCKED "},
 {id:"queued-orphan",sourceTaskId:"not-present",status:"queued"},
 {id:"blocked-completed",sourceTaskId:"done",status:"blocked"}
],today,3,context);
assert.equal(normalizedQueue.rows.find(x=>x.item.id==="queued-spaces").kind,"not_started");
assert.equal(normalizedQueue.rows.find(x=>x.item.id==="blocked-spaces").kind,"blocked");
assert.equal(normalizedQueue.rows.every(x=>x.safeToResume===false),true);
assert.equal(normalizedQueue.missingSourceLinks,1);
assert.equal(normalizedQueue.completedSourceLinks,1);
assert.ok(normalizedQueue.rows.find(x=>x.item.id==="queued-orphan").queueIntegrityIssues.some(x=>x.includes("origen no existe")));
assert.ok(normalizedQueue.rows.find(x=>x.item.id==="blocked-completed").queueIntegrityIssues.some(x=>x.includes("origen ya figura completada")));

const dependencyTasks=[
 {id:"done-prereq",text:"Base completada",status:"Completada"},
 {id:"first",text:"Primera tarea",status:"Pendiente",department:"Aula Digital",steps:[{text:"Paso",done:false}],successCriteria:"OK",dependsOn:["done-prereq"]},
 {id:"second",text:"Segunda tarea",status:"Pendiente",department:"Aula Digital",steps:[{text:"Paso",done:false}],successCriteria:"OK",dependsOn:["first"]},
 {id:"waiting",text:"En espera",status:"Pendiente",department:"Aula Digital",steps:[{text:"Paso",done:false}],successCriteria:"OK",dependsOn:["first"]},
 {id:"missing-dep",text:"Dependencia ausente",status:"Pendiente",department:"Aula Digital",steps:[{text:"Paso",done:false}],successCriteria:"OK",dependsOn:["not-here"]},
 {id:"cycle-a",text:"Ciclo A",status:"Pendiente",department:"Aula Digital",steps:[{text:"Paso",done:false}],successCriteria:"OK",dependsOn:["cycle-b"]},
 {id:"cycle-b",text:"Ciclo B",status:"Pendiente",department:"Aula Digital",steps:[{text:"Paso",done:false}],successCriteria:"OK",dependsOn:["cycle-a"]},
 {id:"define",text:"Falta definición",status:"Pendiente",department:"Aula Digital",steps:[],successCriteria:"",dependsOn:[]}
];
const depPlan=p.dependencyPlan(dependencyTasks,today,context);
assert.equal(depPlan.total,7);assert.equal(depPlan.ready,1);assert.equal(depPlan.waiting,2);assert.equal(depPlan.invalid,3);assert.equal(depPlan.needsDefinition,1);
assert.deepEqual(depPlan.ordered.map(x=>x.id),["first","second","waiting"]);
assert.equal(depPlan.rows.find(x=>x.id==="waiting").waitingDependencies[0],"Primera tarea");
assert.equal(depPlan.rows.find(x=>x.id==="missing-dep").missingDependencies[0],"not-here");
assert.equal(depPlan.rows.find(x=>x.id==="cycle-a").cycle,true);
assert.equal(depPlan.rows.find(x=>x.id==="define").kind,"needs_definition");
assert.equal(dependencyTasks[1].status,"Pendiente");

const coordinationTasks=[
 {id:"research",text:"Investigar fuentes",status:"Pendiente",department:"Investigación",agent:"Agente I+D"},
 {id:"lesson",text:"Preparar lección",status:"Pendiente",department:"Aula Digital",agent:"Agente inexistente",dependsOn:["research"]},
 {id:"orphan",text:"Tarea sin equipo",status:"Pendiente"},
 {id:"done-team",text:"Tarea cerrada",status:"Completada"}
];
const coordination=p.coordinationReport(coordinationTasks,[{name:"Investigación"},{name:"Aula Digital"}],[{name:"Agente I+D",department:"Investigación"}]);
assert.equal(coordination.total,2);assert.equal(coordination.handoffCount,1);assert.equal(coordination.issueCount,3);
assert.equal(coordination.rows.find(x=>x.id==="lesson").handoffs[0].from,"Investigación");
assert.equal(coordination.rows.find(x=>x.id==="lesson").handoffs[0].to,"Aula Digital");
assert.equal(coordination.rows.find(x=>x.id==="lesson").handoffs[0].sourceAgent,"Agente I+D");
assert.equal(coordination.rows.find(x=>x.id==="lesson").handoffs[0].targetAgent,"Agente inexistente");
assert.equal(coordination.rows.find(x=>x.id==="lesson").handoffs[0].dependencyStatus,"pending");
assert.equal(coordination.rows.find(x=>x.id==="lesson").handoffs[0].requiresOwnerApproval,true);
assert.equal(coordination.rows.find(x=>x.id==="lesson").handoffs[0].handoffApplied,false);
assert.equal(coordination.rows.find(x=>x.id==="lesson").handoffs[0].executionAllowed,false);
assert.equal(coordination.rows.find(x=>x.id==="lesson").handoffs[0].deliverable,"Entregable por confirmar");
const duplicateReport=p.duplicateTaskReport([
 {id:"dup-1",text:"Preparar Guion",status:"Pendiente",department:"Aula Digital",agent:"Agente A"},
 {id:"dup-2",text:"preparar   guion",status:"En proceso",department:"Aula Digital",agent:"Agente B"},
 {id:"different-dept",text:"Preparar Guion",status:"Pendiente",department:"Investigación"},
 {id:"completed-dup",text:"Preparar Guion",status:"Completada",department:"Aula Digital"},
 {id:"accent-1",text:"Revisión de vídeo",status:"Pendiente",department:"Media"},
 {id:"accent-2",text:"Revision de video",status:"Pendiente",department:"Media"}
]);
assert.equal(duplicateReport.openTasks,5);
assert.equal(duplicateReport.duplicateGroups,2);
assert.equal(duplicateReport.duplicateTasks,4);
assert.equal(duplicateReport.groups.find(x=>x.department==="Aula Digital").count,2);
assert.equal(duplicateReport.groups.find(x=>x.department==="Media").count,2);
assert.equal(duplicateReport.groups.every(x=>x.requiresOwnerReview&&x.automaticMerge===false&&x.automaticDeletion===false),true);
assert.equal(duplicateReport.reviewOnly,true);

assert.ok(coordination.rows.find(x=>x.id==="lesson").issues.includes("Agente no registrado: Agente inexistente"));
assert.ok(coordination.rows.find(x=>x.id==="orphan").issues.includes("Sin departamento asignado"));
assert.equal(coordination.rows.some(x=>x.id==="done-team"),false);
assert.equal(coordination.executionAllowed,false);
assert.equal(coordination.requiresOwnerReview,true);
assert.equal(coordination.tasksWithIssues,2);
assert.equal(coordination.tasksWithHandoffs,1);
const missingDependencyCoordination=p.coordinationReport([
 {id:"needs-prior",text:"Continuar",status:"Pendiente",department:"Aula Digital",agent:"Agente Aula",dependsOn:["missing-prior"]}
],[{name:"Aula Digital"}],[{name:"Agente Aula",department:"Aula Digital"}]);
assert.equal(missingDependencyCoordination.missingDependencyCount,1);
assert.ok(missingDependencyCoordination.rows[0].issues.includes("Dependencia no encontrada: missing-prior"));
assert.equal(missingDependencyCoordination.executionAllowed,false);
const cyclicCoordination=p.coordinationReport([
 {id:"cycle-a",text:"A",status:"Pendiente",department:"Aula Digital",agent:"Agente Aula",dependsOn:["cycle-b","cycle-b"]},
 {id:"cycle-b",text:"B",status:"Pendiente",department:"Aula Digital",agent:"Agente Aula",dependsOn:["cycle-a"]}
],[{name:"Aula Digital"}],[{name:"Agente Aula",department:"Aula Digital"}]);
assert.ok(cyclicCoordination.rows.find(x=>x.id==="cycle-a").issues.includes("Hay dependencias repetidas."));
assert.ok(cyclicCoordination.rows.every(x=>x.issues.includes("Se ha detectado una dependencia circular.")));
assert.equal(cyclicCoordination.requiresOwnerReview,true);
assert.equal(cyclicCoordination.executionAllowed,false);
const agentReadinessCoordination=p.coordinationReport([
 {id:"inactive-task",text:"Tarea con agente inactivo",status:"Pendiente",department:"Aula Digital",agent:"Agente Inactivo"},
 {id:"permission-task",text:"Tarea sin permiso",status:"Pendiente",department:"Aula Digital",agent:"Agente Limitado"}
],[{name:"Aula Digital"}],[
 {name:"Agente Inactivo",department:"Aula Digital",status:"paused",permissions:{readTasks:true}},
 {name:"Agente Limitado",department:"Aula Digital",status:"active",permissions:{readTasks:false,editTasks:false}}
]);
assert.ok(agentReadinessCoordination.rows.find(x=>x.id==="inactive-task").issues.some(x=>x.includes("no está activo")));
assert.ok(agentReadinessCoordination.rows.find(x=>x.id==="permission-task").issues.some(x=>x.includes("no tiene permiso")));
assert.equal(agentReadinessCoordination.executionAllowed,false);

const ambiguousAgentCoordination=p.coordinationReport([
 {id:"ambiguous-agent-task",text:"Tarea con agente ambiguo",status:"Pendiente",department:"Aula Digital",agent:"Agente Duplicado"}
],[{name:"Aula Digital"}],[
 {name:"Agente Duplicado",department:"Aula Digital",status:"active",permissions:{readTasks:true}},
 {name:"Agente Duplicado",department:"Aula Digital",status:"active",permissions:{editTasks:true}}
]);
assert.equal(ambiguousAgentCoordination.duplicateAgentNameCount,1);
assert.ok(ambiguousAgentCoordination.rows[0].issues.some(x=>x.includes("varios agentes registrados con el mismo nombre")));
assert.equal(ambiguousAgentCoordination.requiresOwnerReview,true);
assert.equal(ambiguousAgentCoordination.executionAllowed,false);

const ambiguousDepartmentCoordination=p.coordinationReport([
 {id:"ambiguous-department-task",text:"Tarea con departamento ambiguo",status:"Pendiente",department:"Aula Digital",agent:"Agente Aula"}
],[{name:"Aula Digital"},{name:"Aula Digital"}],[{name:"Agente Aula",department:"Aula Digital",status:"active",permissions:{readTasks:true}}]);
assert.equal(ambiguousDepartmentCoordination.duplicateDepartmentNameCount,1);
assert.ok(ambiguousDepartmentCoordination.rows[0].issues.some(x=>x.includes("varios departamentos registrados con el mismo nombre")));
assert.equal(ambiguousDepartmentCoordination.requiresOwnerReview,true);
assert.equal(ambiguousDepartmentCoordination.executionAllowed,false);

const ambiguousTaskIds=p.coordinationReport([
 {id:"same-task-id",text:"Primera tarea",status:"Pendiente",department:"Aula Digital",agent:"Agente Aula"},
 {id:"same-task-id",text:"Segunda tarea",status:"Pendiente",department:"Aula Digital",agent:"Agente Aula"},
 {text:"Tarea sin ID",status:"Pendiente",department:"Aula Digital",agent:"Agente Aula"}
],[{name:"Aula Digital"}],[{name:"Agente Aula",department:"Aula Digital",status:"active",permissions:{readTasks:true}}]);
assert.equal(ambiguousTaskIds.duplicateTaskIdCount,2);
assert.equal(ambiguousTaskIds.missingTaskIdCount,1);
assert.ok(ambiguousTaskIds.rows.filter(x=>x.id==="same-task-id").every(x=>x.issues.some(issue=>issue.includes("identificador de la tarea está duplicado"))));
assert.ok(ambiguousTaskIds.rows.some(x=>x.task==="Tarea sin ID"&&x.issues.includes("La tarea no tiene identificador propio.")));
assert.equal(ambiguousTaskIds.requiresOwnerReview,true);
assert.equal(ambiguousTaskIds.executionAllowed,false);




const decomposition=p.draftSubtasks([
 {id:"parent-1",text:"Crear lección",status:"Pendiente",department:"Aula Digital",priority:"Alta",dependsOn:["research"],steps:[{text:"Investigar",done:true},{text:"Escribir guion",done:false},{text:"Preparar storyboard",done:false},{text:"",done:false}]},
 {id:"parent-2",text:"Tarea sin pasos",status:"Pendiente",steps:[]},
 {id:"parent-3",text:"Tarea terminada",status:"Completada",steps:[{text:"No generar",done:false}]},
 {text:"Sin identificador",status:"Pendiente",steps:[{text:"No generar",done:false}]}
]);
assert.equal(decomposition.parentCount,1);
assert.equal(decomposition.subtaskCount,2);
const proposed=decomposition.groups[0].proposals;
assert.equal(proposed[0].id,"draft:parent-1:1");
assert.equal(proposed[0].title,"Crear lección — Escribir guion");
assert.equal(proposed[0].department,"Aula Digital");
assert.equal(proposed[0].priority,"Alta");
assert.deepEqual(proposed[0].dependsOn,[]);
assert.deepEqual(proposed[0].blockedByParentDependencies,["research"]);
assert.deepEqual(proposed[1].dependsOn,["draft:parent-1:1"]);
assert.equal(proposed[0].agent,null);
assert.equal(proposed[0].requiresOwnerApproval,true);
assert.equal(proposed[0].persisted,false);
assert.equal(proposed[0].executionAllowed,false);
assert.equal(tasks.length,2);
assert.equal(proposed[0].stepIndex,1);

const ambiguousWorkload=p.workloadReport(
 [{name:"Aula Digital"}],
 [
  {name:"Agente repetido",department:"Aula Digital",status:"active",permissions:{readTasks:true}},
  {name:"Agente repetido",department:"Aula Digital",status:"active",permissions:{editTasks:true}}
 ],
 [{id:"ambiguous-workload-task",text:"Tarea sin agente",status:"Pendiente",department:"Aula Digital"}],
 today
);
assert.equal(ambiguousWorkload.agents.every(a=>a.available===false),true);
assert.ok(ambiguousWorkload.agents.every(a=>a.unavailableReason.includes("nombre del agente está duplicado")));
assert.equal(ambiguousWorkload.suggestions[0].agent,null);
assert.equal(ambiguousWorkload.suggestions[0].reason.includes("No hay agentes activos"),true);


const ambiguousDepartmentWorkload=p.workloadReport(
 [{name:"Aula Digital"},{name:"Aula Digital"}],
 [{name:"Agente Aula",department:"Aula Digital",status:"active",permissions:{readTasks:true}}],
 [{id:"ambiguous-department-workload",text:"Tarea sin agente",status:"Pendiente",department:"Aula Digital"}],
 today
);
assert.equal(ambiguousDepartmentWorkload.duplicateDepartmentNameCount,1);
assert.equal(ambiguousDepartmentWorkload.agents[0].available,false);
assert.ok(ambiguousDepartmentWorkload.agents[0].unavailableReason.includes("departamento está duplicado"));
assert.equal(ambiguousDepartmentWorkload.suggestions[0].agent,null);
assert.ok(ambiguousDepartmentWorkload.suggestions[0].reason.includes("nombre duplicado"));

const ambiguousDepartmentAssignment=p.assignmentReadinessReport(
 [{id:"ambiguous-department-assignment",text:"Tarea en departamento ambiguo",status:"Pendiente",department:"Aula Digital",steps:[{text:"Preparar",done:false}],successCriteria:"OK"}],
 [{name:"Aula Digital"},{name:"Aula Digital"}],
 [{name:"Agente Aula",department:"Aula Digital",status:"active",permissions:{readTasks:true}}],
 today
);
assert.equal(ambiguousDepartmentAssignment.ambiguousDepartments,1);
assert.equal(ambiguousDepartmentAssignment.reviewRequired,1);
assert.equal(ambiguousDepartmentAssignment.rows[0].status,"ambiguous_department");
assert.equal(ambiguousDepartmentAssignment.rows[0].suggestedAgent,null);
assert.ok(ambiguousDepartmentAssignment.rows[0].issues.some(x=>x.includes("departamento está duplicado")));
assert.equal(ambiguousDepartmentAssignment.rows[0].executionAllowed,false);

const eligibleAgents=[
 {name:"Agente activo Aula",department:"Aula Digital",status:"active",permissions:{readTasks:true}},
 {name:"Agente inactivo Aula",department:"Aula Digital",status:"registered_not_active",permissions:{readTasks:true}},
 {name:"Agente sin permiso",department:"Aula Digital",status:"active",permissions:{spend:true}},
 {name:"Agente otro departamento",department:"Investigación",status:"active",permissions:{editTasks:true}}
];
const assignedCandidates=p.draftSubtasks([{id:"candidate-parent",text:"Lección",status:"Pendiente",department:"Aula Digital",steps:[{text:"Guion",done:false}]}],eligibleAgents);
assert.deepEqual(assignedCandidates.groups[0].proposals[0].candidateAgents,["Agente activo Aula"]);
assert.equal(assignedCandidates.groups[0].proposals[0].agent,null);
assert.equal(assignedCandidates.groups[0].proposals[0].executionAllowed,false);

// Parallel waves are a planning aid only: dependencies and same-agent collisions are respected.
assert.deepEqual(depPlan.parallelWaves.map(w=>w.items.map(item=>item.id)),[
 ["first"],["second","waiting"]
]);
assert.equal(depPlan.parallelWaves.every(w=>w.executionAllowed===false),true);
assert.equal(depPlan.maxParallel,3);
const boundedParallel=p.dependencyPlan([
 {id:"parallel-a",text:"A",status:"Pendiente",department:"Aula",agent:"Agente Uno",steps:[{text:"A",done:false}],successCriteria:"OK"},
 {id:"parallel-b",text:"B",status:"Pendiente",department:"Aula",agent:"Agente Uno",steps:[{text:"B",done:false}],successCriteria:"OK"},
 {id:"parallel-c",text:"C",status:"Pendiente",department:"Aula",agent:"Agente Dos",steps:[{text:"C",done:false}],successCriteria:"OK"}
],today,{maxParallel:2});
assert.deepEqual(boundedParallel.parallelWaves.map(w=>w.items.map(item=>item.id)),[
 ["parallel-a","parallel-c"],["parallel-b"]
]);
assert.equal(boundedParallel.maxParallel,2);
const clampedParallel=p.dependencyPlan(dependencyTasks,today,{...context,maxParallel:99});
assert.equal(clampedParallel.maxParallel,10);
assert.ok(clampedParallel.parallelWaves.length>0);
assert.equal(clampedParallel.parallelWaves.every(w=>w.executionAllowed===false),true);

const assignmentTasks=[
 {id:"assigned-ok",text:"Asignada correctamente",status:"Pendiente",department:"Aula Digital",agent:"Agente activo Aula",priority:"Alta",steps:[{text:"Preparar",done:false}],successCriteria:"Material revisado"},
 {id:"unassigned",text:"Sin agente",status:"Pendiente",department:"Aula Digital",priority:"Baja",steps:[{text:"Preparar",done:false}],successCriteria:"Material revisado"},
 {id:"bad-agent",text:"Agente incorrecto",status:"Pendiente",department:"Aula Digital",agent:"Agente inactivo Aula",steps:[{text:"Preparar",done:false}],successCriteria:"Material revisado"},
 {id:"no-department",text:"Sin departamento",status:"Pendiente",steps:[{text:"Preparar",done:false}],successCriteria:"Material revisado"},
 {id:"no-team",text:"Sin equipo",status:"Pendiente",department:"Equipo sin agentes",steps:[{text:"Investigar",done:false}],successCriteria:"Informe revisado"},
 {id:"completed",text:"Terminada",status:"Completada",department:"Aula Digital"}
];
const assignmentReport=p.assignmentReadinessReport(assignmentTasks,[{name:"Aula Digital"},{name:"Investigación"},{name:"Equipo sin agentes"}],eligibleAgents,today);
assert.equal(assignmentReport.total,5);
assert.equal(assignmentReport.assignedValid,1);
assert.equal(assignmentReport.candidatesAvailable,1);
assert.equal(assignmentReport.reviewRequired,1);
assert.equal(assignmentReport.needsDepartment,1);
assert.equal(assignmentReport.noEligibleAgent,1);
assert.equal(assignmentReport.rows.find(x=>x.taskId==="assigned-ok").status,"assigned_valid");
assert.equal(assignmentReport.rows.find(x=>x.taskId==="assigned-ok").proposedLoadAfter,assignmentReport.rows.find(x=>x.taskId==="assigned-ok").weightedLoad);
assert.equal(assignmentReport.rows.find(x=>x.taskId==="unassigned").suggestedAgent,"Agente activo Aula");
assert.equal(assignmentReport.rows.find(x=>x.taskId==="bad-agent").status,"review_assignment");
assert.ok(assignmentReport.rows.find(x=>x.taskId==="bad-agent").issues.some(x=>x.includes("no está activo")));
assert.equal(assignmentReport.rows.find(x=>x.taskId==="no-department").status,"needs_department");
assert.equal(assignmentReport.rows.find(x=>x.taskId==="no-team").status,"no_eligible_agent");
assert.equal(assignmentReport.rows.every(x=>x.requiresOwnerApproval&&x.assignmentApplied===false&&x.executionAllowed===false),true);
assert.equal(assignmentTasks[1].agent,undefined);

const balancedAgents=[
 {name:"Agente A",department:"Aula Digital",status:"active",permissions:{readTasks:true}},
 {name:"Agente B",department:"Aula Digital",status:"active",permissions:{editTasks:true}}
];
const balancedTasks=[
 {id:"balance-1",text:"Primera propuesta",status:"Pendiente",department:"Aula Digital",steps:[{text:"Preparar",done:false}],successCriteria:"Revisar"},
 {id:"balance-2",text:"Segunda propuesta",status:"Pendiente",department:"Aula Digital",steps:[{text:"Preparar",done:false}],successCriteria:"Revisar"}
];
const balanced=p.assignmentReadinessReport(balancedTasks,[{name:"Aula Digital"}],balancedAgents,today);
assert.equal(balanced.rows[0].suggestedAgent,"Agente A");
assert.equal(balanced.rows[0].weightedLoad,0);
assert.equal(balanced.rows[0].proposedLoadAfter,2);
assert.equal(balanced.rows[1].suggestedAgent,"Agente B");
assert.equal(balanced.rows[1].weightedLoad,0);
assert.equal(balanced.rows[1].proposedLoadAfter,2);
assert.equal(balanced.rows.every(row=>row.assignmentApplied===false&&row.executionAllowed===false),true);
assert.equal(balancedTasks.every(task=>task.agent===undefined),true);


const identityGuardPlan=p.dependencyPlan([
 {id:"identity-dup",text:"Duplicada uno",status:"Pendiente",steps:[{text:"Paso",done:false}],successCriteria:"OK"},
 {id:"identity-dup",text:"Duplicada dos",status:"Pendiente",steps:[{text:"Paso",done:false}],successCriteria:"OK"},
 {text:"Sin identificador",status:"Pendiente",steps:[{text:"Paso",done:false}],successCriteria:"OK"},
 {id:"identity-dependent",text:"Depende de ID ambiguo",status:"Pendiente",dependsOn:["identity-dup"],steps:[{text:"Paso",done:false}],successCriteria:"OK"},
 {id:"identity-safe",text:"Identidad correcta",status:"Pendiente",department:"Aula Digital",steps:[{text:"Paso",done:false}],successCriteria:"OK"}
],today);
assert.equal(identityGuardPlan.duplicateTaskIdCount,2);
assert.equal(identityGuardPlan.missingTaskIdCount,1);
assert.equal(identityGuardPlan.ambiguousDependencyCount,1);
assert.equal(identityGuardPlan.invalid,4);
assert.deepEqual(identityGuardPlan.ordered.map(row=>row.id),["identity-safe"]);
assert.deepEqual(identityGuardPlan.parallelWaves.map(w=>w.items.map(item=>item.id)),[["identity-safe"]]);
assert.equal(identityGuardPlan.rows.find(row=>row.id==="identity-dependent").kind,"invalid");
assert.ok(identityGuardPlan.rows.find(row=>row.id==="identity-dependent").identityIssues[0].includes("identificadores duplicados"));


const ambiguousDependencyCoordination=p.coordinationReport([
 {id:"coord-child",text:"Tarea dependiente",status:"Pendiente",department:"Dept B",agent:"Agent B",dependsOn:["coord-duplicate"],steps:[{text:"Paso",done:false}],successCriteria:"OK"},
 {id:"coord-duplicate",text:"Origen uno",status:"Pendiente",department:"Dept A",agent:"Agent A"},
 {id:"coord-duplicate",text:"Origen dos",status:"Pendiente",department:"Dept A",agent:"Agent A"}
],[{name:"Dept A"},{name:"Dept B"}],[
 {name:"Agent A",department:"Dept A",status:"active",permissions:{readTasks:true}},
 {name:"Agent B",department:"Dept B",status:"active",permissions:{readTasks:true}}
]);
const ambiguousChild=ambiguousDependencyCoordination.rows.find(row=>row.id==="coord-child");
assert.equal(ambiguousDependencyCoordination.ambiguousDependencyCount,1);
assert.ok(ambiguousChild.issues.some(issue=>issue.includes("Dependencia ambigua")));
assert.equal(ambiguousChild.handoffs.length,0);
assert.equal(ambiguousDependencyCoordination.executionAllowed,false);
