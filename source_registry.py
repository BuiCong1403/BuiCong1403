"""Optional daily domain hints, restricted to existing collectors."""
from functools import lru_cache
from urllib.parse import urlsplit
import requests

URL = 'https://raw.githubusercontent.com/phuonganhapple22/phuonganh/main/data/source-domains.txt'

def parse_domains(text):
    result = {}
    for line in text.splitlines():
        key, sep, value = line.strip().partition('=')
        if not sep or key.startswith('#'):
            continue
        value = value.strip().rstrip('/')
        parsed = urlsplit(value)
        if parsed.scheme == 'https' and parsed.hostname and not parsed.username and not parsed.query and not parsed.fragment:
            result[key.strip()] = value
    return result

@lru_cache(maxsize=1)
def domains():
    try:
        response = requests.get(URL, timeout=8)
        response.raise_for_status()
        return parse_domains(response.text)
    except (requests.RequestException, ValueError):
        return {}

def domain(key, fallback):
    return domains().get(key, fallback)
