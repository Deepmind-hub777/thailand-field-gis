// Bangkok Grace Baptist Church and seminary · Soi 19 · refresh existing local maps on install.
const root=self.registration.scope, core='thai-atlas-v05-'+root+'-lite1', media=core+'-books';
const shell=['index.html','lessons.js','season-two.js','bangkok.html','south.html','province.html'].map(p=>root+p);
const pages=shell.slice(0,3);
self.oninstall=e=>e.waitUntil((async()=>{
 const c=await caches.open(core);
 const installPages=await c.match(shell[3]) ? [...pages,shell[3]] : pages;
 await c.addAll(installPages.map(url=>new Request(url,{cache:'reload'})));
 const books=await caches.open(media);
 if(await books.match(root+'plates/intro-01.webp')&&!await books.match(root+'plates/cover-00.webp'))await books.add(root+'plates/cover-00.webp');
 const voices=['en','th','zh'].map(l=>new URL('../stories/siamese-gold/s02/audio/E10-'+l+'.mp3',root).href);
 if((await Promise.all(voices.map(url=>books.match(url)))).some(Boolean)){
   await books.addAll(voices.map(url=>new Request(url,{cache:'reload'})))
 }
 await self.skipWaiting()
})());
self.onactivate=e=>e.waitUntil(self.clients.claim());
async function maps(){
 const c=await caches.open(core);
 for(const url of shell.slice(3))if(!await c.match(url))await c.add(new Request(url,{cache:'reload'}));
 return true
}
self.onmessage=e=>{
 if(e.data==='maps-ready')e.waitUntil(maps().then(()=>e.ports[0].postMessage(true),()=>e.ports[0].postMessage(false)))
};
async function serve(req,key){
 const hit=await caches.match(key,{cacheName:media});
 if(!hit)return fetch(req);
 const m=/^bytes=(\d*)-(\d*)$/.exec(req.headers.get('range')||'');
 if(!m)return hit;
 const blob=await hit.arrayBuffer(),n=blob.byteLength;
 const start=m[1]?+m[1]:Math.max(n-(+m[2]),0),end=m[1]&&m[2]?Math.min(+m[2],n-1):n-1;
 if(start>end||start>=n)return new Response(null,{status:416,headers:{'Content-Range':'bytes */'+n}});
 return new Response(blob.slice(start,end+1),{status:206,headers:{'Cache-Control':'no-store','Content-Type':'audio/mpeg','Accept-Ranges':'bytes','Content-Length':String(end-start+1),'Content-Range':'bytes '+start+'-'+end+'/'+n}})
}
self.onfetch=e=>{
 const req=e.request;if(req.method!=='GET')return;
 const u=new URL(req.url);u.search='';u.hash='';
 const key=(u.href===root||u.href===root+'read.html')?shell[0]:u.href;
 if(shell.includes(key)){
  const refresh=async()=>{const res=await fetch(req);if(res.ok&&res.status===200)await(await caches.open(core)).put(key,res.clone());return res};
  const hit=caches.match(key,{cacheName:core});
  const fresh=hit.then(r=>r?refresh().catch(()=>null):null);
  e.waitUntil(fresh);
  e.respondWith(hit.then(r=>r||refresh()));return
 }
 if(key.startsWith(root+'plates/')||key===root+'E04-zh-teochew-r4.mp3'||key.startsWith(new URL('../stories/siamese-gold/',root).href)&&/\.(webp|png|mp3)$/.test(key))e.respondWith(serve(req,key))
}
