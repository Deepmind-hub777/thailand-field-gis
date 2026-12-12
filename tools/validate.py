"""Validate the public export only. No directory discovery or remote downloads."""
from pathlib import Path
from collections import Counter
import json
from urllib.parse import urlparse
import re
from hashlib import sha256
from jsonschema import Draft202012Validator, FormatChecker
from shapely.geometry import shape, Point
from shapely import coverage_is_valid

ROOT = Path(__file__).resolve().parents[1]
FILES = {
    'land': 'data/geography/forest.json',
    'population': 'data/population/registration.json',
    'services': 'data/community-needs/services.json',
    'economy': 'data/economy/gpp.json',
    'provinces': 'data/geography/provinces.json',
    'boundary': 'data/geography/provinces.geojson',
    'attendance': 'data/churches/attendance.json',
    'national': 'data/churches/national.json',
    'seats': 'data/churches/seats.json',
    'institutions': 'data/institutions/catalog.json',
    'events': 'data/history/events.json',
    'towns': 'data/history/towns.json',
    'regions': 'data/culture/regions.json',
    'sources': 'sources/registry.json',
}

def read(path):
    p = ROOT / path
    if p.is_symlink() or not p.resolve().is_relative_to(ROOT):
        raise ValueError('Input outside the public tree')
    return json.loads(p.read_text(encoding='utf8'))

def require(ok, why):
    if not ok:
        raise ValueError(why)

def load():
    return {k: read(path) for k,path in FILES.items()}

def unique(rows, key='id'):
    values={row[key] for row in rows}
    require(len(values)==len(rows), 'duplicate '+key)
    return values

def check(d):
    schema=read('schemas/atlas.schema.json')
    errors=Draft202012Validator(schema,format_checker=FormatChecker()).iter_errors(d)
    error=next(errors,None)
    if error:
        raise ValueError('Schema violation: '+error.json_path)
    sources=d['sources']
    for rec in sources.values():
        u=urlparse(rec['url'])
        require(u.hostname and not u.username and not u.password and not re.search(
            r'(?i)(token|secret|signature|api_key|auth|password)=',rec['url']), 'unsafe source')
    for layer,rows in d.items():
        if layer=='sources':continue
        if layer=='boundary':rows=[f['properties'] for f in rows['features']]
        for record in rows if isinstance(rows,list) else [rows]:
            refs=record.get('sources',[]) + ([record['source']] if 'source' in record else [])
            require(all(k in sources for k in refs),'unresolved reference in '+layer)
            for key in ('zh','en'):
                if key in record:
                    text=json.dumps(record[key],ensure_ascii=False)
                    require(not re.search(r'@|https?://|(?:\+?66|0)[ -]?\d(?:[ -]?\d){7,9}',text),'contact in narrative')
    provinces=d['provinces']
    ids=unique(provinces)
    require(len(ids)==77 and all(p['id']=='TH-'+p['cwt'] for p in provinces),'CWT mapping')
    for k in ('legacyId','zh','en','th'):unique(provinces,k)
    require(Counter(p['region'] for p in provinces)=={'north':17,'isan':20,'central':26,'south':14},'region partition')
    features=d['boundary']['features']
    require(unique(features)==ids,'coverage')
    shapes={}
    for f in features:
        geom=shape(f['geometry'])
        pr=f['properties']
        require(f['id']==pr['id'] and geom.is_valid and geom.contains(Point(pr['anchor'])),'boundary/anchor')
        shapes[f['id']]=geom
    require(coverage_is_valid(list(shapes.values())),'boundary overlap or mismatched edge')
    require(unique(d['attendance'])==ids,'eSTAR coverage')
    for row in d['attendance']:
        require(abs(100*row['attenders']/row['idCardPopulation']-row['ratePct'])<=.005001,'denominator')
    require(unique(d['seats'])<=ids,'diocese')
    require(unique(d['regions'])=={r['region'] for r in provinces},'regional profiles')
    unique(d['towns'])
    towns={t['id']:Point(t['lon'],t['lat']) for t in d['towns']}
    for k in ('events','institutions'):
        unique(d[k])
        for row in d[k]:
            require(row['province'] in ids,'unknown province')
            if k=='events':
                require(row['city'] in towns and shapes[row['province']].contains(towns[row['city']]),'town/province mismatch')
                require(1567<=row['year']<2026,'extend timeline before adding years')
    for layer in ('land','population','services'):
        require(unique(d[layer])==ids,layer+' coverage')
    require(all(0<=r['municipal']<=r['registered'] and r['registered']>0 for r in d['population']),'municipal denominator')
    for year,status in ((2021,'revised'),(2022,'published'),(2023,'preliminary')):
        year_rows=[r for r in d['economy'] if r['year']==year]
        require(unique(year_rows)==ids and all(r['status']==status for r in year_rows),'time series incomplete')
    # Frozen public-only inputs: changes require an explicit manifest diff.
    manifest=read('governance/public-manifest.json')
    require(set(manifest)==set(FILES),'manifest coverage')
    for key in FILES:
        require(fingerprint(d[key])==manifest[key],'unreviewed input: '+key)
    return d

def fingerprint(value):
    raw=json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
    return sha256(raw.encode()).hexdigest()

if __name__=='__main__':
    print('Validated public inputs:',len(check(load())))
