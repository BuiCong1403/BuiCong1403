import unittest
from xoilac_ott_export import convert, SLOTS

class ExportTests(unittest.TestCase):
    def test_ott_conversion_and_duplicates(self):
        text = '#EXTM3U\n#EXTINF:-1,17:30 - 07/12 - Đội A\n#EXTVLCOPT:http-referrer=https://example.com\nhttps://example.com/a.flv?token=abc\n'
        rows = convert(text + text)
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][1], '17:30 07/12 Doi A')
        self.assertTrue(rows[0][2].endswith('?token=abc'))

    def test_bad_download_rejected(self):
        for text in ['<html>Error</html>', '#EXTM3U\n', '#EXTM3U\n#EXTINF:-1,A\nhttps://example.com/a.mpd']:
            with self.assertRaises(ValueError):
                convert(text)

    def test_retry_slot_matches_primary(self):
        self.assertEqual(SLOTS['30 3 * * *'][0], SLOTS['0 4 * * *'][0])
        self.assertTrue(SLOTS['0 11 * * *'][1])
