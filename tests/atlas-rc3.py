"""Pass the unpacked directory as argv[1]. Requires CHROMIUM and Playwright."""
from pathlib import Path
import sys,os
from playwright.sync_api import sync_playwright
base=Path(sys.argv[1]).resolve()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ['CHROMIUM'])
 p=b.new_page(viewport={'width':412,'height':845},offline=True)
 p.set_default_timeout(18000)
 errors=[]
 p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto((base/'index.html').as_uri()+'#siamese-gold')
 for lang,token in [('zh','兰纳称谓'),('th','คำเรียกชื่อคนในล้านนา'),('en','Lanna names')]:
  p.evaluate('showShelf()')
  p.click('#languages-ui [data-l='+lang+']')
  p.evaluate("openVolume('S1E01')")
  detail=p.locator('#lannaNames')
  assert token in detail.locator('summary').inner_text()
  detail.locator('summary').click()
  assert detail.locator('p').is_visible() and detail.locator('a').get_attribute('href').endswith('book.pdf#page=3')
  p.evaluate("openVolume('S1E02')")
  assert not p.locator('#lannaNames').count()
  print('Lanna',lang,'PASS',flush=True)
 p.goto((base/'bangkok.html').as_uri()+'#1004')
 for lang in ('zh','en','th'):
  p.click('[data-l='+lang+']')
  p.click('#studyOpen')
  p.click('#six')
  assert p.locator('#studyResults .caseNote').count()==7
  for case in p.locator('#studyResults .caseNote').all():
   case.locator('summary').click()
   case.locator('.caseLinks').scroll_into_view_if_needed()
   assert case.locator('.caseLinks').is_visible()
   assert case.evaluate('d=>d.scrollWidth<=d.clientWidth+1')
   case.locator('summary').click()
  p.click('#studyClose')
  p.select_option('#names','1028')
  p.locator('#info .portrait').scroll_into_view_if_needed()
  assert p.locator('#info .portrait p').first.is_visible()
  assert p.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  print('Seven churches and Sathon',lang,'PASS',flush=True)
 assert not errors,errors
