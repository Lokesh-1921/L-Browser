# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import http.client
import importlib.util
import json
from pathlib import Path
import threading
import unittest

spec = importlib.util.spec_from_file_location('protection_fixture', Path(__file__).parent / 'fixtures/protection/serve.py')
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)


class ProtectionFixtureTests(unittest.TestCase):
    def setUp(self):
        self.server = fixture.FixtureServer()
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()

    def request(self, path, method='GET', body=None, headers=None):
        conn = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=2)
        conn.request(method, path, body, headers or {})
        res = conn.getresponse()
        result = res.status, dict(res.getheaders()), res.read()
        conn.close()
        return result

    def run_id(self):
        return json.loads(self.request('/runs', 'POST', '{}', {'Origin': self.server.origin()})[2])['run']

    def test_only_known_assets_no_file_reader(self):
        self.assertIn(b'Protection request fixture', self.request('/')[2])
        for path in ('/../serve.py', '/serve.py', '/?path=/etc/passwd'):
            self.assertIn(self.request(path)[0], (400, 404))

    def test_host_and_run_creation_origin_checks(self):
        self.assertEqual(self.request('/', headers={'Host': 'example.com'})[0], 403)
        self.assertEqual(self.request('/runs', 'POST', '{}', {'Origin': 'https://example.com'})[0], 403)
        self.assertEqual(self.request('/runs', 'POST', '{}')[0], 403)
        self.assertEqual(self.request('/runs', 'POST', 'large', {'Origin': self.server.origin()})[0], 400)

    def test_fixed_trace_records_no_credentials_or_payload(self):
        run = self.run_id()
        self.request('/probe/tracker-fetch?run=' + run, headers={'Cookie': 'fixture=private', 'Authorization': 'fixture-only'})
        data = json.loads(self.request('/events?run=' + run)[2])
        self.assertEqual(data, [{'case': 'tracker-fetch', 'host': '127.0.0.1'}])
        self.assertNotIn('private', json.dumps(data))

    def test_redirect_has_fixed_alternate_loopback_destination(self):
        run = self.run_id()
        status, headers, _ = self.request('/redirect?run=' + run)
        self.assertEqual(status, 302)
        self.assertEqual(headers['Location'], self.server.origin('localhost') + '/probe/tracker-redirect?run=' + run)
        self.assertEqual(self.request('/redirect?run=' + run + '&to=https://example.com')[0], 400)

    def test_cors_only_known_fixture_origins(self):
        run = self.run_id()
        path = '/probe/allowed?run=' + run
        self.assertEqual(self.request(path, headers={'Origin': self.server.origin('localhost')})[1]['Access-Control-Allow-Origin'], self.server.origin('localhost'))
        self.assertNotIn('Access-Control-Allow-Origin', self.request(path, headers={'Origin': 'https://example.com'})[1])
        self.assertNotIn('Access-Control-Allow-Origin', self.request('/events?run=' + run)[1])

    def test_bounded_runs_and_event_counts(self):
        first = self.run_id()
        for _ in range(8):
            current = self.run_id()
        self.assertEqual(self.request('/events?run=' + first)[0], 404)
        for _ in range(128):
            self.assertEqual(self.request('/probe/allowed?run=' + current)[0], 200)
        self.assertEqual(self.request('/probe/allowed?run=' + current)[0], 429)

    def test_unknown_or_ambiguous_runs_rejected(self):
        run = self.run_id()
        for query in ('', 'run=invalid', 'run=' + run + '&run=' + run):
            self.assertEqual(self.request('/events?' + query)[0], 400)

    def test_rfc_websocket_opening_handshake(self):
        run = self.run_id()
        conn = http.client.HTTPConnection('127.0.0.1', self.server.server_port, timeout=2)
        conn.request('GET', '/probe/tracker-websocket?run=' + run, headers={'Upgrade': 'websocket', 'Connection': 'Upgrade', 'Sec-WebSocket-Version': '13', 'Sec-WebSocket-Key': 'dGhlIHNhbXBsZSBub25jZQ=='})
        res = conn.getresponse()
        self.assertEqual(res.status, 101)
        self.assertEqual(res.headers['Sec-WebSocket-Accept'], 's3pPLMBiTxaQ9kYGzzhZRbK+xOo=')
        conn.close()


if __name__ == '__main__':
    unittest.main()
