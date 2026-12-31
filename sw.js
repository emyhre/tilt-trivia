// Keeps the whole game on the phone. FILES maps each file to the start of its SHA-256. An update downloads only the files that changed and keeps each one as it arrives, so a dropped connection carries on from there next time.
const NAME='tilt-files',FILES={"./":"2f9d0d78c4dbfbb6","packs.js":"01c5444e4422e593","manifest.webmanifest":"cc5d8b4477385610","gabarito.woff2":"d47c15d0736e8d89","icon-180.png":"11403026bbd57976","icon-192.png":"2a6db96192b457eb","icon-512.png":"c2486a73c468a6f0","quiz-disney.js":"de12e33371d4312d","quiz-happy-new-year.js":"41f8d2460b478761","quiz-hollywood-80-2010.js":"5dea2f4ea0ac4d8f","quiz-mariners.js":"33e3a881d0fdf2fa","quiz-nintendo.js":"1d0d9f510e925bd0","quiz-northwest-lore.js":"fb2a3414cc3679d6","quiz-pop-girlies.js":"d5ac4178739277f1","quiz-seahawks.js":"b9c7d9fd1b45d127","quiz-snl.js":"a1eeb154d7f5e4c3","quiz-totally-90s.js":"a3fde4986c588497","quiz-winter-days.js":"3a33b46c896c3e15"},BASE=new URL('./',location).href;
const key=f=>BASE+'saved/'+FILES[f]+'/'+(f=='./'?'index.html':f);
const good=async(f,r)=>[...new Uint8Array(await crypto.subtle.digest('SHA-256',await r.clone().arrayBuffer()))].map(x=>x.toString(16).padStart(2,'0')).join('').startsWith(FILES[f]);
const get=async(f,c)=>{if(await c.match(key(f)))return;
 for(const k of await caches.keys())if(k!=NAME){const o=await(await caches.open(k)).match(BASE+(f=='./'?'':f));if(o&&await good(f,o))return c.put(key(f),o)}
 for(let i=0;;i++)try{const r=await fetch(new Request(BASE+(f=='./'?'':f)+'?v='+FILES[f],{cache:'reload'}));if(!r.ok||!await good(f,r))throw Error(f);return await c.put(key(f),r)}catch(e){if(i==3)throw e;await new Promise(d=>setTimeout(d,1000*2**i))}};
self.addEventListener('install',e=>e.waitUntil((async()=>{const c=await caches.open(NAME),done=await Promise.allSettled(Object.keys(FILES).map(f=>get(f,c)));if(done.some(d=>d.status=='rejected'))throw Error('Not everything arrived');await self.skipWaiting()})()));
self.addEventListener('activate',e=>e.waitUntil((async()=>{const old=(await caches.keys()).filter(k=>k.startsWith('tilt-trivia-'));await Promise.all(old.map(k=>caches.delete(k)));
 const c=await caches.open(NAME),want=Object.keys(FILES).map(key);for(const r of await c.keys())if(!want.includes(r.url))await c.delete(r);await self.clients.claim();
 // Pages from the first versions can't reload themselves
 if(old.length)self.clients.matchAll({type:'window'}).then(w=>w.forEach(p=>p.navigate(p.url).catch(()=>{})))})()));
self.addEventListener('fetch',e=>{const r=e.request,u=new URL(r.url);if(r.method!='GET'||!u.href.startsWith(BASE))return;const f=r.mode=='navigate'?'./':u.pathname.slice(new URL(BASE).pathname.length);if(!Object.hasOwn(FILES,f))return;
 e.respondWith(caches.open(NAME).then(async c=>await c.match(key(f))||fetch(r)))});
