(function (root, factory) {
 const api=factory();
 if(typeof module==="object"&&module.exports) module.exports=api;
 if(root) root.REGI_CLOUD_SYNC_PREVIEW=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(){
 "use strict";
 function requireBuilder(snapshotBuilder){
  if(!snapshotBuilder||typeof snapshotBuilder.buildSnapshot!=="function"||typeof snapshotBuilder.validateSnapshot!=="function") throw new Error("snapshot_builder_required");
 }
 function stableStringify(value){
  if(Array.isArray(value)) return "["+value.map(stableStringify).join(",")+"]";
  if(value&&typeof value==="object") return "{"+Object.keys(value).sort().map(key=>JSON.stringify(key)+":"+stableStringify(value[key])).join(",")+"}";
  return JSON.stringify(value);
 }
 function preparePreview(storage,selectedCategories,snapshotBuilder){
  requireBuilder(snapshotBuilder);
  const snapshot=snapshotBuilder.buildSnapshot(storage,selectedCategories);
  snapshotBuilder.validateSnapshot(snapshot);
  const json=JSON.stringify(snapshot,null,2);
  const byteLength=new TextEncoder().encode(JSON.stringify(snapshot)).length;
  // A preview is a review artifact, not a mutable working copy. Freeze all
  // nested records and arrays so callers cannot silently alter what was shown.
  deepFreeze(snapshot);
  return Object.freeze({snapshot,json,byteLength,categoryCount:selectedCategories.length});
 }
 // Compare a downloaded cloud copy with local data without writing either side.
 // Only explicitly selected, allowlisted categories are inspected.
 function compareSnapshots(localSnapshot,cloudSnapshot,selectedCategories,snapshotBuilder){
  requireBuilder(snapshotBuilder);
  if(!Array.isArray(selectedCategories)||selectedCategories.length===0) throw new Error("explicit_category_selection_required");
  snapshotBuilder.validateSnapshot(localSnapshot);
  snapshotBuilder.validateSnapshot(cloudSnapshot);
  const seen=new Set();
  const categories=selectedCategories.map(name=>{
   if(typeof name!=="string"||!Object.prototype.hasOwnProperty.call(snapshotBuilder.CATEGORY_KEYS||{},name)) throw new Error("category_not_syncable");
   if(seen.has(name)) throw new Error("duplicate_category_selection");
   seen.add(name);
   const hasLocal=Object.prototype.hasOwnProperty.call(localSnapshot.categories,name);
   const hasCloud=Object.prototype.hasOwnProperty.call(cloudSnapshot.categories,name);
   const local=hasLocal?localSnapshot.categories[name]:null;
   const cloud=hasCloud?cloudSnapshot.categories[name]:null;
   const same=hasLocal===hasCloud&&(!hasLocal||stableStringify(local)===stableStringify(cloud));
   return Object.freeze({name,localPresent:hasLocal,cloudPresent:hasCloud,localItems:Array.isArray(local)?local.length:null,cloudItems:Array.isArray(cloud)?cloud.length:null,status:same?"identical":!hasLocal?"cloud_only":!hasCloud?"local_only":"different"});
  });
  return Object.freeze({categories:Object.freeze(categories),identical:categories.every(item=>item.status==="identical"),writesPerformed:0});
 }
 function cloneJson(value){
  return JSON.parse(JSON.stringify(value));
 }
 function deepFreeze(value){
  if(value&&typeof value==="object"&&!Object.isFrozen(value)){
   Object.freeze(value);
   for(const child of Object.values(value)) deepFreeze(child);
  }
  return value;
 }
 function prepareRestorePlan(localSnapshot,cloudSnapshot,selectedCategories,snapshotBuilder){
  requireBuilder(snapshotBuilder);
  if(!Array.isArray(selectedCategories)||selectedCategories.length===0) throw new Error("explicit_category_selection_required");
  snapshotBuilder.validateSnapshot(localSnapshot);
  snapshotBuilder.validateSnapshot(cloudSnapshot);
  const seen=new Set();
  const backupCategories={};
  const restoreCategories={};
  for(const name of selectedCategories){
   if(typeof name!=="string"||!Object.prototype.hasOwnProperty.call(snapshotBuilder.CATEGORY_KEYS||{},name)) throw new Error("category_not_syncable");
   if(seen.has(name)) throw new Error("duplicate_category_selection");
   seen.add(name);
   if(!Object.prototype.hasOwnProperty.call(cloudSnapshot.categories,name)) throw new Error("cloud_category_missing:"+name);
   if(Object.prototype.hasOwnProperty.call(localSnapshot.categories,name)) backupCategories[name]=cloneJson(localSnapshot.categories[name]);
   restoreCategories[name]=cloneJson(cloudSnapshot.categories[name]);
  }
  const backupSnapshot={schemaVersion:1,categories:backupCategories};
  const restoreSnapshot={schemaVersion:1,categories:restoreCategories};
  snapshotBuilder.validateSnapshot(backupSnapshot);
  snapshotBuilder.validateSnapshot(restoreSnapshot);
  // Freeze the complete plan, including nested records and arrays. The plan
  // must remain an immutable review artifact even if callers later mutate
  // either source snapshot or attempt to edit a nested plan value.
  return deepFreeze({backupSnapshot,restoreSnapshot,categories:[...selectedCategories],writesPerformed:0,applied:false});
 }
 return Object.freeze({preparePreview,compareSnapshots,prepareRestorePlan});
});
