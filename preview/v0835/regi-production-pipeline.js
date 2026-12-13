(function(root){
 "use strict";
 function normalizeStages(value,total){
  if(!Array.isArray(value)||!Number.isInteger(total)||total<1)return [];
  const valid=[...new Set(value.filter(n=>Number.isInteger(n)&&n>=0&&n<total))].sort((a,b)=>a-b);
  const contiguous=[];for(let i=0;i<valid.length&&valid[i]===i;i++)contiguous.push(i);
  return contiguous;
 }
 function setStage(value,index,checked,total){
  if(!Number.isInteger(total)||total<1||!Number.isInteger(index)||index<0||index>=total) return {ok:false,stages:normalizeStages(value,total),reason:"invalid_stage"};
  const stages=normalizeStages(value,total);
  if(checked){
   if(index!==stages.length)return {ok:false,stages,reason:"previous_stage_required"};
   return {ok:true,stages:[...stages,index],reason:null};
  }
  if(!stages.includes(index))return {ok:true,stages,reason:null};
  return {ok:true,stages:stages.filter(n=>n<index),reason:null};
 }
 function progress(value,total){
  const stages=normalizeStages(value,total);
  return {stages,completed:stages.length,total,percent:Math.round(stages.length/total*100),nextStage:stages.length<total?stages.length:null,complete:stages.length===total};
 }
 root.REGIProductionPipeline=Object.freeze({normalizeStages,setStage,progress});
 if(typeof module!=="undefined"&&module.exports)module.exports=root.REGIProductionPipeline;
})(typeof window!=="undefined"?window:globalThis);
