#!/usr/bin/env python3
"""Real browser PWA acceptance on loopback only, with disposable synthetic data."""
import json
import contextlib
import functools
import http.server
import socket
import threading
import os
from pathlib import Path
import re
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from qa_regi024_voice_browser import SPEECH_FIXTURE

if not __debug__:
    raise RuntimeError("REGI-036 requires assertions")
ROOT = Path(__file__).resolve().parents[1]
CACHE = re.search(r'const CACHE_NAME = "([^"]+)"', (ROOT/'preview/v0835/sw.js').read_text()).group(1)
VERSION = CACHE.removeprefix('regi-mobile-v')
KEY = 'peluc_jarvis_tasks_v03'

@contextlib.contextmanager
def serve():
    state={'offline':False,'offline_connections':0}
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*_):
            pass
        def do_GET(self):
            if state['offline']:
                state['offline_connections']+=1
                try:self.connection.shutdown(socket.SHUT_RDWR)
                except OSError:pass
                self.close_connection=True
                return
            super().do_GET()
        def do_HEAD(self):
            if state['offline']:
                state['offline_connections']+=1
                try:self.connection.shutdown(socket.SHUT_RDWR)
                except OSError:pass
                self.close_connection=True
                return
            super().do_HEAD()
    server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT)))
    thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
    try:yield f'http://127.0.0.1:{server.server_port}',state
    finally:
        server.shutdown();server.server_close();thread.join()

def run():
    report, denied = [], []
    with serve() as (origin,server_state), sync_playwright() as p:
        browser = p.chromium.launch(headless=True,args=['--no-sandbox','--disable-background-networking',
            '--disable-sync','--disable-component-update','--disable-default-apps','--no-first-run',
            '--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'])
        base = origin+'/preview/v0835/'
        try:
            for label,options in [('desktop',{'viewport':{'width':1280,'height':850}}),('mobile-emulated',p.devices['Pixel 5'].copy())]:
                server_state['offline']=False
                ctx = browser.new_context(**options,service_workers='allow', permissions=[])
                ctx.add_init_script(SPEECH_FIXTURE)
                errors=[]
                def guard(route):
                    req=route.request
                    if req.url.startswith(base) and req.method=='GET':
                        route.continue_()
                    else:
                        denied.append((label,urlparse(req.url).hostname,urlparse(req.url).path,req.method))
                        route.abort('blockedbyclient')
                ctx.route('**/*',guard)
                ctx.route_web_socket('**/*',lambda ws:(denied.append((label,'websocket')),ws.close(code=1008)))
                # Record worker-initiated network requests as well as controlled page requests.
                def observe(req):
                    if req.url.startswith(('http://','https://')) and not req.url.startswith(base):
                        denied.append((label,'unexpected_network',urlparse(req.url).hostname,urlparse(req.url).path))
                ctx.on('request',observe)
                page=ctx.new_page();page.set_default_timeout(8000)
                page.on('pageerror',lambda e: errors.append(str(e)))
                page.goto(base+'index.html',wait_until='load')
                def check(name,fn):
                    try:
                        fn();report.append((label,name,True));print('PASS',label,name,flush=True)
                    except Exception as e:
                        report.append((label,name,False));print('FAIL',label,name,type(e).__name__,str(e)[:500],flush=True)
                def manifest():
                    m=page.evaluate("async ()=> (await fetch('./manifest.webmanifest')).json()")
                    assert m['start_url']=='./index.html?source=pwa' and m['scope']=='./' and m['display']=='standalone'
                    assert {'192x192','512x512'} <= {i['sizes'] for i in m['icons']}
                    for icon,size in [('icon-192.png',192),('icon-512.png',512)]:
                        dims=page.evaluate("""async icon=>{const img=new Image();img.src=icon;await img.decode();return [img.naturalWidth,img.naturalHeight]}""",icon)
                        assert dims==[size,size],dims
                    cdp=ctx.new_cdp_session(page)
                    result=cdp.send('Page.getAppManifest')
                    assert result.get('url')==base+'manifest.webmanifest',result
                    assert not result.get('errors'),result.get('errors')
                    try:
                        reasons=cdp.send('Page.getInstallabilityErrors').get('installabilityErrors',[])
                        print('INSTALLABILITY_DIAGNOSTIC',label,json.dumps(reasons),flush=True)
                    except Exception as exc:
                        print('INSTALLABILITY_DIAGNOSTIC_UNAVAILABLE',label,type(exc).__name__,flush=True)
                    cdp.detach()
                def activated():
                    page.wait_for_function("navigator.serviceWorker.controller!==null",timeout=20000)
                    assert page.evaluate("navigator.serviceWorker.controller.scriptURL")==base+'sw.js'
                    assert VERSION in page.title(),page.title()
                    names=page.evaluate('caches.keys()');assert CACHE in names,names
                def cached():
                    names=page.evaluate("async cache=> (await (await caches.open(cache)).keys()).map(r=>r.url)",CACHE)
                    core=re.search(r'const CORE = \[(.*?)\];',(ROOT/'preview/v0835/sw.js').read_text(),re.S).group(1)
                    core_names=re.findall(r'"([^"]+)"',core)
                    expected={base+n.removeprefix('./') for n in core_names}
                    # Explicit visual emblem is fetched by the first uncontrolled load.
                    expected.add(base+'peluc-emblem.webp.b64')
                    assert expected<=set(names),f'missing from first cache: {sorted(expected-set(names))}'
                def online_task():
                    page.locator('#nav button[data-view="tareas"]').click()
                    page.locator('#taskText').fill('QA REGI036 tarea online '+label)
                    page.locator('#taskSuccessCriteria').fill('Datos ficticios, verificar recarga local')
                    page.locator('button[onclick="addTask()"]').click()
                    assert any(t.get('text')=='QA REGI036 tarea online '+label for t in page.evaluate('(k)=>JSON.parse(localStorage.getItem(k)||"[]")',KEY))
                def offline_launch():
                    # Disable networking before navigating to the manifest start URL.
                    server_state['offline']=True
                    ctx.set_offline(True)
                    response=page.goto(base+'index.html?source=pwa',wait_until='load',timeout=20000)
                    assert response and response.ok and response.from_service_worker, f'navigation: {response.status if response else None}; service_worker={response.from_service_worker if response else None}; url={page.url}; title={page.title()}'
                    assert VERSION in page.title(),page.title()
                    # navigator.onLine can report an available network interface even while
                    # the origin is unreachable; prove the actual request cannot succeed.
                    print('OFFLINE_INTERFACE_DIAGNOSTIC',label,page.evaluate('navigator.onLine'),flush=True)
                    assert page.evaluate("async ()=>{try{await fetch('./__regi036_uncached_probe__?offline=1',{cache:'no-store'});return false;}catch(_){return true;}}"),'uncached network probe unexpectedly resolved'
                    page.wait_for_function('navigator.serviceWorker.controller!==null')
                    page.locator('#nav button[data-view="tareas"]').click()
                    assert page.locator('#taskList').get_by_text('QA REGI036 tarea online '+label,exact=True).is_visible(),'online task missing from offline UI'
                def offline_emblem():
                    page.wait_for_function("Array.from(document.querySelectorAll('.peluc-original-emblem')).some(e=>e.complete&&e.naturalWidth>0)",timeout=7000)
                def offline_task():
                    page.locator('#taskText').fill('QA REGI036 tarea offline '+label)
                    page.locator('#taskSuccessCriteria').fill('Datos ficticios sin conexión')
                    page.locator('button[onclick="addTask()"]').click()
                    page.locator('#taskList').get_by_text('QA REGI036 tarea offline '+label,exact=True).wait_for(state='visible')
                def offline_reload():
                    response=page.reload(wait_until='load',timeout=20000)
                    assert response and response.ok and response.from_service_worker, f'navigation: {response.status if response else None}; service_worker={response.from_service_worker if response else None}; url={page.url}; title={page.title()}'
                    page.locator('#nav button[data-view="tareas"]').click()
                    tasks=page.evaluate('(k)=>JSON.parse(localStorage.getItem(k)||"[]")',KEY)
                    names=[t.get('text') for t in tasks]
                    assert names.count('QA REGI036 tarea offline '+label)==1
                    assert names.count('QA REGI036 tarea online '+label)==1
                    assert not any('QA REGI036 tarea' in str(n) and not str(n).endswith(label) for n in names)
                    assert page.locator('#taskList').get_by_text('QA REGI036 tarea offline '+label,exact=True).is_visible()
                for name,fn in [('manifest and real PNG dimensions',manifest),('real activated worker and exact build',activated),
                    ('complete initial precache',cached),('online synthetic task',online_task),('offline manifest start URL and persisted task',offline_launch),
                    ('offline corporate emblem',offline_emblem),('offline local task creation',offline_task),('offline reload retains both tasks with isolation',offline_reload)]:
                    check(name,fn)
                check('no JS errors',lambda: assert_empty(errors))
                ctx.close()
            check('no unexpected network attempts',lambda:assert_empty(denied))
            print('SUMMARY',json.dumps({'tested_commit':os.environ.get('GITHUB_SHA','local'),'version':VERSION,
                'passed':sum(v for _,_,v in report),'total':len(report),'live_external_requests':0,'physical_installation':False,
                'chromium':browser.version,'unexpected_blocked_requests':len(denied),'refused_loopback_offline_requests':server_state['offline_connections']}),flush=True)
            return 0 if all(v for _,_,v in report) else 1
        finally:
            browser.close()

def assert_empty(items):
    assert not items,items

if __name__=='__main__':
    raise SystemExit(run())
