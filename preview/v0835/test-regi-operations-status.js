'use strict';
const test=require('node:test'), assert=require('node:assert/strict');
const {summarize,checkPublicHealth,BUILD}=require('./regi-operations-status.js');
test('operations digest separates overdue, blocked and due-today tasks without mutating input',()=>{
  const tasks=[{text:'A',status:'Pendiente',department:'D07',dueDate:'2026-12-29'},{text:'B',status:'Bloqueada',department:'D36',dueDate:'2026-12-30'},{text:'C',status:'Completada',dueDate:'2026-12-28'},{text:'D',status:'Cancelada',dueDate:'2026-12-28'}];
  const before=JSON.stringify(tasks),r=summarize(tasks,[{id:'D07',name:'Tecnología'},{id:'D36',name:'Operaciones'}],'2026-12-30');
  assert.equal(r.open,2);assert.equal(r.overdue,1);assert.equal(r.blocked,1);assert.equal(r.dueToday,1);assert.equal(r.overdueItems[0].department,'Tecnología');assert.equal(JSON.stringify(tasks),before);
  assert.equal(BUILD,'0.8.100');
});
test('public health is read-only, sends no credentials, and verifies response content',async()=>{
  let request;const result=await checkPublicHealth(async(url,options)=>{request={url,options};return {ok:true,json:async()=>({ok:true,version:'0.8.38',secret:'must not appear'})}});
  assert.equal(request.options.method,'GET');assert.equal(request.options.credentials,'omit');assert.equal(request.options.headers,undefined);assert.deepEqual(result,{state:'healthy',version:'0.8.38'});
  assert.deepEqual(await checkPublicHealth(async()=>({ok:false,status:404})),{state:'http_error',status:404});
  assert.deepEqual(await checkPublicHealth(async()=>({ok:true,json:async()=>({ok:false})})),{state:'invalid_response'});
  assert.deepEqual(await checkPublicHealth(async()=>{throw new Error('offline')}),{state:'unavailable'});
});
