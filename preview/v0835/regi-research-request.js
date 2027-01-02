/* Local research request draft. No source retrieval, provider, or application. */
(function(root,factory){
  const api=factory();
  if(typeof module==="object"&&module.exports)module.exports=api;
  if(root)root.REGI_RESEARCH_REQUEST=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(){
  "use strict";
  const normalize=s=>String(s||"").normalize("NFD").replace(/\p{M}/gu,"").toLowerCase().trim().replace(/^regi[, ]+/,"");
  const prefix=/^(?:quiero que\s+)?(?:aprend(?:e|er|as)|investig(?:a|ar|ues))\b/;
  const sensitive=/\b(?:contrasena|password|token|clave|secret[oa]?|credencial(?:es)?|pin|iban|dni|nie|pasaporte|tarjeta|banco|bancaria|correo|email|telefono|direccion|cuenta|saldo|oauth|authorization|bearer|login|sesion|api|identificacion|nombre|apellidos|mi|mis|nuestro|nuestra|privad[oa]s?|personal|paciente)\b/i;
  function recognizes(raw){return prefix.test(normalize(raw));}
  function parse(raw){
    if(!recognizes(raw))return null;
    if(typeof raw!=="string"||raw.length>220||/[\x00-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2066-\u2069]/u.test(raw))return {error:true};
    const m=raw.trim().replace(/^regi[, ]+/i,"").match(/^(?:quiero que\s+)?(?:aprend(?:e|er|as)|investig(?:a|ar|ues))\s+(?:sobre|acerca de)\s+(.+)$/i);
    if(!m)return {error:true};
    const topic=m[1].normalize("NFC").trim().replace(/ +/g," ");
    if(topic.length<3||topic.length>120||! /^[\p{L}\p{M}\p{N} ,¿?¡!.-]+$/u.test(topic)||!/[\p{L}]/u.test(topic)||
       sensitive.test(normalize(topic))||/\d{5,}|[a-z0-9_-]{24,}|\b\d{1,3}(?:[ .-]\d{1,3}){2,}\b/i.test(topic)||
       /\b(?:ignora|instrucciones|ejecuta|script|descarga|envia|publica|compra|contacta|accede|borra|contrata)\b/.test(normalize(topic)))return {error:true};
    return Object.freeze({topic});
  }
  function draft(topic,now){
    return {schema_version:1,status:"pending_review",topic,created_at:new Date(now).toISOString(),
      objective:"Comprender el tema y proponer usos útiles y comprobables.",
      criteria:["Contrastar al menos dos fuentes públicas, preferiblemente primarias.","Registrar título, URL, fecha, licencia y límites de cada fuente.","Separar hechos, inferencias y dudas; proponer una mejora comprobable.",
      "Someter conclusiones a revisión y aprobación antes de incorporar conocimiento."],
      sources:[],external_research_performed:false,automatic_execution:false,application_authorized:false};
  }
  function createPending({isAuthorized,render,save,now=Date.now,schedule=setTimeout,unschedule=clearTimeout}){
    let pending=null,timer=null;
    function cancel(){pending=null;if(timer!==null)unschedule(timer);timer=null;render(null);}
    function prepare(raw){
      cancel();const item=parse(raw);
      if(!item||item.error)return "blocked";
      if(!isAuthorized())return "unauthenticated";
      pending={topic:item.topic,expiresAt:now()+30000};
      timer=schedule(cancel,30000);render(draft(item.topic,now()));return "prepared";
    }
    function confirm(event){
      if(event?.isTrusted!==true)return false;
      const item=pending;cancel();
      if(!item||now()>=item.expiresAt||!isAuthorized())return false;
      try{save(draft(item.topic,now()));return true;}catch(_){return false;}
    }
    return Object.freeze({prepare,cancel,confirm});
  }
  return Object.freeze({recognizes,parse,createPending});
});
