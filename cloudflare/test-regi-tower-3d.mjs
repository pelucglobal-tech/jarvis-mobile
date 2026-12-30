import test from "node:test";
import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";

const source = await readFile(new URL("../preview/v0835/regi-tower-3d.js", import.meta.url), "utf8");

test("REGI tower caps rendering cost for mobile and integrated GPUs", () => {
  assert.match(source, /antialias:false/);
  assert.match(source, /powerPreference:'low-power'/);
  assert.match(source, /const dpr=Math\.min\(window\.devicePixelRatio\|\|1,width<620\?0\.85:1\.05\)/);
  assert.match(source, /renderer\.shadowMap\.enabled=false/);
  assert.match(source, /if\(now-lastFrameAt<33\)return/);
});

test("REGI tower pauses rendering when hidden and resumes when the 3D area is visible", () => {
  assert.match(source, /new ResizeObserver\(resize\)/);
  assert.match(source, /new IntersectionObserver\(/);
  assert.match(source, /document\.addEventListener\('visibilitychange'/);
  assert.match(source, /regi:sede-visible/);
  assert.match(source, /renderer\.setAnimationLoop\(frameActive\?render:null\)/);
});

test("REGI tower respects reduced-motion preference and recovers from WebGL context loss", () => {
  assert.match(source, /prefers-reduced-motion: reduce/);
  assert.match(source, /motionPaused=reducedMotion/);
  assert.match(source, /webglcontextlost/);
  assert.match(source, /webglcontextrestored/);
});

test("REGI tower keeps a non-WebGL architectural fallback", () => {
  assert.match(source, /if \(status\) status\.textContent = 'VISTA ARQUITECTÓNICA'/);
  assert.match(source, /canvas\.style\.display='none'/);
});

test("REGI tower disables ambient drone and core animation when reduced motion is requested", () => {
  assert.match(source, /if\(!reducedMotion&&!motionPaused\)\{\s*drones\.forEach/);
  assert.match(source, /Keep a static scene while rotation is paused or reduced motion is requested/);
  assert.match(source, /drone\.group\.position\.set\(Math\.sin\(drone\.phase\)/);
  assert.match(source, /core\.rotation\.y=t/);
  assert.match(source, /button\.disabled=reducedMotion/);
  assert.match(source, /controls\.autoRotate=!motionPaused/);
});
