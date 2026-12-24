import { readFile } from "node:fs/promises";
import vm from "node:vm";
import assert from "node:assert/strict";

const path = new URL("../preview/v0835/index.html", import.meta.url);
const html = await readFile(path, "utf8");
assert.match(html, /value="cloudflare_workers_ai"/);
assert.match(html, /data\\.cloudflareWorkersAIEnabled===true/);
assert.match(html, /REGI está preparando tu respuesta/);
assert.match(html, /provider:selectedProvider/);

const pattern = /<script\b([^>]*)>([\s\S]*?)<\/script>/gi;
let match;
let checked = 0;
while ((match = pattern.exec(html))) {
  const attrs = match[1] || "";
  const source = match[2] || "";
  if (/\bsrc\s*=/.test(attrs)) continue;
  const type = (attrs.match(/\btype\s*=\s*["']([^"']+)["']/i) || [])[1] || "";
  if (type && !/^(text|application)\/(javascript|ecmascript)$/i.test(type) && type !== "module") continue;
  if (!source.trim()) continue;
  new vm.Script(source, { filename: `preview/v0835/index.html:inline-script-${++checked}` });
}
if (checked < 4) throw new Error(`Expected at least four inline scripts; checked ${checked}`);
console.log(`PASS: syntax checked ${checked} inline JavaScript blocks in preview/v0835/index.html.`);
