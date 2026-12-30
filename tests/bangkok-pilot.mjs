import {readFileSync} from 'node:fs'
import vm from 'node:vm'
import assert from 'node:assert/strict'
const page=readFileSync(process.argv[2]||new URL('../v05/bangkok.html',import.meta.url),'utf8')
const nodes=new Map()
function node(key){
 if(!nodes.has(key)) nodes.set(key,{style:{},dataset:{},value:'',setAttribute(){},removeAttribute(){},previousElementSibling:{},querySelectorAll:()=>[]})
 return nodes.get(key)
}
const document={documentElement:{},getElementById:node,querySelector:node,querySelectorAll:()=>[]}
const ctx=vm.createContext({document,window:{},location:new URL('file:///bangkok.html#1001'),history:{replaceState(){}},URL,URLSearchParams,innerWidth:390})
const run=s=>vm.runInContext(s,ctx)
run(page.split('<script>')[1].split(';(()=>{')[0])
assert.equal(run('data.length'),50)
assert.deepEqual(Object.keys(run('readings')).concat(Object.keys(run('communityReadings'))).sort(),Array.from(run('data'),r=>r[0]).sort())
assert.equal(run("Object.values(readings).every(rows=>rows.length===3)"),true)
assert.equal(run("portraits['1040'][0].every((x,i)=>x.includes(['邦哇','Bang Wa','บางหว้า'][i]))"),true)
assert.deepEqual(Object.keys(run('readings')),['1001','1028','1039'])
const extra=run('communityReadings')
assert.deepEqual(Object.keys(extra),['1002', '1003', '1004', '1005', '1006', '1007', '1008', '1009', '1010', '1011', '1012', '1013', '1014', '1015', '1016', '1017', '1018', '1019', '1020', '1021', '1022', '1023', '1024', '1025', '1026', '1027', '1029', '1030', '1031', '1032', '1033', '1034', '1035', '1036', '1037', '1038', '1040', '1041', '1042', '1043', '1044', '1045', '1046', '1047', '1048', '1049', '1050'])
const links=new Set()
const histories=run("localHistories")
assert.equal(Object.keys(histories).length,47)
assert.equal(run("data.filter(r=>readings[r[0]]||localHistories[r[0]]||portraits[r[0]][1].length===3).length"),50)
for(const r of run('data')){
 ctx.r=r
 for(const [i,l] of ['zh','en','th'].entries()){
  run("lang='"+l+"';sel=r;part=-1;localView=false;render()")
  assert.equal(document.documentElement.lang,i?l:'zh-CN')
  const html=node('info').innerHTML
  const entries=run('visitLinks')[r[0]]
  assert.ok(entries.length)
  const panel=run('visits(r[0])')
  assert.equal((panel.match(/<a href=/g)||[]).length,2*entries.length)
  assert.equal(html.includes('class="visits"'),entries.length>0)
  for(const [key,group,kind,names,url] of entries){
   assert.equal(new URL(url).protocol,'https:')
   assert.ok(panel.includes(names[i]) && panel.includes(url.replaceAll('&','&amp;')))
   assert.equal(names.length,3)
   const expected=names[2]+' เขต'+r[1]+' กรุงเทพมหานคร ประเทศไทย'
   assert.ok(panel.includes('query='+encodeURIComponent(expected)+'"'))
   if(key.startsWith('visit'))assert.equal(key,'visit'+r[0])
   else assert.ok(run('(readings[r[0]]||communityReadings[r[0]]).flatMap(b=>b.refs)').includes(key))
  }
  const [num,old]=run('portraits[r[0]][5]')
  assert.ok(html.includes('href="https://webportal.bangkok.go.th/healthcenter'+num+'"'))
  assert.ok(html.includes(run('centreDirectory')) && html.includes(old.replaceAll('&','&amp;')))
  assert.equal(html.includes('class="sourceNote"'),r[0]==='1045')
  if(r[0]==='1041') assert.ok(html.includes('RDG61M0018_full.pdf#page=27')&&!html.includes('404，'))

  if(r[0]==='1029') assert.ok(!html.includes(['阿披瓦中央车站','Krung Thep Aphiwat','สถานีกลางกรุงเทพอภิวัฒน์'][i]))
  if(['1030','1036'].includes(r[0])) assert.ok(html.includes(['阿披瓦中央车站','Krung Thep Aphiwat','สถานีกลางกรุงเทพอภิวัฒน์'][i]))
  const entry=histories[r[0]]
  if(entry){
   const [copy,...urls]=entry
   assert.equal(copy.length,3)
   assert.ok(urls.length && !run("portraits[r[0]][1].length || readings[r[0]]"))
   for(const url of urls){
    assert.equal(new URL(url).protocol,"https:")
    assert.ok(html.includes(url.replaceAll("&","&amp;")))
   }
   copy.forEach((s,j)=>assert.equal(html.includes(s),i===j))
  }
  const blocks=run('readings[r[0]]')||extra[r[0]]
  if(extra[r[0]]) assert.equal(blocks.length,2)
  assert.equal((html.match(/class="reading"/g)||[]).length,(blocks?.length||0)+(entry?1:0))
  for(const b of blocks||[]){
   for(const field of [b.title,b.copy]){
    assert.equal(field.length,3)
    field.forEach((s,j)=>assert.equal(html.includes(s),i===j))
   }
   for(const id of b.refs){
    const [url,label]=run('readingSources')[id]
    assert.equal(new URL(url).protocol,'https:')
    if(id==='ne41'){
     assert.ok(!html.includes(url)&&html.includes('community-innovation_case_compressed.pdf')&&html.includes('404'))
    }else assert.ok(html.includes('href="'+url.replaceAll('&','&amp;')+'"')&&html.includes(label[i]))
    assert.equal(label.length,3)
    assert.ok(label[i].trim())
    links.add(url)
   }
  }
  run('localView=true;part=0;map()')
  assert.ok(node('places').innerHTML.includes('data-sub="0"'))
  assert.ok(node('route').href.includes('google'))
 }
}
assert.equal(links.size,205)
console.log('PASS 50 districts × 3 languages, local maps, 47 local histories plus 103 readings and 205 recorded reading URLs including one offline citation')
// Compare the map and community readings independently of edited district history.
if(process.argv[3]){
 const prior=vm.createContext({document,window:{},location:ctx.location,URL,URLSearchParams})
 vm.runInContext(readFileSync(process.argv[3],'utf8').split('<script>')[1].split(';(()=>{')[0],prior)
 const snapshot='JSON.stringify([data,outlines,portraits,osmDetail,readings,communityReadings,readingSources])' 
 assert.equal(run(snapshot),vm.runInContext(snapshot,prior))
 console.log('PASS unchanged base boundaries, district metrics, community texts and other reading references')
}
const districts=Array.from(run('data'))
const missing=[]
let total=0, mapped=0, neighbors=0
for(const row of districts){
 const id=row[0], names=row[12], near=Array.from(row[13])
 const layer=run('osmDetail')[id]
 if(layer){
  assert.equal(layer.relations[0][2],'เขต'+row[1])
  assert.deepEqual(Array.from(layer.relations.slice(1),r=>r[2]),Array.from(names,n=>'แขวง'+n[0]))
 }
 const shapes=Array.from(layer?.shapes||run('outlines')[id],a=>a[0])
 total+=names.length
 if(shapes.includes(-1)){
  assert.deepEqual(shapes,[-1])
  missing.push(id)
 }else{
  assert.deepEqual([...new Set(shapes)].sort((a,b)=>a-b),Array.from(names,(_,i)=>i))
  mapped+=names.length
 }
 assert.equal(new Set(near).size,near.length)
 for(const k of near){
  assert.ok(k!==id && districts.find(x=>x[0]===k)?.[13].includes(id))
  neighbors++
 }
}
assert.deepEqual(missing,[])
assert.deepEqual(Object.keys(run('osmDetail')),['1009','1014','1026','1034','1044','1047','1050'])
assert.deepEqual([total,mapped,neighbors],[180,180,246])
console.log('PASS 180 names, 180 indexed subdistricts, 7 OSM detail maps, 123 reciprocal neighbor pairs')
assert.equal(run('JSON.stringify(osmDetail)'),readFileSync(new URL('../docs/data/bangkok-osm.json',import.meta.url),'utf8').trim())

const visits=Object.values(run('visitLinks')).flat()
assert.equal(Object.keys(run('visitLinks')).length,50)
assert.equal(new Set(visits.map(x=>x[4])).size,55)
assert.deepEqual([0,1,2,3].map(g=>visits.filter(x=>x[1]===g).length),[18,14,6,17])
console.log('PASS 55 institutions and 55 Thai map searches in 50 districts')

if(process.argv[3]){
 const before=readFileSync(process.argv[3],'utf8')
 const previous=JSON.parse(before.split('const visitLinks=')[1].split(';')[0])
 const now=run('visitLinks')
 for(const [code,list] of Object.entries(previous)){
  assert.equal(JSON.stringify(list),JSON.stringify(now[code].slice(0,list.length)))
 }
}
const faith=run('faithRows'), sources=run('faithRefs')
assert.equal(faith.length,37)
assert.equal(Object.keys(sources).length,67)
for(const [g,k,ids,n,b] of faith){
 assert.ok(['city','country','nearby','lens'].includes(k)||districts.some(r=>r[0]===k))
 assert.equal(n.length,3);assert.equal(b.length,3)
 for(const id of ids)assert.equal(new URL(sources[id][0]).protocol,'https:')
}
for(const [i,language] of ['zh','en','th'].entries()){
 run("lang='"+language+"'")
 for(const k of ['all',...districts.map(x=>x[0])]){
  const html=k==='all'?run('faithPanel()'):run("faithPanel('"+k+"')")
  const expected=faith.filter(x=>k==='all'||x[1]===k||x[5]?.includes(k))
  assert.equal((html.match(/<article>/g)||[]).length,expected.length)
  assert.equal((html.match(/<a href/g)||[]).length,expected.flatMap(x=>x[2]).length+expected.reduce((n,x)=>n+(run("caseSources")[x[2][0]]?.length+1||0),0))
  for(const [g,key,ids,n,b] of expected){
   assert.ok(html.includes(n[i])&&html.includes(b[i]))
   assert.ok(!b.some((s,j)=>i!==j&&html.includes(s)))
  }
 }
}
assert.equal(run('churchKeys.reduce((n,k)=>n+caseSources[k].length,0)'),45)
console.log('PASS 37 notes, 67 reference keys, 45 additional church citations and 7 map links')
for(const [id,district] of Object.entries({grace:'1039',mc:'1008',sl:'1004',sth:'1004',histBK:'1004',ecb:'1033',watt:'1039'})){
 const row=faith.filter(x=>x[2][0]===id)
 assert.equal(row.length,1)
 assert.equal(row[0][1],district)
 assert.equal(run('caseText')[id].length,3)
 for(const [i,language] of ['zh','en','th'].entries()){
  run("lang='"+language+"'")
  const note=run("caseNote('"+id+"')")
  for(const [j,body] of run('caseText')[id].entries()){
   assert.ok(body.length>150)
   assert.equal(note.includes(body),i===j)
  }
  assert.ok(note.includes(run("institutionMap('"+district+"',churchNames['"+id+"'])").replaceAll('&','&amp;')))
  for(const [url,labels] of run('caseSources')[id]){
   assert.equal(new URL(url).protocol,'https:')
   assert.ok(note.includes(labels[i])&&note.includes(url.replaceAll('&','&amp;')))
  }
 }
}
const scoped=faith.filter(x=>/^10\d{2}$/.test(x[1]))
assert.equal(scoped.length,24)
assert.equal(new Set(scoped.flatMap(x=>[x[1],...(x[5]||[])])).size,18)
assert.equal(new Set(faith.flatMap(x=>x[2])).size,67)
for(const [i,l] of ['zh','en','th'].entries()){
 run("lang='"+l+"'")
 for(const [k] of districts){
  assert.equal(Boolean(run("faithPanel('"+k+"')")),scoped.some(x=>x[1]===k||x[5]?.includes(k)))
 }
}
if(process.argv[3]){
 const original=readFileSync(process.argv[3],'utf8')
 if(original.includes('const faithRows=')){
  const oldRows=JSON.parse(original.split('const faithRows=')[1].split(';\n')[0])
  const fixed=row=>row[2][0]==='bapt'?[...row.slice(0,4),...row.slice(5)]:run('churchKeys').includes(row[2][0])?[...row.slice(0,3),...row.slice(5)]:row
  assert.deepEqual(JSON.parse(JSON.stringify(faith.slice(0,oldRows.length).map(fixed))),oldRows.map(fixed))
  const oldSources=JSON.parse(original.split('const faithRefs=')[1].split(';\n')[0])
  for(const [key,value] of Object.entries(oldSources))assert.equal(JSON.stringify(sources[key]),JSON.stringify(value))
  if(original.includes('const caseSources=')){
   const previousSources=JSON.parse(original.split('const caseSources=')[1].split(';\n')[0])
   for(const [id,refs] of Object.entries(previousSources))assert.equal(JSON.stringify(run('caseSources')[id].slice(0,refs.length)),JSON.stringify(refs))
  }

 }
}
console.log('PASS 18 districts with records, 32 pending, local-only panels in three languages')

for(const [id,expected] of Object.entries({cct:'泰国基督教总会（CCT）',eft:'泰国基督教联会（EFT）',tbc:'泰国浸信会联会（TBC）'})){
 const matches=faith.filter(r=>r[2].includes(id))
 assert.equal(matches.length,1)
 assert.equal(matches[0][3][0],expected)
}
assert.ok(!/泰国基督教会|泰国福音团契/.test(page))

const lds=faith.filter(x=>x[2].includes('lds')||x[2].includes('ldm'))
assert.equal(lds.length,1)
assert.equal(lds[0][0],2)
assert.equal(lds[0][2].length,5)

const newEssays=['1004','1008','1033']
for(const key of newEssays){
 const entries=run('caseText')[key]
 assert.equal(entries.length,3)
 for(const [i,l] of ['zh','en','th'].entries()){
  run("lang='"+l+"'")
  const note=run("caseNote('"+key+"')")
  entries.forEach((story,j)=>assert.equal(note.includes(story),i===j))
  assert.ok(note.includes(run('caseTitles')[key][i]))
  for(const [url,label] of run('caseSources')[key])assert.ok(note.includes(url)&&note.includes(label[i]))
 }
}
console.log('PASS three district essays, languages and sources')

for(const term of ['TBC','泰国浸信会联会','泰国浸信会','泰國浸信會聯會','泰國浸信會','ส.ค.บ.','泰国浸信会神学院','TBTS']){
 const hits=run('faithRows.filter(row=>studyMatches(row,'+JSON.stringify(term)+'))')
 assert.equal(hits.length,1,term)
 assert.equal(hits[0][2][0],['TBTS','泰国浸信会神学院'].includes(term)?'grace':'tbc',term)
}
for(const [term,id] of [['怀恩堂','grace'],['Grace Baptist Church','grace'],['曼谷城市浸信会','bapt'],['BCBC','bapt']]){
 const matches=run('faithRows.filter(row=>studyMatches(row,'+JSON.stringify(term)+'))')
 assert.equal(matches.length,1)
 assert.equal(matches[0][2][0],id)
 assert.equal(matches[0][1],'1039')
}
assert.ok(run("lang='en';faithPanel('1039')").includes('Rajapark'))
