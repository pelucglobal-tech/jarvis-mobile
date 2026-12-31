#!/usr/bin/env python3
"""Chromium verifies that only immutable public precache entries are retained."""
import contextlib
import functools
import http.server
import json
import os
from pathlib import Path
import re
import threading
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from qa_regi024_voice_browser import SPEECH_FIXTURE

if not __debug__:
    raise RuntimeError("REGI-037 requires assertions")
ROOT=Path(__file__).resolve().parents[1]
CACHE=re.search(r'const CACHE_NAME = "([^"]+)"',(ROOT/'preview/v0835/sw.js').read_text()).group(1)
FIXTURE='REGI037-synthetic-private-response'
@contextlib.contextmanager
def serve():
    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self,*_):pass
        def do_GET(self):
            if '__regi037_fixture__' in self.path or 'private_fixture=' in self.path or self.headers.get('Authorization') or self.headers.get('Range'):
                body=FIXTURE.encode()
                self.send_response(200);self.send_header('Content-Type','text/plain; charset=utf-8')
                self.send_header('Cache-Control','private, no-store');self.send_header('Content-Length',str(len(body)))
                self.end_headers();self.wfile.write(body);return
            super().do_GET()
    srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(ROOT)))
    thread=threading.Thread(target=srv.serve_forever,daemon=True);thread.start()
    try:yield f'http://127.0.0.1:{srv.server_port}'
    finally:srv.shutdown();srv.server_close();thread.join()

def run():
    report=[];rejected=[]
    with serve() as origin,sync_playwright() as p:
        browser=p.chromium.launch(headless=True,args=['--no-sandbox','--disable-background-networking','--disable-sync','--disable-component-update','--disable-default-apps','--no-first-run','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1'])
        base=origin+'/preview/v0835/'
        try:
            for label,options in [('desktop',{'viewport':{'width':1280,'height':850}}),('mobile-emulated',p.devices['Pixel 5'].copy())]:
                ctx=browser.new_context(**options,service_workers='allow',permissions=[])
                ctx.add_init_script(SPEECH_FIXTURE)
                errors=[]
                def guard(route):
                    req=route.request
                    if req.url.startswith(base) and req.method=='GET':route.continue_()
                    else:rejected.append((label,urlparse(req.url).hostname,urlparse(req.url).path));route.abort('blockedbyclient')
                ctx.route('**/*',guard)
                ctx.on('request',lambda r:rejected.append((label,'nonlocal',urlparse(r.url).hostname)) if r.url.startswith(('http://','https://')) and not r.url.startswith(base) else None)
                ctx.route_web_socket('**/*',lambda ws:(rejected.append((label,'websocket')),ws.close(code=1008)))
                page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
                page.goto(base+'index.html',wait_until='load')
                page.wait_for_function('navigator.serviceWorker.controller!==null',timeout=20000)
                def check(name,fn):
                    try:fn();report.append((label,name,True));print('PASS',label,name,flush=True)
                    except Exception as e:report.append((label,name,False));print('FAIL',label,name,type(e).__name__,str(e)[:400],flush=True)
                def keys():
                    return sorted(page.evaluate('async c=>(await (await caches.open(c)).keys()).map(r=>r.url)',CACHE))
                before=keys()
                icon=page.evaluate("async c=>(await (await caches.open(c)).match('./icon.svg')).text()",CACHE)
                def exact_assets():
                    core=re.search(r'const CORE = \[(.*?)\];',(ROOT/'preview/v0835/sw.js').read_text(),re.S).group(1)
                    assert before==sorted(base+x.removeprefix('./') for x in re.findall(r'"([^"]+)"',core))
                    assert icon==(ROOT/'preview/v0835/icon.svg').read_text()
                def fixture_fetch(url,headers={}):
                    result=page.evaluate("async ([u,h])=>{let r=await fetch(u,{headers:h,cache:'no-store'});return await r.text()}",[url,headers])
                    assert result==FIXTURE
                def arbitrary():
                    fixture_fetch('./__regi037_fixture__')
                    assert keys()==before
                def query():
                    fixture_fetch('./index.html?private_fixture=fictitious')
                    assert keys()==before
                def auth():
                    fixture_fetch('./icon.svg',{'Authorization':'Bearer fictitious-qa-only'})
                    assert keys()==before
                    assert page.evaluate("async c=>(await (await caches.open(c)).match('./icon.svg')).text()",CACHE)==icon
                def partial():
                    fixture_fetch('./icon.svg',{'Range':'bytes=0-3'})
                    assert keys()==before
                    assert page.evaluate("async c=>(await (await caches.open(c)).match('./icon.svg')).text()",CACHE)==icon
                def ordinary():
                    assert page.evaluate("async ()=> (await fetch('./icon.svg')).text()")==icon
                    assert keys()==before
                for name,fn in [('exact precache',exact_assets),('arbitrary response not cached',arbitrary),('private query not cached',query),('authorization response does not overwrite icon',auth),('range response does not overwrite icon',partial),('ordinary public asset remains exact',ordinary),('no JS errors',lambda:assert_empty(errors))]:check(name,fn)
                ctx.close()
            check('no unexpected network attempts',lambda:assert_empty(rejected))
            print('SUMMARY',json.dumps({'tested_commit':os.environ.get('GITHUB_SHA','local'),'passed':sum(v for _,_,v in report),'total':len(report),'live_external_requests':0,'chromium':browser.version,'unexpected_blocked_requests':len(rejected)}),flush=True)
            return 0 if all(v for _,_,v in report) else 1
        finally:browser.close()

def assert_empty(items):assert not items,items
if __name__=='__main__':raise SystemExit(run())
