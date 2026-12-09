/**
 * REGI API — secure multi-provider AI gateway
 * Version: 0.2.0
 *
 * Provider credentials and owner token are Cloudflare Worker secrets.
 * No keys are exposed to the browser. No autonomous external actions.
 */

const VERSION = "0.2.0";
const ALLOWED_ORIGINS = new Set([
  "https://pelucglobal-tech.github.io",
]);

const SYSTEM_RULES = [
  "Eres un motor especializado que trabaja para REGI, coordinador de PELUC GLOBAL GROUP.",
  "El propietario conserva siempre la decisión final.",
  "No realices compras, gastos, publicaciones, contactos externos, contrataciones ni compromisos.",
  "Prepara análisis y propuestas; no afirmes haber ejecutado acciones externas.",
  "Separa hechos, supuestos y recomendaciones. Responde en español salvo que te pidan otro idioma."
].join(" ");

function corsHeaders(origin) {
  const headers = {
    "Vary": "Origin",
    "Access-Control-Allow-Methods": "GET, POST, OPTIONS",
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

function configured(env, name) {
  return typeof env[name] === "string" && env[name].length > 0;
}

function authorized(request, env) {
  const expected = env.REGI_OWNER_TOKEN;
  if (!expected || expected.length < 32) return false;
  const header = request.headers.get("Authorization") || "";
  const supplied = header.startsWith("Bearer ") ? header.slice(7) : "";
  if (supplied.length !== expected.length) return false;
  let diff = 0;
  for (let i = 0; i < expected.length; i++) {
    diff |= supplied.charCodeAt(i) ^ expected.charCodeAt(i);
  }
  return diff === 0;
}

async function readProviderError(response) {
  try {
    const data = await response.json();
    return data?.error?.message || data?.message || "El proveedor rechazó la solicitud.";
  } catch {
    return "El proveedor devolvió una respuesta no válida.";
  }
}

async function askOpenAI(env, message) {
  const response = await fetch("https://api.openai.com/v1/responses", {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${env.OPENAI_API_KEY}`,
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      model: env.OPENAI_MODEL || "gpt-6.2-astra",
      instructions: SYSTEM_RULES,
      input: message,
      max_output_tokens: 1200,
    }),
    signal: AbortSignal.timeout(45000),
  });
  if (!response.ok) throw new Error(await readProviderError(response));
  const data = await response.json();
  const output = (data.output || [])
    .filter(item => item.type === "message")
    .flatMap(item => item.content || [])
    .filter(item => item.type === "output_text")
    .map(item => item.text || "")
    .join("\n");
  if (!output) throw new Error("OpenAI no devolvió texto.");
  return { provider: "openai", model: data.model || env.OPENAI_MODEL || "gpt-6.2-astra", text: output };
}

async function askGeminiOnly(env, message) {
  // Try the general Flash model first; fall back to Flash-Lite only on capacity errors.
  const primaryModel = env.GEMINI_MODEL || "gemini-3.7-flash";
  const models = [...new Set([primaryModel, "gemini-3.5-flash-lite"])];
  let lastError = null;

  for (const model of models) {
    let response;
    try {
      response = await fetch("https://generativelanguage.googleapis.com/v1beta/interactions", {
        method: "POST",
        headers: {
          "x-goog-api-key": env.GEMINI_API_KEY,
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          model,
          input: SYSTEM_RULES + "\n\nSolicitud del propietario: " + message,
          generation_config: { thinking_level: "low", max_output_tokens: 800 },
          store: false,
        }),
        // Keep each attempt short enough to allow the fallback before the browser gives up.
        signal: AbortSignal.timeout(18000),
      });
    } catch (error) {
      lastError = error;
      const timedOut = error?.name === "TimeoutError" || /timeout|aborted/i.test(String(error?.message || ""));
      if (timedOut && model !== models[models.length - 1]) continue;
      throw lastError;
    }

    if (!response.ok) {
      const detail = await readProviderError(response);
      lastError = new Error(detail);
      lastError.status = response.status;
      const retryable = [408, 429, 500, 502, 503, 504].includes(response.status)
        || /high demand|overloaded|capacity|temporarily unavailable|resource exhausted|timeout/i.test(detail);
      if (retryable && model !== models[models.length - 1]) continue;
      throw lastError;
    }

    const data = await response.json();
    const output = data.output_text || (data.steps || [])
      .filter(step => step.type === "model_output")
      .flatMap(step => step.content || [])
      .filter(part => part.type === "text")
      .map(part => part.text || "")
      .join("\n");
    if (!output) throw new Error("Gemini no devolvió texto.");
    return { provider: "gemini", model: data.model || model, text: output };
  }

  throw lastError || new Error("Gemini no está disponible temporalmente.");
}


async function askOpenRouter(env, message) {
  const response = await fetch("https://openrouter.ai/api/v1/chat/completions", {
    method: "POST",
    headers: {
      "Authorization": `Bearer ${env.OPENROUTER_API_KEY}`,
      "Content-Type": "application/json",
      "HTTP-Referer": "https://pelucglobal-tech.github.io",
      "X-Title": "REGI - PELUC GLOBAL GROUP",
    },
    body: JSON.stringify({
      model: env.OPENROUTER_MODEL || "openrouter/free",
      messages: [
        { role: "system", content: SYSTEM_RULES },
        { role: "user", content: message },
      ],
      max_tokens: 1200,
    }),
    signal: AbortSignal.timeout(20000),
  });
  if (!response.ok) throw new Error(await readProviderError(response));
  const data = await response.json();
  const content = data?.choices?.[0]?.message?.content;
  const output = typeof content === "string"
    ? content
    : Array.isArray(content)
      ? content.filter(part => part.type === "text").map(part => part.text || "").join("\\n")
      : "";
  if (!output) throw new Error("OpenRouter no devolvió texto.");
  return {
    provider: "openrouter",
    model: data.model || env.OPENROUTER_MODEL || "openrouter/free",
    text: output,
  };
}

async function askGemini(env, message) {
  try {
    return await askGeminiOnly(env, message);
  } catch (error) {
    const retryable = [408, 429, 500, 502, 503, 504].includes(error?.status)
      || error?.name === "TimeoutError"
      || /high demand|overloaded|capacity|temporarily unavailable|resource exhausted|timeout|aborted|rate.?limit/i.test(String(error?.message || ""));
    if (!retryable || !configured(env, "OPENROUTER_API_KEY")) throw error;
    try {
      return await askOpenRouter(env, message);
    } catch (fallbackError) {
      throw new Error("Gemini no está disponible y OpenRouter tampoco pudo responder: " + String(fallbackError?.message || "error alternativo").slice(0, 180));
    }
  }
}

async function askClaude(env, message) {
  const response = await fetch("https://api.anthropic.com/v1/messages", {
    method: "POST",
    headers: {
      "x-api-key": env.ANTHROPIC_API_KEY,
      "anthropic-version": "2023-06-01",
      "Content-Type": "application/json",
    },
    body: JSON.stringify({
      model: env.ANTHROPIC_MODEL || "claude-sonnet-5-5",
      system: SYSTEM_RULES,
      max_tokens: 1200,
      messages: [{ role: "user", content: message }],
    }),
    signal: AbortSignal.timeout(45000),
  });
  if (!response.ok) throw new Error(await readProviderError(response));
  const data = await response.json();
  const output = (data.content || [])
    .filter(item => item.type === "text")
    .map(item => item.text || "")
    .join("\n");
  if (!output) throw new Error("Claude no devolvió texto.");
  return { provider: "claude", model: data.model || env.ANTHROPIC_MODEL || "claude-sonnet-5-5", text: output };
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const origin = request.headers.get("Origin") || "";

    if (origin && !ALLOWED_ORIGINS.has(origin)) {
      return json({ ok: false, error: "origin_not_allowed" }, 403, "");
    }

    if (request.method === "OPTIONS") {
      return new Response(null, { status: 204, headers: corsHeaders(origin) });
    }

    if (url.pathname === "/" || url.pathname === "/api/health") {
      if (request.method !== "GET") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
      return json({
        ok: true,
        service: "REGI API",
        version: VERSION,
        status: "multi_ai_gateway_ready",
        message: "Pasarela preparada; activa los proveedores añadiendo secretos.",
      }, 200, origin);
    }

    if (url.pathname === "/api/ai/status") {
      if (request.method !== "GET") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
      return json({
        ok: true,
        ownerAuthenticationConfigured: configured(env, "REGI_OWNER_TOKEN"),
        providers: {
          openai: configured(env, "OPENAI_API_KEY"),
          gemini: configured(env, "GEMINI_API_KEY"),
          claude: configured(env, "ANTHROPIC_API_KEY"),
          openrouter: configured(env, "OPENROUTER_API_KEY"),
          scholarai: configured(env, "SCHOLARAI_API_KEY"),
        },
        note: "El estado indica si hay una clave configurada, no prueba que sea válida.",
      }, 200, origin);
    }

    if (url.pathname === "/api/ai/chat") {
      if (request.method !== "POST") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
      if (!authorized(request, env)) {
        return json({ ok: false, error: "owner_authentication_required" }, 401, origin);
      }
      let body;
      try { body = await request.json(); } catch {
        return json({ ok: false, error: "invalid_json" }, 400, origin);
      }
      const provider = body?.provider;
      const message = typeof body?.message === "string" ? body.message.trim() : "";
      if (!["openai", "gemini", "claude"].includes(provider)) {
        return json({ ok: false, error: "invalid_provider", allowed: ["openai", "gemini", "claude"] }, 400, origin);
      }
      if (!message || message.length > 8000) {
        return json({ ok: false, error: "message_must_be_between_1_and_8000_characters" }, 400, origin);
      }
      const keyName = { openai: "OPENAI_API_KEY", gemini: "GEMINI_API_KEY", claude: "ANTHROPIC_API_KEY" }[provider];
      if (!configured(env, keyName)) {
        return json({ ok: false, error: "provider_not_configured", provider }, 409, origin);
      }
      try {
        const result = provider === "openai"
          ? await askOpenAI(env, message)
          : provider === "gemini"
            ? await askGemini(env, message)
            : await askClaude(env, message);
        return json({ ok: true, result }, 200, origin);
      } catch (error) {
        return json({
          ok: false,
          error: "provider_request_failed",
          provider,
          message: String(error?.message || "Error del proveedor").slice(0, 300),
        }, 502, origin);
      }
    }

    if (url.pathname === "/api/research/scholar") {
      if (request.method !== "POST") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
      if (!authorized(request, env)) {
        return json({ ok: false, error: "owner_authentication_required" }, 401, origin);
      }
      if (!configured(env, "SCHOLARAI_API_KEY")) {
        return json({ ok: false, error: "provider_not_configured", provider: "scholarai" }, 409, origin);
      }
      let body;
      try { body = await request.json(); } catch {
        return json({ ok: false, error: "invalid_json" }, 400, origin);
      }
      const query = typeof body?.query === "string" ? body.query.trim() : "";
      const keywords = typeof body?.keywords === "string" ? body.keywords.trim() : "";
      const sort = ["relevance", "cited_by_count", "publication_date"].includes(body?.sort) ? body.sort : "relevance";
      const offset = Number.isInteger(body?.offset) && body.offset >= 0 && body.offset <= 100 ? body.offset : 0;
      const startYear = Number.isInteger(body?.start_year) && body.start_year >= 1900 && body.start_year <= 2100 ? body.start_year : null;
      const endYear = Number.isInteger(body?.end_year) && body.end_year >= 1900 && body.end_year <= 2100 ? body.end_year : null;
      if (!query || query.length > 1200 || !keywords || keywords.length > 300) {
        return json({ ok: false, error: "query_and_english_keywords_required" }, 400, origin);
      }
      if (startYear && endYear && startYear > endYear) {
        return json({ ok: false, error: "invalid_year_range" }, 400, origin);
      }
      const params = new URLSearchParams({
        query,
        keywords,
        sort,
        offset: String(offset),
        peer_reviewed_only: "true",
        generative_mode: "true",
      });
      if (startYear) params.set("start_year", String(startYear));
      if (endYear) params.set("end_year", String(endYear));
      try {
        const response = await fetch("https://api.scholarai.io/api/abstracts?" + params.toString(), {
          method: "GET",
          headers: { "x-scholarai-api-key": env.SCHOLARAI_API_KEY },
          signal: AbortSignal.timeout(45000),
        });
        if (!response.ok) {
          const detail = await readProviderError(response);
          return json({ ok: false, error: "scholarai_request_failed", status: response.status, message: detail.slice(0, 240) }, 502, origin);
        }
        const data = await response.json();
        return json({ ok: true, provider: "scholarai", result: data }, 200, origin);
      } catch (error) {
        return json({ ok: false, error: "scholarai_unavailable", message: String(error?.message || "Error de conexión").slice(0, 200) }, 502, origin);
      }
    }

    if (url.pathname === "/api/google/status") {
      if (request.method !== "GET") return json({ ok: false, error: "method_not_allowed" }, 405, origin);
      return json({
        ok: true,
        provider: "google",
        connected: false,
        capabilities: { drive: false, sheets: false },
        message: "Google Drive y Sheets OAuth todavía no están configurados.",
      }, 200, origin);
    }

    return json({ ok: false, error: "not_found" }, 404, origin);
  },
};
