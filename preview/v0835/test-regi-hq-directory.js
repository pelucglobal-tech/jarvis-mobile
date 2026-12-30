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
  for(let i=0;i<42;i++){assert.equal(rows[i].floor,Math.floor(i/7)+1);assert.equal(rows[i].room,i%7+1);}
  assert.deepEqual(rows[0].pending, ["a", "b"]);
  assert.deepEqual(rows[1].pending, []);
});


test("directory exposes a keyboard selection and the 3D scene synchronizes both directions", () => {
  const fs = require("node:fs"), path = require("node:path");
  const directory = fs.readFileSync(path.join(__dirname,"regi-hq-directory.js"),"utf8");
  const tower = fs.readFileSync(path.join(__dirname,"regi-tower-3d.js"),"utf8");
  assert.match(directory,/make\("select"\)/);
  assert.match(directory,/source:"directory"/);
  assert.match(directory,/source === "3d"/);
  assert.match(tower,/source:"3d"/);
  assert.match(tower,/source !== "directory"/);
  assert.match(tower,/Pausar movimiento/);
  assert.match(tower,/controls\.autoRotate=!motionPaused/);
});
