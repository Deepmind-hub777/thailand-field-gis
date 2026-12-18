"""Offline test for the season's two-way history links."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright

base = Path(__file__).resolve().parents[1].as_uri() + '/'
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'), args=['--no-zygote','--disable-gpu'])
    for lang, width in [('zh',412), ('th',320), ('en',1280)]:
        p = b.new_page(offline=True, viewport={'width':width,'height':840})
        p.set_default_timeout(6000)
        errors = []
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto(base+'index.html?lang='+lang)
        assert p.evaluate('document.documentElement.lang').startswith(lang)
        links = p.evaluate('db.storyLinks')
        titles = p.evaluate('db.lannaTitles')
        p.evaluate("""()=>{
          for(const x of db.storyLinks.filter(x=>x.episode==='E00')){
            storyPage(x.chapter-1);
            Array.from(document.querySelectorAll(".event-links button")).find(b=>b.getAttribute("onclick").includes(x.event)).click();
            const row=document.getElementById('event-'+x.event);
            if(!row.open||!row.querySelector('a[href]'))throw Error(x.event);
            row.querySelector('button[onclick="storyPage('+(x.chapter-1)+')"]').click();
            if(page+1!==x.chapter||!reading)throw Error('return');
          }
        }""".replace("openEvent(''+x.event+'')", "openEvent(\\''+x.event+'\\')"))
        p.goto(base+'lanna.html?lang='+lang+'#5')
        assert p.evaluate("chapters.map(c=>[c.zh[0],c.en[0],c.th[0]])")==titles
        assert p.evaluate("historyLinks.map(({episode,event,chapter,kind})=>({episode,event,chapter,kind}))")==[x for x in links if x['episode']=='E01']
        for x in links:
            if x['episode']!='E01': continue
            p.evaluate('i=>storyPage(i)',x['chapter']-1)
            p.locator('a[href$="#'+x['event']+'"]').click()
            row=p.locator('#event-'+x['event'])
            assert row.evaluate('e=>e.open')
            row.locator('a[href$="#'+str(x['chapter'])+'"]').click()
            p.wait_for_selector('#chapters')
            assert p.evaluate('page+1')==x['chapter'] and p.evaluate('l')==lang
            assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert not errors,errors
        print(lang,len(links),'round trips PASS')
        p.close()
    b.close()
