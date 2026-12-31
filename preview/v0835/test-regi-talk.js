"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const sandbox = { module: { exports: {} }, setTimeout, clearTimeout, REGI_BROWSER_COMMAND: require("./regi-browser-command.js") };
vm.runInNewContext(fs.readFileSync(require.resolve("./regi-talk.js"), "utf8"), sandbox);
const { createConversation, recognitionTurn } = sandbox.module.exports;

async function talk(...phrases) {
  const ran = [], said = [];
  const conversation = createConversation({
    listen: async () => phrases.shift() || "", say: async t => said.push(t), run: async t => ran.push(t)
  });
  await conversation.start("Hola");
  return { ran, said, conversation };
}
test("questions run directly and changes need a spoken yes", async () => {
  const r = await talk("¿qué hago ahora?", "crea una tarea para llamar", "sí");
  assert.deepEqual(r.ran, ["¿qué hago ahora?", "crea una tarea para llamar"]);
});
test("anything but yes cancels the change", async () => {
  const r = await talk("completa la tarea x", "no");
  assert.deepEqual(r.ran, []);
});
test("approvals are screen only and goodbye ends the conversation", async () => {
  const r = await talk("aprueba la publicación", "adiós", "qué sabes de x");
  assert.deepEqual(r.ran, []);
  assert.equal(r.conversation.isActive(), false);
});

test("unrecognized conversation requires explicit permission to use AI", async () => {
  const r = await talk("cuéntame algo interesante", "sí");
  assert.deepEqual(r.ran, ["cuéntame algo interesante"]);
  assert.ok(r.said.some(text => text.includes("motor de IA")));
  const denied = await talk("cuéntame algo interesante", "vale");
  assert.deepEqual(denied.ran, []);
});
test("stop interrupts a pending action and sensitive text is not forwarded or repeated", async () => {
  const r = await talk("crea una tarea", "para", "sí");
  assert.deepEqual(r.ran, []);
  const s = await talk("recuerda que mi contraseña es prueba123", "sí");
  assert.deepEqual(s.ran, []);
  assert.ok(s.said.every(text => !text.includes("prueba123")));
});
test("confirmation is cancelled after silence", async () => {
  const r = await talk("crea una tarea", "", "sí");
  assert.deepEqual(r.ran, []);
  assert.ok(r.said.some(text => text.includes("cancelado")));
});

test("stopping while processing prevents a late result from rearming listening", async () => {
  let resume, entered, listened = 0, currentAtEnd = null;
  const started = new Promise(r=>entered=r);
  const c = createConversation({listen:async()=>{listened++;return "estado"},say:async()=>{},
    run:async(_t,_k,current)=>{entered();await new Promise(r=>resume=r);currentAtEnd=current()}});
  const running=c.start("Hola"); await started; c.stop(); resume(); await running;
  assert.equal(listened,1); assert.equal(currentAtEnd,false); assert.equal(c.isActive(),false);
});
test("interrupting a confirmation prompt cancels the pending action",async()=>{
  let entered, resume, said=0, ran=0, phrases=["crea una tarea","sí","","",""];
  const started=new Promise(r=>entered=r);
  const c=createConversation({listen:async()=>phrases.shift()||"",say:async()=>{if(++said===2){entered();await new Promise(r=>resume=r)}},run:async()=>ran++});
  const running=c.start("Hola");await started;c.interrupt();resume();await running;assert.equal(ran,0);
});
test("recognition stops after a final result and resolves only after microphone end", async()=>{
  let recognizer, stopped=0;
  class SR{constructor(){recognizer=this}start(){}stop(){stopped++}abort(){}}
  const turn=recognitionTurn(SR);let finished=false;turn.promise.then(()=>finished=true);
  recognizer.onresult({results:[Object.assign([{transcript:"hola"}],{isFinal:true})]});
  await Promise.resolve();assert.equal(stopped,1);assert.equal(finished,false);
  recognizer.onend();assert.equal(await turn.promise,"hola");
});
test("recognition abort ignores a delayed callback and settles",async()=>{
  let recognizer, aborts=0;
  class SR{constructor(){recognizer=this}start(){}abort(){aborts++}}
  const turn=recognitionTurn(SR);const stale=recognizer.onresult;turn.abort();
  stale({results:[Object.assign([{transcript:"mensaje tardío"}],{isFinal:true})]});
  assert.equal(await turn.promise,"");assert.equal(aborts,1);assert.equal(recognizer.onend,null);
});
test("permission failure stops rather than rearming the microphone",async()=>{
  let recognizer, reason;
  class SR{constructor(){recognizer=this}start(){}abort(){}}
  const turn=recognitionTurn(SR,{onFatal:r=>reason=r});recognizer.onerror({error:"not-allowed"});
  assert.equal(await turn.promise,"");assert.equal(reason,"not-allowed");
});

function fakeBrowser() {
  const elements={}, listeners={}, recognition=[], spoken=[];
  const node=()=>({hidden:false,style:{},textContent:"",children:[],listeners:{},
    append(...items){this.children.push(...items)},setAttribute(){},addEventListener(k,fn){this.listeners[k]=fn}});
  const body=node(), command={value:""}, reply={textContent:""}, calls=[];
  class SR {constructor(){recognition.push(this)}start(){this.onstart?.()}stop(){this.onend?.()}abort(){this.onend?.()}}
  let finishSpeech, finishRun;
  const root={SpeechRecognition:SR,document:{body,createElement:node,getElementById(id){return {command,reply}[id]||elements[id]||null},addEventListener(k,f){listeners[k]=f}},
    addEventListener(k,f){listeners[k]=f},speechSynthesis:{cancel(){}},
    setReply(t){reply.textContent=t},speakText(t,done){spoken.push(t);finishSpeech=done;return true},
    runCommand(opts){calls.push(opts);return new Promise(r=>finishRun=()=>{reply.textContent="Respuesta de prueba";r()})},stopVoice(){}};
  body.appendChild=n=>{body.children.push(n);elements[n.id]=n};
  sandbox.module.exports.install(root);
  const [indicator,interrupt,button]=body.children[0].children;
  return {root,recognition,spoken,calls,indicator,interrupt,button,finishSpeech:()=>finishSpeech(),finishRun:()=>finishRun()};
}
const tick=async()=>{for(let i=0;i<8;i++)await Promise.resolve()};
test("installed controller uses interrupt to release speech then resumes without microphone overlap",async()=>{
  const b=fakeBrowser();b.button.listeners.click();assert.equal(b.spoken.length,1);assert.equal(b.recognition.length,0);
  assert.equal(b.interrupt.hidden,false);b.interrupt.listeners.click();await tick();
  assert.equal(b.recognition.length,1);assert.equal(b.interrupt.hidden,true);
  b.recognition[0].onresult({results:[Object.assign([{transcript:"estado"}],{isFinal:true})]});await tick();
  assert.equal(b.calls.length,1);assert.equal(b.calls[0].silentVoice,true);assert.equal(b.calls[0].localOnly,true);
  b.finishRun();await tick();assert.equal(b.spoken.length,2);assert.equal(b.recognition.length,1);
  b.interrupt.listeners.click();await tick();assert.equal(b.recognition.length,2);
  b.root.regiStopHandsFree();await tick();
});
test("installed controller never speaks a delayed chat answer after stop",async()=>{
  const b=fakeBrowser();b.button.listeners.click();b.finishSpeech();await tick();
  b.recognition[0].onresult({results:[Object.assign([{transcript:"estado"}],{isFinal:true})]});await tick();
  assert.equal(b.calls.length,1);b.root.regiStopHandsFree();b.finishRun();await tick();
  assert.equal(b.spoken.length,1);assert.equal(b.recognition.length,1);
});

test("explicit external orders are prepared without voice or AI approval, including invalid URLs",async()=>{
  for(const phrase of ["abre https://a.com","abre http://a.com","búscame información sobre historia"]){
    const r=await talk(phrase,"sí");
    assert.deepEqual(r.ran,[phrase]);
    assert.ok(r.said.every(text=>!text.includes("motor de IA")));
  }
});
