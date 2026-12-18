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
        for i in range(9):
            p.goto(url+'#E%02d'%(i+2))
            p.reload()
            assert p.locator('article').count()==3
            assert p.evaluate("document.documentElement.lang").startswith(l)
            assert p.evaluate("document.documentElement.scrollWidth<=innerWidth")
            assert p.locator('#refs a').count()>0
            assert p.locator('audio').count()==1
            p.wait_for_function('player.readyState>=1')
            assert p.evaluate("player.src.endsWith('/'+(location.hash==='#E02'?'':'e'+Number(location.hash.slice(2))+'-')+lang[k]+'.mp3')")
            for a in range(3):
                p.locator('article .solid').nth(a).click()
                p.wait_for_timeout(235)
                assert p.evaluate('([i,j])=>Math.abs(player.currentTime-cues[i][lang[k]][j][0])<1.5',[i,a])
            assert p.evaluate("""i=>cues[i][lang[k]].every((xs,j)=>xs.length===books[i].chapters[j][1][k].split('\\n\\n').length)&&cues[i][lang[k]].flat().every((x,i,a)=>x<player.duration&&(!i||x>a[i-1]))""",i)
            assert p.evaluate('!player.paused')
            p.locator('.copy p').last.click()
            p.wait_for_timeout(240)
            assert p.evaluate('i=>Math.abs(player.currentTime-cues[i][lang[k]][2].at(-1))<1.5',i)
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
