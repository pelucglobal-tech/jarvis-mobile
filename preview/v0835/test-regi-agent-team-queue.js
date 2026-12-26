"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const source = fs.readFileSync(require.resolve("./regi-agent-team-client.js"), "utf8");
const missionStart = source.indexOf("  const MULTI_AREA_MISSIONS = [");
const missionEnd = source.indexOf("\n  ];", missionStart) + 5;
const functionStart = source.indexOf("  async function enqueueAllWorkstreams() {");
const functionEnd = source.indexOf("\n  async function runTeam()", functionStart);
if (missionStart < 0 || missionEnd < 5 || functionStart < 0 || functionEnd < 0) throw new Error("Could not locate queue source");
const declarations = source.slice(missionStart, missionEnd);
const handler = source.slice(functionStart, functionEnd);
function harness({ failAt = 0, existingCampaign = "" } = {}) {
  const values = new Map(existingCampaign ? [["regi.multiAreaCampaign.v1", existingCampaign]] : []);
  const requests = [], messages = [];
  let call = 0;
  const button = { disabled: false, textContent: "Activar las seis líneas de trabajo" };
  const context = {
    MULTI_AREA_CAMPAIGN_KEY: "regi.multiAreaCampaign.v1",
    byId: () => button,
    window: { getRegiAiSession: async () => "synthetic-session" },
    localStorage: {
      getItem: key => values.has(key) ? values.get(key) : null,
      setItem: (key, value) => values.set(key, String(value)),
      removeItem: key => values.delete(key)
    },
    api: async (path, token, body) => {
      call++;
      if (failAt && call === failAt) throw new Error("synthetic_network_failure");
      requests.push({ path, token, body });
      return { job: { id: body.metadata.sourceTaskId } };
    },
    apiGet: async () => ({ jobs: [] }),
    refreshAgentQueue: async () => {},
    showMessage: (message, kind) => messages.push({ message, kind })
  };
  vm.runInNewContext(declarations + "\n" + handler + "\nthis.run = enqueueAllWorkstreams;", context);
  return { run: context.run, requests, messages, values };
}
test("six workstreams get unique idempotency keys and clear the campaign after success", async () => {
  const h = harness();
  await h.run();
  assert.equal(h.requests.length, 6);
  const keys = h.requests.map(item => item.body.metadata.sourceTaskId);
  assert.equal(new Set(keys).size, 6);
  assert.ok(keys.every(key => key.startsWith("regi-multi-area:campaign-")));
  assert.equal(h.values.has("regi.multiAreaCampaign.v1"), false);
  assert.match(h.messages.at(-1).message, /guardadas o ya existían/);
});
test("partial failure preserves the campaign key so retry reuses prior idempotency keys", async () => {
  const first = harness({ failAt: 3 });
  await first.run();
  assert.equal(first.requests.length, 2);
  const campaign = first.values.get("regi.multiAreaCampaign.v1");
  assert.ok(campaign);
  const second = harness({ existingCampaign: campaign });
  await second.run();
  assert.equal(second.requests.length, 6);
  assert.ok(second.requests.every(item => item.body.metadata.sourceTaskId.includes(campaign)));
  assert.equal(second.values.has("regi.multiAreaCampaign.v1"), false);
});
