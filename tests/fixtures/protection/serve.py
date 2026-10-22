# Copyright 2026 Lokesh. Original contributions: all rights reserved.
"""Loopback-only request fixtures; never serves arbitrary files or records payloads."""
import argparse
import base64
import hashlib
import json
import re
import threading
import uuid
from collections import OrderedDict
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

ROOT = Path(__file__).resolve().parent
PROBES = {'allowed', 'tracker-fetch', 'tracker-script', 'tracker-image',
          'tracker-frame', 'tracker-redirect', 'tracker-worker', 'tracker-websocket'}


class FixtureServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port=0):
        super().__init__(('127.0.0.1', port), Handler)
        self.runs = OrderedDict()
        self.lock = threading.Lock()

    def origin(self, host='127.0.0.1'):
        return f'http://{host}:{self.server_port}'


class Handler(BaseHTTPRequestHandler):
    protocol_version = 'HTTP/1.1'

    def log_message(self, *_):
        pass  # No URLs, query strings, headers, bodies or browser data in logs.

    def valid_host(self):
        return self.headers.get('Host') in {
            f'127.0.0.1:{self.server.server_port}',
            f'localhost:{self.server.server_port}'}

    def send(self, status, body=b'', mime='text/plain; charset=utf-8', headers=None):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if (not self.valid_host() or self.path != '/runs' or
                self.headers.get('Origin') not in {
                    self.server.origin(), self.server.origin('localhost')}):
            self.close_connection = True
            return self.send(403)
        if self.headers.get('Content-Length') != '2' or self.rfile.read(2) != b'{}':
            self.close_connection = True
            return self.send(400)
        with self.server.lock:
            run = uuid.uuid4().hex
            self.server.runs[run] = []
            while len(self.server.runs) > 8:
                self.server.runs.popitem(last=False)
        self.send(201, json.dumps({'run': run}), 'application/json')

    def do_GET(self):
        if not self.valid_host():
            return self.send(403)
        url = urlsplit(self.path)
        if url.path in {'/', '/app.js', '/sw.js'} and not url.query:
            name, mime = {'/': ('index.html', 'text/html; charset=utf-8'),
                          '/app.js': ('app.js', 'text/javascript'),
                          '/sw.js': ('sw.js', 'text/javascript')}[url.path]
            headers = {'Content-Security-Policy': "default-src 'self'; script-src 'self' http://localhost:* http://127.0.0.1:*; connect-src 'self' http://localhost:* http://127.0.0.1:* ws://localhost:* ws://127.0.0.1:*; img-src 'self' http://localhost:* http://127.0.0.1:*; frame-src 'self' http://localhost:* http://127.0.0.1:*; style-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'"}
            return self.send(200, (ROOT / name).read_bytes(), mime, headers)
        query = parse_qs(url.query, keep_blank_values=True)
        run = query.get('run', [''])[0]
        if set(query) != {'run'} or len(query['run']) != 1 or not re.fullmatch(r'[a-f0-9]{32}', run):
            return self.send(400)
        with self.server.lock:
            if run not in self.server.runs:
                return self.send(404)
            if url.path == '/events':
                return self.send(200, json.dumps(self.server.runs[run]), 'application/json')
            name = url.path.removeprefix('/probe/')
            if url.path == '/redirect':
                name = 'redirect'
            elif not url.path.startswith('/probe/') or name not in PROBES:
                return self.send(404)
            if len(self.server.runs[run]) >= 128:
                return self.send(429)
            # Only a fixed case label and controlled host: no request contents.
            self.server.runs[run].append({'case': name,
                                         'host': self.headers['Host'].split(':')[0]})
        origin = self.headers.get('Origin')
        cors = {'Access-Control-Allow-Origin': origin} if origin in {
            self.server.origin(), self.server.origin('localhost')} else {}
        if name == 'redirect':
            target = 'localhost' if self.headers['Host'].startswith('127.') else '127.0.0.1'
            return self.send(302, headers={'Location': self.server.origin(target) + '/probe/tracker-redirect?run=' + run, **cors})
        if name == 'tracker-image':
            return self.send(200, '<svg xmlns="http://www.w3.org/2000/svg" width="1" height="1"><rect width="1" height="1" fill="green"/></svg>', 'image/svg+xml', cors)
        if name == 'tracker-script':
            return self.send(200, 'document.documentElement.dataset.fixtureScript="loaded";', 'text/javascript', cors)
        if name == 'tracker-frame':
            return self.send(200, '<!doctype html><title>Local frame fixture</title><p>Real cross-site fixture frame.</p>', 'text/html', cors)
        if name == 'tracker-websocket':
            # RFC 6455 opening handshake only, followed by a normal Close frame.
            try:
                key = self.headers['Sec-WebSocket-Key']
                if self.headers.get('Upgrade', '').lower() != 'websocket' or len(base64.b64decode(key, validate=True)) != 16:
                    raise ValueError()
            except (KeyError, ValueError, TypeError):
                return self.send(400)
            accept = base64.b64encode(hashlib.sha1((key + '258EAFA5-E914-47DA-95CA-C5AB0DC85B11').encode()).digest()).decode()
            self.send_response(101)
            for k, v in {'Upgrade': 'websocket', 'Connection': 'Upgrade', 'Sec-WebSocket-Accept': accept}.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(b'\x88\x02\x03\xe8')
            self.close_connection = True
            return
        self.send(200, 'local fixture response', headers=cors)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=53443)
    args = parser.parse_args()
    with FixtureServer(args.port) as server:
        print('Fixture only:', server.origin(), flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
