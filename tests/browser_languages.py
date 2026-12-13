"""Offline checks. No requests to external church pages."""
import os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME_BIN'))
 for w,h in [(412,915),(320,680),(768,1024),(1280,900)]:
  p=b.new_page(viewport=dict(width=w,height=h),offline=True,has_touch=w<760,is_mobile=w<760)
  p.set_default_timeout(3200)
  errors=[]
  p.on("pageerror",lambda e:errors.append(str(e)))
  p.on('request',lambda r:errors.append(r.url) if not r.url.startswith('file:') else None)
  p.goto(Path(sys.argv[1]).resolve().as_uri())
  at=p.locator
  def click(selector):
   (at(selector).tap if w<760 else at(selector).click)()
  click('#tabs button:nth-child(4)')
  assert at('#ld-links a').count()==6,errors
  assert at("#ld-search").bounding_box()["width"]>150
  if os.getenv('SHOT'):p.screenshot(path=f'../pages-v04/study{w}.png')
  click('#ld-more')
  rows=at('#ld-links a').evaluate_all("a=>a.map(x=>[x.href,x.target,x.rel,x.offsetHeight])")
  assert len(rows)==29 and len({a[0] for a in rows})==29
  assert all(url.startswith('https://thaichurches.org/church-locations?languageId=') and target=='_blank' and 'noreferrer' in rel and height>=44 for url,target,rel,height in rows)
  for q,ids in [('克伦',[63,45,64]),('华语',[50]),('PWO',[45]),('Isan',[67]),('苗语',[49,72]),('<img onerror=x>',[])]:
   at('#ld-search').fill(q)
   assert at('#ld-links a').evaluate_all("a=>a.map(x=>+x.href.split('=').pop())")==ids,q
  assert at('#ld-links p').is_visible() and at('#ld-links img').count()==0
  click('#ld-clear')
  at('#ld-search').fill('Karen')
  click('#lang')
  assert 'Karen, Pwo' in at('#ld-links').inner_text()
  click('#ld-clear')
  assert at('#ld-links a').count()==29
  assert p.evaluate('document.body.scrollWidth<=innerWidth')
  click('#ld-more')
  click('#ld-skip')
  assert at('#ld-regions').bounding_box()['y']<20
  click('#regions button:nth-child(3)')
  assert 'Isan profile' in at('#regionalPilot').inner_text()
  for n in [1,2,3,5]:
   click(f'#tabs button:nth-child({n})')
   assert not at('#language-directory').count()
  assert not errors,errors
  p.goto(Path(sys.argv[1]).resolve().as_uri()+'#languages')
  at('#ld-search').wait_for(state='visible')
  p.reload()
  assert at('#ld-search').is_visible()
  assert 'languageId=45' in at('#ld-links a').first.get_attribute('href')
  assert not errors
  p.close()
  print(w,'passed',flush=True)
 b.close()
