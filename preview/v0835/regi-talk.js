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
    if (globalThis.REGI_RESEARCH_REQUEST?.recognizes(text)) return "research";
    if (globalThis.REGI_BROWSER_COMMAND?.recognizes(text)) return "browser";
    if (sensitive.test(q) || (typeof globalThis.REGI_BRAIN?.isSensitive === "function" && globalThis.REGI_BRAIN.isSensitive(text)) || /^(borra|borrar|elimina|eliminar|autoriza|aprueba|activa|publica|envia|restaura|sincroniza|compra|paga)/.test(q)) return "screen_only";
    if (/^(crea|crear|creame|anade|agrega|apunta|nueva|completa|completar|termina|terminar|marca|recuerda|acuerdate)\b/.test(q)) return "confirm";
    if (/^(que (?:sabes|recuerdas|tienes guardado) (?:de|sobre) .+|que hago(?: ahora)?|que deberia hacer(?: ahora)?|por donde empiezo|buenos dias|resumen(?: del dia)?|ponme al dia|que (?:tengo|tareas tengo) pendientes?|que tareas (?:hay )?pendientes|mis tareas pendientes|tareas pendientes|estado|ayuda|comandos|abre (?:memoria|decisiones|laboratorio de ideas|ideas|tareas|departamentos|agentes|centro de agentes|informes)|(?:consulta conocimiento|busca conocimiento|consulta memoria) .+)$/.test(q)) return "run";
    return "remote";
  }
  // Every turn is scoped to one conversation generation. Adapters get a
  // current-session check so asynchronous replies cannot rearm a stopped mic.
  function createConversation({ listen, say, run, onPhase = () => {}, onCommand = () => {} }) {
    let active = false, waiting = null, turn = 0, phase = "idle";
    const setPhase = value => { phase = value; onPhase(value); };
    async function handle(text, current) {
      onCommand();
      const kind = classify(text);
      if (kind === "stop") { waiting = null; return "stop"; }
      const speak = message => { setPhase("speaking"); return say(message, current); };
      const execute = (command, commandKind) => {
        setPhase("processing"); return run(command, commandKind, current);
      };
      if (waiting !== null) {
        const command = waiting;
        waiting = null;
        if (/^(si|confirmo)$/.test(key(text))) return execute(command.text, command.kind);
        return speak("De acuerdo, no he cambiado nada.");
      }
      if (kind === "ignore") return speak("No hay ninguna orden pendiente de confirmar.");
      if (kind === "screen_only") return speak("Eso prefiero que lo hagas en la pantalla. No he cambiado nada.");
      if (kind === "confirm" || kind === "remote") {
        waiting = {text, kind};
        return speak(kind === "remote" ? "¿Autorizas consultar el motor de IA configurado? Di sí o no." : "Has dicho: " + text + ". ¿Lo confirmo? Di sí o no.");
      }
      return execute(text, kind);
    }
    async function start(greeting) {
      if (active) return;
      const mine = ++turn, current = () => active && mine === turn;
      active = true; waiting = null;
      try {
        setPhase("speaking");
        await say(greeting, current);
        let silent = 0;
        while (current()) {
          setPhase("listening");
          const text = await listen(current);
          if (!current()) break;
          if (!text) {
            if (waiting !== null) { waiting = null; setPhase("speaking"); await say("No he recibido confirmación. He cancelado la orden.", current); }
            if (++silent >= 3) break;
            continue;
          }
          silent = 0;
          const result = await handle(text, current);
          if (!current()) break;
          if (result === "stop") { setPhase("speaking"); await say("Hasta luego.", current); break; }
        }
      } finally {
        if (mine === turn) { active = false; waiting = null; setPhase("idle"); }
      }
    }
    return {
      start,
      stop() { active = false; waiting = null; turn++; setPhase("idle"); },
      interrupt() { if (phase === "speaking") waiting = null; },
      isActive: () => active, getPhase: () => phase,
    };
  }

  // One recognition instance per turn. Finish only on end; timeout aborts and
  // stops the session if the browser fails to release the microphone.
  function recognitionTurn(SR, { onFatal = () => {}, onReady = () => {} } = {}) {
    let instance = null, resolve, timer, settled = false, heard = "";
    const promise = new Promise(done => { resolve = done; });
    const finish = text => {
      if (settled) return;
      settled = true; clearTimeout(timer);
      if (instance) instance.onstart = instance.onresult = instance.onerror = instance.onend = null;
      resolve(text);
    };
    const abort = () => { if (instance) try { instance.abort(); } catch (_) {} finish(""); };
    try {
      instance = new SR();
      instance.lang = "es-ES";
      instance.continuous = false;
      instance.interimResults = false;
      instance.maxAlternatives = 1;
      instance.onstart = onReady;
      instance.onresult = event => {
        if (settled) return;
        const final = Array.from(event.results || []).filter(result => result.isFinal !== false);
        heard = final.map(result => String(result[0]?.transcript || "").trim()).filter(Boolean).join(" ");
        if (heard) try { instance.stop(); } catch (_) {}
      };
      instance.onerror = event => {
        if (settled) return;
        if (event.error === "no-speech") { heard = ""; return; }
        onFatal(event.error || "recognition-error"); abort();
      };
      instance.onend = () => finish(heard);
      timer = setTimeout(() => { if (!settled) { onFatal("recognition-timeout"); abort(); } }, 18000);
      instance.start();
    } catch (_) { onFatal("recognition-start-failed"); abort(); }
    return { promise, abort };
  }

  function install(root) {
    const doc = root.document;
    if (doc.getElementById("regiHandsFreeControl")) return;
    const SR = root.SpeechRecognition || root.webkitSpeechRecognition;
    const controls = doc.createElement("div");
    controls.id = "regiHandsFreeControl";
    controls.style.cssText = "position:fixed;right:12px;bottom:calc(84px + env(safe-area-inset-bottom,0px));z-index:50;display:flex;flex-direction:column;align-items:flex-end;gap:6px;max-width:calc(100vw - 24px)";
    const button = doc.createElement("button"), interrupt = doc.createElement("button");
    button.type = interrupt.type = "button";
    button.style.cssText = interrupt.style.cssText = "border-radius:999px;padding:12px 16px;border:0;background:#2b6cff;color:#fff;font-weight:700;box-shadow:0 6px 24px rgba(0,0,0,.4)";
    interrupt.textContent = "Interrumpir y escuchar";
    interrupt.hidden = true;
    const indicator = doc.createElement("span");
    indicator.style.cssText = "font-size:12px;color:#dcecff;background:#102040;padding:5px 9px;border-radius:12px;max-width:260px;text-align:right";
    indicator.setAttribute("role", "status"); indicator.setAttribute("aria-live", "polite");
    controls.append(indicator, interrupt, button);
    doc.body.appendChild(controls);
    let listener = null, interruptSpeech = null, processing = false, speaking = false;
    let message = "";
    const paint = () => {
      const active = conversation.isActive(), phase = conversation.getPhase();
      button.textContent = active ? "⏹️ Terminar conversación" : "🎙️ Hablar con REGI";
      interrupt.hidden = !active || !speaking;
      interrupt.style.display = interrupt.hidden ? "none" : "inline-block";
      indicator.textContent = message || (active ? (speaking ? "REGI está hablando" : phase === "listening" ? "Escuchando…" : "Preparando respuesta…") : "Conversación detenida");
      indicator.hidden = !active && !message;
      indicator.style.display = indicator.hidden ? "none" : "inline-block";
    };
    const status = text => { message = text; paint(); };
    const speak = (text, current) => new Promise(resolve => {
      if (!current()) { resolve(); return; }
      if (!root.speakText || !root.speechSynthesis) { resolve(); return; }
      speaking = true; message = ""; paint();
      let done = false;
      const settle = () => {
        if (done) return; done = true; clearTimeout(timer);
        if (interruptSpeech === cancel) interruptSpeech = null;
        speaking = false; paint(); resolve();
      };
      const cancel = () => {
        if (typeof root.regiCancelSpeech === "function") root.regiCancelSpeech();
        else try { root.speechSynthesis.cancel(); } catch (_) {}
        settle();
      };
      const timer = setTimeout(() => {
        cancel();
        if (current()) status("La voz tardó demasiado. Puedes seguir por texto.");
      }, 45000);
      interruptSpeech = cancel;
      if (root.speakText(text, settle) === false) settle();
    });
    const conversation = createConversation({
      onCommand: () => root.regiCancelBrowserCommand?.(),
      onPhase: phase => { if(phase==="idle")root.regiCancelBrowserCommand?.(); message = ""; paint(); },
      listen: async current => {
        if (!current()) return "";
        message = ""; paint();
        const turn = recognitionTurn(SR, {
          onReady: () => { if (current()) status("Te escucho. Habla ahora."); },
          onFatal: reason => {
            if (!current()) return;
            conversation.stop();
            status(reason === "not-allowed" || reason === "service-not-allowed"
              ? "Micrófono no autorizado. Revisa los permisos."
              : "El reconocimiento se detuvo. Puedes volver a iniciar o escribir.");
          }
        });
        listener = turn;
        const transcript = await turn.promise;
        if (listener === turn) listener = null;
        return current() ? transcript : "";
      },
      say: (text, current) => { if (!current()) return; root.setReply(text, false); return speak(text, current); },
      run: async (text, kind, current) => {
        if (!current()) return;
        processing = true; message = ""; paint();
        try {
          doc.getElementById("command").value = text;
          // Voice is controlled here, not by an async chat result that may
          // finish after the owner has stopped the conversation.
          await root.runCommand({localOnly: kind !== "remote", silentVoice:true});
          if (current()) {
            const answer = String(doc.getElementById("reply")?.textContent || "").trim();
            if (answer) await speak(answer, current);
          }
        } finally { processing = false; paint(); }
      }
    });
    root.regiStopHandsFree = () => {
      root.regiCancelBrowserCommand?.();
      if (!conversation.isActive() && !listener && !interruptSpeech) return false;
      conversation.stop();
      if (listener) { listener.abort(); listener = null; }
      if (interruptSpeech) interruptSpeech();
      else if (typeof root.regiCancelSpeech === "function") root.regiCancelSpeech();
      else if (root.speechSynthesis) try { root.speechSynthesis.cancel(); } catch (_) {}
      paint();
      return true;
    };
    interrupt.addEventListener("click", () => {
      if (!conversation.isActive() || !speaking) return;
      conversation.interrupt();
      if (interruptSpeech) interruptSpeech();
    });
    doc.addEventListener("visibilitychange", () => { if (doc.hidden) root.regiStopHandsFree(); });
    root.addEventListener("pagehide", root.regiStopHandsFree);
    button.addEventListener("click", () => {
      if (!SR) { root.setReply("Este navegador no permite reconocimiento de voz. Puedes escribir.", false); return; }
      if (conversation.isActive()) { root.regiStopHandsFree(); return; }
      if (processing) { status("La respuesta anterior sigue procesándose. Espera o usa el texto."); return; }
      if (typeof root.stopVoice === "function") root.stopVoice();
      conversation.start("Hola, soy REGI. Te escucho.").catch(() => {
        root.regiStopHandsFree();
        root.setReply("No se pudo completar la conversación. Puedes usar el chat escrito.", false);
      }).finally(paint);
      paint();
    });
    paint();
  }
  return Object.freeze({ classify, createConversation, recognitionTurn, install });
});
