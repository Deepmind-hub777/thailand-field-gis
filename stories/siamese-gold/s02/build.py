from pathlib import Path as P
import re,json,hashlib,base64
def parts(l):
 out=[]
 for ep in P(l+'.md').read_text().split('\n## ')[1:]:
  story=ep.split('### 史料与阅读说明')[0].strip().split('\n### ')
  out.append([story[0].strip(),[x.strip().split('\n\n') for x in story[1:]]])
 return out
data={l:parts(l) for l in ['zh','en','th']}
notes=P('zh.md').read_text().split('### 史料与阅读说明')[1:]
refs=[[re.findall(r'\((https://[^)]+)\)',r) for r in re.split(r'\n\[\d\] ',n.split('## E01')[0])[1:]] for n in notes]
assert list(map(len,refs))==[7,5]
for l,eps in data.items():
 assert [len(x[1]) for x in eps]==[6,7]
 for i,(t,c) in enumerate(eps):
  assert t.startswith('E0'+str(i))
  assert set(re.findall(r'\[(\d)\]',str(c)))==set(map(str,range(1,len(refs[i])+1)))
  if l!='zh':assert not re.search('[一-鿿]',str(c))
art=['data:image/webp;base64,'+base64.b64encode(P(f'assets/E0{i}.webp').read_bytes()).decode() for i in range(2)]
P('index.html').write_text(P('reader.html.in').read_text().replace('/*DATA*/',json.dumps([data,refs,art],ensure_ascii=False).replace('<',r'\u003c')))
