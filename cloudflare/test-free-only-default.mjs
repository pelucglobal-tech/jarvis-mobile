import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const config = await readFile(new URL("./wrangler.toml", import.meta.url), "utf8");
const deploy = await readFile(new URL("../.github/workflows/deploy-regi-worker.yml", import.meta.url), "utf8");

test("Gemini zero-cost confirmation defaults to OFF in production config", () => {
  assert.match(config, /REGI_ZERO_COST_CONFIRMED\s*=\s*"false"/);
  assert.doesNotMatch(config, /REGI_ZERO_COST_CONFIRMED\s*=\s*"true"/);
  assert.match(config, /REGI_AGENT_EXECUTION_ENABLED\s*=\s*"false"/);
  assert.match(config, /REGI_CLOUDFLARE_AI_ENABLED\s*=\s*"false"/);
  assert.match(config, /REGI_CLOUDFLARE_AI_FREE_CONFIRMED\s*=\s*"false"/);
  assert.match(config, /binding\s*=\s*"AI"/);
});

test("production deploy accepts configured Gemini but requires zero-cost confirmation to remain OFF", () => {
  assert.match(deploy, /response\.providers\?\.gemini !== true/);
  assert.match(deploy, /response\.geminiZeroCostConfirmed !== false/);
  assert.match(deploy, /response\.geminiChatEnabled !== false/);
  assert.match(deploy, /both AI inference providers remain OFF/);
});
