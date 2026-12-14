"""Exercise first visit, offline navigation, refresh and return in a fresh browser."""
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from functools import partial
from threading import Thread
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
class Quiet(SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
root=Path(__file__).resolve().parents[1]
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
url=os.getenv('ATLAS_URL',f'http://127.0.0.1:{server.server_port}/')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-zygote','--disable-gpu'],proxy={'server':os.environ['ATLAS_PROXY']} if 'ATLAS_PROXY' in os.environ else None)
    for lang,width in [('zh',412),('en',1280),('th',320)]:
        ctx=b.new_context(ignore_https_errors=bool(os.getenv('ATLAS_PROXY')),viewport=dict(width=width,height=850),is_mobile=width<700,has_touch=width<700)
        errors=[]
        p=ctx.new_page()
        p.on('pageerror',lambda e:errors.append(str(e)[:140]))
        p.set_default_timeout(60000 if 'ATLAS_URL' in os.environ else 6000)
        p.goto(url+'?lang='+lang+'#indicators',wait_until='domcontentloaded')
        assert p.evaluate("navigator.serviceWorker.ready.then(reg=>!!reg.active)")
        p.locator('#regions button').nth(1).click()
        p.wait_for_selector('#mapReady[data-state=ready]')
        assert p.locator('svg path').count()==50
        ctx.set_offline(True)
        p.reload()
        p.wait_for_selector('#mapReady[data-state=ready]')
        assert p.evaluate('lang')==lang
        p.select_option('#names','1039')
        p.reload()
        assert p.locator('#names').input_value()=='1039'
        p.click('#back')
        p.wait_for_selector('#regions')
        assert p.evaluate("prov==='TH-10'&&reg===4")
        p.evaluate('change(4);switchRegionReference();scope(4)')
        p.locator('#map path[data-id="TH-10"]').press('Enter')
        p.wait_for_selector('#mapReady[data-state=ready]')
        p.click('#back')
        p.wait_for_selector('#regions')
        p.evaluate('change(4);switchRegionReference();scope(4)')
        p.locator('#map path[data-id="TH-10"]').scroll_into_view_if_needed()
        p.locator('#map path[data-id="TH-10"]').evaluate("""el=>{
           const svg=el.ownerSVGElement, r=el.getBBox(), v=svg.createSVGPoint()
           for(let i=1;i<20;i++)for(let j=1;j<20;j++){
             v.x=r.x+r.width*i/20;v.y=r.y+r.height*j/20;
             if(el.isPointInFill(v)){const a=v.matrixTransform(el.getScreenCTM());window.testPoint=[a.x,a.y];return}
           }
        }""")
        p.mouse.click(*p.evaluate('testPoint'))
        p.wait_for_selector('#mapReady[data-state=ready]')
        p.close()
        p=ctx.new_page()
        p.goto(url+'bangkok.html?lang='+lang+'#1004')
        assert p.locator('#names').input_value()=='1004'
        assert not errors,errors
        print(lang,width,'PASS',flush=True)
        ctx.close()
    b.close()
server.shutdown()
