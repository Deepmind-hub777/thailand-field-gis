"""Offline touch regression for the review-only mobile map return control."""
import os
import sys
from pathlib import Path
from playwright.sync_api import sync_playwright


def check_return(page):
    back=page.locator('#backtop')
    back.scroll_into_view_if_needed()
    before=page.evaluate('scrollY')
    assert before>0
    snapshot='[tab,en,reg,prov,era,layer,peer,q,zoom,$("map").getAttribute("viewBox")]'
    previous=page.evaluate(snapshot)
    back.tap()
    top=page.locator('#legend').bounding_box()['y']
    assert page.evaluate('scrollY')<before and -1<=top<12, (back.inner_text(),before,top)
    assert page.evaluate('document.activeElement.id')=='map-panel'
    assert page.evaluate(snapshot)==previous


def exercise(browser,url,width,height):
    context=browser.new_context(viewport={'width':width,'height':height},
                                has_touch=True,is_mobile=True,offline=True)
    page=context.new_page()
    page.set_default_timeout(3500)
    errors=[]
    page.on('pageerror',lambda err:errors.append(str(err)))
    page.on('request',lambda r:errors.append(r.url) if not r.url.startswith('file:') else None)
    page.goto(url)
    for lang in ('zh-CN','en'):
        if lang=='en':
            page.locator('#lang').tap()
        assert page.locator('html').get_attribute('lang')==lang
        for tab in range(5):
            page.locator('#tabs button').nth(tab).tap()
            page.locator('#plus').tap()
            check_return(page)
        page.locator('#toggleRegions').tap()
        page.locator('#filters select').select_option('TH-41')
        check_return(page)
        check_return(page)
        page.locator('#toggleRegions').tap()
    assert not errors,errors
    context.close()
    print(width,height,'14 offline taps passed',flush=True)


if __name__=='__main__':
    with sync_playwright() as pw:
        browser=pw.chromium.launch(executable_path=os.getenv('CHROME_BIN'))
        for width,height in ((412,915),(320,680),(390,844),(480,930)):
            exercise(browser,Path(sys.argv[1]).resolve().as_uri(),width,height)
        browser.close()
