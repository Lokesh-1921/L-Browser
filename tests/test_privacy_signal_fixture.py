"""The fixture reports only real request headers; it does not invent signals."""
import importlib.util
import json
from pathlib import Path
import threading
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer

class PrivacyFixtureTests(unittest.TestCase):
    def test_actual_header_and_static_routes(self):
        source = Path(__file__).parent / 'fixtures/privacy-signals/serve.py'
        spec = importlib.util.spec_from_file_location('privacy_signal_fixture', source)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        server = ThreadingHTTPServer(('127.0.0.1', 0), module.Handler)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        root = f'http://127.0.0.1:{server.server_port}'
        try:
            with urlopen(root + '/echo') as response:
                self.assertIsNone(json.load(response)['secGPC'])
            with urlopen(Request(root + '/echo', headers={'Sec-GPC': '1'})) as response:
                self.assertEqual(json.load(response)['secGPC'], '1')
            with urlopen(Request(root + '/', headers={'Sec-GPC': '1'})) as response:
                self.assertIn(b'const navigationSignal = \"1\";', response.read())
            # Header text is untrusted: never allow a literal closing script
            # tag to become executable fixture markup when embedded in HTML.
            hostile = '</script><script>alert(1)</script>'
            for route in ['/', '/frame', '/cross-frame']:
                with urlopen(Request(root + route, headers={'Sec-GPC': hostile})) as response:
                    data = response.read()
                    self.assertNotIn(hostile.encode(), data)
                    self.assertIn(b'\\u003c/script>', data)
                    self.assertTrue(response.headers['Content-Type'].startswith('text/html'))
            for route in ['/../config/upstream.lock.json', '/unknown', '/frame_protocol.test.js']:
                with self.assertRaises(HTTPError) as error:
                    urlopen(root + route)
                self.assertEqual(error.exception.code, 404)
                error.exception.close()
            for route in ['/', '/frame', '/cross-frame', '/worker.js', '/sw.js']:
                with urlopen(root + route) as response:
                    data = response.read()
                    self.assertTrue(data)
                    self.assertEqual(response.headers['Cache-Control'], 'no-store')
                    self.assertNotIn(b'NAVIGATION_SIGNAL', data)
                    self.assertNotIn(b'PARENT_ORIGIN', data)
                    self.assertIn(f'http://localhost:{server.server_port}',
                                  response.headers['Content-Security-Policy'])
        finally:
            server.shutdown()
            server.server_close()
            thread.join(timeout=5)
