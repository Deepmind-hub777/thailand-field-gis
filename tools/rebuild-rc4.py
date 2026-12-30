"""python tools/rebuild-rc4.py RC3_ZIP NEW_RC4_ZIP (Python 3.12)"""
from pathlib import Path
from hashlib import sha256
import zipfile,json,sys
base,dest=map(Path,sys.argv[1:])
root=Path(__file__).resolve().parents[1]
def check(data,digest):
 if sha256(data).hexdigest()!=digest:raise ValueError('Wrong source or output version')
check(base.read_bytes(),'b958afe10f46f8f656bc825621d309c7edf64ba7dd910a615a9bad58d31e2cf1')
with zipfile.ZipFile(base) as old,zipfile.ZipFile(dest,'x') as pack:
 lib=json.JSONDecoder().raw_decode(old.read('lessons.js').decode().split('const library=')[1])[0]
 books={k+'-'+l:dict(name=a[0],c=a[1],duration=a[2],src=a[5]) for k,v in lib.items() if k[-2:] in ('00','01','04','10') for l in ('zh','en','th') for a in [v[l]]}
 player=(root/'tools/rc4-review.html').read_text(encoding='utf8').replace('__BOOKS__',json.dumps(books,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
 changed={'review.html':player.encode()}
 for n in ('index.html','season-two.js','atlas-offline.js','bangkok.html'):
  data=(root/'v05'/n).read_bytes()
  if n in ('index.html','season-two.js'):
   diff=json.loads((root/'tools'/('rc4-'+n+'.json')).read_text(encoding='utf8'))
   check(data,diff['web'])
   lines=data.decode().splitlines(True)
   for a,b,v in reversed(diff['edits']):lines[a:b]=v
   data=''.join(lines).encode()
   check(data,diff['offline'])
  changed[n]=data
 for n in sorted(set(old.namelist())|set(changed)):
  info=zipfile.ZipInfo(n,(2026,12,31,0,0,0))
  info.create_system=3;info.external_attr=0o100644<<16
  pack.writestr(info,changed[n] if n in changed else old.read(n),compress_type=8,compresslevel=3)
print(sha256(dest.read_bytes()).hexdigest())
