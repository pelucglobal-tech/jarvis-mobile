/**
 * REGI API — Cloudflare Worker bootstrap
 * Version: 0.1.0
 *
 * Safe starter only: health/status endpoints.
 * Google Drive/Sheets OAuth and owner-authenticated routes are NOT enabled yet.
 */

const VERSION = "0.1.0";
const ALLOWED_ORIGINS = new Set([
  "https://pelucglobal-tech.github.io",
]);

function corsHeaders(origin) {
  const headers = {
    "Vary": "Origin",
    "Access-Control-Allow-Methods": "GET, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type, Authorization",
    "Access-Control-Max-Age": "86400",
  };
  if (origin && ALLOWED_ORIGINS.has(origin)) {
    headers["Access-Control-Allow-Origin"] = origin;
  }
  return headers;
}

function json(data, status = 200, origin = "") {
  return new Response(JSON.stringify(data), {
    status,
    headers: {
      "Content-Type": "application/json; charset=utf-8",
      "Cache-Control": "no-store",
      "X-Content-Type-Options": "nosniff",
      "Referrer-Policy": "no-referrer",
      ...corsHeaders(origin),
    },
  });
}

export default {
  async fetch(request) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin") || "";

    if (request.method === "OPTIONS") {
      return new Response(null, {
        status: 204,
        headers: corsHeaders(origin),
      });
    }

    if (request.method !== "GET") {
      return json({ ok: false, error: "method_not_allowed" }, 405, origin);
    }

    if (url.pathname === "/" || url.pathname === "/api/health") {
      return json({
        ok: true,
        service: "REGI API",
        version: VERSION,
        status: "bootstrap",
        message: "Servidor activo. Integraciones aún no conectadas.",
      }, 200, origin);
    }

    if (url.pathname === "/api/google/status") {
      return json({
        ok: true,
        provider: "google",
        connected: false,
        capabilities: {
          drive: false,
          sheets: false,
        },
        message: "Google OAuth todavía no está configurado.",
      }, 200, origin);
    }

    return json({ ok: false, error: "not_found" }, 404, origin);
  },
};
