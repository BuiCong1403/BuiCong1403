"""Refresh verified NemBien links, with son90pro as a supplementary source."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
import json
import requests
import combined_m3u_collector as c

SNAPSHOT = c.BASE_DIR / 'nembien_snapshot.json'
REFERENCE = 'https://raw.githubusercontent.com/son90pro/NemBien-TV/main/playlist.m3u'
HEADERS = {'User-Agent': c.UA, 'Referer': 'https://nembientv.com/'}


def load_snapshot():
    try:
        rows = json.loads(SNAPSHOT.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    return c.filter_current_and_future_events(rows)


def valid(row):
    try:
        with requests.get(row['stream_url'], headers=HEADERS, timeout=(5, 10), stream=True) as r:
            return r.ok and next(r.iter_content(1024), b'').lstrip().startswith(b'#EXTM3U')
    except requests.RequestException:
        return False


def main():
    now = datetime.now(c.TZ_VN)
    rows = []
    try:
        r = requests.get('https://nembientv.com/cms-schedule.json', headers=HEADERS, timeout=15)
        r.raise_for_status()
        matches = r.json()['response']
        def resolve(m):
            dt = datetime.fromtimestamp(float(m['timestamp']), c.TZ_VN)
            if not now - timedelta(hours=3) <= dt <= now + timedelta(hours=24):
                return None
            try:
                response = requests.get('https://nembientv.com/truc-tiep/' + m['matchId'],
                                        params={'kd_source': 1}, headers=HEADERS, timeout=10)
                response.raise_for_status()
                url = response.json().get('streamUrl', '')
                if not c.is_hls_url(url):
                    return None
                return dict(source='NemBienTV', group='NemBienTV',
                            name=dt.strftime('%H:%M %d/%m') + ' ' + m['home'] + ' vs ' + m['away'],
                            logo=m.get('homeLogo', ''), stream_url=url, referer=HEADERS['Referer'], user_agent=c.UA)
            except (requests.RequestException, ValueError):
                return None
        with ThreadPoolExecutor(max_workers=6) as pool:
            rows.extend(x for x in pool.map(resolve, matches) if x)
    except (requests.RequestException, ValueError, KeyError) as exc:
        print('Schedule unavailable:', type(exc).__name__)
    rows += c.collect_m3u_playlist('NemBienTV', REFERENCE, 'NemBienTV', referer=HEADERS['Referer'], timeout=15)
    rows += load_snapshot()
    rows = c.filter_current_and_future_events(rows)
    with ThreadPoolExecutor(max_workers=6) as pool:
        checks = list(pool.map(valid, rows))
    rows = c.dedupe_and_sort_channels([r for r, ok in zip(rows, checks) if ok])
    if not rows:
        raise RuntimeError('No verified current links; previous outputs preserved')
    # Persist only JSON-safe fields; schedule remains embedded in the title.
    saved = [{k: r.get(k, '') for k in ('source', 'group', 'name', 'logo', 'stream_url', 'referer', 'user_agent')} for r in rows]
    temp = SNAPSHOT.with_suffix('.tmp')
    temp.write_text(json.dumps(saved, ensure_ascii=False, indent=2), encoding='utf-8')
    temp.replace(SNAPSHOT)
    for path, ott in ((c.ALL_M3U, False), (c.OTT_M3U, True)):
        header, blocks = c.split_m3u_text_blocks(path.read_text(encoding='utf-8-sig'))
        kept = [b for b in blocks if not any('nembientv' in c.compact_text_key(line) for line in b[:2])]
        temp = c.BASE_DIR / 'nembien_merge.tmp.m3u'
        try:
            (c.write_ott_m3u if ott else c.write_m3u)(temp, rows)
            _, additions = c.split_m3u_text_blocks(temp.read_text(encoding='utf-8-sig'))
            c.write_m3u_text_blocks(path, header, kept + additions)
        finally:
            temp.unlink(missing_ok=True)
    print('Verified NemBien entries:', len(rows))


if __name__ == '__main__':
    main()
