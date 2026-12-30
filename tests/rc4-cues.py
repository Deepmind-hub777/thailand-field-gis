"""Verify offline transcript and media cues using actual audio seeks."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import os,sys,json,csv
root=Path(sys.argv[1]).resolve()
lib=json.JSONDecoder().raw_decode((root/'lessons.js').read_text().split('const library=')[1])[0]
with sync_playwright() as pw,open(sys.argv[2],'w',encoding='utf-8-sig') as out:
 w=csv.writer(out);w.writerow(['story','lang','cue','target','actual','highlight','decodedImages','result'])
 b=pw.chromium.launch(executable_path=os.environ['CHROMIUM'],args=['--autoplay-policy=no-user-gesture-required'])
 p=b.new_page(offline=True,viewport=dict(width=412,height=850))
 errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 p.goto((root/'index.html').as_uri()+'#siamese-gold')
 for l in ['zh','en','th']:
  p.evaluate('showShelf()');p.click('#languages-ui [data-l='+l+']')
  for k in ['S1E00','S1E01','S1E04','S1E10','S2E00','S2E01','S2E04','S2E10']:
   p.evaluate('k=>openVolume(k)',k)
   cues=[t for _,ps,ts in lib[k][l][1] for t in ts]
   rows=p.evaluate("""async cues=>{
    let host=document.querySelector('#sg'),r=host.querySelector('div')?.shadowRoot||host;
    const a=r.querySelector('audio'),ed=r.querySelector('#edition'),wait=ms=>new Promise(f=>setTimeout(f,ms));
    r.querySelector('#say,#whole').click();
    for(let i=0;i<200&&(a.paused||a.readyState<2);i++) await wait(40);
    if(a.paused)throw Error('start');
    if(ed&&r.querySelector('[data-line][hidden]'))throw Error('not transcript');
    a.pause();
    const lines=[...r.querySelectorAll(r===host?'[data-line]':'section p')];
    if(lines.length!==cues.length)throw Error('lines '+lines.length+' cues '+cues.length);
    const images=[...r.querySelectorAll('section img')];
    await Promise.all(images.map(i=>{i.loading='eager';return i.decode()}));
    let results=[];
    for(let i=0;i<cues.length;i++){
     let t=cues[i]+.04;
     await new Promise((resolve,reject)=>{let h=setTimeout(()=>reject(Error('seek '+i)),8000);a.addEventListener('seeked',()=>{clearTimeout(h);resolve()},{once:true});a.currentTime=t});
     for(let n=0;n<25&&!lines[i].matches('.spoken,.lit');n++)await wait(10);
     let hit=lines.findIndex(x=>x.matches('.spoken,.lit'));
     results.push([i+1,t,a.currentTime,hit+1,images.length,hit===i&&Math.abs(a.currentTime-t)<.1&&!lines[i].hidden?'PASS':'FAIL'])
    }
    if(ed){await a.play();ed.click();if(!a.paused)throw Error('edition pause')}
    return results
   }""",cues)
   for row in rows:w.writerow([k,l,*row])
   out.flush();print(k,l,len(rows),rows[0][-2],sum(r[-1]=='FAIL' for r in rows),flush=True)
 assert not errors,errors
