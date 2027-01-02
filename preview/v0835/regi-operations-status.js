// Read-only operations digest and public API diagnostics. No account data, AI calls or writes.
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  if (root) root.REGI_OPERATIONS_STATUS = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  const BUILD = '0.8.101';
  function localDay(date = new Date()) {
    return [date.getFullYear(), String(date.getMonth()+1).padStart(2,'0'), String(date.getDate()).padStart(2,'0')].join('-');
  }
  const canonical = value => String(value || '').normalize('NFD').replace(/\p{M}/gu,'').trim().toLowerCase();
  const datePattern = /^\d{4}-\d{2}-\d{2}$/;
  function summarize(tasks, departments, today) {
    if (!datePattern.test(String(today))) throw new Error('invalid_report_date');
    const list = (Array.isArray(tasks) ? tasks : []).filter(task => task && typeof task === 'object');
    const map = new Map((Array.isArray(departments) ? departments : []).map(dept=>[String(dept.id), String(dept.name||dept.nombre||dept.id)]));
    const open = list.filter(task=>!['completada','completado','completed','done','cancelada','cancelado','cancelled'].includes(canonical(task.status||task.estado)));
    const due = open.filter(task=>datePattern.test(String(task.dueDate||'')) && String(task.dueDate)<today);
    const blocked = open.filter(task=>/bloquead|blocked/.test(canonical(task.status||task.estado)));
    const todayTasks = open.filter(task=>task.dueDate===today);
    const groups = new Map();
    for (const task of open) {
      const raw=String(task.department||task.departamento||'Sin departamento'); const name=map.get(raw)||raw;
      groups.set(name,(groups.get(name)||0)+1);
    }
    const item = task=>({title:String(task.text||task.title||'Sin título'),department:map.get(String(task.department||task.departamento))||String(task.department||task.departamento||'Sin departamento'),dueDate:String(task.dueDate||'')});
    return {today,open:open.length,overdue:due.length,blocked:blocked.length,dueToday:todayTasks.length,
      overdueItems:due.slice().sort((a,b)=>String(a.dueDate).localeCompare(String(b.dueDate))).slice(0,5).map(item),
      blockedItems:blocked.slice(0,5).map(item),departments:[...groups].map(([name,count])=>({name,count})).sort((a,b)=>b.count-a.count||a.name.localeCompare(b.name)).slice(0,8)};
  }
  async function checkPublicHealth(fetchFn) {
    if (typeof fetchFn!=='function') return {state:'unavailable'};
    const controller = typeof AbortController==='function' ? new AbortController() : null;
    const timer = controller ? setTimeout(()=>controller.abort(),6000) : null;
    try {
      const response=await fetchFn('https://regi-api.pelucglobal.workers.dev/api/health',{method:'GET',cache:'no-store',credentials:'omit',redirect:'error',...(controller?{signal:controller.signal}:{})});
      if(!response.ok) return {state:'http_error',status:response.status};
      let body;try{body=await response.json();}catch{return {state:'invalid_response'};}
      if(body?.ok!==true) return {state:'invalid_response'};
      const version=typeof body.version==='string' && /^\d+(?:\.\d+){1,3}$/.test(body.version)?body.version:null;
      return {state:'healthy',version};
    } catch { return {state:'unavailable'}; } finally { if(timer!==null)clearTimeout(timer); }
  }
  return Object.freeze({BUILD,localDay,summarize,checkPublicHealth});
});
