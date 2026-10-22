// Copyright 2026 Lokesh. Original contributions: all rights reserved.
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',event=>event.waitUntil(self.clients.claim()));
self.addEventListener('fetch',event=>{const u=new URL(event.request.url);if(u.origin!==self.location.origin||u.pathname!=='/fixture/worker-state'){return;}event.respondWith((async()=>{const cache=await caches.open('l-browser-isolation-fixture');const record=await cache.match('/fixture/record');let context=null;if(record){const data=await record.json();if(['alpha','beta','private'].includes(data.context)){context=data.context;}}return new Response(JSON.stringify({context}),{headers:{'Content-Type':'application/json','Cache-Control':'no-store'}});})());});
