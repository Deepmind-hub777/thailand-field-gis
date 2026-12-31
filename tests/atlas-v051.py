"""Run from repo root with CHROMIUM set. Test the two offline studies without a network."""
import os,sys
from pathlib import Path
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM'))
 for width in [360,412,1280]:
  p=b.new_page(offline=True,viewport=dict(width=width,height=820))
  p.set_default_timeout(4500)
  errors=[]
  p.on('pageerror',lambda e: errors.append(str(e)))
  p.goto(Path(sys.argv[1] if len(sys.argv)>1 else 'v05/bangkok.html').resolve().as_uri()+'#1004')
  for l in ['zh','en','th']:
   p.click('[data-l='+l+']')
   for area,idx in [('1028',0),('1008',0),('1004',0),('1004',1),('1033',1),('1039',1),('1047',1)]:
    p.select_option('#names',area)
    p.click('#info > [data-essay="'+str(idx)+'"]')
    assert p.locator('#essay[open] a').count()==(6,5)[idx]
    assert p.evaluate("document.getElementById('essay').scrollWidth<=document.getElementById('essay').clientWidth+1")
    p.click('.essayBack')
    assert p.input_value('#names')==area
   p.click('#studyOpen')
   for term in ['BIT','倪柝声','Witness Lee','คริสตจักรท้องถิ่น']:
    p.fill('#studySearch',term)
    p.click('#studyResults [data-essay]')
    p.click('.essayBack')
    assert p.input_value('#studySearch')==term
   p.click('#studyClose')
   assert not errors,errors
   print(width,l,'PASS',flush=True)
  p.close()
