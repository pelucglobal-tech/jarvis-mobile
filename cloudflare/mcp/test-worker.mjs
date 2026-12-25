import test from "node:test";
import assert from "node:assert/strict";
import {
  MCP_TOOL_NAMES,
  RAW_FILES,
  MAX_DOCUMENT_CHARS,
  constantTimeEqual,
  isValidMcpKey,
  hasValidBearer,
  getAllowlistedSource
} from "./contract.js";

const KEY = "test-only-regi-mcp-key-0123456789-ABCDEFGHIJKLMNOPQRSTUVWXYZ";

test("only four read-only MCP tools are declared", () => {
  assert.deepEqual(MCP_TOOL_NAMES, [
    "get_regi_status",
    "read_regi_project_board",
    "read_aula_digital_editorial_review",
    "read_aula_digital_source_access_report"
  ]);
});

test("source allowlist contains only three fixed public project documents", () => {
  assert.deepEqual(Object.keys(RAW_FILES).sort(), [
    "aula_editorial_review",
    "aula_source_access_report",
    "project_board"
  ]);
  assert.equal(getAllowlistedSource("project_board"), RAW_FILES.project_board);
  assert.equal(getAllowlistedSource("../../wrangler.toml"), null);
  assert.equal(getAllowlistedSource("https://attacker.example"), null);
  assert.equal(MAX_DOCUMENT_CHARS, 24000);
});

test("MCP key must be long and bounded", () => {
  assert.equal(isValidMcpKey(KEY), true);
  assert.equal(isValidMcpKey("short"), false);
  assert.equal(isValidMcpKey("x".repeat(257)), false);
  assert.equal(isValidMcpKey(undefined), false);
});

test("bearer authentication accepts only the exact configured key", () => {
  const request = token => new Request("https://regi-mcp.pelucglobal.workers.dev/mcp", {
    method: "POST",
    headers: token ? { Authorization: "Bearer " + token } : {}
  });
  assert.equal(hasValidBearer(request(KEY), KEY), true);
  assert.equal(hasValidBearer(request("wrong-key"), KEY), false);
  assert.equal(hasValidBearer(request(KEY), "short"), false);
  assert.equal(hasValidBearer(request(KEY), KEY + "x"), false);
  assert.equal(hasValidBearer(request(null), KEY), false);
});

test("constant-time comparison rejects unequal types and lengths", () => {
  assert.equal(constantTimeEqual("abc", "abc"), true);
  assert.equal(constantTimeEqual("abc", "abd"), false);
  assert.equal(constantTimeEqual("abc", "ab"), false);
  assert.equal(constantTimeEqual(null, "abc"), false);
});
