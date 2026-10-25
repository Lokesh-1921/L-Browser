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

    def test_public_flow_is_opt_in_and_never_emits_payloads(self):
        log=sample();log['events']=[
            {'type':99,'phase':1,'params':{'url':'https://www.google.com/complete/s?q=private-token&key=private-key','headers':['Cookie: private-cookie']}},
            {'type':99,'phase':1,'params':{'url':'https://www.google.com:443/complete/search?q=other-private'}},
            {'type':99,'phase':2,'params':{'url':'https://www.google.com/complete/s?q=private-token'}}]
        raw=json.dumps(log).encode()
        self.assertNotIn('reviewed_flow_start_events',ns.summarize(raw))
        result=ns.summarize(raw,allowed_flows=['google-suggestions'])
        self.assertEqual(result['reviewed_flow_start_events'],{'google-suggestions':2})
        self.assertEqual(result['reviewed_hosts'],{})
        for private in ['www.google.com','private-token','private-key','private-cookie','complete/s','other-private']:
            self.assertNotIn(private,json.dumps(result))

    def test_lookalike_unknown_and_credential_urls_are_not_public_flow(self):
        log=sample();log['events']=[{'type':99,'phase':1,'params':{'url':url}} for url in [
            'https://www.google.com.evil.test/complete/s',
            'http://www.google.com/complete/s',
            'https://www.google.com:8443/complete/s',
            'https://user:private-password@www.google.com/complete/s',
            'https://www.google.com/unreviewed/private-path',
            'https://www.google.com/complete/s/unknown',
            'https://www.google.com:invalid/complete/s']]
        result=ns.summarize(json.dumps(log).encode(),allowed_flows=['google-suggestions'])
        self.assertEqual(result['reviewed_flow_start_events'],{'google-suggestions':0})
        self.assertNotIn('private-',json.dumps(result))

    def test_unknown_and_excess_flow_names_fail_without_input_echo(self):
        for flows in [['private-token'],['google-suggestions']*9,[123]]:
            with self.subTest(flows=flows),self.assertRaises(ValueError):
                ns.summarize(json.dumps(sample()).encode(),allowed_flows=flows)

    def test_cli_explicit_flow_stays_aggregate_only(self):
        log=sample();log['events']=[{'type':99,'phase':1,'params':{'url':'https://www.google.com/complete/s?q=private-token'}}]
        out=io.StringIO()
        with patch.object(sys,'argv',['netlog_summary.py','fixture','--allow-flow','google-suggestions']), \
             patch.object(Path,'open',return_value=io.BytesIO(json.dumps(log).encode())),patch('sys.stdout',out):
            self.assertEqual(ns.main(),0)
        result=json.loads(out.getvalue())
        self.assertEqual(result['reviewed_flow_start_events'],{'google-suggestions':1})
        self.assertNotIn('private-token',out.getvalue())

    def test_cli_unknown_flow_does_not_echo_argument(self):
        errors=io.StringIO()
        with patch.object(sys,'argv',['netlog_summary.py','fixture','--allow-flow','private-token']), \
             patch.object(Path,'open',return_value=io.BytesIO(json.dumps(sample()).encode())),patch('sys.stderr',errors):
            self.assertEqual(ns.main(),1)
        self.assertNotIn('private-token',errors.getvalue())


if __name__=='__main__':unittest.main()
