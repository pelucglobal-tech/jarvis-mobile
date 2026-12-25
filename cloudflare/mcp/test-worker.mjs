import test from "node:test";
import assert from "node:assert/strict";
import worker from "./worker.js";

const KEY = "test-only-regi-mcp-key-0123456789-ABCDEFGHIJKLMNOPQRSTUVWXYZ";

test("health exposes only safe connector configuration", async () => {
  const response = await worker.fetch(new Request("https://regi-mcp.pelucglobal.workers.dev/health"), {});
  assert.equal(response.status, 200);
  const body = await response.json();
  assert.equal(body.authenticationRequired, true);
  assert.equal(body.toolsAreReadOnly, true);
  assert.equal(body.configured, false);
});

test("MCP endpoint fails closed when secret is absent", async () => {
  const response = await worker.fetch(new Request("https://regi-mcp.pelucglobal.workers.dev/mcp", {
    method: "POST",
    headers: { "Content-Type": "application/json", "Accept": "application/json, text/event-stream" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-11-25", capabilities: {}, clientInfo: { name: "test", version: "1.0" } } })
  }), {});
  assert.equal(response.status, 503);
  assert.equal((await response.json()).error, "mcp_auth_secret_not_configured");
});

test("MCP endpoint rejects missing or incorrect bearer credentials", async () => {
  const request = new Request("https://regi-mcp.pelucglobal.workers.dev/mcp", {
    method: "POST",
    headers: { "Content-Type": "application/json", "Accept": "application/json, text/event-stream", "Authorization": "Bearer wrong-key" },
    body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "initialize", params: { protocolVersion: "2025-11-25", capabilities: {}, clientInfo: { name: "test", version: "1.0" } } })
  });
  const response = await worker.fetch(request, { REGI_MCP_API_KEY: KEY });
  assert.equal(response.status, 401);
  assert.equal((await response.json()).error, "mcp_authentication_required");
});

test("only the MCP endpoint is exposed; there is no generic proxy or write route", async () => {
  for (const path of ["/api/jobs", "/proxy", "/mcp/admin", "/"]) {
    const response = await worker.fetch(new Request("https://regi-mcp.pelucglobal.workers.dev" + path), { REGI_MCP_API_KEY: KEY });
    assert.equal(response.status, 404, path);
  }
});
