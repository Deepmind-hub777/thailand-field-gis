from playwright.sync_api import sync_playwright
from pathlib import Path
import sys, os
with sync_playwright() as w:
 b=w.chromium.launch(executable_path=os.getenv('CHROMIUM'))
 for width in [360,412,1280]:
  ctx=b.new_context(viewport={'width':width,'height':850},is_mobile=width<500,has_touch=width<500,offline=True)
  page=ctx.new_page();errors=[]
  page.on('pageerror',lambda e: errors.append(str(e)))
  page.goto(Path(sys.argv[1]).resolve().as_uri()+'#1040')
  print(width,page.locator('#mapReady').inner_text(),page.evaluate('document.documentElement.scrollWidth'),flush=True)
  res=page.evaluate("""()=>{let failures=[],count=0,sub=0;
  for(const l of ['zh','en','th']){
    document.querySelector('[data-l='+l+']').click()
    for(const r of data){
     const id=r[0];$('names').value=id;$('names').dispatchEvent(new Event('change'));
     if(sel?.[0]!=id||!document.querySelector('.portrait')||document.documentElement.lang!=(l==='zh'?'zh-CN':l))failures.push(id+'render')
     if(document.documentElement.scrollWidth>innerWidth+1)failures.push(id+l+'overflow')
     const panel=document.querySelector('#info .faith')
     const local=faithRows.filter(x=>x[1]===id||x[5]?.includes(id))
     if(Boolean(local.length)!==Boolean(panel))failures.push(id+l+' local panel')
     if(panel){
       panel.open=true
       if(!document.querySelector('#info .portrait ~ .visits ~ .faith'))failures.push(id+l+' order')
       if(panel.querySelectorAll('article').length!==local.length||panel.querySelectorAll('a').length!==local.flatMap(x=>x[2]).length+local.reduce((n,x)=>n+(caseSources[x[2][0]]?.length+1||0),0)||document.documentElement.scrollWidth>innerWidth+1)failures.push(id+l+'faith')
       panel.open=false
     }
     const box=document.querySelector('.visits')
     if(visitLinks[id]){
       box.open=true
       if(box.querySelectorAll('a').length!==2*visitLinks[id].length||document.documentElement.scrollWidth>innerWidth+1)failures.push(id+l+'visits')
       for(const [j,v] of visitLinks[id].entries()){
        const target=new URL(box.querySelectorAll('a')[2*j+1].href)
        if(target.searchParams.get('query')!==v[3][2]+' เขต'+r[1]+' กรุงเทพมหานคร ประเทศไทย')failures.push(id+'map')
       }
       box.open=false
     }else if(box)failures.push(id+'unexpected')
     const care=document.querySelector('details.care')
     care.open=true
     if(!care.querySelector('.centreNav a')||document.documentElement.scrollWidth>innerWidth+1)failures.push(id+l+'care')
     care.open=false
     $('center').click()
     if(!localView||document.querySelectorAll('#places button').length!==r[12].length)failures.push(id+'local')
     for(let i=0;i<r[12].length;i++){
       const shape=document.querySelector('#sub'+i)
       if(!shape)failures.push(id+' absent shape '+i)
       if(osmDetail[id]){
        const [index,path,x,y]=osmDetail[id].shapes[i]
        if(!shape.isPointInFill(Object.assign(shape.ownerSVGElement.createSVGPoint(),{x,y})))failures.push(id+' label '+i)
        shape.dispatchEvent(new MouseEvent('click',{bubbles:true}))
        if(part!==i||!$('key').innerHTML.includes('/relation/'+osmDetail[id].relations[i+1][0]))failures.push(id+' shape '+i)
       }
       document.querySelector('#places button[data-sub="'+i+'"]').click()
       if(part!==i||!decodeURIComponent($('route').href).includes(r[12][i][0]))failures.push(id+'route')
       sub++
     }
     if(document.documentElement.scrollWidth>innerWidth+1)failures.push(id+l+'localOverflow')
     $('center').click();count++
    }
  }
  return [count,sub,failures.length,failures.slice(0,10)]}""")
  print(res,errors,flush=True)
  assert res[:3]==[150,540,0] and not errors
  page.reload(); state=page.evaluate('[sel?.[0],lang,$("mapReady").dataset.state]')
  print('reload',state,flush=True)
  assert state==['1050','th','file'] and not errors
  for lang,term in [('zh','摩门教'),('en','LDS'),('th','มอรมอน')]:
   page.locator('[data-l='+lang+']').click()
   page.fill('#lookup',term)
   assert page.locator('[data-match]').count()==0
   page.fill('#lookup','')
   page.click('#studyOpen')
   assert page.locator('#studyResults article').count()==37
   assert page.locator('#studyResults a').count()==119
   assert page.evaluate('''()=>{for(const d of document.querySelectorAll('#studyResults details'))d.open=true;return $('study').scrollWidth<=$('study').clientWidth+1}''')
   page.click('#six')
   assert page.locator('#studyResults article').count()==7
   assert page.locator('#studyResults .caseNote').count()==7
   for alias,key in [('怀恩堂','grace'),('懷恩堂','grace'),('Grace Baptist Church','grace'),('沙吞堂','sth'),('Sapan Luang','sl'),('心聯禮拜堂','mc'),('Wattana Church','watt'),('Christ Church','histBK'),('ECB','ecb')]:
    page.fill('#studySearch',alias)
    assert page.locator('#studyResults article').count()==1,alias
    card=page.locator('#studyResults [data-case="'+key+'"]')
    card.locator('summary').click()
    assert card.locator('p').first.is_visible()
    assert page.evaluate("document.querySelector('#study').scrollWidth<=$('study').clientWidth+1")
   page.click('#six')
   page.click('#networks')
   assert page.locator('#studyResults article').count()==3
   assert '90' in page.locator('#studyResults').text_content()
   for alias in ['泰国浸信会联会','泰国浸信会','泰国浸信会神学院','CCT','EFT','ส.ค.บ.','心联堂' ,'ECB','瓦塔纳','TBC',term]:
    page.fill('#studySearch',alias)
    assert page.locator('#studyResults article').count()==1,alias
   assert page.locator('#studyResults [data-near]').count()==2
   page.keyboard.press('Escape')
   assert page.evaluate("sel[0]")== '1050'
   for district in ['1030','1037']:
    page.click('#studyOpen')
    page.fill('#studySearch',term)
    page.click('#studyResults [data-near="'+district+'"]')
    assert page.evaluate("sel[0]")==district
    assert page.locator('#info .faith[open] article:has(a[href*="churchofjesuschrist.org"])').count()==1
   page.click('#studyOpen')
   page.click('#studyClose')
   page.click('[data-z="0"]')
   assert page.evaluate("()=>{let out=data.find(r=>r[4]!==0);$('lookup').value=out[0];return options().length===0}")
   page.click('[data-z="-1"]')
   page.select_option('#names','1050')
   assert not errors,errors
  print('PASS city guide and district scope',width,flush=True)
  ctx.close()
 b.close()
