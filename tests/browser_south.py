"""Exercise the real five-province shortcut on the offline distribution."""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'))
    for width, height in [(412,915), (320,680), (390,844), (1280,900)]:
        phone = width < 761
        page = browser.new_page(viewport=dict(width=width,height=height),
                                is_mobile=phone, has_touch=phone, offline=True)
        page.set_default_timeout(3000)
        errors = []
        page.on('pageerror', lambda e: errors.append(str(e)))
        page.on('request', lambda r: errors.append(r.url) if not r.url.startswith('file:') else None)
        page.goto(Path(sys.argv[1]).resolve().as_uri())
        for lang in ['zh', 'en']:
            if lang == 'en':
                page.locator('#lang').click()
            for scope in [0, 2, 4]:
                page.locator('#regions button').nth(scope).click()
                for metric in ['5','3','4']:
                    page.locator('#filters select').nth(1).select_option(metric)
                    shortcut = page.locator('#filters button')
                    (shortcut.tap if phone else shortcut.click)()
                    panel = page.locator('#aside .card').filter(has_text='宋卡' if lang=='zh' else 'Songkhla').first
                    box = panel.bounding_box()
                    assert 0 <= box['y'] and box['y']+box['height'] <= height, (width, box)
                    assert panel.locator('h3').evaluate('h=>document.activeElement===h')
                    assert panel.locator('button').evaluate_all('els=>els.map(e=>e.dataset.id)') == [
                        'TH-90','TH-91','TH-94','TH-95','TH-96']
                    assert page.locator('#polys path').count()==14
                    assert page.locator('#filters select').nth(1).input_value()==metric
                    assert page.evaluate('document.body.scrollWidth<=innerWidth')
                    assert not errors, errors
        print(width,'passed 18 shortcut checks')
        page.close()
    browser.close()
