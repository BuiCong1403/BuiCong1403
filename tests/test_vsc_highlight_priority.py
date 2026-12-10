import unittest
from datetime import datetime, timedelta

import combined_m3u_collector as c


class HighlightPriorityTests(unittest.TestCase):
    def test_prefer_automatic_source_but_keep_other_matches(self):
        day = datetime.now(c.TZ_VN).date()
        def row(source, url, date=day, name="Aston Villa vs Paris Saint Germain"):
            return dict(source=source, group="Highlight", name=name,
                        stream_url=url, event_date=date, skip_event_filter=True)
        primary = row("PreviousHighlight", "https://storage-api.sports-data.online/test/index.m3u8")
        duplicate = row("DasFootballHighlight", "https://example.com/duplicate.mp4")
        other = row("DasFootballHighlight", "https://example.com/other.mp4", name="Arsenal vs Chelsea")
        old = row("DasFootballHighlight", "https://example.com/old.mp4", day - timedelta(days=4))
        result = c.dedupe_and_sort_channels([duplicate, other, old, primary])
        urls = {x["stream_url"] for x in result}
        self.assertNotIn(duplicate["stream_url"], urls)
        self.assertTrue({primary["stream_url"], other["stream_url"], old["stream_url"]} <= urls)


if __name__ == "__main__":
    unittest.main()
