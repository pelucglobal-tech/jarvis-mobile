import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const config = await readFile(new URL("./wrangler.toml", import.meta.url), "utf8");
const deploy = await readFile(new URL("../.github/workflows/deploy-regi-worker.yml", import.meta.url), "utf8");

test("Gemini stays OFF and owner-authorized Cloudflare Workers AI is enabled", () => {
  assert.match(config, /REGI_ZERO_COST_CONFIRMED\s*=\s*"false"/);
  assert.doesNotMatch(config, /REGI_ZERO_COST_CONFIRMED\s*=\s*"true"/);
  const agent = config.match(/REGI_AGENT_EXECUTION_ENABLED\s*=\s*"(true|false)"/)?.[1];
  const enabled = config.match(/REGI_CLOUDFLARE_AI_ENABLED\s*=\s*"(true|false)"/)?.[1];
  const free = config.match(/REGI_CLOUDFLARE_AI_FREE_CONFIRMED\s*=\s*"(true|false)"/)?.[1];
  assert.ok(agent === "true" || agent === "false");
  assert.equal(enabled, "true", "Owner has confirmed Workers Free and authorized Workers AI");
  assert.equal(free, "true", "Owner-confirmed Workers Free gate must be enabled");
  assert.equal(agent, "true", "Owner-authorized manual agent execution must be enabled");
  assert.match(config, /binding\s*=\s*"AI"/);
});

test("production deploy keeps Gemini disabled and verifies owner-authorized Workers AI without inference", () => {
  assert.match(deploy, /typeof response\.providers\?\.gemini !== "boolean"/);
  assert.match(deploy, /response\.geminiZeroCostConfirmed !== false/);
  assert.match(deploy, /response\.geminiChatEnabled !== false/);
  assert.match(deploy, /cloudflareWorkersAIExecutionEnabled!==true/);
  assert.match(deploy, /executionMode!=="cloudflare_workers_ai"/);
  assert.match(deploy, /Workers AI execution enabled/);
  assert.doesNotMatch(deploy, /Configure Gemini API secret|secrets\.GEMINI_API_KEY/);
});
