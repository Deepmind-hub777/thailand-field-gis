"""Run from repo root with Python Playwright. CHROMIUM can point to a local binary."""
import os
import time
import tempfile
import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

def check(page, root, expected):
    page.goto(root + 'index.html')
    page.evaluate("""async()=>{await navigator.serviceWorker.register('atlas-offline.js',
        {updateViaCache:'none'}); const r=await navigator.serviceWorker.ready;await r.update()}""")
    for _ in range(60):
        if page.evaluate("""async expected=>{
        const reg=await navigator.serviceWorker.ready;
        const ch=new MessageChannel();
        const ready=new Promise(resolve=>ch.port1.onmessage=e=>resolve(e.data));
        reg.active.postMessage('maps-ready',[ch.port2]);
        if(!await ready)return false;
        const cache=await caches.open('thai-atlas-v05-'+reg.scope+'-lite1');
        const response=await cache.match(reg.scope+'bangkok.html');
        return response && (await response.text()).includes(expected)
        }""",expected):
            return
        page.wait_for_timeout(150)
    raise AssertionError(expected)

with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
    d=Path(tmp)
    for f in ('index.html','lessons.js','season-two.js','province.html','south.html'):
        (d/f).write_text('<!-- fixture -->' if f.endswith('.html') else '')
    worker=Path('v05/atlas-offline.js').read_bytes()
    page_bytes=Path('v05/bangkok.html').read_bytes()
    assert b'id="studyOpen"' in page_bytes
    for warm in (True,False):
        with ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=tmp)) as server:
            root=f'http://127.0.0.1:{server.server_port}/'
            threading.Thread(target=server.serve_forever,daemon=True).start()
            browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
            ctx=browser.new_context()
            page=ctx.new_page()
            if warm:
                (d/'bangkok.html').write_text('old-map-fixture')
                (d/'atlas-offline.js').write_bytes(worker+b'\n// earlier install')
                os.utime(d/"atlas-offline.js",(time.time()-60,)*2)
                os.utime(d/"bangkok.html",(time.time()-60,)*2)
                check(page,root,'old-map-fixture')
            (d/'bangkok.html').write_bytes(page_bytes)
            (d/'atlas-offline.js').write_bytes(worker)
            check(page,root,'id="six"')
            page.wait_for_function("async()=>{let r=await navigator.serviceWorker.ready;return !r.installing && !r.waiting && r.active.state==='activated'}")
            server.shutdown()
            server.server_close()
            ctx.set_offline(True)
            page.close()
            page=ctx.new_page()
            page.goto(root+'bangkok.html?lang=th#1028')
            assert page.locator('#studyOpen').count()==1
            assert page.input_value('#names')=='1028'
            assert page.locator('html').get_attribute('lang')=='th'
            page.click('[data-case="1028"] summary')
            page.click('[data-case="1028"] [data-church="sth"]')
            assert page.input_value('#names')=='1004'
            assert page.locator('#info [data-case="sth"][open]').count()==1
            print('warm' if warm else 'fresh','offline / th / 1028 OK')
            ctx.close()
            browser.close()
