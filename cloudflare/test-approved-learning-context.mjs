import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const source = readFileSync(new URL("../preview/v0835/index.html", import.meta.url), "utf8");

test("only explicitly approved learning is automatically retrieved for chat", () => {
  assert.match(source, /match\.item\?\.reviewStatus==='approved'/);
  assert.match(source, /match\.item\?\.reviewRequired===false/);
  assert.match(source, /match\.item\?\.autoApplied!==true/);
  assert.match(source, /const approvedLearning=knowledgeMatches\(raw\)\.filter/);
  assert.match(source, /const mergedMemory=\[\.\.\.approvedLearning/);
});

test("general memory remains opt-in and pending evidence is not labelled approved", () => {
  assert.match(source, /id="useKnowledgeWithAI" type="checkbox"/);
  assert.match(source, /Los registros pendientes no se usan como aprendizaje aprobado/);
  assert.match(source, /MEMORIA '\+\(i\+1\)\+\(pending\?' · EVIDENCIA PENDIENTE DE REVISIÓN'/);
});
