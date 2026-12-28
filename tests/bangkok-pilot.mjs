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
assert.deepEqual(Object.keys(run('readings')),['1001','1028','1039'])
const extra=run('communityReadings')
assert.deepEqual(Object.keys(extra),['1002', '1003', '1004', '1005', '1006', '1007', '1008', '1009', '1010', '1011', '1012', '1013', '1014', '1015', '1016', '1017', '1018', '1019', '1020', '1021', '1022', '1023', '1024', '1025', '1026', '1027', '1029', '1030', '1031', '1032', '1033', '1034', '1035', '1036', '1037', '1038', '1040', '1041', '1042', '1043', '1044', '1045', '1046', '1047', '1048'])
const links=new Set()
const histories=run("localHistories")
assert.equal(Object.keys(histories).length,24)
assert.equal(run("data.filter(r=>readings[r[0]]||localHistories[r[0]]||portraits[r[0]][1].length===3).length"),50)
for(const r of run('data')){
 ctx.r=r
 for(const [i,l] of ['zh','en','th'].entries()){
  run("lang='"+l+"';sel=r;part=-1;localView=false;render()")
  assert.equal(document.documentElement.lang,i?l:'zh-CN')
  const html=node('info').innerHTML
  if(['1002','1003','1005','1006','1007','1008','1009','1010','1011','1012','1014','1016','1017','1018','1019','1020','1021','1022','1023','1024'].includes(r[0])) assert.ok(html.includes(run('portraits[r[0]][1]')[i]))
  if(r[0]==='1029') assert.ok(!html.includes(['阿披瓦中央车站','Krung Thep Aphiwat','สถานีกลางกรุงเทพอภิวัฒน์'][i]))
  if(['1030','1036'].includes(r[0])) assert.ok(html.includes(['阿披瓦中央车站','Krung Thep Aphiwat','สถานีกลางกรุงเทพอภิวัฒน์'][i]))
  const entry=histories[r[0]]
  if(entry){
   const [copy,url]=entry
   assert.equal(copy.length,3)
   assert.ok(!run("portraits[r[0]][1].length || readings[r[0]]"))
   assert.equal(new URL(url).protocol,"https:")
   assert.ok(html.includes(url.replaceAll("&","&amp;")))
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
    assert.ok(html.includes('href="'+url.replaceAll('&','&amp;')+'"')&&html.includes(label[i]))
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
assert.equal(links.size,197)
console.log('PASS 50 districts × 3 languages, local maps, 24 local histories plus 99 readings and 197 unique reading links')
// Optional comparison against an earlier Bangkok page from the same release.
if(process.argv[3]){
 const baseline=readFileSync(process.argv[3],'utf8')
 const prior=vm.createContext({document,window:{},location:ctx.location,URL,URLSearchParams})
 prior.changed={"1040": true, "1023": true, "1048": true}
 ctx.changed=prior.changed
 vm.runInContext(baseline.split('<script>')[1].split(';(()=>{')[0],prior)
 assert.equal(run("portraits['1040'][0][0].includes('邦哇')"),true)
 // Only the corrected location paragraph may differ in the existing data.
 assert.equal(run("portraits['1040'][0].every((x,i)=>x.includes(['邦哇','Bang Wa','บางหว้า'][i]))"),true)
 prior.corrected=run("portraits['1040'][0]")
 vm.runInContext("portraits['1040'][0]=corrected",prior)
 const snapshot="JSON.stringify([data,outlines,portraits,localHistories,readings])"
 assert.equal(run(snapshot),vm.runInContext(snapshot,prior))
 for(const l of ['zh','en','th']){
  const expr="lang='"+l+"';data.filter(r=>!changed[r[0]]).map(portrait).join('')"
  assert.equal(run(expr),vm.runInContext(expr,prior))
 }
 console.log('PASS district data and outlines checked and 47 unchanged portraits × 3 languages')
}
