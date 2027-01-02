#!/usr/bin/env python3
"""Real Chromium, simulated speech and mocked owner-session response only.
Everything except repository assets and fixed fixtures is blocked. No live web,
credentials, inference, physical mic, or accounts are used.
"""
import json
from pathlib import Path
import os
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright
from qa_regi024_voice_browser import serve, SPEECH_FIXTURE

if not __debug__:
    raise RuntimeError('Assertions required')
ROOT = Path(__file__).resolve().parents[1]
TOKEN = 'ficticio-qa-' + 'x'*40
PAGE = 'https://example.com/learn'
AUTH = 'https://regi-api.pelucglobal.workers.dev/api/auth/session'


def run():
    report=[]
    rejected=[]
    with serve(ROOT) as origin, sync_playwright() as p:
        browser=p.chromium.launch(headless=True,args=['--no-sandbox','--disable-background-networking','--disable-sync','--disable-component-update','--disable-default-apps','--no-first-run'])
        try:
            for label,options in [('desktop',{'viewport':{'width':1280,'height':850}}),('mobile-emulated',p.devices['Pixel 5'].copy())]:
                ctx=browser.new_context(**options,service_workers='block',permissions=[])
                ctx.add_init_script(SPEECH_FIXTURE)
                allowed={'auth':False,'navigation':False}; calls=[]; errors=[]
                def route_handler(route):
                    req=route.request; url=req.url
                    if url.startswith((origin+'/preview/v0835/',origin+'/governance/')) and req.method=='GET':
                        route.continue_()
                    elif url==AUTH and allowed['auth'] and req.method=='POST' and req.headers.get('authorization')=='Bearer '+TOKEN:
                        calls.append('mocked_auth');route.fulfill(status=200,headers={'Access-Control-Allow-Origin':origin},json={'ok':True,'accessToken':'fixture-session-'+'s'*40,'expiresIn':900})
                    elif url==AUTH and allowed['auth'] and req.method=='OPTIONS':
                        route.fulfill(status=204,headers={'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Methods':'POST, OPTIONS','Access-Control-Allow-Headers':'authorization, accept'})
                    elif url==PAGE and allowed['navigation'] and req.method=='GET' and req.is_navigation_request():
                        assert not req.headers.get('referer'), 'Unexpected Referer sent'
                        calls.append('mocked_navigation');route.fulfill(status=200,content_type='text/html',body='<html><head><title>Fixture only</title><link rel="icon" href="data:,"></head><p>No external traffic</p></html>')
                    else:
                        rejected.append((label,urlparse(url).hostname,urlparse(url).path,req.method));route.abort('blockedbyclient')
                ctx.route('**/*',route_handler)
                ctx.route_web_socket('**/*',lambda ws:(rejected.append((label,'websocket')),ws.close(code=1008)))
                page=ctx.new_page();page.on('pageerror',lambda e: errors.append(str(e)))
                page.goto(origin+'/preview/v0835/index.html',wait_until='load')
                # Existing 1.2s read-only agent-status startup timer must run
                # while the profile is unauthenticated, as it normally would.
                # Do not let this unrelated timer race the fictitious credential.
                page.wait_for_timeout(1800)
                page.locator('#nav button[data-view="hablar"]').click()
                command=page.locator('#command');reply=page.locator('#reply')
                panel=page.locator('#regiBrowserCommandPanel');dest=page.locator('#regiBrowserCommandDestination');op=page.locator('#regiBrowserCommandOpen');cancel=page.locator('#regiBrowserCommandCancel')
                def send(text):
                    command.fill(text);page.locator('#hablar button[onclick="runCommand()"]').click()
                def check(name,fn):
                    try:
                        fn();report.append((label,name,True));print('PASS',label,name,flush=True)
                    except Exception as e:
                        report.append((label,name,False));print('FAIL',label,name,type(e).__name__,str(e)[:300],flush=True)
                def unauth():
                    send('abre '+PAGE);assert not panel.is_visible();assert not calls
                    # Typed fake credential alone is NOT verified session.
                    page.locator('#regiOwnerTokenDisplay').evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("input",{bubbles:true}))}',TOKEN)
                    send('abre '+PAGE);assert not panel.is_visible();assert not calls
                def authenticate():
                    allowed['auth']=True
                    page.evaluate('getRegiAiSession(true)')
                    allowed['auth']=False
                    assert calls.count('mocked_auth')>=1
                def invalid():
                    for value in ('abre javascript:alert(1)','abre http://example.com/','abre https://test:secret@example.com/','abre https://127.0.0.1/','abre https://example.com/?token=secret'):
                        send(value);assert not panel.is_visible(),value
                    assert calls.count('mocked_navigation')==0
                def proposal():
                    send('abre '+PAGE);assert panel.is_visible();assert PAGE in dest.inner_text();assert calls.count('mocked_navigation')==0
                    # Synthetic JS click is not an owner gesture.
                    op.evaluate('(el)=>el.click()');assert page.url.startswith(origin);assert calls.count('mocked_navigation')==0
                def cancelled():
                    send('abre '+PAGE);assert panel.is_visible();cancel.click();assert not panel.is_visible();assert calls.count('mocked_navigation')==0
                def search_and_stop():
                    send('búscame información sobre clima en Madrid');assert panel.is_visible();assert 'https://www.google.com/search?q=clima%20en%20Madrid' in dest.inner_text();assert 'clima en Madrid' in dest.inner_text();assert calls.count('mocked_navigation')==0
                    page.locator('#hablar button[onclick="stopVoice()"]').click();assert not panel.is_visible()
                def credential_edit():
                    send('abre '+PAGE);assert panel.is_visible()
                    page.locator('#regiOwnerTokenDisplay').evaluate('(el)=>{el.value="";el.dispatchEvent(new Event("input",{bubbles:true}))}')
                    assert not panel.is_visible();send('abre '+PAGE);assert not panel.is_visible()
                    page.locator('#regiOwnerTokenDisplay').evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("input",{bubbles:true}))}',TOKEN)
                    authenticate()
                def voice_fixture():
                    page.locator('#voiceOutput').uncheck()
                    btn=page.locator('#hablar button[onclick="startVoice()"]');btn.click()
                    i=page.evaluate('window.__qa018.stats().recognitions.length-1')
                    page.evaluate('i=>window.__qa018.recognitionEvent(i,"start")',i)
                    page.evaluate('([i,t])=>window.__qa018.recognitionEvent(i,"result",t)',[i,'abre '+PAGE])
                    assert command.input_value()=='abre '+PAGE
                    assert not panel.is_visible()
                    page.evaluate('i=>window.__qa018.recognitionEvent(i,"end")',i)
                    page.locator('#hablar button[onclick="runCommand()"]').click();assert panel.is_visible();cancel.click()
                def external_click():
                    send('abre '+PAGE);assert panel.is_visible()
                    allowed['navigation']=True
                    op.click();page.wait_for_url(PAGE,timeout=5000)
                    allowed['navigation']=False
                    assert calls.count('mocked_navigation')==1
                    assert page.title()=='Fixture only'
                for name,fn in [('unauthenticated and token-only denied',unauth),('mocked verified session',authenticate),('unsafe schemes/credentials/host rejected',invalid),('visible proposal; synthetic click denied',proposal),('physical cancel',cancelled),('search destination visible and stop cancels',search_and_stop),('credential change invalidates pending and session',credential_edit),('one-shot speech fixture then explicit send',voice_fixture),('explicit trusted click reaches intercepted fixture',external_click)]:check(name,fn)
                check('no JS errors',lambda: assert_empty(errors))
                ctx.close()
            check('no unexpected network attempts',lambda: assert_empty(rejected))
            print('SUMMARY',json.dumps({'tested_commit':os.environ.get('GITHUB_SHA','local'),'passed':sum(v for _,_,v in report),'total':len(report),'live_external_requests':0,'physical_microphone':False,'real_owner_account':False,'chromium':browser.version,'unexpected_blocked_requests':len(rejected)}),flush=True)
            return 0 if all(v for _,_,v in report) else 1
        finally:browser.close()

def assert_empty(items):
    assert not items, items

if __name__=='__main__':
    raise SystemExit(run())
