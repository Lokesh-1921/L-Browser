# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import hashlib
import http.client
import importlib.util
from pathlib import Path
import threading
import unittest
import urllib.error
import urllib.request

spec = importlib.util.spec_from_file_location('download_fixture', Path(__file__).parent / 'fixtures/downloads/serve.py')
fixture = importlib.util.module_from_spec(spec); spec.loader.exec_module(fixture)


class DownloadFixtureTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = fixture.make_server(0, delay=0)
        cls.origin = f'http://127.0.0.1:{cls.server.server_port}'
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True); cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown(); cls.server.server_close(); cls.thread.join()

    def request(self, path, headers=None, method='GET'):
        try:
            return urllib.request.urlopen(urllib.request.Request(self.origin + path, headers=headers or {}, method=method), timeout=3)
        except urllib.error.HTTPError as error:
            return error

    def test_fixed_file_hash_and_headers(self):
        with self.request('/download/complete.txt') as response:
            self.assertEqual(hashlib.sha256(response.read()).hexdigest(), fixture.SHA256)
            self.assertEqual(response.headers['Accept-Ranges'], 'bytes')
            self.assertEqual(response.headers['ETag'], fixture.ETAG)
            self.assertIsNone(response.headers.get('Access-Control-Allow-Origin'))
            self.assertIn('attachment;', response.headers['Content-Disposition'])

    def test_single_closed_open_and_suffix_ranges(self):
        for value, start, end in [('bytes=17-39',17,39),('bytes=8388598-',fixture.SIZE-10,fixture.SIZE-1),('bytes=-10',fixture.SIZE-10,fixture.SIZE-1)]:
            with self.subTest(value=value), self.request('/download/complete.txt', {'Range':value}) as response:
                self.assertEqual(response.status, 206)
                self.assertEqual(response.headers['Content-Range'], f'bytes {start}-{end}/{fixture.SIZE}')
                self.assertEqual(response.read(), fixture.DATA[start:end+1])

    def test_invalid_ranges_fail_without_data(self):
        for value in ['bytes=0-1,5-7','bytes=-0','bytes=8388608-','bytes=5-3','bytes=-','bytes='+'1'*65+'-']:
            with self.subTest(value=value), self.request('/download/complete.txt', {'Range':value}) as response:
                self.assertEqual(response.status, 416)
                self.assertEqual(response.headers['Content-Range'], f'bytes */{fixture.SIZE}')
                self.assertEqual(response.read(), b'')

    def test_if_range_validator(self):
        for validator, expected in [(fixture.ETAG,206),(fixture.MODIFIED,206),('"changed"',200)]:
            with self.request('/download/complete.txt', {'Range':'bytes=10-19','If-Range':validator}) as response:
                self.assertEqual(response.status, expected)
                data = response.read()
                self.assertEqual(len(data), 10 if expected == 206 else fixture.SIZE)

    def test_disconnect_then_range_reconstructs_exact_content(self):
        with self.request('/download/interrupted.txt') as response:
            with self.assertRaises(http.client.IncompleteRead) as caught:
                response.read()
        partial = caught.exception.partial
        self.assertEqual(len(partial), 512*1024)
        with self.request('/download/interrupted.txt', {'Range':f'bytes={len(partial)}-','If-Range':fixture.ETAG}) as response:
            self.assertEqual(response.status, 206)
            self.assertEqual(hashlib.sha256(partial+response.read()).hexdigest(), fixture.SHA256)
        self.assertEqual(self.server.stats['/download/interrupted.txt']['forced_interruptions'], 1)

    def test_head_has_no_transfer_or_interruption(self):
        before = self.server.stats['/download/cancel.txt']['requests']
        with self.request('/download/cancel.txt', method='HEAD') as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(int(response.headers['Content-Length']), fixture.SIZE)
            self.assertEqual(response.read(), b'')
        self.assertEqual(self.server.stats['/download/cancel.txt']['requests'], before)

    def test_fixed_paths_host_and_state_boundaries(self):
        for path in ['/../serve.py','/download/complete.txt?file=private','/download/%2e%2e/serve.py']:
            with self.request(path) as response:
                self.assertEqual(response.status,404)
        with self.request('/fixture-state', {'Host':'untrusted.example'}) as response:
            self.assertEqual(response.status,403)
        with self.request('/fixture-state', {'Cookie':'unrelated=private','Authorization':'Bearer artificial'}) as response:
            data=response.read()
            self.assertNotIn(b'unrelated',data); self.assertNotIn(b'Bearer',data)


if __name__ == '__main__':
    unittest.main()
