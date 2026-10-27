# Copyright 2026 Lokesh. Original contributions: all rights reserved.
"""Bounded loopback preview fixtures. Logs route counts, never user input/URLs."""
import argparse
from collections import Counter
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import threading
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
FILES = {'/': ('index.html', 'text/html'),
         '/destination': ('destination.html', 'text/html'),
         '/fixture.js': ('fixture.js', 'text/javascript')}

class Server(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self, port=0):
        super().__init__(('127.0.0.1', port), Handler)
        self.counts = Counter()
        self.lock = threading.Lock()

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass
    def reply(self, status, body=b'', mime='text/plain', extra=None):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(status)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; object-src 'none'; base-uri 'none'")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.headers.get('Host') not in {
                f'127.0.0.1:{self.server.server_port}',
                f'localhost:{self.server.server_port}'}:
            self.reply(403)
            return
        path = urlsplit(self.path).path
        if path == '/counts':
            with self.server.lock:
                data = dict(self.server.counts)
            self.reply(200, json.dumps(data), 'application/json')
            return
        if path not in {*FILES, '/second', '/popup', '/redirect', '/download', '/review-race'}:
            self.reply(404)
            return
        with self.server.lock:
            self.server.counts[path] += 1
        if path in FILES:
            name, mime = FILES[path]
            self.reply(200, (ROOT / name).read_bytes(), mime)
        elif path == '/review-race':
            # Explicitly navigated test route only; never used by normal pages.
            # Fixed destination and finite delay exercise document replacement
            # while a native review is open, without scripted browser privileges.
            self.reply(200, '<!doctype html><title>Review race fixture</title>'
                       '<h1>Review race fixture</h1><p>This explicit test page '
                       'navigates to the other loopback host after 8 seconds.</p>',
                       'text/html', {'Refresh':
                           f'8; url=http://localhost:{self.server.server_port}/second'})
        elif path == '/redirect':
            self.reply(302, extra={'Location': f'http://localhost:{self.server.server_port}/destination'})
        elif path == '/download':
            self.reply(200, 'Original local L Browser Quick Peek test download.\n',
                       extra={'Content-Disposition': 'attachment; filename="l-browser-peek-fixture.txt"'})
        else:
            title = 'Peek second page' if path == '/second' else 'Peek child popup'
            self.reply(200, f'<!doctype html><title>{title}</title><h1>{title}</h1><p>Real browser-managed page.</p>', 'text/html')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=53445)
    args = parser.parse_args()
    if not 1024 <= args.port <= 65535:
        parser.error('Use an unprivileged local port')
    server = Server(args.port)
    print(f'Loopback fixture ready on127.0.0.1:{server.server_port}', flush=True)
    server.serve_forever()
