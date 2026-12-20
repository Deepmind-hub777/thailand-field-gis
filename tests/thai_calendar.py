"""Offline Thai story dates including original read-along transcripts."""
import os,re
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
url=Path(os.getenv('READER',root/'season.html')).resolve().as_uri()
ce=re.compile(r'ค\.ศ\.|ปีหนึ่งพันแปดร้อย|(?<!\d)(?:1[6-9]\d\d|20[0-2]\d)(?!\d)')
def check(label,text):
    assert not ce.search(text),(label,ce.findall(text))
    assert 'พ.ศ.' in text,label
check('album',re.sub(r'https?://[^)\s]+','',(root/'docs/album-th.md').read_text()))
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM','/usr/bin/chromium'),args=['--disable-gpu','--no-zygote'])
    p=browser.new_page(offline=True,viewport={'width':390,'height':840})
    p.goto(url+'?lang=th',timeout=120000)
    for i in range(11):
        e=f'E{i:02d}'
        p.select_option('#episode',e)
        check(e,p.locator('body').inner_text())
        if i<2:
            p.click('#hint button')
            check(e+' transcript',p.locator('body').inner_text())
    browser.close()
print('Thai calendar OK: E00–E10, two transcripts, reference text')
