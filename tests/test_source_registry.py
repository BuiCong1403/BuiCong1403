import unittest
from unittest.mock import patch
import requests
import source_registry as registry
import combined_m3u_collector as c

class RegistryTests(unittest.TestCase):
    def tearDown(self):
        registry.domains.cache_clear()

    def test_parse_only_https_origins(self):
        self.assertEqual(registry.parse_domains('# ignored=x\ngiovang=https://example.com/\nbad=http://example.com\nsecret=https://user:pass@example.com'), {'giovang': 'https://example.com'})

    def test_failure_keeps_default(self):
        registry.domains.cache_clear()
        with patch.object(registry.requests, 'get', side_effect=requests.Timeout):
            self.assertEqual(registry.domain('giovang', 'https://fallback.test'), 'https://fallback.test')

    def test_removed_sources_cannot_return_from_reference(self):
        for name in ['AntLive', 'NemBienTV', 'TraDaTV']:
            self.assertTrue(c.is_removed_channel({'source': name}))
        self.assertFalse(c.is_removed_channel({'source': 'GioVang'}))
