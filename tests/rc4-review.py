from playwright.sync_api import sync_playwright
from pathlib import Path
import os,sys,json
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ['CHROMIUM'])
 p=b.new_page(offline=True,viewport=dict(width=412,height=850));p.set_default_timeout(12000)
 p.goto((Path(sys.argv[1])/'review.html').resolve().as_uri())
 for i,t in enumerate([59.74,19.3,147.8,175.08,0]):
  p.locator('#quick button').nth(i).click()
  p.wait_for_function("t=>{let a=document.querySelector('audio');return !a.paused&&a.currentTime>=t&&a.currentTime<t+3}",arg=t)
  p.evaluate("document.querySelector('audio').pause()")
  print(i,t,p.locator('#track').input_value(),flush=True)
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
 assert p.locator('#track option').count()==24
 p.fill('#note','test')
 with p.expect_download() as d:p.click('#export')
 rows=json.loads(d.value.path().read_text())
 assert len(rows)==171 and sum(x.get('note')=='test' for x in rows)==1 and all(x['state']=='未测' for x in rows)
 print('PASS 24 tracks / 171 chapters / 5 clips / JSON export')
