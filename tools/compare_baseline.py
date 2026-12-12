"""Check migration against the exact v0.2 Git blob. No execution of template code."""
from hashlib import sha1
from pathlib import Path
import json
import re
import sys
from validate import check, load, require

BASE = '5a4e18df718717f380b91c35cba07dc89e9794ea'


def compare(file):
    text = Path(file).read_bytes()
    git_id = sha1(b'blob %d\0' % len(text) + text).hexdigest()
    require(git_id == BASE, 'Expected the audited v0.2 index.html')
    html = text.decode('utf8')
    old = json.loads(re.search(r'^const \{P,paths,.*?\}=(.*);$', html, re.M)[1])
    d = check(load())
    geo = {r['id']: r for r in d['provinces']}
    att = {r['id']: r for r in d['attendance']}
    regions = ['north', 'isan', 'central', 'south']
    def urls(r):
        return [d['sources'][k]['url'] for k in r['sources']]
    for legacy, en, pop, churches, attenders, rate, zh, reg in old['P']:
        p = next(p for p in geo.values() if p['legacyId'] == legacy)
        a = att[p['id']]
        require([en, zh, regions[reg]] == [p['en'], p['zh'], p['region']], 'Province drift')
        require([pop, churches, attenders, float(rate[:-1])] ==
                [a['idCardPopulation'],a['churches'],a['attenders'],a['ratePct']], 'Attendance drift')
    require(old['I'] == [[geo[r['province']]['zh'], int(r['tradition']=='protestant'),
                            r['category'], r['zh'], r['en'], urls(r)] for r in d['institutions']], 'Directory drift')
    events = [[r['year'], int(r['tradition']=='protestant'), r['city'], r['zh']['title'],
               r['zh']['body'], int(r['sources'][0][3:]), geo[r['province']]['zh'],
               r['en']['title'], r['en']['body']] for r in d['events']]
    require(old['data'] == events, 'Event drift')
    require(old['loc'] == {t['id']:[t['lon'],t['lat'],t['dx'],t['dy'],t['en']]
                            for t in d['towns']}, 'Town drift')
    require(old['E'] == [[r['zh']['title'], r['en']['title'], r['zh']['context'],
                           r['en']['context'], r['zh']['record'], r['en']['record'], urls(r)]
                          for r in d['regions']], 'Study profile drift')
    for i, ref in enumerate(old['S']):
        row=d['sources'][f'ref{i:02}']
        require([row['zh'],row['url'],row['en']] == ref, 'Reference drift')
    dioc = re.search(r'const dioc=(\[.*?\]);',html)[1]
    require([geo[r['id']]['zh'] for r in d['seats']] == json.loads(dioc.replace("'",'"')), 'Seat drift')
    print('v0.2 matched: provinces, attendance, directory, events, towns, profiles, references, seats')


if __name__ == '__main__':
    compare(sys.argv[1])
