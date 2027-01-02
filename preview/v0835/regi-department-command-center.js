/* REGI Department Command Center — read-only, source-backed, no task execution. */
(function(){
 'use strict';
 const $=id=>document.getElementById(id);
 const labels={scheduled_audit:'Auditoría programada',existing_pipeline:'Pipeline existente',manual_review:'Revisión manual',blocked_owner_decision:'Decisión del propietario',blocked_owner_approval:'Aprobación pendiente',integration_pending:'Integración pendiente',blocked_integration:'Integración bloqueada'};
 let rows=[],catalogData=null;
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
   const [cr,rr]=await Promise.all([fetch('./regi-org-catalog-v1.json',{cache:'no-store'}),fetch('./regi-department-registry-v1.json',{cache:'no-store'})]);
   if(!cr.ok||!rr.ok)throw new Error('No se pudieron leer los dos registros ('+cr.status+'/'+rr.status+').');
   const [catalog,registry]=await Promise.all([cr.json(),rr.json()]);
   if(catalog?.schemaVersion!==1||registry?.schemaVersion!==1||!Array.isArray(catalog.departments)||!Array.isArray(registry.departments)||catalog.departments.length!==42||registry.departments.length!==42)throw new Error('Los registros no contienen exactamente 42 departamentos en versión 1.');
   const byId=new Map(registry.departments.map(item=>[item.id,item]));
   catalogData=catalog;rows=catalog.departments.map(dept=>{const automation=byId.get(dept.id);if(!automation)throw new Error('Falta el estado de '+dept.id);return {...dept,...automation};});
   if(new Set(rows.map(row=>row.id)).size!==42)throw new Error('Hay identificadores duplicados.');
   const counts={};rows.forEach(row=>counts[row.automationMode]=(counts[row.automationMode]||0)+1);
   const agents=(catalog.agents?.length||0)+(catalog.existingAgentProfiles?.length||0);
   metrics.innerHTML='<div class="stat"><strong>42/42</strong><span>Departamentos verificados</span></div>'+
    '<div class="stat"><strong>'+agents+'</strong><span>Perfiles de catálogo · no acreditan actividad</span></div>'+
    '<div class="stat"><strong>'+(counts.scheduled_audit||0)+'</strong><span>Auditorías programadas</span></div>'+
    '<div class="stat"><strong>'+(counts.existing_pipeline||0)+'</strong><span>Con pipeline existente</span></div>'+
    '<div class="stat"><strong>'+(counts.manual_review||0)+'</strong><span>En revisión manual</span></div>'+
    '<div class="stat"><strong>'+((counts.blocked_owner_decision||0)+(counts.blocked_owner_approval||0)+(counts.integration_pending||0)+(counts.blocked_integration||0))+'</strong><span>Con bloqueos o integraciones pendientes</span></div>';
   render();runRound(false);
  }catch(error){rows=[];if(metrics)metrics.textContent='Estado no disponible';if(status)status.textContent='No se puede confirmar el mapa: '+String(error?.message||error)+'. No se muestran cifras estimadas.';if($('regiDepartmentMapList'))$('regiDepartmentMapList').replaceChildren();}
 }
 function renderRound(out){
  const host=$('regiLocalDepartmentRoundResults'),status=$('regiLocalDepartmentRoundStatus'),button=$('regiLocalDepartmentRoundPause');
  if(!host||!status||!button)return;
  const api=window.REGI_LOCAL_DEPARTMENT_ROUND;button.textContent=api.isPaused(localStorage)?'Reanudar revisión automática':'Pausar revisión automática';button.setAttribute('aria-pressed',String(api.isPaused(localStorage)));
  const report=out?.report;if(!report){status.textContent=out?.reason==='paused'?'Ronda automática pausada.':'Sin ronda registrada.';host.replaceChildren();return;}
  status.textContent='Última ronda local: '+report.generatedAt+' · '+report.departmentsWithResult+'/'+report.checks.length+' comprobaciones con resultado · '+report.review+' para revisar · '+report.incomplete+' sin comprobar. '+(out.saved?'Registro local guardado.':'Resultado de esta sesión; guardado no confirmado.')+(out.reason==='paused'?' Ronda automática pausada.':'')+' No implica ejecución en la nube.';
  host.replaceChildren();
  const el=(tag,text)=>{const n=document.createElement(tag);n.textContent=text;return n;};
  for(const check of report.checks){
    const row=document.createElement('article');row.className='item';
    row.append(el('strong',check.department+' · '+check.title),el('p',({completado:'Comprobado',revisar:'Revisar hallazgos',no_comprobado:'Sin comprobar'})[check.state]));
    for(const metric of check.metrics)row.append(el('p',metric.label+': '+metric.value));row.append(el('p',check.detail));host.append(row);
  }
 }
 function runRound(manual){
  try{if(!catalogData||!window.REGI_LOCAL_DEPARTMENT_ROUND)return;renderRound(window.REGI_LOCAL_DEPARTMENT_ROUND.execute(localStorage,catalogData,new Date(),manual));}
  catch{const status=$('regiLocalDepartmentRoundStatus');if(status)status.textContent='No se pudo realizar la ronda local; no se han inventado resultados.';}
 }
 document.addEventListener('DOMContentLoaded',()=>{
 $('regiLocalDepartmentRoundRun')?.addEventListener('click',()=>runRound(true));
 $('regiLocalDepartmentRoundPause')?.addEventListener('click',()=>{try{const api=window.REGI_LOCAL_DEPARTMENT_ROUND;api.setPaused(localStorage,!api.isPaused(localStorage));runRound(false);}catch{const e=$('regiLocalDepartmentRoundStatus');if(e)e.textContent='No se pudo guardar la preferencia.';}});
 window.addEventListener('regi:departments-visible',()=>runRound(false));
 $('regiRefreshDepartmentMap')?.addEventListener('click',load);$('regiDepartmentSearch')?.addEventListener('input',render);$('regiDepartmentMode')?.addEventListener('change',render);load();});
})();