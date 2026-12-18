"""Run with Python + Playwright Chromium. Set CHROMIUM to use a local executable."""
from pathlib import Path
import os
from playwright.sync_api import sync_playwright
url = (Path(__file__).resolve().parents[1]/'index.html').as_uri()
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'), args=['--disable-gpu','--no-zygote'])
    for width, language in [(320,'th'), (360,'zh'), (1280,'en')]:
        page = browser.new_page(viewport=dict(width=width,height=845),offline=True,has_touch=width<760,is_mobile=width<760)
        errors = []
        page.on('pageerror',lambda e:errors.append(str(e)[:120]))
        page.set_default_timeout(6500)
        page.goto(url+'?lang='+language)
        assert not page.locator('.listen').is_visible()
        assert not page.locator('a[download]').count()
        page.click('#readmode')
        assert page.locator('.transcript p:visible').count()==45
        page.click('#say')
        page.wait_for_timeout(500)
        assert not page.locator('#aerr').is_visible()
        assert page.locator('#say').inner_text().startswith('Ⅱ')
        page.click('#readmode')
        assert not page.locator('.listen').is_visible()
        page.evaluate('''()=>{
          function check(ok,label){if(!ok)throw Error(label)}
          check(P.length===77&&new Set(P.map(r=>r[0])).size===77,'province keys');
          check(idsForMap.length===9&&contextualMetrics.every(x=>!x.mappable),'eligibility');
          const eventIds=new Set(data.map(e=>e[10])),keys=new Set();
          check(eventIds.size===data.length&&eventIds.has('H030'),'unique events');
          for(const link of db.storyLinks){
            const e=data.find(e=>e[10]===link.event),i=link.chapter-1;
            const key=[link.episode,i,link.event].join('/');
            check(['E00','E01'].includes(link.episode)&&['context','direct'].includes(link.kind)&&!keys.has(key),key);
            keys.add(key);
            check(e&&e[5].length&&e[5].every(id=>db.sources[id]?.url)&&e[9]?.length===2,key);
            check((link.episode==='E00'?book[i]?.[2]:lannaPlaces[i])?.includes(e[6]),key);
          }
          check(['E00/0/H034','E00/5/H034','E00/4/H032','E01/4/H032'].every(k=>keys.has(k)),'shared history');
          change(0);
          const ids=[0,1,2,3,4];
          for(const k of idsForMap){
            switchMetric(k);
            const m=publicMetrics[k];
            check(m.sourceIds.every(id=>db.sources[id]||reviewDb.sources[id]),'source');
            check(P.every(r=>Number.isFinite(val(r))),'observations');
            if(m.aggregation==='sum')check(ids.reduce((n,i)=>n+aggregate(P.filter(r=>inArea(r,i)),k),0)===aggregate(P,k),'sum');
            for(const i of [-1,...ids]){
              scope(i);
              check(document.querySelectorAll('#polys path').length===[77,17,20,25,14,1][i+1],'map coverage');
              check(!/undefined|NaN/.test($('aside').textContent)&&document.documentElement.scrollWidth<=innerWidth,'layout');
              const a=group(), sum=fn=>a.reduce((n,r)=>n+fn(r[0]),0);
              if(k===5)check(aggregate(a,k)===100*sum(id=>counts.get(id).attenders)/sum(id=>counts.get(id).idCardPopulation),'rate');
              if(k===10)check(aggregate(a,k)===10000*sum(id=>reviewDb.health.provinces[id][1])/sum(id=>stat(id,'registered',2024)),'beds');
              if(k===7&&a.length>1)check(aggregate(a,k)===null,'per capita');
            }
          }
          check(aggregate(P,3)===16549&&contextualMetrics[0].value===4175,'units');
          check(aggregate(P,8)===1404&&aggregate(P,9)===174336&&aggregate(P,11)===34856,'services');
          check(showValue(aggregate([by('TH-58')],5),5)==='9.08%','example');
          for(let t of [1,2,3,4,0]){
            change(t);
            check($('regions').children.length===(t===3?5:6),'regions');
            for(let i of (t===3?[-1,0,1,2,3]:[-1,...ids])){
              scope(i);
              check(document.documentElement.scrollWidth<=innerWidth,'tab width');
            }
          }
          change(4);switchRegionReference();choose('TH-10',false);
          check(regCode('TH-10')==='1'&&$('regResult').textContent.includes(regTitle('1')),'Bangkok');
          storyPage(1);
        }''')
        page.locator('.event-links button').first.click()
        assert page.locator('#event-H002').evaluate('e=>e.open')
        page.click('#event-H002 button')
        assert page.locator('#sg-ch').input_value()=='1'
        page.locator('.event-links button').last.click()
        page.locator('#course details summary').last.click()
        assert page.locator('#course h3').count()==4
        page.locator('#lab button').nth(1).click()
        assert '9.08%' in page.locator('#legend').inner_text()
        page.goto(url+'?lang='+language+'&read=full')
        assert page.locator('.transcript p:visible').count()==45
        page.goto(url+'?lang='+language+'&start=class#orientation')
        assert page.locator('#course').is_visible()
        assert not errors,errors
        print(width,language,'PASS')
        page.close()
    browser.close()
