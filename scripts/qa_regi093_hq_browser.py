#!/usr/bin/env python3
"""REGI-093: independent isolated browser acceptance for HQ navigation.

Runs the urban context candidate in real Chromium; uses local static assets, one
synthetic local task, and a separate forced WebGL-unavailable browser context.
Normal WebGL is not mocked (CI SwiftShader software renderer). Observes browser
draw requests for coarse rendering metrics; not GPU/device benchmarking,
full WCAG assessment, physical Android acceptance or production evidence.
"""
from __future__ import annotations

import argparse
import contextlib
import functools
import http.server
import json
import os
from pathlib import Path
import threading
import time
from urllib.parse import urlparse

if not __debug__:
    raise RuntimeError("REGI-093 requires enabled assertions; do not use Python -O")
from playwright.sync_api import sync_playwright

BASE = "4f79104e40a9b8dfbbd4edf3cc2975b21ed58e14"
VIEW = "#sede3d"
HOST = VIEW + " .regi-grand-atrium"
ART = VIEW + " .regi-hq-art"
SELECT = "#regi-hq-department"
PANEL = VIEW + " .regi-const-panel"
CANVAS = "#regi-tower-3d"
ROOM_LABEL = "#regi-hq-focused-room"
STATUS = "#regi3dStatus"
TASK = "QA093 tarea ficticia de revisión"
APP_PREFIX = "/preview/v0835/"
VENDOR = APP_PREFIX + "vendor/three-regi-0.187.0.js"
TOWER = APP_PREFIX + "regi-tower-3d.js"
FIXTURE = r"""
(() => {
  // The only local record is explicitly synthetic; never seed credentials.
  localStorage.setItem('peluc_jarvis_tasks_v03', JSON.stringify([{
    id:'QA093-FIXTURE', text:'QA093 tarea ficticia de revisión',
    title:'QA093 tarea ficticia de revisión', department:'D01',
    departmentId:'D01', status:'Pendiente'
  }]));
  localStorage.setItem('peluc_jarvis_agents_v05','[]');
  let drawCalls=0, captureAttempts=0, instancedCalls=0;
  // Observe calls to genuine browser draw methods without replacing rendering.
  const seen=new Set();
  for(const name of ['WebGLRenderingContext','WebGL2RenderingContext']) {
    const proto=window[name]?.prototype;
    if(!proto||seen.has(proto))continue;
    seen.add(proto);
    for(const method of ['drawArrays','drawElements','drawArraysInstanced','drawElementsInstanced','drawRangeElements']) {
      const original=Object.getOwnPropertyDescriptor(proto,method)?.value;
      if(typeof original!=='function')continue;
      Object.defineProperty(proto,method,{configurable:true,writable:true,value:function(...args){
        if(this.canvas?.id==='regi-tower-3d'){drawCalls++;if(method.endsWith('Instanced'))instancedCalls++;}
        return original.apply(this,args);
      }});
    }
  }
  if(navigator.mediaDevices)Object.defineProperty(navigator.mediaDevices,'getUserMedia',{
    value:()=>{captureAttempts++;return Promise.reject(new Error('QA093 no hardware capture'));},configurable:true
  });
  window.__qa093Counts=()=>({drawCalls,captureAttempts,instancedCalls});
})();
"""
FALLBACK_FIXTURE = r"""
Object.defineProperty(window,'WebGLRenderingContext',{value:undefined,configurable:true});
Object.defineProperty(window,'WebGL2RenderingContext',{value:undefined,configurable:true});
"""

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


@contextlib.contextmanager
def serve(root):
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(root)))
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{srv.server_port}"
    finally:
        srv.shutdown()
        srv.server_close()
        thread.join()


class HQ:
    def __init__(self, page, departments, loaded, mobile, reduced):
        self.p, self.departments = page, departments
        self.loaded, self.mobile, self.reduced = loaded, mobile, reduced
        self.sel = page.locator(SELECT)
        self.panel = page.locator(PANEL)
        self.metrics = {"rooms_selected_directory": 0, "rooms_selected_3d": 0,
                        "floors_selected_3d": 0, "software_renderer": True}

    def open(self, origin):
        started = time.monotonic()
        self.p.goto(origin + APP_PREFIX + "index.html", wait_until="load")
        self.p.locator('#nav button[data-view="sede3d"]').click()
        self.p.locator(VIEW).wait_for(state="visible")
        self.p.wait_for_function(
            "document.querySelector('#regi-hq-department')?.options.length===42")
        self.p.locator(ART).scroll_into_view_if_needed()
        self.p.wait_for_function(
            "document.querySelector('#sede3d .regi-hq-art')?.naturalWidth>0")
        self.metrics["initial_art_and_directory_ms"] = round((time.monotonic()-started)*1000)

    def test_art(self):
        assert self.p.locator(ART).is_visible(), "architectural artwork not visible"
        assert not self.p.locator(CANVAS).is_visible(), "3D canvas shown before explicit request"
        assert not self.p.locator(ROOM_LABEL).is_visible()
        assert self.p.locator("#regiHQArt").get_attribute("aria-pressed") == "true"
        assert self.p.locator("#regiHQExplore").get_attribute("aria-pressed") == "false"
        assert "VISTA ARQUITECTURA" in self.p.locator(STATUS).inner_text()
        assert "ILUSTRACIÓN DE DISEÑO" in self.p.locator(STATUS).inner_text()
        assert self.p.locator(ART).get_attribute("src") == "./regi-hq-tower-v2.webp"
        assert self.p.locator(ART).get_attribute("alt"), "art alternative text is absent"
        assert self.p.locator(STATUS).get_attribute("role") == "status"
        assert TOWER not in self.loaded and VENDOR not in self.loaded, "3D loaded before consent"
        self.metrics["art_natural_px"] = self.p.locator(ART).evaluate(
            "(el)=>[el.naturalWidth,el.naturalHeight]")

    def test_static_modes(self):
        for label,button,src in (("VISTA CAMPUS","#regiHQCampus","./regi-hq-static-campus.webp"),
                ("VISTA TORRE REAL","#regiHQTower","./regi-hq-static-tower.webp"),
                ("VISTA ARQUITECTURA","#regiHQArt","./regi-hq-tower-v2.webp")):
            self.p.locator(button).click()
            self.p.wait_for_function("(src)=>{const a=document.querySelector('#sede3d .regi-hq-art');return a.getAttribute('src')===src&&a.complete&&a.naturalWidth===(src.includes('tower-v2')?1122:1089)}",arg=src)
            assert label in self.p.locator(STATUS).inner_text()
            assert self.p.locator(button).get_attribute("aria-pressed")=="true"
            assert self.p.locator(VIEW+" .regi-hq-navigation button[aria-pressed=true]").count()==1
            assert not self.p.locator(CANVAS).is_visible()
            assert TOWER not in self.loaded and VENDOR not in self.loaded
        self.metrics["three_static_modes_loaded"]=True

    def test_directory(self):
        data = self.sel.locator("option").evaluate_all(
            "(nodes)=>nodes.map(n=>({id:n.value,label:n.textContent}))")
        assert [x["id"] for x in data] == [d["id"] for d in self.departments]
        assert len(set(x["id"] for x in data)) == 42
        assert self.sel.get_attribute("aria-label") == "Departamento de la sede"
        details = self.sel.locator("xpath=following-sibling::div[1]")
        assert details.get_attribute("aria-live") == "polite"
        for i, d in enumerate(self.departments):
            floor, room = i//7+1, i%7+1
            assert data[i]["label"].startswith(f"P{floor} · {d['name']}")
            self.sel.select_option(d["id"])
            assert self.sel.input_value() == d["id"]
            body = details.inner_text()
            assert f"Planta {floor} · Sala {room}" in body, (d["id"], body[:120])
            assert "Sin evidencia consultada" in body, f"cloud evidence invented for {d['id']}"
            self.metrics["rooms_selected_directory"] += 1
        self.sel.select_option("D01")
        fixture_present = TASK in details.inner_text()
        assert fixture_present, "synthetic local task is not shown"
        self.sel.select_option("D02")
        assert TASK not in details.inner_text(), "fake local task leaked to another department"
        self.metrics["fixture_task_in_correct_department"] = True

    def test_keyboard_and_layout(self):
        self.sel.select_option("D01")
        self.sel.focus()
        assert self.sel.evaluate("(el)=>document.activeElement===el"), "directory cannot receive focus"
        # This is native keyboard behavior on desktop, not physical Android.
        if not self.mobile:
            self.sel.press("ArrowDown")
            assert self.sel.input_value() == "D02", "native directory keyboard change failed"
        taps = self.p.locator(VIEW + " .regi-hq-navigation button").evaluate_all(
            "(nodes)=>nodes.map(n=>({label:n.innerText,w:n.getBoundingClientRect().width,h:n.getBoundingClientRect().height}))")
        expected_labels={"Vista arquitectónica","Vista torre real","Vista campus","Explorar en 3D","Encuadrar sede"}
        assert len(taps) == 5 and {b["label"] for b in taps} == expected_labels, taps
        assert all(b["w"] >= 44 and b["h"] >= 44 for b in taps), taps
        layout = self.p.evaluate("""()=> {
          const viewport=document.documentElement.clientWidth;
          const selectors=['#sede3d','.regi-hq-navigation','.regi-grand-atrium','#regi-hq-department'];
          return {viewport,documentScrollWidth:document.documentElement.scrollWidth,
                  rects:selectors.map(s=>{const r=document.querySelector(s).getBoundingClientRect();
                    return {selector:s,left:r.left,right:r.right,width:r.width};})};
        }""")
        self.metrics["layout"] = layout
        assert all(r["left"] >= -2 and r["right"] <= layout["viewport"]+2 for r in layout["rects"]), layout
        self.metrics["mode_button_css_sizes"] = taps

    def _frame_wait(self, predicate, phase):
        # Diagnose both unchanged waits separately: no retry, timeout increase,
        # scrolling workaround or dropped assertion. Capture only layout facts.
        try:
            self.p.wait_for_function(predicate)
        except Exception:
            rects=self.p.evaluate("""()=>{const nav=document.querySelector('#nav'),scene=document.querySelector('#regiHQScene'),frame=document.querySelector('#regiHQFrame');
              const rect=e=>{const r=e.getBoundingClientRect();return {top:r.top,bottom:r.bottom,width:r.width,height:r.height}};
              return {nav:rect(nav),scene:rect(scene),frame:rect(frame),scrollY,viewport:innerHeight,
                documentHeight:document.documentElement.scrollHeight,navPosition:getComputedStyle(nav).position,
                navOffset:getComputedStyle(document.querySelector('#sede3d')).getPropertyValue('--regi-hq-nav-offset'),
                focused:document.activeElement?.id||document.activeElement?.tagName};}""")
            self.metrics["frame_wait_failed_"+phase]=rects
            print("FRAME_WAIT_FAILED "+phase+" "+json.dumps(rects),flush=True)
            raise

    def frame_scene(self, *, demonstrate=False):
        frame=self.p.locator("#regiHQFrame")
        if demonstrate:
            # Reproduce manual alignment to y=0, where sticky nav physically covers
            # the scene. The real fix is opt-in framing, not hiding nav.
            self.p.locator(HOST).evaluate("(el)=>window.scrollTo({top:window.scrollY+el.getBoundingClientRect().top,behavior:'instant'})")
            self._frame_wait(
                "()=>{const n=document.querySelector('#nav').getBoundingClientRect(),s=document.querySelector('#regiHQScene').getBoundingClientRect();return s.top<n.bottom&&s.bottom>n.top}","static_demonstration")
        if not self.mobile:
            frame.focus()
            frame.press("Enter")
        else:
            frame.click()
        self._frame_wait(
            "()=>{const n=document.querySelector('#nav').getBoundingClientRect(),s=document.querySelector('#regiHQScene').getBoundingClientRect();return s.top>=n.bottom+9&&s.top<innerHeight}",
            "static_framing" if demonstrate else "interactive_framing")
        r=self.p.evaluate("""()=>{const n=document.querySelector('#nav'),s=document.querySelector('#regiHQScene'),a=n.getBoundingClientRect(),b=s.getBoundingClientRect();return {navTop:a.top,navBottom:a.bottom,navHeight:a.height,sceneTop:b.top,sceneBottom:b.bottom,viewport:innerHeight,navPosition:getComputedStyle(n).position,navVisible:getComputedStyle(n).visibility,focus:document.activeElement===s}}""")
        assert r["navPosition"]=="sticky" and r["navVisible"]=="visible" and r["focus"],r
        assert r["sceneTop"]>=r["navBottom"]+9,r
        assert r["sceneBottom"]<=r["viewport"]+2,r
        self.metrics["frame_"+("static" if demonstrate else "interactive")]=r
        return r

    def test_sticky_navigation_framing(self):
        self.frame_scene(demonstrate=True)
        assert not self.p.locator(CANVAS).is_visible()

    def explore(self):
        started = time.monotonic()
        self.p.locator("#regiHQExplore").click()
        self.p.locator(HOST + ".regi-3d-ready").wait_for(state="visible", timeout=25000)
        self.p.locator(CANVAS).wait_for(state="visible")
        self.frame_scene()
        self.p.wait_for_function("window.__qa093Counts().drawCalls>0", timeout=25000)
        self.p.wait_for_function(
            "document.querySelector('#sede3d .regi-const-panel')?.innerText.includes('42 departamentos')")
        assert self.p.locator("#regiHQExplore").get_attribute("aria-pressed") == "true"
        assert self.p.locator("#regiHQArt").get_attribute("aria-pressed") == "false"
        assert not self.p.locator(ART).is_visible()
        assert "3D REAL" in self.p.locator(STATUS).inner_text()
        assert TOWER in self.loaded and VENDOR in self.loaded
        assert self.p.locator(CANVAS).get_attribute("aria-describedby") == "regi-hq-access-help"
        assert self.panel.get_attribute("aria-live") == "polite"
        assert "6 plantas de 7 salas" in self.panel.inner_text()
        assert "Campus exterior ilustrativo: jardines y paseos" in self.panel.inner_text()
        assert "Entorno urbano ilustrativo, sin áreas operativas adicionales" in self.panel.inner_text()
        self.metrics["request_to_first_draw_ms"] = round((time.monotonic()-started)*1000)
        self.metrics["webgl_draw_observed"] = True
        self.metrics["draw_calls_after_open"] = self.draws()
        self.p.wait_for_function("window.__qa093Counts().instancedCalls>0",timeout=20000)
        self.metrics["instanced_draw_calls_observed"] = self.p.evaluate("window.__qa093Counts().instancedCalls")
        # Screenshots are actual browser renders, not generated concept art.
        screenshot_dir = os.environ.get("HQ_SCREENSHOTS")
        if screenshot_dir:
            dest=Path(screenshot_dir)
            dest.mkdir(parents=True,exist_ok=True)
            self.p.locator(CANVAS).screenshot(style="header,nav,.regi-hq-status{visibility:hidden!important}",path=str(dest/("mobile.png" if self.mobile else "desktop.png")))

    def draws(self):
        return self.p.evaluate("window.__qa093Counts().drawCalls")

    def settle_pending_frame(self):
        # Wait for the browser to present three animation-frame boundaries after
        # input/scroll. IntersectionObserver may invalidate once after navigation;
        # OrbitControls may emit one final change. This is a fixed drain, not a
        # retry-until-pass loop. A hung RAF fails in at most 5 seconds.
        self.p.evaluate("""()=>new Promise((resolve,reject)=>{
          let remaining=3;
          const timer=setTimeout(()=>reject(new Error('RAF drain timed out')),5000);
          const step=()=>{if(--remaining===0){clearTimeout(timer);resolve();}else requestAnimationFrame(step)};
          requestAnimationFrame(step);
        })""")
        self.p.wait_for_timeout(650)

    def restore_motion_after_failure(self):
        # Keep a failed phase failed, while preventing subsequent unrelated
        # phases from waiting for a button whose label changed in the failure.
        if self.reduced or not self.panel.is_visible():
            return
        resume=self.panel.get_by_role("button",name="Reanudar movimiento",exact=True)
        if resume.is_visible():
            resume.click(timeout=3000)

    def test_floors(self):
        for floor in range(1,7):
            button = self.panel.get_by_role("button", name=f"Planta {floor}", exact=True)
            button.click()
            assert button.get_attribute("aria-pressed") == "true"
            assert self.panel.locator(".regi-hq-view-buttons button[aria-pressed=true]").count() == 1
            self.metrics["floors_selected_3d"] += 1
        self.panel.get_by_role("button",name="Torre completa",exact=True).click()
        assert self.panel.get_by_role("button",name="Torre completa",exact=True).get_attribute("aria-pressed") == "true"

    def test_overview_modes(self):
        for label in ("Campus panorámico","Torre completa","Campus panorámico"):
            button=self.panel.get_by_role("button",name=label,exact=True)
            assert button.bounding_box()["height"]>=44
            before=self.draws()
            button.click()
            assert button.get_attribute("aria-pressed")=="true"
            assert self.panel.locator(".regi-hq-view-buttons button[aria-pressed=true]").count()==1
            # Mobile controls are below the canvas; offscreen rendering is intentionally suspended.
            self.p.locator(CANVAS).scroll_into_view_if_needed()
            self.p.wait_for_function("(before)=>window.__qa093Counts().drawCalls>before",arg=before,timeout=20000)
            screenshot_dir=os.environ.get("HQ_SCREENSHOTS")
            if screenshot_dir:
                self.p.locator(CANVAS).screenshot(style="header,nav,.regi-hq-status{visibility:hidden!important}",path=str(Path(screenshot_dir)/(
                    ("mobile" if self.mobile else "desktop")+("-campus.png" if label=="Campus panorámico" else "-tower.png"))))
        self.metrics["both_overview_modes_drawn"]=True

    def test_brain_detail(self):
        # The sixth floor exposes the actual crown and cortex. Capture real
        # software-WebGL output, not the approved conceptual illustration.
        if not self.reduced:
            self.panel.get_by_role("button",name="Pausar movimiento",exact=True).click()
        before=self.draws()
        self.panel.get_by_role("button",name="Planta 6",exact=True).click()
        self.frame_scene()
        self.p.wait_for_function("(before)=>window.__qa093Counts().drawCalls>before",arg=before,timeout=20000)
        assert self.panel.get_by_role("button",name="Planta 6",exact=True).get_attribute("aria-pressed")=="true"
        assert "decorativos" in self.panel.inner_text()
        self.settle_pending_frame()
        idle=self.draws();self.p.wait_for_timeout(800)
        assert self.draws()==idle, "Crown detail must remain static while paused"
        self.metrics["brain_detail_static_draw_delta"]=0
        screenshot_dir=os.environ.get("HQ_SCREENSHOTS")
        if screenshot_dir:
            self.p.locator(CANVAS).screenshot(style="header,nav,.regi-hq-status{visibility:hidden!important}",path=str(Path(screenshot_dir)/("mobile-brain.png" if self.mobile else "desktop-brain.png")))
        if not self.reduced:
            self.panel.get_by_role("button",name="Reanudar movimiento",exact=True).click()
        self.panel.get_by_role("button",name="Campus panorámico",exact=True).click()

    def test_interior_detail(self):
        assert "biblioteca son ilustrativos" in self.panel.inner_text(), "decorative interiors must be explicitly identified"
        if not self.reduced:
            self.panel.get_by_role("button",name="Pausar movimiento",exact=True).click()
        before=self.draws()
        self.panel.get_by_role("button",name="Planta 3",exact=True).click()
        self.frame_scene()
        self.p.wait_for_function("(before)=>window.__qa093Counts().drawCalls>before",arg=before,timeout=20000)
        assert self.panel.get_by_role("button",name="Planta 3",exact=True).get_attribute("aria-pressed")=="true"
        self.settle_pending_frame();idle=self.draws();self.p.wait_for_timeout(800)
        assert self.draws()==idle
        self.metrics["interior_detail_static_draw_delta"]=0
        screenshot_dir=os.environ.get("HQ_SCREENSHOTS")
        if screenshot_dir:
            self.p.locator(CANVAS).screenshot(style="header,nav,.regi-hq-status{visibility:hidden!important}",path=str(Path(screenshot_dir)/("mobile-interiors.png" if self.mobile else "desktop-interiors.png")))
        # D17 is the library-style suite in floor 3; its identity remains the actual catalog department.
        self.sel.select_option("D17")
        before=self.draws()
        self.panel.get_by_role("button",name="Enfocar sala seleccionada",exact=True).click()
        self.frame_scene()
        self.p.wait_for_function("(before)=>window.__qa093Counts().drawCalls>before",arg=before,timeout=20000)
        assert self.panel.get_attribute("data-regi-camera-focus")=="D17"
        self.settle_pending_frame();idle=self.draws();self.p.wait_for_timeout(800)
        assert self.draws()==idle
        self.metrics["library_focus_static_draw_delta"]=0
        if screenshot_dir:
            self.p.locator(HOST).screenshot(style="header,nav,.regi-hq-status{visibility:hidden!important}",path=str(Path(screenshot_dir)/("mobile-library.png" if self.mobile else "desktop-library.png")))
        self.panel.get_by_role("button",name="Volver al encuadre de planta",exact=True).click()
        if not self.reduced:
            self.panel.get_by_role("button",name="Reanudar movimiento",exact=True).click()
        self.panel.get_by_role("button",name="Campus panorámico",exact=True).click()

    def test_all_rooms_connected(self):
        for i, d in enumerate(self.departments):
            floor, room = i//7+1, i%7+1
            self.sel.select_option(d["id"])
            assert self.panel.locator("strong").inner_text() == d["name"], d["id"]
            assert f"Planta {floor} · Sala {room}" in self.panel.inner_text(), d["id"]
            assert self.panel.get_by_role("button",name=f"Planta {floor}",exact=True).get_attribute("aria-pressed") == "true", d["id"]
            assert "Sin ejecución reciente verificada." in self.panel.inner_text(), d["id"]
            self.metrics["rooms_selected_3d"] += 1
        # Reverse event bridge is explicitly synthetic; no claim of raycast/device acceptance.
        self.p.evaluate("""()=>window.dispatchEvent(new CustomEvent('regi:hq-selected',
            {detail:{id:'D01',source:'3d'}}))""")
        assert self.sel.input_value() == "D01"
        self.metrics["reverse_selection_event_simulated"] = True

    def test_motion(self):
        if self.reduced:
            button = self.panel.get_by_role("button",name="Movimiento reducido del sistema",exact=True)
            assert button.is_disabled()
            assert button.get_attribute("aria-pressed") == "true"
            assert self.p.evaluate("matchMedia('(prefers-reduced-motion: reduce)').matches")
        else:
            button = self.panel.get_by_role("button",name="Pausar movimiento",exact=True)
            button.click()
            reanudar = self.panel.get_by_role("button",name="Reanudar movimiento",exact=True)
            assert reanudar.get_attribute("aria-pressed") == "true"
            reanudar.click()
            assert self.panel.get_by_role("button",name="Pausar movimiento",exact=True).get_attribute("aria-pressed") == "false"
        self.metrics["motion_control_reduced"] = self.reduced

    def test_render_budget_and_idle(self):
        self.p.locator(CANVAS).scroll_into_view_if_needed()
        before = self.draws()
        self.panel.get_by_role("button",name="Acercar",exact=True).click()
        self.p.locator(CANVAS).scroll_into_view_if_needed()
        self.p.wait_for_function("(before)=>window.__qa093Counts().drawCalls>before",arg=before,timeout=20000)
        ratios = self.p.locator(CANVAS).evaluate(
            """(c)=>({cssW:c.clientWidth,cssH:c.clientHeight,width:c.width,height:c.height,
                       ratio:c.width/c.clientWidth,devicePixelRatio:devicePixelRatio})""")
        cap = 1.45 if ratios["cssW"] < 620 else 1.80
        assert ratios["cssW"]>0 and ratios["cssH"]>0 and 1-0.01 <= ratios["ratio"] <= cap+0.02, ratios
        self.metrics["canvas_backing_store"] = ratios
        self.p.wait_for_timeout(500)
        self.metrics["draw_calls_observed_500ms"] = self.draws()-before
        self.p.locator("#regiHQArt").click()
        assert self.p.locator(ART).is_visible() and not self.p.locator(CANVAS).is_visible()
        assert self.p.locator("#regiHQArt").get_attribute("aria-pressed") == "true"
        assert not self.panel.is_visible()
        self.p.wait_for_timeout(250)
        count = self.draws()
        self.p.wait_for_timeout(400)
        after = self.draws()
        self.metrics["draw_calls_art_idle_400ms"] = after-count
        assert after == count, "3D draws continue in illustration mode"
        self.p.locator("#regiHQExplore").click()
        self.p.locator(CANVAS).wait_for(state="visible")
        self.p.locator(CANVAS).scroll_into_view_if_needed()
        self.p.wait_for_function("(count)=>window.__qa093Counts().drawCalls>count",arg=count,timeout=20000)

    def test_static_idle_and_redraw(self):
        canvas=self.p.locator(CANVAS)
        canvas.scroll_into_view_if_needed()
        if not self.reduced:
            self.panel.get_by_role("button",name="Pausar movimiento",exact=True).click()
        def idle(label):
            canvas.scroll_into_view_if_needed()
            self.settle_pending_frame()
            before=self.draws()
            self.p.wait_for_timeout(800)
            after=self.draws()
            self.metrics[label]=after-before
            assert after==before, "static scene kept drawing with no interaction"
        def redraw(action):
            before=self.draws()
            action()
            canvas.scroll_into_view_if_needed()
            self.p.wait_for_function("(before)=>window.__qa093Counts().drawCalls>before",arg=before,timeout=20000)
        idle("static_idle_draw_calls_800ms")
        redraw(lambda:self.panel.get_by_role("button",name="Acercar",exact=True).click())
        idle("after_zoom_idle_draw_calls_800ms")
        redraw(lambda:self.panel.get_by_role("button",name="Planta 3",exact=True).click())
        idle("after_floor_idle_draw_calls_800ms")
        redraw(lambda:self.sel.select_option("D16"))
        idle("after_selection_idle_draw_calls_800ms")
        redraw(lambda:self.p.evaluate("window.dispatchEvent(new CustomEvent('regi:tasks-updated'))"))
        idle("after_data_idle_draw_calls_800ms")
        if not self.mobile:
            bounds=canvas.bounding_box()
            assert bounds
            x=bounds["x"]+bounds["width"]*.5
            y=max(80,min(self.p.viewport_size["height"]-80,bounds["y"]+bounds["height"]*.5))
            def drag():
                self.p.mouse.move(x,y)
                self.p.mouse.down()
                self.p.mouse.move(x+72,y+12,steps=6)
                self.p.mouse.up()
            redraw(drag)
            idle("after_drag_idle_draw_calls_800ms")
        if not self.reduced:
            redraw(lambda:self.panel.get_by_role("button",name="Reanudar movimiento",exact=True).click())
            before=self.draws()
            self.p.wait_for_function("(before)=>window.__qa093Counts().drawCalls>before",arg=before,timeout=20000)
            self.metrics["motion_resumed"]=True

    def test_room_focus_and_return(self):
        canvas=self.p.locator(CANVAS)
        if not self.reduced:
            self.panel.get_by_role("button",name="Pausar movimiento",exact=True).click()
        def idle(label):
            canvas.scroll_into_view_if_needed()
            self.settle_pending_frame()
            before=self.draws()
            self.p.wait_for_timeout(800)
            assert self.draws()==before, label
            self.metrics[label]=0
        def action_and_draw(button,keyboard=False):
            before=self.draws()
            if keyboard:
                button.focus()
                button.press("Enter")
                assert button.evaluate("(el)=>document.activeElement===el"), "focus lost on replacement"
            else:
                button.click()
            canvas.scroll_into_view_if_needed()
            self.p.wait_for_function("(before)=>window.__qa093Counts().drawCalls>before",arg=before,timeout=20000)
        label=self.p.locator(ROOM_LABEL)
        assert not label.is_visible()
        for id in ("D01","D16","D42"):
            self.sel.select_option(id)
            floor=(int(id[1:])-1)//7+1
            canvas.scroll_into_view_if_needed()
            self.p.wait_for_timeout(350)
            focus=self.panel.get_by_role("button",name="Enfocar sala seleccionada",exact=True)
            back=self.panel.get_by_role("button",name="Volver al encuadre de planta",exact=True)
            assert focus.bounding_box()["height"]>=44 and back.bounding_box()["height"]>=44
            action_and_draw(focus,not self.mobile)
            assert self.panel.get_attribute("data-regi-camera-focus")==id
            assert focus.get_attribute("aria-pressed")=="true"
            assert label.is_visible() and label.get_attribute("role")=="note"
            department=next(d for d in self.departments if d["id"]==id)
            assert label.inner_text()==id+" · "+department["name"]
            assert label.evaluate("(el)=>getComputedStyle(el).pointerEvents")=="none"
            box, scene=label.bounding_box(),canvas.bounding_box()
            assert box["x"]>=scene["x"] and box["y"]>=scene["y"]
            assert box["x"]+box["width"]<=scene["x"]+scene["width"]+.1
            assert box["y"]+box["height"]<=scene["y"]+scene["height"]+.1
            assert box["height"]<scene["height"]*.24
            assert label.evaluate("(el)=>el.scrollWidth<=el.clientWidth+1")
            assert self.sel.input_value()==id
            assert self.panel.get_by_role("button",name=f"Planta {floor}",exact=True).get_attribute("aria-pressed")=="true"
            if id=="D16" and os.environ.get("HQ_SCREENSHOTS"):
                self.frame_scene()
                assert label.is_visible()
                self.p.locator(HOST).screenshot(path=str(Path(os.environ["HQ_SCREENSHOTS"])/("mobile-focus.png" if self.mobile else "desktop-focus.png")),style="header,nav,#regi3dStatus{visibility:hidden!important}")
            idle("focus_"+id+"_idle")
            action_and_draw(back,not self.mobile)
            assert self.panel.get_attribute("data-regi-camera-focus")==""
            assert focus.get_attribute("aria-pressed")=="false"
            assert not label.is_visible() and label.text_content()==""
            assert self.sel.input_value()==id
            idle("return_"+id+"_idle")
        self.metrics["focused_rooms_tested"]=3
        self.sel.select_option("D16")
        action_and_draw(self.panel.get_by_role("button",name="Enfocar sala seleccionada",exact=True))
        self.sel.select_option("D17")
        assert self.panel.get_attribute("data-regi-camera-focus")==""
        assert self.sel.input_value()=="D17"
        assert not label.is_visible()
        action_and_draw(self.panel.get_by_role("button",name="Enfocar sala seleccionada",exact=True))
        self.panel.get_by_role("button",name="Cerrar",exact=True).click()
        assert not label.is_visible()
        self.sel.select_option("D16")
        action_and_draw(self.panel.get_by_role("button",name="Enfocar sala seleccionada",exact=True))
        self.p.locator("#regiHQArt").click()
        assert not label.is_visible()
        self.p.locator("#regiHQExplore").click()
        self.p.locator(CANVAS).wait_for(state="visible")
        assert not label.is_visible()
        if not self.reduced:
            self.panel.get_by_role("button",name="Reanudar movimiento",exact=True).click()

    def test_real_context_recovery(self):
        # The extension operates Chromium's real GL context, not a dispatched
        # DOM event. Keep this separate from the historical simulated phase.
        assert self.sel.locator("option").count()==42
        self.sel.select_option("D16")
        self.panel.get_by_role("button",name="Enfocar sala seleccionada",exact=True).click()
        assert self.p.locator(ROOM_LABEL).is_visible()
        capable=self.p.locator(CANVAS).evaluate("""c=>{
          const gl=c.getContext('webgl2');const ext=gl?.getExtension('WEBGL_lose_context');
          if(!gl||!ext||gl.isContextLost())return false;
          const state={gl,ext,lost:0,restored:0,trustedLost:false,trustedRestored:false};
          window.__qa093Loss=state;
          c.addEventListener('webglcontextlost',event=>{state.lost++;state.trustedLost=event.isTrusted},{once:true});
          c.addEventListener('webglcontextrestored',event=>{state.restored++;state.trustedRestored=event.isTrusted},{once:true});
          return true;
        }""")
        assert capable,"WEBGL_lose_context unavailable; genuine restoration not verified"
        self.p.evaluate("window.__qa093Loss.ext.loseContext()")
        self.p.wait_for_function("()=>{const s=window.__qa093Loss;return s.lost===1&&s.trustedLost&&s.gl.isContextLost()}",timeout=15000)
        assert not self.p.locator(CANVAS).is_visible() and not self.panel.is_visible()
        assert self.p.locator(ART).is_visible() and not self.p.locator(ROOM_LABEL).is_visible()
        assert self.sel.is_enabled() and "3D NO DISPONIBLE" in self.p.locator(STATUS).inner_text()
        self.settle_pending_frame()
        lost_draws=self.draws();self.p.wait_for_timeout(800);assert self.draws()==lost_draws
        self.metrics["real_lost_idle_draw_delta"]=0
        self.p.evaluate("window.__qa093Loss.ext.restoreContext()")
        self.p.wait_for_function("()=>{const s=window.__qa093Loss;return s.restored===1&&s.trustedRestored&&!s.gl.isContextLost()}",timeout=20000)
        # Restoration itself is not authorization to reopen the canvas.
        assert self.p.locator(ART).is_visible() and not self.p.locator(CANVAS).is_visible()
        self.settle_pending_frame()
        restored_draws=self.draws();self.p.wait_for_timeout(800);assert self.draws()==restored_draws
        self.metrics["real_restored_hidden_idle_draw_delta"]=0
        self.p.locator("#regiHQExplore").click()
        self.p.locator(CANVAS).wait_for(state="visible",timeout=12000)
        self.frame_scene()
        self.p.wait_for_function("(before)=>window.__qa093Counts().drawCalls>before",arg=restored_draws,timeout=20000)
        # Verified all rooms reconnect to their proper floors after the actual GL restoration.
        self.test_all_rooms_connected()
        for floor in range(1,7):
            self.panel.get_by_role("button",name=f"Planta {floor}",exact=True).click()
            self.p.locator(CANVAS).scroll_into_view_if_needed()
            assert self.panel.get_by_role("button",name=f"Planta {floor}",exact=True).get_attribute("aria-pressed")=="true"
        self.sel.select_option("D42")
        before=self.draws();self.panel.get_by_role("button",name="Enfocar sala seleccionada",exact=True).click()
        self.frame_scene()
        self.p.wait_for_function("(before)=>window.__qa093Counts().drawCalls>before",arg=before,timeout=20000)
        assert self.panel.get_attribute("data-regi-camera-focus")=="D42"
        assert self.p.locator(ROOM_LABEL).is_visible()
        self.settle_pending_frame()
        idle=self.draws();self.p.wait_for_timeout(800);assert self.draws()==idle
        self.metrics["real_reopened_idle_draw_delta"]=0
        self.metrics["real_context_recovered"]=True

    def test_simulated_context_loss(self):
        self.sel.select_option("D16")
        self.panel.get_by_role("button",name="Enfocar sala seleccionada",exact=True).click()
        assert self.p.locator(ROOM_LABEL).is_visible()
        self.p.locator(CANVAS).dispatch_event("webglcontextlost",{"cancelable":True})
        self.p.locator(ART).wait_for(state="visible")
        assert not self.p.locator(CANVAS).is_visible() and not self.panel.is_visible()
        assert "3D NO DISPONIBLE" in self.p.locator(STATUS).inner_text()
        assert not self.p.locator(ROOM_LABEL).is_visible()
        assert self.sel.is_enabled()
        self.metrics["context_loss_event_simulated"] = True

    def test_no_webgl(self):
        self.p.locator("#regiHQExplore").click()
        self.p.wait_for_function(
            "document.querySelector('#regi3dStatus')?.innerText.includes('3D NO DISPONIBLE')")
        assert self.p.locator(ART).is_visible() and not self.p.locator(CANVAS).is_visible()
        assert self.p.locator("#regiHQArt").get_attribute("aria-pressed") == "true"
        assert self.p.locator("#regiHQExplore").get_attribute("aria-pressed") == "false"
        assert self.sel.is_enabled() and self.sel.locator("option").count() == 42
        assert self.draws() == 0
        assert not self.p.locator(ROOM_LABEL).is_visible()
        self.metrics["forced_webgl_unavailable"] = True


def run(root, chromium):
    app = root / "preview/v0835/index.html"
    assert app.is_file(), "candidate HTML missing"
    departments = json.loads((app.parent/"regi-org-catalog-v1.json").read_text(encoding="utf-8"))["departments"]
    assert len(departments) == len({d["id"] for d in departments}) == 42
    results, denied, page_errors, metrics = [], [], [], {}

    def record(label, phase, func):
        try:
            func()
            results.append((label, phase, True))
            print(f"PASS [{label}] {phase}", flush=True)
            return True
        except Exception as exc:
            results.append((label, phase, False))
            print(f"FAIL [{label}] {phase}: {type(exc).__name__}: {exc}", flush=True)
            return False

    with serve(root) as origin, sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(chromium), headless=True,
            args=["--no-sandbox","--disable-background-networking","--disable-sync",
                  "--disable-component-update","--disable-default-apps","--no-first-run",
                  "--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader"])
        try:
            mobile = p.devices["Pixel 5"].copy()
            profiles = (
                ("desktop", {"viewport":{"width":1280,"height":850}}, False, False, False),
                ("mobile-emulated-reduced", mobile, True, True, False),
                ("mobile-emulated-no-WebGL", mobile, True, True, True),
                ("desktop-real-context-recovery", {"viewport":{"width":1280,"height":850}}, False, True, False),
            )
            if os.environ.get("HQ_SCREENSHOTS"):
                # Separate optional native-resolution capture, AFTER all 48 normal
                # phases. It uses reduced motion and the same isolated routing.
                profiles += (("desktop-hires-capture", {"viewport":{"width":1440,"height":1100},"device_scale_factor":1.5}, False, True, False),)
            for label, options, small, reduced, fallback in profiles:
                context = browser.new_context(**options, service_workers="block",permissions=[],
                    reduced_motion="reduce" if reduced else "no-preference")
                try:
                    context.add_init_script(FIXTURE + (FALLBACK_FIXTURE if fallback else ""))
                    loaded, errors = set(), []
                    def gate(route):
                        url = route.request.url
                        parsed = urlparse(url)
                        local = f"{parsed.scheme}://{parsed.netloc}" == origin
                        allowed = ((parsed.path.startswith(APP_PREFIX) or parsed.path.startswith("/governance/"))
                                   and route.request.method=="GET" and "/api/" not in parsed.path and "/mcp" not in parsed.path)
                        if local and allowed:
                            loaded.add(parsed.path)
                            route.continue_()
                        elif parsed.scheme in ("blob","data"):
                            route.continue_()
                        else:
                            denied.append((label,parsed.hostname,parsed.path));route.abort("blockedbyclient")
                    context.route("**/*",gate)
                    def block_ws(websocket):
                        denied.append((label,"websocket","blocked"))
                        websocket.close(code=1008,reason="QA093 forbids sockets")
                    context.route_web_socket("**/*",block_ws)
                    page = context.new_page()
                    page.set_default_timeout(12000)
                    page.on("pageerror",lambda e: errors.append(str(e)))
                    h = HQ(page, departments, loaded, small, reduced)
                    if label=="desktop-real-context-recovery":
                        original=os.environ.pop("HQ_SCREENSHOTS",None)
                        def real_context_acceptance():
                            h.open(origin);h.test_art();h.explore();h.test_real_context_recovery();assert_capture(page)
                            assert not errors,errors
                        try:
                            record(label,"real WEBGL_lose_context loss, restore, explicit reopening and idle",real_context_acceptance)
                            if errors:
                                record(label,"real recovery zero uncaught JS errors",lambda: (_ for _ in ()).throw(AssertionError(errors)))
                        finally:
                            if original is not None:os.environ["HQ_SCREENSHOTS"]=original
                        page_errors.extend(errors);metrics[label]=h.metrics
                        print("METRICS "+json.dumps({label:h.metrics},ensure_ascii=False),flush=True)
                        continue
                    if label=="desktop-hires-capture":
                        original=os.environ["HQ_SCREENSHOTS"]
                        destination=Path(original)/"highres-unverified"
                        os.environ["HQ_SCREENSHOTS"]=str(destination)
                        try:
                            h.open(origin);h.test_art();h.explore();h.test_overview_modes()
                            assert_capture(page)
                            assert not errors,errors
                            assert (destination/"desktop-tower.png").is_file() and (destination/"desktop-campus.png").is_file()
                            # PNGs retain native screenshot pixels, no resize or upscale.
                            import struct
                            dimensions={}
                            backing=page.locator(CANVAS).evaluate("(c)=>[c.width,c.height,devicePixelRatio]")
                            assert backing[2]==1.5,backing
                            for name in ("desktop-tower.png","desktop-campus.png"):
                                raw=(destination/name).read_bytes()
                                assert raw[:8]==b"\x89PNG\r\n\x1a\n"
                                width,height=struct.unpack(">II",raw[16:24])
                                assert width>=1089 and height>=1362,(width,height)
                                assert abs(width-backing[0])<=3 and abs(height-backing[1])<=3,(width,height,backing)
                                dimensions[name]=[width,height]
                            destination.rename(Path(original)/"highres-native")
                            metrics[label]={"capture_verified":True,"dimensions":dimensions,"canvas_backing_store":backing}
                        except Exception as exc:
                            metrics[label]={"capture_verified":False,"error":str(exc)}
                            print(f"OPTIONAL_CAPTURE_FAILED [{label}] {type(exc).__name__}: {exc}",flush=True)
                        finally:
                            os.environ["HQ_SCREENSHOTS"]=original
                        page_errors.extend(errors)
                        # Extra capture cannot conceal an application JS error.
                        if errors:
                            record(label,"optional capture zero uncaught JS errors",lambda: (_ for _ in ()).throw(AssertionError(errors)))
                        print("METRICS "+json.dumps({label:metrics[label]},ensure_ascii=False),flush=True)
                        continue
                    opened=record(label,"open local UI and art",lambda:h.open(origin))
                    if opened:
                        for phase, fn in [
                            ("art default and lazy 3D",h.test_art),
                            ("three correctly labelled static views without WebGL import",h.test_static_modes),
                            ("all 42 accessible directory selections",h.test_directory),
                            ("keyboard focus, mode touch targets and bounding boxes",h.test_keyboard_and_layout),
                            ("sticky navigation remains visible and scene frames below it",h.test_sticky_navigation_framing)]:
                            record(label,phase,fn)
                        if fallback:
                            record(label,"forced no-WebGL keeps 42 accessible rooms",h.test_no_webgl)
                        elif record(label,"explicit 3D with real software WebGL draws",h.explore):
                            for phase,fn in [
                                ("all six floor buttons + overview",h.test_floors),
                                ("two overview presets and actual redraw",h.test_overview_modes),
                                ("sixth-floor decorative brain detail rendered with zero idle redraw",h.test_brain_detail),
                                ("third-floor interiors rendered with zero idle redraw",h.test_interior_detail),
                                ("all 42 directory selections synchronize actual 3D panels",h.test_all_rooms_connected),
                                ("motion control and system reduced-motion preference",h.test_motion),
                                ("DPR cap, draw sampling and illustration idle/resume",h.test_render_budget_and_idle),
                                ("static idle and demand redraw for controls and data",h.test_static_idle_and_redraw),
                                ("explicit room focus and floor return; static idle preserved",h.test_room_focus_and_return),
                                ("simulated context loss fallback",h.test_simulated_context_loss)]:
                                if not record(label,phase,fn):
                                    try:
                                        h.restore_motion_after_failure()
                                    except Exception as recovery_error:
                                        print(f"RECOVERY [{label}] {type(recovery_error).__name__}: {recovery_error}",flush=True)
                        else:
                            # Missing dependent phases are a failed acceptance, never silent skips.
                            for phase in ("all six floor buttons + overview","two overview presets and actual redraw","sixth-floor decorative brain detail rendered with zero idle redraw","third-floor interiors rendered with zero idle redraw",
                                "all 42 directory selections synchronize actual 3D panels",
                                "motion control and system reduced-motion preference",
                                "DPR cap, draw sampling and illustration idle/resume",
                                "static idle and demand redraw for controls and data",
                                "explicit room focus and floor return; static idle preserved","simulated context loss fallback"):
                                results.append((label,phase,False))
                                print(f"FAIL [{label}] {phase}: 3D initialization not available",flush=True)
                        record(label,"no hardware capture requested",lambda:assert_capture(page))
                    else:
                        results.append((label,"dependent acceptance phases unavailable",False))
                    def no_page_errors():
                        assert not errors, f"Uncaught page errors: {errors}"
                    record(label,"zero uncaught page JS errors",no_page_errors)
                    page_errors.extend(errors)
                    metrics[label] = h.metrics
                    print("METRICS "+json.dumps({label:h.metrics},ensure_ascii=False),flush=True)
                finally:
                    context.close()
            def network_guard():
                assert not denied, f"Unexpected blocked connection attempt: {denied}"
            record("isolation","zero nonapproved application HTTP/WS/API attempts",network_guard)
            passed = sum(x[2] for x in results)
            failed = len(results)-passed
            summary={"base":BASE,"tested_commit":os.environ.get("GITHUB_SHA","local-unpushed"),
                "passed":passed,"failed":failed,"total":len(results),"chromium":browser.version,
                "network_requests_blocked":len(denied),"external_requests_allowed":0,
                "page_errors":len(page_errors),"physical_android":False,"physical_gpu":False,
                "production":False,"live_inference":False,"metrics":metrics,
                "failed_phases":[[a,b] for a,b,c in results if not c]}
            print("SUMMARY "+json.dumps(summary,ensure_ascii=False),flush=True)
            return 0 if failed==0 else 1
        finally:
            browser.close()


def assert_capture(page):
    assert page.evaluate("window.__qa093Counts().captureAttempts") == 0


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root",type=Path,default=Path("."))
    ap.add_argument("--chromium",type=Path,default=Path("/usr/bin/chromium"))
    args=ap.parse_args()
    raise SystemExit(run(args.root.resolve(),args.chromium.resolve()))
