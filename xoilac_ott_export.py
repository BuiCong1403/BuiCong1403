"""Independent OTT backup; failed downloads never replace the last playlist."""
import argparse
from datetime import datetime, timedelta, timezone
import json
from pathlib import Path
import re
import unicodedata
from urllib.parse import urlsplit
import requests

ROOT = Path(__file__).resolve().parent
SOURCE = 'https://raw.githubusercontent.com/csev7n/xoilacz-iptv/refs/heads/main/playlist.m3u'
TZ = timezone(timedelta(hours=7))
SLOTS = {'30 3 * * *': ('morning', False), '0 4 * * *': ('morning', True),
         '30 10 * * *': ('evening', False), '0 11 * * *': ('evening', True)}

def ascii_text(value):
    value = value.replace('đ', 'd').replace('Đ', 'D')
    return unicodedata.normalize('NFKD', value).encode('ascii', 'ignore').decode().strip()

def convert(text):
    if not text.lstrip('\ufeff\r\n ').startswith('#EXTM3U'):
        raise ValueError('Source is not an M3U playlist')
    rows, seen, title = [], set(), None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith('#EXTINF:'):
            title = ascii_text(line.partition(',')[2])
        elif line and not line.startswith('#'):
            parsed = urlsplit(line)
            if title and parsed.scheme in {'https', 'http'} and parsed.hostname and parsed.path.lower().endswith(('.flv', '.m3u8')):
                match = re.match(r'^(\d{2}:\d{2})\s*-?\s*(\d{2})/(\d{2})\s*-?\s*(.*)', title)
                key = (99, 99, '99:99', title)
                if match:
                    clock, day, month, name = match.groups()
                    title = f'{clock} {day}/{month} {name}'
                    key = (int(month), int(day), clock, name)
                if (title, line) not in seen:
                    seen.add((title, line))
                    rows.append((key, title, line))
            title = None
    if not rows:
        raise ValueError('No valid HLS/FLV entries; previous playlist preserved')
    rows.sort()
    return rows

def main(schedule=''):
    now = datetime.now(TZ)
    slot, retry = SLOTS.get(schedule, ('manual', False))
    state_path = ROOT / 'xoilac_update_state.json'
    try:
        state = json.loads(state_path.read_text(encoding='utf-8'))
    except (OSError, ValueError):
        state = {}
    key = f'{now:%Y-%m-%d}:{slot}'
    output = ROOT / 'xoilac.m3u'
    if retry and state.get('successful_slot') == key and output.exists():
        try:
            convert(output.read_text(encoding='utf-8'))
            print('Primary update succeeded; retry skipped.')
            return
        except ValueError:
            pass
    response = requests.get(SOURCE, params={'refresh': int(now.timestamp())}, timeout=(10, 45))
    response.raise_for_status()
    rows = convert(response.content.decode('utf-8-sig'))
    body = f'#EXTM3U\n# Updated : {now:%Y-%m-%d %H:%M} ICT\n# Total : {len(rows)}\n\n'
    body += ''.join(f'#EXTINF:0,{title}\n#EXTGRP:XL-FLV\n{url}\n\n' for _, title, url in rows)
    temporary = output.with_suffix('.tmp')
    temporary.write_text(body, encoding='utf-8')
    temporary.replace(output)
    state_path.write_text(json.dumps({'successful_slot': key, 'updated': now.isoformat(), 'entries': len(rows)}, indent=2) + '\n', encoding='utf-8')
    print(f'Exported {len(rows)} entries to xoilac.m3u')

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--schedule', default='')
    main(parser.parse_args().schedule)
