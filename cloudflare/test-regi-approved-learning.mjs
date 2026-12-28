import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const source = readFileSync(new URL('../preview/v0835/regi-voice-conversation.js', import.meta.url), 'utf8');
const voiceSource = source;

test('captures typed and spoken prompts before runCommand clears the input', () => {
  assert.match(source, /const originalRunCommand = window\.runCommand/);
  assert.match(source, /window\.regiLastConversationPrompt = prompt/);
  assert.match(source, /const result = await originalRunCommand\.apply\(this, args\)/);\n  assert.match(source, /approve\.disabled = incomplete/);
});

test('approved learning uses the last completed prompt and remains owner-click gated', () => {
  assert.match(source, /window\.regiLastConversationPrompt \|\| lastSpokenPrompt/);
  assert.match(source, /button\.addEventListener\('click'/);
  assert.match(source, /regiSaveApprovedLearning\(item\)/);
  assert.match(source, /Conversación aprobada expresamente por el propietario/);
});


const syncUi = readFileSync(new URL('../preview/v0835/regi-cloud-sync-ui.js', import.meta.url), 'utf8');

test('approved learning cloud sync requires explicit owner confirmation and uploads approved records only', () => {
  assert.match(voiceSource, /reviewStatus: 'approved'/);
  assert.match(voiceSource, /reviewRequired: false/);
  assert.match(voiceSource, /regiPushApprovedLearning/);
  assert.match(syncUi, /root\.regiPushApprovedLearning = async function/);
  assert.match(syncUi, /item\.reviewStatus === "approved"/);
  assert.match(syncUi, /item\.reviewRequired === false/);
  assert.match(syncUi, /item\.autoApplied !== true/);
  assert.match(syncUi, /root\.confirm\(/);
  assert.match(syncUi, /client\.push\(current, latest\.revision, mergedSnapshot\)/);
  assert.match(syncUi, /categories:\s*\{[\s\S]*knowledge:/);
});


test('approved learning sync preserves existing cloud pending evidence while excluding pending local records', () => {
  assert.match(syncUi, /for \(const item of cloudItems\)[\s\S]*mergedItems\.set\(recordKey\(item\), item\)/);
  assert.match(syncUi, /for \(const item of localItems\)[\s\S]*if \(isApproved\(item\)\) mergedItems\.set/);
  assert.match(syncUi, /const count = localItems\.filter\(isApproved\)\.length/);
});
