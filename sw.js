// Rychlejší druhé otevření a provoz bez připojení. Soubory s otiskem v adrese (?v=…) se nikdy nemění, proto se berou z paměti.
// Stránka, hlášení a ostatní soubory bez otisku se vždy berou ze sítě, z paměti jen bez připojení. Nová verze se tak projeví hned.
const PAMET='jug115-1',CIZI=/^https:\/\/(cdn\.jsdelivr\.net|fonts\.googleapis\.com|fonts\.gstatic\.com)\//;
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil((async()=>{for(const k of await caches.keys())if(k!==PAMET)await caches.delete(k);await self.clients.claim();})()));
async function uloz(rq,rs,stale){try{const c=await caches.open(PAMET);if(stale)for(const k of await c.keys(rq,{ignoreSearch:true}))if(k.url!==rq.url)await c.delete(k);await c.put(rq,rs);}catch(e){}}   // plné úložiště nevadí, soubor se příště stáhne znovu
self.addEventListener('fetch',e=>{const rq=e.request,u=new URL(rq.url);if(rq.method!=='GET'||rq.headers.has('range'))return;const nas=u.origin===self.location.origin;if(!nas&&!CIZI.test(rq.url))return;
  if(!nas||/[?&]v=/.test(u.search))e.respondWith((async()=>{const m=await caches.match(rq);if(m)return m;const rs=await fetch(rq);if(rs.ok)e.waitUntil(uloz(rq,rs.clone(),nas));return rs;})());
  else e.respondWith((async()=>{try{const rs=await fetch(rq);if(rs.ok)e.waitUntil(uloz(rq,rs.clone(),false));return rs;}catch(x){const m=await caches.match(rq,{ignoreSearch:rq.mode==='navigate'});if(m)return m;throw x;}})());});
