"""Local Chromium regression. No external requests or credentials required."""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

URL = (Path(sys.argv[1]).resolve() if len(sys.argv)>1 else Path(__file__).resolve().parents[1] / 'index.html').as_uri()


def exercise(browser, width, height):
    mobile = width < 761
    context = browser.new_context(viewport={'width': width, 'height': height},
                                  is_mobile=mobile, has_touch=mobile, offline=True)
    p = context.new_page()
    p.set_default_timeout(3500)
    errors, network = [], []
    p.on('pageerror', lambda e: errors.append(str(e)))
    p.on('console', lambda msg: errors.append(msg.text) if msg.type == 'error' else None)
    p.on('request', lambda req: network.append(req.url) if not req.url.startswith('file:') else None)
    p.goto(URL)
    at, js = p.locator, p.evaluate
    assert at('#polys path').count() == 77, errors
    assert at('#tabs button').count() == 5
    for is_en in (False, True):
        if is_en:
            at('#lang').click()
        for tab in range(5):
            at('#tabs button').nth(tab).click()
            for i, count in enumerate((77,17,20,26,14)):
                at('#regions button').nth(i).click()
                assert at('#polys path').count() == count
                assert js('document.body.scrollWidth <= innerWidth'), (width, tab, i)
                assert js("!document.body.innerText.includes('undefined')")
                if is_en:
                    assert js(r"!/[\u3400-\u9fff]/.test(document.body.innerText.replace('中文',''))"), (width, tab, i)
                if tab == 4:
                    assert at('#map .population').count() == count
                    assert at('#map .permits').count() == count
                    assert at('[data-metric]').count() == 8
    assert js('en && tab===4 && reg===3')
    at('#regions button').first.click()
    assert js("comparisonPair()[0]==='TH-10'")
    assert '0.37%' in at('.pair').inner_text()
    assert at('tr[data-metric=registered] td').first.inner_text() == '5,455,020'
    assert at('tr[data-metric=permits] td').first.inner_text() == '3,405'
    at('#filters .layer input').first.uncheck()
    assert at('.population').count() == 0 and at('.permits').count() == 77
    at('#filters .layer input').last.uncheck()
    assert at('.permits').count() == 0
    # Exercise SVG hit testing on an interior point, without relying on bounding-box centres.
    at('#map').scroll_into_view_if_needed()
    point = js("""() => {
        const [x,y]=centers['TH-40'];
        const pt=new DOMPoint(x,y).matrixTransform($('map').getScreenCTM());
        return [pt.x,pt.y];
    }""")
    (p.touchscreen.tap if mobile else p.mouse.click)(*point)
    assert js("prov==='TH-40'"), (width,point,js("prov"))
    at('.chooseArea select').first.select_option('TH-10')
    at('.chooseArea select').last.select_option('TH-95')
    assert js("comparisonPair().join()==='TH-10,TH-95'")
    for year, value in ((2021,'588,899'),(2022,'627,732'),(2023,'675,979')):
        at('#aside .bar button').nth(year-2021).click()
        assert value in at('.pair').inner_text()
        assert str(year) in at('#legend').inner_text()
        assert '2024' in at('tr[data-metric=registered]').inner_text()
        assert '2025-03-17' in at('tr[data-metric=permits]').inner_text()
    assert '14.8%' in at('#aside table').first.inner_text()
    for key in ['registered','density','municipal','permits','insured','gpp','total','forest']:
        at('.metric').select_option(key)
        assert js("Array.from(document.querySelectorAll('#polys path')).every(p=>p.getAttribute('fill')===colorFor(p.dataset.id))")
    # Reject unauthorized columns, nonexistent geography, unknown years and false backdating.
    assert js("""() => [['TH-10','faith',2024],['TH-10','attenders',2024],['TH-10','__proto__',2024],
         ['TH-00','gpp',2023],['TH-10','total',2024],['TH-10','forest',2022],
         ['TH-10','permits',2024]].every(args=>{
        try { stat(...args); return false; } catch(e) {return e instanceof RangeError}
    })""")
    assert js("""()=>db.provinces.every(({id})=>Object.keys(cuts).every(k=>Number.isFinite(observation(id,k))))""")
    at('#lang').click()
    assert js("!en && comparisonPair().join()==='TH-10,TH-95' && !showPopulation && !showPermits")
    at('#plus').click()
    assert js("zoom>1")
    box=at('#map').bounding_box()
    x,y=box['x']+box['width']/2,box['y']+box['height']/2
    before=js('px')
    p.mouse.move(x,y)
    p.mouse.down()
    p.mouse.move(x+28,y+7,steps=5)
    p.mouse.up()
    assert js("px") != before
    at('#fit').click()
    assert js("zoom===1")
    at('#tabs button').nth(0).click()
    at('#regions button').first.click()
    assert '398,803' in at('#aside .focus').inner_text()
    at('#filters select').nth(2).select_option('TH-95')
    assert '513' in at('#aside .focus').inner_text()
    assert at('#aside .focus a').get_attribute('href').endswith('?locationId1=3446')
    at('#aside .card').nth(1).locator('button').first.click()
    assert js("prov===''")
    at('#filters select').first.select_option('1')
    assert at('#aside .entry').count() == 11
    assert '1,145' in at('#aside').inner_text() and '4,175' in at('#aside').inner_text()
    at('#aside .flex button').first.click()
    assert js('tab===1 && den===0')
    at('#filters select').first.select_option('2')
    assert js('inst().length===42')
    at('#filters select').nth(1).select_option('P')
    assert js("inst().length>0 && inst().every(r=>['P','PS'].includes(r[2]))")
    at('#filters select').nth(1).select_option('A')
    at('#query').fill('合艾')
    assert js('inst().length===2')
    at('#lang').click()
    assert js('inst().length===2 && en')
    at('#tabs button').nth(2).click()
    slider=at('input[type=range]')
    slider.press('Home')
    assert at('#aside .entries details').count() == 3
    slider.press('End')
    assert at('#aside .entries details').count() == 30
    at('#filters input[type=checkbox]').uncheck()
    assert js('historyList().every(e=>e[0]>=2020)')
    at('#filters button').first.click()
    assert js('era===0 && timer!==null')
    at('#filters button').first.click()
    assert js('timer===null')
    at('#tabs button').nth(3).click()
    at('#regions button').last.click()
    at('#lang').click()
    assert js('!en && reg===3 && tab===3')
    assert at('#aside .stats').count()==1
    assert not errors, errors
    assert not network, network
    context.close()
    print(width, height,'touch' if mobile else 'desktop', '50 states + interactions passed, no browser errors or external requests',flush=True)


if __name__ == '__main__':
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'))
        print('Chromium',b.version,flush=True)
        for viewport in ((390,844), (1280,900), (320,680), (768,1024)):
            exercise(b,*viewport)
        b.close()
