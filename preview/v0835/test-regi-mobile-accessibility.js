"use strict";
const fs=require("node:fs");
const assert=require("node:assert/strict");
const html=fs.readFileSync("preview/v0835/index.html","utf8");
assert.match(html,/:focus-visible/,"keyboard focus must be visible");
assert.match(html,/min-height:\s*44px/,"interactive controls must meet minimum touch target height");
assert.match(html,/@media\s*\(prefers-reduced-motion:\s*reduce\)/,"reduced-motion preference must be respected");
assert.match(html,/outline-offset:\s*3px/,"focus indicator must be separated from controls");
console.log("REGI mobile accessibility checks passed");
