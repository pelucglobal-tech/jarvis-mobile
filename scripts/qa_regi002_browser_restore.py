#!/usr/bin/env python3
"""REGI-002: real Chromium isolated recovery acceptance, using synthetic data only.

Usage from a local checkout:
  python scripts/qa_regi002_browser_restore.py --root . --chromium /usr/bin/chromium
Requires Python Playwright and an installed Chromium binary. No external traffic:
serves a loopback-only copy; browser routes abort every non-loopback request.
"""
import argparse
import contextlib
import functools
import http.server
import json
from pathlib import Path
import tempfile
import threading
from playwright.sync_api import sync_playwright

TASKS = 'peluc_jarvis_tasks_v03'
MEMORY = 'peluc_jarvis_memory_v06'
PROFILE = 'regi_device_profile_v1'
VOICE = 'regi_voice_profile_v1'
SOURCE_TOKEN = 'REGI002-SYNTHETIC-SOURCE-NOT-A-SECRET'
TARGET_TOKEN = 'REGI002-SYNTHETIC-TARGET-NOT-A-SECRET'

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

@contextlib.contextmanager
def server(root):
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(root)))
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        yield f'http://127.0.0.1:{srv.server_port}'
    finally:
        srv.shutdown(); srv.server_close(); thread.join()

def nav(page, view):
    page.locator(f'#nav button[data-view="{view}"]').click()
    page.locator(f'section#{view}').wait_for(state='visible')

def value(page, key):
    return page.evaluate('(k) => localStorage.getItem(k)', key)

def data(page, key):
    return json.loads(value(page, key) or 'null')

def identity(page, label):
    nav(page, 'propietario')
    page.locator('#deviceLabel').fill(label)
    page.locator('button[onclick="saveDeviceProfile()"]').click()
    return data(page, PROFILE)

def populate(page, marker, voice, token):
    nav(page, 'tareas')
    page.locator('#taskText').fill(f'QA REGI002 tarea {marker}')
    page.locator('#taskSuccessCriteria').fill('Solo datos ficticios')
    page.locator('#taskSteps').fill('Paso ficticio 1\nPaso ficticio 2')
    page.locator('button[onclick="addTask()"]').click()
    nav(page, 'memoria')
    page.locator('#memoryTitle').fill(f'QA REGI002 memoria {marker}')
    page.locator('#memoryBody').fill(f'Cuerpo de prueba {marker}')
    page.locator('button[onclick="addMemory()"]').click()
    nav(page, 'hablar')
    page.locator('#regiVoiceProfile').select_option(voice)
    nav(page, 'conexiones')
    page.locator('#regiOwnerTokenDisplay').fill(token)
    assert page.evaluate('getRegiOwnerToken()') == token
    assert token not in page.evaluate('JSON.stringify({...localStorage})')
    assert any(t.get('text') == f'QA REGI002 tarea {marker}' for t in data(page, TASKS))
    assert any(t.get('title') == f'QA REGI002 memoria {marker}' for t in data(page, MEMORY))
    assert value(page, VOICE) == voice

def export(page, path, kind='export'):
    nav(page, 'seguridad')
    btn = '#seguridad button[onclick="exportBackup()"]' if kind == 'export' else '#seguridad button[onclick="importBackup()"]'
    if kind == 'export':
        with page.expect_download(timeout=15000) as di:
            page.locator(btn).click()
    else:
        # FileReader.onload triggers a download and then an asynchronous alert.
        # Await both rather than assuming a resolved click/download means prompt fired.
        with page.expect_event('dialog', timeout=15000) as safety_prompt:
            with page.expect_download(timeout=15000) as di:
                page.locator(btn).click()
        dialog = safety_prompt.value
        assert dialog.type=='alert' and 'Aún no se ha cambiado ningún dato' in dialog.message, f'Unexpected safety dialog: {(dialog.type, dialog.message)}'
    download = di.value
    assert download.suggested_filename.startswith('REGI_backup_')
    download.save_as(path)
    raw = path.read_text(encoding='utf-8')
    report = json.loads(raw)
    assert report['app'] == 'REGI MOBILE' and report['schemaVersion'] == 7
    assert PROFILE not in report.get('settings', {})
    assert 'regi_owner_token' not in raw.lower()
    assert SOURCE_TOKEN not in raw and TARGET_TOKEN not in raw
    return report

def assert_current(page, task_data, memory_data, voice, profile):
    assert data(page, TASKS) == task_data, 'task contents changed unexpectedly'
    assert data(page, MEMORY) == memory_data, 'memory changed unexpectedly'
    assert value(page, VOICE) == voice, 'voice preference changed unexpectedly'
    assert data(page, PROFILE) == profile, 'device identity changed unexpectedly'

def run(root, chromium):
    assert (root / 'preview/v0835/index.html').is_file(), 'candidate app missing'
    steps=[]; denied=[]; page_errors=[]
    def passed(name):
        steps.append(name); print(f'PASS {len(steps):02d}: {name}', flush=True)
    with server(root) as origin, tempfile.TemporaryDirectory(prefix='regi002-') as tmp, sync_playwright() as p:
        tmp = Path(tmp)
        browser = p.chromium.launch(executable_path=str(chromium), headless=True,
            args=['--no-sandbox','--disable-background-networking','--disable-sync','--disable-component-update','--disable-default-apps','--no-first-run'])
        def make_context(mobile=False):
            options = p.devices['Pixel 5'].copy() if mobile else {'viewport': {'width': 1280, 'height': 850}}
            context=browser.new_context(**options, accept_downloads=True, service_workers='block')
            def gate(route):
                url = route.request.url
                if url.startswith(origin + '/') or url.startswith(('blob:', 'data:')):
                    route.continue_()
                else:
                    denied.append(url.split('?')[0]); route.abort('blockedbyclient')
            context.route('**/*', gate)
            page=context.new_page(); dialog_logs=[]; decisions={'confirm':False}
            def dialog(d):
                dialog_logs.append((d.type, d.message))
                print(f'DIALOG {d.type}: {d.message}', flush=True)
                if d.type=='confirm' and not decisions['confirm']:
                    d.dismiss()
                else:
                    d.accept()
            page.on('dialog', dialog)
            page.on('pageerror', lambda e: page_errors.append(str(e)))
            page.goto(origin+'/preview/v0835/index.html', wait_until='load')
            page.locator('#nav').wait_for(state='visible')
            return context, page, dialog_logs, decisions
        try:
            src_ctx,src,src_logs,src_decision=make_context()
            dst_ctx,dst,dst_logs,dst_decision=make_context(True)
            src_profile=identity(src,'QA ORIGEN PC'); dst_profile=identity(dst,'QA DESTINO MOVIL')
            assert src_profile['id'] != dst_profile['id']
            passed('two real isolated Chromium browser contexts with distinct IDs (PC viewport and mobile emulation)')
            populate(src,'ORIGEN','warm',SOURCE_TOKEN)
            populate(dst,'DESTINO','expressive',TARGET_TOKEN)
            source_tasks,source_memory=data(src,TASKS),data(src,MEMORY)
            target_tasks,target_memory=data(dst,TASKS),data(dst,MEMORY)
            passed('independent source/target tasks, memory, voice and tab-only fake tokens created through app UI')
            source_path=tmp/'source.json'; report=export(src,source_path)
            assert report['data'][TASKS]==source_tasks and report['data'][MEMORY]==source_memory
            assert report['settings'][VOICE]=='warm'
            assert report['device']['id']==src_profile['id']
            passed('actual browser JSON download preserves task/memory/voice and excludes tab-only credentials')
            nav(dst,'seguridad'); dst.locator('#backupFile').set_input_files(source_path)
            first_path=tmp/'target_before_cancel.json'; saved=export(dst,first_path,'prepare')
            assert saved['data'][TASKS]==target_tasks and saved['data'][MEMORY]==target_memory
            assert_current(dst,target_tasks,target_memory,'expressive',dst_profile)
            assert dst.evaluate('getRegiOwnerToken()')==TARGET_TOKEN
            passed('first import downloaded a target safety copy; original task/memory/voice/profile remain')
            with dst.expect_event('dialog', timeout=15000) as confirmation:
                dst.locator('button[onclick="importBackup()"]').click()
            dialog = confirmation.value
            assert dialog.type=='confirm' and 'Se reemplazarán' in dialog.message, f'Unexpected second dialog: {(dialog.type, dialog.message)}'
            assert_current(dst,target_tasks,target_memory,'expressive',dst_profile)
            assert dst.evaluate('getRegiOwnerToken()')==TARGET_TOKEN
            passed('cancelled actual confirmation; target data and tab token preserved')
            second_path=tmp/'target_before_restore.json'; saved2=export(dst,second_path,'prepare')
            assert saved2['data'][TASKS]==target_tasks and saved2['data'][MEMORY]==target_memory
            passed('retry requires a second real safety-copy download before restoration')
            dst_decision['confirm']=True
            with dst.expect_navigation(wait_until='load',timeout=20000):
                dst.locator('button[onclick="importBackup()"]').click()
            assert any(t=='alert' and 'Copia restaurada' in msg for t,msg in dst_logs)
            assert_current(dst,source_tasks,source_memory,'warm',dst_profile)
            assert dst.evaluate('getRegiOwnerToken()')==''
            assert SOURCE_TOKEN not in dst.evaluate('JSON.stringify({...localStorage})') and TARGET_TOKEN not in dst.evaluate('JSON.stringify({...localStorage})')
            passed('confirmed restore reloads actual app; source data restored while target identity preserved; tab credential expires as designed')
            dst.reload(wait_until='load')
            assert_current(dst,source_tasks,source_memory,'warm',dst_profile)
            nav(dst,'tareas'); assert dst.get_by_text('QA REGI002 tarea ORIGEN',exact=True).count()>0
            nav(dst,'memoria'); assert dst.get_by_text('QA REGI002 memoria ORIGEN',exact=True).count()>0
            assert_current(src,source_tasks,source_memory,'warm',src_profile)
            passed('explicit second reload persists restored data in storage and visible UI; source unchanged')
            # Round trip via an actual download of restored destination, preserving source identity when importing.
            populate(dst,'RETORNO','slow',TARGET_TOKEN)
            return_tasks,return_memory=data(dst,TASKS),data(dst,MEMORY)
            return_path=tmp/'return.json'; export(dst,return_path)
            nav(src,'seguridad'); src.locator('#backupFile').set_input_files(return_path)
            export(src,tmp/'source_before_return.json','prepare')
            src_decision['confirm']=True
            with src.expect_navigation(wait_until='load',timeout=20000):
                src.locator('button[onclick="importBackup()"]').click()
            assert_current(src,return_tasks,return_memory,'slow',src_profile)
            assert src.evaluate('getRegiOwnerToken()')==''
            passed('manual return transfer mobile-emulated context to desktop with distinct preserved identity')
            # Extend ChatGPT REGI-002's real-browser flow with the remaining
            # acceptance-plan negative cases. All writes are on disposable data.
            for i, bad_version in enumerate([None, 0, "7", 7.5, 8]):
                invalid=json.loads(json.dumps(report))
                if bad_version is None:
                    invalid.pop("schemaVersion")
                else:
                    invalid["schemaVersion"]=bad_version
                bad=tmp/f"bad_schema_{i}.json"; bad.write_text(json.dumps(invalid),encoding="utf-8")
                nav(dst,"seguridad"); dst.locator("#backupFile").set_input_files(bad)
                with dst.expect_event("dialog",predicate=lambda d:d.type=="alert",timeout=15000) as rejection:
                    dst.locator('button[onclick="importBackup()"]').click()
                assert "esquema" in rejection.value.message.lower()
                assert_current(dst,return_tasks,return_memory,"slow",dst_profile)
            passed("missing, zero, string, fractional and future schema rejected in real UI without data replacement")
            for key, secret_key in [(TASKS,"apiKey"),(MEMORY,"token")]:
                invalid=json.loads(json.dumps(report));invalid["data"][key][0]["nested_qa"]={secret_key:"synthetic-fake-value"}
                bad=tmp/f"nested_{secret_key}.json";bad.write_text(json.dumps(invalid),encoding="utf-8")
                nav(dst,"seguridad");dst.locator("#backupFile").set_input_files(bad)
                with dst.expect_event("dialog",predicate=lambda d:d.type=="alert",timeout=15000) as rejection:
                    dst.locator('button[onclick="importBackup()"]').click()
                assert "campos sensibles" in rejection.value.message
                assert_current(dst,return_tasks,return_memory,"slow",dst_profile)
            passed("nested synthetic apiKey and token rejected before restoring data")
            # Import a deliberately different valid backup, then simulate failures
            # only in the browser storage adapter after the backup preflight.
            for mode in ("throw_once","silent_once","always_fail"):
                altered=json.loads(json.dumps(report))
                altered["data"][TASKS][0]["text"]="SYNTHETIC DIFFERENT QA TASK"
                altered["data"][MEMORY][0]["body"]="SYNTHETIC DIFFERENT QA MEMORY"
                incoming=tmp/f"fault_{mode}.json";incoming.write_text(json.dumps(altered),encoding="utf-8")
                nav(dst,"seguridad");dst.locator("#backupFile").set_input_files(incoming)
                export(dst,tmp/f"before_{mode}.json","prepare")
                dst_decision["confirm"]=True
                dst.evaluate("""({key,mode})=>{
                    const original=Storage.prototype.setItem;
                    let count=0;
                    window.__qaRestoreStorage=()=>{Storage.prototype.setItem=original;delete window.__qaRestoreStorage;};
                    Storage.prototype.setItem=function(k,v){
                      if(k===key){
                        count++;
                        if(mode==="always_fail" || (mode==="throw_once" && count===1))throw new Error("synthetic QA write failure");
                        if(mode==="silent_once" && count===1)return;
                      }
                      return original.call(this,k,v);
                    };
                }""",{"key":MEMORY,"mode":mode})
                try:
                    with dst.expect_event("dialog",predicate=lambda d:d.type=="alert",timeout=15000) as failure:
                        dst.locator('button[onclick="importBackup()"]').click()
                    msg=failure.value.message
                    if mode=="always_fail":
                        assert "ATENCIÓN" in msg and "no se pudo comprobar" in msg,msg
                        passed("unverifiable rollback warns explicitly and does not reload")
                    else:
                        assert "recuperado y comprobado" in msg,msg
                        assert_current(dst,return_tasks,return_memory,"slow",dst_profile)
                        passed(f"{mode}: real UI detected partial write and verified rollback")
                    assert dst.evaluate("typeof window.__qaRestoreStorage")=="function","unexpected reload"
                finally:
                    dst.evaluate("window.__qaRestoreStorage?.()")
            assert not page_errors, f'Uncaught page errors: {page_errors}'
            passed('no uncaught page errors across tested workflow')
            print('SUMMARY '+json.dumps({'passed':len(steps),'failed':0,'chromium':browser.version,'network_requests_blocked':len(denied),'external_requests_allowed':0,'physical_android_pc':False,'cloud_sync':False,'live_inference':False}),flush=True)
        finally:
            browser.close()

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=Path('.'))
    ap.add_argument('--chromium',type=Path,default=Path('/usr/bin/chromium'))
    args=ap.parse_args(); run(args.root.resolve(),args.chromium.resolve())

