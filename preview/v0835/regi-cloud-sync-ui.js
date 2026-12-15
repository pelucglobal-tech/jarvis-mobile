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
    if (!status || !tokenInput || !loginButton || !root.REGI_CLOUD_SYNC || !root.REGI_CLOUD_SYNC_WORKFLOW) return;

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

    function setStatus(message) { status.textContent = message; }
    function clearSession(message) {
      session = null; expiresAt = 0; revision = null; cloudSnapshot = null;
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

    if (logoutButton) logoutButton.addEventListener("click", function () {
      clearSession("Sesión cerrada en este navegador. La clave temporal se ha descartado.");
    });

    if (uploadButton) uploadButton.addEventListener("click", async function () {
      try {
        uploadButton.disabled = true;
        const current = activeToken();
        const latest = await workflow.download(current);
        revision = latest.revision;
        const selected = selectedCategories();
        if (!selected.length) throw new Error("Selecciona al menos una categoría antes de subir.");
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
        const result = await client.push(current, latest.revision, mergedSnapshot);
        if (!result || result.revision !== latest.revision + 1) {
          throw new Error("invalid_upload_revision");
        }
        revision = result.revision;
        if (revisionLabel) revisionLabel.textContent = "Revisión en la nube: " + revision + " · " + (result.updatedAt || "actualizada");
        setStatus("Copia actualizada. Se han modificado las categorías seleccionadas y se han conservado las demás. Revisión " + revision + ".");
        await refresh();
      } catch (error) {
        setStatus("No se pudo subir la copia: " + String(error.message || error));
      } finally { uploadButton.disabled = false; }
    });
  }
  if (root.document) {
    if (root.document.readyState === "loading") root.document.addEventListener("DOMContentLoaded", start, { once: true });
    else start();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
