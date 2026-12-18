"""Offline E02–E10 reading, paragraph playback, and reciprocal GIS navigation."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--disable-gpu','--no-zygote'])
    for l,w in [('zh',412),('en',1280),('th',320)]:
        p=b.new_page(offline=True,viewport=dict(width=w,height=820),is_mobile=w<700,has_touch=w<700)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.set_default_timeout(8000)
        url=(root/'season.html').as_uri()+'?lang='+l
        p.goto(url+'#E02')
        assert p.locator('audio').count()==1
        p.locator('article .solid').first.click()
        p.wait_for_timeout(950)
        assert p.evaluate("!player.paused && player.currentTime>0")
        for a in range(3):
            p.locator('article .solid').nth(a).click()
            p.wait_for_timeout(410)
            assert p.evaluate('j=>Math.abs(player.currentTime-cues[lang[k]][j][0])<1.5',a)
        assert p.evaluate("""()=>cues[lang[k]].every((xs,j)=>xs.length===books[0].chapters[j][1][k].split('\\n\\n').length)&&cues[lang[k]].flat().every((x,i,a)=>x<player.duration&&(!i||x>a[i-1]))""")
        for i in range(9):
            p.goto(url+'#E%02d'%(i+2))
            p.reload()
            if i==7:
                assert p.locator('article, audio, #map a, #refs a').count()==0
                assert p.locator('#period').inner_text()
                p.click('#next')
                p.wait_for_selector('article')
                assert p.url.endswith('#E10')
                continue
            assert p.locator('article').count()==3
            assert p.evaluate("document.documentElement.lang").startswith(l)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert p.locator('#refs a').count()>0
            assert p.locator('audio').count()==int(i==0)
            p.locator('article .pic').first.click()
            p.locator('dialog button').click()
            if i==0:p.screenshot(path='/tmp/season-'+l+'.png')
            p.locator('#map a').first.click()
            p.wait_for_selector('#aside a[href*="season.html"][href$="#E%02d"]'%(i+2))
            p.locator('#aside a[href*="season.html"][href$="#E%02d"]'%(i+2)).first.click()
            p.wait_for_selector('article')
            assert p.evaluate('k')==['zh','en','th'].index(l)
        assert not errors,errors
        print(l,w,'PASS',flush=True)
        p.close()
    b.close()
