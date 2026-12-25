export const MCP_TOOL_NAMES = Object.freeze([
  "get_regi_status",
  "read_regi_project_board",
  "read_aula_digital_editorial_review",
  "read_aula_digital_source_access_report"
]);

export const RAW_FILES = Object.freeze({
  project_board: "https://raw.githubusercontent.com/pelucglobal-tech/jarvis-mobile/main/agents/REGI_WORK_BOARD.md",
  aula_editorial_review: "https://raw.githubusercontent.com/pelucglobal-tech/jarvis-mobile/main/agents/REGI_AULA_DIGITAL_EDITORIAL_REVIEW_2026-12-25.md",
  aula_source_access_report: "https://raw.githubusercontent.com/pelucglobal-tech/jarvis-mobile/main/agents/REGI_AULA_DIGITAL_SOURCE_ACCESS_REPORT_2026-12-25.md"
});

export const MAX_DOCUMENT_CHARS = 24000;

export function constantTimeEqual(a, b) {
  if (typeof a !== "string" || typeof b !== "string" || a.length !== b.length) return false;
  let diff = 0;
  for (let i = 0; i < a.length; i++) diff |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return diff === 0;
}

export function isValidMcpKey(value) {
  return typeof value === "string" && value.length >= 40 && value.length <= 256;
}

export function hasValidBearer(request, expected) {
  if (!isValidMcpKey(expected)) return false;
  const authorization = request.headers.get("Authorization") || "";
  const supplied = authorization.startsWith("Bearer ") ? authorization.slice(7) : "";
  return constantTimeEqual(supplied, expected);
}

export function getAllowlistedSource(key) {
  return Object.prototype.hasOwnProperty.call(RAW_FILES, key) ? RAW_FILES[key] : null;
}
