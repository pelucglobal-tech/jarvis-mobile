"use strict";
(function(root){
  const KEY = "regi_subtask_reviews_v1";
  const MAX = 200;
  const STATES = ["proposed","approved","rejected","queued"];
  function clean(value,max){return String(value == null ? "" : value).trim().slice(0,max);}
  function validRecord(item){
    return !!item && typeof item.id==="string" && item.id.length<=100 &&
      typeof item.sourceTaskId==="string" && item.sourceTaskId.length>0 && item.sourceTaskId.length<=100 &&
      typeof item.title==="string" && item.title.length>0 && item.title.length<=120 &&
      typeof item.description==="string" && item.description.length<=1000 &&
      typeof item.department==="string" && item.department.length<=80 &&
      typeof item.stage==="string" && item.stage.length>0 && item.stage.length<=60 &&
      STATES.includes(item.status) && typeof item.createdAt==="string" && !Number.isNaN(Date.parse(item.createdAt)) &&
      typeof item.updatedAt==="string" && !Number.isNaN(Date.parse(item.updatedAt)) &&
      typeof item.ownerNote==="string" && item.ownerNote.length<=500;
  }
  function createReviewStore(storage){
    const store=storage || (root && root.localStorage);
    if(!store) throw new Error("storage_unavailable");
    function read(){
      let raw; try{raw=store.getItem(KEY);}catch(_){throw new Error("review_storage_unavailable");}
      if(!raw)return {version:1,items:[]};
      let data;try{data=JSON.parse(raw);}catch(_){throw new Error("review_data_invalid");}
      if(!data || data.version!==1 || !Array.isArray(data.items) || data.items.length>MAX || !data.items.every(validRecord)) throw new Error("review_data_invalid");
      if(new Set(data.items.map(x=>x.id)).size!==data.items.length)throw new Error("review_data_invalid");
      return data;
    }
    function write(data){
      if(data.items.length>MAX)throw new Error("review_limit_reached");
      try{store.setItem(KEY,JSON.stringify(data));}catch(e){if(e && (e.name==="QuotaExceededError"||e.code===22))throw new Error("review_storage_full");throw e;}
    }
    function list(){return read().items.slice().sort((a,b)=>a.createdAt.localeCompare(b.createdAt));}
    function propose(input){
      if(!input || typeof input!=="object" || Array.isArray(input))throw new Error("input_invalid");
      const sourceTaskId=clean(input.sourceTaskId,100), title=clean(input.title,120), stage=clean(input.stage,60);
      if(!sourceTaskId)throw new Error("source_task_required");
      if(!title)throw new Error("title_required");
      if(!stage)throw new Error("stage_required");
      const data=read();
      if(data.items.length>=MAX)throw new Error("review_limit_reached");
      const duplicate=data.items.some(x=>x.sourceTaskId===sourceTaskId && x.stage===stage && x.title.toLowerCase()===title.toLowerCase() && x.status!=="rejected");
      if(duplicate)throw new Error("proposal_duplicate");
      const now=new Date().toISOString();
      const item={id:"review_"+now.replace(/\D/g,"")+"_"+Math.random().toString(36).slice(2,8),sourceTaskId,title,
        description:clean(input.description,1000),department:clean(input.department,80),stage,status:"proposed",
        createdAt:now,updatedAt:now,ownerNote:""};
      data.items.push(item);write(data);return item;
    }
    function decide(id,decision,note){
      if(!["approved","rejected"].includes(decision))throw new Error("decision_invalid");
      const data=read(), item=data.items.find(x=>x.id===id);
      if(!item)throw new Error("proposal_not_found");
      if(item.status!=="proposed")throw new Error("proposal_already_reviewed");
      item.status=decision;item.ownerNote=clean(note,500);item.updatedAt=new Date().toISOString();write(data);return item;
    }
    function edit(id,changes){
      if(!changes || typeof changes!=="object" || Array.isArray(changes))throw new Error("changes_invalid");
      const data=read(),item=data.items.find(x=>x.id===id);
      if(!item)throw new Error("proposal_not_found");
      if(item.status!=="proposed")throw new Error("proposal_not_editable");
      if(changes.title!==undefined){const v=clean(changes.title,120);if(!v)throw new Error("title_required");item.title=v;}
      if(changes.description!==undefined)item.description=clean(changes.description,1000);
      if(changes.department!==undefined)item.department=clean(changes.department,80);
      item.updatedAt=new Date().toISOString();write(data);return item;
    }
    function markQueued(id){
      const data=read(),item=data.items.find(x=>x.id===id);
      if(!item)throw new Error("proposal_not_found");
      if(item.status==="queued")return item;
      if(item.status!=="approved")throw new Error("owner_approval_required");
      item.status="queued";item.updatedAt=new Date().toISOString();write(data);return item;
    }
    function toQueueInput(id){
      const item=read().items.find(x=>x.id===id);
      if(!item)throw new Error("proposal_not_found");
      if(item.status!=="approved")throw new Error("owner_approval_required");
      return {title:item.title,description:item.description,department:item.department,scope:"internal",sourceTaskId:item.id};
    }
    return {list,propose,decide,edit,toQueueInput,markQueued,storageKey:KEY};
  }
  const api={createReviewStore,storageKey:KEY,maxItems:MAX};
  if(typeof module!=="undefined"&&module.exports)module.exports=api;
  if(root)root.REGI_SUBTASK_REVIEW=api;
})(typeof window!=="undefined"?window:globalThis);
