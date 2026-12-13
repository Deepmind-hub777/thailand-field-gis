"""Check the 2568 public Education Ministry subset against table 1 and the GD mirror.
No raw rows, lookup tables or school identifiers are written by this tool.
"""
import json
from collections import Counter
from urllib.parse import urlencode,quote
from urllib.request import urlopen

from validate import read,require,fingerprint

API='https://gdcatalog.go.th/api/3/action/'
RESOURCE='7415bd20-ff4c-4401-8c20-54a2da148c35'
ORIGIN='6a4e41b3-7180-4a1f-86b3-a918165752fe'
SOURCE_SHA='46e5318ee5b77d30edb529db5f890e7a6f31d860cde4fabce9d0e449c18ccb98'
# Table 1 of Educational Statistics in Brief 2568. Bangkok, other provinces, country.
CONTROL={10:(160,28845,29005),11:(654,3270,3924),12:(53,997,1050),
         13:(78,798,876),15:(0,1,1)}
NAMES={10: 'สำนักงานคณะกรรมการการศึกษาขั้นพื้นฐาน', 11: 'สำนักงานคณะกรรมการส่งเสริมการศึกษาเอกชน', 12: 'กรมส่งเสริมการเรียนรู้', 13: 'สำนักงานคณะกรรมการการอาชีวศึกษา', 15: 'โรงเรียนมหิดลวิทยานุสรณ์'}
ALL=(1425,54203,55628)
FIELDS=('_id','รหัสสถานศึกษา','จังหวัด','รหัสสังกัด')


def request(action, **params):
    args=urlencode(params,quote_via=quote)
    with urlopen(API+action+'?'+args,timeout=60) as response:
        doc=json.load(response)
    require(doc.get('success') is True,'Official endpoint did not return data')
    return doc['result']


def fetch():
    pkg=request('package_show',id='gdpublish-dataset-15_37')
    resource=next(r for r in pkg['resources'] if r['id']==RESOURCE)
    require(resource['url'].endswith('/'+ORIGIN+'/download/school68.xlsx')
            and '2568' in resource['name'] and resource.get('resource_last_updated_date')=='2025-06-10',
            'MOE release changed')
    agencies=request('datastore_search',resource_id=RESOURCE,fields='รหัสสังกัด,ชื่อสังกัด',distinct='true',limit=50)
    labels=sorted((r['รหัสสังกัด'],r['ชื่อสังกัด']) for r in agencies['records'] if r['รหัสสังกัด'] in CONTROL)
    require(agencies['total']==16 and labels==sorted(NAMES.items()),'Agency list changed')
    result=[]
    for offset in range(0,55000,5000):
        page=request('datastore_search',resource_id=RESOURCE,fields=','.join(FIELDS),
                     sort='_id asc',limit=5000,offset=offset)
        require(page['total']==55000 and len(page['records'])==5000,'Mirror size changed')
        require({item['id'] for item in page['fields']}==set(FIELDS),'Unexpected mirror columns')
        result.extend(page['records'])
    return result


def check_series(rows):
    require(len(rows)==55000,'Mirror coverage')
    provinces={p['th']:p['id'] for p in read('data/geography/provinces.json')}
    seen=set()
    counts=Counter()
    agencies=Counter()
    mapped=Counter()
    for i,row in enumerate(rows,1):
        require(set(row)==set(FIELDS) and row['_id']==i,'Unexpected fields or sequence')
        school=row['รหัสสถานศึกษา']
        require(type(school) is int and len(str(school))==10 and school not in seen,'Invalid or repeated institutional code')
        seen.add(school)
        province=provinces.get((row['จังหวัด'] or '').strip())
        require(province is not None,'Unresolved province')
        agency=row['รหัสสังกัด']
        agencies[agency,province=='TH-10']+=1
        mapped[province]+=1
        if agency in CONTROL:
            counts[province]+=1
    require(set(counts)==set(provinces.values()),'Incomplete MOE province coverage')
    for agency,expected in CONTROL.items():
        b,r=agencies[agency,True],agencies[agency,False]
        require((b,r,b+r)==expected,'MOE jurisdiction mismatch')
    require((counts['TH-10'],sum(counts.values())-counts['TH-10'],sum(counts.values()))==(945,33911,34856),
            'MOE subtotal mismatch')
    b=mapped['TH-10']
    require(tuple(x-y for x,y in zip(ALL,(b,len(rows)-b,len(rows))))==(9,619,628),'Review the all-agency discrepancy')
    require(fingerprint(rows)==SOURCE_SHA,'Mirror changed. Re-audit before use.')
    return dict(sorted(counts.items()))


if __name__=='__main__':
    counts=check_series(fetch())
    require(counts==read('data/review/moe-2568.json')['provinces'],'Province aggregate drift')
    print('Matched MOE only: 77 provinces, 34,856 institutional codes. All-agency difference 628 retained.')
