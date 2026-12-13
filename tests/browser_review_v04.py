import sys, os
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME_BIN'))
 for width in (320,390,1280):
  c=b.new_context(viewport={'width':width,'height':850},is_mobile=width<600,has_touch=width<600,offline=True)
  p=c.new_page()
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('request',lambda r:errors.append(r.url) if not r.url.startswith('file:') else None)
  p.goto(Path(sys.argv[1]).resolve().as_uri())
  assert p.locator('#polys path').count()==77
  p.locator('#tabs button').nth(4).click()
  assert p.locator('#religionProfile').count()==1, ('Religion profile missing',errors,p.locator('#aside').inner_text()[:250])
  assert '中部（不含曼谷）' in p.locator('#religionProfile').inner_text()
  assert p.locator('#religionProfile tbody tr').count()==6
  assert '28.9%' in p.locator('#religionProfile').inner_text()
  assert '<0.1%' in p.locator('#religionProfile').inner_text()
  p.locator('#religionProfile summary').first.click()
  assert p.locator('#religionProfile details').first.get_attribute('open') is not None
  p.locator('#lang').click()
  assert 'Central (excluding Bangkok)' in p.locator('#religionProfile').inner_text()
  assert p.locator('.chooseArea select').count()==2
  p.locator('#tabs button').nth(1).click()
  assert p.locator('#officialServices').count()==1
  assert p.locator('#moeCount').inner_text()=='34,856'
  assert '174,336' in p.locator('#officialServices').inner_text()
  assert '55,030' in p.locator('#officialServices').inner_text()
  p.locator('#filters select').last.select_option('TH-90')
  assert p.locator('#moeCount').inner_text()=='701'
  assert '4,035' in p.locator('#officialServices').inner_text()
  assert '55,030' in p.locator('#officialServices').inner_text()
  assert 'Selected Catholic and Protestant institutions' in p.locator('#aside').inner_text()
  assert p.evaluate('document.body.scrollWidth<=innerWidth')
  p.locator('#tabs button').nth(2).click()
  assert p.locator('#historyReading').count()==1
  p.locator('#tabs button').nth(3).click()
  p.locator('#regions button').first.click()
  assert 'Thailand profile' in p.locator('#regionalPilot').inner_text()
  p.locator('#regions button').nth(2).click()
  assert 'Isan profile' in p.locator('#regionalPilot').inner_text()
  p.locator('#lang').click()
  assert '伊森概况' in p.locator('#regionalPilot').inner_text()
  assert p.evaluate('document.body.scrollWidth<=innerWidth')
  assert not errors, errors
  c.close()
  print(width,'passed offline, map, official services, religion, history, language, no errors',flush=True)
 b.close()
