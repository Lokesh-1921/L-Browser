#!/usr/bin/env python3
"""Serve disposable browser smoke fixtures on loopback, never a product website."""
import argparse
import hashlib
import json
import os
import secrets
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
DOWNLOAD = b"Project L Browser native Chromium baseline download fixture.\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--state", type=Path, required=True)
    args = parser.parse_args()
    filename = f"project-l-baseline-smoke-{secrets.token_hex(4)}.txt"
    template = (ROOT / "tests/fixtures/browser-smoke.html").read_text()

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            path = urlsplit(self.path).path
            if path == "/redirect":
                self.send_response(302)
                self.send_header("Location", "/page-two")
                self.end_headers()
                return
            if path == "/download":
                body, content_type = DOWNLOAD, "text/plain; charset=utf-8"
            elif path in ("/", "/page-two"):
                title = "Project L smoke fixture" if path == "/" else "Project L smoke page two"
                body = template.replace("{{TITLE}}", title).encode()
                content_type = "text/html; charset=utf-8"
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            if path == "/download":
                self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_args):
            pass  # Test-only endpoint; no browsing history or request log needed.

    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    state = {"pid": os.getpid(), "url": f"http://127.0.0.1:{server.server_port}/",
             "download_filename": filename, "download_sha256": hashlib.sha256(DOWNLOAD).hexdigest(),
             "download_bytes": len(DOWNLOAD), "purpose": "disposable-loopback-browser-smoke"}
    args.state.parent.mkdir(parents=True, exist_ok=True)
    args.state.write_text(json.dumps(state, indent=2) + "\n")
    print(json.dumps(state, indent=2), flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
