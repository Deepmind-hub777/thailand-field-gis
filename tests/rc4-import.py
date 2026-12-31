"""Usage: CHROMIUM=... python tests/rc4-import.py unpacked/review.html original/review.html"""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os,sys,json
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ['CHROMIUM'])
 def new(path):
  p=b.new_page(offline=True,viewport={'width':360,'height':810});p.set_default_timeout(8000)
  p.goto(Path(path).resolve().as_uri());return p
 def export(p):
  with p.expect_download() as d:p.click('#export')
  return json.loads(d.value.path().read_text())
 def select(rows):
  p.set_input_files('#load',{'name':'review.json','mimeType':'application/json','buffer':json.dumps(rows).encode()})
  p.wait_for_function("!document.getElementById('preview').hidden||document.getElementById('result').innerText.startsWith('未导入')")
 a=new(sys.argv[2]);a.fill('#editor','A');a.fill('#note','旧版记录');a.select_option('#state','已听待核')
 a.click('#next');a.fill('#note','泰文 <b>ตรวจ</b>');a.select_option('#state','需修订')
 rows=export(a);assert len(rows)==171
 p=new(sys.argv[1]);p.fill('#editor','B');p.fill('#note','本机记录');p.select_option('#state','复听通过')
 select(rows);assert p.locator('#conflicts input').count()==1
 p.click('#cancel');assert export(p)[1]['state']=='未测'
 select(rows);p.click('#apply')
 data=export(p);assert data[0]['note']=='本机记录' and data[1]['note']==rows[1]['note']
 p.click('#nextFix');assert p.input_value('#chapter')=='1'
 p.click('#nextTodo');assert p.input_value('#chapter')=='2'
 select(rows);p.check('#conflicts input');p.click('#apply')
 assert export(p)[0]==rows[0]
 p.reload();assert export(p)[0]==rows[0]
 select(rows);assert p.locator('#conflicts input').count()==0;p.click('#apply')
 assert p.evaluate('document.documentElement.scrollWidth<=360')
 print('PASS legacy export, cancel, safe merge, explicit conflict replacement, filters, reload, dedup',flush=True)
 for bad in (rows[:-1],rows[:-1]+[rows[0]],[dict(rows[0],title='wrong')]+rows[1:],[dict(rows[0],state='invalid')]+rows[1:]):
  select(bad);p.wait_for_function("document.getElementById('result').innerText.startsWith('未导入')")
  assert export(p)[0]==rows[0] and p.is_hidden('#preview')
 print('PASS rejected partial, duplicate, wrong chapter and invalid status')
 q=new(sys.argv[1]);data=export(p);p=q;select(data);p.click('#apply');assert export(p)==data
 print('PASS second independent context round trip, 171 rows')
