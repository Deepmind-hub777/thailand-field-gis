"""Run with Python 3 and FFmpeg. Preserves the original audio, writes one self-contained reader."""
from pathlib import Path
import json,subprocess,tempfile,base64
here=Path(__file__).resolve().parent
root=here.parent
data=json.loads((here/'M2-02.json').read_text())
books=data['books']
def uri(f,typ):return 'data:'+typ+';base64,'+base64.b64encode(f.read_bytes()).decode()
pics={k:uri(root/k,'image/webp') for b in books for row in b['order'] for k in row}
assert len(pics)==45
source=json.loads((root/'stories.js').read_text().split('=',1)[1].strip().rstrip(';'))
audio=[]
with tempfile.TemporaryDirectory() as td:
 for key,level in zip(data['thai_RC1_loudness']['tracks'],data['thai_RC1_loudness']['measured_LUFS']):
  b=next(x for x in source if x['id']=='S03-'+key)
  f=Path(td)/(key+'.mp3')
  subprocess.run(['ffmpeg','-loglevel','error','-i',str(root/key.lower()/'th.mp3'),'-af','loudnorm=I=-20:TP=-1.8:LRA=11','-ar','44100','-b:a','96k',str(f)],check=True)
  audio.append([b['id'],b['data']['th'][0],level,uri(f,'audio/mpeg')])
h=(here/'M2-02.template.html').read_text()
for k,v in zip(['DATAHERE','IMAGESHERE','SOUNDHERE'],[books,pics,audio]):h=h.replace(k,json.dumps(v,ensure_ascii=False))
Path('S03-M2-02.html').write_text(h,encoding='utf-8')
