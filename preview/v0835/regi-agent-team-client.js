/* REGI supervised internal agent team UI. No external actions or provider calls. */
(() => {
  "use strict";
  const API = "https://regi-api.pelucglobal.workers.dev";
  const byId = (id) => document.getElementById(id);
  const FIRST_MISSION_TITLE = "Aula Digital · preparar el primer Short para revisión";
  const LAST_JOB_KEY = "regi.lastInternalAgentTeamJob";
  const MULTI_AREA_CAMPAIGN_KEY = "regi.multiAreaCampaign.v1";
  const MULTI_AREA_MISSIONS = [
    { id: "platform", title: "REGI · Plataforma y continuidad", description: "Áreas D07, D26, D29-D33, D36, D38 y D41. Auditar conversación, memoria, sincronización Android-PC, recuperación, rendimiento y seguridad. Entregar diagnóstico priorizado, pruebas necesarias y cambios internos revisables. No tocar secretos, no desplegar ni cambiar permisos." },
    { id: "research", title: "REGI · I+D y herramientas gratuitas", description: "Áreas D14, D35, D37 y D39. Comparar herramientas locales y servicios con coste cero verificable para desarrollo, automatización, edición, documentación y analítica. Citar fuentes oficiales, límites, licencias y riesgos. No iniciar cuentas ni servicios." },
    { id: "operations", title: "PELUC · Operaciones y administración", description: "Áreas D01, D08, D11, D27 y D42. Preparar procedimientos internos, controles, registro de decisiones, matriz de riesgos y necesidades administrativas. Separar hechos de propuestas. No contactar, contratar ni asumir compromisos." },
    { id: "opportunities", title: "PELUC · Oportunidades de ingresos sin inversión", description: "Áreas D04, D10, D25 y D39. Investigar oportunidades digitales sin inversión inicial en educación, recursos digitales, automatización y servicios. Contrastar requisitos y demanda con fuentes públicas; estimar costes y riesgos. No prometer ingresos ni publicar o vender." },
    { id: "products", title: "PELUC · Productos y contenidos", description: "Áreas D02, D12, D15-D20, D22, D28, D34 y D40. Auditar los productos y contenidos existentes, mejorar documentación, guiones y materiales originales. Verificar hechos, derechos, accesibilidad y calidad. Todo queda como borrador pendiente de revisión." },
    { id: "distribution", title: "PELUC · Distribución, soporte y cumplimiento", description: "Áreas D05, D06, D09, D22-D24, D27 y D28. Preparar estrategia interna de distribución, SEO, métricas, privacidad, cumplimiento y respuestas de muestra. No publicar, enviar mensajes, conectar canales ni contactar con terceros." }
  ];
  const FIRST_MISSION_DESCRIPTION = 'Prioridad: preparar un paquete de producción revisable para el primer Short de Aula Digital. Presupuesto 0 EUR. No publicar, contactar, comprar ni contratar.\nLOCUCIÓN: «¿La IA piensa como tú? No exactamente. Es tecnología que aprende patrones a partir de muchos ejemplos y los usa para generar respuestas, imágenes o ayudar con tareas. Puede ser muy útil, pero también se equivoca. Comprueba siempre lo importante.»\nSTORYBOARD:\n| 0–2 s | Pregunta grande, corte rápido | ¿La IA piensa? |\n| 2–7 s | Patrones conectándose | Aprende patrones |\n| 7–13 s | Respuesta y tareas cotidianas | Genera y ayuda |\n| 13–20 s | Señal de verificación | Puede equivocarse |\nEntrega: coordinación del trabajo, revisión de afirmaciones pendientes de fuentes oficiales, paquete de contenido con subtítulos orientativos y control de calidad. Distingue claramente lo que puede hacerse en modo local de lo que necesita verificación externa. Excluye D13/microtareas. Todo queda como borrador pendiente de revisión del propietario.';

  function showMessage(message, kind = "info") {
    const status = byId("regiAgentTeamStatus");
    if (status) {
      status.textContent = message;
      status.dataset.kind = kind;
    }
  }

  function showResults(results, jobId, runtimeProfiles, executionMeta) {
    const host = byId("regiAgentTeamResults");
    if (!host) return;
    host.replaceChildren();
    const heading = document.createElement("p");
    heading.className = "small";
    const mode = executionMeta?.mode === "cloudflare_workers_ai" ? "Cloudflare Workers AI" : "reglas locales";
    heading.textContent = "Trabajo interno completado · ID " + jobId + " · " + mode + " · " + Number(executionMeta?.providerCalls || 0) + " llamadas de proveedor.";
    host.appendChild(heading);

    const profilesHeading = document.createElement("h3");
    profilesHeading.textContent = "Perfiles runtime y permisos efectivos";
    host.appendChild(profilesHeading);
    const profileList = document.createElement("ul");
    profileList.className = "small";
    const permissionLabels = [
      ["useAI", "IA externa"],
      ["externalContact", "Contactos externos"],
      ["publish", "Publicación"],
      ["spend", "Gastos"],
      ["hire", "Contratación"],
      ["commit", "Compromisos"],
      ["shareExternally", "Compartir fuera"]
    ];
    for (const profile of (Array.isArray(runtimeProfiles) ? runtimeProfiles : [])) {
      const item = document.createElement("li");
      const blocked = permissionLabels
        .filter(([key]) => profile.permissions?.[key] === false)
        .map(([, label]) => label);
      const identity = String(profile.id || "Perfil sin ID") + " · " + String(profile.status || "estado no informado");
      item.textContent = identity + " · Bloqueado: " + (blocked.length ? blocked.join(", ") : "permisos no confirmados");
      profileList.appendChild(item);
    }
    if (!profileList.children.length) {
      const item = document.createElement("li");
      item.textContent = "El servidor no devolvió el detalle de perfiles; no se presume ningún permiso.";
      profileList.appendChild(item);
    }
    host.appendChild(profileList);

    const exportButton = document.createElement("button");
    exportButton.type = "button";
    exportButton.className = "secondary";
    exportButton.id = "regiExportAgentMissionReport";
    exportButton.textContent = "Descargar informe de la misión";
    exportButton.addEventListener("click", function () {
      const report = {
        format: "regi-internal-agent-mission-report",
        schemaVersion: 1,
        exportedAt: new Date().toISOString(),
        jobId: String(jobId),
        executionMode: executionMeta?.mode === "cloudflare_workers_ai" ? "cloudflare_workers_ai" : "offline_rules",
        provider: executionMeta?.provider === "cloudflare_workers_ai" ? "cloudflare_workers_ai" : "local",
        externalActions: false,
        providerCalls: Number(executionMeta?.providerCalls || 0),
        runtimeProfiles: Array.isArray(runtimeProfiles) ? runtimeProfiles : [],
        results: (Array.isArray(results) ? results : []).map(result => ({
          agentType: String(result.agentType || ""),
          text: String(result.text || "")
        })),
        warning: "Informe interno para revisión. No acredita validación factual ni aprobación editorial."
      };
      const blob = new Blob([JSON.stringify(report, null, 2)], { type: "application/json" });
      const url = URL.createObjectURL(blob);
      const link = document.createElement("a");
      link.href = url;
      link.download = "regi-mision-" + String(jobId).replace(/[^a-zA-Z0-9_-]/g, "") + ".json";
      link.hidden = true;
      document.body.appendChild(link);
      link.click();
      link.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
    host.appendChild(exportButton);

    for (const result of results) {
      const card = document.createElement("div");
      card.className = "item";
      const title = document.createElement("strong");
      title.textContent = ({
        coordinator: "Coordinador",
        researcher: "Investigador",
        content: "Contenido",
        quality: "Calidad"
      })[result.agentType] || result.agentType || "Agente";
      const body = document.createElement("p");
      body.className = "small";
      body.style.whiteSpace = "pre-wrap";
      body.textContent = String(result.text || "Sin resultado textual.");
      card.append(title, body);
      host.appendChild(card);
    }
  }

  async function api(path, token, body) {
    const response = await fetch(API + path, {
      method: "POST",
      headers: {
        "Authorization": "Bearer " + token,
        "Content-Type": "application/json",
        "Accept": "application/json"
      },
      cache: "no-store",
      credentials: "omit",
      redirect: "error",
      body: JSON.stringify(body)
    });
    let data;
    try { data = await response.json(); }
    catch { throw new Error("Respuesta no válida del servidor (HTTP " + response.status + ")."); }
    if (!response.ok || data?.ok !== true) {
      throw new Error(String(data?.message || data?.error || "Error HTTP " + response.status).slice(0, 180));
    }
    return data;
  }


  async function apiGet(path, token) {
    const response = await fetch(API + path, {
      method: "GET",
      headers: { "Authorization": "Bearer " + token, "Accept": "application/json" },
      cache: "no-store",
      credentials: "omit",
      redirect: "error"
    });
    let data;
    try { data = await response.json(); }
    catch { throw new Error("Respuesta no válida del servidor (HTTP " + response.status + ")."); }
    if (!response.ok || data?.ok !== true) {
      throw new Error(String(data?.message || data?.error || "Error HTTP " + response.status).slice(0, 180));
    }
    return data;
  }

  async function restoreLastMission() {
    const button = byId("regiRestoreInternalTeam");
    if (typeof window.getRegiAiSession !== "function") {
      showMessage("Abre Conexiones y verifica la sesión del propietario para recuperar la misión privada.", "error");
      return;
    }
    button.disabled = true;
    button.textContent = "Buscando misión…";
    try {
      const token = await window.getRegiAiSession();
      let jobId = "";
      try { jobId = localStorage.getItem(LAST_JOB_KEY) || ""; } catch { /* use server history */ }
      let data = null;
      if (jobId) {
        try { data = await apiGet("/api/jobs/" + encodeURIComponent(jobId), token); }
        catch { jobId = ""; }
      }
      if (!jobId) {
        const history = await apiGet("/api/jobs", token);
        const candidates = Array.isArray(history.jobs) ? history.jobs : [];
        const match = candidates.find(item =>
          item?.scope === "internal" &&
          item?.status === "completed" &&
          item?.title === FIRST_MISSION_TITLE
        );
        if (!match?.job_id) {
          throw new Error("No aparece una misión completada de Aula Digital en las últimas 100 tareas privadas.");
        }
        jobId = match.job_id;
        data = await apiGet("/api/jobs/" + encodeURIComponent(jobId), token);
      }
      const job = data.job;
      const executions = job?.payload?.agentExecutions;
      if (job?.scope !== "internal" || job?.status !== "completed" || job?.title !== FIRST_MISSION_TITLE ||
          !Array.isArray(executions) || executions.length !== 4) {
        throw new Error("La tarea existe, pero no contiene los cuatro resultados completos esperados de Aula Digital.");
      }
      const profiles = executions.map(item => ({
        id: item.profileId,
        status: item.profileStatus,
        permissions: item.permissions
      }));
      showResults(executions, jobId, profiles, {
        mode: executions[0]?.mode,
        provider: executions[0]?.provider,
        providerCalls: executions.filter(item => item?.provider === "cloudflare_workers_ai").length
      });
      showMessage("Misión recuperada desde el historial privado D1. No se ha vuelto a ejecutar ni se han realizado acciones externas.", "success");
      window.regiLastAgentTeamJob = jobId;
      try { localStorage.setItem(LAST_JOB_KEY, jobId); } catch { /* recovery remains available for this page session */ }
    } catch (error) {
      showMessage("No se pudo recuperar la misión: " + String(error?.message || error).slice(0, 200), "error");
    } finally {
      button.disabled = false;
      button.textContent = "Recuperar última misión";
    }
  }

  async function refreshAgentQueue(silent = false) {
    const button = byId("regiRefreshAgentQueue");
    const host = byId("regiAgentQueueMonitor");
    if (!host) return;
    if (typeof window.getRegiAiSession !== "function") {
      if (!silent) showMessage("Abre Conexiones e inicia la sesión del propietario para consultar la cola privada.", "error");
      return;
    }
    if (button) { button.disabled = true; button.textContent = "Actualizando…"; }
    host.replaceChildren();
    const loading = document.createElement("p");
    loading.className = "small";
    loading.textContent = "Consultando las últimas 100 tareas privadas…";
    host.appendChild(loading);
    try {
      const token = await window.getRegiAiSession();
      const data = await apiGet("/api/jobs", token);
      const jobs = Array.isArray(data.jobs) ? data.jobs : [];
      const internal = jobs.filter(job => job?.scope === "internal");
      const counts = { queued: 0, running: 0, completed: 0, failed: 0, other: 0 };
      for (const job of internal) counts[Object.prototype.hasOwnProperty.call(counts, job.status) ? job.status : "other"]++;
      host.replaceChildren();
      const summary = document.createElement("p");
      summary.className = "small";
      summary.textContent = "Tareas internas en las últimas 100 · En cola: " + counts.queued + " · En ejecución: " + counts.running + " · Completadas: " + counts.completed + " · Fallidas: " + counts.failed + " · Otros estados: " + counts.other;
      host.appendChild(summary);
      if (!internal.length) {
        const empty = document.createElement("p");
        empty.className = "small";
        empty.textContent = "No hay tareas internas en el historial consultado.";
        host.appendChild(empty);
      }
      for (const job of internal) {
        const card = document.createElement("div");
        card.className = "item";
        const title = document.createElement("strong");
        title.textContent = String(job.title || "Tarea sin título");
        const meta = document.createElement("p");
        meta.className = "small";
        meta.textContent = "Estado: " + String(job.status || "desconocido") + " · Actualizada: " + String(job.updated_at || "sin fecha") + " · ID: " + String(job.job_id || "");
        card.append(title, meta);
        if (job.status === "completed") {
          const recover = document.createElement("button");
          recover.type = "button";
          recover.className = "secondary";
          recover.textContent = "Ver resultados";
          recover.addEventListener("click", async () => {
            recover.disabled = true;
            recover.textContent = "Recuperando…";
            try {
              const detail = await apiGet("/api/jobs/" + encodeURIComponent(String(job.job_id)), token);
              const task = detail.job;
              const executions = task?.payload?.agentExecutions;
              if (task?.scope !== "internal" || task?.status !== "completed" || !Array.isArray(executions) || executions.length !== 4) {
                throw new Error("La tarea no contiene los cuatro resultados esperados.");
              }
              showResults(executions, task.job_id, executions.map(item => ({ id: item.profileId, status: item.profileStatus, permissions: item.permissions })));
              showMessage("Resultados recuperados de la cola privada. No se ha repetido la ejecución.", "success");
            } catch (error) {
              showMessage("No se pudieron recuperar los resultados: " + String(error?.message || error).slice(0, 180), "error");
            } finally {
              recover.disabled = false;
              recover.textContent = "Ver resultados";
            }
          });
          card.appendChild(recover);
        }
        host.appendChild(card);
      }
      if (!silent) showMessage("Cola actualizada desde D1. La consulta es de solo lectura y no ejecuta tareas.", "success");
    } catch (error) {
      host.replaceChildren();
      const failure = document.createElement("p");
      failure.className = "small";
      failure.textContent = "No se pudo consultar la cola: " + String(error?.message || error).slice(0, 180);
      host.appendChild(failure);
      if (!silent) showMessage("No se pudo actualizar la cola privada.", "error");
    } finally {
      if (button) { button.disabled = false; button.textContent = "Actualizar cola y resultados"; }
    }
  }

  async function checkAgentRuntimeStatus(silent = false) {
    const button = byId("regiCheckAgentRuntimeStatus");
    const status = byId("regiAgentRuntimeStatus");
    if (typeof window.getRegiAiSession !== "function") {
      if (status) status.textContent = "Necesitas iniciar la sesión del propietario en Conexiones para consultar el servidor.";
      if (!silent) showMessage("La consulta del estado requiere autenticación del propietario.", "warning");
      return;
    }
    if (button) { button.disabled = true; button.textContent = "Comprobando…"; }
    if (status) status.textContent = "Consultando el estado autenticado del Worker…";
    try {
      const token = await window.getRegiAiSession();
      const data = await apiGet("/api/agents/status", token);
      const mode = String(data.executionMode || "unknown");
      const geminiEnabled = data.geminiExecutionEnabled === true;
      const cloudflareEnabled = data.cloudflareWorkersAIExecutionEnabled === true;
      if (mode === "cloudflare_workers_ai" && cloudflareEnabled) {
        if (status) status.textContent = "Servidor disponible · Cloudflare Workers AI habilitado para ejecuciones manuales autenticadas. La cola programada continúa en modo local; esta comprobación no consume cuota.";
        if (!silent) showMessage("Workers AI confirmado para tareas manuales; consulta de estado sin inferencia.", "success");
      } else if (mode === "offline_rules" && !geminiEnabled && !cloudflareEnabled) {
        if (status) { const queue = data.scheduledQueueWorker || {}; status.textContent = "Servidor disponible · modo offline_rules · IA externa desactivada. Cola programada: " + (queue.enabled === true ? "activa cada " + String(queue.intervalMinutes || 15) + " minutos, máximo " + String(queue.maxJobsPerRun || 2) + " tareas por ciclo." : "no confirmada activa.") + " Solo procesa tareas internas ya guardadas; no es un sistema cognitivo continuo 24/7."; }
        if (!silent) showMessage("Estado del motor comprobado: ejecución local segura, sin llamadas a proveedores.", "success");
      } else if (mode === "gemini" && geminiEnabled) {
        if (status) status.textContent = "El servidor informa de ejecución Gemini habilitada. No se ha enviado ninguna solicitud de IA en esta comprobación.";
        if (!silent) showMessage("Configuración Gemini detectada; esta consulta no ha consumido cuota.", "warning");
      } else {
        if (status) status.textContent = "El servidor respondió, pero devolvió una combinación de estado no reconocida. No se presume que los agentes estén operativos.";
        if (!silent) showMessage("Estado del motor no concluyente.", "warning");
      }
    } catch (error) {
      if (status) status.textContent = "No se pudo verificar el servidor: " + String(error?.message || error).slice(0, 180);
      if (!silent) showMessage("No se pudo comprobar el estado del motor de agentes.", "error");
    } finally {
      if (button) { button.disabled = false; button.textContent = "Comprobar estado del motor"; }
    }
  }


  async function enqueueTeam() {
    const button = byId("regiQueueInternalTeam");
    const title = String(byId("regiAgentTeamTitle")?.value || "").trim();
    const description = String(byId("regiAgentTeamDescription")?.value || "").trim();
    if (!title || !description) {
      showMessage("Escribe un título y una descripción para la tarea interna.", "warning");
      return;
    }
    if (typeof window.getRegiAiSession !== "function") {
      showMessage("No está disponible la sesión autenticada. Abre Conexiones y verifica la clave del propietario.", "error");
      return;
    }
    button.disabled = true;
    button.textContent = "Añadiendo a la cola…";
    try {
      const token = await window.getRegiAiSession();
      const created = await api("/api/jobs", token, {
        title,
        description,
        scope: "internal",
        steps: [{ id: "scheduled_team_review", title: "Ejecución automática supervisada por el equipo interno" }],
        metadata: { source: "regi-owner-ui-scheduled-queue", executionPolicy: "offline_internal_only", scheduledExecutionRequested: true }
      });
      const jobId = created.job?.id;
      if (typeof jobId !== "string" || !jobId) throw new Error("El servidor no devolvió el identificador de la tarea.");
      window.regiLastQueuedAgentJob = jobId;
      showMessage("Tarea guardada en D1 · ID " + jobId + ". El trabajador programado la recogerá en el siguiente ciclo (cada 15 minutos, máximo dos tareas por ciclo). Los cuatro roles trabajarán en modo local y el resultado quedará pendiente de revisión.", "success");
    } catch (error) {
      showMessage("No se pudo añadir la tarea a la cola: " + String(error?.message || error).slice(0, 180), "error");
    } finally {
      button.disabled = false;
      button.textContent = "Añadir a cola automática";
    }
  }

  async function enqueueAllWorkstreams() {
    const button = byId("regiQueueAllWorkstreams");
    if (typeof window.getRegiAiSession !== "function") {
      showMessage("Abre Conexiones e inicia la sesión del propietario antes de crear las tareas.", "error");
      return;
    }
    button.disabled = true;
    button.textContent = "Preparando seis áreas…";
    let createdCount = 0;
    const createdIds = [];
    let campaignId = "";
    try { campaignId = localStorage.getItem(MULTI_AREA_CAMPAIGN_KEY) || ""; } catch { /* use page-local id */ }
    if (!campaignId) {
      campaignId = (globalThis.crypto && typeof globalThis.crypto.randomUUID === "function")
        ? globalThis.crypto.randomUUID()
        : "campaign-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2);
      try { localStorage.setItem(MULTI_AREA_CAMPAIGN_KEY, campaignId); } catch { /* retry remains page-local */ }
    }
    try {
      const token = await window.getRegiAiSession();
      for (const mission of MULTI_AREA_MISSIONS) {
        const created = await api("/api/jobs", token, {
          title: mission.title,
          description: mission.description + " Exclusión obligatoria: D13/microtareas queda fuera. Ejecutar solo trabajo interno con los cuatro roles; sin acciones externas, gasto, publicación ni contacto.",
          scope: "internal",
          steps: [{ id: "multi_area_internal_review", title: "Revisión coordinada local por los cuatro roles" }],
          metadata: { source: "regi-owner-ui-multi-area", sourceTaskId: "regi-multi-area:" + campaignId + ":" + mission.id, workstream: mission.id, executionPolicy: "scheduled_offline_internal_only", scheduledExecutionRequested: true, excludedDepartment: "D13" }
        });
        const jobId = created.job?.id;
        if (typeof jobId !== "string" || !jobId) throw new Error("El servidor no devolvió el identificador de " + mission.title + ".");
        createdIds.push(jobId);
        createdCount++;
      }
      try { localStorage.removeItem(MULTI_AREA_CAMPAIGN_KEY); } catch { /* harmless; API idempotency remains active */ }
      showMessage("Las seis líneas están guardadas o ya existían en D1. La cola procesa como máximo dos tareas por ciclo de 15 minutos, con los cuatro roles en modo local sin llamadas de IA. No significa trabajo 24/7; revisa los resultados en la cola.", "success");
      await refreshAgentQueue(true);
    } catch (error) {
      showMessage("Se guardaron " + createdCount + " de 6 líneas. " + String(error?.message || error).slice(0, 180) + (createdIds.length ? " IDs: " + createdIds.join(", ") : ""), "warning");
    } finally {
      button.disabled = false;
      button.textContent = "Activar las seis líneas de trabajo";
    }
  }

  async function runTeam() {
    const button = byId("regiRunInternalTeam");
    const title = String(byId("regiAgentTeamTitle")?.value || "").trim();
    const description = String(byId("regiAgentTeamDescription")?.value || "").trim();
    if (!title || !description) {
      showMessage("Escribe un título y una descripción para la tarea interna.", "warning");
      return;
    }
    if (typeof window.getRegiAiSession !== "function") {
      showMessage("No está disponible la sesión autenticada de REGI. Abre Conexiones y verifica la clave del propietario.", "error");
      return;
    }
    button.disabled = true;
    button.textContent = "Ejecutando equipo…";
    showMessage("REGI está creando una tarea interna y coordinando los cuatro roles. Se utilizará el motor autorizado que confirme el servidor; no se realizarán acciones externas.");
    try {
      const token = await window.getRegiAiSession();
      const created = await api("/api/jobs", token, {
        title,
        description,
        scope: "internal",
        steps: [{ id: "team_review", title: "Análisis coordinado y revisión interna" }],
        metadata: { source: "regi-owner-ui", executionPolicy: "owner_triggered_internal_only" }
      });
      const jobId = created.job?.id;
      if (typeof jobId !== "string" || !jobId) throw new Error("El servidor no devolvió el identificador de la tarea.");
      const execution = await api("/api/agents/team-run", token, { jobId });
      const expectedAgents = ["coordinator", "researcher", "content", "quality"];
      const results = Array.isArray(execution.results) ? execution.results : [];
      const runtimeProfiles = Array.isArray(execution.runtimeProfiles) ? execution.runtimeProfiles : [];
      const expectedProvider = execution.mode === "cloudflare_workers_ai" ? "cloudflare_workers_ai" : "local";
      const resultTypes = results.map(item => item?.agentType);
      if (!["offline_rules", "cloudflare_workers_ai"].includes(execution.mode)
          || execution.provider !== expectedProvider
          || !Number.isSafeInteger(execution.providerCalls)
          || execution.providerCalls !== (execution.mode === "cloudflare_workers_ai" ? 4 : 0)
          || execution.externalActions !== false
          || results.length !== 4
          || expectedAgents.some((agent, index) => resultTypes[index] !== agent)
          || results.some(item => item?.mode !== execution.mode
            || item?.provider !== expectedProvider
            || typeof item?.text !== "string" || !item.text.trim())
          || runtimeProfiles.length !== 4
          || runtimeProfiles.some(profile => !profile?.id || profile.status !== "active_limited")) {
        throw new Error("La respuesta del servidor no contiene los cuatro resultados completos ni respeta el motor y los límites autorizados. Revisa la tarea " + jobId + ".");
      }
      showResults(
        results,
        jobId,
        runtimeProfiles,
        { mode: execution.mode, provider: execution.provider, providerCalls: execution.providerCalls }
      );
      showMessage("Completado: los cuatro roles han trabajado en " + (execution.mode === "cloudflare_workers_ai" ? "Cloudflare Workers AI" : "reglas locales") + ". Resultado guardado en D1; sin acciones externas y pendiente de tu revisión.", "success");
      window.regiLastAgentTeamJob = jobId;
      try { localStorage.setItem(LAST_JOB_KEY, jobId); } catch { /* recovery remains available for this page session */ }
    } catch (error) {
      showMessage("No se pudo completar el equipo interno: " + String(error?.message || error).slice(0, 200) + ". Si la tarea se creó, revisa su estado antes de repetirla.", "error");
    } finally {
      button.disabled = false;
      button.textContent = "Ejecutar equipo interno";
    }
  }

  function mount() {
    const section = byId("agentes");
    if (!section || byId("regiInternalTeamPanel")) return;
    const notice = section.querySelector(".notice");
    if (!notice) return;
    const panel = document.createElement("div");
    panel.className = "card";
    panel.id = "regiInternalTeamPanel";
    panel.innerHTML = '<h2>Equipo interno ejecutable de REGI</h2>' +
      '<p class="muted">Ejecuta una tarea interna con cuatro roles coordinados: coordinador, investigador, contenido y calidad. El trabajo se guarda en la cola privada D1.</p>' +
      '<label for="regiAgentTeamTitle">Título de la tarea</label>' +
      '<input id="regiAgentTeamTitle" maxlength="140" placeholder="Ej.: Revisar el siguiente avance de REGI">' +
      '<label for="regiAgentTeamDescription">Qué deben hacer los agentes</label>' +
      '<textarea id="regiAgentTeamDescription" rows="4" maxlength="1000" placeholder="Describe el análisis o trabajo interno que quieres que realicen. No incluyas claves ni datos sensibles."></textarea>' +
      '<button type="button" class="primary" id="regiRunInternalTeam">Ejecutar equipo interno</button>' +
      '<button type="button" id="regiQueueInternalTeam">Añadir a cola automática</button>' +
      '<button type="button" class="primary" id="regiQueueAllWorkstreams">Activar las seis líneas de trabajo</button>' +
      '<button type="button" id="regiRestoreInternalTeam">Recuperar última misión</button>' +
      '<button type="button" id="regiCheckAgentRuntimeStatus">Comprobar estado del motor</button>' +
      '<button type="button" class="secondary" id="regiRefreshAgentQueue">Actualizar cola y resultados</button>' +
      '<div id="regiAgentQueueMonitor" aria-live="polite"><p class="small">Consulta manual de las tareas internas guardadas en D1.</p></div>' +
      '<p id="regiAgentRuntimeStatus" class="small" aria-live="polite">Estado del Worker sin verificar en esta sesión. La consulta es de solo lectura y requiere autenticación.</p>' +
      '<p id="regiAgentTeamStatus" class="small" aria-live="polite">Requiere sesión del propietario en Conexiones. Workers AI solo se usa si el servidor confirma la configuración gratuita; si no, se usan reglas locales. Gemini y las acciones externas permanecen bloqueados.</p>' +
      '<div id="regiAgentTeamResults" aria-live="polite"></div>';
    notice.parentNode.insertBefore(panel, notice);
    byId("regiAgentTeamTitle").value = FIRST_MISSION_TITLE;
    byId("regiAgentTeamDescription").value = FIRST_MISSION_DESCRIPTION;
    byId("regiRunInternalTeam").textContent = "Ejecutar primera misión de los agentes";
    const status = byId("regiAgentTeamStatus");
    if (status) status.textContent = "Primera misión preparada: paquete del Short AULA-001-S. Requiere sesión del propietario. Al ejecutar, el servidor selecciona Workers AI solo si confirma el modo gratuito; de lo contrario usa reglas locales. Sin Gemini ni acciones externas.";
    byId("regiRunInternalTeam").addEventListener("click", runTeam);
    byId("regiQueueInternalTeam").addEventListener("click", enqueueTeam);
    byId("regiQueueAllWorkstreams").addEventListener("click", enqueueAllWorkstreams);
    byId("regiRestoreInternalTeam").addEventListener("click", restoreLastMission);
    byId("regiCheckAgentRuntimeStatus").addEventListener("click", checkAgentRuntimeStatus);
    byId("regiRefreshAgentQueue").addEventListener("click", refreshAgentQueue);
    // Authenticated read-only monitoring; never enqueues or executes work.
    let monitorRefreshInFlight = false;
    let monitorTimer = null;
    const refreshReadOnlyStatus = async () => {
      if (document.visibilityState !== "visible" || monitorRefreshInFlight) return;
      if (typeof window.getRegiAiSession !== "function") return;
      monitorRefreshInFlight = true;
      try {
        await Promise.all([
          checkAgentRuntimeStatus(true),
          refreshAgentQueue(true)
        ]);
      } finally {
        monitorRefreshInFlight = false;
        if (document.visibilityState === "visible") {
          monitorTimer = window.setTimeout(refreshReadOnlyStatus, 60000);
        }
      }
    };
    monitorTimer = window.setTimeout(refreshReadOnlyStatus, 1200);
    document.addEventListener("visibilitychange", () => {
      if (document.visibilityState === "visible") {
        if (monitorTimer) window.clearTimeout(monitorTimer);
        refreshReadOnlyStatus();
      } else if (monitorTimer) {
        window.clearTimeout(monitorTimer);
        monitorTimer = null;
      }
    });
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", mount, { once: true });
  else mount();
})();
