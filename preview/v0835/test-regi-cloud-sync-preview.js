"use strict";
const test=require("node:test");
const assert=require("node:assert/strict");
const preview=require("./regi-cloud-sync-preview.js");
function builder(){return{
 buildSnapshot(storage,selected){if(!Array.isArray(selected)||!selected.length)throw new Error("explicit_category_selection_required");return{schemaVersion:1,categories:Object.fromEntries(selected.map(k=>[k,JSON.parse(storage.getItem(k))]))};},
 validateSnapshot(value){if(!value||value.schemaVersion!==1)throw new Error("invalid_cloud_snapshot");return value;}
};}
test("prepares readable preview and exact UTF-8 byte count",()=>{const storage={getItem:k=>k==="tasks"?'[{"title":"Tarea"}]':null};const r=preview.preparePreview(storage,["tasks"],builder());assert.equal(r.categoryCount,1);assert.match(r.json,/Tarea/);assert.equal(r.byteLength,new TextEncoder().encode(JSON.stringify(r.snapshot)).length);});
test("rejects empty selection",()=>assert.throws(()=>preview.preparePreview({getItem:()=>null},[],builder()),/explicit_category_selection_required/));
test("requires complete snapshot builder",()=>{assert.throws(()=>preview.preparePreview({},["tasks"],null),/snapshot_builder_required/);assert.throws(()=>preview.preparePreview({},["tasks"],{buildSnapshot(){}}),/snapshot_builder_required/);});
test("propagates invalid snapshot validation",()=>{const b={buildSnapshot:()=>({schemaVersion:0}),validateSnapshot:()=>{throw new Error("invalid_cloud_snapshot");}};assert.throws(()=>preview.preparePreview({},["tasks"],b),/invalid_cloud_snapshot/);});
test("does not mutate storage or initiate requests",()=>{let writes=0;const storage={getItem:()=>'{"safe":true}',setItem:()=>writes++};const r=preview.preparePreview(storage,["tasks"],builder());assert.equal(writes,0);assert.equal(r.snapshot.categories.tasks.safe,true);});
