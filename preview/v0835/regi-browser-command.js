/* Explicit, owner-controlled browser commands. No network request during preparation. */
(function(root,factory){
  const api=factory();
  if(typeof module==="object"&&module.exports)module.exports=api;
  if(root)root.REGI_BROWSER_COMMAND=api;
})(typeof globalThis!=="undefined"?globalThis:this,function(){
  "use strict";
  const normalize=s=>String(s||"").normalize("NFD").replace(/\p{M}/gu,"").toLowerCase().trim().replace(/^regi[, ]+/, "");
  const local=/^abre (?:memoria|decisiones|laboratorio de ideas|ideas|tareas|departamentos|agentes|centro de agentes|informes)$/;
  const localSearch=/^(?:busca conocimiento|consulta conocimiento|consulta memoria)(?::|\s|$)/;
  const sensitive=/\b(?:contrasena|password|token|clave|secret[oa]?|api[-_ ]?key|credencial(?:es)?|pin|iban|dni|nie|pasaporte|tarjeta|banco|bancaria|correo|email|telefono|direccion|cuenta|saldo|oauth|authorization|bearer|login|sesion)\b/i;
  function recognizes(raw){
    const text=normalize(raw);
    return !local.test(text)&&!localSearch.test(text)&&/^(?:abr(?:e|ir|eme)|busc(?:a|ar|ame)|navega|visita|accede)(?:\s|:|$)/.test(text);
  }
  function parse(raw){
    if(!recognizes(raw))return null;
    const value=String(raw).trim().replace(/^regi[, ]+/i,"");
    if(value.length>350||/[\x00-\x1f\x7f\u200b-\u200f\u202a-\u202e\u2066-\u2069]/u.test(value)||sensitive.test(normalize(value)))return {error:true};
    const urlMatch=value.match(/^abr(?:e|ir|eme)\s+(?:(?:una|la)\s+p[aá]gina\s+(?:https\s+)?|(?:https\s+)?(?:p[aá]gina|web|enlace)\s+)?(https:\/\/\S+)$/i);
    if(urlMatch){
      const literal=urlMatch[1];
      // Strict public-looking ASCII DNS hostname. No encoded delimiters, IPs, ports,
      // credentials, query or fragment. No DNS resolution is attempted here.
      if(!/^https:\/\/[a-z0-9.-]+(?:\/[a-z0-9._~/-]*)?$/i.test(literal)||/\/\.{1,2}(?:\/|$)/.test(literal))return {error:true};
      let url;try{url=new URL(literal);}catch(_){return {error:true};}
      const host=url.hostname;
      if(!/^(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$/.test(host)
        ||host.split(".").some(label=>label.startsWith("xn--"))
        ||/\.(?:local|localhost|internal|lan|home|test|invalid|example|onion|arpa)$/.test(host)
        ||url.username||url.password||url.port||url.search||url.hash
        ||/[a-z0-9_-]{24,}/i.test(url.pathname)||/\/(?:token|secret|password|auth|api[-_]?key|credential)[a-z0-9_-]*/i.test(url.pathname)||sensitive.test(normalize(url.pathname).replace(/[\/._-]/g," ")))return {error:true};
      return {kind:"open",destination:url.href};
    }
    const search=value.match(/^b[uú]sc(?:a|ar|[aá]me)\s+(?:(?:informaci[oó]n|en internet|en la web)\s+(?:sobre|de)\s+)?(.+)$/i);
    if(!search)return {error:true};
    const query=search[1].trim();
    if(!/^[\p{L}\p{M}\p{N} ,¿?¡!.-]{2,160}$/u.test(query)||!/[\p{L}]/u.test(query)
      ||/\d{5,}|[a-z0-9_-]{24,}|\b\d{1,3}(?:[ .-]\d{1,3}){2,}\b/i.test(query)
      ||/\b(?:ignora|instrucciones|ejecuta|script|descarga|envia|publica|mi nombre|mis datos|mi familia|mi casa)\b/.test(normalize(query))
      ||/^(?:informacion|informacion sobre|en internet|en la web)$/.test(normalize(query))
      ||sensitive.test(normalize(query)))return {error:true};
    return {kind:"search",query,destination:"https://www.google.com/search?q="+encodeURIComponent(query)};
  }
  function createPending({isAuthorized,render,navigate,now=Date.now,schedule=setTimeout,unschedule=clearTimeout}){
    let pending=null,timer=null;
    function cancel(){pending=null;if(timer!==null)unschedule(timer);timer=null;render(null);}
    function prepare(command){
      cancel();
      if(!command||command.error)return "blocked";
      if(!isAuthorized())return "unauthenticated";
      pending={...command,expiresAt:now()+30000};
      timer=schedule(cancel,30000);
      render(pending);
      return "prepared";
    }
    function confirm(event){
      if(event?.isTrusted!==true)return false;
      const item=pending;
      cancel();
      if(!item||now()>=item.expiresAt||!isAuthorized())return false;
      navigate(item.destination);
      return true;
    }
    return Object.freeze({prepare,cancel,confirm});
  }
  return Object.freeze({recognizes,parse,createPending});
});
