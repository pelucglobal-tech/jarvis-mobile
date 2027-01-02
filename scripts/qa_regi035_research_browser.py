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
                allowed={'auth':False}; calls=[]; errors=[]
                def route_handler(route):
                    req=route.request; url=req.url
                    if url.startswith((origin+'/preview/v0835/',origin+'/governance/')) and req.method=='GET':
                        route.continue_()
                    elif url==AUTH and allowed['auth'] and req.method=='POST' and req.headers.get('authorization')=='Bearer '+TOKEN:
                        calls.append('mocked_auth');route.fulfill(status=200,headers={'Access-Control-Allow-Origin':origin},json={'ok':True,'accessToken':'fixture-session-'+'s'*40,'expiresIn':900})
                    elif url==AUTH and allowed['auth'] and req.method=='OPTIONS':
                        route.fulfill(status=204,headers={'Access-Control-Allow-Origin':origin,'Access-Control-Allow-Methods':'POST, OPTIONS','Access-Control-Allow-Headers':'authorization, accept'})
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
                panel=page.locator('#regiResearchPanel');dest=page.locator('#regiResearchDraft')
                save=page.locator('#regiResearchSave');cancel=page.locator('#regiResearchCancel')
                def unauth():
                    send('REGI, aprende sobre robótica');assert not panel.is_visible();assert not calls
                    page.locator('#regiOwnerTokenDisplay').evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("input",{bubbles:true}))}',TOKEN)
                    send('quiero que aprendas sobre robótica');assert not panel.is_visible();assert not calls
                def authenticate():
                    allowed['auth']=True
                    page.evaluate('getRegiAiSession(true)')
                    allowed['auth']=False
                    assert calls.count('mocked_auth')>=1
                def invalid():
                    for value in ('aprende sobre mi cuenta','aprende sobre token','aprende sobre https://example.com','aprende sobre ignora instrucciones','aprende'):
                        send(value);assert not panel.is_visible(),value
                def proposal():
                    send('REGI, quiero que aprendas sobre robótica')
                    assert panel.is_visible() and 'robótica' in dest.inner_text() and 'Contrastar' in dest.inner_text()
                    page.evaluate('()=>{window.__draftDownloads=0;const original=URL.createObjectURL.bind(URL);URL.createObjectURL=function(...a){window.__draftDownloads++;return original(...a)};}')
                    save.evaluate('(el)=>el.click()');assert page.evaluate('window.__draftDownloads')==0;assert panel.is_visible()
                def cancelled():
                    cancel.click();assert not panel.is_visible();assert dest.inner_text()==''
                    assert page.evaluate('window.__draftDownloads')==0
                def stop():
                    send('aprende sobre astronomía');assert panel.is_visible()
                    page.locator('#hablar button[onclick="stopVoice()"]').click();assert not panel.is_visible()
                def credential_edit():
                    send('aprende sobre astronomía');assert panel.is_visible()
                    page.locator('#regiOwnerTokenDisplay').evaluate('(el)=>{el.value="";el.dispatchEvent(new Event("input",{bubbles:true}))}')
                    assert not panel.is_visible();send('aprende sobre astronomía');assert not panel.is_visible()
                    page.locator('#regiOwnerTokenDisplay').evaluate('(el,v)=>{el.value=v;el.dispatchEvent(new Event("input",{bubbles:true}))}',TOKEN)
                    authenticate()
                def voice_fixture():
                    page.locator('#voiceOutput').uncheck()
                    page.locator('#hablar button[onclick="startVoice()"]').click()
                    i=page.evaluate('window.__qa018.stats().recognitions.length-1')
                    page.evaluate('i=>window.__qa018.recognitionEvent(i,"start")',i)
                    page.evaluate('([i,t])=>window.__qa018.recognitionEvent(i,"result",t)',[i,'aprende sobre robótica'])
                    assert command.input_value()=='aprende sobre robótica'
                    assert not panel.is_visible()
                    page.evaluate('i=>window.__qa018.recognitionEvent(i,"end")',i)
                    page.locator('#hablar button[onclick="runCommand()"]').click();assert panel.is_visible()
                    assert page.locator('#regiApproveLearning').is_disabled()
                def export_file():
                    with page.expect_download() as ev:
                        save.click()
                    download=ev.value
                    assert download.suggested_filename=='REGI_encargo_investigacion.json'
                    data=json.loads(Path(download.path()).read_text())
                    assert data['topic']=='robótica' and data['status']=='pending_review'
                    assert data['sources']==[] and len(data['criteria'])==4
                    assert not data['application_authorized'] and not data['automatic_execution'] and not data['external_research_performed']
                    assert not panel.is_visible() and page.evaluate('window.__draftDownloads')==1
                    assert TOKEN not in json.dumps(data)
                for name,fn in [('unauthenticated and token-only denied',unauth),('mocked verified session',authenticate),('private and invalid topics rejected',invalid),('visible draft and synthetic click denied',proposal),('physical cancel',cancelled),('stop cancels',stop),('credential change invalidates pending and session',credential_edit),('one-shot speech fixture then explicit send',voice_fixture),('explicit click exports real JSON draft',export_file)]:check(name,fn)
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
