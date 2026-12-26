const cacheName='thai-atlas-v05-'+self.registration.scope+'-comic-3';
const files=['index.html','episodes.js','story-art.js','story-covers.js','season-two.js','bangkok.html','south.html','province.html'].map(p=>new URL(p,self.registration.scope).href);
self.oninstall=e=>e.waitUntil((async()=>{const c=await caches.open(cacheName);await c.addAll(files.map(url=>new Request(url,{cache:'reload'})));await self.skipWaiting()})());
self.onactivate=e=>e.waitUntil(self.clients.claim());
self.onmessage=e=>{if(e.data==='maps-ready')e.waitUntil((async()=>{const c=await caches.open(cacheName);e.ports[0].postMessage((await Promise.all(files.map(f=>c.match(f)))).every(Boolean))})())};
self.onfetch=e=>{
 const u=new URL(e.request.url);u.search='';u.hash='';
 const key=u.href===self.registration.scope?files[0]:u.href;
 if(files.includes(key))e.respondWith((async()=>{const c=await caches.open(cacheName);try{const response=await fetch(e.request);if(response.ok){await c.put(key,response.clone());return response}return await c.match(key)||response}catch{return await c.match(key)||Response.error()}})())
}
