from playwright.sync_api import sync_playwright
from pathlib import Path
import os
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
 for w in ([int(os.environ['WIDTH'])] if 'WIDTH' in os.environ else [390,1440]):
  p=b.new_page(viewport={'width':w,'height':844},offline=True)
  p.set_default_timeout(18000)
  errors=[]
  p.on('pageerror',lambda e:errors.append(str(e)))
  p.on('request',lambda r: errors.append(r.url[:60]) if r.url.startswith('http') else None)
  p.goto(Path('index.html').resolve().as_uri()+'?ep=E10&lang=th')
  assert p.locator('html').get_attribute('lang')=='th' and p.locator('select').input_value()=="10"
  for i,l in enumerate(['zh-CN','en','th']):
   for j,n in enumerate([6,7,5,6,6,6,5,5,5,5,5]):
    p.locator('#langs button').nth(i).click()
    p.select_option('select',str(j))
    assert f"ep=E{j:02d}&" in p.url
    p.reload()
    assert p.locator('small').inner_text()==f'E{j:02d}'
    assert p.locator('#art img').get_attribute('alt') not in ('','undefined',None)
    assert p.evaluate("""[...document.querySelectorAll('sup a')].every(a=>document.querySelector(a.hash).textContent.trim() && (document.querySelector(a.hash).querySelector('a') || ['0#r2','0#r3','2#r3'].includes(document.querySelector('select').value+a.hash)))""")
    assert p.locator('select').input_value()==str(j)
    assert p.locator('h2').count()==n and p.locator('html').get_attribute('lang')==l
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth && [...document.links].every(a=>a.protocol==="https:"||a.pathname!==location.pathname||!a.hash||!!document.getElementById(a.hash.slice(1)))')
    p.click('#art')
    assert p.evaluate('document.querySelector("dialog img").naturalWidth')==1536
    p.click('#close')
    assert p.locator('.frame').count()==n*3
    assert p.evaluate("""async()=>{const strips=[...document.querySelectorAll('.strip')];
      await Promise.all([...document.querySelectorAll('.strip img')].map(x=>x.decode()));
      return strips.every(s=>{
       let a=[...s.querySelectorAll('img')];
       return a.length===3 && a.every((x,k)=>{
        const box=x.parentElement.getBoundingClientRect(),r=x.getBoundingClientRect();
        return x.naturalWidth===1500 && x.naturalHeight===328 && Math.abs(box.left-r.left-k*box.width)<1 && Math.abs(box.height-r.height)<1 && x.alt;
       }) && (innerWidth>720 ? a[0].y===a[1].y : a[1].y>a[0].y)
      })
    }""")
    assert p.evaluate("""()=>{
      const compact=t=>t.replace(/\\s/g,'');
      let sections=[...document.querySelectorAll('section')];
      if(!sections.every(s=>s.querySelectorAll('figcaption').length===3 && [...s.querySelectorAll('figcaption')].every(f=>f.textContent.trim())))return false;
      const content=()=>[...document.querySelectorAll('section')].map(s=>[...s.querySelectorAll('p')].map(p=>p.textContent).join('')).map(compact);
      let before=content();
      document.querySelector('#layout').click();
      const ok=continuous && !document.querySelector('.strip figcaption') && JSON.stringify(before)===JSON.stringify(content());
      document.querySelector('#layout').click();return ok && !continuous;
    }""")
    p.locator('.frame').first.click()
    p.keyboard.press('ArrowLeft')
    assert p.evaluate('active===0')
    p.click('#prev')
    assert p.evaluate('active===slides.length-1')
    p.click('#next')
    assert p.evaluate('active===0')
    p.keyboard.press('Escape')
    assert p.evaluate("""()=>[...document.querySelectorAll(".frame")].every((b,i)=>{
     b.click();let x=document.querySelector('dialog img'),r=x.getBoundingClientRect(),c=x.parentElement.getBoundingClientRect();
     let ok=modal.open && active===i+1 && b.querySelector('img').alt===x.alt && Math.abs(c.left-r.left-i%3*c.width)<1;
     modal.close();return ok
    })""")
    p.locator('aside a').first.click()
    p.locator('sup a').first.click()
    assert p.locator('details[open]').count()
    p.click('footer button')
    assert p.locator('select').input_value()==str((j+1)%11)
    p.click('#plus');p.click('#minus')
  print(w,'PASS',p.url,errors)
  assert not errors
 b.close()
