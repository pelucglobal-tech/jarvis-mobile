import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const config = await readFile(new URL("./wrangler.toml", import.meta.url), "utf8");
const deploy = await readFile(new URL("../.github/workflows/deploy-regi-worker.yml", import.meta.url), "utf8");

test("Gemini stays OFF and Cloudflare AI flags are consistently owner-confirmed", () => {
  assert.match(config, /REGI_ZERO_COST_CONFIRMED\s*=\s*"false"/);
  assert.doesNotMatch(config, /REGI_ZERO_COST_CONFIRMED\s*=\s*"true"/);
  const agent = config.match(/REGI_AGENT_EXECUTION_ENABLED\s*=\s*"(true|false)"/)?.[1];
  const enabled = config.match(/REGI_CLOUDFLARE_AI_ENABLED\s*=\s*"(true|false)"/)?.[1];
  const free = config.match(/REGI_CLOUDFLARE_AI_FREE_CONFIRMED\s*=\s*"(true|false)"/)?.[1];
  assert.ok(agent === "true" || agent === "false");
  assert.equal(enabled, free, "Cloudflare AI enablement and free-tier confirmation must match");
  assert.equal(agent, enabled, "manual agent AI execution must match the confirmed provider gate");
  assert.match(config, /binding\s*=\s*"AI"/);
});

test("production deploy keeps Gemini disabled and checks Workers AI status without inference", () => {
  assert.match(deploy, /typeof response\.providers\?\.gemini !== "boolean"/);
  assert.match(deploy, /response\.geminiZeroCostConfirmed !== false/);
  assert.match(deploy, /response\.geminiChatEnabled !== false/);
  assert.match(deploy, /configured enablement state verified/);
  assert.doesNotMatch(deploy, /Configure Gemini API secret|secrets\.GEMINI_API_KEY/);
});
