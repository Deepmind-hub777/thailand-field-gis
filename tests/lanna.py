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
        p.goto(url+'?lang='+l)
        print(l,errors)
        if os.getenv('PREVIEW'):p.screenshot(path='screen'+l+'.png')
        for i in range(12):
            p.select_option('#chapters',str(i))
            assert p.locator('article p').count()==3
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth && !document.body.innerText.includes("undefined")')
            assert p.locator('.plate img').evaluate('async e=>{await e.decode();return e.naturalWidth>0}')
            assert not p.locator('.listen').is_visible()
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
