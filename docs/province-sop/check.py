"""Run python3 check.py [optional path to v05/index.html]. No network required."""
import csv,json,re,sys
from pathlib import Path
root=Path(__file__).resolve().parent
def read(name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def require(ok,msg):
    if not ok: raise SystemExit('FAIL '+msg)
ps=read('provinces.csv')
ds=read('districts.csv')
P={p['id']:p for p in ps}
require(len(P)==len(ps)==77,'province count or duplicate')
require(len(ds)==len(set(r['district'] for r in ds))==928,'district count or duplicate')
counts={k:[0,0,0] for k in P}
seen=set()
shared=set()
for row in ds:
    d=row['district']
    k='TH-'+d[:2]
    require(k in P and re.fullmatch('[0-9]{4}',d) and row['th'] and row['en'],d)
    counts[k][0]+=1
    shapes=row['subdistrict_shapes'].split()
    require(shapes,d+' missing shapes')
    for shape in shapes:
        codes=shape.split('+')
        if len(codes)>1: shared.add(d)
        counts[k][2]+=1
        for code in codes:
            require(re.fullmatch(d+'[0-9]{2}',code) and code not in seen,code+' invalid parent or duplicate')
            seen.add(code)
            counts[k][1]+=1
require(shared==set('1009 1014 1026 1034 1044 1047 1050'.split()),'shared boundaries changed, review source version')
require(len(seen)==7436 and sum(r[2] for r in counts.values())==7425,'subdistrict or shape count')
for k,p in P.items():
    require(counts[k]==[int(p[x]) for x in ('districts','subdistricts','shapes')],k+' totals')
    require(p['nsoReg2020'] in {'1','2','3','4','5'} and (p['nsoReg2020']=='1')==(k=='TH-10'),k+' NSO')
    require(p['status'] in ('reference','unassessed','in_review','accepted'),k+' status')
    require(all(p[x].strip() for x in ('zh','en','th')),k+' names')
if len(sys.argv)>1:
    doc=Path(sys.argv[1]).read_text(encoding='utf8')
    get=lambda s:json.JSONDecoder().raw_decode(doc.split('const '+s+'=',1)[1].lstrip())[0]
    db=get('db')['provinces']
    links=get('reviewDb')['taxonomy']['links']
    require(len(db)==77 and {p['id'] for p in db}==set(P)==set(links),'atlas coverage')
    for p in db:
        k=p['id']
        require(all(p[x]==P[k][x] for x in ('zh','en','th')) and links[k]['nsoReg2020']==P[k]['nsoReg2020'],k+' atlas mismatch')
    print('PASS v05 names and NSO region assignments')
print('PASS inventory only: 77 / 928 / 7436 codes / 7425 shapes')
