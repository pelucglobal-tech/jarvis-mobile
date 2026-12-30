"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { summarize } = require("./regi-hq-directory.js");
const catalog = require("./regi-org-catalog-v1.json");

test("lists every department and only its pending tasks", () => {
  const first = catalog.departments[0];
  const rows = summarize(catalog.departments, [
    { text: "a", department: first.name, status: "Pendiente" },
    { text: "b", department: first.id, status: "En proceso" },
    { text: "c", department: first.name, status: "Completada" }
  ]);
  assert.equal(rows.length, 42);
  assert.deepEqual(rows[0].pending, ["a", "b"]);
  assert.deepEqual(rows[1].pending, []);
});
