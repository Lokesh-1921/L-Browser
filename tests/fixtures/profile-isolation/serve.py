#!/usr/bin/env python3
# Copyright 2026 Lokesh. Original contributions: all rights reserved.
"""Loopback-only storage/profile fixture. No accounts, credentials, or request logs."""
import argparse
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent
LABELS = {'alpha', 'beta', 'private'}
COOKIE = 'l_browser_fixture_session'
ASSETS = {'/fixture/': ('index.html', 'text/html; charset=utf-8'),
          '/fixture/child': ('index.html', 'text/html; charset=utf-8'),
          '/fixture/app.js': ('app.js', 'text/javascript; charset=utf-8'),
          '/fixture/style.css': ('style.css', 'text/css; charset=utf-8'),
          '/fixture/worker.js': ('worker.js', 'text/javascript; charset=utf-8')}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass  # Never record cookies, authorization, URLs, or request bodies.

    def allowed(self):
        port = self.server.server_port
        hosts = {f'127.0.0.1:{port}', f'localhost:{port}'}
        return self.headers.get('Host', '').lower() in hosts

    def reply(self, status, body=b'', mime='application/json', cookie=None):
        self.send_response(status)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'")
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Connection', 'close')
        if cookie:
            self.send_header('Set-Cookie', cookie)
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if not self.allowed():
            return self.reply(403)
        path = urlsplit(self.path).path
        if path in ASSETS:
            name, mime = ASSETS[path]
            return self.reply(200, (ROOT / name).read_bytes(), mime)
        if path == '/fixture/session':
            context = None
            try:
                jar = SimpleCookie(); jar.load(self.headers.get('Cookie', ''))
                if COOKIE in jar and jar[COOKIE].value in LABELS:
                    context = jar[COOKIE].value
            except Exception:
                pass
            return self.reply(200, json.dumps({'context': context}).encode())
        return self.reply(404)

    def do_POST(self):
        if not self.allowed():
            return self.reply(403)
        origin = 'http://' + self.headers.get('Host', '').lower()
        if self.headers.get('Origin') != origin:
            return self.reply(403)
        if (self.path != '/fixture/session' or self.headers.get('Content-Type') != 'application/json' or
                self.headers.get('Transfer-Encoding') is not None):
            return self.reply(400)
        try:
            length = int(self.headers.get('Content-Length', '0'))
            if not 1 <= length <= 64:
                return self.reply(413)
            data = json.loads(self.rfile.read(length))
            if not isinstance(data, dict) or set(data) != {'context'} or data['context'] not in LABELS | {None}:
                return self.reply(400)
        except (ValueError, TypeError):
            return self.reply(400)
        value = data['context'] or ''
        age = '; Max-Age=0' if data['context'] is None else '; Max-Age=3600'
        return self.reply(200, b'{"ok":true}', cookie=f'{COOKIE}={value}; HttpOnly; SameSite=Strict; Path=/fixture/{age}')


def make_server(port=53444):
    return ThreadingHTTPServer(('127.0.0.1', port), Handler)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=53444)
    args = parser.parse_args()
    with make_server(args.port) as server:
        print(f'Owned profile fixture: http://127.0.0.1:{server.server_port}/fixture/', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
