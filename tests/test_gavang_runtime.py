import json
import unittest
from unittest.mock import Mock, patch
import combined_m3u_collector as c

class RuntimeTests(unittest.TestCase):
    def parse(self, sources):
        config = {'api': 'https://api.example.com', 'match': 'match1', 'sport': 'football',
                  'b': 'gavang69.com', 'hosts': [dict(host='cdn.example.com', path='/live', renditionSuffix='_hd')]}
        response = Mock()
        response.json.return_value = {'sources': sources}
        with patch.object(c, 'request_get', return_value=response) as get:
            rows = c.gavang_runtime_streams('var w=window,d=document,cfg=' + json.dumps(config) + ',own={};')
            self.assertEqual(get.call_args.kwargs['params']['match'], 'match1')
            return rows

    def test_expand_published_stream_id(self):
        self.assertEqual(self.parse([{'streamId': 'abc'}]),
                         ['https://cdn.example.com/live/abc_hd.m3u8', 'https://cdn.example.com/live/abc_hd.flv'])

    def test_direct_urls_and_promos(self):
        self.assertEqual(self.parse([{'hls': 'https://promo.example.com/promo/a/index.m3u8'},
                                    {'flv': 'https://cdn.example.com/real.flv'}]),
                         ['https://cdn.example.com/real.flv'])

    def test_legacy_page_without_config(self):
        self.assertEqual(c.gavang_runtime_streams('<html></html>'), [])
