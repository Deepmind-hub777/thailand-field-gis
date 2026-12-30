"""Usage: python tests/atlas-reader-v051.py /path/to/unpacked/index.html. Serve the repo root on localhost for web cache checks."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import sys,os,time
url=sys.argv[1]
web=url.startswith('http')
if not web:url=Path(url).resolve().as_uri()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'),args=['--autoplay-policy=no-user-gesture-required'])
 c=b.new_context(offline=not web,viewport={'width':412,'height':845})
 errors=[]
 def enter():
  page=c.new_page();page.set_default_timeout(10000);page.on('pageerror',lambda e: errors.append(str(e)))
  page.goto(url+'#siamese-gold');assert page.locator('[data-story]').count()==22
  return page
 p=enter()
 if web:
  p.evaluate('navigator.serviceWorker.ready.then(r=>true)')
  p.click('#storeCourse')
  for _ in range(120):
   if '%' in p.locator('#saveState').inner_text():break
   p.wait_for_timeout(30)
  p.evaluate("document.querySelector('#storeCourse').click()")
  for _ in range(300):
   if not p.evaluate('saving'):break
   p.wait_for_timeout(50)
  print('pause',p.locator('#saveState').inner_text(),flush=True)
  p.click('#storeCourse')
  for _ in range(1300):
   if not p.evaluate('saving'):break
   p.wait_for_timeout(100)
  print('saved',p.locator('#saveState').inner_text(),flush=True)
  assert p.evaluate("""async()=>{const keys=(await Promise.all((await caches.keys()).map(async n=>(await (await caches.open(n)).keys()).map(r=>r.url)))).flat();return offlineFiles.filter(x=>keys.includes(new URL(x,location.href).href)).length}""")==218
  p.close();c.set_offline(True);p=enter()
  m=c.new_page();m.goto(url.replace('index.html','bangkok.html')+'#1047')
  m.click('#info > [data-essay="1"]');assert m.locator('#essay[open] a').count()==5
  m.close()
 for l in ['zh','en','th']:
  p.evaluate("showShelf()")
  p.click('#languages-ui [data-l="'+l+'"]')
  assert p.evaluate("langKey()")==l
  for i in [1,2]:
   for j in range(11):
    k=f'S{i}E{j:02d}'
    p.evaluate('k=>openVolume(k)',k)
    a=p.locator('#sg audio').first
    p.locator('#sg #say' if i==1 else '#sg #whole').first.evaluate('b=>b.click()')
    a.evaluate("""async a=>{for(let i=0;i<100 && (a.paused||a.readyState<2);i++)await new Promise(r=>setTimeout(r,40));if(a.paused)throw Error('not playing '+a.src);a.currentTime=2; await new Promise(r=>setTimeout(r,140)); if(a.error||a.paused||a.currentTime<2)throw Error(a.src);a.pause()}""")
    print(l,k,a.evaluate("a=>a.src.split('/').pop().slice(0,40)"),flush=True)
 assert not errors,errors
 print('PASS 66')
