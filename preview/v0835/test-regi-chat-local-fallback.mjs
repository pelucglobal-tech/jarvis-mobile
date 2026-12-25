import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";

const page = readFileSync(new URL("./index.html", import.meta.url), "utf8");

test("conversation UI accepts explicit local fallback without claiming AI inference", () => {
  assert.match(page, /!\['cloudflare_workers_ai','local'\]\.includes\(actualProvider\)/);
  assert.match(page, /actualProvider==='local'&&actualMode!=='offline_rules'/);
  assert.match(page, /responseMetadata=\{provider:actualProvider,model:data\.result\?\.model\|\|'no indicado',mode:actualMode\}/);
  assert.doesNotMatch(page, /Cloudflare Workers AI no ejecutó esta solicitud/);
});
