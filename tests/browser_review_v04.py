import sys, os
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROME_BIN'))
 for width in (320,390,768,1280):
  c=b.new_context(viewport={'width':width,'height':850},is_mobile=width<600,has_touch=width<600,offline=True)
  p=c.new_page()
  errors=[]
  p.set_default_timeout(3000)
  p.on('console',lambda m:errors.append(m.text) if m.type=='error' else None)
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('request',lambda r:errors.append(r.url) if not r.url.startswith('file:') else None)
  p.goto(Path(sys.argv[1]).resolve().as_uri())
  assert p.locator('#polys path').count()==77
  assert '0.4' in p.locator('#brand').inner_text() and '0.4' in p.locator('#foot').inner_text()
  p.locator('#tabs button').nth(4).click()
  assert p.locator('#religionProfile').count()==1, ('Religion profile missing',errors,p.locator('#aside').inner_text()[:250])
  assert '中部（不含曼谷）' in p.locator('#religionProfile').inner_text()
  assert p.locator('#religionProfile tbody tr').count()==6
  assert '28.9%' in p.locator('#religionProfile').inner_text()
  assert '<0.1%' in p.locator('#religionProfile').inner_text()
  p.locator('#religionProfile summary').first.click()
  assert p.locator('#religionProfile details').first.get_attribute('open') is not None
  p.locator('#lang').click()
  assert '0.4' in p.locator('#brand').inner_text() and '0.4' in p.locator('#foot').inner_text()
  assert 'Central (excluding Bangkok)' in p.locator('#religionProfile').inner_text()
  assert p.locator('.chooseArea select').count()==2
  survey=p.locator('#religionProfile tbody').inner_text()
  p.locator('#toggleRegions').click()
  assert p.locator('.reg-list').count()==5
  assert p.locator('.reg-list button').count()==77
  assert p.locator('#map .population, #map .permits, #religionProfile, .chooseArea').count()==0
  assert p.evaluate("document.body.scrollWidth<=innerWidth")
  for pid,key in [('TH-10','1'),('TH-73','2'),('TH-50','3'),('TH-41','4'),('TH-90','5')]:
   p.locator('#filters select').select_option(pid)
   assert 'REG '+key in p.locator('#regResult').inner_text()
   assert p.locator('#polys path[data-id="'+pid+'"]').get_attribute('fill')==p.evaluate('regColours['+key+']')
  p.locator('#lang').click()
  assert '南部' in p.locator('#regResult').inner_text()
  p.locator('#regions button').nth(3).click()
  assert p.locator('.reg-list').count()==2
  assert p.locator('.reg-list button').count()==26
  p.locator('#regions button').first.click()
  p.locator('#lang').click()
  p.locator('#toggleRegions').click()
  assert survey==p.locator('#religionProfile tbody').inner_text()
  assert p.locator('#map .population').count()==77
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
  p.locator('#filters select').last.select_option('TH-10')
  assert p.locator('#moeCount').inner_text()=='945'
  p.locator('#filters select').last.select_option('TH-41')
  assert p.locator('#moeCount').inner_text()=='921'
  p.locator('#query').fill('synthetic-no-match')
  p.locator('#filters select').first.select_option('0')
  p.locator('#filters select').nth(1).select_option('H')
  assert p.locator('#moeCount').inner_text()=='921'
  assert p.locator('#filters select').last.input_value()=='TH-41'
  p.locator('#regions button').nth(2).click()
  assert p.locator('#moeCount').inner_text()==p.evaluate("num(group().reduce((a,r)=>a+reviewDb.moe.provinces[r[0]],0))")
  p.locator('#lang').click()
  assert '教育部所属机构' in p.locator('#moeReview').inner_text()
  assert p.evaluate('document.body.scrollWidth<=innerWidth')
  p.locator('#lang').click()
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
