(function (root) {
  "use strict";
  function start() {
    const status = document.getElementById("regiCloudSyncLiveStatus");
    const tokenInput = document.getElementById("regiCloudSyncOwnerToken");
    const loginButton = document.getElementById("regiCloudSyncLogin");
    const refreshButton = document.getElementById("regiCloudSyncRefresh");
    const uploadButton = document.getElementById("regiCloudSyncUpload");
    const logoutButton = document.getElementById("regiCloudSyncLogout");
    const downloadOutput = document.getElementById("regiCloudSyncCloudData");
    const revisionLabel = document.getElementById("regiCloudSyncRevision");
    if (!status || !tokenInput || !loginButton) return;

    function setStatus(message) { status.textContent = message; }
    function exposeCloudKnowledge(snapshot) {
      const records = snapshot && snapshot.categories && snapshot.categories.knowledge;
      root.REGI_CLOUD_KNOWLEDGE = Array.isArray(records)
        ? records.filter(item => item && typeof item.title === "string" && typeof item.body === "string").slice(0, 500)
        : [];
    }
    const missingModules = [];
    if (!root.REGI_CLOUD_SYNC) missingModules.push("cliente de nube");
    if (!root.REGI_CLOUD_SYNC_WORKFLOW) missingModules.push("flujo de sincronización");
    if (!root.REGI_CLOUD_SYNC_SNAPSHOT) missingModules.push("constructor de selección");
    if (!root.REGI_CLOUD_SYNC_PREVIEW) missingModules.push("comparador de memoria");
    if (missingModules.length) {
      setStatus("No se ha activado el guardado: falta cargar " + missingModules.join(", ")
        + ". Actualiza REGI desde internet y vuelve a abrir esta sección.");
      if (uploadButton) {
        uploadButton.disabled = true;
        uploadButton.setAttribute("aria-disabled", "true");
      }
      return;
    }

    const client = root.REGI_CLOUD_SYNC.createCloudSyncClient();
    const workflow = root.REGI_CLOUD_SYNC_WORKFLOW.createSyncWorkflow({
      client,
      snapshotBuilder: root.REGI_CLOUD_SYNC_SNAPSHOT
    });
    let session = null;
    let expiresAt = 0;
    let revision = null;
    let cloudSnapshot = null;
    let expiryTimer = null;

    function clearSession(message) {
      session = null; expiresAt = 0; revision = null; cloudSnapshot = null;\n      root.REGI_CLOUD_KNOWLEDGE = [];
      if (expiryTimer) { clearTimeout(expiryTimer); expiryTimer = null; }
      if (downloadOutput) downloadOutput.textContent = "";
      if (revisionLabel) revisionLabel.textContent = "Sin sesión";
      if (message) setStatus(message);
    }
    // Clear the in-memory bearer session when the page is hidden or enters
    // the back-forward cache, so returning to the page requires owner login.
    root.addEventListener("pagehide", function () {
      clearSession("Sesión cerrada al salir de la página. Inicia sesión de nuevo.");
    });
    function activeToken() {
      if (!session || Date.now() >= expiresAt) {
        clearSession("La sesión ha caducado. Inicia sesión de nuevo.");
        throw new Error("La sesión ha caducado. Inicia sesión de nuevo.");
      }
      return session;
    }
    function selectedCategories() {
      return Array.from(document.querySelectorAll(".regi-sync-category:checked")).map(el => el.value);
    }
    async function refresh() {
      const current = activeToken();
      const result = await workflow.download(current);
      revision = result.revision;
      cloudSnapshot = result.data;
      exposeCloudKnowledge(cloudSnapshot);
      if (revisionLabel) revisionLabel.textContent = "Revisión en la nube: " + revision + " · " + (result.updatedAt || "sin fecha");
      if (downloadOutput) downloadOutput.textContent = JSON.stringify(cloudSnapshot, null, 2);
      setStatus("Conexión verificada. La nube contiene la revisión " + revision + ". Los datos descargados se muestran para revisión y no se aplican al dispositivo.");
      return result;
    }

    loginButton.addEventListener("click", async function () {
      const ownerToken = tokenInput.value;
      tokenInput.value = "";
      if (ownerToken.length < 32) { setStatus("Introduce la clave privada del propietario (mínimo 32 caracteres)."); return; }
      loginButton.disabled = true;
      setStatus("Validando acceso y creando sesión temporal…");
      try {
        const created = await client.createSession(ownerToken);
        session = created.accessToken;
        expiresAt = Date.now() + created.expiresIn * 1000;
        if (expiryTimer) clearTimeout(expiryTimer);
        expiryTimer = setTimeout(function () { clearSession("La sesión privada ha caducado automáticamente."); }, created.expiresIn * 1000);
        await refresh();
        setStatus("Sesión privada activa durante un máximo de 15 minutos. La clave permanente no se ha guardado.");
      } catch (error) {
        clearSession("No se pudo iniciar sesión: " + String(error.message || error));
      } finally {
        tokenInput.value = "";
        loginButton.disabled = false;
      }
    });

    if (refreshButton) refreshButton.addEventListener("click", async function () {
      try { refreshButton.disabled = true; await refresh(); }
      catch (error) { setStatus("No se pudo leer la nube: " + String(error.message || error)); }
      finally { refreshButton.disabled = false; }
    });

    // Read-only comparison: fetch the latest cloud snapshot and compare only
    // explicitly selected categories. Never display record contents or write data.
    const compareButton = document.createElement("button");
    compareButton.type = "button";
    compareButton.className = "secondary";
    compareButton.id = "regiCloudSyncCompare";
    compareButton.textContent = "Comparar memoria local y nube";
    const compareOutput = document.createElement("pre");
    compareOutput.id = "regiCloudSyncCompareResult";
    compareOutput.className = "small";
    compareOutput.style.whiteSpace = "pre-wrap";
    compareOutput.style.overflowWrap = "anywhere";
    compareOutput.setAttribute("aria-live", "polite");
    const actionRow = refreshButton && refreshButton.parentElement;
    if (actionRow) actionRow.insertAdjacentElement("afterend", compareButton);
    if (actionRow) compareButton.insertAdjacentElement("afterend", compareOutput);
    compareButton.addEventListener("click", async function () {
      try {
        compareButton.disabled = true;
        const current = activeToken();
        const selected = selectedCategories();
        if (!selected.length) throw new Error("Selecciona al menos una categoría para comparar.");
        setStatus("Comparando las categorías seleccionadas. No se modificará ningún dato…");
        const latest = await workflow.download(current);
        revision = latest.revision;
        cloudSnapshot = latest.data;
        exposeCloudKnowledge(cloudSnapshot);
        const localSnapshot = root.REGI_CLOUD_SYNC_SNAPSHOT.buildSnapshot(localStorage, selected);
        const comparison = root.REGI_CLOUD_SYNC_PREVIEW.compareSnapshots(
          localSnapshot, latest.data, selected, root.REGI_CLOUD_SYNC_SNAPSHOT
        );
        const labels = { identical: "Idéntica", cloud_only: "Solo en nube", local_only: "Solo en dispositivo", different: "Diferente" };
        const lines = comparison.categories.map(item => {
          const counts = [];
          if (item.localItems !== null) counts.push("local: " + item.localItems + " elementos");
          if (item.cloudItems !== null) counts.push("nube: " + item.cloudItems + " elementos");
          return item.name + " — " + labels[item.status] + (counts.length ? " (" + counts.join("; ") + ")" : "");
        });
        compareOutput.textContent = "Comparación de revisión " + latest.revision + "\n" + lines.join("\n")
          + "\n\nSolo lectura: no se ha aplicado, subido ni modificado ningún dato.";
        if (revisionLabel) revisionLabel.textContent = "Revisión en la nube: " + revision;
        setStatus("Comparación terminada. Revisa el resumen; no se ha escrito nada.");
      } catch (error) {
        compareOutput.textContent = "";
        setStatus("No se pudo comparar la memoria: " + String(error.message || error));
      } finally { compareButton.disabled = false; }
    });

    if (logoutButton) logoutButton.addEventListener("click", function () {
      clearSession("Sesión cerrada en este navegador. La clave temporal se ha descartado.");
    });

    if (uploadButton) uploadButton.addEventListener("click", async function () {
      uploadButton.disabled = true;
      uploadButton.setAttribute("aria-busy", "true");
      setStatus("Preparando el guardado de la selección…");
      try {
        const current = activeToken();
        setStatus("Sesión válida. Consultando la última revisión de la nube…");
        const latest = await workflow.download(current);
        revision = latest.revision;
        const selected = selectedCategories();
        if (!selected.length) throw new Error("Selecciona al menos una categoría antes de subir.");
        setStatus("Preparando " + selected.length + " categoría(s) seleccionada(s)…");
        // Merge selected local categories into the latest cloud snapshot.
        // This preserves every unselected category instead of replacing it.
        const localSelection = workflow.prepareUpload(localStorage, selected);
        const mergedSnapshot = workflow.mergeSnapshots(latest.data, localSelection);
        const categoryList = selected.join(", ");
        const confirmationMessage = "Vas a guardar en la nube compartida las categorías: " + categoryList
          + ". Se conservarán las demás categorías. Esta operación modificará los datos compartidos de REGI. ¿Confirmas la subida?";
        if (typeof root.confirm !== "function" || !root.confirm(confirmationMessage)) {
          setStatus("Subida cancelada. No se han modificado los datos de la nube.");
          return;
        }
        setStatus("Subiendo la selección a la nube…");
        const result = await client.push(current, latest.revision, mergedSnapshot);
        if (!result || result.revision !== latest.revision + 1) {
          throw new Error("invalid_upload_revision");
        }
        revision = result.revision;
        if (revisionLabel) revisionLabel.textContent = "Revisión en la nube: " + revision + " · " + (result.updatedAt || "actualizada");
        setStatus("Guardado confirmado por el servidor. Verificando la nueva revisión…");
        await refresh();
      } catch (error) {
        setStatus("No se pudo subir la copia: " + String(error.message || error));
      } finally {
        uploadButton.disabled = false;
        uploadButton.removeAttribute("aria-busy");
        uploadButton.removeAttribute("aria-disabled");
      }
    });
  }
  if (root.document) {
    if (root.document.readyState === "loading") root.document.addEventListener("DOMContentLoaded", start, { once: true });
    else start();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
