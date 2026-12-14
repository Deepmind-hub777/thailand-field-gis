"""Run from the repository with Python Playwright and Chromium."""
import os,json
from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
url=(base/'lanna.html').as_uri()
original=(base/'index.html').read_text()
reader=(base/'lanna.html').read_text()
for s in [original,reader]:
    assert '麦吉尔夫雷' in s and '麦吉尔'+'瓦里' not in s
chapters=json.JSONDecoder().raw_decode(reader.split('const chapters=')[1])[0]
assert len(chapters)==12
for lang in ['zh','en','th']:
    manuscript=(base/f'season01/lanna/{lang}.txt').read_text().strip()
    assert manuscript=='\n\n'.join('\n'.join([ch[lang][0],*ch[lang][2:]]) for ch in chapters)
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-zygote','--disable-gpu'])
    for w,l in [(360,'zh'),(320,'th'),(1280,'en')]:
        p=browser.new_page(viewport=dict(width=w,height=850),is_mobile=w<700,has_touch=w<700,offline=True)
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)[:150]))
        p.on('console',lambda m: print(m.text[:125]) if m.type=='error' else None)
        p.add_init_script('window.tracks=[];window.Audio=class extends Audio{constructor(){super();tracks.push(this)}}')
        p.set_default_timeout(4500)
        def until(expr):
            for _ in range(90):
                if p.evaluate(expr):return
                p.wait_for_timeout(75)
            raise AssertionError(expr)
        p.goto(url+'?lang='+l)
        print(l,errors)
        if os.getenv('PREVIEW'):p.screenshot(path='screen'+l+'.png')
        for i in range(12):
            p.select_option('#chapters',str(i))
            assert p.locator('figcaption').count()==3
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth && !document.body.innerText.includes("undefined")')
            assert p.locator('.sg-pic').first.evaluate('e=>e.offsetWidth>0')
            assert not p.locator('.listen').is_visible()
            assert p.locator('figcaption').all_text_contents()==chapters[i][l][2:]
            assert p.locator('#toggle').is_visible()
            assert p.evaluate("timing[l][page].flat().every(([n,t],j,a)=>n>0&&t>recordings[l][page]&&t<recordings[l][page+1]&&(!j||t>a[j-1][1]))")
            if i in [0,5,11]:
                p.locator('#toggle').click()
                until("!tracks.at(-1).paused&&tracks.at(-1).readyState>=2&&Math.abs(tracks.at(-1).currentTime-recordings[l][page])<2")
                p.locator('#toggle').click()
                assert p.evaluate("tracks.at(-1).paused")
                p.locator('#follow').click()
                p.locator('.phrase').nth(1).click()
                until("!tracks.at(-1).paused&&!tracks.at(-1).seeking&&Math.abs(tracks.at(-1).currentTime-timing[l][page].flat()[1][1])<1.6&&document.querySelectorAll('.phrase')[1].hasAttribute('aria-current')")
                p.evaluate("tracks.at(-1).currentTime=timing[l][page][1][0][1]+.05")
                until("document.querySelectorAll('figcaption')[1].firstChild.hasAttribute('aria-current')")
                p.click('#readmode')
                assert p.evaluate("!tracks.at(-1).paused&&fullText")
                p.click('#readmode')
                assert p.evaluate("!tracks.at(-1).paused&&!fullText")
                p.click('#toggle')
                p.locator('.phrase').last.focus()
                p.keyboard.press('Enter')
                until("!tracks.at(-1).paused&&document.querySelectorAll('figcaption')[2].lastChild.hasAttribute('aria-current')")
                if i==0:
                    p.evaluate("tracks.at(-1).currentTime=recordings[l][page+1]-.35")
                    until("tracks.at(-1).paused&&!document.querySelector('.phrase[aria-current]')")
        p.select_option('#chapters','1')
        p.locator('.foot a').first.click()
        p.wait_for_selector('#regions')
        assert p.evaluate('prov')=='TH-10'
        p.locator('a[href*="lanna.html"]').first.click()
        p.wait_for_selector('#readmode')
        assert p.locator('#chapters').input_value()=='1'
        p.click('#readmode')
        assert p.locator('.transcript p:visible').count()==36
        for i in range(12):
            p.locator(f'[data-cue="{i}"]').click()
            for j in range(55):
                if p.evaluate(f'!tracks.at(-1).paused&&!tracks.at(-1).seeking&&tracks.at(-1).readyState>=2&&Math.abs(tracks.at(-1).currentTime-recordings["{l}"][{i}])<2'):break
                p.wait_for_timeout(80)
            else:raise AssertionError((i,errors))
        assert not errors,errors
        print(l,'PASS')
        p.close()
