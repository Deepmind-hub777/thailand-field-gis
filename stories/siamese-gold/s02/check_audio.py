"""Smoke-test the offline edition, including seek positions and switching tracks."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os,sys
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
 p=b.new_page(offline=True,viewport={'width':390,'height':844})
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.on('request',lambda r:errors.append(r.url[:60]) if r.url.startswith('http') else None)
 p.goto(Path(sys.argv[1] if len(sys.argv)>1 else 'index.html').resolve().as_uri())
 p.set_default_timeout(6000)
 for j in range(3):
  for e in range(int(os.getenv('COUNT','11'))):
   p.evaluate('([j,e])=>{lang=j;ep=e;change();follow.checked=false}',[j,e])
   assert p.evaluate('voice.paused && lines.length===document.querySelectorAll("section p").length && lines.every((x,i)=>i?x.t>lines[i-1].t:x.t===0)')
   p.click('#whole')
   p.wait_for_function('voice.currentTime>0 && !voice.paused && !!document.querySelector("p.lit")')
   assert p.evaluate('Math.abs(voice.duration-timings[keys[lang]][ep].duration)<.2')
   p.evaluate("document.querySelectorAll('.chapter')[1].click()")
   p.wait_for_function('!voice.seeking && Math.abs(voice.currentTime-timings[keys[lang]][ep].cues[1][0])<1 && isFinite(limit)')
   p.evaluate("lines.at(-1).p.click()")
   p.wait_for_function('!voice.seeking && limit===Infinity && lit===lines.at(-1)')
   p.evaluate("document.querySelectorAll('.frame')[3].click();document.querySelector('#hear').click()")
   p.wait_for_function('!modal.open && !voice.seeking && Math.abs(voice.currentTime-timings[keys[lang]][ep].cues[1][0])<1')
   p.evaluate("document.querySelector('#layout').click()")
   assert p.evaluate('!voice.paused && lines.length===document.querySelectorAll("section p").length && lines.every((x,i)=>i?x.t>lines[i-1].t:x.t===0)')
   p.evaluate("document.querySelector('#layout').click()")
   print(j,e,'PASS',flush=True)
 assert not errors,errors
 b.close()
