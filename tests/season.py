"""Regression for the season reader. Set READER to test the portable edition."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
offline='READER' in os.environ
url=Path(os.environ.get('READER',root/'season.html')).resolve().as_uri()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM','/usr/bin/chromium'),args=['--disable-gpu','--no-zygote'])
 for l,w in [('zh',390),('en',1280),('th',320)]:
  p=b.new_page(offline=True,viewport=dict(width=w,height=810),is_mobile=w<700,has_touch=w<700)
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)[:180]))
  p.set_default_timeout(12000)
  p.goto(url+'?lang='+l,timeout=120000)
  assert not errors,errors
  for i in range(11):
   ep='E%02d'%i
   p.select_option('#episode',ep)
   assert p.evaluate("document.documentElement.lang").startswith(l)
   assert p.locator('#episode option').count()==11
   assert p.evaluate("document.documentElement.scrollWidth<=innerWidth"),(l,ep)
   assert p.locator('.chap').count()==p.evaluate("D.books[lang][ep].chapters.length")
   assert p.evaluate("Array.from(document.querySelectorAll('sup a')).every(x=>document.querySelector(x.hash))"),ep
   p.wait_for_function("document.querySelector('#enlarge img').naturalWidth>0")
   p.click('#enlarge');p.click('#close')
   if i<2:p.click('#hint button')
   p.wait_for_function("player.readyState>=1")
   assert p.evaluate("meta[ep][lang].times.length===document.querySelectorAll('.chap p').length&&meta[ep][lang].times.every((t,j,a)=>t<player.duration&&(!j||a[j-1]<t))"),(ep,l)
   if i>=2:p.locator('.scene').first.click()
   for j in range(p.locator('.chap').count()):
    p.evaluate("j=>document.querySelectorAll('.chap')[j].querySelector('p').click()",j)
    p.wait_for_function("j=>!player.paused&&document.querySelectorAll('.chap')[j].querySelector('p').classList.contains('on')",arg=j)
   p.locator('.chap p').last.click()
   p.wait_for_function("!player.paused&&document.querySelector('.chap p.on')===Array.from(document.querySelectorAll('.chap p')).at(-1)")
   print(l,ep,round(p.evaluate('player.duration'),1),flush=True)
   if not offline and i>=2:
    p.locator('#geography a').nth(1).click()
    p.locator('#aside a[href*="season.html"][href$="#'+ep+'"]').first.click()
    p.wait_for_selector('#episode')
    assert p.evaluate('ep')==ep and p.evaluate('lang')==l
  assert not errors,errors
  p.close()
 b.close()
