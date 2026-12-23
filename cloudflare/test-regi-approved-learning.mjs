import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';

const source = readFileSync(new URL('../preview/v0835/regi-voice-conversation.js', import.meta.url), 'utf8');

test('captures typed and spoken prompts before runCommand clears the input', () => {
  assert.match(source, /const originalRunCommand = window\.runCommand/);
  assert.match(source, /window\.regiLastConversationPrompt = prompt/);
  assert.match(source, /return originalRunCommand\.apply\(this, args\)/);
});

test('approved learning uses the last completed prompt and remains owner-click gated', () => {
  assert.match(source, /window\.regiLastConversationPrompt \|\| lastSpokenPrompt/);
  assert.match(source, /button\.addEventListener\('click'/);
  assert.match(source, /regiSaveApprovedLearning\(item\)/);
  assert.match(source, /Conversación aprobada expresamente por el propietario/);
});
