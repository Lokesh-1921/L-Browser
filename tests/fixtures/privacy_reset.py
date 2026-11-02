#!/usr/bin/env python3
# Copyright 2026 Lokesh. Original contributions: all rights reserved.
"""Loopback-only synthetic storage fixture. No real accounts or user files."""
import argparse
import json
from threading import Lock
from urllib.parse import parse_qs
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = b'''<!doctype html><meta charset="utf-8"><title>Privacy reset fixture</title>
<style>body{font:18px system-ui;max-width:760px;margin:48px auto;padding:16px}button,a{margin:8px;padding:8px}pre{white-space:pre-wrap}</style>
<h1>Privacy reset fixture</h1><p>Synthetic local data only. Seeding is explicit.</p>
<label><input id="persistent" type="checkbox">Keep test cookie for one hour</label>
<button id="seed">Seed disposable site data</button>
<button id="inspect">Inspect stored markers</button>
<a href="/download" download="l-browser-reset-fixture.txt">Download preservation marker</a>
<pre id="status" role="status">Not inspected</pre>
<script>
const output=document.querySelector('#status');
async function inspect(){
 const dbs=await indexedDB.databases();
 const keys=await caches.keys();
 const response=await fetch('/inspect',{cache:'no-store'});
 const cookie=await response.json();
 output.textContent=JSON.stringify({cookie:cookie.present,
 localStorage:localStorage.getItem('reset-marker')==='fixture196',
 indexedDB:dbs.some(d=>d.name==='l-browser-reset-fixture'),
 cacheStorage:keys.includes('l-browser-reset-fixture')},null,2);
}
document.querySelector('#seed').onclick=async()=>{try{
 await fetch(document.querySelector('#persistent').checked ? '/seed?persistent=1' : '/seed',{cache:'no-store'});
 localStorage.setItem('reset-marker','fixture196');
 await new Promise((resolve,reject)=>{
  const r=indexedDB.open('l-browser-reset-fixture',1);
  r.onupgradeneeded=()=>r.result.createObjectStore('markers');
  r.onerror=()=>reject(r.error);
  r.onsuccess=()=>{const db=r.result;const t=db.transaction('markers','readwrite');
   t.objectStore('markers').put('fixture196','marker');
   t.oncomplete=()=>{db.close();resolve()};t.onerror=()=>{db.close();reject(t.error)};};
 });
 const cache=await caches.open('l-browser-reset-fixture');
 await cache.put('/synthetic-cached-marker',new Response('fixture196'));
 await inspect();
}catch(e){output.textContent='Fixture error: '+e.name;}};
document.querySelector('#inspect').onclick=()=>inspect().catch(e=>output.textContent='Fixture error: '+e.name);
</script>'''

class Handler(BaseHTTPRequestHandler):
    query_lock = Lock()
    query_count = 0
    last_terms = ''

    def do_GET(self):
        path = self.path.split('?', 1)[0]
        headers = {}
        if path == '/':
            try:
                query = parse_qs(self.path.partition('?')[2], max_num_fields=16)
            except ValueError:
                self.send_error(400)
                return
            if 'q' in query:
                with Handler.query_lock:
                    Handler.query_count += 1
                    Handler.last_terms = query['q'][0][:256]
            body, mime = PAGE, 'text/html; charset=utf-8'
        elif path == '/query-state':
            # Test-only, loopback-only evidence: never reads browser databases.
            with Handler.query_lock:
                body = json.dumps({'queries': Handler.query_count,
                                   'last_terms': Handler.last_terms}).encode()
            mime = 'application/json'
        elif path == '/seed':
            body, mime = b'seeded', 'text/plain'
            headers['Set-Cookie'] = ('l_browser_reset_marker=fixture196; Path=/; SameSite=Lax' +
                                     ('; Max-Age=3600' if self.path.partition('?')[2] == 'persistent=1' else ''))
        elif path == '/inspect':
            present = 'l_browser_reset_marker=fixture196' in self.headers.get('Cookie', '')
            body, mime = (b'{"present":true}' if present else b'{"present":false}'), 'application/json'
        elif path == '/download':
            body, mime = b'L Browser synthetic download preservation marker.\n', 'text/plain'
            headers['Content-Disposition'] = 'attachment; filename="l-browser-reset-fixture.txt"'
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', mime)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'")
        self.send_header('Content-Length', str(len(body)))
        for key, value in headers.items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *_):
        pass

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=0)
    args = parser.parse_args()
    server = ThreadingHTTPServer(('127.0.0.1', args.port), Handler)
    print(f'Privacy reset fixture: http://127.0.0.1:{server.server_port}/', flush=True)
    server.serve_forever()
