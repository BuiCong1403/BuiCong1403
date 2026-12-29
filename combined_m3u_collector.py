from urllib.parse import urlparse
from urllib.parse import unquote
from urllib.parse import urlencode
from urllib.request import Request, urlopen

try:
    import requests
except Exception:
    requests = None


try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass


BASE_DIR = Path(__file__).resolve().parent
ALL_M3U = BASE_DIR / "all.m3u"
OTT_M3U = BASE_DIR / "ott.m3u"
HIGHLIGHT_M3U = BASE_DIR / "highlight.m3u"
DASFOOTBALL_M3U = BASE_DIR / "dasfootball.m3u"
VANLINH_SPORT_M3U = BASE_DIR / "vanlinh_sport.m3u"
TINHLAGI_HIGHLIGHT_M3U = BASE_DIR / "hl.m3u"
TINHLAGI_M3U = BASE_DIR / "tinhlagi.m3u"
THETHAOCOBAN_M3U = BASE_DIR / "thethaocoban.m3u"
SLOW_SOURCES_ARCHIVE = BASE_DIR / "slow_sources_archive.json"
VMTTV_VTV_CACHE = BASE_DIR / "vmttv_vtv_cache.json"
KHANDAIA_CACHE = BASE_DIR / "khandaia_cache.json"
VSC9_CACHE = BASE_DIR / "vsc9_cache.json"
H24_HIGHLIGHT_CACHE = BASE_DIR / "h24_highlight_cache.json"
SLOW_SOURCES_M3U = BASE_DIR / "slow_sources.m3u"
TZ_VN = timezone(timedelta(hours=7))

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

CHUOICHIEN_TOKEN = os.environ.get("CHUOICHIEN_TOKEN", "").strip()
CHUOICHIEN_SITE_URL = os.environ.get("CHUOICHIEN_SITE_URL", "https://live25.chuoichientv.com")
CHUOICHIEN_SITE_REF = os.environ.get("CHUOICHIEN_SITE_REF", "https://live.chuoichientv.com")
CHUOICHIEN_API_URL = os.environ.get(
    "CHUOICHIEN_API_URL",
