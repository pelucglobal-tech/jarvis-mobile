"use strict";

const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const test = require("node:test");
const assert = require("node:assert/strict");

const source = fs.readFileSync(path.join(__dirname, "../preview/v0835/regi-voice-conversation.js"), "utf8");

function node(id = "") {
  const listeners = {};
  return {
    id, textContent: "", innerText: "", value: "", disabled: false,
    style: {}, attributes: {}, children: [], listeners,
    parentElement: null, isConnected: true,
    addEventListener(type, fn) { listeners[type] = fn; },
    setAttribute(name, value) { this.attributes[name] = value; },
    appendChild(child) { child.parentElement = this; this.children.push(child); },
    remove() { this.isConnected = false; },
    click() { if (listeners.click) return listeners.click({ target: this }); },
    select() {}
  };
}

function harness() {
  const reply = node("reply");
  const command = node("command");
  const nodes = { reply, command };
  const parent = node("reply-parent");
  parent.appendChild = function (child) {
    child.parentElement = this;
    this.children.push(child);
    if (child.id) nodes[child.id] = child;
  };
  parent.appendChild(reply);
  const saved = [];
  const statuses = [];
  let runCount = 0;
  let syncCount = 0;
  const document = {
    readyState: "complete",
    getElementById(id) { return nodes[id] || null; },
    createElement(tag) { return node(tag); },
    addEventListener() {},
    body: { appendChild() {} },
    execCommand() { return true; }
  };
  const window = {
    document,
    addEventListener() {},
    setVoiceStatus(message) { statuses.push(message); },
    setReply(message) { reply.textContent = message; },
    runCommand: async () => {
      runCount++;
      reply.textContent = "Respuesta completa de REGI.";
      command.value = "";
    },
    regiSaveApprovedLearning(item) { saved.push(item); return true; },
    regiPushApprovedLearning: async () => { syncCount++; return { revision: 12 }; },
    log() {},
    renderKnowledge() {}
  };
  const sandbox = { window, document, navigator: {}, Date, console };
  vm.runInNewContext(source, sandbox);
  return { window, nodes, reply, command, saved, statuses, counts: () => ({ runCount, syncCount }) };
}

test("learning is not saved until the owner clicks the approval button", () => {
  const h = harness();
  const approve = h.nodes.regiApproveLearning;
  assert.ok(approve);
  assert.equal(h.saved.length, 0);
  assert.equal(h.nodes.regiSyncApprovedLearning.disabled, true);
});

test("owner approval saves a reviewed record locally and enables separate cloud sync", async () => {
  const h = harness();
  h.command.value = "Prioriza el desarrollo de REGI";
  await h.window.runCommand();
  assert.equal(h.counts().runCount, 1);
  assert.equal(h.saved.length, 0);
  await h.nodes.regiApproveLearning.click();
  assert.equal(h.saved.length, 1);
  assert.match(h.saved[0].title, /Prioriza el desarrollo de REGI/);
  assert.match(h.saved[0].body, /Respuesta completa de REGI/);
  assert.equal(h.saved[0].reviewStatus, "approved");
  assert.equal(h.saved[0].reviewRequired, false);
  assert.equal(h.saved[0].autoApplied, false);
  assert.equal(h.nodes.regiApproveLearning.disabled, true);
  assert.equal(h.nodes.regiSyncApprovedLearning.disabled, false);
  assert.equal(h.counts().syncCount, 0);
  await h.nodes.regiSyncApprovedLearning.click();
  assert.equal(h.counts().syncCount, 1);
  assert.match(h.statuses.at(-1), /Revisión 12/);
});

test("empty or incomplete conversations cannot be saved as learning", async () => {
  const h = harness();
  h.command.value = "Pregunta sin respuesta";
  h.window.regiLastConversationPrompt = "Pregunta sin respuesta";
  h.reply.textContent = "REGI está preparando tu respuesta…";
  await h.nodes.regiApproveLearning.click();
  assert.equal(h.saved.length, 0);
  assert.match(h.statuses.at(-1), /Primero completa una conversación/);
});

test("voice transcription is reviewable and does not send automatically", () => {
  const h = harness();
  let recognition;
  h.window.SpeechRecognition = function () { recognition = this; this.start = () => {}; this.abort = () => {}; };
  h.window.startVoice();
  recognition.onresult({ results: [[{ transcript: "Abre el panel de agentes" }]] });
  assert.equal(h.command.value, "Abre el panel de agentes");
  assert.equal(h.counts().runCount, 0);
  assert.match(h.statuses.at(-1), /Revisa el texto y pulsa/);
});
