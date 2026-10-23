#!/usr/bin/env python3
# Copyright 2026 Lokesh. Original contributions: all rights reserved.
"""Fixed loopback download fixtures: Range, interruption and cancellation."""
import argparse
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
import socket
import threading
import time

ROOT = Path(__file__).resolve().parent
BLOCK = (b'L Browser public download fixture. No user data.\n' * 1024)[:32768]
SIZE = 8 * 1024 * 1024
DATA = (BLOCK * ((SIZE + len(BLOCK) - 1) // len(BLOCK)))[:SIZE]
SHA256 = hashlib.sha256(DATA).hexdigest()
ETAG = '"' + SHA256 + '"'
MODIFIED = 'Thu, 01 Oct 2026 00:00:00 GMT'
ROUTES = {'/download/complete.txt', '/download/interrupted.txt', '/download/cancel.txt'}


def byte_range(value, size):
    if not value or len(value) > 64:
        raise ValueError('Invalid range')
    match = re.fullmatch(r'bytes=(\d*)-(\d*)', value)
    if not match or not any(match.groups()):
        raise ValueError('Single byte range required')
    first, last = match.groups()
    if not first:
        count = int(last)
        if count <= 0:
            raise ValueError('Empty suffix')
        return max(0, size - count), size - 1
    start = int(first)
    end = min(int(last), size - 1) if last else size - 1
    if start >= size or start > end:
        raise ValueError('Unsatisfiable range')
    return start, end


class FixtureServer(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, port, delay):
        super().__init__(('127.0.0.1', port), Handler)
        self.delay = delay
        self.state_lock = threading.Lock()
        self.interrupted_once = False
        self.stats = {path: {'requests': 0, 'ranges': 0, 'last_start': None,
                            'forced_interruptions': 0, 'client_disconnects': 0}
                      for path in ROUTES}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def headers_for(self, status, length, mime, extra=None):
        self.send_response(status)
        self.send_header('Content-Length', str(length))
        self.send_header('Content-Type', mime)
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'none'; style-src 'self'; base-uri 'none'; frame-ancestors 'none'")
        self.send_header('Connection', 'close')
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()

    def reply(self, status, data=b'', mime='text/plain; charset=utf-8', extra=None):
        self.headers_for(status, len(data), mime, extra)
        if self.command != 'HEAD':
            self.wfile.write(data)

    def do_HEAD(self):
        self.do_GET()

    def do_GET(self):
        hosts = {f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'}
        if self.headers.get('Host', '').lower() not in hosts:
            return self.reply(403)
        if self.path == '/':
            return self.reply(200, (ROOT / 'index.html').read_bytes(), 'text/html; charset=utf-8')
        if self.path == '/fixture-state':
            with self.server.state_lock:
                data = json.dumps({'sha256': SHA256, 'bytes': SIZE, 'routes': self.server.stats}).encode()
            return self.reply(200, data, 'application/json')
        if self.path not in ROUTES:
            return self.reply(404)
        start, end, status = 0, SIZE - 1, 200
        value = self.headers.get('Range')
        if_range = self.headers.get('If-Range')
        if value and (if_range is None or if_range in {ETAG, MODIFIED}):
            try:
                start, end = byte_range(value, SIZE)
            except ValueError:
                return self.reply(416, extra={'Content-Range': f'bytes */{SIZE}'})
            status = 206
        extra = {'Accept-Ranges': 'bytes', 'ETag': ETAG, 'Last-Modified': MODIFIED,
                 'Content-Disposition': 'attachment; filename="l-browser-' + self.path.rsplit('/', 1)[1] + '"'}
        if status == 206:
            extra['Content-Range'] = f'bytes {start}-{end}/{SIZE}'
        self.headers_for(status, end - start + 1, 'application/octet-stream', extra)
        if self.command == 'HEAD':
            return
        with self.server.state_lock:
            stats = self.server.stats[self.path]
            stats['requests'] += 1
            stats['ranges'] += int(status == 206)
            stats['last_start'] = start
            interrupt = self.path == '/download/interrupted.txt' and not self.server.interrupted_once and status == 200
            if interrupt:
                self.server.interrupted_once = True
                stats['forced_interruptions'] += 1
        limit = min(end + 1, start + 512 * 1024) if interrupt else end + 1
        try:
            for offset in range(start, limit, 32768):
                self.wfile.write(DATA[offset:min(offset + 32768, limit)])
                self.wfile.flush()
                if self.server.delay:
                    time.sleep(self.server.delay)
            if interrupt:
                self.connection.shutdown(socket.SHUT_RDWR)
        except (BrokenPipeError, ConnectionResetError, OSError):
            with self.server.state_lock:
                stats['client_disconnects'] += 1


def make_server(port=53445, delay=0.0625):
    return FixtureServer(port, delay)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=53445)
    args = parser.parse_args()
    with make_server(args.port) as server:
        print(f'Owned download fixture: http://127.0.0.1:{server.server_port}/ ({SIZE} bytes per file; SHA256 {SHA256})', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
