# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import http.client
import importlib.util
import json
from pathlib import Path
import threading
import unittest

PATH = Path(__file__).resolve().parent / 'fixtures/quick-peek/serve.py'
spec = importlib.util.spec_from_file_location('peek_fixture', PATH)
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)

class QuickPeekFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = fixture.Server()
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()
    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)
    def request(self, path, host=None, method='GET'):
        connection = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=3)
        headers = {} if host is None else {'Host': host}
        try:
            connection.request(method, path, headers=headers)
            response = connection.getresponse()
            return response.status, dict(response.getheaders()), response.read()
        finally:
            connection.close()
    def test_route_counts_omit_query_and_user_input(self):
        status, headers, body = self.request('/destination?private-draft=fixture-only')
        self.assertEqual(status, 200)
        self.assertIn('default-src', headers['Content-Security-Policy'])
        status, _, body = self.request('/counts')
        self.assertEqual(status, 200)
        counts = json.loads(body)
        self.assertGreaterEqual(counts['/destination'], 1)
        self.assertNotIn(b'private-draft', body)
        self.assertTrue(set(counts).issubset({*fixture.FILES, '/second', '/popup', '/redirect', '/download', '/review-race'}))
    def test_unknown_paths_traversal_and_nonlocal_hosts_refused(self):
        for path in ['/unknown', '/../AGENTS.md', '/%2e%2e/AGENTS.md']:
            self.assertEqual(self.request(path)[0], 404)
        self.assertEqual(self.request('/', 'unrelated.example')[0], 403)
    def test_redirect_is_fixed_loopback_and_not_query_controlled(self):
        status, headers, _ = self.request('/redirect?target=https://unrelated.example')
        self.assertEqual(status, 302)
        self.assertEqual(headers['Location'], f'http://localhost:{self.server.server_port}/destination')
    def test_review_race_has_fixed_bounded_local_navigation(self):
        status, headers, body = self.request('/review-race?target=https://unrelated.example&delay=0')
        self.assertEqual(status, 200)
        self.assertEqual(headers['Refresh'],
                         f'8; url=http://localhost:{self.server.server_port}/second')
        self.assertNotIn(b'unrelated.example', body)
        self.assertEqual(headers['Cache-Control'], 'no-store')
        self.assertIn('Review race fixture', body.decode())
    def test_download_and_write_rejection(self):
        status, headers, body = self.request('/download')
        self.assertEqual(status, 200)
        self.assertEqual(headers['Content-Disposition'], 'attachment; filename="l-browser-peek-fixture.txt"')
        self.assertLess(len(body), 100)
        self.assertEqual(self.request('/destination', method='POST')[0], 501)

if __name__ == '__main__':
    unittest.main()
