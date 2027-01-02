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
        ? records.filter(item => item && typeof item.title === "string" && typeof item.body === "string")
          .slice(0, 500)
          .map(item => {
            // Cloud-synced evidence is untrusted until the owner explicitly
            // approves it. Never inherit an auto-applied flag from the snapshot.
            const explicitlyApproved = item.reviewStatus === "approved"
              && item.reviewRequired === false && item.autoApplied !== true;
            return {
              ...item,
              reviewStatus: explicitlyApproved ? "approved" : "pending_review",
              reviewRequired: !explicitlyApproved,
              autoApplied: false
            };
          })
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
    let refreshToken = null;
    let expiresAt = 0;
    let revision = null;
    let cloudSnapshot = null;
    let expiryTimer = null;
    // Refresh exchanges return a new token pair. Share one in-flight exchange
    // so concurrent UI actions cannot race to install different session pairs.
    let refreshInFlight = null;
    const SESSION_STORAGE_KEY = "regi.owner.device-session.v1";

    function persistSession() {
      try { sessionStorage.setItem(SESSION_STORAGE_KEY, JSON.stringify({ session, refreshToken, expiresAt })); }
      catch { clearSession("Este navegador no permite conservar la sesión de forma temporal. Inicia sesión de nuevo."); }
    }
    function installSession(created) {
      session = created.accessToken;
      refreshToken = created.refreshToken;
      expiresAt = Date.now() + created.expiresIn * 1000;
      persistSession();
      if (expiryTimer) clearTimeout(expiryTimer);
      const tokenForExpiry = refreshToken;
      expiryTimer = setTimeout(function () {
        activeToken().catch(function () {
          // A timer created for an older session must never clear a newer login.
          if (refreshToken === tokenForExpiry) {
            clearSession("La sesión ha caducado. Inicia sesión de nuevo.");
          }
        });
      }, Math.max(1000, created.expiresIn * 1000 - 60000));
    }
    function clearSession(message) {
      session = null; refreshToken = null; expiresAt = 0; revision = null; cloudSnapshot = null;
      try { sessionStorage.removeItem(SESSION_STORAGE_KEY); } catch {}
      root.REGI_CLOUD_KNOWLEDGE = [];
      if (expiryTimer) { clearTimeout(expiryTimer); expiryTimer = null; }
      if (downloadOutput) downloadOutput.textContent = "";
      if (revisionLabel) revisionLabel.textContent = "Sin sesión";
      if (message) setStatus(message);
    }
    async function activeToken() {
      if (!refreshToken) throw new Error("Inicia sesión para acceder a la nube.");
      if (!session || Date.now() >= expiresAt - 60000) {
        if (!refreshInFlight) {
          const tokenBeingRotated = refreshToken;
          refreshInFlight = client.refreshSession(tokenBeingRotated).then(function (renewed) {
            // A logout or new login may have happened while the request was in flight.
            if (refreshToken !== tokenBeingRotated) throw new Error("session_changed_during_refresh");
            installSession(renewed);
          }).catch(function (error) {
            if (refreshToken === tokenBeingRotated) {
              clearSession("La sesión de este dispositivo ha caducado o no se pudo renovar. Inicia sesión de nuevo.");
            }
            throw error;
          }).finally(function () {
            refreshInFlight = null;
          });
        }
        await refreshInFlight;
      }
      if (!session) throw new Error("Inicia sesión para acceder a la nube.");
      return session;
    }
    function selectedCategories() {
      return Array.from(document.querySelectorAll(".regi-sync-category:checked")).map(el => el.value);
    }
    async function refresh() {
      const current = await activeToken();
      const result = await workflow.download(current);
      revision = result.revision;
      cloudSnapshot = result.data;
      exposeCloudKnowledge(cloudSnapshot);
      if (revisionLabel) revisionLabel.textContent = "Revisión en la nube: " + revision + " · " + (result.updatedAt || "sin fecha");
      if (downloadOutput) downloadOutput.textContent = JSON.stringify(cloudSnapshot, null, 2);
      setStatus("Conexión verificada. La nube contiene la revisión " + revision + ". Los datos descargados se muestran para revisión y no se aplican al dispositivo.");
      return result;
    }

    // A separate, owner-clicked path syncs only explicitly approved learning.
    // Pending evidence and every other local category remain untouched.
    root.regiPushApprovedLearning = async function () {
      const current = await activeToken();
      const latest = await workflow.download(current);
      const localSelection = workflow.prepareUpload(localStorage, ["knowledge"]);
      const localItems = Array.isArray(localSelection.categories.knowledge)
        ? localSelection.categories.knowledge : [];
      const cloudItems = Array.isArray(latest.data.categories.knowledge)
        ? latest.data.categories.knowledge : [];
      const isApproved = item => item && item.reviewStatus === "approved"
        && item.reviewRequired === false && item.autoApplied !== true;
      const mergedItems = new Map();
      const recordKey = item => [item.id ?? "", item.createdAt ?? "", item.title ?? ""].join("|");
      // Preserve every existing cloud record, including pending evidence.
      for (const item of cloudItems) {
        if (item && typeof item === "object") mergedItems.set(recordKey(item), item);
      }
      // Only add local records that the owner explicitly approved.
      for (const item of localItems) {
        if (isApproved(item)) mergedItems.set(recordKey(item), item);
      }
      const mergedSnapshot = {
        schemaVersion: 1,
        categories: {
          ...latest.data.categories,
          knowledge: Array.from(mergedItems.values()).slice(-500)
        }
      };
      const count = localItems.filter(isApproved).length;
      if (!count) throw new Error("No hay aprendizaje aprobado local para sincronizar.");
      if (typeof root.confirm !== "function" || !root.confirm(
        "Vas a sincronizar " + count + " aprendizaje(s) aprobado(s) con la nube. "
        + "Solo se incluirán registros aprobados expresamente; las evidencias pendientes no se enviarán. ¿Confirmas?"
      )) throw new Error("Sincronización cancelada por el propietario.");
      const result = await client.push(current, latest.revision, mergedSnapshot);
      if (!result || result.revision !== latest.revision + 1) throw new Error("invalid_upload_revision");
      revision = result.revision;
      await refresh();
      return { revision: result.revision, updatedAt: result.updatedAt, count };
    };

    loginButton.addEventListener("click", async function () {
      const ownerToken = tokenInput.value;
      tokenInput.value = "";
      if (ownerToken.length < 32) { setStatus("Introduce la clave privada del propietario (mínimo 32 caracteres)."); return; }
      loginButton.disabled = true;
      setStatus("Validando acceso y preparando una sesión segura para este dispositivo…");
      try {
        const created = await client.createSession(ownerToken);
        installSession(created);
        await refresh();
        setStatus("Sesión de este dispositivo activa: acceso renovable automáticamente durante 7 días. La clave permanente no se ha guardado.");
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
    // Inspect a previously downloaded backup without applying it.
    const backupFileInput = document.createElement("input");
    backupFileInput.type = "file";
    backupFileInput.accept = "application/json,.json";
    backupFileInput.id = "regiCloudSyncBackupFile";
    backupFileInput.setAttribute("aria-label", "Seleccionar copia de seguridad REGI");
    const inspectBackupButton = document.createElement("button");
    inspectBackupButton.type = "button";
    inspectBackupButton.className = "secondary";
    inspectBackupButton.id = "regiCloudSyncInspectBackup";
    inspectBackupButton.textContent = "Verificar copia seleccionada";
    const inspectBackupOutput = document.createElement("pre");
    inspectBackupOutput.id = "regiCloudSyncInspectBackupResult";
    inspectBackupOutput.className = "small";
    inspectBackupOutput.style.whiteSpace = "pre-wrap";
    inspectBackupOutput.setAttribute("aria-live", "polite");
    if (actionRow) backupButtonPlaceholder();
    function backupButtonPlaceholder() {
      compareOutput.insertAdjacentElement("afterend", backupFileInput);
      backupFileInput.insertAdjacentElement("afterend", inspectBackupButton);
      inspectBackupButton.insertAdjacentElement("afterend", inspectBackupOutput);
    }
    inspectBackupButton.addEventListener("click", async function () {
      inspectBackupButton.disabled = true;
      inspectBackupOutput.textContent = "";
      try {
        const file = backupFileInput.files && backupFileInput.files[0];
        if (!file) throw new Error("Selecciona primero un archivo JSON de copia REGI.");
        if (file.size > 5 * 1024 * 1024) throw new Error("La copia supera el límite de 5 MB.");
        const parsed = JSON.parse(await file.text());
        if (!parsed || parsed.format !== "regi-local-backup" || parsed.schemaVersion !== 1
          || !Array.isArray(parsed.categories) || !parsed.snapshot || typeof parsed.snapshot !== "object") {
          throw new Error("El archivo no tiene el formato de copia REGI reconocido.");
        }
        const unique = new Set(parsed.categories);
        if (unique.size !== parsed.categories.length || !parsed.categories.length) {
          throw new Error("La lista de categorías de la copia no es válida.");
        }
        const allowed = root.REGI_CLOUD_SYNC_SNAPSHOT.CATEGORY_KEYS || {};
        if (parsed.categories.some(name => typeof name !== "string" || !Object.prototype.hasOwnProperty.call(allowed, name))) {
          throw new Error("La copia contiene una categoría no permitida.");
        }
        const snapshotKeys = Object.keys(parsed.snapshot.categories || {});
        if (snapshotKeys.length !== parsed.categories.length
          || snapshotKeys.some(name => !unique.has(name))) {
          throw new Error("Las categorías declaradas no coinciden con el contenido de la copia.");
        }
        root.REGI_CLOUD_SYNC_SNAPSHOT.validateSnapshot(parsed.snapshot);
        const summary = parsed.categories.map(name => {
          const value = parsed.snapshot.categories[name];
          return name + ": " + (Array.isArray(value) ? value.length + " elementos" : "dato estructurado");
        });
        inspectBackupOutput.textContent = "Copia válida · " + (parsed.createdAt || "fecha no indicada")
          + "\n" + summary.join("\n")
          + "\n\nSolo se ha leído y validado el archivo. No se ha restaurado, subido ni modificado ningún dato.";
        setStatus("Copia verificada en modo de solo lectura. No se ha aplicado al dispositivo.");
      } catch (error) {
        inspectBackupOutput.textContent = "No se ha podido validar la copia: " + String(error.message || error);
        setStatus("Verificación de copia finalizada sin cambios.");
      } finally { inspectBackupButton.disabled = false; }
    });


    // Restore a previously exported local backup only after explicit owner confirmation.
    // This is a local-device operation; it never uploads data or changes the cloud snapshot.
    const restoreBackupButton = document.createElement("button");
    restoreBackupButton.type = "button";
    restoreBackupButton.className = "danger";
    restoreBackupButton.id = "regiCloudSyncRestoreBackup";
    restoreBackupButton.textContent = "Restaurar copia seleccionada";
    const restoreBackupOutput = document.createElement("pre");
    restoreBackupOutput.id = "regiCloudSyncRestoreBackupResult";
    restoreBackupOutput.className = "small";
    restoreBackupOutput.style.whiteSpace = "pre-wrap";
    restoreBackupOutput.setAttribute("aria-live", "polite");
    if (actionRow) inspectBackupOutput.insertAdjacentElement("afterend", restoreBackupButton);
    if (actionRow) restoreBackupButton.insertAdjacentElement("afterend", restoreBackupOutput);
    restoreBackupButton.addEventListener("click", async function () {
      restoreBackupButton.disabled = true;
      restoreBackupOutput.textContent = "";
      try {
        const file = backupFileInput.files && backupFileInput.files[0];
        if (!file) throw new Error("Selecciona primero un archivo JSON de copia REGI.");
        if (file.size > 5 * 1024 * 1024) throw new Error("La copia supera el límite de 5 MB.");
        const parsed = JSON.parse(await file.text());
        if (!parsed || parsed.format !== "regi-local-backup" || parsed.schemaVersion !== 1
          || !Array.isArray(parsed.categories) || !parsed.snapshot || typeof parsed.snapshot !== "object") {
          throw new Error("El archivo no tiene el formato de copia REGI reconocido.");
        }
        const unique = new Set(parsed.categories);
        if (!parsed.categories.length || unique.size !== parsed.categories.length) {
          throw new Error("La lista de categorías de la copia no es válida.");
        }
        const snapshotApi = root.REGI_CLOUD_SYNC_SNAPSHOT;
        if (!snapshotApi || typeof snapshotApi.restoreSnapshot !== "function") {
          throw new Error("El módulo seguro de restauración no está disponible.");
        }
        const allowed = snapshotApi.CATEGORY_KEYS || {};
        if (parsed.categories.some(name => typeof name !== "string" || !Object.prototype.hasOwnProperty.call(allowed, name))) {
          throw new Error("La copia contiene una categoría no permitida.");
        }
        snapshotApi.validateSnapshot(parsed.snapshot);
        const snapshotKeys = Object.keys(parsed.snapshot.categories || {});
        if (snapshotKeys.length !== parsed.categories.length || snapshotKeys.some(name => !unique.has(name))) {
          throw new Error("Las categorías declaradas no coinciden con el contenido de la copia.");
        }
        const summary = parsed.categories.join(", ");
        const message = "ATENCIÓN: vas a RESTAURAR en este dispositivo las categorías: " + summary
          + ". Se reemplazarán los datos actuales de esas categorías. Las demás categorías, la clave privada y el perfil del dispositivo no se modificarán. "
          + "Exporta primero una copia actual si necesitas conservar el estado presente. ¿Confirmas la restauración?";
        if (typeof root.confirm !== "function" || !root.confirm(message)) {
          restoreBackupOutput.textContent = "Restauración cancelada. No se ha modificado ningún dato.";
          setStatus("Restauración cancelada por el propietario. No se han aplicado cambios.");
          return;
        }
        setStatus("Aplicando la restauración local confirmada…");
        const result = snapshotApi.restoreSnapshot(
          localStorage, parsed.snapshot, parsed.categories, "RESTORE_REGI_BACKUP"
        );
        restoreBackupOutput.textContent = "Restauración completada: " + result.restoredCategories.join(", ")
          + ". Se han aplicado únicamente las categorías seleccionadas. La nube no se ha modificado.";
        setStatus("Copia restaurada en este dispositivo. Recargando REGI…");
        root.location.reload();
      } catch (error) {
        const message = String(error && error.message || error);
        restoreBackupOutput.textContent = "No se pudo completar la restauración: " + message
          + (message === "restore_rollback_failed"
            ? "\nADVERTENCIA: también ha fallado la recuperación automática. No sigas escribiendo datos en este dispositivo; conserva el archivo de copia y solicita una revisión."
            : message === "restore_apply_failed_rolled_back"
              ? "\nLa aplicación falló, pero los valores anteriores se han recuperado."
              : "");
        setStatus("Restauración no completada. " + (message === "restore_rollback_failed"
          ? "Se requiere recuperación manual."
          : "Comprueba el archivo y vuelve a intentarlo."));
      } finally {
        restoreBackupButton.disabled = false;
      }
    });

    // Export an owner-selected local backup before any future restore workflow.
    // This is a local-only download: it never uploads or applies cloud data.
    const backupButton = document.createElement("button");
    backupButton.type = "button";
    backupButton.className = "secondary";
    backupButton.id = "regiCloudSyncBackup";
    backupButton.textContent = "Descargar copia local seleccionada";
    const backupOutput = document.createElement("pre");
    backupOutput.id = "regiCloudSyncBackupResult";
    backupOutput.className = "small";
    backupOutput.style.whiteSpace = "pre-wrap";
    backupOutput.setAttribute("aria-live", "polite");
    if (actionRow) compareOutput.insertAdjacentElement("afterend", backupButton);
    if (actionRow) backupButton.insertAdjacentElement("afterend", backupOutput);
    backupButton.addEventListener("click", function () {
      try {
        backupButton.disabled = true;
        const selected = selectedCategories();
        if (!selected.length) throw new Error("Selecciona al menos una categoría para crear la copia.");
        const preview = root.REGI_CLOUD_SYNC_PREVIEW.preparePreview(
          localStorage, selected, root.REGI_CLOUD_SYNC_SNAPSHOT
        );
        const backup = {
          format: "regi-local-backup",
          schemaVersion: 1,
          createdAt: new Date().toISOString(),
          source: "this-device-local-storage",
          categories: selected,
          warning: "Copia local para revisión. No restaura ni modifica datos automáticamente.",
          snapshot: preview.snapshot
        };
        const blob = new Blob([JSON.stringify(backup, null, 2)], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = "regi-backup-local-" + new Date().toISOString().replace(/[:.]/g, "-") + ".json";
        link.hidden = true;
        document.body.appendChild(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
        backupOutput.textContent = "Copia local preparada y descargada: " + selected.join(", ")
          + ". No se ha enviado nada a la nube ni se ha modificado el dispositivo.";
        setStatus("Copia de seguridad local descargada. Guárdala en un lugar privado; puede contener información personal.");
      } catch (error) {
        backupOutput.textContent = "";
        setStatus("No se pudo crear la copia local: " + String(error.message || error));
      } finally {
        backupButton.disabled = false;
      }
    });

    compareButton.addEventListener("click", async function () {
      try {
        compareButton.disabled = true;
        const current = await activeToken();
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

    // Owner-clicked, additive only: existing records on this device are kept.
    const importButton = document.createElement("button");
    importButton.type = "button";
    importButton.className = "secondary";
    importButton.id = "regiCloudSyncImport";
    importButton.textContent = "Traer registros nuevos de la nube";
    if (actionRow) compareOutput.insertAdjacentElement("afterend", importButton);
    importButton.addEventListener("click", async function () {
      try {
        importButton.disabled = true;
        if (!root.REGI_CLOUD_IMPORT || !root.REGI_BACKUP_TRANSACTION) throw new Error("Actualiza REGI antes de continuar.");
        const selected = selectedCategories();
        if (!selected.length) throw new Error("Selecciona al menos una categoría.");
        const latest = await workflow.download(await activeToken());
        revision = latest.revision;
        const keys = root.REGI_CLOUD_SYNC_SNAPSHOT.CATEGORY_KEYS;
        const result = root.REGI_CLOUD_IMPORT.plan(localStorage, latest.data, selected, keys);
        if (!result.changes.length) { setStatus("No hay registros nuevos que traer. No se ha cambiado nada."); return; }
        const summary = Object.entries(result.added).map(([name, count]) => name + ": " + count).join(", ");
        if (!root.confirm("Se añadirán a este dispositivo: " + summary + ". No se modifica ni se borra lo que ya tienes. ¿Confirmas?")) {
          setStatus("Cancelado. No se ha cambiado nada.");
          return;
        }
        if (typeof root.exportBackup !== "function") throw new Error("No se puede crear la copia previa. No se ha cambiado nada.");
        root.exportBackup();
        root.REGI_BACKUP_TRANSACTION.applyBackupTransaction(localStorage, result.changes, Object.values(keys));
        setStatus("Registros añadidos. Comprueba la copia previa en tus descargas. Recargando…");
        setTimeout(() => root.location.reload(), 2000);
      } catch (error) {
        setStatus("No se pudieron traer los registros: " + String(error.message || error));
      } finally { importButton.disabled = false; }
    });

    if (logoutButton) logoutButton.addEventListener("click", function () {
      clearSession("Sesión cerrada en este navegador. La clave temporal se ha descartado.");
    });

    if (uploadButton) uploadButton.addEventListener("click", async function () {
      uploadButton.disabled = true;
      uploadButton.setAttribute("aria-busy", "true");
      setStatus("Preparando el guardado de la selección…");
      try {
        const current = await activeToken();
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
          + ". Se conservarán las demás categorías NO seleccionadas, pero cada categoría seleccionada se reemplazará completa con la copia de este dispositivo. Si otro dispositivo tiene cambios distintos dentro de esas mismas categorías, podrían sobrescribirse. Compara primero si no estás seguro. ¿Confirmas la subida?";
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
        if (error && error.status === 409) {
          setStatus("Conflicto de revisión: otro dispositivo ha guardado cambios antes. No se ha repetido la subida. Pulsa «Actualizar nube», compara de nuevo las categorías y revisa los datos antes de volver a guardar.");
        } else {
          setStatus("No se pudo subir la copia: " + String(error.message || error));
        }
      } finally {
        uploadButton.disabled = false;
        uploadButton.removeAttribute("aria-busy");
        uploadButton.removeAttribute("aria-disabled");
      }
    });

    // Restore only this tab's temporary device session after a reload.
    try {
      const saved = JSON.parse(sessionStorage.getItem(SESSION_STORAGE_KEY) || "null");
      if (saved && typeof saved.session === "string" && typeof saved.refreshToken === "string"
          && Number.isFinite(saved.expiresAt) && saved.expiresAt > Date.now()) {
        installSession({
          accessToken: saved.session,
          refreshToken: saved.refreshToken,
          expiresIn: Math.max(1, (saved.expiresAt - Date.now()) / 1000)
        });
        activeToken().then(() => refresh()).catch(error => {
          clearSession("No se pudo renovar la sesión guardada: " + String(error.message || error));
        });
      }
    } catch {
      clearSession("No se pudo recuperar la sesión temporal de este dispositivo.");
    }
  }
  if (root.document) {
    if (root.document.readyState === "loading") root.document.addEventListener("DOMContentLoaded", start, { once: true });
    else start();
  }
})(typeof globalThis !== "undefined" ? globalThis : this);
