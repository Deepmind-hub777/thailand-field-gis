// Restrict caching to the public atlas and its self-contained district page.
// No location hashes, queries, audio or third-party content are stored.
const root=new URL('./',self.location.href);
const prefix='thai-atlas:'+root.pathname+':maps:';
const cacheName=prefix+'20261219-v05';
const pages=['index.html','bangkok.html'].map(name=>new URL(name,root).href);
self.addEventListener('install',e=>e.waitUntil((async()=>{
  const c=await caches.open(cacheName);
  await Promise.all(pages.map(async url=>{
    const r=await fetch(url,{cache:'reload',credentials:'omit'});
    if(!r.ok||r.redirected||!r.headers.get('content-type')?.includes('text/html'))throw Error('Atlas page missing');
    await c.put(url,r)
  }));
  await self.skipWaiting()
})()));
self.addEventListener('activate',e=>e.waitUntil((async()=>{
  for(const key of await caches.keys())if(key.startsWith(prefix)&&key!==cacheName)await caches.delete(key);
  await self.clients.claim()
})()));
self.addEventListener('message',e=>{
  if(e.data!=='maps-ready'||!e.ports[0])return;
  e.waitUntil((async()=>{
    const c=await caches.open(cacheName);
    e.ports[0].postMessage((await Promise.all(pages.map(x=>c.match(x)))).every(Boolean))
  })())
});
self.addEventListener('fetch',e=>{
  if(e.request.method!=='GET'||e.request.mode!=='navigate')return;
  const u=new URL(e.request.url);u.search='';u.hash='';
  const key=u.href===root.href?pages[0]:u.href;
  if(!pages.includes(key))return;
  e.respondWith((async()=>{
    const saved=await caches.match(key,{cacheName});
    if(!saved)return fetch(e.request);
    if(!self.navigator.onLine)return saved;
    try {
      const network=await Promise.race([fetch(e.request),new Promise(resolve=>setTimeout(()=>resolve(null),4500))]);
      return network&&network.status<500?network:saved
    } catch {return saved}
  })())
});
