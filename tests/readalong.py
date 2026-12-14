"""Offline, real MP3s. Run with Playwright Chromium from the repository."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
base=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM'),args=['--no-zygote','--disable-gpu'])
    for name,count in [('index',15),('lanna',12)]:
        for lang,w in [('zh',412),('en',1280),('th',320)]:
            p=b.new_page(viewport={'width':w,'height':860},offline=True,is_mobile=w<740,has_touch=w<740)
            errors=[]
            p.on('pageerror',lambda e:errors.append(str(e)))
            p.add_init_script("window.aa=[];window.Audio=class extends Audio{constructor(){super();aa.push(this)}}")
            p.set_default_timeout(4000)
            p.goto((base/(name+'.html')).as_uri()+'?lang='+lang+('#siamese-gold-1' if name=='index' else ''))
            p.wait_for_selector('.hear')
            def until(expr):
                for _ in range(80):
                    if p.evaluate(expr):return
                    p.wait_for_timeout(60)
                raise AssertionError((name,lang,i,expr,errors))
            n=0
            for i in range(count):
                p.evaluate(f'storyPage({i})')
                assert p.evaluate("""(()=>{
                    const l=th?'th':en?'en':'zh', ps=book[page][th?6:+en].slice(2),ts=timing[l][page].flat().map(c=>c[1]);
                    return document.documentElement.scrollWidth<=innerWidth&&ts.every((t,i)=>t>recordings[l][page]&&t<recordings[l][page+1]&&(!i||t>ts[i-1]))&&
                    [...document.querySelectorAll('#sg figcaption')].every((e,i)=>e.textContent===ps[i])&&document.querySelectorAll('#sg .hear').length===3;
                })()"""),(name,lang,i)
                n+=p.locator('.phrase').count()
                p.click('#follow')
                p.locator('.hear').nth(1).click()
                until("!aa.at(-1).paused&&!aa.at(-1).seeking&&aa.at(-1).readyState>=2&&Math.abs(aa.at(-1).currentTime-timing[th?'th':en?'en':'zh'][page][1][0][1])<1.5")
                p.locator('.phrase').last.click()
                until("!aa.at(-1).paused&&!aa.at(-1).seeking&&document.querySelectorAll('.phrase')[document.querySelectorAll('.phrase').length-1].hasAttribute('aria-current')")
                if i==0:
                    p.click('#readmode')
                    p.click('[data-cue="2"]')
                    until("!aa.at(-1).paused&&aa.at(-1).readyState>=2&&!aa.at(-1).seeking")
                    p.click('#readmode')
                    until("page===2&&!fullText&&!aa.at(-1).paused")
                    p.click('#toggle')
                    p.locator('.sg-pic').nth(1).click()
                    assert p.locator('#sg dialog[open]').count()==1
                    p.keyboard.press('Escape')
            print(name,lang,n,'segments',errors,flush=True)
            assert not errors
            p.close()
