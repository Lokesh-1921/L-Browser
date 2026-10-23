# Copyright 2026 Lokesh. Original contributions: all rights reserved.
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
import netlog_summary as ns


def sample():
    return {'constants':{'logEventTypes':{'URL_REQUEST_START_JOB':99},'logEventPhase':{'PHASE_BEGIN':1}},
            'events':[
                {'type':99,'phase':1,'source':{'id':1},'params':{'url':'https://user:private-password@public.example/private-path?token=private-token','headers':['Cookie: private-cookie']}},
                {'type':99,'phase':1,'source':{'id':1},'params':{'url':'http://public.example/redirected'}},
                {'type':99,'phase':1,'source':{'id':2},'params':{'url':'https://private-host.example/private-path'}},
                {'type':99,'phase':2,'source':{'id':2},'params':{'net_error':-1}},
                {'type':42,'phase':1,'params':{'url':'https://unrelated.example/secret'}}]}


class NetLogSummaryTests(unittest.TestCase):
    def test_default_does_not_emit_any_hosts_or_private_values(self):
        result=ns.summarize(json.dumps(sample()).encode())
        self.assertEqual(result['request_start_events'],3)
        self.assertEqual(result['unique_request_sources'],2)
        self.assertEqual(result['unlisted_host_start_events'],3)
        self.assertEqual(result['reviewed_hosts'],{})
        text=json.dumps(result)
        for value in ['public.example','private-host.example','private-password','private-token','private-path','Cookie','private-cookie','unrelated.example']:
            self.assertNotIn(value,text)

    def test_only_explicit_exact_host_is_included(self):
        result=ns.summarize(json.dumps(sample()).encode(),['public.example'])
        self.assertEqual(result['reviewed_hosts'],{'public.example':2})
        self.assertEqual(result['unlisted_host_start_events'],1)
        self.assertEqual(result['schemes'],{'http':1,'https':2})
        self.assertNotIn('private-',json.dumps(result))

    def test_unparsed_or_non_network_urls_are_counted_without_echo(self):
        log=sample();log['events']=[{'type':99,'phase':1,'params':{'url':url}} for url in ['file:///private.txt','https://[invalid',None,'x'*16385]]
        result=ns.summarize(json.dumps(log).encode())
        self.assertEqual(result['request_start_events'],4)
        self.assertEqual(result['unparsed_start_events'],4)
        self.assertEqual(result['reviewed_hosts'],{})

    def test_bound_and_schema_failures(self):
        for data in [b'x'*(ns.MAX_BYTES+1),b'\xff',b'{}',b'[]',b'{"events":[],"constants":{"logEventTypes":{}}}']:
            with self.subTest(size=len(data)),self.assertRaises(ValueError):ns.summarize(data)
        for hosts in [['UPPER.example'],['*.example'],['user@public.example'],['public.example/path'],['public.example']*65]:
            with self.subTest(host_count=len(hosts)),self.assertRaises(ValueError):ns.summarize(json.dumps(sample()).encode(),hosts)

    def test_cli_bounds_read_and_does_not_echo_private_parse_errors(self):
        class Stream(io.BytesIO):
            def read(self,size=-1):self.requested=size;return super().read(size)
        stream=Stream(b'{"private-token":unclosed')
        output,errors=io.StringIO(),io.StringIO()
        with patch.object(sys,'argv',['netlog_summary.py','private-path']),patch.object(Path,'open',return_value=stream),patch('sys.stdout',output),patch('sys.stderr',errors):
            self.assertEqual(ns.main(),1)
        self.assertEqual(stream.requested,ns.MAX_BYTES+1)
        self.assertEqual(output.getvalue(),'')
        self.assertNotIn('private-',errors.getvalue())


if __name__=='__main__':unittest.main()
