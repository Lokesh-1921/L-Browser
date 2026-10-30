// Copyright 2026 Lokesh. Original contributions: all rights reserved.
self.addEventListener('install',()=>self.skipWaiting());
self.addEventListener('activate',e=>e.waitUntil(self.clients.claim()));
self.addEventListener('message',e=>e.waitUntil((async()=>{try{const header=await(await fetch('/echo')).json();e.ports[0].postMessage({api:navigator.globalPrivacyControl ?? 'unavailable',header});}catch(error){e.ports[0].postMessage({error:error.message});}})()));
