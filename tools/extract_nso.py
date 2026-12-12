"""Rebuild NSO candidate tables in memory. Never edit the approved data.

python tools/extract_nso.py /path/to/yearbook.pdf
Requires Poppler pdftotext -layout. Reject other editions and incomplete extracts.
"""
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys
from validate import read, require

DIGEST = 'a56cfd6a711bcca0bd676ad668bcb99df73197980adaf45b9715f0ff40ca077c'
TABLES = {
    'registered': (77,'1.5',5), 'zone':(80,'1.6',3),
    'licences':(245,'5.10',9), 'social':(257,'6.5',4),
    'gpp':(342,'10.14',6), 'forest':(621,'21.4',5)
}

def normal(name):
    return re.sub('[^a-z]','',name.lower())

def extract(pdf):
    require(sha256(Path(pdf).read_bytes()).hexdigest()==DIGEST, 'unexpected edition')
    ids={normal(p['en']):p['id'] for p in read('data/geography/provinces.json')}
    # The first part of this name wraps onto the preceding PDF line.
    ids.update(ayutthaya='TH-14',siayutthaya='TH-14')
    tables={}
    for key,(start,table,width) in TABLES.items():
        text=subprocess.check_output(['pdftotext','-layout','-f',str(start),'-l',str(start+2),pdf,'-'],encoding='utf8')
        require(('Table '+table+' ') in text, key+' header')
        rows={}
        for line in text.splitlines():
            id=ids.get(normal(re.split('[0-9]',line)[-1]))
            if not id or not re.search('[0-9]',line):
                continue
            numbers=re.findall(r'\d[\d,]*(?:\.\d+)?',line)
            require(len(numbers)==width and id not in rows, 'ambiguous '+key+' '+id)
            rows[id]=[(float if '.' in v else int)(v.replace(',','')) for v in numbers]
        require(len(rows)==77,key+' incomplete')
        tables[key]=rows
    out={'land':[],'population':[],'economy':[],'services':[]}
    for id in sorted(set(ids.values())):
        pop=tables['registered'][id]
        zone=tables['zone'][id]
        require(pop[0]==sum(pop[1:3])==sum(zone[:2]),'population cross-check '+id)
        out['population'].append(dict(id=id,year=2024,registered=pop[0],density=pop[4],municipal=zone[0],sources=['nso15','nso16']))
        out['land'].append(dict(id=id,year=2024,forestPct=tables['forest'][id][4],source='nso214'))
        out['services'].append(dict(id=id,licensedSales2025=tables['licences'][id][0],insured332024=tables['social'][id][1],sources=['nso510','nso65']))
        gpp=tables['gpp'][id]
        for i in range(3):
            out['economy'].append(dict(id=id,year=2021+i,gppMillionBaht=gpp[i],perCapitaBaht=gpp[i+3],status=['revised','published','preliminary'][i],source='nso1014'))
    return out

if __name__=='__main__':
    from validate import load
    existing=load()
    for k,v in extract(sys.argv[1]).items():
        require(existing[k]==v,k+' mismatch')
        print(k,len(v),'matched')
