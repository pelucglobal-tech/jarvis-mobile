"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { plan } = require("./regi-cloud-import.js");
const keys = { tasks: "t", knowledge: "k", agents: "a" };
const storage = values => ({ getItem: k => values[k] ?? null });

test("adds only missing records and keeps local versions", () => {
  const local = storage({ t: JSON.stringify([{ id: 1, text: "local" }]) });
  const result = plan(local, { categories: { tasks: [{ id: 1, text: "nube" }, { id: 2, text: "nueva" }] } }, ["tasks"], keys);
  assert.deepEqual(JSON.parse(result.changes[0].value), [{ id: 1, text: "local" }, { id: 2, text: "nueva" }]);
  assert.deepEqual(result.added, { tasks: 1 });
});
test("cloud knowledge arrives pending review", () => {
  const cloud = { categories: { knowledge: [{ id: "x", reviewStatus: "approved", reviewRequired: false }] } };
  const [item] = JSON.parse(plan(storage({}), cloud, ["knowledge"], keys).changes[0].value);
  assert.equal(item.reviewStatus, "pending_review");
  assert.equal(item.reviewRequired, true);
});
test("never imports agents, and nothing new means no writes", () => {
  const cloud = { categories: { agents: [{ id: 1 }], tasks: [] } };
  assert.deepEqual(plan(storage({}), cloud, ["agents", "tasks"], keys).changes, []);
});

test("re-importing knowledge without an id never duplicates records or overwrites review", () => {
  const cloud = { categories: { knowledge: [{ title: "Nota", body: "Contenido", reviewStatus: "approved", reviewRequired: false }] } };
  const first = plan(storage({}), cloud, ["knowledge"], keys);
  const local = JSON.parse(first.changes[0].value);
  assert.equal(local.length, 1);
  assert.equal(local[0].reviewStatus, "pending_review");
  local[0].reviewStatus = "approved";
  local[0].reviewRequired = false;
  // Object field order and the three rewritten review fields must not affect identity.
  const same = { categories: { knowledge: [{ reviewRequired: true, body: "Contenido", title: "Nota", autoApplied: false }] } };
  assert.deepEqual(plan(storage({k: JSON.stringify(local)}), same, ["knowledge"], keys).changes, []);
  assert.deepEqual(plan(storage({k: JSON.stringify(local)}), cloud, ["knowledge"], keys).changes, []);
});
test("different knowledge content is not collapsed when review metadata happens to match", () => {
  const cloud = { categories: { knowledge: [{ title: "A", body: "uno", reviewStatus: "approved" }, { title: "A", body: "dos", reviewStatus: "approved" }] } };
  assert.equal(plan(storage({}), cloud, ["knowledge"], keys).added.knowledge, 2);
});
test("review properties on other categories remain part of id-less record identity", () => {
  const cloud = { categories: { tasks: [{ text: "A", reviewStatus: "new" }] } };
  const local = storage({t: JSON.stringify([{ text: "A", reviewStatus: "old" }])});
  assert.equal(plan(local, cloud, ["tasks"], keys).added.tasks, 1);
});
