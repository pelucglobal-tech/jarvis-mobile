#!/usr/bin/env python3
"""REGI-024: retest of ChatGPT REGI-018 real Chromium UI acceptance with fake Web Speech API events.

No physical microphone, actual voice output, credentials, inference, or external
traffic. The application is the checked-out candidate; the only substitutes
are browser Web Speech and media-capture APIs. Exit 1 for any failed phase.
"""
import argparse
import contextlib
import functools
import http.server
import json
import os
from pathlib import Path
import threading
from urllib.parse import urlparse
if not __debug__:
    raise RuntimeError("REGI-024 requires enabled assertions; do not use Python -O")
from playwright.sync_api import sync_playwright

ORIGINAL_REGI018_BASE = "d7cc29b7e60c853c32d30b57d9fc3d1349c37799"
BASE = "59b75e26516a3b36678d1a5c27c65d2a3951b3ac"
SPEECH_FIXTURE = r"""
(() => {
  const recognitions = [], utterances = [];
  let cancels = 0, media = 0, throwNext = false;
  class Recognition {
    constructor() {
      this.starts = 0; this.aborts = 0; recognitions.push(this);
    }
    start() {
      this.starts++;
      if (throwNext) { throwNext = false; throw new Error('synthetic start failure'); }
    }
    abort() { this.aborts++; }
  }
  class Utterance {
    constructor(text) { this.text = text; }
  }
  const voice = {voiceURI:'qa018-fake-es', name:'QA ES ficticia', lang:'es-ES', default:true, localService:true};
  const synthesis = {
    getVoices: () => [voice],
    cancel: () => { cancels++; },
    speak: u => { utterances.push(u); },
    onvoiceschanged: null
  };
  Object.defineProperty(window, 'SpeechRecognition', {value:Recognition, configurable:true});
  Object.defineProperty(window, 'webkitSpeechRecognition', {value:Recognition, configurable:true});
  Object.defineProperty(window, 'SpeechSynthesisUtterance', {value:Utterance, configurable:true});
  Object.defineProperty(window, 'speechSynthesis', {value:synthesis, configurable:true});
  const getUserMedia = () => {
    media++; return Promise.reject(new Error('QA018 forbids real capture'));
  };
  if (navigator.mediaDevices) {
    Object.defineProperty(navigator.mediaDevices, 'getUserMedia', {value:getUserMedia, configurable:true});
  } else {
    Object.defineProperty(navigator, 'mediaDevices', {value:{getUserMedia}, configurable:true});
  }
  window.__qa018 = {
    stats: () => ({
      recognitions:recognitions.map(r=>({starts:r.starts, aborts:r.aborts,lang:r.lang,interim:r.interimResults,alternatives:r.maxAlternatives})),
      utterances:utterances.map(u=>({text:u.text,lang:u.lang,rate:u.rate,pitch:u.pitch,voiceURI:u.voice?.voiceURI||null})),
      cancels,media
    }),
    recognitionEvent: async (index,type,value) => {
      const r=recognitions[index], callback=r?.['on'+type];
      if(typeof callback !== 'function') throw new Error('recognition callback missing: '+type);
      const event=type==='result'?{results:[[{transcript:value}]]}:type==='error'?{error:value}:{};
      await callback.call(r,event);
    },
    utteranceEvent: async (index,type) => {
      const u=utterances[index], callback=u?.['on'+type];
      if(typeof callback !== 'function') throw new Error('utterance callback missing: '+type);
      await callback.call(u,{});
    },
    throwNextStart: () => { throwNext=true; }
  };
})();
"""

class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass

@contextlib.contextmanager
def serve(root):
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=str(root)))
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        yield f'http://127.0.0.1:{srv.server_port}'
    finally:
        srv.shutdown(); srv.server_close(); thread.join()

class Conversation:
    def __init__(self, page):
        self.p = page
        self.command = page.locator('#command')
        self.reply = page.locator('#reply')
        self.status = page.locator('#voiceStatus')
        self.panel = page.locator('#regiVoicePanel')
        self.start = page.locator('#hablar button[onclick="startVoice()"]')
        self.stop = page.locator('#hablar button[onclick="stopVoice()"]')
        self.speak = page.locator('#hablar button[onclick="speakLastReply()"]')
        self.send = page.locator('#hablar button[onclick="runCommand()"]')
        self.voice_output = page.locator('#voiceOutput')

    def stats(self):
        return self.p.evaluate('window.__qa018.stats()')

    def recognition(self, index, event, value=None):
        self.p.evaluate('([index,event,value]) => window.__qa018.recognitionEvent(index,event,value)', [index,event,value])

    def utterance(self, index, event):
        self.p.evaluate('([index,event]) => window.__qa018.utteranceEvent(index,event)', [index,event])

    def state(self):
        return (self.status.inner_text(), self.panel.get_attribute('class'), self.command.input_value(), self.reply.inner_text())

    def start_next(self):
        index=len(self.stats()['recognitions'])
        self.start.click()
        stats=self.stats()
        assert len(stats['recognitions']) == index+1, 'Expected exactly one new recognition'
        return index

    def begin(self):
        index=self.start_next()
        r=self.stats()['recognitions'][index]
        assert r == {'starts':1,'aborts':0,'lang':'es-ES','interim':False,'alternatives':1}, r
        self.recognition(index,'start')
        assert 'Te escucho' in self.status.inner_text()
        assert 'state-listening' in self.panel.get_attribute('class')
        return index

    def new_speech(self):
        index=len(self.stats()['utterances'])
        expected=self.reply.inner_text()
        self.speak.click()
        stats=self.stats()
        assert len(stats['utterances']) == index+1, 'Expected exactly one utterance'
        u=stats['utterances'][index]
        assert u['text']==expected and u['lang']=='es-ES', u
        self.utterance(index,'start')
        assert 'state-speaking' in self.panel.get_attribute('class')
        return index

    def reset(self):
        self.stop.click()
        self.command.fill('')
        self.voice_output.uncheck()

    def test_start_review_send(self):
        self.reset()
        idx=self.begin()
        before=self.stats()
        self.recognition(idx,'result','estado')
        assert self.command.input_value()=='estado'
        assert 'Revisa el texto' in self.status.inner_text()
        assert 'Revísalo' in self.reply.inner_text(), 'Recognition submitted instead of preparing text'
        assert self.stats()['utterances']==before['utterances'], 'Recognition triggered speech without explicit sending'
        self.recognition(idx,'end')
        self.send.click()
        assert self.command.input_value()==''
        assert 'Revísalo' not in self.reply.inner_text()
        assert self.reply.inner_text().strip() != ''
        assert self.stats()['utterances']==before['utterances']

    def test_interrupt_recognition(self):
        self.reset()
        old=self.begin()
        live=self.begin()
        assert self.stats()['recognitions'][old]['aborts']==1
        snapshot=self.state()
        for event,value in [('start',None),('result','FICTICIO TARDÍO'),('error','not-allowed'),('end',None)]:
            self.recognition(old,event,value)
            assert self.state()==snapshot, f'Stale recognition {event} overwrote current state'
        self.recognition(live,'result','texto vigente ficticio')
        assert self.command.input_value()=='texto vigente ficticio'

    def test_stop_recognition(self):
        self.reset()
        live=self.begin()
        self.recognition(live,'result','texto antes de detener')
        cancels=self.stats()['cancels']
        self.stop.click()
        assert self.stats()['recognitions'][live]['aborts']==1
        assert self.stats()['cancels']==cancels+1
        assert 'Escucha detenida' in self.status.inner_text()
        assert self.command.input_value()=='texto antes de detener'
        snapshot=self.state()
        for event,value in [('start',None),('result','TARDÍO AL PARAR'),('error','not-allowed'),('end',None)]:
            self.recognition(live,event,value)
            assert self.state()==snapshot, f'Stale recognition {event} changed stopped state'

    def test_denial_and_fallback(self):
        self.reset()
        idx=self.begin()
        self.recognition(idx,'error','not-allowed')
        assert 'Permiso de micrófono denegado' in self.status.inner_text()
        assert 'state-error' in self.panel.get_attribute('class')
        assert self.command.input_value()==''
        self.recognition(idx,'end')
        # Text remains an available fallback, not an external query.
        self.command.fill('estado')
        self.send.click()
        assert self.command.input_value()==''
        assert self.reply.inner_text().strip()!=''

    def test_sync_start_failure(self):
        self.reset()
        self.p.evaluate('window.__qa018.throwNextStart()')
        self.start_next()
        assert 'No se pudo iniciar el micrófono' in self.status.inner_text()
        assert 'state-error' in self.panel.get_attribute('class')
        idx=self.begin()
        self.recognition(idx,'end')

    def test_synthesis_stop_button(self):
        self.reset()
        idx=self.new_speech()
        assert self.stats()['utterances'][idx]['lang']=='es-ES'
        before=self.stats()['cancels']
        self.stop.click()
        assert self.stats()['cancels']==before+1
        assert 'Escucha detenida' in self.status.inner_text()
        assert 'state-idle' in self.panel.get_attribute('class')

    def test_stale_synthesis_after_stop(self):
        self.reset()
        idx=self.new_speech()
        self.stop.click()
        snapshot=self.state()
        self.utterance(idx,'end')
        assert self.state()==snapshot, ('Late synthesis end overwrote stopped UI: '+
            repr(self.state()[:2])+' expected '+repr(snapshot[:2]))

    def test_stale_synthesis_after_replacement(self):
        self.reset()
        old=self.new_speech()
        live=self.new_speech()
        assert live==old+1
        snapshot=self.state()
        self.utterance(old,'error')
        assert self.state()==snapshot, ('Late synthesis error overwrote newer speech UI: '+
            repr(self.state()[:2])+' expected '+repr(snapshot[:2]))

    def test_no_second_capture(self):
        assert self.stats()['media']==0, 'App requested an extra microphone stream'

def run(root, chromium):
    app=root/'preview/v0835/index.html'
    assert app.is_file() and "version:'0.8.77'" in app.read_text(encoding='utf-8'), 'Expected v0.8.77 app'
    results=[]; denied=[]; page_errors=[]
    def record(label, phase, func):
        try:
            func()
            results.append((label,phase,True))
            print(f'PASS [{label}] {phase}',flush=True)
        except Exception as exc:
            results.append((label,phase,False))
            print(f'FAIL [{label}] {phase}: {type(exc).__name__}: {exc}',flush=True)

    with serve(root) as origin,sync_playwright() as p:
        browser=p.chromium.launch(executable_path=str(chromium),headless=True,
            args=['--no-sandbox','--disable-background-networking','--disable-sync','--disable-component-update','--disable-default-apps','--no-first-run'])
        try:
            for label,options in [('desktop',{'viewport':{'width':1280,'height':850}}),('mobile-emulated',p.devices['Pixel 5'].copy())]:
                context=browser.new_context(**options,service_workers='block',permissions=[])
                context.add_init_script(SPEECH_FIXTURE)
                errors=[]
                def gate(route):
                    url=route.request.url
                    if ((url.startswith(origin+'/preview/v0835/') or url.startswith(origin+'/governance/'))
                        and route.request.method == 'GET' and '/api/' not in urlparse(url).path and '/mcp' not in urlparse(url).path) or url.startswith(('blob:','data:')):
                        route.continue_()
                    else:
                        parsed=urlparse(url)
                        denied.append((label,parsed.hostname,parsed.path)); route.abort('blockedbyclient')
                context.route('**/*',gate)
                def block_ws(websocket):
                    denied.append((label,'websocket','blocked')); websocket.close(code=1008,reason='QA018 no external sockets')
                context.route_web_socket('**/*',block_ws)
                page=context.new_page()
                page.on('pageerror',lambda e: errors.append(str(e)))
                page.goto(origin+'/preview/v0835/index.html',wait_until='load')
                page.locator('#nav button[data-view="hablar"]').click()
                page.locator('#hablar').wait_for(state='visible')
                assert page.evaluate('window.startVoice.name')=='startVoiceConversation', 'Voice conversation script did not load'
                assert page.evaluate('window.stopVoice.name')=='stopVoiceConversation', 'Voice stop script did not load'
                c=Conversation(page)
                for phase,func in [
                    ('start/review then explicit local send',c.test_start_review_send),
                    ('interrupt and ignore old recognition events',c.test_interrupt_recognition),
                    ('stop recognition and ignore callbacks',c.test_stop_recognition),
                    ('permission denial and text fallback',c.test_denial_and_fallback),
                    ('synchronous start error and retry',c.test_sync_start_failure),
                    ('synthesis playback controls and interrupt',c.test_synthesis_stop_button),
                    ('stale synthesis end after stop',c.test_stale_synthesis_after_stop),
                    ('stale synthesis error after replacement',c.test_stale_synthesis_after_replacement),
                    ('no additional mic capture stream',c.test_no_second_capture),
                ]:
                    record(label,phase,func)
                def no_errors():
                    assert not errors, f'Uncaught page errors: {errors}'
                record(label,'zero uncaught page JS errors',no_errors)
                page_errors.extend(errors)
                context.close()
            # A request being blocked is recorded; actual inference attempts are failures.
            def network_guard():
                assert not denied, f'Unexpected blocked connection attempt (all non-approved HTTP/WS): {denied}'
            record('isolation','no external or local API connection attempted',network_guard)
            passed=sum(x[2] for x in results)
            failed=len(results)-passed
            print('SUMMARY '+json.dumps({'base':BASE,'tested_commit':os.environ.get('GITHUB_SHA','local-unpushed'),'original_regi018_base':ORIGINAL_REGI018_BASE,'passed':passed,'failed':failed,'total':len(results),
                'chromium':browser.version,'network_requests_blocked':len(denied),'external_requests_allowed':0,
                'physical_microphone':False,'audible_voice':False,'live_inference':False,
                'page_errors':len(page_errors),'failed_phases':[[a,b] for a,b,c in results if not c]},ensure_ascii=False),flush=True)
            return 0 if failed==0 else 1
        finally:
            browser.close()

if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--root',type=Path,default=Path('.'))
    ap.add_argument('--chromium',type=Path,default=Path('/usr/bin/chromium'))
    args=ap.parse_args()
    raise SystemExit(run(args.root.resolve(),args.chromium.resolve()))

