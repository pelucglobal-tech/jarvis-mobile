/* REGI mobile voice conversation + owner-approved learning.
   Uses browser speech APIs and the existing authenticated REGI chat workflow.
   No provider is enabled here and no external action is authorized. */
(function () {
  'use strict';
  let activeRecognition = null;
  let lastSpokenPrompt = '';

  // Capture both typed and spoken turns before the existing chat handler clears the input.
  // This only prepares a candidate learning record; saving still requires an explicit owner click.
  const originalRunCommand = window.runCommand;
  if (typeof originalRunCommand === 'function' && !window.regiLearningCaptureInstalled) {
    window.regiLearningCaptureInstalled = true;
    window.runCommand = async function (...args) {
      const command = document.getElementById('command');
      const prompt = String(command && command.value || '').trim();
      if (prompt) {
        lastSpokenPrompt = prompt;
        window.regiLastConversationPrompt = prompt;
        const approve = document.getElementById('regiApproveLearning');
        if (approve) {
          approve.disabled = false;
          approve.textContent = 'Guardar esta conversación como aprendizaje';
        }
      }
      return originalRunCommand.apply(this, args);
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
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    const command = document.getElementById('command');
    if (!SR || !command) {
      status('Este navegador no ofrece reconocimiento de voz. Puedes escribir tu mensaje.');
      if (typeof window.setReply === 'function') window.setReply('No encuentro reconocimiento de voz en este navegador. Escribe tu mensaje y pulsa Enviar.', false);
      return;
    }
    try {
      if (activeRecognition) {
        try { activeRecognition.abort(); } catch (_) {}
      }
      activeRecognition = new SR();
      activeRecognition.lang = 'es-ES';
      activeRecognition.interimResults = false;
      activeRecognition.maxAlternatives = 1;
      activeRecognition.onstart = function () {
        status('Te escucho. Habla con REGI en español.');
        if (typeof window.setReply === 'function') window.setReply('Te escucho. Cuando termines, enviaré tu mensaje a REGI.', false);
        if (typeof window.startRegiMicVisualizer === 'function') window.startRegiMicVisualizer();
      };
      activeRecognition.onresult = async function (event) {
        const transcript = String(event.results && event.results[0] && event.results[0][0] && event.results[0][0].transcript || '').trim();
        if (!transcript) {
          status('No he entendido el mensaje. Pulsa Hablar e inténtalo otra vez.');
          return;
        }
        command.value = transcript;
        lastSpokenPrompt = transcript;
        status('Mensaje reconocido. REGI está preparando la respuesta…');
        if (typeof window.runCommand === 'function') {
          try { await window.runCommand(); }
          catch (_) { status('No se pudo completar la consulta. Puedes volver a intentarlo o escribir.'); }
        } else {
          status('No se encuentra el motor de conversación. Puedes escribir y pulsar Enviar.');
        }
      };
      activeRecognition.onerror = function (event) {
        const denied = event && event.error === 'not-allowed';
        status(denied ? 'Permiso de micrófono denegado. Actívalo para este sitio en el navegador.' : 'No se pudo reconocer la voz. Comprueba el micrófono e inténtalo de nuevo.');
      };
      activeRecognition.onend = function () {
        if (typeof window.stopRegiMicVisualizer === 'function') window.stopRegiMicVisualizer();
        activeRecognition = null;
      };
      activeRecognition.start();
    } catch (_) {
      status('No se pudo iniciar el micrófono. Comprueba los permisos del navegador.');
    }
  };

  window.stopVoice = function stopVoiceConversation() {
    if (activeRecognition) {
      try { activeRecognition.stop(); } catch (_) {}
      activeRecognition = null;
    }
    if (typeof window.stopRegiMicVisualizer === 'function') window.stopRegiMicVisualizer();
    status('Escucha detenida. Puedes volver a hablar cuando quieras.');
    if ('speechSynthesis' in window) window.speechSynthesis.cancel();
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
        if (!prompt || !answer || /consultando Gemini|preparado para recibir/i.test(answer)) {
          status('Primero completa una conversación para poder guardarla.');
          return;
        }
        const item = {
          id: Date.now(),
          title: 'Conversación aprobada: ' + prompt.slice(0, 90),
          body: 'Pregunta del propietario:\n' + prompt + '\n\nRespuesta de REGI:\n' + answer,
          category: 'Aprendizaje supervisado',
          source: 'Conversación aprobada expresamente por el propietario',
          tags: ['conversación', 'feedback', 'aprendizaje-supervisado'],
          createdAt: new Date().toISOString(),
          updatedAt: new Date().toISOString()
        };
        const saved = typeof window.regiSaveApprovedLearning === 'function' ? window.regiSaveApprovedLearning(item) : false;
        if (saved) {
          button.textContent = 'Aprendizaje guardado en este dispositivo';
          button.disabled = true;
          if (typeof window.log === 'function') window.log('Aprendizaje supervisado guardado', item.title);
          if (typeof window.renderKnowledge === 'function') window.renderKnowledge();
          status('Conversación guardada en la biblioteca local. La sincronización con la nube sigue siendo un paso separado.');
        } else {
          status('No se pudo guardar el aprendizaje. Comprueba el almacenamiento del navegador.');
        }
      });
      reply.parentElement.appendChild(button);
    }
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', installConversationTools);
  else installConversationTools();
  window.addEventListener('load', installConversationTools);
})();
