"""Prepare clean narration from the exact reader edition. No network calls."""
from pathlib import Path
import re,json,math
def parts(l):
 for ep in Path(l+'.md').read_text().split('\n## ')[1:]:
  story=re.split('### (?:史料与阅读说明|Sources|ที่มา)',ep)[0].strip().split('\n### ')
  yield [x.strip().split('\n\n')[1:] for x in story[1:]]
readings={
'zh':{'Wat Chaeng（วัดแจ้ง）':'瓦郑','แจ้ง':'郑','Wat Arun':'瓦阿伦','Bang Prathun':'邦巴吞','Wat Liap 寺':'瓦列寺','คอซิมบี๊':'科辛比','แม่กิ้ม':'湄金','คอ':'科','หมั่งหมิง':'芒明','เจียไต๋':'佳岱','Nattaporn Luangpipat':'娜塔蓬·銮披帕','Nattaporn':'娜塔蓬','Tan Suang U':'丹双乌','Suang U':'双乌','kin khao':'金考','Ziah bung':'呷崩','Tang Toh Kang':'唐多康','Sungai Tiram':'双溪地南','Jalan Khaw Sim Bee':'加兰，科辛比','Jalan':'加兰','Tak':'达','Sin':'信'},
'en':{'12.37 a.m.':'twelve thirty-seven in the morning,','1.18 a.m.':'one eighteen in the morning,','2.38,':'two thirty-eight,','Unit 111':'Unit one one one','Unit 127':'Unit one two seven','Ziah bung':'Jiah bung'},
'th':{'Nattaporn Luangpipat':'ณัฐพร ลวงพิพัฒน์','Nattaporn':'ณัฐพร','Jalan Khaw Sim Bee':'จาลัน คอซิมบี๊','Khaw':'คอ','Ziah bung':'เจียะปึ่ง','ziah bung':'เจียะปึ่ง','kin khao':'กินข้าว','00.37 น.':'เที่ยงคืนสามสิบเจ็ดนาที','01.18 น.':'ตีหนึ่งสิบแปดนาที','02.38 น.':'ตีสองสามสิบแปดนาที','111':'หนึ่ง หนึ่ง หนึ่ง','127':'หนึ่ง สอง เจ็ด','พ.ศ.':'พุทธศักราช','ค.ศ.':'คริสต์ศักราช'}}
# S02 E04: Mandarin pronunciation aliases for synthesis only. Never display these in the reader.
e04_readings={'陈慈黉':'陈慈红','黉利行':'红利杭','米行':'米杭','乾泰隆':'钱泰隆','火砻':'火龙','甜粿':'甜果','亲家':'庆家'}
def speak(l,p,episode=None):
 if l=='zh' and episode==4:
  for term,sound in e04_readings.items():p=p.replace(term,sound)

 p=re.sub(r'\[\d+\]','',p).strip()
 for old,new in readings[l].items():p=p.replace(old,new)
 if l=='zh':p=p.replace(' ','')
 return p
def scripts():
 for l in readings:
  for e,chs in enumerate(parts(l)):
   key=f'E{e:02d}-{l}'
   chs=[[speak(l,p,e) for p in c] for c in chs]
   def join(cs):return '\n\n'.join('\n'.join(c) for c in cs)
   units=[chs]
   if len(join(chs))>4000:
    i=min(range(1,len(chs)),key=lambda i:abs(len(join(chs[:i]))-len(join(chs[i:]))))
    units=[chs[:i],chs[i:]]
   for n,cs in enumerate(units):
    body=join(cs)
    assert 0<len(body)<=4000 and '[' not in body and '#' not in body
    yield dict(id=key+'-'+str(n+1),text=body,lang=l,cost=math.ceil(len(body)*.0015125))
if __name__=='__main__':print(json.dumps(list(scripts()),ensure_ascii=False))
