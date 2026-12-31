"""python tools/upgrade-rc4-review.py Thailand-GIS-v051-RC4.zip new-output.zip"""
import hashlib,zipfile,sys
from pathlib import Path
source,target=map(Path,sys.argv[1:])
if hashlib.sha256(source.read_bytes()).hexdigest()!='6c4babab9eecb5cd8b0d4f5377ee539dde7fb5a6042aeb489b81f7ec8dae1356':
 raise ValueError('Expected RC4 original distribution')
tmpl=Path(__file__).with_name('rc4-review-v2.html').read_text(encoding='utf8')
with zipfile.ZipFile(source) as z,zipfile.ZipFile(target,'x') as out:
 raw=z.read('review.html').decode().split('const books=',1)[1].split(', $=s=>document.getElementById(s)',1)[0]
 for name in z.namelist():
  item=zipfile.ZipInfo(name,(2026,12,31,0,0,0))
  item.create_system=3;item.external_attr=0o100644<<16
  content=tmpl.replace('__BOOKS__',raw).encode() if name=='review.html' else z.read(name)
  out.writestr(item,content,compress_type=8,compresslevel=3)
with zipfile.ZipFile(source) as a,zipfile.ZipFile(target) as b:
 assert a.namelist()==b.namelist() and len(b.namelist())==225 and b.testzip() is None
 assert [n for n in a.namelist() if a.read(n)!=b.read(n)]==['review.html']
print('PASS 225 files, only review.html changed')
print('SHA256',hashlib.sha256(target.read_bytes()).hexdigest())
