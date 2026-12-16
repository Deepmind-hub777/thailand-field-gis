#!/usr/bin/env python3
"""Fetch only reviewed Commons candidates, retain exact original bytes.
Run from assets/: python3 collect_originals.py
No automatic publication or final identity signoff."""
import hashlib, json, pathlib, re, time, urllib.parse, urllib.request, html
ROOT = pathlib.Path(__file__).resolve().parent
PLAN = json.loads((ROOT/'original-sources.json').read_text(encoding='utf-8'))
M = ROOT/'manifest.json'
manifest = json.loads(M.read_text(encoding='utf-8'))
by_id = {a['id']:a for a in manifest['assets']}
UA = 'CMI-CULT-001 archival study (https://github.com/Deepmind-hub777/thailand-field-gis/issues/2)'
MAX = 95 * 1024 * 1024
ALLOWED = {'commons.wikimedia.org','upload.wikimedia.org'}
def safe_url(url):
    p=urllib.parse.urlparse(url)
    if p.scheme!='https' or p.hostname not in ALLOWED or p.username or p.password: raise ValueError('unexpected source URL')
    return url
class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return super().redirect_request(req,fp,code,msg,headers,safe_url(newurl))
opener=urllib.request.build_opener(Redirect())
def get(url, limit):
    req=urllib.request.Request(safe_url(url),headers={'User-Agent':UA})
    with opener.open(req,timeout=90) as r:
        safe_url(r.geturl())
        data=r.read(limit+1)
        if len(data)>limit: raise ValueError('download exceeds size limit')
        return data
def plain(s):
    return html.unescape(re.sub(r'<[^>]*>',' ',s)).strip()
def value(meta,key):
    return meta.get(key,{}).get('value','')
receipts=[]
for c in PLAN['candidates']:
    ident=c.get('slot') or c['id']
    if c['archive_policy']!='download_after_live_metadata_match':
        receipts.append({'id':ident,'status':'manual_review_first'});continue
    try:
        q=urllib.parse.urlencode({'action':'query','format':'json','formatversion':2,'titles':'File:'+c['name'],'prop':'imageinfo','iiprop':'url|size|sha1|mime|extmetadata'})
        data=json.loads(get('https://commons.wikimedia.org/w/api.php?'+q,2*1024*1024))
        page=data['query']['pages'][0]; info=page['imageinfo'][0]; meta=info['extmetadata']
        lic=plain(value(meta,'LicenseShortName')); artist=plain(value(meta,'Artist'))
        if lic!=c['license'] or c['creator'].casefold() not in artist.casefold(): raise ValueError('licence or creator mismatch')
        if info['mime']!='image/jpeg' or int(info['size'])>MAX: raise ValueError('unsupported mime or size')
        for k in ['width','height','sha1']:
            if c.get(k) is not None and c[k]!=info[k]: raise ValueError('source '+k+' mismatch')
        if min(info['width'],info['height'])<1000: raise ValueError('not high-resolution')
        blob=get(info['url'],MAX)
        sha1=hashlib.sha1(blob).hexdigest();sha256=hashlib.sha256(blob).hexdigest()
        if len(blob)!=info['size'] or sha1!=info['sha1'] or not blob.startswith(b'\xff\xd8'): raise ValueError('original integrity mismatch')
        a=by_id.get(c.get('slot'))
        if a and a['status'] not in ('planned','located','rights_verified','downloaded'): raise ValueError('unexpected asset status; do not overwrite')
        dest=(pathlib.Path(a['group'])/'originals'/(ident+'-'+a['slug']+'.jpg')) if a else pathlib.Path('04-ramakien')/'originals'/(ident+'.jpg')
        target=ROOT/dest;target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists() and target.read_bytes()!=blob: raise ValueError('existing file differs')
        target.write_bytes(blob)
        source={'page_url':c['page_url'],'original_file_url':info['url'],'creator':c['creator'],'institution':None,'date':plain(value(meta,'DateTimeOriginal')) or None,'accessed_on':time.strftime('%Y-%m-%d',time.gmtime())}
        rights={'license_id':lic,'license_url':value(meta,'LicenseUrl') or ('https://creativecommons.org/publicdomain/zero/1.0/' if lic=='CC0 1.0' else 'https://creativecommons.org/licenses/by-sa/3.0/'),'attribution':c['creator']+' / Wikimedia Commons / '+lic,'redistribution_allowed':True,'reviewed_by':None,'reviewed_on':None}
        file={'mime_type':info['mime'],'width':info['width'],'height':info['height'],'bytes':len(blob),'sha256':sha256,'original_sha256':sha256,'processing':'none: exact source bytes'}
        receipt={'id':ident,'status':'downloaded','path':dest.as_posix(),'source':source,'rights':rights,'file':file,'sha1':sha1,'caption':{'zh':c['zh'],'en':c['en']},'identity_review':'pending human review'}
        if a:
            a.update(path=dest.as_posix(),status='downloaded',source=source,rights=rights,file=file,caption=receipt['caption'],alt=receipt['caption'].copy(),notes='Original bytes verified against Commons SHA-1; human identity/licence signoff pending.')
        receipts.append(receipt)
    except Exception as e:
        receipts.append({'id':ident,'status':'blocked','error':type(e).__name__+': '+str(e)[:180]})
    time.sleep(1)
M.write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
(ROOT/'original-receipts.json').write_text(json.dumps(receipts,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'receipts':receipts},ensure_ascii=False))
if any(r['status']=='blocked' for r in receipts): raise SystemExit(1)
