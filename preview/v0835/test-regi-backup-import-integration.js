"use strict";
// Runs the real importBackup() from index.html against a fake browser storage.
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const transaction = require("./regi-backup-transaction.js");
const html = fs.readFileSync(path.join(__dirname, "index.html"), "utf8");
const line = prefix => html.split("\n").find(l => l.startsWith(prefix));
const source = ["const KEYS=", "const BACKUP_SETTING_KEYS=", "function importBackup()"].map(line).join("\n");
const TASKS = "peluc_jarvis_tasks_v03";
const MEMORY = "peluc_jarvis_memory_v06";

function run(fault) {
  const values = { [TASKS]: '["old-task"]', [MEMORY]: '["old-memory"]', untouched: "keep" };
  const alerts = []; let reloads = 0; let copies = 0; let memoryWrites = 0;
  const localStorage = {
    getItem: k => Object.hasOwn(values, k) ? values[k] : null,
    setItem(k, v) {
      if (k === MEMORY) {
        memoryWrites++;
        if (fault === "once" && memoryWrites === 1) throw new Error("quota");
        if (fault === "always") throw new Error("quota");
        if (fault === "silent" && memoryWrites === 1) return;
      }
      values[k] = String(v);
    },
    removeItem: k => { delete values[k]; }
  };
  const file = JSON.stringify({ app: "REGI MOBILE", schemaVersion: 7,
    data: { [TASKS]: ["new-task"], [MEMORY]: ["new-memory"] } });
  class FileReader { readAsText() { this.result = file; this.onload(); } }
  const selectedFile = {};
  const context = {
    localStorage, FileReader, window: { REGI_BACKUP_TRANSACTION: transaction },
    document: { getElementById: () => ({ files: [selectedFile] }) },
    confirm: () => true, exportBackup: () => { copies++; }, alert: m => alerts.push(m), location: { reload: () => reloads++ }
  };
  vm.createContext(context);
  vm.runInContext(source + "\nimportBackup();", context);
  const beforeConfirmation = {task: values[TASKS], memory: values[MEMORY], reloads, copies};
  if (fault !== "not-confirmed") vm.runInContext("importBackup();", context);
  return { values, alerts, reloads, copies, beforeConfirmation };
}

test("import replaces only included categories", () => {
  const r = run();
  assert.equal(r.values[TASKS], '["new-task"]');
  assert.equal(r.values[MEMORY], '["new-memory"]');
  assert.equal(r.values.untouched, "keep");
  assert.equal(r.reloads, 1);
  assert.equal(r.copies, 1);
});
for (const fault of ["once", "silent"]) {
  test("import rolls back after a " + fault + " write failure", () => {
    const r = run(fault);
    assert.equal(r.values[TASKS], '["old-task"]');
    assert.equal(r.values[MEMORY], '["old-memory"]');
    assert.match(r.alerts.at(-1), /recuperado y comprobado/);
    assert.equal(r.reloads, 0);
  });
}
test("import reports an unverified rollback instead of claiming success", () => {
  const r = run("always");
  assert.match(r.alerts.at(-1), /ATENCIÓN/);
  assert.equal(r.reloads, 0);
});


test("export request alone never writes or reloads; restoration needs a second action", () => {
  const r = run("not-confirmed");
  assert.deepEqual(r.beforeConfirmation, {task:'["old-task"]',memory:'["old-memory"]',reloads:0,copies:1});
  assert.equal(r.reloads, 0);
  assert.match(r.alerts[0], /Aún no se ha cambiado ningún dato/);
});

// Round trip using the actual exportBackup, importBackup, load, save and log
// functions in two isolated simulated device profiles. No browser, API or
// production records are accessed. This complements the failure injection above.
function isolatedDevice(seed) {
  const values = new Map(Object.entries(seed).map(([k,v])=>[k,JSON.stringify(v)]));
  const localStorage = {
    getItem:k=>values.has(k)?values.get(k):null,
    setItem:(k,v)=>values.set(k,String(v)),
    removeItem:k=>values.delete(k)
  };
  const alerts=[], downloads=[]; let reloads=0, confirmRestore=true, chosen=null, pendingBlob=null;
  const ctx={
    localStorage,
    Blob,
    URL:{createObjectURL(blob){pendingBlob=blob;return 'blob:regi-test'},revokeObjectURL(){}},
    document:{
      getElementById:()=>({files:chosen?[chosen]:[]}),
      createElement:()=>({click(){downloads.push(pendingBlob)},remove(){}}),
      body:{appendChild(){}}
    },
    FileReader:class{readAsText(file){this.result=file.contents;this.onload()}},
    window:{REGI_BACKUP_TRANSACTION:transaction},
    renderBackupStatus(){},render(){},setTimeout(){},
    alert:msg=>alerts.push(msg),confirm:()=>confirmRestore,location:{reload(){reloads++}}
  };
  vm.createContext(ctx);
  const defs=['const KEYS=','const BACKUP_SETTING_KEYS=','const DEVICE_PROFILE_KEY=',
    'function getDeviceProfile()','function load(k)','function save(k,v)',
    'let approvals=load','function log(action','function exportBackup()','function importBackup()'];
  vm.runInContext(defs.map(line).join('\n'),ctx);
  return {values,alerts,downloads,run:code=>vm.runInContext(code,ctx),
    choose:contents=>{chosen={contents}},deny:()=>{confirmRestore=false},
    get reloads(){return reloads}};
}

const PROFILE='regi_device_profile_v1', VOICE='regi_voice_rate_v1', SECRET='regi_owner_token';
const fixtureA = { [TASKS]:[{id:'task-a',text:'Fictitious task A'}],
  [MEMORY]:[{id:'memory-a',title:'Fictitious knowledge A',body:'Synthetic'}],
  [PROFILE]:{id:'profile-a',label:'Synthetic mobile'},
  [VOICE]:0.9,[SECRET]:'synthetic-secret-not-for-transfer' };
const fixtureB = { [TASKS]:[{id:'task-b',text:'Fictitious task B'}],
  [MEMORY]:[{id:'memory-b',title:'Fictitious knowledge B',body:'Synthetic'}],
  [PROFILE]:{id:'profile-b',label:'Synthetic PC'},[VOICE]:1.1,[SECRET]:'different-synthetic-secret' };

test('actual export and confirmed import transfer tasks, memory and voice without replacing profile or credentials', async()=>{
  const a=isolatedDevice(fixtureA), b=isolatedDevice(fixtureB);
  a.run('exportBackup()');
  assert.equal(a.downloads.length,1);
  const raw=await a.downloads[0].text(), backup=JSON.parse(raw);
  assert.deepEqual(backup.data[TASKS],fixtureA[TASKS]);
  assert.deepEqual(backup.data[MEMORY],fixtureA[MEMORY]);
  assert.equal(backup.settings[VOICE],fixtureA[VOICE]);
  assert.equal(backup.device.id,'profile-a');
  assert.equal(backup.data[PROFILE],undefined);
  assert.equal(backup.settings[SECRET],undefined);
  assert.ok(!raw.includes(fixtureA[SECRET]));
  b.choose(raw); b.run('importBackup()');
  assert.equal(b.downloads.length,1);
  const destinationBackup=JSON.parse(await b.downloads[0].text());
  assert.deepEqual(destinationBackup.data[TASKS],fixtureB[TASKS]);
  assert.equal(b.values.get(TASKS),JSON.stringify(fixtureB[TASKS]));
  assert.equal(b.reloads,0);
  b.run('importBackup()');
  assert.equal(b.values.get(TASKS),JSON.stringify(fixtureA[TASKS]));
  assert.equal(b.values.get(MEMORY),JSON.stringify(fixtureA[MEMORY]));
  assert.equal(b.values.get(VOICE),JSON.stringify(fixtureA[VOICE]));
  assert.equal(b.values.get(PROFILE),JSON.stringify(fixtureB[PROFILE]));
  assert.equal(b.values.get(SECRET),JSON.stringify(fixtureB[SECRET]));
  assert.equal(b.reloads,1);
});

test('rejecting the restore after the actual safety export leaves original work and device intact',async()=>{
  const a=isolatedDevice(fixtureA), b=isolatedDevice(fixtureB);
  a.run('exportBackup()');b.choose(await a.downloads[0].text());
  b.run('importBackup()');b.deny();b.run('importBackup()');
  for(const key of [TASKS,MEMORY,PROFILE,VOICE,SECRET])
    assert.equal(b.values.get(key),JSON.stringify(fixtureB[key]));
  assert.equal(b.reloads,0);
});

test('unknown settings and device identity in an imported file cannot overwrite destination',async()=>{
  const a=isolatedDevice(fixtureA), b=isolatedDevice(fixtureB);
  a.run('exportBackup()');const obj=JSON.parse(await a.downloads[0].text());
  obj.data[PROFILE]=[{id:'attacker'}];obj.settings[PROFILE]={id:'attacker'};
  obj.settings[SECRET]='attempted replacement';
  b.choose(JSON.stringify(obj));b.run('importBackup()');b.run('importBackup()');
  assert.equal(b.values.get(PROFILE),JSON.stringify(fixtureB[PROFILE]));
  assert.equal(b.values.get(SECRET),JSON.stringify(fixtureB[SECRET]));
  assert.equal(b.reloads,1);
});

test('invalid or absent schema is rejected without preliminary download or mutation', async()=>{
  const b=isolatedDevice(fixtureB);
  for(const schema of [undefined,0,8,'7',7.1,null]){
    const obj={app:'REGI MOBILE',schemaVersion:schema,data:{[TASKS]:fixtureA[TASKS]}};
    b.choose(JSON.stringify(obj));b.run('importBackup()');
    assert.match(b.alerts.at(-1),/Versión de esquema/);
    assert.equal(b.downloads.length,0);
    assert.equal(b.values.get(TASKS),JSON.stringify(fixtureB[TASKS]));
    assert.equal(b.reloads,0);
  }
});
test('nested credential values in allowed categories or settings are rejected before writes',()=>{
  const b=isolatedDevice(fixtureB);
  for(const obj of [
    {app:'REGI MOBILE',schemaVersion:7,data:{[TASKS]:[{id:'test',nested:{apiKey:'fictitious'}}]}},
    {app:'REGI MOBILE',schemaVersion:7,data:{[MEMORY]:[{title:'test',nested:{token:'fictitious'}}]}},
    {app:'REGI MOBILE',schemaVersion:7,data:{[TASKS]:fixtureA[TASKS]},settings:{[VOICE]:{password:'fictitious'}}}
  ]){
    b.choose(JSON.stringify(obj));b.run('importBackup()');
    assert.match(b.alerts.at(-1),/campos sensibles/);
    assert.equal(b.downloads.length,0);assert.equal(b.reloads,0);
    assert.equal(b.values.get(TASKS),JSON.stringify(fixtureB[TASKS]));
    assert.equal(b.values.get(MEMORY),JSON.stringify(fixtureB[MEMORY]));
  }
});
test('known legacy schema and numerical token counters remain compatible',()=>{
  const b=isolatedDevice(fixtureB);
  const items=[{id:'safe',tokensUsed:12}];
  b.choose(JSON.stringify({app:'JARVIS MOBILE',schemaVersion:4,data:{[TASKS]:items}}));
  b.run('importBackup()');b.run('importBackup()');
  assert.equal(b.values.get(TASKS),JSON.stringify(items));assert.equal(b.reloads,1);
});
test('unsafe source nested credential blocks backup download and cannot prepare a restore',()=>{
  const a=isolatedDevice({...fixtureA,[TASKS]:[{id:'x',token:'fictitious'}]});
  a.run('exportBackup()');assert.equal(a.downloads.length,0);assert.match(a.alerts.at(-1),/campos sensibles/);
  a.choose(JSON.stringify({app:'REGI MOBILE',schemaVersion:7,data:{[TASKS]:fixtureB[TASKS]}}));
  a.run('importBackup()');a.run('importBackup()');
  assert.equal(a.reloads,0);assert.equal(a.downloads.length,0);
  assert.match(a.alerts.at(-1),/copia previa segura/);
});
