# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import importlib.util
import json
from pathlib import Path
import threading
import unittest
import urllib.error
import urllib.request

source = Path(__file__).parent / 'fixtures/profile-isolation/serve.py'
spec = importlib.util.spec_from_file_location('isolation_fixture', source)
fixture = importlib.util.module_from_spec(spec); spec.loader.exec_module(fixture)


class ProfileFixtureSafetyTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = fixture.make_server(0)
        cls.origin = 'http://127.0.0.1:' + str(cls.server.server_port)
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True); cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join()

    def request(self, path, data=None, headers=None, method=None):
        request = urllib.request.Request(self.origin+path, data=data, headers=headers or {}, method=method)
        try:
            return urllib.request.urlopen(request, timeout=3)
        except urllib.error.HTTPError as error:
            return error

    def post(self, data, **headers):
        return self.request('/fixture/session', json.dumps(data).encode(),
                            {'Origin': self.origin, 'Content-Type': 'application/json', **headers})

    def test_only_fixed_assets_are_served(self):
        for path in fixture.ASSETS:
            with self.subTest(path=path), self.request(path) as response:
                self.assertEqual(response.status, 200)
                self.assertEqual(response.headers['Cache-Control'], 'no-store')
        for path in ['/../serve.py', '/fixture/%2e%2e/serve.py', '/fixture/../../README.md']:
            with self.request(path) as response:
                self.assertEqual(response.status, 404)

    def test_host_rebinding_is_refused(self):
        with self.request('/fixture/', headers={'Host':'untrusted.example'}) as response:
            self.assertEqual(response.status, 403)

    def test_cross_origin_mutation_refused(self):
        for origin in ['', 'https://untrusted.example', self.origin+'/']:
            with self.post({'context':'alpha'}, Origin=origin) as response:
                self.assertEqual(response.status, 403)
                self.assertIsNone(response.headers.get('Set-Cookie'))

    def test_only_artificial_labels_are_accepted(self):
        for value in ['alpha', 'beta', 'private', None]:
            with self.post({'context':value}) as response:
                self.assertEqual(response.status, 200)
                cookie=response.headers['Set-Cookie']
                self.assertIn('HttpOnly', cookie); self.assertIn('SameSite=Strict', cookie)
                self.assertIn('Path=/fixture/', cookie)
        for data in [{'context':'not-allowed'}, {'context':[]}, {'context':True}, {'context':'alpha','extra':'data'}, []]:
            with self.post(data) as response:
                self.assertEqual(response.status, 400)
                self.assertIsNone(response.headers.get('Set-Cookie'))

    def test_bounded_body_and_content_type(self):
        with self.request('/fixture/session', b'x'*65, {'Origin':self.origin,'Content-Type':'application/json'}) as response:
            self.assertEqual(response.status, 413)
        with self.request('/fixture/session', b'{}', {'Origin':self.origin,'Content-Type':'text/plain'}) as response:
            self.assertEqual(response.status, 400)

    def test_session_response_excludes_unknown_cookie_data(self):
        for cookie, expected in [('l_browser_fixture_session=alpha; unrelated=fixture-only', 'alpha'), ('l_browser_fixture_session=unexpected', None)]:
            with self.request('/fixture/session', headers={'Cookie':cookie}) as response:
                data=response.read()
                self.assertEqual(json.loads(data), {'context':expected})
                self.assertNotIn(b'unrelated', data)
                self.assertNotIn(b'unexpected', data)

    def test_no_cross_origin_read_or_privileged_access(self):
        with self.request('/fixture/') as response:
            self.assertIsNone(response.headers.get('Access-Control-Allow-Origin'))
            csp=response.headers['Content-Security-Policy']
            self.assertIn("frame-ancestors 'none'", csp)
            self.assertIn("script-src 'self'", csp)
            self.assertNotIn('unsafe-inline', csp)

    def test_authentication_requires_exact_fixture_credential(self):
        for header in ['', 'Bearer fixture-only', 'Basic malformed', 'Basic YWxwaGE6d3Jvbmc=']:
            with self.subTest(header=header), self.request('/fixture/auth', headers={'Authorization': header}) as response:
                self.assertEqual(response.status, 401)
                self.assertIn('Basic realm="L Browser local fixture"', response.headers['WWW-Authenticate'])
                self.assertEqual(json.loads(response.read()), {'authenticated': False})

    def test_authentication_returns_only_allowlisted_context(self):
        for header, expected in fixture.AUTH.items():
            with self.request('/fixture/auth', headers={'Authorization': header}) as response:
                self.assertEqual(response.status, 200)
                self.assertEqual(json.loads(response.read()), {'context': expected})
                self.assertEqual(response.headers['Cache-Control'], 'no-store')
                self.assertIsNone(response.headers.get('Set-Cookie'))

    def test_authentication_is_not_reported_by_other_routes(self):
        header=next(iter(fixture.AUTH))
        with self.request('/fixture/session', headers={'Authorization': header}) as response:
            self.assertEqual(json.loads(response.read()), {'context': None})
            self.assertIsNone(response.headers.get('WWW-Authenticate'))
        with self.request('/fixture/auth', headers={'Host': 'untrusted.example', 'Authorization': header}) as response:
            self.assertEqual(response.status, 403)
            self.assertIsNone(response.headers.get('WWW-Authenticate'))


if __name__ == '__main__':
    unittest.main()
