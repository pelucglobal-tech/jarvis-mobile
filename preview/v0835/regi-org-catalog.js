/* REGI Organizational Catalog v1
 * Registers the owner's approved 42-department structure and 61 specialist profiles.
 * Idempotent local registration only. No agent is activated and no permission is granted.
 */
(async function(){
 'use strict';
 const status=document.getElementById('regiOrgCatalogStatus');
 const setStatus=(message)=>{if(status)status.textContent=message;};
 try{
  const response=await fetch('./regi-org-catalog-v1.json',{cache:'no-store'});
  if(!response.ok)throw new Error('Catálogo no disponible ('+response.status+').');
  const catalog=await response.json();
  if(!catalog||catalog.schemaVersion!==1||!Array.isArray(catalog.departments)||catalog.departments.length!==42||!Array.isArray(catalog.agents)||catalog.agents.length!==61)throw new Error('El catálogo no supera la validación de estructura.');
  const norm=value=>String(value||'').trim().toLocaleLowerCase('es');
  const existingDept=new Set(departments.map(d=>norm(d.name||d.nombre)));
  const newDepartments=catalog.departments.filter(d=>!existingDept.has(norm(d.name))).map(d=>({
   id:d.id,name:d.name,purpose:d.purpose,project:d.project,status:'registered_not_active',
   created:new Date().toISOString(),createdFromOrgCatalog:true,ownerApprovedAt:catalog.createdAt
  }));
  const existingAgents=new Set(agents.map(a=>norm(a.name||a.nombre)));
  const newAgents=catalog.agents.filter(a=>!existingAgents.has(norm(a.name))).map(a=>({
   id:a.id,name:a.name,department:a.department,departmentId:a.departmentId,role:a.role,
   created:new Date().toISOString(),createdFromOrgCatalog:true,ownerApprovedAt:catalog.createdAt,
   status:'registered_not_active',
   permissions:{readTasks:false,editTasks:false,useAI:false,externalContact:false,publish:false,spend:false,hire:false,commit:false,shareExternally:false}
  }));
  if(newDepartments.length){
   const next=[...newDepartments,...departments];
   if(!save('departments',next))throw new Error('No se pudieron guardar los departamentos en este navegador.');
   departments=next;
  }
  if(newAgents.length){
   const next=[...newAgents,...agents];
   if(!save('agents',next))throw new Error('No se pudieron guardar los perfiles de agente en este navegador.');
   agents=next;
  }
  if(typeof log==='function')log('Catálogo organizativo REGI aplicado',newDepartments.length+' departamentos nuevos; '+newAgents.length+' agentes nuevos.');
  if(typeof render==='function')render();
  setStatus('Catálogo aplicado en este dispositivo: '+departments.length+' departamentos registrados y '+agents.length+' agentes. Perfiles nuevos inactivos y sin permisos. La sincronización con otros dispositivos sigue pendiente.');
 }catch(error){
  setStatus('No se pudo aplicar el catálogo: '+String(error&&error.message||error));
 }
})();
