(function (root, factory) {
 const api=factory();
 if(typeof module==="object"&&module.exports) module.exports=api;
 if(root) root.REGI_CLOUD_SYNC_PREVIEW=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(){
 "use strict";
 function preparePreview(storage,selectedCategories,snapshotBuilder){
  if(!snapshotBuilder||typeof snapshotBuilder.buildSnapshot!=="function"||typeof snapshotBuilder.validateSnapshot!=="function") throw new Error("snapshot_builder_required");
  const snapshot=snapshotBuilder.buildSnapshot(storage,selectedCategories);
  snapshotBuilder.validateSnapshot(snapshot);
  const json=JSON.stringify(snapshot,null,2);
  const byteLength=new TextEncoder().encode(JSON.stringify(snapshot)).length;
  return Object.freeze({snapshot,json,byteLength,categoryCount:selectedCategories.length});
 }
 return Object.freeze({preparePreview});
});
