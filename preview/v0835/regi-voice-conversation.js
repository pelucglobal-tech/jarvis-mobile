/* REGI mobile voice conversation + owner-approved learning.
   Uses browser speech APIs and the existing authenticated REGI chat workflow.
   No provider is enabled here and no external action is authorized. */
(function () {
  'use strict';
  let activeRecognition = null;
  let lastSpokenPrompt = '';
  const secretLike = value => typeof window.REGI_BRAIN?.isSensitive==='function' && window.REGI_BRAIN.isSensitive(value);
  function clearLearningCandidate(){ lastSpokenPrompt=''; window.regiLastConversationPrompt=''; const button=document.getElementById('regiApproveLearning'); if(button){button.disabled=true;button.textContent='Dato sensible · no se puede guardar';} }

  // Capture both typed and spoken turns before the existing chat handler clears the input.
  // This only prepares a candidate learning record; saving still requires an explicit owner click.
  const originalRunCommand = window.runCommand;
  if (typeof originalRunCommand === 'function' && !window.regiLearningCaptureInstalled) {
    window.regiLearningCaptureInstalled = true;
    window.runCommand = async function (...args) {
      const command = document.getElementById('command');
      const prompt = String(command && command.value || '').trim();
      const approve = document.getElementById('regiApproveLearning');
      const browserCommand=window.REGI_BROWSER_COMMAND?.recognizes(prompt)||window.REGI_RESEARCH_REQUEST?.recognizes(prompt);
      if(browserCommand){clearLearningCandidate();return originalRunCommand.apply(this,args);}
      const blockedPrompt = secretLike(prompt);
      if (blockedPrompt) { clearLearningCandidate(); }
      else if (prompt) {
        lastSpokenPrompt = prompt;
        window.regiLastConversationPrompt = prompt;
        if (approve) {
          approve.disabled = true;
          approve.textContent = 'Esperando la respuesta de REGI…';
        }
      }
      try {
        const result = await originalRunCommand.apply(this, args);
        const answer = String(document.getElementById('reply')?.textContent || '').trim();
        const sensitive = blockedPrompt || secretLike(answer);
        if(sensitive) clearLearningCandidate();
        const incomplete = !answer || /preparando tu respuesta|procesando tu mensaje|consultando Gemini|preparado para recibir|te escucho|no se pudo completar la consulta/i.test(answer);
        if (approve && prompt && !sensitive) {
          approve.disabled = incomplete;
          approve.textContent = incomplete
            ? 'Respuesta pendiente · no se puede guardar todavía'
            : 'Guardar esta conversación como aprendizaje';
        }
        return result;
      } catch (error) {
        if (approve && prompt) {
          approve.disabled = true;
          approve.textContent = 'Respuesta no disponible · no se puede guardar';
        }
        throw error;
      }
    };
  }

  function status(message) {
    if (typeof window.setVoiceStatus === 'function') window.setVoiceStatus(message);
    else {
      const node = document.getElementById('voiceStatus');
      if (node) node.textContent = message;
    }
  }

  window.startVoice = function startVoiceConversation() {
    const stoppedHandsFree = typeof window.regiStopHandsFree === "function" && window.regiStopHandsFree() === true;
    if (!stoppedHandsFree && typeof window.regiCancelSpeech === "function") window.regiCancelSpeech();
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    const command = document.getElementById('command');
    if (!SR || !command) {
      status('Este navegador no ofrece reconocimiento de voz. Puedes escribir tu mensaje.');
      if (typeof window.setReply === 'function') window.setReply('No encuentro reconocimiento de voz en este navegador. Escribe tu mensaje y pulsa Enviar.', false);
      return;
    }
    try {
      if (activeRecognition) {
        const previous = activeRecognition; activeRecognition = null;
        try { previous.abort(); } catch (_) {}
      }
      const current = new SR();
      activeRecognition = current;
      current.lang = 'es-ES';
      current.interimResults = false;
      current.maxAlternatives = 1;
      current.onstart = function () {
        if (activeRecognition !== current) return;
        status('Te escucho. Habla con REGI en español.');
        if (typeof window.setReply === 'function') window.setReply('Te escucho. Cuando termines, podrás revisar el texto antes de enviarlo.', false);
        // SpeechRecognition owns the microphone. Avoid a second getUserMedia
        // stream for the visualizer, which can compete on older Android.
      };
      current.onresult = async function (event) {
        if (activeRecognition !== current) return;
        const transcript = String(event.results && event.results[0] && event.results[0][0] && event.results[0][0].transcript || '').trim();
        if (!transcript) {
          status('No he entendido el mensaje. Pulsa Hablar e inténtalo otra vez.');
          return;
        }
        if (secretLike(transcript)) { command.value=''; clearLearningCandidate(); status('La transcripción parece contener datos sensibles. No se ha enviado ni guardado.'); return; }
        command.value = transcript;
        if(window.REGI_BROWSER_COMMAND?.recognizes(transcript)||window.REGI_RESEARCH_REQUEST?.recognizes(transcript))clearLearningCandidate();
        else lastSpokenPrompt = transcript;
        status('Transcripción lista. Revisa el texto y pulsa «Enviar» para que REGI procese el mensaje.');
        if (typeof window.setReply === 'function') {
          window.setReply('He transcrito tu mensaje. Revísalo y pulsa «Enviar» cuando quieras que REGI responda.', false);
        }
      };
      current.onerror = function (event) {
        if (activeRecognition !== current) return;
        const denied = event && event.error === 'not-allowed';
        status(denied ? 'Permiso de micrófono denegado. Actívalo para este sitio en el navegador.' : 'No se pudo reconocer la voz. Comprueba el micrófono e inténtalo de nuevo.');
      };
      current.onend = function () {
        if (activeRecognition !== current) return;
        if (typeof window.stopRegiMicVisualizer === 'function') window.stopRegiMicVisualizer();
        activeRecognition = null;
      };
      current.start();
    } catch (_) {
      activeRecognition = null;
      status('No se pudo iniciar el micrófono. Comprueba los permisos del navegador.');
    }
  };

  window.stopVoice = function stopVoiceConversation() {
    window.regiCancelBrowserCommand?.();
    const stoppedHandsFree = typeof window.regiStopHandsFree === "function" && window.regiStopHandsFree() === true;
    if (activeRecognition) {
      const previous = activeRecognition; activeRecognition = null;
      try { previous.abort(); } catch (_) {}
    }
    if (typeof window.stopRegiMicVisualizer === 'function') window.stopRegiMicVisualizer();
    if (!stoppedHandsFree) {
      if (typeof window.regiCancelSpeech === "function") window.regiCancelSpeech();
      else if ('speechSynthesis' in window) window.speechSynthesis.cancel();
    }
    status('Escucha detenida. Puedes volver a hablar cuando quieras.');
  };

  async function copyRegiReply(reply, button) {
    const answer = String(reply && reply.innerText || reply && reply.textContent || '').trim();
    if (!answer) {
      status('Todavía no hay una respuesta de REGI para copiar.');
      return;
    }
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(answer);
      } else {
        const field = document.createElement('textarea');
        field.value = answer;
        field.setAttribute('readonly', '');
        field.style.position = 'fixed';
        field.style.opacity = '0';
        field.style.pointerEvents = 'none';
        document.body.appendChild(field);
        field.select();
        const copied = document.execCommand('copy');
        field.remove();
        if (!copied) throw new Error('El navegador no permitió copiar el texto.');
      }
      const previous = button.textContent;
      button.textContent = 'Texto copiado';
      status('Respuesta de REGI copiada. Ya puedes pegarla donde quieras.');
      window.setTimeout(function () {
        if (button.isConnected) button.textContent = previous;
      }, 1800);
    } catch (_) {
      status('No se pudo copiar automáticamente. Mantén pulsada la respuesta y selecciona Copiar.');
    }
  }

  function installConversationTools() {
    const reply = document.getElementById('reply');
    if (!reply || !reply.parentElement) return;

    if (!document.getElementById('regiCopyReply')) {
      const copyButton = document.createElement('button');
      copyButton.id = 'regiCopyReply';
      copyButton.type = 'button';
      copyButton.className = 'secondary';
      copyButton.textContent = 'Copiar respuesta';
      copyButton.setAttribute('aria-label', 'Copiar el texto completo de la respuesta de REGI');
      copyButton.style.marginTop = '9px';
      copyButton.addEventListener('click', function () {
        copyRegiReply(reply, copyButton);
      });
      reply.parentElement.appendChild(copyButton);
    }

    if (!document.getElementById('regiApproveLearning')) {
      const button = document.createElement('button');
      button.id = 'regiApproveLearning';
      button.type = 'button';
      button.className = 'secondary';
      button.textContent = 'Guardar esta conversación como aprendizaje';
      button.style.marginTop = '9px';
      button.addEventListener('click', function () {
        const answer = String(reply.textContent || '').trim();
        const prompt = String(window.regiLastConversationPrompt || lastSpokenPrompt || document.getElementById('command')?.value || '').trim();
        if(secretLike(prompt)||secretLike(answer)){clearLearningCandidate();status('No se guardan credenciales ni datos sensibles como aprendizaje.');return;}
        if (!prompt || !answer || /preparando tu respuesta|procesando tu mensaje|consultando Gemini|preparado para recibir|te escucho|no se pudo completar la consulta/i.test(answer)) {
          status('Primero completa una conversación para poder guardarla.');
          return;
        }
        const item = {
          id: Date.now(),
          title: 'Conversación aprobada: ' + prompt.slice(0, 90),
          body: 'Pregunta del propietario:\n' + prompt + '\n\nRespuesta de REGI:\n' + answer,
          category: 'Aprendizaje supervisado',
          source: 'Conversación aprobada expresamente por el propietario',
          reviewStatus: 'approved',
          reviewRequired: false,
          autoApplied: false,
          tags: ['conversación', 'feedback', 'aprendizaje-supervisado'],
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        };
        const saved = typeof window.regiSaveApprovedLearning === 'function' ? window.regiSaveApprovedLearning(item) : false;
        if (saved) {
          window.regiLastApprovedLearning = item;
          button.textContent = 'Aprendizaje guardado en este dispositivo';
          button.disabled = true;
          const cloudButton = document.getElementById('regiSyncApprovedLearning');
          if (cloudButton) cloudButton.disabled = false;
          if (typeof window.log === 'function') window.log('Aprendizaje supervisado guardado', item.title);
          if (typeof window.renderKnowledge === 'function') window.renderKnowledge();
          status('Conversación guardada localmente. Puedes sincronizar este aprendizaje aprobado con la nube mediante el botón separado.');
        } else {
          status('No se pudo guardar el aprendizaje. Comprueba el almacenamiento del navegador.');
        }
      });
      reply.parentElement.appendChild(button);
    }

    if (!document.getElementById('regiSyncApprovedLearning')) {
      const cloudButton = document.createElement('button');
      cloudButton.id = 'regiSyncApprovedLearning';
      cloudButton.type = 'button';
      cloudButton.className = 'secondary';
      cloudButton.textContent = 'Sincronizar aprendizaje aprobado con la nube';
      cloudButton.disabled = true;
      cloudButton.style.marginTop = '9px';
      cloudButton.addEventListener('click', async function () {
        if (typeof window.regiPushApprovedLearning !== 'function') {
          status('Abre Conexiones y entra en Memoria privada en la nube para iniciar sesión. Actualiza REGI si el botón de sincronización no está disponible.');
          return;
        }
        cloudButton.disabled = true;
        cloudButton.textContent = 'Sincronizando aprendizaje…';
        try {
          const result = await window.regiPushApprovedLearning();
          cloudButton.textContent = 'Aprendizaje aprobado sincronizado';
          status('Aprendizaje aprobado guardado en la nube. Revisión ' + result.revision + '.');
        } catch (error) {
          cloudButton.disabled = false;
          cloudButton.textContent = 'Sincronizar aprendizaje aprobado con la nube';
          if (error && error.status === 409) {
            status('Conflicto de revisión: otro dispositivo ha guardado cambios. No se ha repetido la subida. Actualiza la nube, compara los datos y vuelve a intentarlo.');
          } else {
            status('No se pudo sincronizar: ' + String(error?.message || error).slice(0, 180) + '. Inicia sesión en Memoria privada en la nube e inténtalo de nuevo.');
          }
        }
      });
      reply.parentElement.appendChild(cloudButton);
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', installConversationTools);
  else installConversationTools();
  window.addEventListener('load', installConversationTools);
})();
