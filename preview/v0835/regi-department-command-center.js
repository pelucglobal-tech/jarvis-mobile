/* REGI Department Command Center — read-only, source-backed, no task execution. */
(function(){
 'use strict';
 const $=id=>document.getElementById(id);
 const labels={scheduled_audit:'Auditoría programada',existing_pipeline:'Pipeline existente',manual_review:'Revisión manual',blocked_owner_decision:'Decisión del propietario',blocked_owner_approval:'Aprobación pendiente',integration_pending:'Integración pendiente',blocked_integration:'Integración bloqueada'};
 let rows=[];
 const esc=value=>String(value??'').replace(/[&<>"']/g,ch=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[ch]));
 function render(){
  const q=String($('regiDepartmentSearch')?.value||'').trim().toLocaleLowerCase('es'),mode=$('regiDepartmentMode')?.value||'all';
  const visible=rows.filter(row=>(!q||[row.id,row.name,row.purpose,row.handler,row.scope].join(' ').toLocaleLowerCase('es').includes(q))&&(mode==='all'||row.automationMode===mode));
  const list=$('regiDepartmentMapList');if(!list)return;
  list.innerHTML=visible.map(row=>'<article class="regi-department-tile"><header><span class="dept-id">'+esc(row.id)+'</span><span class="regi-dept-state '+esc(row.automationMode)+'">'+esc(labels[row.automationMode]||'Estado sin clasificar')+'</span></header><h3>'+esc(row.name)+'</h3><p>'+esc(row.purpose||'Sin descripción registrada.')+'</p><p><strong>Responsable técnico:</strong> '+esc(row.handler||'No definido')+'</p><p><strong>Alcance:</strong> '+esc(row.scope||'Sin alcance documentado')+'</p></article>').join('');
  $('regiDepartmentMapStatus').textContent='Mostrando '+visible.length+' de '+rows.length+' departamentos · Datos de los archivos oficiales del repositorio; no es una telemetría de ejecución en tiempo real.';
 }
 async function load(){
  const status=$('regiDepartmentMapStatus'),metrics=$('regiDepartmentMetrics');if(status)status.textContent='Verificando catálogo y registro…';
  try{
   const [cr,rr]=await Promise.all([fetch('./regi-org-catalog-v1.json',{cache:'no-store'}),fetch('../../governance/REGI_DEPARTMENT_AUTOMATION_REGISTRY_V1.json',{cache:'no-store'})]);
   if(!cr.ok||!rr.ok)throw new Error('No se pudieron leer los dos registros ('+cr.status+'/'+rr.status+').');
   const [catalog,registry]=await Promise.all([cr.json(),rr.json()]);
   if(catalog?.schemaVersion!==1||registry?.schemaVersion!==1||!Array.isArray(catalog.departments)||!Array.isArray(registry.departments)||catalog.departments.length!==42||registry.departments.length!==42)throw new Error('Los registros no contienen exactamente 42 departamentos en versión 1.');
   const byId=new Map(registry.departments.map(item=>[item.id,item]));
   rows=catalog.departments.map(dept=>{const automation=byId.get(dept.id);if(!automation)throw new Error('Falta el estado de '+dept.id);return {...dept,...automation};});
   if(new Set(rows.map(row=>row.id)).size!==42)throw new Error('Hay identificadores duplicados.');
   const counts={};rows.forEach(row=>counts[row.automationMode]=(counts[row.automationMode]||0)+1);
   const agents=(catalog.agents?.length||0)+(catalog.existingAgentProfiles?.length||0);
   metrics.innerHTML='<div class="stat"><strong>42/42</strong><span>Departamentos verificados</span></div>'+
    '<div class="stat"><strong>'+agents+'</strong><span>Perfiles registrados · 0 activos</span></div>'+
    '<div class="stat"><strong>'+(counts.scheduled_audit||0)+'</strong><span>Auditorías programadas</span></div>'+
    '<div class="stat"><strong>'+(counts.existing_pipeline||0)+'</strong><span>Con pipeline existente</span></div>'+
    '<div class="stat"><strong>'+(counts.manual_review||0)+'</strong><span>En revisión manual</span></div>'+
    '<div class="stat"><strong>'+((counts.blocked_owner_decision||0)+(counts.blocked_owner_approval||0)+(counts.integration_pending||0)+(counts.blocked_integration||0))+'</strong><span>Con bloqueos o integraciones pendientes</span></div>';
   render();
  }catch(error){rows=[];if(metrics)metrics.textContent='Estado no disponible';if(status)status.textContent='No se puede confirmar el mapa: '+String(error?.message||error)+'. No se muestran cifras estimadas.';if($('regiDepartmentMapList'))$('regiDepartmentMapList').replaceChildren();}
 }
 document.addEventListener('DOMContentLoaded',()=>{$('regiRefreshDepartmentMap')?.addEventListener('click',load);$('regiDepartmentSearch')?.addEventListener('input',render);$('regiDepartmentMode')?.addEventListener('change',render);load();});
})();