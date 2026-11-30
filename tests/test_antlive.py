import unittest
import json
import tempfile
from pathlib import Path
from datetime import timedelta
from unittest.mock import patch
import combined_m3u_collector as c


class AntLiveTests(unittest.TestCase):
    def test_api_links_survive_runner_cdn_failure(self):
        payload = {'success': True, 'data': {'ongoingLivestreams': [
            {'houseId': '1', 'houseName': 'A vs B',
             'playStreamAddress': 'https://example.com/a.flv',
             'playStreamAddress2': 'https://example.com/a.m3u8'}]}}
        with tempfile.TemporaryDirectory() as folder, patch.object(c, 'BASE_DIR', Path(folder)), \
             patch.object(c, 'fetch_json_no_cache', side_effect=[{'same-origin': True}, payload]), \
             patch.object(c, 'fetch_antlive_schedule', return_value=[dict(
                 matchTime=int((c.datetime.now(c.TZ_VN)+timedelta(hours=2)).timestamp()),
                 homeTeam={'teamName': 'A'}, awayTeam={'teamName': 'B'},
                 anchorAppointmentVoList=[{'houseId': '1'}])]), \
             patch.object(c.requests, 'get', side_effect=c.requests.ConnectionError('CDN unavailable')):
            rows = c.collect_antlive()
            self.assertEqual(len(rows), 2)
            self.assertEqual(len(c.recent_antlive_cache()), 2)

    def test_success_refreshes_unchanged_cache_timestamp(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'cache.json'
            rows = [dict(name='Test', stream_url='https://example.com/live.m3u8')]
            with patch.object(c, 'now_ict', return_value='2026-11-29 10:00 ICT'):
                c.save_source_cache(path, rows, 'api')
            with patch.object(c, 'now_ict', return_value='2026-11-30 10:00 ICT'):
                c.save_source_cache(path, rows, 'api', refresh_timestamp=True)
            self.assertEqual(json.loads(path.read_text())['updated'], '2026-11-30 10:00 ICT')

    def test_schedule_uses_published_room_url_and_24h_window(self):
        now = c.datetime.now(c.TZ_VN)
        def match(hours, room):
            return dict(matchTime=int((now+timedelta(hours=hours)).timestamp()),
                        result={'match': {'homeTeam': {'name': 'A'}, 'awayTeam': {'name': 'B'}}},
                        reservedAnchors=[{'houseId': room, 'nickName': 'BLV'}])
        payload = {'data': {'ongoingLivestreams': [
            {'houseId': '1', 'playStreamAddress': 'https://example.com/real.flv'},
            {'houseId': '2', 'playStreamAddress': 'https://example.com/late.flv'}],
            'matchLivestreams': [match(2, '1'), match(4, '1'), match(25, '2'), match(3, 'missing')]}}
        rows = c.antlive_scheduled_streams(payload, now)
        self.assertEqual(len(rows), 2)
        self.assertNotEqual(c.stream_dedupe_key(rows[0]), c.stream_dedupe_key(rows[1]))
        self.assertEqual(rows[0]['stream_url'], 'https://example.com/real.flv')
        self.assertIn('[Cho phat]', rows[0]['name'])

    def test_actual_streams_and_deduplicate(self):
        room = dict(houseName='A vs B', nickName='BLV', houseId='123',
                    playStreamAddress='https://example.com/a.flv',
                    playStreamAddress2='https://example.com/a.m3u8',
                    playStreamAddress3='https://example.com/a.flv')
        rows = c.parse_antlive_streams({'data': {'ongoingLivestreams': [room, room]}})
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]['name'], 'A vs B (BLV) [FLV]')
        self.assertEqual(len(c.select_ott_compatible_channels(rows)), 2)
        self.assertEqual(len(c.split_ott_channels(rows)[0]), 1)
        self.assertTrue(all(c.ott_output_group(row) == 'AntLive' for row in rows))

    def test_no_synthetic_stream(self):
        self.assertEqual(c.parse_antlive_streams({'data': {'ongoingLivestreams': [{'houseId': '123'}]}}), [])

    def test_failure_cache_expires_without_refreshing_timestamp(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(c, 'BASE_DIR', Path(folder)):
            path = Path(folder) / 'antlive_cache.json'
            row = dict(name='Test', stream_url='https://example.com/live.flv',
                       event_datetime=(c.datetime.now(c.TZ_VN)+timedelta(hours=2)).isoformat())
            for hours, count in ((1, 1), (4, 0)):
                payload = dict(updated=(c.datetime.now(c.TZ_VN)-timedelta(hours=hours)).strftime('%Y-%m-%d %H:%M ICT'), channels=[row])
                path.write_text(json.dumps(payload), encoding='utf-8')
                before = path.read_bytes()
                with patch.object(c, 'fetch_json_no_cache', side_effect=TimeoutError()):
                    self.assertEqual(len(c.collect_antlive()), count)
                self.assertEqual(path.read_bytes(), before)

    def test_pagination_does_not_stop_at_short_page(self):
        pages = [dict(success=True, data=dict(records=[{'matchId': 'a'}], total=2)),
                 dict(success=True, data=dict(records=[{'matchId': 'b'}], total=2))]
        with patch.object(c, 'fetch_json_no_cache', side_effect=pages) as fetch:
            self.assertEqual(len(c.fetch_antlive_schedule('https://example.com', c.datetime.now(c.TZ_VN))), 2)
            self.assertIn('pageNum=2', fetch.call_args.args[0])

    def test_direct_video_and_finished_match(self):
        now = c.datetime.now(c.TZ_VN)
        match = dict(matchTime=int((now+timedelta(hours=1)).timestamp()),
                     homeTeam={'teamName': 'A'}, awayTeam={'teamName': 'B'},
                     videoUrl='https://example.com/match.m3u8', matchStatus=1)
        data = {'data': {'matchLivestreams': [match]}}
        self.assertEqual(len(c.antlive_scheduled_streams(data, now)), 1)
        match['matchStatus'] = 3
        self.assertEqual(c.antlive_scheduled_streams(data, now), [])
