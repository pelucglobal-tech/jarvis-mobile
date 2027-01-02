// Brings cloud records that this device does not have. Never edits or deletes.
(function (root, factory) {
  const api = factory();
  if (typeof module === "object" && module.exports) module.exports = api;
  if (root) root.REGI_CLOUD_IMPORT = api;
})(typeof globalThis !== "undefined" ? globalThis : this, function () {
  "use strict";
  // Agents, permissions, jobs and production gates are deliberately left out.
  const IMPORTABLE = Object.freeze(["tasks", "memory", "decisions", "ideas", "objectives", "knowledge"]);

  // Canonical key ordering avoids duplicates when the same JSON record arrives in another order.
  function canonical(value) {
    if (Array.isArray(value)) return value.map(canonical);
    if (value && typeof value === "object") return Object.fromEntries(Object.keys(value).sort().map(key => [key, canonical(value[key])]));
    return value;
  }
  function identity(name, item) {
    if (item && typeof item === "object" && item.id !== undefined && item.id !== null) return "id:" + item.id;
    if (name === "knowledge" && item && typeof item === "object" && !Array.isArray(item)) {
      // The import modifies these fields. A subsequent import must preserve the owner's local review.
      const { reviewStatus, reviewRequired, autoApplied, ...content } = item;
      return "value:" + JSON.stringify(canonical(content));
    }
    return "value:" + JSON.stringify(canonical(item));
  }
  function plan(storage, cloudSnapshot, selected, keys) {
    const changes = [];
    const added = {};
    for (const name of selected) {
      if (!IMPORTABLE.includes(name)) continue;
      const cloud = cloudSnapshot && cloudSnapshot.categories && cloudSnapshot.categories[name];
      if (!Array.isArray(cloud)) continue;
      const local = JSON.parse(storage.getItem(keys[name]) || "[]");
      if (!Array.isArray(local)) throw new Error("local_category_not_a_list:" + name);
      const seen = new Set(local.map(item => identity(name, item)));
      const extra = [];
      for (const item of cloud) {
        if (!item || seen.has(identity(name, item))) continue;
        seen.add(identity(name, item));
        // Knowledge from the cloud always needs the owner's review again.
        extra.push(name === "knowledge"
          ? { ...item, reviewStatus: "pending_review", reviewRequired: true, autoApplied: false }
          : item);
      }
      if (!extra.length) continue;
      added[name] = extra.length;
      changes.push({ key: keys[name], value: JSON.stringify(local.concat(extra)) });
    }
    return { changes, added };
  }
  return Object.freeze({ IMPORTABLE, plan });
});
