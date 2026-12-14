"""Offline unless ATLAS_URL is explicitly set. No persistent learner data."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
url=os.environ.get('ATLAS_URL',Path(__file__).resolve().parents[1].as_uri()+'/')
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-zygote','--disable-gpu'])
    for w,l in [(320,'th'),(412,'zh'),(1280,'en')]:
        errors=[]
        p=b.new_page(viewport={'width':w,'height':830},is_mobile=w<700,has_touch=w<700,offline=url.startswith('file'))
        p.on('pageerror',lambda e:errors.append(str(e)[:120]))
        p.set_default_timeout(8000)
        p.goto(url+'index.html?lang='+l+'#orientation')
        assert p.locator('#course').is_visible()
        for i in range(4):
            p.locator('#course nav button').nth(i).click()
            assert p.evaluate("document.querySelector('#course').scrollWidth<=document.querySelector('#course').clientWidth")
            feedback=set()
            for j in range(3):
                p.locator('#answers button').nth(j).click()
                feedback.add(p.locator('#feedback').inner_text())
            assert len(feedback)==3 and all(feedback)
            for check in p.locator('#course input').all():check.check()
            assert '✓' in p.locator('#progress').inner_text()
            p.locator('#course summary').first.click()
        assert '4/4' in p.locator('#course .topBar').inner_text()
        for j in [2,1,0]:
            p.locator('#course .topBar button').nth(j).click()
            assert p.evaluate('field.i===3&&field.done.every(x=>x===3)')
        p.locator('#course nav button').nth(2).click()
        p.locator('#course .case button').click()
        assert p.evaluate('tab===3')
        p.click('#backClass')
        assert p.evaluate('field.i===2')
        p.locator('#course nav button').nth(1).click()
        p.locator('#course .case button').click()
        p.wait_for_selector('#chapters')
        assert p.locator('#chapters').input_value()=='5'
        p.click('#home')
        p.wait_for_selector('#course')
        assert p.evaluate('field.i===1')
        p.locator('#course nav button').first.click()
        p.click('#course .city')
        p.wait_for_selector('#zones')
        assert 'from=class&' in p.url
        p.click('#back')
        p.wait_for_selector('#course')
        p.keyboard.press('Escape')
        p.locator('#tabs .city').click()
        p.goto(url+'bangkok.html?lang='+l+'#1001')
        p.wait_for_selector('#p1001')
        assert p.evaluate("""()=>{
          if(data.length!==50||new Set(data.map(r=>r[0])).size!==50||sum(data,5)!==5455020||Math.abs(sum(data,6)-1568.65)>.001||sum(data,7)!==437||sum(data,8)!==258316||data.flatMap(r=>r[12]).length!==180)throw Error('totals');
          if(data.some(r=>!r[13].every(id=>data.find(a=>a[0]===id)[13].includes(r[0]))))throw Error('adjacency');
          if(data.some(r=>!document.getElementById('p'+r[0]).isPointInFill(Object.assign(document.querySelector('svg').createSVGPoint(),{x:r[9],y:r[10]}))))throw Error('label');
          for(const r of data){
            document.getElementById('p'+r[0]).dispatchEvent(new MouseEvent('click',{bubbles:true}));
            if(sel!==r||!document.querySelector('#info').textContent.includes(name(r))||document.documentElement.scrollWidth>innerWidth)throw Error(r[0]);
          }return true
        }""")
        for j in range(5):
            p.select_option('#mode',index=j)
            assert p.locator('svg path').count()==50
        for i,n in enumerate([50,9,10,9,7,8,7]):
            p.locator('#zones button').nth(i).click()
            assert p.locator('#names option').count()==n+1
        p.locator('#zones button').first.click()
        p.fill('#lookup','พระบรมมหาราชวัง')
        p.click('#matches button')
        assert p.url.endswith('#1001')
        p.click('#plus')
        p.click('#center')
        p.click('#reset')
        p.locator('[data-near]').first.click()
        assert not p.url.endswith('#1001')
        p.select_option('#names','1039')
        for lang in ['en','th','zh',l]:
            p.click('[data-l="'+lang+'"]')
            assert p.locator('#names').input_value()=='1039'
        p.click('#back')
        p.wait_for_selector('#regions')
        assert p.evaluate("prov==='TH-10'&&reg===4")
        assert p.locator('#tabs .city').is_visible()
        assert not errors,errors
        print(w,l,'PASS')
        p.close()
    b.close()
