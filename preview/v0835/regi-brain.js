// Cerebro local de REGI: reglas deterministas, sin IA, sin red y sin coste.
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.REGI_BRAIN = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  const key = text => String(text || "").normalize("NFD").replace(/\p{M}/gu, "").toLowerCase()
    .replace(/[¿?¡!.,;:]+/g, " ").replace(/\s+/g, " ").trim();
  const SECRET = /contrasena|password|token|\bclave\b|\bpin\b|tarjeta|iban|cuenta bancaria|\bdni\b/;
  // Defense-in-depth: recognize common credential formats even without the words "clave" or "token".
  // These heuristics are not a complete detector of confidential information.
  function isSensitive(text) {
    const raw = String(text || "");
    return SECRET.test(key(raw)) || /-----BEGIN (?:[A-Z]+ )?PRIVATE KEY-----/.test(raw)
      || /\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|AIza[A-Za-z0-9_-]{30,})\b/.test(raw)
      || /\b[A-Fa-f0-9]{64}\b/.test(raw)
      || /\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b/.test(raw)
      || /\b[A-Z]{2}\d{2}(?:[ ]?[A-Z0-9]){11,30}\b/.test(raw);
  }
  const STOP = new Set(["de", "del", "la", "el", "los", "las", "un", "una", "que", "mi", "mis", "y", "en", "sobre"]);
  const title = task => String(task.text || task.title || "Sin título");
  const state = task => task.status || task.estado || "Pendiente";

  function rank(tasks, today) {
    return (Array.isArray(tasks) ? tasks : []).filter(t => t && state(t) !== "Completada").map(task => {
      const reasons = [];
      let score = 0;
      if (task.dueDate && task.dueDate < today) { score += 100; reasons.push("está vencida"); }
      else if (task.dueDate === today) { score += 80; reasons.push("vence hoy"); }
      const priority = key(task.priority || task.prioridad);
      if (priority === "urgente" || priority === "critica") { score += 60; reasons.push("es urgente"); }
      else if (priority === "alta") { score += 40; reasons.push("tiene prioridad alta"); }
      if (state(task) === "En proceso") { score += 20; reasons.push("ya la empezaste"); }
      return { task, score, reasons };
    }).sort((a, b) => b.score - a.score);
  }

  // Returns null when the phrase is not for the brain.
  function think(text, data, today) {
    const raw = String(text || "").trim().replace(/^regi[,:]?\s+/i, "");
    const q = key(raw).replace(/\bdel\b/g, "de el");
    const memory = Array.isArray(data && data.memory) ? data.memory : [];
    const remember = raw.match(/^(?:recuerda|acu[eé]rdate de) que\s+(.+)$/i);
    if (remember) {
      const body = remember[1].trim();
      if (isSensitive(body)) return { reply: "No guardo claves, contraseñas ni datos bancarios o de identidad." };
      return { reply: "Guardado en la memoria: " + body, remember: { title: body.slice(0, 60), body } };
    }
    const ask = q.match(/^que (?:sabes|recuerdas|tienes guardado) (?:de|sobre) (.+)$/);
    if (ask) {
      const words = ask[1].split(" ").filter(w => w.length > 1 && !STOP.has(w));
      const found = memory.map(item => {
        const content = " " + key((item.title || "") + " " + (item.body || "")) + " ";
        return { item, hits: words.filter(w => content.includes(" " + w)).length };
      }).filter(x => x.hits > 0).sort((a, b) => b.hits - a.hits).slice(0, 3);
      if (!found.length) return { reply: "No tengo nada guardado sobre eso." };
      return { reply: "Esto es lo que tengo guardado: " + found.map(x => {
        const date = String(x.item.updatedAt || x.item.createdAt || "").slice(0, 10);
        return (x.item.body || x.item.title) + (date ? " (" + date + ")" : "");
      }).join(" · ") };
    }
    const ranked = rank(data && data.tasks, today);
    if (/^(que hago( ahora)?|que deberia hacer( ahora)?|por donde empiezo)$/.test(q)) {
      if (!ranked.length) return { reply: "No tienes tareas pendientes." };
      const first = ranked[0];
      return { reply: "Empieza por: " + title(first.task) + ". "
        + (first.reasons.length ? "Porque " + first.reasons.join(" y ") + "." : "No hay urgencias, es la primera de tu lista.") };
    }
    if (/^(buenos dias|resumen( del dia)?|ponme al dia)$/.test(q)) {
      const overdue = ranked.filter(x => x.reasons.includes("está vencida")).length;
      const started = ranked.filter(x => state(x.task) === "En proceso").length;
      return { reply: "Tienes " + ranked.length + " pendientes, " + started + " en proceso y " + overdue + " vencidas."
        + (ranked.length ? " Te propongo empezar por: " + title(ranked[0].task) + "." : "") };
    }
    return null;
  }
  return Object.freeze({ think, rank, isSensitive });
});
