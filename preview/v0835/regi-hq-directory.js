// Sede 3D: directory of departments with the real pending tasks of this device.
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.REGI_HQ_DIRECTORY = api;
  if (!root || !root.document) return;
  const doc = root.document;
  const view = doc.getElementById("sede3d");
  if (!view) return;
  const card = doc.createElement("div");
  card.className = "card";
  const make = (tag, text) => { const el = doc.createElement(tag); if (text) el.textContent = text; return el; };
  const select = make("select");
  const info = make("div");
  const help = make("p", "Elige un departamento con el teclado o tocando un módulo de la sede.");
  help.id = "regi-hq-access-help";
  select.id = "regi-hq-department";
  select.setAttribute("aria-label", "Departamento de la sede");
  info.setAttribute("aria-live", "polite");
  card.append(make("h3", "Directorio de la sede"), help, select, info);
  view.appendChild(card);
  let departments = [];
  function show(preferred) {
    let tasks = [];
    try { tasks = JSON.parse(root.localStorage.getItem("peluc_jarvis_tasks_v03") || "[]"); } catch {}
    const rows = api.summarize(departments, tasks);
    const chosen = typeof preferred === "string" ? preferred : select.value;
    select.replaceChildren(...rows.map(row => {
      const option = make("option", "P"+row.floor+" · "+row.name + (row.pending.length ? " (" + row.pending.length + ")" : ""));
      option.value = row.id;
      return option;
    }));
    if (rows.some(row => row.id === chosen)) select.value = chosen;
    const row = rows.find(item => item.id === select.value);
    info.replaceChildren();
    if (!row) return;
    info.append(make("p", "Planta "+row.floor+" · Sala "+row.room), make("p", row.purpose), make("p", row.pending.length ? "Pendiente en este dispositivo:" : "Sin tareas pendientes en este dispositivo."),
      ...row.pending.slice(0, 8).map(title => make("p", "• " + title)));
  }
  select.addEventListener("change", () => {
    const id = select.value;
    show(id);
    root.dispatchEvent(new CustomEvent("regi:hq-selected", {detail:{id, source:"directory"}}));
  });
  select.addEventListener("focus", () => show());
  root.addEventListener("regi:hq-selected", event => {
    if (event.detail?.source === "3d") show(event.detail.id);
  });
  root.addEventListener("regi:sede-visible", () => show());
  root.addEventListener("regi:tasks-updated", () => { if (view.classList.contains("active")) show(); });
  root.addEventListener("storage", event => { if (event.key === "peluc_jarvis_tasks_v03") show(); });
  root.fetch("./regi-org-catalog-v1.json").then(r => r.json()).then(catalog => { departments = catalog.departments || []; show(); })
    .catch(() => { info.textContent = "No se pudo cargar el directorio."; });

})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  function summarize(departments, tasks) {
    const list = Array.isArray(tasks) ? tasks : [];
    return (Array.isArray(departments) ? departments : []).map((dept,index) => ({
      floor: Math.floor(index / 7) + 1, room: index % 7 + 1,
      id: String(dept.id), name: String(dept.name || dept.id), purpose: String(dept.purpose || ""),
      pending: list.filter(task => task && (task.status || task.estado || "Pendiente") !== "Completada"
        && [dept.id, dept.name].includes(task.department))
        .map(task => String(task.text || task.title || "Sin título"))
    }));
  }
  return Object.freeze({ summarize });
});
