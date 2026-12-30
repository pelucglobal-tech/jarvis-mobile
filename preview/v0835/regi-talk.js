// Modo conversación: escucha, responde hablando y vuelve a escuchar mientras REGI está abierta.
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.REGI_TALK = api;
  if (root && root.document) api.install(root);
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  const key = text => String(text || "").normalize("NFD").replace(/\p{M}/gu, "").toLowerCase()
    .replace(/[¿?¡!.,;:]+/g, " ").replace(/\s+/g, " ").trim().replace(/^regi /, "");
  const sensitive = /\b(?:contrasena|password|token|clave|pin|iban|dni)\b|tarjeta bancaria|cuenta bancaria/;
  function classify(text) {
    const q = key(text);
    if (/^(adios|para|basta|silencio|hasta luego)$/.test(q)) return "stop";
    if (/^(si|no|confirmo|vale|adelante|hazlo|cancela)$/.test(q)) return "ignore";
    if (sensitive.test(q) || (typeof globalThis.REGI_BRAIN?.isSensitive === "function" && globalThis.REGI_BRAIN.isSensitive(text)) || /^(borra|borrar|elimina|eliminar|autoriza|aprueba|activa|publica|envia|restaura|sincroniza|compra|paga)/.test(q)) return "screen_only";
    if (/^(crea|crear|creame|anade|agrega|apunta|nueva|completa|completar|termina|terminar|marca|recuerda|acuerdate)\b/.test(q)) return "confirm";
    if (/^(que (?:sabes|recuerdas|tienes guardado) (?:de|sobre) .+|que hago(?: ahora)?|que deberia hacer(?: ahora)?|por donde empiezo|buenos dias|resumen(?: del dia)?|ponme al dia|que (?:tengo|tareas tengo) pendientes?|que tareas (?:hay )?pendientes|mis tareas pendientes|tareas pendientes|estado|ayuda|comandos|abre (?:memoria|decisiones|laboratorio de ideas|ideas|tareas|departamentos|agentes|centro de agentes|informes)|(?:consulta conocimiento|busca conocimiento|consulta memoria) .+)$/.test(q)) return "run";
    return "remote";
  }
  // listen(): Promise<string>; say(text): Promise; run(text): Promise (runs and speaks).
  function createConversation({ listen, say, run }) {
    let active = false, waiting = null, turn = 0;
    async function handle(text) {
      const kind = classify(text);
      if (kind === "stop") { waiting = null; active = false; return say("Hasta luego."); }
      if (waiting !== null) {
        const command = waiting;
        waiting = null;
        if (/^(si|confirmo)$/.test(key(text))) return run(command.text, command.kind);
        return say("De acuerdo, no he cambiado nada.");
      }
      if (kind === "ignore") return say("No hay ninguna orden pendiente de confirmar.");
      if (kind === "screen_only") return say("Eso prefiero que lo hagas en la pantalla. No he cambiado nada.");
      if (kind === "confirm" || kind === "remote") {
        waiting = {text, kind};
        return say(kind === "remote" ? "Esta consulta puede enviarse al motor de IA configurado. ¿La autorizas? Di sí o no." : "Has dicho: " + text + ". ¿Lo confirmo? Di sí o no.");
      }
      return run(text, kind);
    }
    async function start(greeting) {
      const mine = ++turn;
      active = true; waiting = null;
      await say(greeting);
      let silent = 0;
      while (active && mine === turn) {
        const text = await listen();
        if (!active || mine !== turn) break;
        if (!text) { if (waiting !== null) { waiting = null; await say("No he recibido confirmación. He cancelado la orden."); } if (++silent >= 3) break; continue; }
        silent = 0;
        await handle(text);
      }
      if (mine === turn) active = false;
    }
    return { start, stop() { active = false; waiting = null; turn++; }, isActive: () => active };
  }

  function install(root) {
    const doc = root.document;
    const SR = root.SpeechRecognition || root.webkitSpeechRecognition;
    const button = doc.createElement("button");
    button.type = "button";
    button.textContent = "🎙️ Hablar con REGI";
    button.style.cssText = "position:fixed;right:12px;bottom:calc(84px + env(safe-area-inset-bottom,0px));z-index:50;border-radius:999px;padding:14px 18px;border:0;background:#2b6cff;color:#fff;font-weight:700;box-shadow:0 6px 24px rgba(0,0,0,.4)";
    doc.body.appendChild(button);
    let recognition = null;
    const quiet = () => new Promise(done => {
      const started = Date.now();
      (function check() {
        const busy = root.speechSynthesis && (root.speechSynthesis.speaking || root.speechSynthesis.pending);
        if (busy && Date.now() - started < 60000) setTimeout(check, 250); else setTimeout(done, 350);
      })();
    });
    const conversation = createConversation({
      listen: () => new Promise(done => {
        let heard = "";
        recognition = new SR();
        recognition.lang = "es-ES";
        recognition.onresult = e => { heard = String(e.results[0][0].transcript || "").trim(); };
        recognition.onerror = e => { if (e.error === "not-allowed") conversation.stop(); };
        recognition.onend = () => { if (!conversation.isActive()) paint(); done(heard); };
        try { recognition.start(); } catch { conversation.stop(); paint(); done(""); }
      }),
      say: text => { root.setReply(text, false); if (root.speakText) root.speakText(text); return quiet(); },
      run: async (text, kind) => {
        doc.getElementById("command").value = text;
        await root.runCommand({localOnly: kind !== "remote"});
        if (!doc.getElementById("voiceOutput")?.checked && root.speakLastReply) root.speakLastReply();
        await quiet();
      }
    });
    const paint = () => { button.textContent = conversation.isActive() ? "⏹️ Terminar conversación" : "🎙️ Hablar con REGI"; };
    root.regiStopHandsFree = () => {
      if (!conversation.isActive()) return;
      conversation.stop();
      if (recognition) { try { recognition.abort(); } catch {} recognition = null; }
      if (root.speechSynthesis) root.speechSynthesis.cancel();
      paint();
    };
    doc.addEventListener("visibilitychange", () => { if (doc.hidden) root.regiStopHandsFree(); });
    root.addEventListener("pagehide", root.regiStopHandsFree);
    button.addEventListener("click", () => {
      if (!SR) { root.setReply("Este navegador no permite reconocimiento de voz. Prueba con Chrome.", false); return; }
      if (conversation.isActive()) { root.regiStopHandsFree(); return; }
      if (typeof root.stopVoice === "function") root.stopVoice();
      const summary = root.askRegiBrain ? root.askRegiBrain("ponme al día") : null;
      conversation.start("Hola, soy REGI. " + (summary || "") + " Te escucho.").catch(() => { root.regiStopHandsFree(); root.setReply("No se pudo completar la conversación. Puedes usar el chat escrito.", false); }).finally(paint);
      paint();
    });
  }
  return Object.freeze({ classify, createConversation, install });
});
