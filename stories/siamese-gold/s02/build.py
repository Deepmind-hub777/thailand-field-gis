from pathlib import Path as P
import re,json,hashlib,base64
def parts(l):
 out=[]
 for ep in P(l+'.md').read_text().split('\n## ')[1:]:
  story=re.split('### (?:史料与阅读说明|Sources|ที่มา)',ep)[0].strip().split('\n### ')
  out.append([story[0].strip(),[x.strip().split('\n\n') for x in story[1:]]])
 return out
data={l:parts(l) for l in ['zh','en','th']}
notes=P('zh.md').read_text().split('### 史料与阅读说明')[1:]
refs=[[re.findall(r'\((https://[^)]+)\)',r) for r in re.split(r'\n\[\d\] ',n.split('## E')[0])[1:]] for n in notes]
assert list(map(len,refs))==[7,5,5,4,5,4,2,2,3,2,3]
for l,eps in data.items():
 assert [len(x[1]) for x in eps]==[6,7,5,6,6,6,5,5,5,5,5]
 for i,(t,c) in enumerate(eps):
  assert t.startswith(f'E{i:02d}')
  assert set(re.findall(r'\[(\d)\]',str(c)))==set(map(str,range(1,len(refs[i])+1)))
  if l!='zh':assert not re.search('[一-鿿]',str(c))
art=['data:image/webp;base64,'+base64.b64encode(P(f'assets/E{i:02d}.webp').read_bytes()).decode() for i in range(len(data["zh"]))]
extra=[]
for lang,heading in [('zh','史料与阅读说明'),('en','Sources'),('th','ที่มา')]:
 group=[]
 for part in P(lang+'.md').read_text().split('\n## ')[3:]:
  lines=part.split('### '+heading)[1]
  rows=[re.sub(r'\[([^]]+)\]\(https://[^)]+\)',r'\1',x.strip()) for x in re.split(r'\n\[\d\] ',lines)[1:]]
  assert len(rows)==len(refs[len(group)+2])
  group.append(rows)
 extra.append(group)
captions=P('frames.tsv').read_text().strip().splitlines()
assert len(captions)==sum(len(c) for _,c in data['zh'])==61
panels=[]
seen=set()
for n,line in enumerate(captions,1):
 key,*translations=line.split('\t')
 labels=[t.split('/') for t in translations]
 assert len(labels)==3 and all(len(l)==3 and all(l) for l in labels),key
 path=P(f'scenes/{n:02d}.webp')
 raw=path.read_bytes()
 assert raw[:4]==b'RIFF' and raw[8:12]==b'WEBP' and raw not in seen
 seen.add(raw)
 panels.append([key,labels,'data:image/webp;base64,'+base64.b64encode(raw).decode()])
assert [p[0] for p in panels]==[f'E{i:02d}.{j+1:02d}' for i,(_,chapters) in enumerate(data['zh']) for j in range(len(chapters))]
tracks=json.loads(P("audio/cues.json").read_text())
for l,eps in data.items():
 assert len(tracks[l])==len(eps)
 for i,(_,chapters) in enumerate(eps):
  t=tracks[l][i]
  assert [len(x)-1 for x in chapters]==list(map(len,t['cues']))
  points=sum(t['cues'],[])+[t['duration']]
  assert points[0]==0 and all(a<b for a,b in zip(points,points[1:]))
  assert abs(P(f"audio/E{i:02d}-{l}.mp3").stat().st_size/7000-t['duration'])<.2
P('index.html').write_text(P('reader.html.in').read_text().replace('/*AUDIO*/',P('audio/cues.json').read_text().strip()).replace('/*DATA*/',json.dumps([data,refs,art,extra,panels],ensure_ascii=False).replace('<',r'\u003c')))
