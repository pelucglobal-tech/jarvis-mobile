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
