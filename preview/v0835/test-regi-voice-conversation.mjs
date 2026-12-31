import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import vm from "node:vm";

const source = readFileSync(new URL("./regi-voice-conversation.js", import.meta.url), "utf8");

test("voice transcription waits for an explicit Send click before running a command", async () => {
  const command = { value: "" };
  const voiceStatus = { textContent: "" };
  const reply = { textContent: "" };
  let recognition;
  let runCommandCalls = 0;

  class FakeSpeechRecognition {
    constructor() { recognition = this; }
    start() { this.started = true; }
    abort() {}
  }

  const window = {
    SpeechRecognition: FakeSpeechRecognition,
    runCommand: async () => { runCommandCalls++; },
    setVoiceStatus(message) { voiceStatus.textContent = message; },
    setReply(message) { reply.textContent = message; },
    addEventListener() {},
    startRegiMicVisualizer() {},
    stopRegiMicVisualizer() {}
  };
  const document = {
    readyState: "loading",
    addEventListener() {},
    getElementById(id) {
      if (id === "command") return command;
      if (id === "voiceStatus") return voiceStatus;
      if (id === "reply") return reply;
      return null;
    }
  };

  vm.runInNewContext(source, { window, document });
  window.startVoice();
  assert.ok(recognition?.started);

  await recognition.onresult({
    results: [[{ transcript: "Hola REGI, revisa el proyecto" }]]
  });

  assert.equal(command.value, "Hola REGI, revisa el proyecto");
  assert.equal(runCommandCalls, 0, "recognition must not submit or execute the transcript");
  assert.match(voiceStatus.textContent, /Revisa el texto y pulsa.*Enviar/);
  assert.match(reply.textContent, /Revísalo y pulsa.*Enviar/);

  await window.runCommand();
  assert.equal(runCommandCalls, 1, "the command runs only after the explicit Send action");
});


test("credential-shaped prompts are not retained as learning candidates", async () => {
  const command = {value:"a".repeat(64)}, reply = {textContent:""}, approve={disabled:false,textContent:""};
  const window = {REGI_BRAIN:{isSensitive:text=>/^[a-f0-9]{64}$/.test(text)},runCommand:async()=>{command.value="";reply.textContent="Dato sensible excluido"},addEventListener(){}};
  const document={readyState:"loading",addEventListener(){},getElementById:id=>({command,reply,regiApproveLearning:approve}[id]||null)};
  vm.runInNewContext(source,{window,document});
  await window.runCommand();
  assert.equal(window.regiLastConversationPrompt, "");
  assert.equal(approve.disabled,true);
});

test("late events from a stopped manual recognition cannot change the active transcript", async () => {
  const command={value:""}, reply={textContent:""}, instances=[];
  let secondCapture=0;
  class SR {constructor(){instances.push(this)} start(){} abort(){}}
  const window={SpeechRecognition:SR,setVoiceStatus(){},setReply(v){reply.textContent=v},addEventListener(){},startRegiMicVisualizer(){secondCapture++},stopRegiMicVisualizer(){}};
  const document={readyState:"loading",addEventListener(){},getElementById(id){return {command,reply}[id]||null}};
  vm.runInNewContext(source,{window,document});
  window.startVoice(); const old=instances[0];
  window.startVoice(); const live=instances[1];
  old.onend(); await old.onresult({results:[[{transcript:"stale"}]]});
  assert.equal(command.value,"");
  live.onstart();await live.onresult({results:[[{transcript:"nueva"}]]});
  assert.equal(command.value,"nueva");
  assert.equal(secondCapture,0,"no additional audio stream competes with recognition");
  window.stopVoice();await live.onresult({results:[[{transcript:"late"}]]});
  assert.equal(command.value,"nueva");
});

test("speech completion generation ignores callbacks after cancel and after replacement", () => {
  const page=readFileSync(new URL("./index.html",import.meta.url),"utf8");
  const section=page.slice(page.indexOf("let regiSpeechEpoch="),page.indexOf("\nfunction speakLastReply"));
  assert.ok(section.includes("function speakText"));
  const utterances=[];const statuses=[];let cancels=0,completions=0;
  const window={speechSynthesis:{cancel(){cancels++},getVoices(){return []},speak(u){utterances.push(u)}}};
  const ctx=vm.createContext({window,SpeechSynthesisUtterance:class{constructor(text){this.text=text}},
    getRegiVoiceSettings:()=>({rate:1,pitch:1,voiceURI:""}),setVoiceStatus:s=>statuses.push(s),
    done:()=>completions++});
  vm.runInContext(section+"\nspeakText('primera',done)",ctx);
  utterances[0].onstart();
  vm.runInContext("regiCancelSpeech()",ctx);
  const oldState=statuses.at(-1),oldCancel=cancels;
  utterances[0].onend();utterances[0].onerror();utterances[0].onstart();
  assert.equal(statuses.at(-1),oldState);assert.equal(completions,1);assert.equal(cancels,oldCancel);
  vm.runInContext("speakText('segunda',done);speakText('tercera',done)",ctx);
  utterances[2].onstart();const state=statuses.at(-1);
  utterances[1].onerror();assert.equal(statuses.at(-1),state);
  utterances[2].onend();utterances[2].onend();
  assert.equal(completions,3);assert.match(statuses.at(-1),/terminada/);
});

test("manual stop cancels speech exactly once if hands-free is inactive", () => {
  let cancels=0;const window={regiStopHandsFree:()=>false,regiCancelSpeech:()=>cancels++,addEventListener(){}};
  const document={readyState:"loading",addEventListener(){},getElementById(){return null}};
  vm.runInNewContext(source,{window,document});
  window.stopVoice();assert.equal(cancels,1);
  window.regiStopHandsFree=()=>true;
  window.stopVoice();assert.equal(cancels,1,"hands-free already stopped speech");
});
