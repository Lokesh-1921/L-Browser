#!/usr/bin/env python3
# Copyright 2026 Lokesh. Original contributions: all rights reserved.
"""Loopback-only GPC fixture. No cookies, browsing log, or external services."""
import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def do_GET(self):
        path = urlsplit(self.path).path
        if path == '/echo':
            body = json.dumps({'secGPC': self.headers.get('Sec-GPC')}).encode()
            mime = 'application/json'
        elif path in ('/', '/frame', '/cross-frame', '/worker.js', '/sw.js'):
            name = {'/': 'index.html', '/frame': 'frame.html',
                    '/cross-frame': 'frame.html'}.get(path, path[1:])
            body = Path(__file__).with_name(name).read_bytes()
            mime = 'text/javascript' if path.endswith('.js') else 'text/html'
            if path in ('/', '/frame', '/cross-frame'):
                signal = json.dumps(self.headers.get('Sec-GPC')).replace('<', '\\u003c')
                body = body.replace(b'NAVIGATION_SIGNAL', signal.encode())
                parent = json.dumps(f'http://127.0.0.1:{self.server.server_port}')
                body = body.replace(b'PARENT_ORIGIN', parent.encode())
        else:
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Security-Policy',
                         "default-src 'self'; script-src 'self' 'unsafe-inline'; "
                         "worker-src 'self'; connect-src 'self'; frame-src 'self' "
                         f"http://localhost:{self.server.server_port}")
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--port', type=int, default=53449)
    args = parser.parse_args()
    ThreadingHTTPServer(('127.0.0.1', args.port), Handler).serve_forever()
