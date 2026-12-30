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
