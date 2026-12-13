"""Deterministic offline review export; never overwrite the tracked website entrypoint."""
import argparse
import re
from pathlib import Path
from build import build, encode, source
from validate import ROOT, read, require, fingerprint

def review_data():
    return {k:read(f'data/review/{f}.json') for k,f in
            [('moe','moe-2568'),('taxonomy','regions'),('religion','religion'),('health','health'),('education','education'),('sources','sources')]}

def check(d):
    base={r['id']:r['region'] for r in read('data/geography/provinces.json')}
    t=d['taxonomy']
    require(set(d)=={'moe','taxonomy','religion','health','education','sources'},'Review input whitelist')
    require(set(t)=={'systems','links'} and set(t['systems'])=={'study','nso2018'},'Taxonomy keys')
    for k, groups in [('study',set(base.values())),('nso2018',{'northern','northeastern','central-ex-bangkok','bangkok','southern'})]:
        system=t['systems'][k]
        require(set(system)=={'vintage','membership','regions'} and set(system['regions'])==groups,'Region vocabulary')
        require(all(isinstance(v,list) and len(v)==2 and all(isinstance(s,str) and re.fullmatch(r'[^<>@/]{1,60}',s) for s in v) for v in system['regions'].values()),'Region label')
    require(t['links']=={k:({'study':v,'nso2018':'bangkok'} if k=='TH-10' else {'study':v}) for k,v in base.items()},'Unverified province crosswalk')
    h=d['health']; require(set(h)=={'source','year','scope','provinces'} and h['source']=='moph2024-health' and h['year']==2024 and h['scope']=='all-77-provinces-inpatient-facilities','Health scope')
    require(set(h['provinces'])==set(base),'Health coverage')
    require(all(isinstance(r,list) and len(r)==2 and all(type(x) is int and x>=0 for x in r) for r in h['provinces'].values()),'Health fields')
    require([sum(r[i] for r in h['provinces'].values()) for i in (0,1)]==[1404,174336],'Health national reconciliation')
    e=d['education']; require(e==dict(source='nso2026-yearbook-education',academicYear=2024,coverage='country-bangkok-rest',bangkok=1446,otherProvinces=53584,country=55030),'Education national-only input')
    m=d['moe']
    require(set(m)=={'source','control','academicYear','referenceDate','scope','provinces'}
            and m['scope']=='moe-only-distinct-institution-codes'
            and m['source']=='moe-gd-2568' and m['control']=='moe-brief-2568'
            and m['referenceDate']=='2025-06-10' and m['academicYear']==2025,'MOE scope')
    counts=m['provinces']
    require(set(counts)==set(base) and all(type(v) is int and v>0 for v in counts.values()),'MOE geography or value')
    require(counts['TH-10']==945 and sum(counts.values())==34856,'MOE reconciliation')
    q=d['religion']; require(set(q)=={'source','year','scope','rows'} and q['source']=='nso2018-religion' and q['year']==2018 and q['scope']=='country-and-original-survey-regions','Religion scope')
    rows=q['rows']; require(set(rows)=={'country',*t['systems']['nso2018']['regions']},'No religion below survey region')
    require(all(isinstance(v,list) and len(v)==4 and all(type(x) is int and x>=0 for x in v) and v[0]>0 and sum(v[1:])<=v[0] for v in rows.values()),'Religion fields')
    require(rows['country'][3]==767624 and sum(v[3] for k,v in rows.items() if k!='country')==767623,'Retain published 1-person discrepancy')
    allowed={'moe-gd-2568':'gdcatalog.go.th','moe-brief-2568':'bict.moe.go.th','nso2018-religion':'www.nso.go.th','moph2024-health':'spd.moph.go.th','nso2026-yearbook-education':'www.nso.go.th','moe-provincial-candidate':'catalog.moe.go.th'}
    from urllib.parse import urlparse
    require(set(d['sources'])==set(allowed),'Review source registry')
    for k,v in d['sources'].items():
        require(set(v)=={'url','locator','publisher','scope','reuse'} and all(isinstance(x,str) and len(x)<250 for x in v.values()),'Source fields')
        u=urlparse(v['url'])
        require(u.scheme=='https' and u.netloc==allowed[k] and not u.query,'Named official source required')
    pins=read('governance/review-v04-manifest.json')
    require(set(pins)==set(d) and all(fingerprint(d[k])==v for k,v in pins.items()),'Changed review inputs')
    return d

def render_review():
    html=build().decode('utf8')
    def once(before,after):
        nonlocal html
        require(html.count(before)==1,'Review integration anchor: '+before[:80])
        html=html.replace(before,after,1)
    db=encode(check(review_data()))
    extension=source('interface/review-v04.js')
    css=source('interface/review-v04.css')
    require('</script' not in extension.lower() and '</style' not in css.lower(),'Unexpected markup')
    once('function paintContent() {','const reviewDb='+db+';\n'+extension+'\nfunction paintContent() {')
    once('return overview + comparison + metrics + sources;','return overview + comparison + religionReview() + metrics + sources;')
    once('$("aside").innerHTML = html;','$("aside").innerHTML = (tab===1?publicServicesReview():tab===2?historicalReadingReview():tab===3?regionalPilot():"") + html;')
    once('机构名录 · 府级汇总','天主教与新教机构选录 · 府级汇总')
    once('DIRECTORY · PROVINCIAL TOTALS','Selected Catholic and Protestant institutions')
    once('已收录机构 · 数字为府内条目数','教会背景机构选录 · 数字为府内条目数')
    html=html.replace('研习版 0.3','研习版 0.4 · 候选')
    html=re.sub(r'(Field GIS[^"\\]*?)0\.3(?=")',r'\g<1>0.4 · Candidate',html,count=1)
    once('</style>',css+'\n</style>')
    return html

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    output=parser.parse_args().output
    require(output.resolve()!= (ROOT/'index.html').resolve(),'Keep the production entrypoint unchanged')
    output.write_text(render_review(),encoding='utf8')
