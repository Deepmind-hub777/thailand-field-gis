"""Run with CHROMIUM=/path/to/chromium python tests/rc4-reopen.py ../offline [web|file]."""
import os,tempfile,sys,json,threading,functools,http.server
from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(sys.argv[1]).resolve()
lib=json.JSONDecoder().raw_decode((base/'lessons.js').read_text().split('const library=')[1])[0]
web=sys.argv[2]=='web'
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
with tempfile.TemporaryDirectory() as tmp,sync_playwright() as pw:
 def launch(off):
  return pw.chromium.launch_persistent_context(tmp,executable_path=os.environ['CHROMIUM'],viewport={'width':412,'height':845},offline=off,args=['--autoplay-policy=no-user-gesture-required'])
 c=launch(not web)
 p=c.new_page()
 if web:
  srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Handler,directory=str(Path(__file__).resolve().parents[1])))
  threading.Thread(target=srv.serve_forever,daemon=True).start()
  url='http://127.0.0.1:%d/v05/index.html'%srv.server_port
 else:url=(base/'index.html').as_uri()
 p.goto(url+'#siamese-gold')
 if web:
  p.evaluate("navigator.serviceWorker.ready.then(()=>true)")
  p.click('#storeCourse')
  for _ in range(1800):
   if p.evaluate("!saving && document.querySelector('#saveState').textContent.includes('✓')"): break
   p.wait_for_timeout(100)
  assert p.evaluate("""async()=>{const keys=(await Promise.all((await caches.keys()).map(async n=>(await (await caches.open(n)).keys()).map(r=>r.url)))).flat();return offlineFiles.filter(x=>keys.includes(new URL(x,location.href).href)).length}""")==218
  print('218 cached',flush=True)
 c.close()
 if web:srv.shutdown();srv.server_close()
 c=launch(True);p=c.new_page();err=[];p.on('pageerror',lambda e:err.append(str(e)))
 p.goto(url+'#siamese-gold')
 assert p.locator('[data-story]').count()==22
 print('Restarted Chromium offline, 22 stories',flush=True)
 for k in ['S1E00','S1E01','S1E04','S1E10','S2E00','S2E01','S2E04','S2E10']:
  p.evaluate("showShelf()");p.click('#languages-ui [data-l=zh]')
  p.evaluate('k=>openVolume(k)',k)
  for l,nxt in [('zh','en'),('en','th'),('th','zh')]:
   assert p.evaluate('langKey()')==l
   a=p.locator('#sg audio').first.element_handle()
   p.locator('#sg #say' if k[1]=='1' else '#sg #whole').first.evaluate('e=>e.click()')
   t=lib[k][l][1][1][2][0]
   a.evaluate("""async(a,t)=>{
    const wait=ms=>new Promise(f=>setTimeout(f,ms));
    for(let i=0;i<300&&(a.paused||a.readyState<2);i++)await wait(40);
    if(a.paused||a.error)throw Error('start');
    const jump=async s=>{await new Promise((resolve,reject)=>{const timer=setTimeout(()=>reject(Error('timeout')),12000);a.addEventListener('seeked',()=>{clearTimeout(timer);resolve()},{once:true});a.currentTime=s})};
    await jump(t-.45);await wait(1050);
    if(a.paused||a.currentTime<t)throw Error('boundary '+a.currentTime);
    a.pause();let pos=a.currentTime;await wait(100);
    if(Math.abs(a.currentTime-pos)>.1)throw Error('pause');
    await jump(2);await a.play();await wait(320);
    if(a.paused||a.currentTime<=2)throw Error('resume');
   }""",t)
   p.locator('#languages-ui [data-l='+nxt+']').evaluate('e=>e.click()')
   p.wait_for_timeout(140)
   assert a.evaluate('a=>a.paused&&!a.isConnected'),(k,l,'stale')
   assert p.evaluate('langKey()')==nxt
   print(k,l,'boundary, pause, seek, resume, switch PASS',flush=True)
 assert not err,err
 c.close()
