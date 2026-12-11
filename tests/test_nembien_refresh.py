import unittest
from unittest.mock import patch, MagicMock
import nembien_refresh as n


class NemBienTests(unittest.TestCase):
    def test_rejects_placeholder_html_and_accepts_playlist(self):
        for ok, body, expected in [(False, b'Not found', False),
                                   (True, b'<html>Error</html>', False),
                                   (True, b'#EXTM3U\n#EXTINF:5,\npart.ts', True)]:
            response = MagicMock()
            response.__enter__.return_value = response
            response.ok = ok
            response.iter_content.return_value = iter([body])
            with patch.object(n.requests, 'get', return_value=response):
                self.assertEqual(n.valid({'stream_url': 'https://example.com/live.m3u8'}), expected)


if __name__ == '__main__':
    unittest.main()
