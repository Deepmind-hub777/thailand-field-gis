"""Usage: python tools/rebuild-rc3.py ORIGINAL_AMA_ZIP NEW_OUTPUT_ZIP (Python 3.12)."""
from pathlib import Path
from hashlib import sha256
import json,sys,zipfile
root=Path(__file__).resolve().parents[1]
src,dest=map(Path,sys.argv[1:])
def verify(data,expected):
    if sha256(data).hexdigest()!=expected:
        raise ValueError('RC3 fingerprint mismatch')
verify(src.read_bytes(),'394b8958125f08a1852a44853d740f051aca548073d7b9dbf07ebdc9fca6a848')
delta=json.loads((root/'tools/rc3-offline.json').read_text(encoding='utf8'))
web=(root/'v05/index.html').read_bytes()
verify(web,delta['web'])
lines=web.decode().splitlines(True)
for start,end,replacement in reversed(delta['edits']):
    lines[start:end]=replacement
index=''.join(lines).encode()
verify(index,delta['offline'])
csv='sources/atlas-v051-sources.csv'
updates={'index.html':index,csv:(root/'docs/atlas-v051-sources.csv').read_bytes()}
for n in ['bangkok.html','atlas-offline.js']:
    updates[n]=(root/'v05'/n).read_bytes()
# Freeze metadata for byte-for-byte comparison with RC3.
dates={k:(2026,12,30,12,57,16) for k in updates}
dates['index.html']=(2026,12,30,12,58,54)
dates[csv]=(2026,12,30,17,52,28)
with zipfile.ZipFile(src) as old, zipfile.ZipFile(dest,'x') as new:
    for name in sorted({e.filename for e in old.infolist() if not e.is_dir()}|{csv}):
        date=dates[name] if name in dates else old.getinfo(name).date_time
        entry=zipfile.ZipInfo(name,date)
        entry.create_system=3
        entry.external_attr=(0o100644 if name in (csv,'E10-Credits.md') else 0o100600)<<16
        new.writestr(entry,updates[name] if name in updates else old.read(name),compress_type=8,compresslevel=3)
verify(dest.read_bytes(),'b958afe10f46f8f656bc825621d309c7edf64ba7dd910a615a9bad58d31e2cf1')
print('PASS RC3 SHA256',sha256(dest.read_bytes()).hexdigest())
