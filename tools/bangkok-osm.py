"""Build a separate ODbL layer for the seven Bangkok detail maps.
Run from repository root with Python 3.10+, osmium, shapely >=2.1 and pyproj.
Usage: python tools/bangkok-osm.py Bangkok.osm.pbf way.json > /tmp/bkk.json
"""
import osmium as osm, shapely as sh, json, sys
from pathlib import Path
from pyproj import Transformer
from shapely import Polygon
html=Path('v05/bangkok.html').read_text()
data=json.JSONDecoder().raw_decode(html.split('const data=')[1])[0]
target={x[0]:x for x in data if x[0] in '1009 1014 1026 1034 1044 1047 1050'.split()}
lookup={}
for k,x in target.items():
 for i,n in enumerate(x[12]):lookup['แขวง'+n[0]]=(k,i)
 lookup['เขต'+x[1]]=(k,-1)
pbf=sys.argv[1]
db={}
for r in osm.FileProcessor(pbf,osm.osm.RELATION):
 name=r.tags.get('name:th') or r.tags.get('name')
 if name in lookup and r.tags.get('boundary')=='administrative':
  k,i=lookup[name]
  assert r.tags.get('admin_level')==('6' if i<0 else '8')
  assert not any(m.role=='inner' for m in r.members)
  db[r.id]=(k,i,name,r.version,[m.ref for m in r.members if m.type=='w' and m.role=='outer'])
ways={w for v in db.values() for w in v[-1]}
lines={w.id:[n.ref for n in w.nodes] for w in osm.FileProcessor(pbf,osm.osm.WAY) if w.id in ways}
nodes={n for line in lines.values() for n in line}
pts={n.id:(n.lon,n.lat) for n in osm.FileProcessor(pbf,osm.osm.NODE) if n.id in nodes}
# BBBike clips the westernmost way of Bang Bon at the extract edge.
if ways-lines.keys():
 assert ways-lines.keys()=={1371151077}
 extra=json.loads(Path(sys.argv[2]).read_text())['elements']
 way,=[x for x in extra if x['type']=='way' and x['id']==1371151077]
 assert way['version']==2
 lines[way['id']]=way['nodes']
 for n in extra:
  if n['type']=='node' and n['id'] in way['nodes']:
   pos=n['lon'],n['lat']
   assert n['id'] not in pts or pts[n['id']]==pos
   pts[n['id']]=pos
project=Transformer.from_crs(4326,32647,always_xy=True).transform
def polygon(ids):
 ring=sh.line_merge(sh.MultiLineString([[pts[n] for n in lines[w]] for w in ids]))
 assert ring.is_ring
 return sh.transform(Polygon(ring),project,interleaved=False)
polys={rid:polygon(entry[-1]) for rid,entry in db.items()}
out={}
for k,x in target.items():
 def find(i,region=None):
  # Bang Chak occurs in two districts. Require spatial containment too.
  rid,=[j for j,v in db.items() if v[:2]==(k,i) and (region is None or region.contains(polys[j].representative_point()))]
  return rid
 parent=find(-1)
 area=polys[parent]
 ids=[find(i,area) for i in range(len(x[12]))]
 sub=[polys[j] for j in ids]
 delta=sh.union_all(sub).symmetric_difference(area).area
 print(k,ids,round(area.area/1e6,3),x[6],delta,file=sys.stderr)
 assert sh.coverage_is_valid(sub) and delta<1
 xmin,ymin,xmax,ymax=area.bounds
 scale=min(700/(xmax-xmin),500/(ymax-ymin))
 def fit(a,b):return round(380+(a-(xmax+xmin)/2)*scale,1),round(280-(b-(ymax+ymin)/2)*scale,1)
 simple=sh.coverage_simplify(sub,0.55/scale)
 display=[Polygon([fit(*z) for z in f.exterior.coords]) for f in simple]
 assert all(f.is_valid for f in display) and sh.coverage_is_valid(display)
 merged=sh.union_all(display)
 assert merged.geom_type=='Polygon' and not merged.interiors
 rows=[]
 for i,f in enumerate(display):
  c=sh.maximum_inscribed_circle(f,tolerance=0.5)
  assert c.length>20
  path='M'+' '.join(f'{a},{b}' for a,b in list(f.exterior.coords)[:-1])+'Z'
  rows.append([i,path,*map(round,c.coords[0])])
 out[k]={'relations':[[j,db[j][3],db[j][2]] for j in [parent]+ids],'shapes':rows}
print(json.dumps(out,ensure_ascii=False,separators=(',',':')))
