import unittest
from unittest.mock import patch
import combined_m3u_collector as c

class GioVangTests(unittest.TestCase):
    def test_same_url_keeps_distinct_fixtures_not_quality_duplicates(self):
        fixtures = [dict(id=str(i), date='03/12/2026', time=t, status_code='NS')
                    for i, t in enumerate(['17:00', '21:00'])]
        def fetch(url, **kwargs):
            if '/api/fixtures/' not in url:
                return {'response': fixtures}
            item = dict(fixtures[int(url.rstrip('/').split('/')[-1])])
            item.update(teams={'home': {'name': 'A'}, 'away': {'name': 'B'}},
                        blv=[dict(blv_name='Test', pc_stream_url='https://example.com/live.m3u8',
                                  mobile_stream_url='https://example.com/live.m3u8')])
            return {'response': item}
        with patch.object(c, 'fetch_json_no_cache', side_effect=fetch), \
             patch('source_registry.domain', side_effect=lambda key, fallback: fallback), \
             patch.object(c, 'GIOVANG_USE_JASMIN_FALLBACK', False):
            rows = c.collect_giovang_api()
        self.assertEqual(len(rows), 2)
        self.assertTrue(all(row['referer'] == 'https://giovang.baby/' for row in rows))
