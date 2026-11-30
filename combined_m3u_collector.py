import html
import base64
import hashlib
import json
import os
import re
import sys
import time
import unicodedata
import warnings
from concurrent.futures import ThreadPoolExecutor, TimeoutError, as_completed
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs
from urllib.parse import quote
from urllib.parse import urljoin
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
    "https://api.chuoichientv.com/v1/matches?page=1&limit=200&sport=&type=blv",
)
BONG_LAU_SITE_URL = os.environ.get("BONG_LAU_SITE_URL", "https://lau03.bonglautv1.org")
BONG_LAU_REFERER = os.environ.get("BONG_LAU_REFERER", "https://lau03.bonglautv1.org/")
BONG_LAU_API_URL = os.environ.get(
    "BONG_LAU_API_URL",
    "https://api-v2.chuoichientv.net/v2/matches?page=1&limit=200&sport=&type=blv",
)
KHANDAIA_FRONTEND_URL = os.environ.get("KHANDAIA_FRONTEND", "https://xoiche.live")
KHANDAIA_FRONTEND_CANDIDATES = [
    value.strip().rstrip("/")
    for value in os.environ.get(
        "KHANDAIA_FRONTEND_CANDIDATES",
        "https://xoiche.live,https://xoiche2.live",
    ).split(",")
    if value.strip()
]
KHANDAIA_KNOWN_API_BASE = os.environ.get("KHANDAIA_API", "https://sv.khandai-a.xyz/api/v1/external")
KHANDAIA_INTERNAL_API_BASE = os.environ.get("KHANDAIA_INTERNAL_API", KHANDAIA_FRONTEND_URL).rstrip("/")
COLATV_FRONTEND_URL = os.environ.get("COLATV_FRONTEND", "https://colatv48.live")
COLATV_API_URL = os.environ.get("COLATV_API", "https://api.cltvlv.com/api/matches")
BTFY_FRONTEND_URL = os.environ.get("BTFY_FRONTEND_URL", "https://btfy.io/")
BTFY_API_URL = os.environ.get("BTFY_API_URL", "https://api.gvapi.cc/api/matches")
BTFY_LIMIT = int(os.environ.get("BTFY_LIMIT", "260") or "260")
BTFY_GROUP = os.environ.get("BTFY_GROUP", "Rocket50/BTFY")
BIAOM_SITE_URL = os.environ.get("BIAOM_SITE_URL", "https://biaomtv.pro/")
BIAOM_SITE_CANDIDATES = [
    value.strip()
    for value in os.environ.get(
        "BIAOM_SITE_CANDIDATES",
        "https://biaomtv18.com/,https://biaomtv17.com/,https://biaomtv15.com/,https://biaomtv.pro/",
    ).split(",")
    if value.strip()
]
LUONGSON_API_URL = os.environ.get("LUONGSON_API", "https://api-ls.cdnokvip.com/api/get-livestream-group")
LUONGSON_MATCH_URL = os.environ.get("LUONGSON_MATCH", "https://api-ls.cdnokvip.com/api/match-detail?matchId=%s")
SOCOLIVE_API_URL = os.environ.get("SOCOLIVE_API_URL", "https://json.vnres.co/matches.json?v=%d")
SOCOLIVE_LIVE_ROOMS_URL = os.environ.get("SOCOLIVE_LIVE_ROOMS_URL", "https://json.vnres.co/all_live_rooms.json?v=%d")
SOCOLIVE_MATCH_URL = os.environ.get("SOCOLIVE_MATCH_URL", "https://json.vnres.co/room/%s/detail.json?v=%d")
SOCOLIVE_REFERER = os.environ.get("SOCOLIVE_REFERER", "https://socoliveaus.co/")
SOCOLIVE_LIMIT = int(os.environ.get("SOCOLIVE_LIMIT", "160"))
SOCOLIVE_LIVE_ROOM_LIMIT = int(os.environ.get("SOCOLIVE_LIVE_ROOM_LIMIT", "220"))
NAUXOI_API_BASE = os.environ.get("NAUXOI_API", "https://apixx.connect9nx.com/api")
NAUXOI_SITE_URL = os.environ.get("NAUXOI_SITE", "https://nauxoi.fit/")
TIEULAMWC_API_BASE = os.environ.get("TIEULAMWC_API", "https://api.tlap17062026.com")
TIEULAMWC_REFERERS = [
    item.strip()
    for item in os.environ.get("TIEULAMWC_REFERERS", "https://sv2.tieulam2.xyz/,https://sv2.tieulamwc.com/").split(",")
    if item.strip()
]
GIOVANG_REFERER = os.environ.get("GIOVANG_REFERER", "https://giovang.city/")
GIOVANG_API_LIVE = os.environ.get(
    "GIOVANG_API_LIVE",
    "https://live-api.keonhacaitp.one/storage/livestream/live.json",
)
GIOVANG_API_ALL = os.environ.get(
    "GIOVANG_API_ALL",
    "https://live-api.keonhacaitp.one/storage/livestream/all.json",
)
GIOVANG_API_FIXTURES = os.environ.get("GIOVANG_API_FIXTURES", "https://live-api.keonhacaitp.one/api/fixtures/")
GIOVANG_OLD_API_LIVE = "https://live-api.keovip88.net/storage/livestream/live.json"
GIOVANG_OLD_API_ALL = "https://live-api.keovip88.net/storage/livestream/all.json"
GIOVANG_OLD_API_FIXTURES = "https://live-api.keovip88.net/api/fixtures/"
GIOVANG_LIMIT = int(os.environ.get("GIOVANG_LIMIT", "1000"))
GIOVANG_FALLBACK_JSON_URL = os.environ.get(
    "GIOVANG_FALLBACK_JSON_URL",
    "https://raw.githubusercontent.com/jasminliu98/giovang-stream/refs/heads/main/output.json",
)
GIOVANG_USE_JASMIN_FALLBACK = os.environ.get("GIOVANG_USE_JASMIN_FALLBACK", "0").strip().lower() in {
    "1",
    "true",
    "yes",
    "on",
}
PHAOHOA_API_BASE = (os.environ.get("PHAOHOA_API") or "https://xoiche.live").rstrip("/")
PHAOHOA_FRONTEND_URL = (os.environ.get("PHAOHOA_FRONTEND") or "https://xoiche.live").rstrip("/")
XOICHE_BASE_URL = (os.environ.get("XOICHE_BASE_URL") or PHAOHOA_FRONTEND_URL or "https://xoiche.live").rstrip("/")
XOICHE_SOURCE_WORKERS = int(os.environ.get("XOICHE_SOURCE_WORKERS", "8") or "8")
XOICHE_MAX_SOURCE_MATCHES = int(os.environ.get("XOICHE_MAX_SOURCE_MATCHES", "80") or "80")
XOICHE_SOURCE_TOTAL_TIMEOUT = int(os.environ.get("XOICHE_SOURCE_TOTAL_TIMEOUT", "35") or "35")
CHOANG_ENTRY_SITE_URL = os.environ.get("CHOANG_ENTRY_SITE_URL", "https://choangtv.com/")
CHOANG_DEFAULT_DOMAIN = os.environ.get("CHOANG_DEFAULT_DOMAIN", "choangtv21.com")
CHOANG_SITE_URL = os.environ.get("CHOANG_SITE_URL", f"https://{CHOANG_DEFAULT_DOMAIN}")
CHOANG_API_URL = os.environ.get("CHOANG_API_URL", f"https://api.{CHOANG_DEFAULT_DOMAIN}/matchSchedule/getList")
CHOANG_DETAIL_URL = os.environ.get("CHOANG_DETAIL_URL", f"https://api.{CHOANG_DEFAULT_DOMAIN}/matchSchedule/getDetail")
CHOANG_CDN_BASE = os.environ.get("CHOANG_CDN_BASE", "https://cdn.sports-cas889abxfileposo.site/live")
CHOANG_DAYS = int(os.environ.get("CHOANG_DAYS", "7"))
HOIQUAN_API_BASE = os.environ.get("HOIQUAN_API_BASE", "https://sv.hoiquantv.xyz/api/v1/external")
HOIQUAN3_REFERER = os.environ.get("HOIQUAN3_REFERER", "https://sv2.hoiquan3.live/")
HOIQUAN1_REFERER = os.environ.get("HOIQUAN1_REFERER", "https://sv2.hoiquan1.live/")
HOIQUAN_REFERER = os.environ.get("HOIQUAN_REFERER", HOIQUAN3_REFERER)
XAYCON_REFERER = os.environ.get("XAYCON_REFERER", "https://sv2.xaycon3.live/")
BUGIO_REFERER = os.environ.get("BUGIO_REFERER", "https://sv1.bugio9.live/")
VONGCAM_API_URL = os.environ.get("VONGCAM_API", "https://sv.bugiotv.xyz/internal/api/matches")
VONGCAM_FRONTEND_URL = os.environ.get("VONGCAM_FRONTEND", BUGIO_REFERER)
QUECHOA_SITE_URL = os.environ.get("QUECHOA_SITE_URL", "https://quechoa11.live")
QUECHOA_HOME_URL = os.environ.get("QUECHOA_HOME_URL", "https://quechoa11.live/")
VSC9_URL = os.environ.get("VSC9_URL", "https://www.livinginterior.in/")
VSC9_REFERER = os.environ.get("VSC9_REFERER", VSC9_URL)
VSC9_MIWAM_URL = os.environ.get("VSC9_MIWAM_URL", "https://live.miwam.io/")
VSC9_TINHLAGI_FALLBACK = os.environ.get("VSC9_TINHLAGI_FALLBACK", "0").strip().lower() not in {"0", "false", "no"}
VSC9_TODAY_MIN_LINKS = int(os.environ.get("VSC9_TODAY_MIN_LINKS", "10") or "10")
S8TV_SITE_URL = os.environ.get("S8TV_SITE_URL", "https://s8tvkc.top/")
S8TV_SITE_CANDIDATES = [
    value.strip().rstrip("/") + "/"
    for value in os.environ.get(
        "S8TV_SITE_CANDIDATES",
        "https://s8tvkc.top/,https://us8tv.com/vi-vn/,https://casinodao.io/",
    ).split(",")
    if value.strip()
]
VEBOTV_SITE_URL = os.environ.get("VEBOTV_SITE_URL", "https://vebotv.work/")
VEBOTV_GROUP = os.environ.get("VEBOTV_GROUP", "VeboTV")
VEBOTV_LIMIT = int(os.environ.get("VEBOTV_LIMIT", "160") or "160")
VEBOTV_WORKERS = int(os.environ.get("VEBOTV_WORKERS", "10") or "10")
SUTBONG_SITE_URLS = [
    value.strip().rstrip("/") + "/"
    for value in os.environ.get(
        "SUTBONG_SITE_URLS",
        "https://footballvn.net/,https://sutbong.net/",
    ).split(",")
    if value.strip()
]
SUTBONG_SITE_URL = SUTBONG_SITE_URLS[0] if SUTBONG_SITE_URLS else "https://footballvn.net/"
SUTBONG_MAX_MATCHES = int(os.environ.get("SUTBONG_MAX_MATCHES", "60") or "60")
SUTBONG_WORKERS = int(os.environ.get("SUTBONG_WORKERS", "10") or "10")
PHALANG_SITE_URL = os.environ.get("PHALANG_SITE_URL", "https://phalang.live/").rstrip("/") + "/"
PHALANG_API_BASE = os.environ.get("PHALANG_API_BASE", "https://api.plapi202624081158.com").rstrip("/")
THTT_M3U_URL = os.environ.get("THTT_M3U_URL", "https://thtt.pages.dev/tttt.m3u")
ALL_CHANNEL_M3U_URL = os.environ.get(
    "ALL_CHANNEL_M3U_URL",
    "https://raw.githubusercontent.com/huybuonvp/xem_football/refs/heads/main/All_CHANNEL.m3u",
)
VMTTV_M3U_URL = os.environ.get(
    "VMTTV_M3U_URL",
    "https://raw.githubusercontent.com/vuminhthanh12/vuminhthanh12/refs/heads/main/vmttv",
)
DEKIKI_VTV_M3U_URL = os.environ.get(
    "DEKIKI_VTV_M3U_URL",
    "https://raw.githubusercontent.com/Bacbenny/Verceliptv/refs/heads/main/dekiki",
)
CUONGHEHE_VTV_M3U_URL = os.environ.get(
    "CUONGHEHE_VTV_M3U_URL",
    "https://raw.githubusercontent.com/cuongnh1989/iptv/refs/heads/main/cuonghehe",
)
VMTTV_VTV_MIN_GOOD_COUNT = int(os.environ.get("VMTTV_VTV_MIN_GOOD_COUNT", "10") or "10")
MYTV_FPT_EVENTS_M3U_URL = os.environ.get(
    "MYTV_FPT_EVENTS_M3U_URL",
    "https://raw.githubusercontent.com/thaichieucm92/MyTV/9c3081488d0dccb26381819d0d1120c3110f0b2d/MyTVnew",
)
LKVN_FPT_EVENTS_M3U_URL = os.environ.get(
    "LKVN_FPT_EVENTS_M3U_URL",
    "https://raw.githubusercontent.com/LKVN85/GIAI-TRI/3410a334f3e86938dd644cfe11dca70e4bf71a7b/LKVN%20GIAI%20TRI.M3U",
)
CUONGHEHE_M3U_URL = os.environ.get(
    "CUONGHEHE_M3U_URL",
    "https://raw.githubusercontent.com/cuongnh1989/iptv/refs/heads/main/cuonghehe",
)
TT1_4K_M3U_PATH = Path(os.environ.get("TT1_4K_M3U_PATH", str(BASE_DIR / "tt1.m3u")))
TT1_4K_ALLOWED_PREFIXES = tuple(
    prefix.strip().lower()
    for prefix in os.environ.get("TT1_4K_ALLOWED_PREFIXES", "4K | UK,4K | VIP").split(",")
    if prefix.strip()
)
COTIVI_SPORTS_M3U_URL = os.environ.get(
    "COTIVI_SPORTS_M3U_URL",
    "https://raw.githubusercontent.com/Bacbenny/freetvco/refs/heads/main/output/cotivi_sports.m3u",
)
CHOANG_JSON_URL = os.environ.get(
    "CHOANG_JSON_URL",
    "https://raw.githubusercontent.com/jasminliu98/choang-stream/refs/heads/main/output.json",
)
CHOANG_REFERER = os.environ.get("CHOANG_REFERER", f"https://{CHOANG_DEFAULT_DOMAIN}/")
SAOKETV_BASE_URL = os.environ.get("SAOKETV_BASE_URL", "https://saoketv40.xyz/")
SAOKETV_DISCOVERY_URL = os.environ.get(
    "SAOKETV_DISCOVERY_URL",
    "https://redirect-live.66887979.xyz/v2/redirect?url=saoketv",
)
SAOKETV_REFERER = os.environ.get("SAOKETV_REFERER", "https://sk.mediastation.live/")
SAOKETV_STREAM_URL = os.environ.get(
    "SAOKETV_STREAM_URL",
    "https://wtyi0525.edgemaxcdn.org/live/x31-hd-1111/playlist.m3u8",
)
GAVANG_SITE_CANDIDATES = [
    value.strip().rstrip("/") + "/"
    for value in os.environ.get(
        "GAVANG_SITE_CANDIDATES",
        "https://gavangtvo.com/,https://gavangtv33.net/,https://gavang33.co/,https://gavangtv.mobile/",
    ).split(",")
    if value.strip()
]
GAVANG_GROUP = os.environ.get("GAVANG_GROUP", "Gà Vàng")
CDNLIVE_EVENTS_URL = os.environ.get(
    "CDNLIVE_EVENTS_URL",
    "https://api.cdnlivetv.tv/api/v1/events/sports/?user=cdnlivetv&plan=free",
)
CDNLIVE_REFERER = os.environ.get("CDNLIVE_REFERER", "https://cdnlivetv.tv/")
CDNLIVE_GROUP = os.environ.get("CDNLIVE_GROUP", "CDNLive")
CDNLIVE_LIMIT = int(os.environ.get("CDNLIVE_LIMIT", "80") or "80")
CDNLIVE_WORKERS = int(os.environ.get("CDNLIVE_WORKERS", "12") or "12")
TIVIHUB_M3U_URL = os.environ.get("TIVIHUB_M3U_URL", "https://api.tivihub.app/matches.m3u")
TIVIHUB_API_BASE_URL = os.environ.get("TIVIHUB_API_BASE_URL", "https://api.tivihub.app/api/match/")
TIVIHUB_GROUP_PREFIX = os.environ.get("TIVIHUB_GROUP_PREFIX", "Tivihub")
TIVIHUB_REFERER = os.environ.get("TIVIHUB_REFERER", "https://iframe.rumsport8.live")
TIVIHUB_LIMIT = int(os.environ.get("TIVIHUB_LIMIT", "200") or "200")
TIVIHUB_WORKERS = int(os.environ.get("TIVIHUB_WORKERS", "12") or "12")
MEBONG_SITE_URL = os.environ.get("MEBONG_SITE_URL", "https://mebongtv.live/")
MEBONG_GROUP = os.environ.get("MEBONG_GROUP", "MebongTV")
MEBONG_LIMIT = int(os.environ.get("MEBONG_LIMIT", "200") or "200")
MEBONG_WORKERS = int(os.environ.get("MEBONG_WORKERS", "6") or "6")
MEBONG_PROXY_UA = os.environ.get("MEBONG_PROXY_UA", UA)
XOILACZ_SITE_URL = os.environ.get("XOILACZ_SITE_URL", "https://xoilaczzw.cc/")
XOILACZ_REFERER = os.environ.get("XOILACZ_REFERER", "https://xlz.livecarriercdn.com/")
XOILACZ_FALLBACK_REFERERS = [
    item.strip()
    for item in os.environ.get(
        "XOILACZ_FALLBACK_REFERERS",
        "https://xlz.livecarriercdn.com/,https://xlz.domainkqt.cc/,https://xoilacxtv.tv/,https://xoilacct.tv/",
    ).split(",")
    if item.strip()
]
XOILACZ_PAGES = int(os.environ.get("XOILACZ_PAGES", "4"))
XOILACZ_TIME_BUDGET_SECONDS = int(os.environ.get("XOILACZ_TIME_BUDGET_SECONDS", "90") or "90")
XOILACZ_REQUEST_TIMEOUT = int(os.environ.get("XOILACZ_REQUEST_TIMEOUT", "5") or "5")
XOILACZ_SPORTS = [
    item.strip()
    for item in os.environ.get("XOILACZ_SPORTS", "football,basketball,tennis,volleyball,esports,badminton").split(",")
    if item.strip()
]
AZABU_BASE_URL = os.environ.get("AZABU_BASE_URL", "https://azabuglobal.com/")
AZABU_LIVE_LIMIT = int(os.environ.get("AZABU_LIVE_LIMIT", "120"))
AZABU_HIGHLIGHT_PAGES = int(os.environ.get("AZABU_HIGHLIGHT_PAGES", "3"))
NINETY_PHUTZI_BASE_URL = os.environ.get("NINETY_PHUTZI_BASE_URL", "https://90phutzba.tv/")
NINETY_PHUTZI_HIGHLIGHT_DAYS_BACK = int(os.environ.get("NINETY_PHUTZI_HIGHLIGHT_DAYS_BACK", "2") or "2")
NINETY_PHUTZI_HIGHLIGHT_PAGES = int(os.environ.get("NINETY_PHUTZI_HIGHLIGHT_PAGES", "4") or "4")
NINETY_PHUTZI_HIGHLIGHT_LIMIT = int(os.environ.get("NINETY_PHUTZI_HIGHLIGHT_LIMIT", "200") or "200")
NINETY_PHUTZI_SEED_URLS = [
    item.strip()
    for item in os.environ.get(
        "NINETY_PHUTZI_SEED_URLS",
        "https://90phutzba.tv/highlight/psg-vs-as-monaco-0205-05-09/,"
        "https://cdn.videas.fr/v-medias/s5/hlsv1/9a/15/9a15cad6-1646-46e1-ab51-6a7c4f2b8f70/playlist.m3u8",
    ).split(",")
    if item.strip()
]
DASFOOTBALL_BASE_URL = os.environ.get("DASFOOTBALL_BASE_URL", "https://dasfootball.com/")
DASFOOTBALL_HIGHLIGHT_DAYS_BACK = int(os.environ.get("DASFOOTBALL_HIGHLIGHT_DAYS_BACK", "7") or "7")
DASFOOTBALL_HIGHLIGHT_LIMIT = int(os.environ.get("DASFOOTBALL_HIGHLIGHT_LIMIT", "220") or "220")
DASFOOTBALL_ARCHIVE_PAGES = int(os.environ.get("DASFOOTBALL_ARCHIVE_PAGES", "4") or "4")
DASFOOTBALL_SEED_URLS = [
    item.strip()
    for item in os.environ.get(
        "DASFOOTBALL_SEED_URLS",
        "",
    ).split(",")
    if item.strip()
]
SUPERSPORT_BASE_URL = os.environ.get("SUPERSPORT_BASE_URL", "https://supersport.com/")
SUPERSPORT_VIDEO_URL = os.environ.get("SUPERSPORT_VIDEO_URL", "https://supersport.com/football/videos")
SUPERSPORT_VIDEO_URLS = [
    item.strip()
    for item in os.environ.get(
        "SUPERSPORT_VIDEO_URLS",
        "https://supersport.com/live-streaming/videos,"
        "https://supersport.com/football/videos,"
        "https://supersport.com/football/tour/c0ca5665-d9d9-42dc-ad86-a7f48a4da2c6/videos,"
        "https://supersport.com/rugby/videos,"
        "https://supersport.com/cricket/videos,"
        "https://supersport.com/tennis/videos,"
        "https://supersport.com/motorsport/videos",
    ).split(",")
    if item.strip()
]
SUPERSPORT_HIGHLIGHT_DAYS_BACK = int(os.environ.get("SUPERSPORT_HIGHLIGHT_DAYS_BACK", "7") or "7")
SUPERSPORT_HIGHLIGHT_LIMIT = int(os.environ.get("SUPERSPORT_HIGHLIGHT_LIMIT", "100") or "100")
SUPERSPORT_FEED_PAGE_SIZE = int(os.environ.get("SUPERSPORT_FEED_PAGE_SIZE", "50") or "50")
SUPERSPORT_FEED_PAGES = int(os.environ.get("SUPERSPORT_FEED_PAGES", "4") or "4")
SUPERSPORT_SEED_URLS = [
    item.strip()
    for item in os.environ.get(
        "SUPERSPORT_SEED_URLS",
        "https://supersport.com/football/video/14b787a5-45d1-4e23-ae83-96a22223b677/"
        "all-goals-of-the-day-8-september-2026-uefa-champions-league,"
        "https://vod.supersport.com/2019/SOC_080926_UEFA_GOALS_500K.mp4.m3u8",
    ).split(",")
    if item.strip()
]
SUPERSPORT_DAILY_GOALS_LOOKBACK_DAYS = int(os.environ.get("SUPERSPORT_DAILY_GOALS_LOOKBACK_DAYS", "7") or "7")
SUPERSPORT_DAILY_GOALS_VALIDATE = (
    os.environ.get("SUPERSPORT_DAILY_GOALS_VALIDATE", "1").strip().lower() not in {"0", "false", "no"}
)
SUPERSPORT_DAILY_GOALS_CODES = [
    item.strip()
    for item in os.environ.get(
        "SUPERSPORT_DAILY_GOALS_CODES",
        "UEFA:UEFA Champions League,"
        "UEL:UEFA Europa League,"
        "UECL:UEFA Conference League,"
        "EPL:Premier League,"
        "PL:Premier League,"
        "LALIGA:LaLiga,"
        "SERIEA:Serie A,"
        "SERIE_A:Serie A,"
        "SA:Serie A,"
        "CARABAO:Carabao Cup,"
        "FACUP:FA Cup",
    ).split(",")
    if item.strip()
]
FOOTBALLORGIN_BASE_URL = os.environ.get("FOOTBALLORGIN_BASE_URL", "https://www.footballorgin.com/")
FOOTBALLORGIN_HIGHLIGHT_DAYS_BACK = int(os.environ.get("FOOTBALLORGIN_HIGHLIGHT_DAYS_BACK", "7") or "7")
FOOTBALLORGIN_HIGHLIGHT_LIMIT = int(os.environ.get("FOOTBALLORGIN_HIGHLIGHT_LIMIT", "80") or "80")
FOOTBALLORGIN_PAGES = int(os.environ.get("FOOTBALLORGIN_PAGES", "2") or "2")
FOOTBALLORGIN_PAGE_SIZE = int(os.environ.get("FOOTBALLORGIN_PAGE_SIZE", "30") or "30")
H24_BASE_URL = os.environ.get("H24_BASE_URL", "https://www.24h.com.vn/")
H24_HIGHLIGHT_DAYS_BACK = int(os.environ.get("H24_HIGHLIGHT_DAYS_BACK", "3") or "3")
H24_HIGHLIGHT_RETENTION_DAYS = int(os.environ.get("H24_HIGHLIGHT_RETENTION_DAYS", "4") or "4")
H24_HIGHLIGHT_LIMIT = int(os.environ.get("H24_HIGHLIGHT_LIMIT", "260") or "260")
HIGHLIGHT_RETENTION_DAYS = int(os.environ.get("HIGHLIGHT_RETENTION_DAYS", "5") or "5")
H24_CATEGORY_LIMIT = int(os.environ.get("H24_CATEGORY_LIMIT", "32") or "32")
H24_AJAX_LIMIT = int(os.environ.get("H24_AJAX_LIMIT", "80") or "80")
H24_AJAX_PAGE_LIMIT = int(os.environ.get("H24_AJAX_PAGE_LIMIT", "8") or "8")
H24_SITEMAP_LIMIT = int(os.environ.get("H24_SITEMAP_LIMIT", "260") or "260")
H24_TAKE_ALL_M3U8 = os.environ.get("H24_TAKE_ALL_M3U8", "1").strip().lower() not in {"0", "false", "no"}
H24_INCLUDE_MP4 = os.environ.get("H24_INCLUDE_MP4", "0").strip().lower() not in {"0", "false", "no"}
H24_VIDEO_SITEMAP_LIMIT = int(os.environ.get("H24_VIDEO_SITEMAP_LIMIT", "120") or "120")
H24_VIDEO_SITEMAP_FILES = int(os.environ.get("H24_VIDEO_SITEMAP_FILES", "3") or "3")
HIGHLIGHT_MIN_GOOD_COUNT = int(os.environ.get("HIGHLIGHT_MIN_GOOD_COUNT", "30") or "30")
HIGHLIGHT_KEEP_PREVIOUS_ON_LOW = (
    os.environ.get("HIGHLIGHT_KEEP_PREVIOUS_ON_LOW", "1").strip().lower() not in {"0", "false", "no"}
)
PREVIOUS_HIGHLIGHT_M3U_URL = os.environ.get(
    "PREVIOUS_HIGHLIGHT_M3U_URL",
    "https://raw.githubusercontent.com/BuiCong1403/BuiCong1403/refs/heads/main/highlight.m3u",
)
DASFOOTBALL_M3U_URL = os.environ.get(
    "DASFOOTBALL_M3U_URL",
    "https://raw.githubusercontent.com/BuiCong1403/BuiCong1403/refs/heads/main/dasfootball.m3u",
)
MYSPORT_HIGHLIGHTS_URL = os.environ.get(
    "MYSPORT_HIGHLIGHTS_URL",
    "https://raw.githubusercontent.com/kyp126/TEST-2/refs/heads/master/My%20Sport%20Highlights",
)
MYSPORT_HIGHLIGHTS_DAYS_BACK = int(os.environ.get("MYSPORT_HIGHLIGHTS_DAYS_BACK", "10") or "10")
MYSPORT_HIGHLIGHTS_LIMIT = int(os.environ.get("MYSPORT_HIGHLIGHTS_LIMIT", "240") or "240")
WRITE_HIGHLIGHT_M3U = os.environ.get("WRITE_HIGHLIGHT_M3U", "1").strip().lower() not in {"0", "false", "no"}
INCLUDE_HIGHLIGHT_IN_MAIN = os.environ.get("INCLUDE_HIGHLIGHT_IN_MAIN", "1").strip().lower() not in {"0", "false", "no"}
BONGDAPLUS_BASE_URL = os.environ.get("BONGDAPLUS_BASE_URL", "https://bongdaplus.vn/")
BONGDAPLUS_HIGHLIGHT_DAYS_BACK = int(os.environ.get("BONGDAPLUS_HIGHLIGHT_DAYS_BACK", "2") or "2")
BONGDAPLUS_HIGHLIGHT_LIMIT = int(os.environ.get("BONGDAPLUS_HIGHLIGHT_LIMIT", "120") or "120")
DEKIKI_M3U_URL = os.environ.get(
    "DEKIKI_M3U_URL",
    "https://raw.githubusercontent.com/Bacbenny/dekiki/refs/heads/main/dekki.m3u",
)
TV365_ERROR_M3U_URL = os.environ.get(
    "TV365_ERROR_M3U_URL",
    "https://raw.githubusercontent.com/TV365-VN/TV365-DATA/refs/heads/main/error.m3u",
)
TINHLAGI_SPORT_M3U_URL = os.environ.get("TINHLAGI_SPORT_M3U_URL", "https://tinhlagi.pro/s.m3u")
TINHLAGI_APP_ACCESS_API = os.environ.get(
    "TINHLAGI_APP_ACCESS_API",
    "https://tinhlagi.pro/getlink/access-api.php",
)
TINHLAGI_APP_SOURCES_API = os.environ.get(
    "TINHLAGI_APP_SOURCES_API",
    "https://tinhlagi.pro/getlink/sources.php",
)
TINHLAGI_APP_ACTIVATION_CODE = os.environ.get("TINHLAGI_APP_ACTIVATION_CODE", "tinhlagipro")
TINHLAGI_APP_PACKAGE = os.environ.get("TINHLAGI_APP_PACKAGE", "app.tinhlagi.pro")
TINHLAGI_APP_ANDROID_ID = os.environ.get("TINHLAGI_APP_ANDROID_ID", "github-actions")
TINHLAGI_APP_VERSION_CODE = int(os.environ.get("TINHLAGI_APP_VERSION_CODE", "523") or "523")
TINHLAGI_APP_UA = os.environ.get("TINHLAGI_APP_UA", "Dalvik/2.1.0")
TINHLAGI_APP_ENABLE = os.environ.get("TINHLAGI_APP_ENABLE", "0").strip().lower() not in {"0", "false", "no"}
TINHLAGI_APP_HIGHLIGHT_LIMIT = int(os.environ.get("TINHLAGI_APP_HIGHLIGHT_LIMIT", "30") or "30")
THETHAOCOBAN_M3U_URL = os.environ.get("THETHAOCOBAN_M3U_URL", "https://thcoban.github.io/ththethao/ttthethao.m3u")
VANLINH_LIST_URL = os.environ.get("VANLINH_LIST_URL", "https://vanlinh.io.vn/list/")
VANLINH_CHANNELS_JSON_URL = os.environ.get(
    "VANLINH_CHANNELS_JSON_URL",
    "https://raw.githubusercontent.com/linhpy89/linh/refs/heads/linh/channels.json",
)
VANLINH_ALL_JSON_URL = os.environ.get(
    "VANLINH_ALL_JSON_URL",
    "https://raw.githubusercontent.com/huybuonvp/xembongda/refs/heads/main/tonghop.json",
)
VANLINH_SPORT_M3U_URL = os.environ.get(
    "VANLINH_SPORT_M3U_URL",
    "https://raw.githubusercontent.com/linhpy89/linh/refs/heads/linh/tv.m3u",
)
FBL_LIVE_1_URL = os.environ.get(
    "FBL_LIVE_1_URL",
    "https://raw.githubusercontent.com/kyp126/TEST-2/refs/heads/master/FBL%20LIVE%201",
)
WRITE_RAW_REFERENCE_M3U = os.environ.get("WRITE_RAW_REFERENCE_M3U", "0").strip().lower() in {"1", "true", "yes", "on"}
THETHAOCOBAN_SOURCE_FALLBACK = (
    os.environ.get("THETHAOCOBAN_SOURCE_FALLBACK", "1").strip().lower() not in {"0", "false", "no"}
)
XOILACZ_TTCB_MIN_LINKS = int(os.environ.get("XOILACZ_TTCB_MIN_LINKS", "20") or "20")
XOILACZ_PRIMARY_MIN_LINKS = int(os.environ.get("XOILACZ_PRIMARY_MIN_LINKS", "40") or "40")
XOILACZ_MATCH_WORKERS = int(os.environ.get("XOILACZ_MATCH_WORKERS", "2") or "2")
XOILACZ_STREAM_WORKERS = int(os.environ.get("XOILACZ_STREAM_WORKERS", "3") or "3")
VSC9_TTCB_MIN_TODAY_LINKS = int(os.environ.get("VSC9_TTCB_MIN_TODAY_LINKS", "20") or "20")
PHAOHOA_TTCB_MIN_LINKS = int(os.environ.get("PHAOHOA_TTCB_MIN_LINKS", "20") or "20")
KHANDAIA_TTCB_MIN_LINKS = int(os.environ.get("KHANDAIA_TTCB_MIN_LINKS", "20") or "20")
SLOW_SOURCE_GRACE_MINUTES = int(os.environ.get("SLOW_SOURCE_GRACE_MINUTES", "480") or "480")
REQUIRED_SLOW_SOURCES = {
    item.strip()
    for item in os.environ.get("REQUIRED_SLOW_SOURCES", "KhanDaiA,PhaoHoaTV,PhaLangTV,XoiLacZ").split(",")
    if item.strip()
}
TTCB_SUPPLEMENT_MIN_LINKS = int(os.environ.get("TTCB_SUPPLEMENT_MIN_LINKS", "8") or "8")
CLOUDOK_M3U_URL = os.environ.get(
    "CLOUDOK_M3U_URL",
    "https://raspy-waterfall-a003.ngoibut-cachmang.workers.dev/",
)
CLOUDOK_AUTH_TOKEN = os.environ.get("CLOUDOK_AUTH_TOKEN", "dc5521f1fe411d6f2e83c2bf047d6294")
SPORTFLOW_SOURCE_URL = os.environ.get(
    "SPORTFLOW_SOURCE_URL",
    "https://tvlive.sportflowlivez.com/tvlive_vn_fb2.txt",
)
SPORTFLOW_LIMIT = int(os.environ.get("SPORTFLOW_LIMIT", "240") or "240")
SPORTFLOW_WORKERS = int(os.environ.get("SPORTFLOW_WORKERS", "14") or "14")
SPORTFLOW_TOTAL_TIMEOUT = int(os.environ.get("SPORTFLOW_TOTAL_TIMEOUT", "45") or "45")
SPORTFLOW_GROUP = os.environ.get("SPORTFLOW_GROUP", "FLV")
SPORT_INTERNATIONAL_GROUP = "TH\u1ec2 THAO QU\u1ed0C T\u1ebe"
FLV_OTT_GROUP = "FLV"
FLV_OTT_USER_AGENT = (
    "Mozilla/5.0 (Linux; Android 10; Mobile) "
    "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Mobile Safari/537.36"
)
MULTI_EVENT_STREAM_SOURCES = {
    "KhoGa",
    "VSC9",
    "AzabuLive",
    "BiaomTV",
    "GaVang",
    "GioVang",
    "S8TV",
    "SocoliveTV",
    "PhaoHoaTV",
    "KhanDaiA",
    "XoiLacZ",
    "SutBongTV",
    "PhaLangTV",
    "SportflowLiveZ",
    "BTFY",
    "MebongTV",
    "BongDaPlusHighlight",
    "24hHighlight",
    "90PhutHighlight",
    "DasFootballHighlight",
    "MySportHighlights",
    "SuperSportHighlight",
    "FootballOrginHighlight",
    "TinhlagiAppHighlight",
}
# Default is raw collection for GitHub Actions: keep every non-empty .m3u8 link.
# Set VERIFY_STREAMS=1 only when you want to test whether streams respond now.
VERIFY_STREAMS = os.environ.get("VERIFY_STREAMS", "0").strip().lower() in {"1", "true", "yes"}
MAX_VERIFY_WORKERS = int(os.environ.get("MAX_VERIFY_WORKERS", "20"))
FILTER_PAST_EVENTS = os.environ.get("FILTER_PAST_EVENTS", "1").strip().lower() not in {"0", "false", "no"}
PAST_EVENT_GRACE_MINUTES = int(os.environ.get("PAST_EVENT_GRACE_MINUTES", "480") or "480")
RUN_MODE = os.environ.get("RUN_MODE", "all").strip().lower()
INCLUDE_MYSPORT_HIGHLIGHTS = os.environ.get("INCLUDE_MYSPORT_HIGHLIGHTS", "0") == "1"
INCLUDE_TINHLAGI_HIGHLIGHTS = os.environ.get("INCLUDE_TINHLAGI_HIGHLIGHTS", "0") == "1"
PHAOHOA_SEED_STREAMS = [
    item.strip()
    for item in os.environ.get(
        "PHAOHOA_SEED_STREAMS",
        "",
    ).split("||")
    if item.strip()
]
BLOCKED_STREAM_SUBSTRINGS = [
    item.strip()
    for item in os.environ.get(
        "BLOCKED_STREAM_SUBSTRINGS",
        "luong.phaohoa.live/live/phaohoa5/index.m3u8?expire=1815505159&sign=67cc5bcdcabb081229f5406e5b07483d",
    ).split("||")
    if item.strip()
]


def log(message):
    print(message, flush=True)


def now_ict():
    return datetime.now(TZ_VN).strftime("%Y-%m-%d %H:%M ICT")


def request_get(url, headers=None, params=None, timeout=20):
    merged_headers = {
        "User-Agent": UA,
        "Accept-Language": "vi-VN,vi;q=0.9,en;q=0.8",
    }
    if headers:
        merged_headers.update(headers)
    if requests is not None:
        return requests.get(url, headers=merged_headers, params=params, timeout=timeout)
    return urllib_request("GET", url, headers=merged_headers, params=params, timeout=timeout)


def request_get_no_cache(url, headers=None, params=None, timeout=20):
    params = dict(params or {})
    params.setdefault("t", int(time.time() * 1000))
    return request_get(url, headers=headers, params=params, timeout=timeout)


class UrllibResponse:
    def __init__(self, status_code, data, url):
        self.status_code = status_code
        self.content = data
        self.text = data.decode("utf-8", errors="replace")
        self.url = url

    def json(self):
        return json.loads(self.text)


def urllib_request(method, url, headers=None, params=None, timeout=20):
    if params:
        separator = "&" if "?" in url else "?"
        url = url + separator + urlencode(params)
    request = Request(url, headers=headers or {}, method=method)
    with urlopen(request, timeout=timeout) as response:
        return UrllibResponse(response.getcode(), response.read(), response.geturl())


def fetch_json(url, headers=None, timeout=20):
    try:
        r = request_get(url, headers=headers, timeout=timeout)
        if r.status_code != 200:
            log(f"[HTTP] {r.status_code} {url}")
            return {}
        return r.json()
    except Exception as exc:
        log(f"[HTTP] JSON error {url}: {exc}")
        return {}


def fetch_json_no_cache(url, headers=None, timeout=20):
    separator = "&" if "?" in url else "?"
    return fetch_json(f"{url}{separator}t={int(time.time() * 1000)}", headers=headers, timeout=timeout)


API_DISCOVERY_CACHE = {}


def discover_frontend_url(frontend_url, timeout=8):
    frontend_url = clean_text(frontend_url).rstrip("/")
    if not frontend_url:
        return ""
    try:
        response = request_get(
            frontend_url,
            headers={"Accept": "text/html,application/xhtml+xml,*/*;q=0.9"},
            timeout=timeout,
        )
        if response.status_code == 200:
            return clean_text(getattr(response, "url", "") or frontend_url).rstrip("/")
    except Exception as exc:
        log(f"[DISCOVER] Frontend error {frontend_url}: {exc}")
    return ""


def iter_script_urls(html_text, base_url, limit=10):
    seen = set()
    for match in re.finditer(r"""<script[^>]+src=["']([^"']+\.js[^"']*)["']""", html_text or "", re.I):
        script_url = urljoin(base_url.rstrip("/") + "/", html.unescape(match.group(1)))
        if script_url in seen:
            continue
        seen.add(script_url)
        yield script_url
        if len(seen) >= limit:
            break


def discover_api_url(source, frontend_url, fallback_url, patterns, transform=None):
    cache_key = (source, frontend_url, fallback_url)
    if cache_key in API_DISCOVERY_CACHE:
        return API_DISCOVERY_CACHE[cache_key]

    final_frontend = discover_frontend_url(frontend_url)
    if not final_frontend:
        API_DISCOVERY_CACHE[cache_key] = fallback_url
        return fallback_url
    headers = {
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.9",
        "Referer": final_frontend.rstrip("/") + "/",
    }
    texts = []
    try:
        response = request_get(final_frontend or frontend_url, headers=headers, timeout=10)
        if response.status_code == 200:
            texts.append(response.text)
            for script_url in iter_script_urls(response.text, final_frontend or frontend_url):
                try:
                    js_response = request_get(script_url, headers=headers, timeout=12)
                    if js_response.status_code == 200:
                        texts.append(js_response.text)
                except Exception:
                    continue
    except Exception as exc:
        log(f"[{source}] API discovery skipped: {exc}")

    for text in texts:
        for pattern in patterns:
            for match in re.findall(pattern, text):
                candidate = match[0] if isinstance(match, tuple) else match
                candidate = html.unescape(clean_text(candidate).rstrip(".,;)'\"`"))
                if transform:
                    candidate = transform(candidate)
                if candidate:
                    log(f"[{source}] Discovered API: {candidate}")
                    API_DISCOVERY_CACHE[cache_key] = candidate
                    return candidate

    API_DISCOVERY_CACHE[cache_key] = fallback_url
    return fallback_url


def external_api_base_from_hit(hit):
    match = re.match(r"(https://sv\.[a-z0-9.-]+/api/v1/external)", hit)
    return match.group(1) if match else ""


def cola_api_from_hit(hit):
    match = re.match(r"(https://[a-z0-9.-]+)/api/", hit)
    return match.group(1).rstrip("/") + "/api/matches" if match else ""


def phaohoa_frontend_candidates():
    candidates = [
        XOICHE_BASE_URL,
        PHAOHOA_API_BASE,
        PHAOHOA_FRONTEND_URL,
        KHANDAIA_INTERNAL_API_BASE,
        KHANDAIA_FRONTEND_URL,
        "https://xoiche.live",
        "https://xoiche2.live",
        "https://xoiche.tv",
        "https://khandai3.link",
        "https://phaohoa1.live",
        "https://phaohoa2.live",
        "https://phaohoa3.live",
        "https://phaohoa4.live",
        "https://phaohoa.live",
    ]
    seen = set()
    for candidate in candidates:
        candidate = clean_text(candidate).rstrip("/")
        if candidate and candidate not in seen:
            seen.add(candidate)
            yield candidate


def probe_phaohoa_api_base(base_url, referer_url=""):
    base_url = clean_text(base_url).rstrip("/")
    if not base_url:
        return False
    headers = {
        "Accept": "application/json, text/plain, */*",
        "Origin": base_url,
        "Referer": (referer_url or base_url).rstrip("/") + "/lich-truc-tiep",
    }
    response = fetch_json(
        base_url + "/api/matches/?status=live&page_size=1&ordering=smart",
        headers=headers,
        timeout=8,
    )
    if isinstance(response, dict) and ("results" in response or "count" in response):
        return True
    return isinstance(response, list)


def discover_phaohoa_api_base():
    cache_key = ("PhaoHoaTV", PHAOHOA_FRONTEND_URL, PHAOHOA_API_BASE)
    if cache_key in API_DISCOVERY_CACHE:
        return API_DISCOVERY_CACHE[cache_key]

    for frontend in phaohoa_frontend_candidates():
        final_frontend = discover_frontend_url(frontend) or frontend
        texts = []
        try:
            response = request_get(
                final_frontend.rstrip("/") + "/lich-truc-tiep",
                headers={"Accept": "text/html,application/xhtml+xml,*/*;q=0.9"},
                timeout=10,
            )
            if response.status_code == 200:
                texts.append(response.text)
                for script_url in iter_script_urls(response.text, final_frontend, limit=8):
                    try:
                        js_response = request_get(script_url, headers={"Referer": final_frontend + "/"}, timeout=12)
                        if js_response.status_code == 200:
                            texts.append(js_response.text)
                    except Exception:
                        continue
        except Exception:
            texts = []

        for text in texts:
            hits = []
            hits.extend(re.findall(r'apiBase["\']?\s*:\s*["\'](https?://[^"\']+|/api)["\']', text))
            hits.extend(re.findall(r'VITE_(?:SERVER_)?API_BASE(?:_URL)?["\']?\s*:\s*["\'](https?://[^"\']+)["\']', text))
            hits.extend(re.findall(r'https://phaohoa\d*\.live', text))
            for hit in hits:
                candidate = final_frontend if hit == "/api" else clean_text(hit).rstrip("/")
                if probe_phaohoa_api_base(candidate, final_frontend):
                    log(f"[PhaoHoaTV] Discovered API base: {candidate}")
                    API_DISCOVERY_CACHE[cache_key] = candidate
                    return candidate

    for candidate in phaohoa_frontend_candidates():
        if probe_phaohoa_api_base(candidate):
            log(f"[PhaoHoaTV] Discovered API base: {candidate}")
            API_DISCOVERY_CACHE[cache_key] = candidate
            return candidate

    API_DISCOVERY_CACHE[cache_key] = PHAOHOA_API_BASE
    return PHAOHOA_API_BASE


def discover_external_api_base(source, frontend_url, fallback_base):
    return discover_api_url(
        source,
        frontend_url,
        fallback_base.rstrip("/"),
        (r"https://sv\.[a-z0-9.-]+/api/v1/external",),
        external_api_base_from_hit,
    )


def discover_internal_matches_api(source, frontend_url, fallback_url):
    return discover_api_url(
        source,
        frontend_url,
        fallback_url,
        (r"https?://[a-z0-9.-]+/internal/api/matches",),
    )


def discover_cola_api():
    return discover_api_url(
        "CoLaTV",
        COLATV_FRONTEND_URL,
        COLATV_API_URL,
        (r"https://[a-z0-9.-]+/api/match[^\"'`\s<)]*",),
        cola_api_from_hit,
    )


def clean_text(value):
    value = html.unescape(str(value or ""))
    value = re.sub(r"\s+", " ", value)
    return value.strip()


def remove_icons(value):
    text = str(value or "")
    cleaned = []
    for char in text:
        code = ord(char)
        category = unicodedata.category(char)
        if code in (0x200D, 0xFE0F):
            continue
        if category == "So" and code >= 0x2600:
            continue
        if 0x1F000 <= code <= 0x1FAFF:
            continue
        cleaned.append(char)
    return re.sub(r"\s+", " ", "".join(cleaned)).strip()


def sanitize_extinf_line(line):
    line = remove_icons(line)
    line = re.sub(
        r'group-title="([^"]*)"',
        lambda match: f'group-title="{clean_text(match.group(1))}"',
        line,
    )
    line = re.sub(r"\s+\|", " |", line)
    line = re.sub(r"\|\s+", "| ", line)
    line = re.sub(r"\s+,", ",", line)
    return line


def set_extinf_group_title(line, group_title):
    line = str(line or "")
    replacement = f'group-title="{group_title}"'
    if re.search(r'group-title="[^"]*"', line):
        return re.sub(r'group-title="[^"]*"', replacement, line, count=1)
    if "," in line:
        left, right = line.split(",", 1)
        return f"{left} {replacement},{right}"
    return f"{line} {replacement}"


def parse_iso_to_ict(value, fmt="%H:%M | %d.%m"):
    if not value:
        return ""
    try:
        dt = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        return dt.astimezone(TZ_VN).strftime(fmt)
    except Exception:
        return str(value)


def parse_iso_to_ict_datetime(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(TZ_VN)
    except Exception:
        return None


def parse_iso_to_ict_date(value):
    if not value:
        return None
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(TZ_VN).date()
    except Exception:
        return None


def parse_epoch_to_ict_date(value):
    try:
        timestamp = int(value)
        if timestamp > 10_000_000_000:
            timestamp = timestamp / 1000
        return datetime.fromtimestamp(timestamp, TZ_VN).date()
    except Exception:
        return None


def parse_epoch_to_ict_datetime(value):
    try:
        timestamp = int(value)
        if timestamp > 10_000_000_000:
            timestamp = timestamp / 1000
        return datetime.fromtimestamp(timestamp, TZ_VN)
    except Exception:
        return None


def parse_utc_text_to_ict_datetime(value):
    text = clean_text(value)
    if not text:
        return None
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            return datetime.strptime(text, fmt).replace(tzinfo=timezone.utc).astimezone(TZ_VN)
        except Exception:
            pass
    return parse_iso_to_ict_datetime(text)


def date_from_text(value):
    text = clean_text(value)
    if not text:
        return None
    today = datetime.now(TZ_VN).date()

    def build_date(day, month, year=None):
        has_year = bool(year)
        year = int(year) if has_year else today.year
        try:
            candidate = datetime(year, int(month), int(day), tzinfo=TZ_VN).date()
        except Exception:
            return None
        if not has_year and (today - candidate).days > 180:
            try:
                candidate = datetime(today.year + 1, int(month), int(day), tzinfo=TZ_VN).date()
            except Exception:
                pass
        return candidate

    match = re.search(r"\b(20\d{2})[-/.](\d{1,2})[-/.](\d{1,2})\b", text)
    if match:
        try:
            return datetime(int(match.group(1)), int(match.group(2)), int(match.group(3)), tzinfo=TZ_VN).date()
        except Exception:
            return None
    for match in re.finditer(
        r"(?:^|[^\d])\d{1,2}:\d{2}\s*[- ]\s*(\d{1,2})[/-](\d{1,2})(?:[/-](20\d{2}))?(?!\d)",
        text,
    ):
        candidate = build_date(match.group(1), match.group(2), match.group(3))
        if candidate:
            return candidate
    for match in re.finditer(r"(?<!\d)(\d{1,2})[/-](\d{1,2})(?:[/-](20\d{2}))?(?!\d)", text):
        candidate = build_date(match.group(1), match.group(2), match.group(3))
        if candidate:
            return candidate
    for match in re.finditer(r"(?<!\d)(\d{1,2})[.](\d{1,2})(?!\d)", text):
        candidate = build_date(match.group(1), match.group(2))
        if candidate:
            return candidate
    return None


def datetime_from_text(value):
    text = clean_text(value)
    if not text:
        return None
    today = datetime.now(TZ_VN).date()
    patterns = [
        r"\b(20\d{2})[-/.](\d{1,2})[-/.](\d{1,2})\s+(\d{1,2}):(\d{2})\b",
        r"\b(\d{1,2}):(\d{2})\s*[- ]\s*(\d{1,2})[/-](\d{1,2})(?:[/-](20\d{2}))?\b",
        r"\b(\d{1,2}):(\d{2})\s+(\d{1,2})[/-](\d{1,2})(?:[/-](20\d{2}))?\b",
    ]
    match = re.search(patterns[0], text)
    if match:
        try:
            return datetime(
                int(match.group(1)),
                int(match.group(2)),
                int(match.group(3)),
                int(match.group(4)),
                int(match.group(5)),
                tzinfo=TZ_VN,
            )
        except Exception:
            return None
    for pattern in patterns[1:]:
        match = re.search(pattern, text)
        if not match:
            continue
        hour, minute, day, month, year = match.groups()
        year = int(year) if year else today.year
        try:
            candidate = datetime(year, int(month), int(day), int(hour), int(minute), tzinfo=TZ_VN)
        except Exception:
            continue
        if not match.group(5) and (today - candidate.date()).days > 180:
            try:
                candidate = candidate.replace(year=today.year + 1)
            except Exception:
                pass
        return candidate
    # Schedules also use "Match luc 18:30 ngay 25/10/2026" or date-first labels.
    day = date_from_text(text)
    return combine_date_and_time(day, text) if day else None


def combine_date_and_time(event_date, time_text):
    if not event_date:
        return None
    if hasattr(event_date, "date"):
        event_date = event_date.date()
    match = re.search(r"\b(\d{1,2}):(\d{2})\b", clean_text(time_text))
    if not match:
        return None
    try:
        return datetime(
            event_date.year,
            event_date.month,
            event_date.day,
            int(match.group(1)),
            int(match.group(2)),
            tzinfo=TZ_VN,
        )
    except Exception:
        return None


def channel_event_datetime(channel):
    explicit = channel.get("event_datetime")
    if explicit:
        if hasattr(explicit, "astimezone"):
            return explicit.astimezone(TZ_VN)
        parsed = parse_vn_datetime_text(explicit) or datetime_from_text(explicit)
        if parsed:
            return parsed
    text = " ".join(
        clean_text(part)
        for part in (
            channel.get("name"),
            channel.get("group"),
            channel.get("raw_extinf"),
            " ".join(channel.get("raw_options") or []),
        )
        if part
    )
    return parse_vn_datetime_text(text) or datetime_from_text(text)


def channel_event_date(channel):
    explicit = channel.get("event_date")
    if explicit:
        if hasattr(explicit, "date"):
            return explicit.date()
        parsed = parse_iso_to_ict_date(explicit) or date_from_text(explicit)
        if parsed:
            return parsed
    text = " ".join(
        clean_text(part)
        for part in (
            channel.get("name"),
            channel.get("group"),
            channel.get("raw_extinf"),
            " ".join(channel.get("raw_options") or []),
        )
        if part
    )
    return date_from_text(text)


def filter_current_and_future_events(channels, grace_minutes=None):
    if not FILTER_PAST_EVENTS:
        return channels
    now = datetime.now(TZ_VN)
    today = now.date()
    grace_minutes = PAST_EVENT_GRACE_MINUTES if grace_minutes is None else grace_minutes
    cutoff = now - timedelta(minutes=max(0, int(grace_minutes)))
    kept = []
    removed_by_date = 0
    removed_by_time = 0
    for channel in channels:
        if channel.get("skip_event_filter"):
            kept.append(channel)
            continue
        event_dt = channel_event_datetime(channel)
        if event_dt and event_dt < cutoff:
            removed_by_time += 1
            continue
        event_date = channel_event_date(channel)
        if event_date and event_date < today:
            removed_by_date += 1
            continue
        kept.append(channel)
    if removed_by_date or removed_by_time:
        log(f"[FILTER] Removed past events: date={removed_by_date}, time={removed_by_time}")
    return kept


def channel_key(channel):
    return (
        channel.get("stream_url", "").strip(),
        channel.get("name", "").strip(),
        channel.get("source", "").strip(),
    )


def stream_dedupe_key(channel):
    url = clean_text(channel.get("stream_url"))
    if channel.get("source") == "AntLive":
        return ("AntLive", url, clean_text(channel.get("name")), str(channel_event_datetime(channel) or ""))
    if channel.get("source") == "VSC9":
        return ("VSC9", tokenless_stream_key(url), clean_text(channel.get("name")), str(channel_event_datetime(channel) or ""))
    if channel.get("source") == "XoiLacZ":
        name = re.sub(r"\s*\|\s*Link\s+\d+\s*\[[^\]]+\]\s*$", "", clean_text(channel.get("name")), flags=re.I)
        return ("XoiLacZ", tokenless_stream_key(url), name)
    if is_highlight_source(channel.get("source")) and "videas.fr" in url.lower():
        return ("VideasHighlight", videas_highlight_family_key(url))
    if channel.get("source") == "24hHighlight":
        return ("24hHighlight", h24_variant_family_key(url))
    if channel.get("source") == "SuperSportHighlight":
        return ("SuperSportHighlight", url)
    if channel.get("source") == "FootballOrginHighlight":
        return ("FootballOrginHighlight", clean_text(channel.get("dailymotion_id")) or url)
    if channel.get("source") == "TinhlagiAppHighlight":
        parsed = urlparse(url)
        video_id = parse_qs(parsed.query).get("v", [""])[0]
        return ("TinhlagiAppHighlight", video_id or url)
    if channel.get("source") in {"90PhutHighlight", "DasFootballHighlight"}:
        return ("VideasHighlight", videas_highlight_family_key(url))
    if channel.get("source") == "SportflowLiveZ":
        return (
            "SportflowLiveZ",
            clean_text(channel.get("match_id")),
            tokenless_stream_key(url),
        )
    if channel.get("source") in MULTI_EVENT_STREAM_SOURCES:
        return (
            url,
            clean_text(channel.get("source")),
            clean_text(channel.get("name")),
            str(channel_event_datetime(channel) or ""),
        )
    return (url,)


def source_stream_seen_key(source, stream_url, *parts):
    stream_value = tokenless_stream_key(stream_url) if source in {"SportflowLiveZ", "XoiLacZ"} else clean_text(stream_url)
    key = [stream_value]
    if source in MULTI_EVENT_STREAM_SOURCES:
        normalized_parts = []
        for part in parts:
            value = clean_text(part)
            if source == "XoiLacZ":
                value = re.sub(r"\s*\|\s*Link\s+\d+\s*\[[^\]]+\]\s*$", "", value, flags=re.I)
            if value:
                normalized_parts.append(value)
        key.extend(normalized_parts)
    return tuple(key)


def is_hls_url(url):
    lower = clean_text(url).lower().split("?", 1)[0]
    return ".m3u8" in lower or lower.endswith("/m3u8")


def is_flv_url(url):
    lower = clean_text(url).lower().split("?", 1)[0]
    return lower.endswith(".flv")


def tokenless_stream_key(url):
    parsed = urlparse(clean_text(url))
    return parsed._replace(query="", fragment="").geturl().lower()


def videas_highlight_family_key(url):
    parsed = urlparse(clean_text(url))
    path = parsed.path.strip("/").lower()
    match = re.search(r"/hlsv1/(?:[0-9a-f]{2}/[0-9a-f]{2}/)?([0-9a-f-]{20,})/", "/" + path + "/", re.I)
    if match:
        return match.group(1)
    return parsed._replace(query="", fragment="").geturl().lower()


def is_valid_xoilacz_stream_url(url):
    url = clean_text(url)
    if not url or not url.startswith(("http://", "https://")):
        return False
    lower = url.lower().split("?", 1)[0]
    if lower.endswith(".mpd") or ".mpd/" in lower:
        return False
    return is_hls_url(url) or is_flv_url(url)


def xoilacz_stream_referer(stream_url):
    stream_url_key = clean_text(stream_url).lower()
    if (
        "originpullstream.com" in stream_url_key
        or "m3u8delivery.com" in stream_url_key
        or "quickscoreboardz.com" in stream_url_key
        or "cachefluxlive.com" in stream_url_key
        or "playlistedgecdn.com" in stream_url_key
    ):
        return XOILACZ_FALLBACK_REFERERS[0] if XOILACZ_FALLBACK_REFERERS else XOILACZ_REFERER
    return XOILACZ_REFERER


def is_valid_stream_url(url):
    url = clean_text(url)
    return bool(url and is_hls_url(url) and not url.startswith(("udp://", "rtp://")))


def is_valid_highlight_url(url):
    url = clean_text(url)
    if not url or not url.startswith(("http://", "https://")):
        return False
    lower = url.lower().split("?", 1)[0]
    full_lower = url.lower()
    query = urlparse(url).query.lower()
    return (
        is_hls_url(url)
        or "ext=.m3u8" in query
        or lower.endswith((".mp4", ".webm"))
        or full_lower.endswith((".mp4", ".webm"))
    ) and ".mpd" not in lower


def is_rumble_hls_tar_url(url):
    parsed = urlparse(clean_text(url))
    if not parsed.netloc.lower().endswith("rumble.cloud"):
        return False
    if not parsed.path.lower().endswith(".tar"):
        return False
    params = parse_qs(parsed.query)
    return any("m3u8" in clean_text(item).lower() for item in params.get("r_file", []))


def best_highlight_url(urls):
    candidates = [clean_text(url) for url in urls if is_valid_highlight_url(url)]
    if not candidates:
        return ""

    def score(url):
        lower = url.lower().split("?", 1)[0]
        quality_score = 0
        for quality, value in (("2160", 90), ("1080", 80), ("720", 70), ("576", 60), ("480", 50), ("360", 40)):
            if quality in lower:
                quality_score = value
                break
        if lower.endswith("playlist.m3u8") or lower.endswith("master.m3u8") or lower.endswith("index.m3u8"):
            quality_score = max(quality_score, 65)
        if lower.endswith(".mp4"):
            quality_score = max(quality_score, 55)
        if lower.endswith(".webm"):
            quality_score = max(quality_score, 45)
        return (quality_score, -len(url))

    return max(dict.fromkeys(candidates), key=score)


def is_hls_init_segment_url(url):
    path = unquote(urlparse(clean_text(url)).path).lower()
    name = path.rsplit("/", 1)[-1]
    return bool(re.match(r"init(?:[_-]\d{3,4}p?)?\.mp4$", name))


def best_dasfootball_highlight_url(urls):
    candidates = [
        clean_text(url)
        for url in urls
        if is_valid_highlight_url(url) and not is_hls_init_segment_url(url)
    ]
    mp4_candidates = [url for url in candidates if url.lower().split("?", 1)[0].endswith(".mp4")]
    hls_candidates = [url for url in candidates if is_hls_url(url)]
    return best_highlight_url(mp4_candidates or hls_candidates or candidates)


def streamable_video_id(url):
    parsed = urlparse(clean_text(url))
    if "streamable.com" not in parsed.netloc.lower():
        return ""
    path_parts = [part for part in parsed.path.strip("/").split("/") if part]
    if not path_parts:
        return ""
    if path_parts[0] in {"e", "o"} and len(path_parts) > 1:
        return clean_text(path_parts[1])
    return clean_text(path_parts[0])


def resolve_streamable_video_url(url):
    video_id = streamable_video_id(url)
    if not video_id:
        return ""
    api_url = f"https://api.streamable.com/videos/{quote(video_id)}"
    try:
        data = fetch_json(
            api_url,
            headers={
                "Accept": "application/json, */*",
                "Referer": DASFOOTBALL_BASE_URL.rstrip("/") + "/",
                "User-Agent": UA,
            },
            timeout=20,
        )
    except Exception:
        data = {}
    files = data.get("files") if isinstance(data, dict) else {}
    candidates = []
    if isinstance(files, dict):
        for key in ("mp4", "mp4-mobile", "webm"):
            info = files.get(key)
            if isinstance(info, dict):
                candidates.append(clean_text(info.get("url")))
        for info in files.values():
            if isinstance(info, dict):
                candidates.append(clean_text(info.get("url")))
    candidates = [
        html.unescape(url).replace("\\u0026", "&").replace("\\/", "/")
        for url in candidates
        if is_valid_highlight_url(url)
    ]
    return best_dasfootball_highlight_url(candidates)


def resolve_dasfootball_video_urls(raw_urls):
    resolved = []
    seen = set()
    for raw_url in raw_urls:
        url = html.unescape(clean_text(raw_url)).replace("\\u0026", "&").replace("\\/", "/")
        if not url:
            continue
        if is_valid_highlight_url(url) and not is_hls_init_segment_url(url):
            candidates = [url]
        elif streamable_video_id(url):
            candidates = [resolve_streamable_video_url(url)]
        else:
            candidates = []
        for candidate in candidates:
            candidate = clean_text(candidate)
            if candidate and candidate not in seen:
                seen.add(candidate)
                resolved.append(candidate)
    return resolved


def best_24h_highlight_url(urls):
    candidates = [clean_text(url) for url in urls if is_valid_highlight_url(url) and is_hls_url(url)]
    special_urls = [url for url in candidates if "cp_special_" in url.lower()]
    return best_highlight_url(special_urls or candidates)


def h24_highlight_score(url):
    url = clean_text(url)
    if not url:
        return -1
    lower = url.lower().split("?", 1)[0]
    score = 0
    if "cp_special_" in lower:
        score += 100
    if lower.endswith(".m3u8"):
        score += 40
    elif lower.endswith(".mp4"):
        score += 20
    for quality, value in (("2160", 90), ("1080", 80), ("720", 70), ("576", 60), ("480", 50), ("360", 40)):
        if quality in lower:
            score += value
            break
    if lower.endswith(("playlist.m3u8", "master.m3u8", "index.m3u8")):
        score += 35
    return score


def h24_stream_quality_label(url):
    lower = clean_text(url).lower()
    match = re.search(r"(2160|1080|720|576|480|360)p?", lower)
    if match:
        return match.group(1) + "p"
    if lower.endswith(("playlist.m3u8", "master.m3u8", "index.m3u8")):
        return "auto"
    return ""


def h24_stream_part_label(url):
    filename = unquote(urlparse(clean_text(url)).path).rsplit("/", 1)[-1].lower()
    match = re.search(r"(?:^|[-_])(?:h|hiep|hiệp|part|phan|phần)[-_]?([12])(?:[-_.]|$)", filename)
    if match:
        return f"Hiệp {match.group(1)}"
    # 24h also uses compact names such as marseille_psg1.m3u8 and
    # marseille_psg2_720p.m3u8 for the two halves.
    match = re.search(r"(?<=[a-z])([12])(?:_(?:2160|1080|720|576|480|360)p?)?\.m3u8$", filename)
    if match:
        return f"Hiệp {match.group(1)}"
    return ""


def h24_stream_part_number(url):
    label = h24_stream_part_label(url)
    match = re.search(r"([12])", label)
    return match.group(1) if match else ""


def h24_variant_family_key(url):
    parsed = urlparse(clean_text(url))
    path = unquote(parsed.path).lower()
    path = re.sub(r"_(?:2160|1080|720|576|480|360)p?(?=\.m3u8$)", "", path)
    return parsed._replace(path=path, query="", fragment="").geturl()


def h24_counterpart_urls(url):
    """Return likely 24h companion halves for URLs such as team_a1_720p.m3u8."""
    url = clean_text(url)
    if not url or not is_hls_url(url):
        return []
    parsed = urlparse(url)
    path = unquote(parsed.path)
    dirname, _, filename = path.rpartition("/")
    patterns = (
        r"(?P<prefix>.*?)(?P<part>[12])(?P<quality>_(?:2160|1080|720|576|480|360)p?)?\.m3u8$",
        r"(?P<prefix>.*?(?:h|hiep|hi[eệ]p|part|phan|ph[aầ]n)[-_]?)(?P<part>[12])(?P<quality>_(?:2160|1080|720|576|480|360)p?)?\.m3u8$",
    )
    candidates = []
    for pattern in patterns:
        match = re.match(pattern, filename, re.I)
        if not match:
            continue
        other = "2" if match.group("part") == "1" else "1"
        quality = match.groupdict().get("quality") or ""
        candidate_name = f"{match.group('prefix')}{other}{quality}.m3u8"
        candidate_path = f"{dirname}/{candidate_name}" if dirname else candidate_name
        candidate = parsed._replace(path=candidate_path).geturl()
        if candidate != url and candidate not in candidates:
            candidates.append(candidate)
    return candidates


def expand_h24_companion_streams(valid_streams, referer):
    expanded = list(valid_streams)
    seen = {clean_text(url) for url, _event_date in expanded}
    for stream_url, event_date in list(valid_streams):
        for candidate in h24_counterpart_urls(stream_url):
            if candidate in seen:
                continue
            if is_working_m3u8(candidate, referer=referer or H24_BASE_URL.rstrip("/") + "/", user_agent=UA):
                seen.add(candidate)
                expanded.append((candidate, h24_date_from_media_url(candidate) or event_date))
    return expanded


def h24_title_family_key(title):
    key = text_key(title)
    key = re.sub(r"\s*\[(?:\d{3,4}p|auto|link\s*\d+)\]\s*$", "", key).strip()
    key = re.sub(r"\s*\((?:bong da|bong da ngoai hang anh|ngoai hang anh|la liga|bundesliga|ligue 1|the thao|tennis|us open|giai chau a)\)\s*$", "", key).strip()
    key = re.sub(r"\b(?:video bong da|video ban thang|highlight|hightlight)\b", " ", key)
    key = re.sub(r"\s+", " ", key).strip()
    return compact_text_key(key)


def h24_title_quality_score(title):
    key = text_key(title)
    score = 0
    if re.search(r"\b(?:vs|v)\b", key) or " - " in clean_text(title):
        score += 80
    if any(token in key for token in ("ngoai hang anh", "la liga", "bundesliga", "ligue 1", "tennis", "us open")):
        score += 25
    if any(token in key for token in ("tin nong", "clip tin nong", "clip 1 phut", "can canh", "nong bang xep hang")):
        score -= 25
    return score


def h24_channel_score(channel):
    return h24_highlight_score(channel.get("stream_url")) + h24_title_quality_score(channel.get("name"))


def dedupe_h24_highlight_channels(channels):
    by_url = {}
    for channel in channels:
        url_key = (h24_variant_family_key(channel.get("stream_url")), h24_stream_part_number(channel.get("stream_url")))
        if not url_key[0]:
            continue
        current = by_url.get(url_key)
        if not current or h24_channel_score(channel) > h24_channel_score(current):
            by_url[url_key] = channel
    return list(by_url.values())


def best_h24_stream_variants(streams):
    by_family = {}
    for stream_url, event_date in streams:
        family_key = (h24_variant_family_key(stream_url), h24_stream_part_number(stream_url))
        if not family_key[0]:
            continue
        current = by_family.get(family_key)
        if not current or h24_highlight_score(stream_url) > h24_highlight_score(current[0]):
            by_family[family_key] = (stream_url, event_date)
    return list(by_family.values())


SPORT_SOURCES = {
    "VSC9",
    "HoiQuan1",
    "HoiQuan2",
    "HoiQuan3",
    "KhanDaiA",
    "ThienDinh",
    "XayCon",
    "VongCamTV",
    "TamQuocTV",
    "LuongSonTV",
    "QueChoaTV",
    "GioVang",
    "QueChoaRaw",
    "TieuLamTV",
    "HoaDaoTV",
    "QueChoa8",
    "S8TV",
    "TieuLamWC",
    "GaVang",
    "SaoKeTV",
}

SPORT_KEYWORDS = [
    ("Bida", ("bida", "billiard", "billiards", "pool", "cuesports", "phoenix open")),
    ("Bong Chuyen", ("bong chuyen", "volleyball", "v-league volleyball")),
    ("Bong Ro", ("bong ro", "basketball", "wnba", "nba", "fiba", "trail blazers", "mystics", "sparks")),
    ("Tennis", ("tennis", "atp", "wta")),
    ("Cau Long", ("cau long", "badminton", "bwf")),
    ("Futsal", ("futsal",)),
]


def text_key(value):
    value = clean_text(value).lower()
    value = unicodedata.normalize("NFD", value)
    value = "".join(ch for ch in value if unicodedata.category(ch) != "Mn")
    value = value.replace("đ", "d")
    return "".join(ch for ch in value if ch.isalnum() or ch.isspace()).strip()


def compact_text_key(value):
    return re.sub(r"[^a-z0-9]+", "", text_key(value))


GROUP_CANONICAL_RULES = [
    ("Sự Kiện TV360", ("su kien tv360",)),
    ("Sự kiện", ("su kien", "suu kien")),
    ("Highlight", ("highlight", "hightlight")),
    ("Gi\u1edd V\u00e0ng TV", ("giovang", "gio vang", "gio vang tv")),
    ("Socolive TV", ("socolive", "soco live", "soco sport", "socosport")),
    ("X\u00f4i L\u1ea1c Z TV", ("xoi lac z", "xoilac z", "xoilacz", "xoi lac")),
    ("Khandai", ("khan dai", "khandaia", "khandai")),
    ("G\u00e0 V\u00e0ng", ("ga vang", "ga vang tv", "ga vang 33", "gavang", "gavangtv", "gavang33")),
    ("S8 TV", ("s8 tv", "s8tv")),
    ("Sao K\u00ea TV", ("sao ke", "saoke", "sao ke tv", "saoketv")),
]

PREFERRED_OUTPUT_GROUPS = [
    "VTV",
    "VTV backup",
    "Sự kiện",
    "FLV",
    "Highlight",
    "Gi\u1edd V\u00e0ng TV",
    "PhaoHoaTV",
    "X\u00f4i L\u1ea1c Z TV",
    "Khandai",
    "G\u00e0 V\u00e0ng",
    "S8 TV",
    "Sao K\u00ea TV",
    "Socolive TV",
    "Rocket50/BTFY",
    "BiaomTV",
    "MebongTV",
]

PREFERRED_SOURCE_PRIORITY = {
    "DasFootballHighlight": 96,
    "90PhutHighlight": 92,
    "MySportHighlights": 90,
    "SuperSportHighlight": 88,
    "FootballOrginHighlight": 86,
    "TinhlagiAppHighlight": 84,
    "GioVang": 80,
    "GaVang": 78,
    "XoiLacZ": 74,
    "SocoliveTV": 72,
    "BTFY": 67,
    "BiaomTV": 64,
    "MebongTV": 60,
    "TinhLaGi": 40,
}

OMIT_REFERRER_GROUPS = {
    "Vua Sân Cỏ TV",
    "VTV",
    "Sự kiện",
    "Socolive TV",
    "Highlight | S8TV",
    "MebongTV",
    "BiaomTV",
    "SaoKeTV",
}
OMIT_REFERRER_GROUP_KEYS = {compact_text_key(item) for item in OMIT_REFERRER_GROUPS}

OMIT_USER_AGENT_GROUPS = {
    "Vua Sân Cỏ TV",
    "VTV",
    "Sự kiện",
    "Socolive TV",
    "Highlight | S8TV",
    "MebongTV",
    "BiaomTV",
    "SaoKeTV",
}
OMIT_USER_AGENT_GROUP_KEYS = {compact_text_key(item) for item in OMIT_USER_AGENT_GROUPS}


def canonical_group_title(group):
    group = clean_text(group)
    if compact_text_key(group) in {"xlsport", "xlsports", "xlflv"}:
        return "XL-FLV"
    if compact_text_key(group) == "sukienfptplay":
        return "Sự kiện FPT Play"
    if not group:
        return group
    key = compact_text_key(group)
    if key.startswith("tinhlagi"):
        return remove_icons(group)
    spaced_key = text_key(group)
    for canonical, aliases in GROUP_CANONICAL_RULES:
        for alias in aliases:
            alias_key = compact_text_key(alias)
            alias_spaced = text_key(alias)
            if alias_key and alias_key in key:
                return canonical
            if alias_spaced and alias_spaced in spaced_key:
                return canonical
    return group


def detect_sport(*parts):
    haystack = text_key(" ".join(clean_text(part) for part in parts if part))
    for sport, keywords in SPORT_KEYWORDS:
        if any(keyword in haystack for keyword in keywords):
            return sport
    return "Bong Da"


def extract_match_title(channel):
    title = clean_text(channel.get("match_title") or channel.get("name") or "")
    if not title:
        return ""
    parts = [part.strip() for part in title.split("|") if part.strip()]
    if len(parts) >= 2 and re.fullmatch(r"\d{1,2}:\d{2}", parts[0]):
        title = parts[1]
    else:
        title = parts[0] if parts else title
    title = re.sub(r"^\[[^\]]+\]\s*", "", title).strip()
    title = re.sub(r"\s*\[[^\]]+\]\s*$", "", title).strip()
    title = re.sub(r"\s+", " ", title)
    return title[:120]


def output_group(channel):
    group = clean_text(channel.get("group"))
    if channel.get("source") == "24hHighlight" or (group.lower().startswith("highlight") and
            urlparse(channel.get("stream_url") or "").hostname == "cdn.24h.com.vn"):
        return "HL24h"
    return canonical_group_title(group or channel.get("source") or "Unknown")


def should_write_referrer(channel):
    group = output_group(channel)
    return compact_text_key(group) not in OMIT_REFERRER_GROUP_KEYS


def should_write_user_agent(channel):
    group = output_group(channel)
    return compact_text_key(group) not in OMIT_USER_AGENT_GROUP_KEYS


def normalize_channel_group(channel):
    channel = normalize_match_schedule(channel)
    if is_flv_url(channel.get("stream_url")):
        group = clean_text(channel.get("group") or channel.get("source") or "Unknown")
        channel["user_agent"] = FLV_OTT_USER_AGENT
        if not clean_text(channel.get("referer")):
            stream_url_key = clean_text(channel.get("stream_url")).lower()
            if (
                "streambylivepulse.com" in stream_url_key
                or "procdnlive.com" in stream_url_key
                or "originpullstream.com" in stream_url_key
                or "m3u8delivery.com" in stream_url_key
                or "quickscoreboardz.com" in stream_url_key
                or "cachefluxlive.com" in stream_url_key
                or "playlistedgecdn.com" in stream_url_key
            ):
                channel["referer"] = xoilacz_stream_referer(stream_url_key)
        raw_options = []
        for option_line in channel.get("raw_options") or []:
            if "http-user-agent=" in clean_text(option_line).lower():
                continue
            raw_options.append(option_line)
        channel["raw_options"] = raw_options
    elif channel.get("preserve_group_exact"):
        group = clean_text(channel.get("group") or channel.get("source") or "Unknown")
        if channel.get("source") == "TinhLaGi":
            group = canonical_group_title(remove_icons(group))
            if "tinhlagi" in compact_text_key(group):
                group = "Tinhlagi"
            else:
                group = f"Tinhlagi - {group}"
    else:
        group = output_group(channel)
    channel["group"] = group
    raw_extinf = clean_text(channel.get("raw_extinf"))
    if raw_extinf:
        channel["raw_extinf"] = set_extinf_group_title(raw_extinf, group)
    return channel


REMOVED_CHANNEL_MARKERS = ()


def is_removed_channel(channel):
    parts = [
        channel.get("source"),
        channel.get("group"),
        channel.get("name"),
        channel.get("referer"),
        channel.get("stream_url"),
        channel.get("raw_extinf"),
    ]
    key = compact_text_key(" ".join(clean_text(part) for part in parts if part))
    return any(marker in key for marker in REMOVED_CHANNEL_MARKERS)


def is_working_m3u8(url, referer="", user_agent=UA):
    if not is_valid_stream_url(url) and not is_valid_highlight_url(url):
        return False

    headers = {"User-Agent": user_agent or UA}
    if referer:
        headers["Referer"] = referer

    try:
        if requests is not None:
            response = requests.head(url, headers=headers, timeout=5, allow_redirects=True)
        else:
            response = urllib_request("HEAD", url, headers=headers, timeout=5)
        if response.status_code in (200, 204, 206):
            return True
        if response.status_code not in (403, 405):
            return False
    except Exception:
        pass

    try:
        headers["Range"] = "bytes=0-2048"
        if requests is not None:
            response = requests.get(url, headers=headers, timeout=8, stream=True, allow_redirects=True)
        else:
            response = urllib_request("GET", url, headers=headers, timeout=8)
        return response.status_code in (200, 204, 206)
    except Exception:
        return False


def first_working_referer(url, referers):
    for referer in referers:
        if is_working_m3u8(url, referer=referer, user_agent=UA):
            return referer
    return referers[0] if referers else ""


def verify_live_channels(channels):
    unique = []
    seen = set()
    for channel in channels:
        url = clean_text(channel.get("stream_url"))
        key = stream_dedupe_key(channel)
        if not url or key in seen:
            continue
        seen.add(key)
        channel["stream_url"] = url
        unique.append(channel)
    return unique


def channel_priority(channel):
    group = group_key(channel.get("group"))
    source = clean_text(channel.get("source"))
    if group == group_key("VTV"):
        return 110
    if group == group_key("Sự kiện"):
        return 100
    if source == "VMTTV":
        return 90
    if is_flv_url(channel.get("stream_url")):
        return 85
    return PREFERRED_SOURCE_PRIORITY.get(source, 0)


def group_sort_rank(channel):
    group = group_key(output_group(channel))
    for index, preferred_group in enumerate(PREFERRED_OUTPUT_GROUPS):
        if group == group_key(preferred_group):
            return index
    if group.startswith("tinhlagi"):
        return len(PREFERRED_OUTPUT_GROUPS) + 90
    return len(PREFERRED_OUTPUT_GROUPS) + 50


def is_highlight_source(source):
    return clean_text(source) in {
        "24hHighlight",
        "90PhutHighlight",
        "DasFootballHighlight",
        "MySportHighlights",
        "SuperSportHighlight",
        "FootballOrginHighlight",
        "TinhlagiAppHighlight",
    }


def is_highlight_channel(channel):
    source = clean_text(channel.get("source"))
    return is_highlight_source(source) or group_key(output_group(channel)) in {"highlight", "hl24h"}


def supersport_date_from_media_url(url):
    match = re.search(r"/SOC_(\d{2})(\d{2})(\d{2})_", clean_text(url), re.I)
    if not match:
        return None
    day, month, year = match.groups()
    try:
        return datetime(2000 + int(year), int(month), int(day), tzinfo=TZ_VN).date()
    except Exception:
        return None


def highlight_channel_date(channel):
    url = clean_text(channel.get("stream_url"))
    media_day = h24_date_from_media_url(url) or supersport_date_from_media_url(url)
    if media_day:
        return media_day
    if "vod.supersport.com" in url:
        summary_day = re.search(r"oftheday(\d{2})(\d{2})(\d{2})", url, re.I)
        if summary_day:
            day, month, year = summary_day.groups()
            try:
                return datetime(2000 + int(year), int(month), int(day)).date()
            except ValueError:
                pass
        title_day = re.search(r"\b(\d{1,2}/\d{1,2}/\d{4})\b", clean_text(channel.get("name")))
        if title_day:
            try:
                return datetime.strptime(title_day.group(1), "%m/%d/%Y").date()
            except ValueError:
                pass
    event_dt = channel_event_datetime(channel)
    if event_dt and event_dt.date() <= datetime.now(TZ_VN).date() + timedelta(days=1):
        return event_dt.date()
    event_date = channel_event_date(channel)
    if event_date and event_date <= datetime.now(TZ_VN).date() + timedelta(days=1):
        return event_date
    url = clean_text(channel.get("stream_url"))
    return h24_date_from_media_url(url) or supersport_date_from_media_url(url) or date_from_text(url)


def filter_recent_highlights(channels, retention_days=None):
    retention_days = max(1, int(retention_days or HIGHLIGHT_RETENTION_DAYS))
    cutoff = datetime.now(TZ_VN).date() - timedelta(days=retention_days - 1)
    kept = []
    removed = 0
    for channel in channels:
        if not is_highlight_channel(channel):
            kept.append(channel)
            continue
        event_date = highlight_channel_date(channel)
        if event_date and event_date < cutoff:
            removed += 1
            continue
        kept.append(channel)
    if removed:
        log(f"[Highlight] Removed old links older than {retention_days} days: {removed}")
    return kept


def highlight_time_sort_value(channel):
    event_dt = channel_event_datetime(channel)
    if event_dt:
        return -int(event_dt.timestamp())
    event_date = channel_event_date(channel)
    if event_date:
        return -int(datetime(event_date.year, event_date.month, event_date.day, tzinfo=TZ_VN).timestamp())
    return 9_999_999_999


def channel_time_sort_value(channel):
    if is_highlight_channel(channel):
        return highlight_time_sort_value(channel)
    event_dt = channel_event_datetime(channel)
    if event_dt:
        return int(event_dt.timestamp())
    return 9_999_999_999


def highlight_team_key(team):
    team = unicodedata.normalize("NFKD", clean_text(team).lower().replace("ø", "o"))
    team = "".join(ch for ch in team if not unicodedata.combining(ch))
    team = re.sub(r"\b(?:fc|afc|fk|as|cf|cp|kv)\b", " ", team)
    key = compact_text_key(team)
    aliases = {
        "mu": "manchesterunited", "manutd": "manchesterunited",
        "mancity": "manchestercity", "psg": "parissaintgermain",
        "roma": "roma", "dortmund": "borussiadortmund",
        "bayernmunich": "bayernmunchen", "intermilan": "inter",
        "redbullsalzburg": "salzburg", "saltzburg": "salzburg",
        "lasklinz": "lask", "olympiquelyon": "lyon",
        "unionsg": "unionstgilloise", "unionsaintgilloise": "unionstgilloise",
        "torrense": "torreense", "celtavigo": "celta",
        "slaviaprague": "slaviapraha",
        "ferencvarositc": "ferencvaros", "ferencvarosi": "ferencvaros",
    }
    return aliases.get(key, key)


def highlight_fixture_key(channel):
    title = remove_icons(clean_text(channel.get("name")))
    title = re.sub(r"^(?:video bong da|video bóng đá|highlights?)\s*[:| -]*", "", title, flags=re.I)
    title = re.split(r"[:|\[]", title, maxsplit=1)[0].strip()
    teams = re.split(r"\s+(?:vs?\.?|[-–—])\s+", title, maxsplit=1, flags=re.I)
    if len(teams) != 2:
        day = highlight_channel_date(channel)
        return "clip:" + compact_text_key(title) + (":" + day.isoformat() if day else "")
    return "match:" + "|".join(sorted(highlight_team_key(team) for team in teams))


def prepare_highlight_sort_keys(channels):
    try:
        reference = json.loads((BASE_DIR / "dasfootball_order.json").read_text(encoding="utf-8")).get("fixtures", {})
    except (OSError, ValueError):
        reference = {}
    fixtures = {}
    for channel in channels:
        if is_highlight_channel(channel):
            fixtures.setdefault(highlight_fixture_key(channel), []).append(channel)
    for fixture, members in fixtures.items():
        clusters = []
        for channel in sorted(members, key=lambda ch: highlight_channel_date(ch) or datetime.min.date()):
            day = highlight_channel_date(channel)
            if not clusters or (day and clusters[-1][0] and (day - clusters[-1][0]).days > 2):
                clusters.append((day, []))
            clusters[-1][1].append(channel)
        for day, cluster in clusters:
            das_members = [ch for ch in cluster if ch.get("source") == "DasFootballHighlight"]
            newest = max((highlight_channel_date(ch) or datetime.min.date() for ch in (das_members or cluster)))
            entry = reference.get(fixture, {})
            if entry.get("date"):
                ref_day = datetime.strptime(entry["date"], "%Y-%m-%d").date()
                if abs((ref_day - newest).days) <= 2:
                    newest = ref_day
                else:
                    entry = {}
            for channel in cluster:
                url = clean_text(channel.get("stream_url"))
                source = channel.get("source", "")
                rank = (0 if source == "24hHighlight" or "cdn.24h.com.vn" in url
                        else 2 if source == "SuperSportHighlight" or "vod.supersport.com" in url else 1)
                part = int(h24_stream_part_number(url) or 0) if rank == 0 else 0
                channel["_highlight_sort"] = (-newest.toordinal(), entry.get("order", 99999), fixture, rank, part or 0,
                                              clean_text(channel.get("name")), url)


def dedupe_and_sort_channels(channels):
    channels = list(channels)
    das = [(highlight_fixture_key(ch), highlight_channel_date(ch)) for ch in channels
           if ch.get("source") == "DasFootballHighlight"]
    channels = [ch for ch in channels if not (
        (ch.get("source") == "VSCHighlight" or urlparse(ch.get("stream_url", "")).hostname == "storage-api.sports-data.online")
        and any(key.startswith("match:") and key == highlight_fixture_key(ch)
                and day and highlight_channel_date(ch)
                and abs((day - highlight_channel_date(ch)).days) <= 1 for key, day in das))]
    deduped = []
    seen_urls = {}
    for channel in channels:
        channel = normalize_channel_group(channel)
        if is_removed_channel(channel):
            continue
        url = channel.get("stream_url", "").strip()
        if not url:
            continue
        if any(blocked in url for blocked in BLOCKED_STREAM_SUBSTRINGS):
            continue
        dedupe_key = stream_dedupe_key(channel)
        if dedupe_key in seen_urls:
            current_index = seen_urls[dedupe_key]
            current = deduped[current_index]
            if channel.get("source") == "24hHighlight" and current.get("source") == "24hHighlight":
                if h24_channel_score(channel) > h24_channel_score(current):
                    deduped[current_index] = channel
                continue
            current_header_score = bool(clean_text(current.get("referer"))) + bool(clean_text(current.get("user_agent")))
            new_header_score = bool(clean_text(channel.get("referer"))) + bool(clean_text(channel.get("user_agent")))
            current_priority = channel_priority(current)
            new_priority = channel_priority(channel)
            if new_priority > current_priority or (
                new_priority == current_priority and new_header_score > current_header_score
            ):
                deduped[current_index] = channel
            continue
        seen_urls[dedupe_key] = len(deduped)
        deduped.append(channel)
    prepare_highlight_sort_keys(deduped)
    deduped.sort(
        key=lambda channel: (
            group_sort_rank(channel),
            output_group(channel),
            channel.get("_highlight_sort", (channel_time_sort_value(channel),)),
            clean_text(channel.get("name")),
            channel.get("stream_url", ""),
        )
    )
    return deduped


def normalize_match_schedule(channel):
    if is_highlight_channel(channel):
        return channel
    event_dt = channel_event_datetime(channel)
    if not event_dt:
        return channel
    channel = dict(channel)
    title = clean_text(channel.get("name"))
    old_title = title
    date_pattern = r"(?:20\d{2}[-/.]\d{1,2}[-/.]\d{1,2}|\d{1,2}[/.-]\d{1,2}(?:[/.-]20\d{2})?)"
    clock_pattern = r"\d{1,2}:\d{2}(?::\d{2})?"
    title = re.sub(rf"(?<!\d)(?:(?:lúc|luc)\s*)?{clock_pattern}(?!\d)", " ", title, flags=re.I)
    title = re.sub(rf"(?<!\d)(?:(?:ngày|ngay)\s*)?{date_pattern}(?!\d)", " ", title, flags=re.I)
    title = re.sub(r"\(\s*\)|\[\s*\]", " ", title)
    title = re.sub(r"\s+", " ", title).strip(" |,-;")
    channel["name"] = f"{event_dt:%H:%M %d/%m} {title}".strip()
    channel["event_datetime"] = event_dt
    raw = channel.get("raw_extinf", "")
    if raw and old_title != channel["name"] and "," in raw:
        attrs = raw.split(",", 1)[0]
        attrs = re.sub(r'tvg-name="[^"]*"', lambda _: 'tvg-name="' + channel["name"].replace('"', "'") + '"', attrs)
        channel["raw_extinf"] = attrs + "," + channel["name"]
    return channel


def scheduled_output_channels(channels):
    channels = [normalize_match_schedule(ch) for ch in channels]
    prepare_highlight_sort_keys(channels)
    return sorted(channels, key=lambda ch: (
        group_sort_rank(ch), output_group(ch),
        ch.get("_highlight_sort", (channel_time_sort_value(ch),)),
        clean_text(ch.get("name")), clean_text(ch.get("stream_url")),
    ))


def write_m3u(path, channels):
    channels = scheduled_output_channels(channels)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        f.write(f"# Updated : {now_ict()}\n")
        f.write(f"# Total   : {len(channels)}\n\n")
        for ch in channels:
            if is_flv_url(ch.get("stream_url")):
                name = remove_icons(ch.get("name", "Unknown"))
                f.write(f"#EXTINF:0,{name}\n")
                f.write(f"#EXTGRP:{output_group(ch)}\n")
                referer = clean_text(ch.get("referer"))
                if referer and should_write_referrer(ch):
                    f.write(f"#EXTVLCOPT:http-referrer={referer}\n")
                f.write(f'{ch.get("stream_url", "")}\n\n')
                continue

            raw_extinf = clean_text(ch.get("raw_extinf")) if ch.get("preserve_extinf") else ""
            if raw_extinf:
                f.write(f"{sanitize_extinf_line(raw_extinf)}\n")
                for option_line in ch.get("raw_options") or []:
                    option_line = clean_text(option_line)
                    if option_line:
                        if option_line.lower().startswith("#extvlcopt:http-referrer=") and not should_write_referrer(ch):
                            continue
                        if option_line.lower().startswith("#extvlcopt:http-user-agent=") and not should_write_user_agent(ch):
                            continue
                        f.write(f"{option_line}\n")
            else:
                attrs = [
                    f'tvg-logo="{ch.get("logo", "")}"',
                    f'group-title="{output_group(ch)}"',
                ]
                name = remove_icons(ch.get("name", "Unknown"))
                f.write(f'#EXTINF:-1 {" ".join(attrs)},{name}\n')
            referer = clean_text(ch.get("referer"))
            user_agent = clean_text(ch.get("user_agent"))
            if referer and should_write_referrer(ch):
                f.write(f"#EXTVLCOPT:http-referrer={referer}\n")
            if user_agent and should_write_user_agent(ch):
                f.write(f"#EXTVLCOPT:http-user-agent={user_agent}\n")
            f.write(f'{ch.get("stream_url", "")}\n\n')


def ott_display_text(value):
    value = remove_icons(value)
    value = unicodedata.normalize("NFD", value)
    value = "".join(char for char in value if unicodedata.category(char) != "Mn")
    return (
        value.replace("đ", "d")
        .replace("Đ", "D")
        .replace("–", "-")
        .replace("—", "-")
        .replace("…", "...")
    )


def ott_match_sort_title(channel):
    title = clean_text(channel.get("name"))
    title = re.sub(r"^\s*(?:\d{1,2}:\d{2}\s*)?(?:\d{1,2}[/-]\d{1,2}(?:[/-]\d{2,4})?)?\s*", "", title)
    title = re.sub(r"\s*\|\s*(?:link|server|blv|hd|fhd)\s*\d*.*$", "", title, flags=re.I)
    title = re.sub(r"\s*\[[^\]]+\]\s*$", "", title)
    title = re.sub(r"\s*\([^)]*(?:blv|link|flv|m3u8|hd|fhd)[^)]*\)\s*$", "", title, flags=re.I)
    title = re.sub(r"\s+", " ", title).strip()
    return compact_text_key(title or channel.get("name"))


def ott_channel_sort_key(channel):
    if output_group(channel) in {"VTV", "VTV backup"}:
        return (-1, output_group(channel), clean_text(channel.get("name")), clean_text(channel.get("stream_url")))
    if is_highlight_channel(channel) and "_highlight_sort" in channel:
        return (9_999_999_999, "Highlight", channel["_highlight_sort"])
    event_dt = channel_event_datetime(channel)
    event_date = channel_event_date(channel)
    if event_dt:
        time_value = int(event_dt.timestamp())
    elif event_date:
        time_value = int(datetime(event_date.year, event_date.month, event_date.day, tzinfo=TZ_VN).timestamp())
    else:
        time_value = 9_999_999_999
    return (
        time_value,
        ott_match_sort_title(channel),
        output_group(channel),
        channel_priority(channel) * -1,
        clean_text(channel.get("name")),
        clean_text(channel.get("stream_url")),
    )


def sort_ott_channels(channels):
    channels = [normalize_match_schedule(ch) for ch in channels]
    prepare_highlight_sort_keys(channels)
    return sorted(channels, key=ott_channel_sort_key)


def write_ott_m3u(path, channels):
    channels = sort_ott_channels(channels)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        f.write(f"# Updated : {now_ict()}\n")
        f.write(f"# Total   : {len(channels)}\n\n")
        for ch in channels:
            name = ott_display_text(ch.get("name", "Unknown"))
            group = ott_display_text(ott_output_group(ch))
            f.write(f"#EXTINF:0,{name}\n")
            f.write(f"#EXTGRP:{group}\n")
            f.write(f'{ch.get("stream_url", "")}\n\n')


def ott_output_group(channel):
    if channel.get("source") == "AntLive" or output_group(channel) == "AntLive":
        return "AntLive"
    if output_group(channel) == "XL-FLV":
        return "XL-FLV"
    if not is_flv_url(channel.get("stream_url")):
        return output_group(channel)
    identity = compact_text_key(str(channel.get("source", "")) + " " + output_group(channel))
    return "XL-FLV" if "xoilac" in identity or "xlflv" in identity else FLV_OTT_GROUP


def write_raw_playlist(path, source_name, playlist_url):
    log(f"[{source_name}] Fetch raw M3U")
    try:
        response = request_get(playlist_url, headers={"Accept": "*/*"}, timeout=60)
        log(f"[{source_name}] Raw HTTP {response.status_code}")
        if response.status_code != 200:
            return 0
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(response.text, encoding="utf-8", newline="")
        return response.text.count("#EXTINF")
    except Exception as exc:
        log(f"[{source_name}] Raw error: {exc}")
        return 0


def split_ott_channels(channels):
    normal_channels = []
    ott_channels = []
    for channel in channels:
        if is_flv_url(channel.get("stream_url")):
            ott_channels.append(channel)
        else:
            normal_channels.append(channel)
    return normal_channels, ott_channels


def channel_needs_extvlcopt(channel):
    if clean_text(channel.get("referer")) and should_write_referrer(channel):
        return True
    if clean_text(channel.get("user_agent")) and should_write_user_agent(channel):
        return True
    for option_line in channel.get("raw_options") or []:
        option_line = clean_text(option_line).lower()
        if option_line.startswith("#extvlcopt:http-referrer=") and should_write_referrer(channel):
            return True
        if option_line.startswith("#extvlcopt:http-user-agent=") and should_write_user_agent(channel):
            return True
    return False


def select_ott_compatible_channels(channels):
    selected = []
    for channel in channels:
        group_key_value = compact_text_key(output_group(channel))
        if (
            is_flv_url(channel.get("stream_url"))
            or group_key_value in {"phaohoatv", "highlight"}
            or channel.get("source")
            in {
                "PhaoHoaTV",
                "PhaLangTV",
                "VSC9",
                "24hHighlight",
                "90PhutHighlight",
                "DasFootballHighlight",
                "SuperSportHighlight",
                "FootballOrginHighlight",
            }
            or not channel_needs_extvlcopt(channel)
        ):
            selected.append(channel)
    return selected


def collect_hoiquan3():
    source = "HoiQuan3"
    site_url = HOIQUAN3_REFERER
    api_base = discover_external_api_base(source, site_url, HOIQUAN_API_BASE)
    api_url = f"{api_base.rstrip('/')}/fixtures/unfinished"
    headers = {
        "Accept": "application/json, */*",
        "Referer": site_url,
        "Origin": site_url.rstrip("/"),
    }
    log(f"[{source}] Fetch API")
    try:
        r = request_get_no_cache(api_url, headers=headers, timeout=20)
        log(f"[{source}] HTTP {r.status_code}")
        if r.status_code != 200:
            return []
        data = r.json()
    except Exception as exc:
        log(f"[{source}] Error: {exc}")
        return []

    items = data if isinstance(data, list) else data.get("data") or data.get("fixtures") or []
    channels = []
    for item in items:
        league = clean_text((item.get("league") or {}).get("name")) or source
        home = item.get("homeTeam") or {}
        away = item.get("awayTeam") or {}
        home_name = clean_text(home.get("name")) or "Home"
        away_name = clean_text(away.get("name")) or "Away"
        logo = home.get("logoUrl") or away.get("logoUrl") or ""
        event_datetime = parse_iso_to_ict_datetime(item.get("startTime"))
        event_date = event_datetime.date() if event_datetime else parse_iso_to_ict_date(item.get("startTime"))
        time_label = parse_iso_to_ict(item.get("startTime"))

        for wrapper in item.get("fixtureCommentators") or []:
            commentator = wrapper.get("commentator") or {}
            blv = clean_text(commentator.get("nickname") or commentator.get("name")) or "BLV"
            seen = set()
            for stream in commentator.get("streams") or []:
                stream_url = clean_text(stream.get("sourceUrl"))
                if not stream_url or stream_url in seen:
                    continue
                seen.add(stream_url)
                quality = clean_text(stream.get("name")) or "HD"
                name = f"[{time_label}] {home_name} - {away_name} [{league}] | BLV: {blv} [{quality.upper()}]"
                channels.append(
                    {
                        "source": source,
                        "name": name,
                        "group": "Hoi Quan",
                        "logo": logo,
                        "stream_url": stream_url,
                        "referer": site_url,
                        "user_agent": UA,
                        "event_date": event_date,
                        "event_datetime": event_datetime,
                    }
                )
    log(f"[{source}] {len(channels)} links")
    return channels


def collect_hoiquan1():
    api_base = discover_external_api_base("HoiQuan1", HOIQUAN1_REFERER, HOIQUAN_API_BASE)
    return collect_standard_api(
        "HoiQuan1",
        f"{api_base.rstrip('/')}/fixtures/unfinished",
        HOIQUAN1_REFERER,
        "Hoi Quan",
    )


def in_next_24_hours(kickoff, now=None):
    now = now or datetime.now(TZ_VN)
    # Streams commonly appear only after kickoff; retain a bounded live window.
    return bool(kickoff and now - timedelta(hours=3) <= kickoff <= now + timedelta(hours=24))


def parse_tradatv_matches(matches):
    channels = []
    for match in matches:
        if not isinstance(match, dict) or match.get("status") in {"finished", "cancelled", "postponed"}:
            continue
        kickoff = parse_iso_to_ict_datetime(match.get("startTime"))
        if not in_next_24_hours(kickoff):
            continue
        home, away = match.get("home") or {}, match.get("away") or {}
        title = clean_text(match.get("title")) or f'{home.get("name", "")} vs {away.get("name", "")}'
        seen = set()
        for stream in match.get("streams") or []:
            if not isinstance(stream, dict):
                continue
            url = clean_text(stream.get("url"))
            if not (is_hls_url(url) or is_flv_url(url)) or url in seen:
                continue
            seen.add(url)
            label = clean_text(stream.get("label"))
            channels.append(dict(
                source="TraDaTV", group="Trà Đá TV",
                name=f'{kickoff:%H:%M %d/%m} {title}' + (f' ({label})' if label else ''),
                stream_url=url, logo=home.get("logoUrl", ""), sport=match.get("sport", ""),
                event_datetime=kickoff, event_date=kickoff.date(), referer="", user_agent=""))
    return filter_current_and_future_events(channels)


def collect_tradatv():
    api = os.environ.get("TRADATV_API_URL", "https://htdk.httdtvnb.xyz").rstrip("/")
    cache = BASE_DIR / "tradatv_cache.json"
    try:
        matches = fetch_json_no_cache(api + "/matches", timeout=20)
        if not isinstance(matches, list):
            raise ValueError("TraDaTV schedule must be a match array")
        def refresh_match(match):
            if not isinstance(match, dict) or match.get("streams") or not match.get("slug"):
                return match
            if not in_next_24_hours(parse_iso_to_ict_datetime(match.get("startTime"))):
                return match
            try:
                detail = fetch_json_no_cache(api + "/matches/by-slug/" + quote(match["slug"], safe=""), timeout=8)
                return detail if isinstance(detail, dict) and detail.get("id") == match.get("id") else match
            except Exception:
                return match
        with ThreadPoolExecutor(max_workers=4) as executor:
            matches = list(executor.map(refresh_match, matches))
        channels = parse_tradatv_matches(matches)
        save_source_cache(cache, channels, api)
        log(f"[TraDaTV] {len(matches)} scheduled matches; {len(channels)} current HLS/FLV links")
        return channels
    except Exception as exc:
        log(f"[TraDaTV] Request failed: {exc}; using unexpired cache only")
        return filter_current_and_future_events(load_source_cache(cache, "TraDaTV", "Trà Đá TV"))


def parse_antlive_streams(payload):
    data = payload.get("data", {}) if isinstance(payload, dict) else {}
    rooms = data.get("ongoingLivestreams", []) if isinstance(data, dict) else []
    result, seen = [], set()
    for room in rooms:
        if not isinstance(room, dict):
            continue
        for field in ("playStreamAddress", "playStreamAddress2", "playStreamAddress3"):
            url = clean_text(room.get(field))
            if not (is_flv_url(url) or is_hls_url(url)) or url in seen:
                continue
            seen.add(url)
            title = clean_text(room.get("houseName") or room.get("houseNameEn"))
            blv = clean_text(room.get("nickName"))
            kind = "FLV" if is_flv_url(url) else "HLS"
            result.append(dict(source="AntLive", group="AntLive", name=f"{title or 'AntLive'} ({blv or room.get('houseId', '')}) [{kind}]",
                               stream_url=url, logo=room.get("houseImage", ""), referer="", user_agent=""))
    return result


def antlive_scheduled_streams(payload, now=None):
    now = now or datetime.now(TZ_VN)
    data = payload.get("data", {})
    rooms = {str(room.get("houseId")): room for room in data.get("anchorLivestreams", []) + data.get("ongoingLivestreams", []) if isinstance(room, dict)}
    rows, seen = [], set()
    matches = sorted(data.get("matchLivestreams", []), key=lambda item: item.get("matchTime") or 0)
    for item in matches:
        kickoff = parse_epoch_to_ict_datetime(item.get("matchTime"))
        if not kickoff or not now <= kickoff <= now + timedelta(hours=24):
            continue
        match = (item.get("result") or {}).get("match") or item
        if str(match.get("matchStatus", item.get("matchStatus", ""))) in {"3", "4"}:
            continue
        home = clean_text((match.get("homeTeam") or {}).get("name") or (match.get("homeTeam") or {}).get("teamName"))
        away = clean_text((match.get("awayTeam") or {}).get("name") or (match.get("awayTeam") or {}).get("teamName"))
        if not home or not away:
            continue
        anchors = list(item.get("reservedAnchors") or item.get("anchorAppointmentVoList") or [])
        if is_hls_url(match.get("videoUrl", "")) or is_flv_url(match.get("videoUrl", "")):
            anchors.append({"playStreamAddress": match["videoUrl"], "nickName": "AntLive"})
        for anchor in anchors:
            room = rooms.get(str(anchor.get("houseId")), {})
            for field in ("playStreamAddress", "playStreamAddress2", "playStreamAddress3"):
                url = clean_text(anchor.get(field) or room.get(field))
                key = (kickoff.isoformat(), home, away, url)
                if not (is_flv_url(url) or is_hls_url(url)) or key in seen:
                    continue
                seen.add(key)
                kind = "FLV" if is_flv_url(url) else "HLS"
                rows.append(dict(source="AntLive", group="AntLive", stream_url=url,
                                 name=f"{kickoff:%H:%M %d/%m} {home} vs {away} ({clean_text(anchor.get('nickName'))}) [{kind}] [Cho phat]",
                                 event_datetime=kickoff, event_date=kickoff.date(),
                                 logo=anchor.get("userImage", ""), referer="", user_agent=""))
    return rows


def fetch_antlive_schedule(api, now):
    records, seen = [], set()
    for page in range(1, 101):
        query = urlencode(dict(lang="vie", **{"from": int(now.timestamp()),
                          "to": int((now + timedelta(hours=24)).timestamp()),
                          "pageNum": page, "pageSize": 100}))
        payload = fetch_json_no_cache(api + "/api/c7/business/match/list?" + query, timeout=20)
        if not isinstance(payload, dict) or not payload.get("success"):
            raise ValueError(f"AntLive schedule page {page} failed")
        data = payload.get("data") or {}
        batch = data.get("records") or []
        if not batch:
            return records
        fresh = [item for item in batch if item.get("matchId") not in seen]
        if not fresh:
            raise ValueError("AntLive pagination repeated a page")
        records.extend(fresh)
        seen.update(item.get("matchId") for item in fresh)
        if data.get("total") is not None and len(records) >= int(data["total"]):
            return records
    raise ValueError("AntLive schedule exceeded pagination limit")


def recent_antlive_cache():
    path = BASE_DIR / "antlive_cache.json"
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
        updated = datetime.strptime(payload["updated"], "%Y-%m-%d %H:%M ICT").replace(tzinfo=TZ_VN)
        age = datetime.now(TZ_VN) - updated
        if not timedelta(0) <= age <= timedelta(hours=3):
            return []
    except (OSError, ValueError, KeyError, TypeError):
        return []
    now = datetime.now(TZ_VN)
    rows = []
    for row in load_source_cache(path, "AntLive", "AntLive", allow_flv=True):
        try:
            kickoff = datetime.fromisoformat(row.get("event_datetime", ""))
            if kickoff.tzinfo is None:
                kickoff = kickoff.replace(tzinfo=TZ_VN)
        except (ValueError, TypeError):
            continue
        if now <= kickoff <= now + timedelta(hours=24):
            row["event_datetime"] = kickoff
            rows.append(row)
    return rows


def collect_antlive():
    base = os.environ.get("ANTLIVE_URL", "https://www.antlive116.com").rstrip("/")
    try:
        config = fetch_json_no_cache(base + "/config.json", timeout=10)
        api = base if config.get("same-origin") else clean_text(config.get("api-endpoint")).rstrip("/")
        if urlparse(api).scheme != "https" or not urlparse(api).hostname:
            raise ValueError("Invalid AntLive API endpoint")
        payload = fetch_json_no_cache(api + "/api/c5/business/livehouse/index?lang=vie", timeout=15)
        if not isinstance(payload, dict) or not payload.get("success"):
            raise ValueError("AntLive schedule request failed")
        now = datetime.now(TZ_VN)
        records = fetch_antlive_schedule(api, now)
        payload["data"]["matchLivestreams"] = records
        rows = antlive_scheduled_streams(payload, now)
        if not rows:
            cached = recent_antlive_cache()
            log(f"[AntLive] Empty verification result; retaining {len(cached)} cached links (maximum age 3h)")
            return cached
        save_source_cache(BASE_DIR / "antlive_cache.json", rows, base, allow_flv=True, refresh_timestamp=True)
        log(f"[AntLive] {len(records)} scheduled matches scanned; {len(rows)} published links in next 24h")
        return rows
    except Exception as exc:
        log(f"[AntLive] Unable to refresh: {exc}")
        return recent_antlive_cache()


def nembien_page_stream(page):
    # GetOut's NemBien module uses the page's actual player assignment.
    text = fetch_text(page, headers={"Referer": page, "User-Agent": UA}, timeout=8)
    match = re.search(r'''\b(?:const|let|var)\s+hlsStreamUrl\s*=\s*("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')''', text)
    if not match:
        return ""
    value = match.group(1)
    if value.startswith('"'):
        try:
            return json.loads(value)
        except ValueError:
            return ""
    return value[1:-1].replace("\\/", "/")


def nembien_stream_urls(data):
    """Read published playback fields, never ingest URLs or waiting videos."""
    found = []
    def visit(value, path=""):
        if re.search(r"backup|push|publish|ingest|rtmp|avatar|logo|image", path, re.I):
            return
        if isinstance(value, dict):
            for key, child in value.items():
                visit(child, path + "." + key)
        elif isinstance(value, list):
            for child in value:
                visit(child, path)
        elif isinstance(value, str) and re.search(r"stream|hls|flv|source|play", path, re.I):
            url = clean_text(value)
            if (is_hls_url(url) or is_flv_url(url)) and not any(
                    token in url.lower() for token in ("_wait_hls", "_reconnect_", "no-signal")):
                if url not in found:
                    found.append(url)
    visit(data)
    return found


def collect_nembientv():
    base = os.environ.get("NEMBIENTV_URL", "https://nembientv.com").rstrip("/")
    cache = BASE_DIR / "nembientv_cache.json"
    try:
        payload = fetch_json_no_cache(base + "/cms-schedule.json", timeout=20)
        matches = payload.get("response") if isinstance(payload, dict) else None
        if not isinstance(matches, list):
            raise ValueError("NemBienTV schedule missing response array")
    except Exception as exc:
        log(f"[NemBienTV] Schedule unavailable: {exc}")
        return filter_current_and_future_events(load_source_cache(cache, "NemBienTV", "Ném Biên TV", allow_flv=True))

    def resolve(match):
        kickoff = parse_epoch_to_ict_datetime(match.get("timestamp"))
        if not in_next_24_hours(kickoff) or not match.get("matchId"):
            return []
        page = base + "/truc-tiep/" + quote(str(match["matchId"]), safe="")
        try:
            # hasLiveSource in the schedule can be false while this endpoint is live.
            try:
                data = fetch_json_no_cache(page + "?kd_source=1", timeout=8)
            except Exception:
                data = {}
            urls = nembien_stream_urls(data) + nembien_stream_urls(match)
            if not urls:
                urls = nembien_stream_urls({"streamUrl": nembien_page_stream(page)})
            urls = list(dict.fromkeys(urls))
            if not urls:
                log(f'[NemBienTV] {match["matchId"]}: no published playback URL yet')
                return []
            commentators = list(dict.fromkeys(
                clean_text(item.get("name")) for item in (match.get("commentators") or [])
                if isinstance(item, dict) and clean_text(item.get("name"))))
            suffix = " [" + ", ".join(commentators) + "]" if commentators else ""
            return [dict(source="NemBienTV", group="Ném Biên TV",
                         name=f'{kickoff:%H:%M %d/%m} {clean_text(match.get("home"))} vs {clean_text(match.get("away"))}' + suffix,
                         stream_url=url, logo=match.get("homeLogo", ""),
                         sport=match.get("sport", ""), event_datetime=kickoff,
                         event_date=kickoff.date(), referer="", user_agent="") for url in urls]
        except Exception as exc:
            log(f'[NemBienTV] Match {match.get("matchId")}: {exc}')
            return []

    with ThreadPoolExecutor(max_workers=4) as executor:
        batches = executor.map(resolve, [m for m in matches if isinstance(m, dict)])
        channels = [row for batch in batches for row in batch]
    channels = filter_current_and_future_events(channels)
    channels.sort(key=lambda row: (row["event_datetime"], row["name"], row["stream_url"]))
    save_source_cache(cache, channels, base, allow_flv=True, refresh_timestamp=True)
    log(f"[NemBienTV] {len(matches)} scheduled matches; {len(channels)} current HLS/FLV links")
    return channels


SOURCE_CACHE_FIELDS = (
    "source", "name", "group", "logo", "stream_url", "referer",
    "user_agent", "event_date", "event_datetime", "skip_event_filter",
)


def load_source_cache(path, source, group, allow_flv=False):
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except Exception as exc:
        log(f"[{source}] Cache unavailable: {exc}")
        return []
    rows = payload.get("channels") if isinstance(payload, dict) else None
    if not isinstance(rows, list):
        return []
    channels = []
    for row in rows:
        if not isinstance(row, dict) or not (is_valid_stream_url(row.get("stream_url")) or
                                            (allow_flv and is_flv_url(row.get("stream_url")))):
            continue
        channel = {field: row.get(field, "") for field in SOURCE_CACHE_FIELDS}
        channel["source"] = source
        channel["group"] = group
        channels.append(channel)
    if channels:
        log(f"[{source}] Use cache: {len(channels)} links")
    return channels


def save_source_cache(path, channels, source_url, allow_flv=False, refresh_timestamp=False):
    rows = []
    seen = set()
    for channel in channels:
        stream_url = clean_text(channel.get("stream_url"))
        cache_key = channel_key(channel)
        if not (is_valid_stream_url(stream_url) or (allow_flv and is_flv_url(stream_url))) or cache_key in seen:
            continue
        seen.add(cache_key)
        row = {field: channel.get(field, "") for field in SOURCE_CACHE_FIELDS}
        for field in ("event_date", "event_datetime"):
            if hasattr(row.get(field), "isoformat"):
                row[field] = row[field].isoformat()
        rows.append(row)
    if not rows:
        return False
    payload = {"source": source_url, "updated": now_ict(), "channels": rows}
    try:
        current = json.loads(path.read_text(encoding="utf-8"))
        if not refresh_timestamp and isinstance(current, dict) and current.get("channels") == rows:
            return False
    except Exception:
        pass
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary_path.replace(path)
    return True


def decode_nuxt_data(payload):
    """Decode Nuxt's devalue-flattened __NUXT_DATA__ payload."""
    if not isinstance(payload, list):
        return payload
    resolved = {}

    def resolve(index):
        if not isinstance(index, int) or index < 0 or index >= len(payload):
            return index
        if index in resolved:
            return resolved[index]
        value = payload[index]
        if isinstance(value, dict):
            result = {}
            resolved[index] = result
            result.update({key: resolve(item) for key, item in value.items()})
            return result
        if isinstance(value, list):
            if value and value[0] in {"Reactive", "ShallowReactive", "Ref", "ShallowRef"}:
                result = resolve(value[1]) if len(value) > 1 else None
                resolved[index] = result
                return result
            result = []
            resolved[index] = result
            result.extend(resolve(item) for item in value)
            return result
        return value

    return resolve(0)


def collect_khandaia_nuxt(frontend_url):
    source = "KhanDaiA"
    site_url = frontend_url.rstrip("/") + "/"
    try:
        page = fetch_text(
            site_url,
            headers={
                "User-Agent": UA,
                "Referer": site_url,
                "Cache-Control": "no-cache",
                "Pragma": "no-cache",
            },
            params={"t": int(time.time() * 1000)},
            timeout=35,
        )
        match = re.search(r'<script[^>]+id="__NUXT_DATA__"[^>]*>(.*?)</script>', page, re.I | re.S)
        if not match:
            return []
        root = decode_nuxt_data(json.loads(html.unescape(match.group(1))))
        matches = (((root or {}).get("data") or {}).get("home-initial-data") or {}).get("fetchedMatches") or []
    except Exception as exc:
        log(f"[{source}] Nuxt fallback error: {exc}")
        return []

    channels = []
    seen = set()
    for item in matches:
        if not isinstance(item, dict):
            continue
        event_datetime = parse_iso_to_ict_datetime(item.get("start_time"))
        time_label = event_datetime.strftime("%H:%M %d/%m") if event_datetime else ""
        home = clean_text(item.get("home_team_name"))
        away = clean_text(item.get("away_team_name"))
        sport = clean_text(item.get("sport_name"))
        base_name = clean_text(f"{time_label} {sport} {home} vs {away}")
        logo = urljoin(site_url, clean_text(item.get("home_team_logo")))
        stream_rows = []
        for field in ("primary_stream_url", "backup_stream_url", "flv_stream_url"):
            stream_rows.append((clean_text(item.get(field)), ""))
        for commentator in item.get("commentators") or []:
            if not isinstance(commentator, dict):
                continue
            label = clean_text(commentator.get("name"))
            for field in ("stream_url", "backup_stream_url", "flv_stream_url"):
                stream_rows.append((clean_text(commentator.get(field)), label))
        for stream_url, label in stream_rows:
            stream_url = urljoin(site_url, stream_url)
            if not is_valid_stream_url(stream_url) or stream_url in seen:
                continue
            seen.add(stream_url)
            name = f"{base_name} ({label})" if label else base_name
            channels.append({
                "source": source,
                "name": name or title_from_stream_url(stream_url, "Khandai"),
                "group": "Khandai",
                "logo": logo,
                "stream_url": stream_url,
                "referer": site_url,
                "user_agent": UA,
                "event_date": event_datetime.date() if event_datetime else None,
                "event_datetime": event_datetime,
            })
    log(f"[{source}] Nuxt fallback: {len(channels)} links")
    return channels


def collect_khandaia():
    source = "KhanDaiA"
    frontend_candidates = [KHANDAIA_FRONTEND_URL] + KHANDAIA_FRONTEND_CANDIDATES
    frontend_urls = []
    for candidate in frontend_candidates:
        frontend_url = discover_frontend_url(candidate) or candidate
        frontend_url = clean_text(frontend_url).rstrip("/")
        if frontend_url and frontend_url not in frontend_urls:
            frontend_urls.append(frontend_url)
    frontend_url = frontend_urls[0] if frontend_urls else KHANDAIA_FRONTEND_URL
    # The first-party Nuxt backend is the most complete source. Calling it
    # directly avoids losing later matches when generic API discovery fails.
    live_channels = []
    for candidate in frontend_urls:
        live_channels.extend(
            collect_django_matches_api(
                source,
                candidate,
                candidate,
                "Khandai",
                days=2,
                max_pages=4,
            )
        )
        live_channels.extend(collect_khandaia_nuxt(candidate))

    merged = []
    seen = set()
    for channel in live_channels:
        key = source_stream_seen_key(
            source,
            channel.get("stream_url"),
            str(channel_event_datetime(channel) or ""),
            extract_match_title(channel),
        )
        if not key[0] or key in seen:
            continue
        seen.add(key)
        merged.append(channel)
    channels = merged
    if len(channels) >= KHANDAIA_TTCB_MIN_LINKS:
        save_source_cache(KHANDAIA_CACHE, channels, frontend_url)
        return channels

    cached_channels = load_source_cache(KHANDAIA_CACHE, source, "Khandai")
    if cached_channels:
        channels = dedupe_and_sort_channels(channels + cached_channels)
        if len(channels) >= KHANDAIA_TTCB_MIN_LINKS:
            log(f"[{source}] Use live+cache: live={len(live_channels)} total={len(channels)}")
            return channels

    api_base = clean_text(KHANDAIA_INTERNAL_API_BASE or frontend_url).rstrip("/")
    if not probe_phaohoa_api_base(api_base, frontend_url):
        api_base = clean_text(frontend_url).rstrip("/")
    channels = []
    if probe_phaohoa_api_base(api_base, frontend_url):
        channels = collect_django_matches_api(
            source,
            api_base,
            frontend_url,
            "Khandai",
            days=PHAOHOA_DAYS,
            max_pages=12,
        )
    if channels:
        save_source_cache(KHANDAIA_CACHE, channels, frontend_url)
        return channels

    api_base = discover_external_api_base(source, KHANDAIA_FRONTEND_URL, KHANDAIA_KNOWN_API_BASE)
    channels = collect_standard_api(
        source,
        f"{api_base.rstrip('/')}/fixtures/unfinished",
        KHANDAIA_FRONTEND_URL,
        "Khandai",
    )
    if not channels:
        channels = collect_khandaia_nuxt(frontend_url)
    if channels:
        save_source_cache(KHANDAIA_CACHE, channels, frontend_url)
        return channels
    return cached_channels


def collect_luongson():
    source = "LuongSonTV"
    log(f"[{source}] Fetch API")
    data = fetch_json_no_cache(LUONGSON_API_URL, headers={"Accept": "application/json, */*"}, timeout=25)
    items = ((data.get("value") or {}).get("datas") or []) if isinstance(data, dict) else []
    channels = []

    for item in items:
        match_id = item.get("matchId")
        if not match_id:
            continue

        detail_url = LUONGSON_MATCH_URL % match_id
        try:
            response = request_get_no_cache(detail_url, headers={"Accept": "application/json, */*"}, timeout=20)
            if response.status_code == 405 and requests is not None:
                response = requests.post(detail_url, headers={"User-Agent": UA, "Accept": "application/json, */*"}, timeout=20)
            if response.status_code != 200:
                continue
            detail = response.json()
        except Exception:
            continue

        match = ((detail.get("value") or {}).get("datas") or {}) if isinstance(detail, dict) else {}
        stream_urls = [
            ("FHD", match.get("linkLive")),
            ("HD", match.get("linkLiveFlv")),
            ("CDN", match.get("cdnUrl")),
        ]
        title = clean_text(
            f"{match.get('homeName') or item.get('homeName') or ''} vs {match.get('awayName') or item.get('awayName') or ''}"
        ).strip(" vs")
        if not title:
            title = source
        commentator = clean_text(match.get("commentator") or item.get("commentator")) or "BLV"
        logo = match.get("homeLogo") or item.get("homeLogo") or match.get("awayLogo") or item.get("awayLogo") or ""
        league = clean_text(match.get("leagueName") or item.get("leagueName")) or source

        for quality, stream_url in stream_urls:
            if not is_valid_stream_url(stream_url):
                continue
            channels.append(
                {
                    "source": source,
                    "name": f"{title} [{league}] | {commentator} [{quality}]",
                    "group": "Luong Son TV",
                    "logo": logo,
                    "stream_url": stream_url,
                    "referer": "https://luongsontv60.com/",
                    "user_agent": UA,
                }
            )

    log(f"[{source}] {len(channels)} raw links")
    return channels


def collect_standard_api(source, api_url, site_url="", group_name=None):
    headers = {"Accept": "application/json, */*"}
    if site_url:
        headers["Referer"] = site_url
        headers["Origin"] = site_url.rstrip("/")

    log(f"[{source}] Fetch standard API")
    data = fetch_json_no_cache(api_url, headers=headers)
    items = data if isinstance(data, list) else data.get("data") or data.get("fixtures") or []
    channels = []

    for item in items:
        league = clean_text((item.get("league") or {}).get("name")) or group_name or source
        title = clean_text(item.get("title"))
        home = item.get("homeTeam") or {}
        away = item.get("awayTeam") or {}
        home_name = clean_text(home.get("name"))
        away_name = clean_text(away.get("name"))
        if not title:
            title = f"{home_name or 'Home'} - {away_name or 'Away'}"
        logo = home.get("logoUrl") or away.get("logoUrl") or ""
        event_datetime = parse_iso_to_ict_datetime(item.get("startTime"))
        event_date = event_datetime.date() if event_datetime else parse_iso_to_ict_date(item.get("startTime"))
        time_label = parse_iso_to_ict(item.get("startTime"))

        for wrapper in item.get("fixtureCommentators") or []:
            commentator = wrapper.get("commentator") or {}
            blv = clean_text(commentator.get("nickname") or commentator.get("name")) or "BLV"
            streams = commentator.get("streams") or []
            for stream in streams:
                stream_url = clean_text(stream.get("sourceUrl"))
                if not is_valid_stream_url(stream_url):
                    continue
                quality = clean_text(stream.get("name")) or "HD"
                channels.append(
                    {
                        "source": source,
                        "name": f"[{time_label}] {title} [{league}] | BLV: {blv} [{quality.upper()}]",
                        "group": group_name or league,
                        "logo": logo,
                        "stream_url": stream_url,
                        "referer": site_url,
                        "user_agent": UA,
                        "event_date": event_date,
                        "event_datetime": event_datetime,
                    }
                )
    log(f"[{source}] {len(channels)} raw links")
    return channels


def collect_django_matches_api(
    source,
    api_base,
    site_url,
    group_name,
    days=7,
    max_pages=12,
    include_seed_streams=None,
):
    """Collect streams from the current Django /api/matches/ layout.

    Several frontends currently share this shape: paginated `results`, match
    metadata in snake_case, and stream URLs inside commentator objects.
    """
    api_base = clean_text(api_base).rstrip("/")
    site_url = clean_text(site_url or api_base).rstrip("/")
    headers = {
        "User-Agent": UA,
        "Accept": "application/json, text/plain, */*",
        "Origin": site_url,
        "Referer": site_url + "/lich-truc-tiep",
    }
    channels = []
    seen_urls = set()

    def absolute_media_url(value):
        value = clean_text(value)
        if not value:
            return ""
        return urljoin(api_base + "/", value)

    def add_stream(match_item, stream_url, blv_name="", label="", seed_referer=""):
        stream_url = clean_text(stream_url).rstrip(".,);]")
        url_match = re.search(r"https?://\S+", stream_url)
        if url_match:
            stream_url = url_match.group(0).rstrip(".,);]")
        else:
            stream_url = urljoin(api_base + "/", stream_url)
        if not (is_hls_url(stream_url) or is_flv_url(stream_url)):
            return
        event_datetime = parse_iso_to_ict_datetime(match_item.get("start_time"))
        status = clean_text(match_item.get("status")).lower()
        if status in {"finished", "ended", "full_time", "complete", "completed"}:
            return
        if event_datetime:
            cutoff = datetime.now(TZ_VN) - timedelta(minutes=max(0, PAST_EVENT_GRACE_MINUTES))
            if event_datetime < cutoff:
                return
        home_name = clean_text(match_item.get("home_team_name"))
        away_name = clean_text(match_item.get("away_team_name"))
        stream_key = source_stream_seen_key(
            source,
            stream_url,
            event_datetime.isoformat() if event_datetime else "",
            home_name,
            away_name,
            blv_name,
            label,
        )
        if stream_key in seen_urls:
            return
        seen_urls.add(stream_key)
        time_label = event_datetime.strftime("%H:%M %d/%m") if event_datetime else ""
        tournament = clean_text(match_item.get("tournament_name"))
        sport_name = clean_text(match_item.get("sport_name"))
        title_parts = []
        if time_label:
            title_parts.append(time_label)
        if home_name and away_name:
            title_parts.append(f"{home_name} vs {away_name}")
        else:
            title_parts.append(clean_text(match_item.get("name")) or title_from_stream_url(stream_url, source))
        if sport_name:
            title_parts.append(sport_name)
        if tournament:
            title_parts.append(tournament)
        if blv_name:
            title_parts.append(f"BLV {blv_name}")
        if label:
            title_parts.append(label)
        channels.append(
            {
                "source": source,
                "name": " | ".join(part for part in title_parts if part),
                "group": group_name,
                "logo": absolute_media_url(match_item.get("home_team_logo") or match_item.get("sport_icon_url")),
                "stream_url": stream_url,
                "referer": (seed_referer or site_url + "/"),
                "user_agent": FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA,
                "event_datetime": event_datetime,
                "event_date": event_datetime.date() if event_datetime else None,
            }
        )

    def collect_match_streams(match_item):
        for field, label in (
            ("primary_stream_url", "Main"),
            ("backup_stream_url", "Backup"),
            ("flv_stream_url", "FLV"),
        ):
            add_stream(match_item, match_item.get(field), "", label)
        for commentator in match_item.get("commentators") or []:
            blv_name = clean_text(commentator.get("name"))
            for field, label in (
                ("stream_url", "Main"),
                ("backup_stream_url", "Backup"),
                ("flv_stream_url", "FLV"),
            ):
                add_stream(match_item, commentator.get(field), blv_name, label)

    def fetch_matches(params):
        page = 1
        while page <= max_pages:
            query = dict(params)
            query["page"] = page
            response = fetch_json_no_cache(
                api_base + "/api/matches/?" + urlencode(query),
                headers=headers,
                timeout=30,
            )
            results = response.get("results") if isinstance(response, dict) else response
            if not isinstance(results, list) or not results:
                break
            for item in results:
                if isinstance(item, dict):
                    collect_match_streams(item)
            if not (isinstance(response, dict) and response.get("next")):
                break
            page += 1

    fetch_matches({"status": "live", "page_size": 200, "ordering": "smart"})
    fetch_matches({"status": "scheduled", "page_size": 200, "ordering": "smart"})
    today = datetime.now(TZ_VN).date()
    for offset in range(max(1, int(days or 1))):
        fetch_matches(
            {
                "page_size": 200,
                "ordering": "smart",
                "start_time__date": (today + timedelta(days=offset)).isoformat(),
            }
        )

    for seed in include_seed_streams or []:
        parts = [clean_text(part) for part in seed.split("|")]
        if len(parts) < 2:
            continue
        add_stream(
            {"name": parts[0] or group_name, "start_time": ""},
            parts[1],
            "",
            "",
            parts[2] if len(parts) >= 3 else site_url + "/",
        )

    log(f"[{source}] {len(channels)} raw links")
    return channels


def iter_grouped_stream_links(channel):
    for source in channel.get("sources") or []:
        blv_name = clean_text(source.get("name")) or "Main"
        for content in source.get("contents") or []:
            for stream in content.get("streams") or []:
                stream_name = clean_text(stream.get("name")) or blv_name
                for link in stream.get("stream_links") or []:
                    stream_url = clean_text(link.get("url"))
                    if stream_url:
                        yield stream_name, stream_url


def headers_from_request_headers(request_headers):
    headers = {}
    for item in request_headers or []:
        key = clean_text(item.get("key"))
        value = clean_text(item.get("value"))
        if key and value:
            headers[key.lower()] = value
    return headers


def collect_grouped_json(source, api_url, group_name, referer=None):
    log(f"[{source}] Fetch grouped JSON")
    headers = {"Accept": "application/json, */*"}
    if referer:
        headers["Referer"] = referer
        headers["Origin"] = referer.rstrip("/")
    data = fetch_json_no_cache(api_url, headers=headers)
    channels = []

    groups = data.get("groups") if isinstance(data, dict) else []
    for group in groups or []:
        for channel in group.get("channels") or []:
            logo = ((channel.get("image") or {}).get("url")) or ""
            title = clean_text(channel.get("name")) or group_name
            for blv_name, stream_url in iter_grouped_stream_links(channel):
                if not is_valid_stream_url(stream_url):
                    continue
                channels.append(
                    {
                        "source": source,
                        "name": f"{title} | {blv_name}",
                        "group": group_name,
                        "logo": logo,
                        "stream_url": stream_url,
                        "referer": referer or api_url,
                        "user_agent": UA,
                    }
                )
    log(f"[{source}] {len(channels)} raw links")
    return channels


def parse_vn_datetime_text(value):
    text = clean_text(value)
    if not text:
        return None
    text = re.sub(r"([+-]\d{2})$", r"\1:00", text)
    for fmt in ("%Y-%m-%d %H:%M:%S%z", "%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M", "%d-%m-%Y %H:%M:%S"):
        try:
            dt = datetime.strptime(text, fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=TZ_VN)
            return dt.astimezone(TZ_VN)
        except Exception:
            continue
    return None


def giovang_item_datetime(item):
    event_date = date_from_text(item.get("date") or item.get("day_month"))
    return combine_date_and_time(event_date, item.get("time")) or datetime_from_text(
        clean_text(f"{item.get('time', '')} {item.get('date') or item.get('day_month') or ''}")
    )


def collect_giovang_api():
    source = "GioVang"
    headers = {
        "Accept": "application/json, */*",
        "Origin": GIOVANG_REFERER.rstrip("/"),
        "Referer": GIOVANG_REFERER,
    }
    log(f"[{source}] Fetch API")
    api_sets = [
        (GIOVANG_API_LIVE, GIOVANG_API_ALL, GIOVANG_API_FIXTURES),
        (GIOVANG_OLD_API_LIVE, GIOVANG_OLD_API_ALL, GIOVANG_OLD_API_FIXTURES),
    ]
    seen_fixtures = {}
    fixture_api_by_id = {}
    for live_url, all_url, fixtures_url in api_sets:
        live_data = fetch_json_no_cache(live_url, headers=headers, timeout=30)
        all_data = fetch_json_no_cache(all_url, headers=headers, timeout=30)
        live_items = live_data.get("response") if isinstance(live_data, dict) else []
        all_items = all_data.get("response") if isinstance(all_data, dict) else []
        for item in live_items or []:
            fixture_id = clean_text(item.get("id") or item.get("fi"))
            if fixture_id and fixture_id not in seen_fixtures:
                seen_fixtures[fixture_id] = item
                fixture_api_by_id[fixture_id] = fixtures_url
        for item in all_items or []:
            fixture_id = clean_text(item.get("id") or item.get("fi"))
            if fixture_id and fixture_id not in seen_fixtures:
                seen_fixtures[fixture_id] = item
                fixture_api_by_id[fixture_id] = fixtures_url
    now = datetime.now(TZ_VN)
    fixtures = list(seen_fixtures.values())
    fixtures.sort(
        key=lambda item: (
            giovang_item_datetime(item) is None,
            giovang_item_datetime(item) and giovang_item_datetime(item) < now - timedelta(minutes=PAST_EVENT_GRACE_MINUTES),
            giovang_item_datetime(item) or datetime.max.replace(tzinfo=TZ_VN),
        )
    )
    if not fixtures:
        if GIOVANG_USE_JASMIN_FALLBACK:
            log(f"[{source}] Direct API empty, fallback grouped JSON")
            return collect_grouped_json(source, GIOVANG_FALLBACK_JSON_URL, "Gio Vang", GIOVANG_REFERER)
        log(f"[{source}] Direct API empty; jasmin fallback disabled")
        return []

    channels = []
    seen_urls = set()
    for item in fixtures[:GIOVANG_LIMIT]:
        fixture_id = clean_text(item.get("id") or item.get("fi"))
        if not fixture_id:
            continue
        if clean_text(item.get("status_code")).upper() == "FT":
            continue
        primary_fixtures_url = fixture_api_by_id.get(fixture_id) or GIOVANG_API_FIXTURES
        detail = {}
        for fixtures_url in dict.fromkeys([primary_fixtures_url, GIOVANG_API_FIXTURES, GIOVANG_OLD_API_FIXTURES]):
            detail = fetch_json_no_cache(urljoin(fixtures_url.rstrip("/") + "/", fixture_id), headers=headers, timeout=20)
            if isinstance(detail, dict) and detail.get("response"):
                break
        match = detail.get("response") if isinstance(detail, dict) else {}
        if not isinstance(match, dict):
            continue

        teams = match.get("teams") or item.get("teams") or {}
        home = teams.get("home") or {}
        away = teams.get("away") or {}
        home_name = clean_text(home.get("name")) or "Home"
        away_name = clean_text(away.get("name")) or "Away"
        league = clean_text(((match.get("league") or item.get("league") or {}).get("title"))) or "Giờ Vàng TV"
        logo = clean_text(home.get("logo") or away.get("logo"))
        time_label = clean_text(match.get("time") or item.get("time"))
        event_date = date_from_text(match.get("date") or item.get("date") or item.get("day_month"))
        event_datetime = combine_date_and_time(event_date, time_label)

        for blv in match.get("blv") or []:
            blv_name = clean_text(blv.get("blv_name") or blv.get("name")) or "BLV"
            streams = [
                ("HD", blv.get("pc_stream_url")),
                ("Mobile", blv.get("mobile_stream_url")),
                ("HD Alt", blv.get("link_stream_hd")),
                ("SD", blv.get("link_stream_sd")),
            ]
            for quality, stream_url in streams:
                stream_url = clean_text(stream_url)
                seen_key = source_stream_seen_key(source, stream_url, fixture_id, blv_name, quality, event_datetime)
                if not is_valid_stream_url(stream_url) or seen_key in seen_urls:
                    continue
                seen_urls.add(seen_key)
                channels.append(
                    {
                        "source": source,
                        "name": f"[{time_label}] {home_name} vs {away_name} | {blv_name} [{quality}]",
                        "group": "Giờ Vàng TV",
                        "logo": logo,
                        "stream_url": stream_url,
                        "referer": GIOVANG_REFERER,
                        "user_agent": UA,
                        "event_date": event_date,
                        "event_datetime": event_datetime,
                    }
                )

    fallback_channels = []
    if GIOVANG_USE_JASMIN_FALLBACK:
        fallback_channels = collect_grouped_json(source, GIOVANG_FALLBACK_JSON_URL, "Gio Vang", GIOVANG_REFERER)
        if fallback_channels:
            channels.extend(fallback_channels)

    if not channels:
        log(f"[{source}] Direct API has no stream")
        return fallback_channels
    log(f"[{source}] {len(channels)} raw links")
    return channels


PHAOHOA_STREAM_RE = re.compile(r"https://[^\"'\s<>]+?\.(?:m3u8|flv)[^\"'\s<>]*", re.I)
PHAOHOA_DAYS = int(os.environ.get("PHAOHOA_DAYS", "7") or "7")


def decode_phaohoa_html(text):
    return html.unescape(text or "").replace("\\u002F", "/").replace("\\/", "/")


def is_slug_like(value):
    value = clean_text(value)
    return bool(re.search(r"[a-z0-9]+-[a-z0-9-]*", value)) and value.lower() == value


def phaohoa_match_info_from_context(context):
    strings = [clean_text(s) for s in re.findall(r'"([^"{}\[\],:]+)"', context)]
    strings = [s for s in strings if s]

    start_matches = re.findall(r'"(\d{4}-\d{2}-\d{2}T[^"]+)"', context)
    event_datetime = parse_iso_to_ict_datetime(start_matches[-1]) if start_matches else None
    time_label = event_datetime.strftime("%H:%M %d/%m") if event_datetime else ""

    tail = strings
    if "requires_token" in strings:
        last_requires_token = len(strings) - 1 - strings[::-1].index("requires_token")
        tail = strings[last_requires_token + 1:]
    id_index = tail.index("id") if "id" in tail else len(tail)
    match_segment = tail[:id_index]

    name_pairs = []
    for index, value in enumerate(match_segment[:-1]):
        next_value = match_segment[index + 1]
        if value.startswith("/") or next_value.startswith("/"):
            continue
        if " vs " in value.lower() or value.startswith(("http://", "https://")):
            continue
        if is_slug_like(next_value):
            name_pairs.append(value)

    home_name = name_pairs[-2] if len(name_pairs) >= 2 else ""
    away_name = name_pairs[-1] if len(name_pairs) >= 1 else ""

    blv_name = ""
    if "is_live" in strings:
        last_is_live = len(strings) - 1 - strings[::-1].index("is_live")
        after_live = strings[last_is_live + 1:]
        for value in after_live:
            if value.startswith("/") or is_slug_like(value):
                continue
            if value in {"id", "name", "slug", "avatar_url", "sort_order", "chat_enabled"}:
                continue
            blv_name = value
            break

    return home_name, away_name, blv_name, time_label, event_datetime


XOICHE_FINISHED_STATUSES = {"ft", "finished", "completed", "complete", "ended", "full_time", "cancelled", "canceled", "postponed", "abandoned"}


def xoiche_api_headers(base_url):
    base_url = clean_text(base_url).rstrip("/") or "https://xoiche.tv"
    return {
        "User-Agent": UA,
        "Accept": "application/json, text/plain, */*",
        "Origin": base_url,
        "Referer": base_url + "/",
    }


def find_xoiche_match_dicts(data, out=None):
    if out is None:
        out = []
    if isinstance(data, list):
        for item in data:
            find_xoiche_match_dicts(item, out)
    elif isinstance(data, dict):
        if data.get("id") and (data.get("kickoffAt") or data.get("slug")) and (data.get("homeTeam") or data.get("awayTeam")):
            out.append(data)
        for value in data.values():
            if isinstance(value, (dict, list)):
                find_xoiche_match_dicts(value, out)
    return out


def xoiche_team_name(team):
    if isinstance(team, dict):
        return clean_text(team.get("name") or team.get("title") or team.get("shortName"))
    return clean_text(team)


def xoiche_logo(team):
    if isinstance(team, dict):
        return clean_text(team.get("logoUrl") or team.get("logo") or team.get("image"))
    return ""


def xoiche_stream_urls_from_obj(obj, label="", out=None):
    if out is None:
        out = []
    if isinstance(obj, str):
        url = urljoin(XOICHE_BASE_URL + "/", clean_text(obj))
        if is_hls_url(url) or is_flv_url(url):
            out.append((label, url))
    elif isinstance(obj, list):
        for item in obj:
            xoiche_stream_urls_from_obj(item, label, out)
    elif isinstance(obj, dict):
        current_label = label
        for key in ("name", "displayName", "commentator", "commentatorName", "label", "server", "quality"):
            value = obj.get(key)
            if isinstance(value, str) and value.strip() and not value.startswith(("http", "/")):
                current_label = clean_text(value)
                break
        for key, value in obj.items():
            if isinstance(value, str):
                url = urljoin(XOICHE_BASE_URL + "/", clean_text(value))
                if is_hls_url(url) or is_flv_url(url):
                    out.append((current_label or clean_text(key), url))
            elif isinstance(value, (dict, list)):
                xoiche_stream_urls_from_obj(value, current_label, out)
    return out


def collect_xoiche_phaohoa(base_url=None):
    source = "PhaoHoaTV"
    base_url = clean_text(base_url or XOICHE_BASE_URL or "https://xoiche.tv").rstrip("/")
    headers = xoiche_api_headers(base_url)
    response = fetch_json(base_url + "/api/matches", headers=headers, timeout=30)
    matches = find_xoiche_match_dicts(response)
    if not matches:
        return []

    unique_matches = []
    seen_match_ids = set()
    for item in matches:
        match_id = clean_text(item.get("id"))
        if not match_id or match_id in seen_match_ids:
            continue
        seen_match_ids.add(match_id)
        unique_matches.append(item)

    def xoiche_match_rank(item):
        status = clean_text(item.get("status")).lower()
        event_datetime = parse_iso_to_ict_datetime(item.get("kickoffAt") or item.get("start_time") or item.get("startTime"))
        if status in {"live", "inplay", "in_play", "playing", "1h", "2h", "ht"}:
            status_rank = 0
        elif event_datetime and event_datetime >= datetime.now(TZ_VN) - timedelta(minutes=PAST_EVENT_GRACE_MINUTES):
            status_rank = 1
        else:
            status_rank = 2
        return (
            status_rank,
            event_datetime or datetime.max.replace(tzinfo=TZ_VN),
            clean_text(item.get("slug")),
        )

    unique_matches.sort(key=xoiche_match_rank)
    candidates = unique_matches[: max(1, XOICHE_MAX_SOURCE_MATCHES)]

    def fetch_xoiche_sources(item):
        match_id = clean_text(item.get("id"))
        sources = fetch_json(base_url + f"/api/matches/{match_id}/sources", headers=headers, timeout=8)
        return item, sources

    channels = []
    seen = set()
    source_payloads = []
    executor = ThreadPoolExecutor(max_workers=max(1, XOICHE_SOURCE_WORKERS))
    try:
        futures = [executor.submit(fetch_xoiche_sources, item) for item in candidates]
        try:
            completed = as_completed(futures, timeout=max(5, XOICHE_SOURCE_TOTAL_TIMEOUT))
            for future in completed:
                try:
                    source_payloads.append(future.result())
                except Exception:
                    continue
        except TimeoutError:
            log(f"[{source}] XoiChe source scan timeout, keep {len(source_payloads)} responses")
            for future in futures:
                future.cancel()
    finally:
        executor.shutdown(wait=False, cancel_futures=True)

    source_payloads.sort(key=lambda pair: xoiche_match_rank(pair[0]))

    for item, sources in source_payloads:
        status = clean_text(item.get("status")).lower()
        if status in XOICHE_FINISHED_STATUSES:
            continue
        match_id = clean_text(item.get("id"))
        if not match_id:
            continue
        stream_pairs = xoiche_stream_urls_from_obj(sources)
        if not stream_pairs:
            continue
        event_datetime = parse_iso_to_ict_datetime(item.get("kickoffAt") or item.get("start_time") or item.get("startTime"))
        event_date = event_datetime.date() if event_datetime else None
        home = xoiche_team_name(item.get("homeTeam") or item.get("home_team") or item.get("home"))
        away = xoiche_team_name(item.get("awayTeam") or item.get("away_team") or item.get("away"))
        competition = clean_text((item.get("competition") or {}).get("name") if isinstance(item.get("competition"), dict) else item.get("competition"))
        time_label = event_datetime.strftime("%H:%M %d/%m") if event_datetime else ""
        match_name = f"{home} vs {away}".strip(" vs") or clean_text(item.get("name") or item.get("slug")) or "PhaoHoaTV"
        logo = xoiche_logo(item.get("homeTeam") or item.get("home_team")) or xoiche_logo(item.get("awayTeam") or item.get("away_team"))

        for label, stream_url in stream_pairs:
            stream_url = clean_text(stream_url).rstrip(".,);]")
            key = (match_id, stream_url, clean_text(label))
            if key in seen:
                continue
            seen.add(key)
            title_parts = [part for part in (time_label, match_name, competition) if part]
            if label:
                title_parts.append(label)
            channels.append(
                {
                    "source": source,
                    "name": " | ".join(title_parts),
                    "group": "PhaoHoaTV",
                    "logo": logo,
                    "stream_url": stream_url,
                    "referer": base_url + "/",
                    "user_agent": FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA,
                    "event_datetime": event_datetime,
                    "event_date": event_date,
                    "skip_event_filter": True,
                }
            )
    if channels:
        log(f"[{source}] XoiChe {len(channels)} raw links")
    return channels


def collect_phaohoa():
    source = "PhaoHoaTV"
    log(f"[{source}] Fetch API")
    if any("xoiche" in value for value in (PHAOHOA_API_BASE, PHAOHOA_FRONTEND_URL, XOICHE_BASE_URL)):
        channels = collect_xoiche_phaohoa(XOICHE_BASE_URL)
        if len(channels) < PHAOHOA_TTCB_MIN_LINKS:
            # XoiChe publishes source URLs close to kickoff. Khandai's Nuxt
            # schedule exposes the same phaohoa.live channels earlier; refresh
            # this fallback on every live run because assignments change often.
            scheduled = collect_khandaia_nuxt(KHANDAIA_FRONTEND_URL)
            scheduled.extend(load_source_cache(KHANDAIA_CACHE, "KhanDaiA", "Khandai"))
            seen = {
                (str(channel_event_datetime(item) or ""), tokenless_stream_key(item.get("stream_url")))
                for item in channels
            }
            for item in scheduled:
                stream_url = clean_text(item.get("stream_url"))
                if "phaohoa.live" not in urlparse(stream_url).netloc.lower():
                    continue
                extra = dict(item)
                extra.update({"source": source, "group": "PhaoHoaTV"})
                key = (str(channel_event_datetime(extra) or ""), tokenless_stream_key(stream_url))
                if key in seen:
                    continue
                seen.add(key)
                channels.append(extra)
            if scheduled:
                log(f"[{source}] Added {len(channels)} total links after Khandai schedule fallback")
        if channels:
            return channels

    api_base = discover_phaohoa_api_base()
    if "xoiche" in api_base:
        channels = collect_xoiche_phaohoa(api_base)
        if channels:
            return channels

    channels = collect_django_matches_api(
        source,
        api_base,
        api_base,
        "PhaoHoaTV",
        days=PHAOHOA_DAYS,
        max_pages=12,
        include_seed_streams=PHAOHOA_SEED_STREAMS,
    )
    if channels:
        return channels

    headers = {
        "User-Agent": UA,
        "Accept": "application/json, text/plain, */*",
        "Origin": api_base,
        "Referer": api_base + "/lich-truc-tiep",
    }

    seen_urls = set()

    def add_stream(match_item, stream_url, blv_name="", label=""):
        stream_url = clean_text(stream_url).rstrip(".,);]")
        url_match = re.search(r"https?://\S+", stream_url)
        if url_match:
            stream_url = url_match.group(0).rstrip(".,);]")
        event_datetime = parse_iso_to_ict_datetime(match_item.get("start_time"))
        home_name = clean_text(match_item.get("home_team_name"))
        away_name = clean_text(match_item.get("away_team_name"))
        stream_key = (
            stream_url,
            event_datetime.isoformat() if event_datetime else "",
            home_name,
            away_name,
            clean_text(blv_name),
            clean_text(label),
        )
        if not stream_url or stream_key in seen_urls:
            return
        if not (is_hls_url(stream_url) or is_flv_url(stream_url)):
            return
        seen_urls.add(stream_key)
        time_label = event_datetime.strftime("%H:%M %d/%m") if event_datetime else ""
        title_parts = []
        if time_label:
            title_parts.append(time_label)
        if home_name and away_name:
            title_parts.append(f"{home_name} vs {away_name}")
        else:
            title_parts.append(clean_text(match_item.get("name")) or title_from_stream_url(stream_url, source))
        if blv_name:
            title_parts.append(f"BLV {blv_name}")
        if label:
            title_parts.append(label)
        channels.append(
            {
                "source": source,
                "name": " | ".join(part for part in title_parts if part),
                "group": "PhaoHoaTV",
                "logo": api_base + "/images/logo.png",
                "stream_url": stream_url,
                "referer": api_base + "/",
                "user_agent": FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA,
                "event_datetime": event_datetime,
            }
        )

    def collect_match_streams(match_item):
        for field, label in (
            ("primary_stream_url", "Main"),
            ("backup_stream_url", "Backup"),
            ("flv_stream_url", "FLV"),
        ):
            add_stream(match_item, match_item.get(field), "", label)
        for commentator in match_item.get("commentators") or []:
            blv_name = clean_text(commentator.get("name"))
            for field, label in (
                ("stream_url", "Main"),
                ("backup_stream_url", "Backup"),
                ("flv_stream_url", "FLV"),
            ):
                add_stream(match_item, commentator.get(field), blv_name, label)

    def fetch_matches(params):
        page = 1
        while page <= 10:
            query = dict(params)
            query["page"] = page
            response = fetch_json(
                api_base + "/api/matches/?" + urlencode(query),
                headers=headers,
                timeout=30,
            )
            results = response.get("results") if isinstance(response, dict) else response
            if not isinstance(results, list) or not results:
                break
            for item in results:
                if isinstance(item, dict):
                    status = clean_text(item.get("status")).lower()
                    if status in {"finished", "ended", "full_time"}:
                        continue
                    collect_match_streams(item)
            if not (isinstance(response, dict) and response.get("next")):
                break
            page += 1

    fetch_matches({"status": "live", "page_size": 200, "ordering": "smart"})
    today = datetime.now(TZ_VN).date()
    for offset in range(max(1, PHAOHOA_DAYS)):
        event_date = today + timedelta(days=offset)
        fetch_matches(
            {
                "page_size": 200,
                "ordering": "smart",
                "start_time__date": event_date.isoformat(),
            }
        )

    for seed in PHAOHOA_SEED_STREAMS:
        parts = [clean_text(part) for part in seed.split("|")]
        if len(parts) < 2:
            continue
        title = parts[0] or "PhaoHoaTV"
        stream_url = parts[1]
        referer = parts[2] if len(parts) >= 3 else api_base + "/"
        if not (is_hls_url(stream_url) or is_flv_url(stream_url)):
            continue
        seed_key = (stream_url, title, referer)
        if seed_key in seen_urls:
            continue
        seen_urls.add(seed_key)
        channels.append(
            {
                "source": source,
                "name": title,
                "group": "PhaoHoaTV",
                "logo": api_base + "/images/logo.png",
                "stream_url": stream_url,
                "referer": referer,
                "user_agent": FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA,
                "skip_event_filter": True,
            }
        )

    if not channels:
        log(f"[{source}] API has no stream, fallback HTML scan")
        try:
            response = request_get(api_base + "/lich-truc-tiep", headers=headers, timeout=30)
            html_text = decode_phaohoa_html(response.text)
        except Exception as exc:
            log(f"[{source}] Fallback error: {exc}")
            html_text = ""
        for match in PHAOHOA_STREAM_RE.finditer(html_text):
            stream_url = clean_text(match.group(0)).rstrip(".,);]")
            if not (is_hls_url(stream_url) or is_flv_url(stream_url)) or stream_url in seen_urls:
                continue
            seen_urls.add(stream_url)
            context = html_text[max(0, match.start() - 2600):match.start()]
            home_name, away_name, blv_name, time_label, event_datetime = phaohoa_match_info_from_context(context)
            if home_name and away_name:
                name = f"[{time_label}] {home_name} vs {away_name}".strip()
            else:
                name = title_from_stream_url(stream_url, source)
            if blv_name:
                name = f"{name} | {blv_name}"
            channels.append(
                {
                    "source": source,
                    "name": name,
                    "group": "PhaoHoaTV",
                    "logo": api_base + "/images/logo.png",
                    "stream_url": stream_url,
                    "referer": api_base + "/",
                    "user_agent": FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA,
                    "event_datetime": event_datetime,
                }
            )

    if not channels:
        channels.extend(
            collect_thethaocoban_source_fallback(
                "PhaoHoaTV",
                "PhaoHoaTV",
                ("phao hoa", "pháo hoa"),
                ("phaohoa.live",),
                seen_urls,
            )
        )

    log(f"[{source}] {len(channels)} raw links")
    return channels


def resolve_choang_endpoints():
    site_url = CHOANG_SITE_URL.rstrip("/")
    referer = CHOANG_REFERER
    api_url = CHOANG_API_URL
    detail_url = CHOANG_DETAIL_URL

    if os.environ.get("CHOANG_SITE_URL") or os.environ.get("CHOANG_API_URL") or os.environ.get("CHOANG_DETAIL_URL"):
        return site_url, referer, api_url, detail_url

    try:
        response = request_get(
            CHOANG_ENTRY_SITE_URL,
            headers={"Accept": "text/html,application/xhtml+xml,*/*"},
            timeout=10,
        )
        parsed = urlparse(response.url)
        netloc = parsed.netloc[4:] if parsed.netloc.startswith("www.") else parsed.netloc
        if parsed.scheme and netloc:
            site_url = f"{parsed.scheme}://{netloc}"
            referer = site_url + "/"
            api_url = f"{parsed.scheme}://api.{netloc}/matchSchedule/getList"
            detail_url = f"{parsed.scheme}://api.{netloc}/matchSchedule/getDetail"
            if netloc != CHOANG_DEFAULT_DOMAIN:
                log(f"[ChoangTV] Discovered domain: {site_url}")
    except Exception as exc:
        log(f"[ChoangTV] Domain discovery skipped: {exc}")

    return site_url, referer, api_url, detail_url


def collect_choangtv_api():
    source = "ChoangTV"
    site_url, referer, api_url, detail_api_url = resolve_choang_endpoints()
    headers = {
        "Accept": "application/json, */*",
        "Origin": site_url,
        "Referer": referer,
    }
    channels = []
    seen_urls = set()
    today = datetime.now(TZ_VN).date()

    log(f"[{source}] Fetch API")
    for day_offset in range(max(1, CHOANG_DAYS)):
        target_date = today + timedelta(days=day_offset)
        list_data = fetch_json_no_cache(
            api_url,
            headers=headers,
            timeout=20,
        ) if "?" in api_url else fetch_json_no_cache(
            f"{api_url}?date={target_date.isoformat()}",
            headers=headers,
            timeout=20,
        )
        matches = list_data.get("data") if isinstance(list_data, dict) else []
        if not isinstance(matches, list):
            continue
        for item in matches:
            match_id = item.get("id")
            if not match_id:
                continue
            detail_url = f"{detail_api_url}?matchId={match_id}"
            detail = fetch_json_no_cache(detail_url, headers=headers, timeout=20)
            match = detail.get("data") if isinstance(detail, dict) else {}
            if not isinstance(match, dict):
                continue
            stream_url = normalize_choang_stream_url(match.get("liveUrl"))
            if not stream_url:
                stream_url = normalize_choang_stream_url(f"live{match_id}/index.m3u8")
            dt = parse_vn_datetime_text(match.get("time") or item.get("time"))
            seen_key = source_stream_seen_key(source, stream_url, match_id, match.get("name1"), match.get("name2"), match.get("caster"), dt)
            if not is_valid_stream_url(stream_url) or seen_key in seen_urls:
                continue
            seen_urls.add(seen_key)
            time_label = dt.strftime("%Hh%M") if dt else ""
            league = clean_text(match.get("league") or item.get("league"))
            category = clean_text(match.get("category") or item.get("category"))
            channels.append(
                {
                    "source": source,
                    "name": (
                        f"[{time_label}] {clean_text(match.get('name1')) or 'Home'} "
                        f"vs {clean_text(match.get('name2')) or 'Away'} | {clean_text(match.get('caster')) or 'BLV'}"
                        f"{f' [{league}]' if league else ''}"
                    ),
                    "group": "ChoangTV",
                    "logo": clean_text(match.get("logo1") or match.get("logo2") or match.get("casterLogo")),
                    "stream_url": stream_url,
                    "referer": referer,
                    "user_agent": UA,
                    "sport": detect_sport(category, league, match.get("name1"), match.get("name2")),
                    "event_date": dt.date() if dt else date_from_text(match.get("time") or item.get("time")),
                    "event_datetime": dt,
                }
            )

    if not channels:
        log(f"[{source}] Direct API has no stream, fallback grouped JSON")
        return collect_grouped_json(source, CHOANG_JSON_URL, "ChoangTV", referer)
    log(f"[{source}] {len(channels)} raw links")
    return channels


def normalize_choang_stream_url(value):
    stream_url = clean_text(value)
    if not stream_url:
        return ""
    if stream_url.startswith("//"):
        return "https:" + stream_url
    if stream_url.startswith(("http://", "https://")):
        return stream_url
    return CHOANG_CDN_BASE.rstrip("/") + "/" + stream_url.lstrip("/")


def collect_vongcam():
    source = "VongCamTV"
    api_url = discover_internal_matches_api(source, VONGCAM_FRONTEND_URL, VONGCAM_API_URL)
    log(f"[{source}] Fetch API")
    data = fetch_json_no_cache(
        api_url,
        headers={
            "Accept": "application/json, */*",
            "Referer": BUGIO_REFERER,
            "Origin": BUGIO_REFERER.rstrip("/"),
        },
    )
    channels = []

    for item in data.get("data") or []:
        commentator = item.get("commentator") or {}
        streams = [
            ("FHD", commentator.get("streamSourceFhd")),
            ("HD", commentator.get("streamSourceHd")),
            ("SD", commentator.get("streamSourceSd")),
        ]
        for quality, stream_url in streams:
            if not is_valid_stream_url(stream_url):
                continue
            channels.append(
                {
                    "source": source,
                    "name": f"{clean_text(item.get('title')) or source} | {quality}",
                    "group": source,
                    "logo": (item.get("homeClub") or {}).get("logoUrl", ""),
                    "stream_url": stream_url,
                    "referer": BUGIO_REFERER,
                    "user_agent": UA,
                }
            )
    log(f"[{source}] {len(channels)} raw links")
    return channels


def collect_cola():
    source = "CoLaTV"
    api_url = discover_cola_api()
    log(f"[{source}] Fetch API")
    data = fetch_json_no_cache(api_url)
    values = (data.get("data") or {}).values() if isinstance(data.get("data"), dict) else []
    channels = []

    for item in values:
        match_time = item.get("matchTime")
        event_datetime = parse_epoch_to_ict_datetime(match_time)
        event_date = event_datetime.date() if event_datetime else parse_epoch_to_ict_date(match_time)
        dt = event_datetime.strftime("%H:%M") if event_datetime else ""
        home = item.get("home_team") or {}
        away = item.get("away_team") or {}
        title = f"{dt} | {clean_text(home.get('name'))} vs {clean_text(away.get('name'))}".strip()
        for anchor in item.get("anchorAppointmentVoList") or []:
            blv = clean_text(anchor.get("anchorName")) or "BLV"
            for key in ("playStreamAddress2", "playStreamAddress1", "playStreamAddress3"):
                stream_url = clean_text(anchor.get(key))
                if not is_valid_stream_url(stream_url):
                    continue
                channels.append(
                    {
                        "source": source,
                        "name": f"{title} | {blv}",
                        "group": source,
                        "logo": home.get("logo", ""),
                        "stream_url": stream_url,
                        "referer": "https://cltvlv.com/",
                        "user_agent": UA,
                        "event_date": event_date,
                        "event_datetime": event_datetime,
                    }
                )
    log(f"[{source}] {len(channels)} raw links")
    return channels


def collect_btfy():
    source = "BTFY"
    log(f"[{source}] Fetch API")
    data = fetch_json_no_cache(
        BTFY_API_URL,
        headers={
            "Accept": "application/json, */*",
            "Referer": BTFY_FRONTEND_URL,
            "Origin": BTFY_FRONTEND_URL.rstrip("/"),
            "User-Agent": UA,
        },
    )
    values = (data.get("data") or {}).values() if isinstance(data.get("data"), dict) else []
    channels = []
    seen = set()

    for item in values:
        event_datetime = parse_epoch_to_ict_datetime(item.get("matchTime"))
        event_date = event_datetime.date() if event_datetime else parse_epoch_to_ict_date(item.get("matchTime"))
        dt = event_datetime.strftime("%H:%M %d/%m") if event_datetime else ""
        home_name = clean_text(item.get("homeTeamName"))
        away_name = clean_text(item.get("awayTeamName"))
        title = " | ".join(part for part in (dt, f"{home_name} vs {away_name}".strip(" vs")) if part)
        logo = clean_text(item.get("homeTeamLogo"))

        for anchor in item.get("anchorAppointmentVoList") or []:
            blv = clean_text(anchor.get("nickName") or anchor.get("anchorName")) or "BLV"
            stream_candidates = []
            for key in ("playStreamAddress2", "playStreamAddress", "playStreamAddress1", "playStreamAddress3"):
                stream_candidates.append(clean_text(anchor.get(key)))
            for server_url in anchor.get("servers") or []:
                stream_candidates.append(clean_text(server_url))

            for stream_url in stream_candidates:
                if not is_valid_stream_url(stream_url):
                    continue
                dedupe_key = (tokenless_stream_key(stream_url), title, blv)
                if dedupe_key in seen:
                    continue
                seen.add(dedupe_key)
                suffix = "FLV" if is_flv_url(stream_url) else "M3U8"
                channels.append(
                    {
                        "source": source,
                        "name": f"{title} | {blv} [{suffix}]",
                        "group": BTFY_GROUP,
                        "logo": logo,
                        "stream_url": stream_url,
                        "referer": BTFY_FRONTEND_URL,
                        "user_agent": FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA,
                        "event_date": event_date,
                        "event_datetime": event_datetime,
                    }
                )
                if len(channels) >= BTFY_LIMIT:
                    log(f"[{source}] {len(channels)} raw links")
                    return channels

    log(f"[{source}] {len(channels)} raw links")
    return channels


def biaom_field_from_context(context, field):
    matches = re.findall(rf'{re.escape(field)}\\":\\"((?:\\\\.|[^\\"])*)\\"', context)
    return clean_text(decode_json_string(matches[-1]).rstrip("\\")) if matches else ""


def biaom_nested_field_from_context(context, object_name, field):
    pattern = rf'{re.escape(object_name)}\\":\{{[^{{}}]*?{re.escape(field)}\\":\\"((?:\\\\.|[^\\"])*)\\"'
    matches = re.findall(pattern, context)
    return clean_text(decode_json_string(matches[-1]).rstrip("\\")) if matches else ""


def collect_biaom():
    source = "BiaomTV"
    candidates = []
    for candidate in [BIAOM_SITE_URL, *BIAOM_SITE_CANDIDATES]:
        candidate = clean_text(candidate).rstrip("/") + "/"
        if candidate and candidate not in candidates:
            candidates.append(candidate)

    html_text = ""
    site_url = ""
    headers = {}
    for candidate in candidates:
        headers = {
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.9",
            "Referer": candidate,
        }
        log(f"[{source}] Fetch home {candidate}")
        try:
            response = request_get(candidate, headers=headers, timeout=20)
            if response.status_code != 200:
                continue
            html_text = response.text
        except Exception as exc:
            log(f"[{source}] Error {candidate}: {exc}")
            continue
        if html_text:
            site_url = clean_text(getattr(response, "url", "") or candidate).rstrip("/") + "/"
            log(f"[{source}] Active domain {site_url}")
            break
    if not html_text:
        log(f"[{source}] Home not available")
        return []

    channels = []
    seen_urls = set()
    for match in re.finditer(
        r"https?://[^\s'\"<>\\]+?(?:\.m3u8|\.flv)(?:\?[^\s'\"<>\\]*)?",
        html_text,
        re.I,
    ):
        stream_url = clean_text(decode_json_string(match.group(0)))
        context = html_text[max(0, match.start() - 1600) : match.start()]
        league = biaom_field_from_context(context, "league_title") or biaom_nested_field_from_context(context, "league", "name")
        home = biaom_field_from_context(context, "localteam_title") or biaom_nested_field_from_context(context, "home", "name")
        away = biaom_field_from_context(context, "visitorteam_title") or biaom_nested_field_from_context(context, "away", "name")
        start_time = biaom_field_from_context(context, "starting_at")
        logo = (
            biaom_field_from_context(context, "localteam_logo")
            or biaom_field_from_context(context, "visitorteam_logo")
            or biaom_nested_field_from_context(context, "home", "image_url")
            or biaom_nested_field_from_context(context, "away", "image_url")
        )
        time_label = parse_iso_to_ict(start_time, fmt="%H:%M-%d/%m")

        title_parts = []
        if time_label:
            title_parts.append(f"[{time_label}]")
        if home and away:
            title_parts.append(f"{home} vs {away}")
        if league:
            title_parts.append(f"[{league}]")
        title = " ".join(title_parts) or title_from_stream_url(stream_url, source)

        stream_variants = [(stream_url, "FLV" if is_flv_url(stream_url) else "HLS")]
        hls_match = re.match(
            r"https?://cdnhls\.xbdbotv\.live/live/([^/?#]+)/index\.m3u8(?:\?[^#]*)?$",
            stream_url,
            re.I,
        )
        if hls_match:
            stream_variants.append(
                (f"https://cdnflv.xbdbotv.live/live/{hls_match.group(1)}.flv", "FLV")
            )

        for variant_url, quality in stream_variants:
            seen_key = source_stream_seen_key(source, variant_url, title, start_time)
            if not (is_valid_stream_url(variant_url) or is_flv_url(variant_url)) or seen_key in seen_urls:
                continue
            seen_urls.add(seen_key)
            channels.append(
                {
                    "source": source,
                    "name": f"{title} [{quality}]",
                    "group": source,
                    "logo": logo,
                    "stream_url": variant_url,
                    "referer": site_url,
                    "user_agent": FLV_OTT_USER_AGENT if quality == "FLV" else UA,
                }
            )

    log(f"[{source}] {len(channels)} raw links")
    return channels


def gavang_field_from_context(context, *fields):
    for field in fields:
        value = biaom_field_from_context(context, field) or biaom_nested_field_from_context(context, field, "name")
        if value:
            return value
    return ""


def collect_gavang33_api():
    channels = []
    config = fetch_json("https://gvabc.cc/websocket", timeout=12)
    if not isinstance(config, dict) or not config.get("api_url"):
        config = fetch_json("https://gavang33.ag/config.json", timeout=12)
    base = clean_text(config.get("api_url") or config.get("apiUrl")) if isinstance(config, dict) else ""
    if not base:
        return channels
    payload = fetch_json(base.rstrip("/") + "/api/v1/matches?webType=gavang", timeout=20)
    rows = payload.get("data") if isinstance(payload, dict) else None
    rows = rows.values() if isinstance(rows, dict) else rows or []
    for match in rows:
        if not isinstance(match, dict):
            continue
        home, away = match.get("homeTeam") or {}, match.get("awayTeam") or {}
        event = parse_epoch_to_ict_datetime(match.get("matchTime"))
        title = f"{home.get('name', '')} vs {away.get('name', '')}"
        if event:
            title = event.strftime("%H:%M %d/%m ") + title
        for anchor in match.get("anchorAppointmentVoList") or []:
            for stream in anchor.get("streamUrls") or []:
                if not isinstance(stream, str) or not (is_hls_url(stream) or is_flv_url(stream)):
                    continue
                channels.append({
                    "source": "GaVang", "group": GAVANG_GROUP,
                    "name": f"{title} ({clean_text(anchor.get('nickName'))}) [{'FLV' if is_flv_url(stream) else 'HLS'}]",
                    "logo": home.get("logo", ""), "stream_url": stream,
                    "referer": "https://gavang33.ag/", "user_agent": UA,
                    "event_datetime": event, "event_date": event.date() if event else None,
                })
    log(f"[GaVang] Direct GaVang33 API: {len(channels)} links")
    return channels


def collect_gavang_match_pages(page_html, site_url):
    urls = []
    for raw in re.findall(r'''href=["']([^"']+)["']''', page_html, re.I):
        url = urljoin(site_url, html.unescape(raw))
        if "/truc-tiep/" in url and url not in urls:
            urls.append(url)

    def resolve(url):
        try:
            response = request_get(url, timeout=12)
            if response.status_code != 200:
                return []
            text = response.text
            start = re.search(r'"uploadDate"\s*:\s*"([^"\s]+)"', text)
            event = parse_iso_to_ict_datetime(start.group(1)) if start else None
            title = re.sub(r"\s+ngay\s+\d.*$", "", title_from_url_slug(url), flags=re.I)
            if event:
                title = event.strftime("%H:%M %d/%m ") + title
            streams = set()
            for raw in re.findall(r'''data-stream-url(?:-flv)?=["']([^"']+)["']''', text, re.I):
                streams.add(html.unescape(raw))
            for raw in re.findall(r'''(?:src|data-embed)=["']([^"']+)["']''', text, re.I):
                query = parse_qs(urlparse(html.unescape(raw)).query)
                for field in ("hls", "flv"):
                    streams.update(query.get(field, []))
            return [{"source": "GaVang", "group": GAVANG_GROUP,
                     "name": f"{title} [{'FLV' if is_flv_url(stream) else 'HLS'}]",
                     "stream_url": stream, "logo": urljoin(site_url, "favicon.ico"),
                     "referer": site_url, "user_agent": UA,
                     "event_datetime": event, "event_date": event.date() if event else None}
                    for stream in streams if is_hls_url(stream) or is_flv_url(stream)]
        except Exception:
            return []
    with ThreadPoolExecutor(max_workers=8) as executor:
        channels = [ch for result in executor.map(resolve, urls[:100]) for ch in result]
    log(f"[GaVang] Direct match pages: {len(urls)} pages, {len(channels)} links")
    return channels


def collect_gavang():
    source = "GaVang"
    channels = []
    try:
        channels.extend(collect_gavang33_api())
    except Exception as exc:
        log(f"[GaVang] Direct API unavailable: {exc}")
    seen_urls = set()
    for site_url in GAVANG_SITE_CANDIDATES:
        headers = {
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.9",
            "Referer": site_url,
            "User-Agent": UA,
        }
        log(f"[{source}] Fetch home {site_url}")
        try:
            response = request_get(site_url, headers=headers, timeout=22)
            if response.status_code != 200:
                continue
            html_text = response.text
        except Exception as exc:
            log(f"[{source}] Error {site_url}: {exc}")
            continue
        active_url = clean_text(getattr(response, "url", "") or site_url).rstrip("/") + "/"
        if "ba-theme" in html_text:
            channels.extend(collect_gavang_match_pages(html_text, active_url))
        for match in re.finditer(
            r"https?://[^\s'\"<>\\]+?(?:\.m3u8|\.flv)(?:\?[^\s'\"<>\\]*)?",
            html_text,
            re.I,
        ):
            stream_url = clean_text(decode_json_string(match.group(0)))
            if not (is_valid_stream_url(stream_url) or is_flv_url(stream_url)):
                continue
            context = html_text[max(0, match.start() - 2200) : match.start()]
            league = gavang_field_from_context(context, "league_title", "league", "competitionName")
            home = gavang_field_from_context(context, "localteam_title", "homeTeamName", "home")
            away = gavang_field_from_context(context, "visitorteam_title", "awayTeamName", "away")
            start_time = (
                biaom_field_from_context(context, "starting_at")
                or biaom_field_from_context(context, "matchTime")
                or biaom_field_from_context(context, "match_time")
            )
            logo = (
                biaom_field_from_context(context, "localteam_logo")
                or biaom_field_from_context(context, "homeTeamLogo")
                or biaom_nested_field_from_context(context, "home", "image_url")
                or biaom_nested_field_from_context(context, "home", "logo")
            )
            event_datetime = parse_iso_to_ict_datetime(start_time) or parse_epoch_to_ict_datetime(start_time)
            event_date = event_datetime.date() if event_datetime else parse_iso_to_ict_date(start_time)
            time_label = event_datetime.strftime("%H:%M %d/%m") if event_datetime else parse_iso_to_ict(start_time, fmt="%H:%M %d/%m")
            title_parts = []
            if time_label:
                title_parts.append(time_label)
            if home and away:
                title_parts.append(f"{home} vs {away}")
            if league:
                title_parts.append(f"({league})")
            title = " | ".join(title_parts) or title_from_stream_url(stream_url, source)
            quality = "FLV" if is_flv_url(stream_url) else "HLS"
            seen_key = source_stream_seen_key(source, stream_url, title, start_time)
            if seen_key in seen_urls:
                continue
            seen_urls.add(seen_key)
            channels.append(
                {
                    "source": source,
                    "name": f"{title} [{quality}]",
                    "group": GAVANG_GROUP,
                    "logo": logo,
                    "stream_url": stream_url,
                    "referer": active_url,
                    "user_agent": FLV_OTT_USER_AGENT if quality == "FLV" else UA,
                    "event_date": event_date,
                    "event_datetime": event_datetime,
                }
            )
    for channel in (collect_tinhlagi_app_gavang() if TINHLAGI_APP_ENABLE else []):
        stream_url = clean_text(channel.get("stream_url"))
        seen_key = source_stream_seen_key(source, stream_url, channel.get("name"))
        if not stream_url or seen_key in seen_urls:
            continue
        seen_urls.add(seen_key)
        channels.append(channel)
    log(f"[{source}] {len(channels)} raw links")
    return channels


def collect_tamquoc():
    source = "TamQuocTV"
    api_url = "https://sv.tamquoctv.xyz/internal/api/matches"
    log(f"[{source}] Fetch API")
    data = fetch_json_no_cache(api_url)
    items = data.get("data") or []
    if isinstance(items, dict):
        items = list(items.values())
    channels = []

    for item in items:
        title = clean_text(item.get("title"))
        if not title:
            home = clean_text((item.get("homeClub") or {}).get("name"))
            away = clean_text((item.get("awayClub") or {}).get("name"))
            title = f"{home} vs {away}".strip()
        time_label = parse_iso_to_ict(item.get("startTime"))
        commentator = item.get("commentator") or {}
        blv = clean_text(commentator.get("nickname") or commentator.get("name")) or "BLV"
        streams = [
            ("FHD", commentator.get("streamSourceFhd")),
            ("HD", commentator.get("streamSourceHd")),
            ("SD", commentator.get("streamSourceSd")),
        ]
        for quality, stream_url in streams:
            if not is_valid_stream_url(stream_url):
                continue
            channels.append(
                {
                    "source": source,
                    "name": f"[{time_label}] {title} | {blv} [{quality}]",
                    "group": source,
                    "logo": (item.get("homeClub") or {}).get("logoUrl", ""),
                    "stream_url": stream_url,
                    "referer": "https://tamquoctv.xyz/",
                    "user_agent": UA,
                }
            )
    log(f"[{source}] {len(channels)} raw links")
    return channels


def parse_extinf(line):
    title = line.split(",", 1)[1].strip() if "," in line else ""
    logo_match = re.search(r'tvg-logo="([^"]*)"', line)
    group_match = re.search(r'group-title="([^"]*)"', line)
    return {
        "title": clean_text(title),
        "logo": logo_match.group(1) if logo_match else "",
        "group": group_match.group(1) if group_match else "",
    }


def is_supported_playlist_url(url, allow_non_m3u8=False):
    url = clean_text(url)
    if not url or not url.startswith(("http://", "https://")):
        return False
    lower = url.lower().split("?", 1)[0]
    if lower.endswith(".mpd") or ".mpd/" in lower:
        return False
    if url.startswith(("udp://", "rtp://")):
        return False
    return allow_non_m3u8 or is_hls_url(url)


def group_key(value):
    value = clean_text(value).lower()
    value = unicodedata.normalize("NFD", value)
    value = "".join(ch for ch in value if unicodedata.category(ch) != "Mn")
    value = value.replace("Ä‘", "d").replace("đ", "d")
    return re.sub(r"[^a-z0-9]+", "", value)


def group_matches_any(group, allowed_groups):
    if not allowed_groups:
        return True
    key = group_key(group)
    for allowed_group in allowed_groups:
        target = group_key(allowed_group)
        if not target:
            continue
        if target == "vtv":
            if key == "vtv":
                return True
            continue
        if target in key:
            return True
    return False


def collect_m3u_playlist(
    source,
    playlist_url,
    group_name,
    referer="",
    preserve_group=False,
    allow_non_m3u8=False,
    timeout=30,
    retries=2,
    allowed_groups=None,
    default_referer_to_playlist=True,
    user_agent=UA,
    preserve_extinf=False,
    preserve_group_exact=False,
    request_headers=None,
):
    log(f"[{source}] Fetch M3U")
    r = None
    for attempt in range(1, retries + 1):
        try:
            r = request_get(playlist_url, headers=request_headers, timeout=timeout)
            log(f"[{source}] HTTP {r.status_code}")
            if r.status_code == 200:
                break
            return []
        except Exception as exc:
            log(f"[{source}] Attempt {attempt}/{retries} error: {exc}")
            if attempt == retries:
                return []
            time.sleep(2)

    channels = []
    current = {"title": group_name, "logo": "", "group": group_name, "raw_options": []}
    for raw_line in r.text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF"):
            current = parse_extinf(line)
            current["raw_extinf"] = line
            current["raw_options"] = []
            continue
        if line.startswith(("#EXTVLCOPT", "#KODIPROP", "#EXTHTTP")):
            current.setdefault("raw_options", []).append(line)
            continue
        if line.startswith("http") and is_supported_playlist_url(line, allow_non_m3u8=allow_non_m3u8):
            group = current.get("group") if preserve_group else group_name
            title = current.get("title") or group_name
            if source == "TinhLaGi":
                logo = clean_text(current.get("logo"))
                if group_key(title) == "capnhat" or line.rstrip("/") == "https://tinhlagi.pro/logo.jpg":
                    continue
                if "tinhlagi.pro/info_card.php?kind=clock" in logo:
                    continue
            if not group_matches_any(group, allowed_groups):
                continue
            channels.append(
                {
                    "source": source,
                    "name": title,
                    "group": group or group_name or source,
                    "logo": current.get("logo", ""),
                    "stream_url": line,
                    "referer": referer or (playlist_url if default_referer_to_playlist else ""),
                    "user_agent": user_agent,
                    "raw_extinf": current.get("raw_extinf", ""),
                    "raw_options": list(current.get("raw_options") or []),
                    "preserve_extinf": preserve_extinf,
                    "preserve_group_exact": preserve_group_exact,
                }
            )
    log(f"[{source}] {len(channels)} raw links")
    return channels


TINHLAGI_APP_CACHE = None


def tinhlagi_app_device():
    raw = f"{TINHLAGI_APP_PACKAGE}:{TINHLAGI_APP_ANDROID_ID}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def tinhlagi_app_post_json(url, payload, timeout=20):
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    headers = {
        "Content-Type": "application/json; charset=utf-8",
        "User-Agent": TINHLAGI_APP_UA,
    }
    if requests is not None:
        response = requests.post(url, data=data, headers=headers, timeout=timeout)
        if response.status_code != 200:
            raise RuntimeError(f"HTTP {response.status_code}")
        return response.json()
    request = Request(url, data=data, headers=headers, method="POST")
    with urlopen(request, timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8-sig", errors="replace"))


def get_tinhlagi_app_sources():
    global TINHLAGI_APP_CACHE
    if TINHLAGI_APP_CACHE is not None:
        return TINHLAGI_APP_CACHE
    if not TINHLAGI_APP_ENABLE:
        TINHLAGI_APP_CACHE = {}
        return TINHLAGI_APP_CACHE

    source = "TinhLaGiApp"
    device = tinhlagi_app_device()
    try:
        access = tinhlagi_app_post_json(
            TINHLAGI_APP_ACCESS_API,
            {
                "device": device,
                "versionCode": TINHLAGI_APP_VERSION_CODE,
                "action": "activate",
                "code": TINHLAGI_APP_ACTIVATION_CODE,
            },
            timeout=20,
        )
        token = clean_text(access.get("token"))
        if not token:
            log(f"[{source}] No token in access response")
            TINHLAGI_APP_CACHE = {}
            return TINHLAGI_APP_CACHE
        headers = {
            "User-Agent": TINHLAGI_APP_UA,
            "X-Device": device,
            "X-Access-Token": token,
        }
        payload = fetch_json(TINHLAGI_APP_SOURCES_API, headers=headers, timeout=20)
        sources = payload.get("sources") if isinstance(payload, dict) else []
        source_map = {}
        for item in sources or []:
            if not isinstance(item, dict):
                continue
            source_id = clean_text(item.get("id"))
            source_name = clean_text(item.get("name"))
            source_url = clean_text(item.get("url"))
            if source_url:
                source_map[source_id or source_name.lower()] = {
                    "id": source_id,
                    "name": source_name,
                    "url": source_url,
                    "headers": headers,
                }
        log(f"[{source}] {len(source_map)} signed sources")
        TINHLAGI_APP_CACHE = source_map
        return TINHLAGI_APP_CACHE
    except Exception as exc:
        log(f"[{source}] access error: {exc}")
        TINHLAGI_APP_CACHE = {}
        return TINHLAGI_APP_CACHE


def collect_tinhlagi_app_m3u(source_name, source_id, group_name, allowed_groups=None):
    sources = get_tinhlagi_app_sources()
    item = sources.get(source_id)
    if not item:
        log(f"[{source_name}] Tinhlagi app source not found: {source_id}")
        return []
    return collect_m3u_playlist(
        source_name,
        item["url"],
        group_name,
        preserve_group=True,
        allow_non_m3u8=True,
        timeout=60,
        retries=2,
        allowed_groups=allowed_groups,
        default_referer_to_playlist=False,
        user_agent="",
        preserve_extinf=True,
        preserve_group_exact=True,
        request_headers=item.get("headers"),
    )


def collect_tinhlagi_app_xoilac():
    channels = collect_tinhlagi_app_m3u(
        "TinhlagiAppXoiLac",
        "sport",
        "Xôi Lạc Z TV",
        allowed_groups=("xoi lac", "xôi lạc"),
    )
    result = []
    seen = set()
    for channel in channels:
        stream_url = clean_text(channel.get("stream_url"))
        if not is_valid_xoilacz_stream_url(stream_url):
            continue
        seen_key = source_stream_seen_key("XoiLacZ", stream_url, channel.get("name"))
        if seen_key in seen:
            continue
        seen.add(seen_key)
        item = dict(channel)
        item.update(
            {
                "source": "XoiLacZ",
                "group": "Xôi Lạc Z TV",
                "referer": "https://xlz.domainkqt.cc/",
                "user_agent": FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA,
                "raw_extinf": "",
                "raw_options": [],
                "preserve_extinf": False,
                "preserve_group_exact": False,
            }
        )
        result.append(item)
    log(f"[TinhlagiAppXoiLac] {len(result)} usable XoiLac links")
    return result


def collect_tinhlagi_app_gavang():
    channels = collect_tinhlagi_app_m3u(
        "TinhlagiAppGaVang",
        "sport",
        GAVANG_GROUP,
        allowed_groups=("ga vang", "gà vàng", "gavangtv33", "gavang 33"),
    )
    result = []
    seen = set()
    for channel in channels:
        stream_url = clean_text(channel.get("stream_url"))
        if not (is_valid_stream_url(stream_url) or is_flv_url(stream_url)):
            continue
        referer = clean_text(channel.get("referer"))
        if not referer:
            for option in channel.get("raw_options") or []:
                if option.lower().startswith("#extvlcopt:http-referrer="):
                    referer = clean_text(option.split("=", 1)[1])
                    break
        seen_key = source_stream_seen_key("GaVang", stream_url, channel.get("name"))
        if seen_key in seen:
            continue
        seen.add(seen_key)
        item = dict(channel)
        item.update(
            {
                "source": "GaVang",
                "group": GAVANG_GROUP,
                "referer": referer or "https://gavangtvo.com/",
                "user_agent": FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA,
                "raw_extinf": "",
                "raw_options": [],
                "preserve_extinf": False,
                "preserve_group_exact": False,
            }
        )
        result.append(item)
    log(f"[TinhlagiAppGaVang] {len(result)} usable GaVang links")
    return result


def collect_tinhlagi_app_highlights(limit=None):
    channels = collect_tinhlagi_app_m3u(
        "TinhlagiAppHighlight",
        "highlight",
        "Highlight",
        allowed_groups=None,
    )
    result = []
    seen = set()
    for channel in channels:
        stream_url = clean_text(channel.get("stream_url"))
        if not is_valid_highlight_url(stream_url):
            continue
        key = stream_url
        if key in seen:
            continue
        seen.add(key)
        item = dict(channel)
        item.update(
            {
                "source": "TinhlagiAppHighlight",
                "group": "Highlight | Tinhlagi",
                "referer": "",
                "user_agent": "",
                "raw_extinf": "",
                "raw_options": [],
                "preserve_extinf": False,
                "preserve_group_exact": False,
            }
        )
        result.append(item)
    if limit is None:
        limit = TINHLAGI_APP_HIGHLIGHT_LIMIT
    if limit and limit > 0:
        result = result[:limit]
    log(f"[TinhlagiAppHighlight] {len(result)} usable highlight links")
    return result


def write_tinhlagi_app_highlight_reference():
    channels = collect_tinhlagi_app_highlights(limit=0)
    channels = dedupe_and_sort_channels(channels)
    write_m3u(TINHLAGI_HIGHLIGHT_M3U, channels)
    log(f"[TinhlagiAppHighlight] Wrote {len(channels)} links to {TINHLAGI_HIGHLIGHT_M3U.name}")
    return channels


def collect_previous_highlight_playlist():
    if not PREVIOUS_HIGHLIGHT_M3U_URL:
        return previous_vsc_highlights()
    previous = collect_m3u_playlist(
        "PreviousHighlight",
        PREVIOUS_HIGHLIGHT_M3U_URL,
        "Highlight",
        preserve_group=True,
        allow_non_m3u8=True,
        timeout=45,
        retries=2,
        default_referer_to_playlist=False,
        user_agent=UA,
        preserve_extinf=False,
    )
    channels = previous_vsc_highlights()
    for channel in previous:
        stream_url = clean_text(channel.get("stream_url"))
        lower_url = stream_url.lower()
        if "cdn.24h.com.vn" not in lower_url and "vod.supersport.com" not in lower_url:
            continue
        channel["source"] = "SuperSportHighlight" if "vod.supersport.com" in lower_url else "24hHighlight"
        channel["group"] = "Highlight"
        media_date = highlight_channel_date(channel)
        if media_date:
            channel["event_date"] = media_date
        if "vod.supersport.com" in lower_url and not clean_text(channel.get("referer")):
            channel["referer"] = SUPERSPORT_BASE_URL.rstrip("/") + "/"
        elif not clean_text(channel.get("referer")):
            channel["referer"] = H24_BASE_URL.rstrip("/") + "/"
        channel["skip_event_filter"] = True
        channels.append(channel)
    # Every merge must retain all independent source snapshots, not just the
    # 24h/SuperSport URLs recognised in the previous combined playlist.
    from youtube_highlight_collector import load_channels
    channels.extend(load_channels())
    channels.extend(load_h24_highlight_cache())
    if DASFOOTBALL_M3U.exists():
        try:
            channels.extend(channels_from_dasfootball_m3u_text(
                DASFOOTBALL_M3U.read_text(encoding="utf-8-sig"), "DasFootballCacheLocal"))
        except (OSError, ValueError) as exc:
            log(f"[PreviousHighlight] DasFootball snapshot unavailable: {exc}")
    return filter_recent_highlights(dedupe_and_sort_channels(channels))


def extvlcopt_value(block, option_name):
    prefix = f"#EXTVLCOPT:{option_name}="
    for line in block:
        if clean_text(line).lower().startswith(prefix.lower()):
            return clean_text(line).split("=", 1)[1].strip()
    return ""


def channels_from_dasfootball_m3u_text(text, source_name):
    _header, blocks = split_m3u_text_blocks(text)
    allowed_dates = dasfootball_allowed_highlight_dates()
    channels = []
    for block in blocks:
        title = "DasFootball Highlight"
        logo = ""
        stream_url = ""
        for line in block:
            if line.startswith("#EXTINF"):
                title = clean_highlight_title(line.rsplit(",", 1)[-1].strip() or title)
                logo_match = re.search(r'tvg-logo="([^"]*)"', line)
                logo = clean_text(logo_match.group(1)) if logo_match else ""
            elif line and not line.startswith("#"):
                stream_url = clean_text(line)
        if not is_valid_highlight_url(stream_url):
            continue
        referer = extvlcopt_value(block, "http-referrer") or DASFOOTBALL_BASE_URL.rstrip("/") + "/"
        event_date = dasfootball_date_from_url(referer)
        if event_date and event_date not in allowed_dates:
            continue
        channels.append(
            {
                "source": "DasFootballHighlight",
                "name": title,
                "group": "Highlight | DasFootball",
                "logo": logo,
                "stream_url": stream_url,
                "referer": referer,
                "user_agent": extvlcopt_value(block, "http-user-agent") or UA,
                "event_date": event_date,
                "skip_event_filter": True,
            }
        )
    if channels:
        log(f"[{source_name}] DasFootball cache links: {len(channels)}")
    return channels


def collect_previous_dasfootball_playlist(local_only=False):
    channels = []
    if DASFOOTBALL_M3U.exists():
        try:
            channels.extend(channels_from_dasfootball_m3u_text(DASFOOTBALL_M3U.read_text(encoding="utf-8"), "DasFootballCacheLocal"))
        except Exception as exc:
            log(f"[DasFootballCacheLocal] Error: {exc}")
    if DASFOOTBALL_M3U_URL and not local_only:
        try:
            text = fetch_text(DASFOOTBALL_M3U_URL, headers={"User-Agent": UA}, timeout=35)
            channels.extend(channels_from_dasfootball_m3u_text(text, "DasFootballCacheRemote"))
        except Exception as exc:
            log(f"[DasFootballCacheRemote] Error: {exc}")
    return dedupe_and_sort_channels(channels)


def mysport_allowed_highlight_dates():
    today = datetime.now(TZ_VN).date()
    return {today - timedelta(days=offset) for offset in range(max(0, MYSPORT_HIGHLIGHTS_DAYS_BACK) + 1)}


def mysport_date_from_header(line):
    match = re.match(r"^HL(\d{2})(\d{2})\s*,\s*#genre#", clean_text(line), re.I)
    if not match:
        return None
    today = datetime.now(TZ_VN).date()
    try:
        event_date = datetime(today.year, int(match.group(1)), int(match.group(2)), tzinfo=TZ_VN).date()
    except Exception:
        return None
    if event_date > today + timedelta(days=7):
        try:
            event_date = datetime(today.year - 1, event_date.month, event_date.day, tzinfo=TZ_VN).date()
        except Exception:
            return None
    return event_date


def mysport_clean_title(title):
    title = clean_text(title).strip(" \t,;|-")
    if not title:
        return "MySport Highlight"
    if re.fullmatch(r"[A-Za-z0-9]{2,8}(?:[-_][A-Za-z0-9]{2,8}){1,3}", title):
        title = re.sub(r"[-_]+", " vs ", title)
    title = re.sub(r"\s+", " ", title)
    return clean_highlight_title(title)


def collect_mysport_highlights():
    source = "MySportHighlights"
    if not MYSPORT_HIGHLIGHTS_URL:
        return []

    log(f"[{source}] Fetch custom list")
    try:
        text = fetch_text(MYSPORT_HIGHLIGHTS_URL, headers={"User-Agent": UA}, timeout=45)
    except Exception as exc:
        log(f"[{source}] Error: {exc}")
        return []
    if not text:
        return []

    allowed_dates = mysport_allowed_highlight_dates()
    channels = []
    seen_urls = set()
    current_date = None
    pending_title = ""
    referer = "https://raw.githubusercontent.com/kyp126/TEST-2/"

    def append_channel(raw_title, stream_url):
        nonlocal channels
        stream_url = clean_text(stream_url).strip().rstrip(".,);]")
        if not (is_valid_highlight_url(stream_url) or is_rumble_hls_tar_url(stream_url)):
            return
        if is_hls_init_segment_url(stream_url):
            return
        if stream_url in seen_urls:
            return
        if current_date and current_date not in allowed_dates:
            return
        title = mysport_clean_title(raw_title)
        if current_date:
            title = f"{title}, ngày {current_date.strftime('%d/%m')}"
        seen_urls.add(stream_url)
        channels.append(
            {
                "source": source,
                "name": title,
                "group": "Highlight | MySport",
                "logo": "",
                "stream_url": stream_url,
                "referer": referer,
                "user_agent": UA,
                "event_date": current_date,
                "skip_event_filter": True,
            }
        )

    for raw_line in text.splitlines():
        line = clean_text(raw_line)
        if not line:
            continue
        header_date = mysport_date_from_header(line)
        if header_date:
            current_date = header_date
            pending_title = ""
            continue
        if current_date and current_date not in allowed_dates:
            pending_title = ""
            continue

        if "," in line:
            raw_title, raw_url = line.split(",", 1)
            raw_title = raw_title.strip() or pending_title
            raw_url = raw_url.strip()
            if raw_url.startswith(("http://", "https://")):
                append_channel(raw_title, raw_url)
                pending_title = ""
            elif raw_title:
                pending_title = raw_title
            continue

        if line.startswith(("http://", "https://")):
            append_channel(pending_title, line)
            pending_title = ""
            continue

        pending_title = line

        if len(channels) >= max(1, MYSPORT_HIGHLIGHTS_LIMIT):
            break

    if len(channels) > max(1, MYSPORT_HIGHLIGHTS_LIMIT):
        channels = channels[: max(1, MYSPORT_HIGHLIGHTS_LIMIT)]
    log(f"[{source}] {len(channels)} raw links")
    return channels


def collect_chuoichien():
    source = "ChuoiChienTV"
    site_url = CHUOICHIEN_SITE_URL
    site_ref = CHUOICHIEN_SITE_REF
    api_url = CHUOICHIEN_API_URL
    headers = {
        "Accept": "application/json, */*",
        "Origin": site_url,
        "Referer": site_ref + "/",
    }
    if CHUOICHIEN_TOKEN:
        headers["Authorization"] = f"Bearer {CHUOICHIEN_TOKEN}"

    log(f"[{source}] Fetch API")
    try:
        r = request_get_no_cache(api_url, headers=headers, timeout=20)
        log(f"[{source}] HTTP {r.status_code}")
        if r.status_code == 401:
            log(f"[{source}] Need token: set CHUOICHIEN_TOKEN environment variable")
            return []
        if r.status_code != 200:
            return []
        matches = r.json().get("matches") or []
    except Exception as exc:
        log(f"[{source}] Error: {exc}")
        return []

    channels = []
    for match in matches:
        teams = match.get("teams") or {}
        home = teams.get("home") or {}
        away = teams.get("away") or {}
        home_name = clean_text(home.get("name")) or "Home"
        away_name = clean_text(away.get("name")) or "Away"
        logo = home.get("logo") or away.get("logo") or ""
        league_data = match.get("league") or match.get("tournament") or {}
        if isinstance(league_data, dict):
            league = clean_text(league_data.get("name") or league_data.get("title")) or source
        else:
            league = clean_text(league_data) or source
        event_datetime = parse_iso_to_ict_datetime(match.get("matchTime"))
        event_date = event_datetime.date() if event_datetime else parse_iso_to_ict_date(match.get("matchTime"))
        time_label = parse_iso_to_ict(match.get("matchTime"), "%Hh%M")

        for blv in match.get("blvs") or []:
            blv_name = clean_text(blv.get("name") or blv.get("nickname")) or "BLV"
            for stream in blv.get("streams") or []:
                stream_url = clean_text(stream.get("url"))
                if not stream_url:
                    continue
                quality = clean_text(stream.get("label") or stream.get("name") or stream.get("quality")) or "HD"
                channels.append(
                    {
                        "source": source,
                        "name": f"[{time_label}] {home_name} vs {away_name} | BLV: {blv_name} [{quality}]",
                        "group": "Chu\u1ed1i chi\u00ean",
                        "logo": logo,
                        "stream_url": stream_url,
                        "referer": site_ref + "/",
                        "user_agent": UA,
                        "event_date": event_date,
                        "event_datetime": event_datetime,
                    }
                )
    log(f"[{source}] {len(channels)} links")
    return channels


def collect_bonglau():
    source = "BongLauTV"
    headers = {
        "Accept": "application/json, */*",
        "Origin": BONG_LAU_SITE_URL.rstrip("/"),
        "Referer": BONG_LAU_REFERER,
    }

    log(f"[{source}] Fetch API")
    try:
        r = request_get_no_cache(BONG_LAU_API_URL, headers=headers, timeout=20)
        log(f"[{source}] HTTP {r.status_code}")
        if r.status_code != 200:
            return []
        matches = r.json().get("matches") or []
    except Exception as exc:
        log(f"[{source}] Error: {exc}")
        return []

    channels = []
    for match in matches:
        teams = match.get("teams") or {}
        home = teams.get("home") or {}
        away = teams.get("away") or {}
        home_name = clean_text(home.get("name")) or "Home"
        away_name = clean_text(away.get("name")) or "Away"
        logo = home.get("logo") or away.get("logo") or ""
        event_datetime = parse_iso_to_ict_datetime(match.get("matchTime"))
        event_date = event_datetime.date() if event_datetime else parse_iso_to_ict_date(match.get("matchTime"))
        time_label = parse_iso_to_ict(match.get("matchTime"), "%Hh%M")
        blvs = match.get("blvs_bonglau") or match.get("blvs") or []

        for blv in blvs:
            blv_name = clean_text(blv.get("name") or blv.get("nickname")) or "BLV"
            for stream in blv.get("streams") or []:
                stream_url = clean_text(stream.get("url"))
                if not stream_url:
                    continue
                quality = clean_text(stream.get("label") or stream.get("name") or stream.get("quality")) or "HD"
                channels.append(
                    {
                        "source": source,
                        "name": f"[{time_label}] {home_name} vs {away_name} | BLV: {blv_name} [{quality}]",
                        "group": "Bong Lau TV",
                        "logo": logo,
                        "stream_url": stream_url,
                        "referer": BONG_LAU_REFERER,
                        "user_agent": UA,
                        "event_date": event_date,
                        "event_datetime": event_datetime,
                    }
                )
    log(f"[{source}] {len(channels)} links")
    return channels


def parse_jsonp(text, callback_name):
    pattern = rf"\s*{re.escape(callback_name)}\((.*)\)\s*;?\s*$"
    match = re.match(pattern, text or "", re.S)
    if not match:
        return {}
    try:
        return json.loads(match.group(1))
    except Exception:
        return {}


def socolive_time_label(match_time):
    try:
        timestamp = int(match_time)
        if timestamp > 10_000_000_000:
            timestamp = timestamp / 1000
        return datetime.fromtimestamp(timestamp, TZ_VN).strftime("%H:%M %d/%m")
    except Exception:
        return ""


def collect_socolive():
    source = "SocoliveTV"
    timestamp = int(time.time())
    api_url = SOCOLIVE_API_URL % timestamp if "%d" in SOCOLIVE_API_URL else SOCOLIVE_API_URL
    headers = {
        "Accept": "application/json,text/plain,*/*",
        "Referer": SOCOLIVE_REFERER,
        "Origin": SOCOLIVE_REFERER.rstrip("/"),
    }
    log(f"[{source}] Fetch matches")
    try:
        text = fetch_text(api_url, headers=headers, timeout=30)
    except Exception as exc:
        log(f"[{source}] Error: {exc}")
        return []
    data = parse_jsonp(text, "matches")
    matches_data = (data.get("data") or {}) if isinstance(data, dict) else {}
    matches = []
    if isinstance(matches_data, dict):
        for items in matches_data.values():
            if isinstance(items, list):
                matches.extend(items)
    elif isinstance(matches_data, list):
        matches = matches_data

    channels = []
    room_candidates = []
    seen_candidate_rooms = set()
    seen_urls = set()
    for match in matches[: max(1, SOCOLIVE_LIMIT)]:
        home_name = clean_text(match.get("hostName"))
        guest_name = clean_text(match.get("guestName"))
        title = clean_text(f"{home_name} vs {guest_name}") if home_name and guest_name else home_name or guest_name
        league = clean_text(match.get("subCateName") or match.get("categoryName")) or "Socolive TV"
        logo = clean_text(match.get("hostIcon") or match.get("guestIcon") or match.get("categoryIcon"))
        event_datetime = parse_epoch_to_ict_datetime(match.get("matchTime"))
        event_date = event_datetime.date() if event_datetime else parse_epoch_to_ict_date(match.get("matchTime"))
        time_label = socolive_time_label(match.get("matchTime"))
        anchors = match.get("anchors") or []
        for anchor_item in anchors:
            anchor_info = anchor_item.get("anchor") or {}
            room_num = clean_text(anchor_info.get("roomNum") or anchor_item.get("uid"))
            if not room_num or room_num in seen_candidate_rooms:
                continue
            seen_candidate_rooms.add(room_num)
            room_candidates.append(
                {
                    "room_num": room_num,
                    "title": title,
                    "league": league,
                    "logo": logo,
                    "time_label": time_label,
                    "event_date": event_date,
                    "event_datetime": event_datetime,
                    "blv_name": clean_text(anchor_item.get("nickName")),
                }
            )

    live_rooms_url = SOCOLIVE_LIVE_ROOMS_URL % int(time.time()) if "%d" in SOCOLIVE_LIVE_ROOMS_URL else SOCOLIVE_LIVE_ROOMS_URL
    try:
        live_rooms_text = fetch_text(live_rooms_url, headers=headers, timeout=30)
        live_rooms_data = parse_jsonp(live_rooms_text, "all_live_rooms")
    except Exception:
        live_rooms_data = {}
    live_rooms_root = (live_rooms_data.get("data") or {}) if isinstance(live_rooms_data, dict) else {}
    live_room_count = 0
    if isinstance(live_rooms_root, dict):
        for rooms in live_rooms_root.values():
            if not isinstance(rooms, list):
                continue
            for room in rooms:
                room_num = clean_text(room.get("roomNum"))
                if not room_num or room_num in seen_candidate_rooms:
                    continue
                seen_candidate_rooms.add(room_num)
                live_room_count += 1
                room_candidates.append(
                    {
                        "room_num": room_num,
                        "title": clean_text(room.get("title") or room.get("detail") or room.get("notice")),
                        "league": clean_text(room.get("title")).split(":", 1)[0] if ":" in clean_text(room.get("title")) else "Socolive TV",
                        "logo": clean_text(room.get("cover") or room.get("customCoverUrl")),
                        "time_label": "",
                        "event_date": None,
                        "event_datetime": None,
                        "blv_name": clean_text((room.get("anchor") or {}).get("nickName") or room.get("detail")),
                    }
                )
                if live_room_count >= max(0, SOCOLIVE_LIVE_ROOM_LIMIT):
                    break
            if live_room_count >= max(0, SOCOLIVE_LIVE_ROOM_LIMIT):
                break

    for candidate in room_candidates:
        room_num = candidate["room_num"]
        detail_url = SOCOLIVE_MATCH_URL % (room_num, int(time.time())) if "%s" in SOCOLIVE_MATCH_URL else SOCOLIVE_MATCH_URL
        try:
            detail_text = fetch_text(detail_url, headers=headers, timeout=20)
        except Exception:
            continue
        detail = parse_jsonp(detail_text, "detail")
        detail_data = (detail.get("data") or {}) if isinstance(detail, dict) else {}
        room = detail_data.get("room") or {}
        stream_data = detail_data.get("stream") or {}
        blv_name = clean_text(candidate.get("blv_name") or (room.get("anchor") or {}).get("nickName") or room.get("detail"))
        title = clean_text(candidate.get("title") or room.get("title") or source)
        league = clean_text(candidate.get("league") or "Socolive TV")
        logo = clean_text(candidate.get("logo") or room.get("cover") or room.get("customCoverUrl"))
        time_label = clean_text(candidate.get("time_label"))
        event_date = candidate.get("event_date")
        event_datetime = candidate.get("event_datetime")
        stream_pairs = [
            ("SD M3U8", stream_data.get("m3u8")),
            ("HD M3U8", stream_data.get("hdM3u8")),
            ("SD FLV", stream_data.get("flv")),
            ("HD FLV", stream_data.get("hdFlv")),
        ]
        for quality, stream_url in stream_pairs:
            stream_url = clean_text(stream_url)
            seen_key = source_stream_seen_key(source, stream_url, room_num, title, blv_name, quality, event_datetime)
            if not is_valid_stream_url(stream_url) or seen_key in seen_urls:
                continue
            seen_urls.add(seen_key)
            name_bits = []
            if time_label:
                name_bits.append(f"[{time_label}]")
            name_bits.append(title or source)
            if blv_name:
                name_bits.append(f"| BLV: {blv_name}")
            name_bits.append(f"[{quality}]")
            channels.append(
                {
                    "source": source,
                    "name": " ".join(name_bits),
                    "group": f"Socolive TV | {league}",
                    "logo": logo,
                    "stream_url": stream_url,
                    "referer": SOCOLIVE_REFERER,
                    "user_agent": FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA,
                    "event_date": event_date,
                    "event_datetime": event_datetime,
                }
            )

    log(f"[{source}] {len(channels)} raw links")
    return channels


def collect_cuonghehe():
    source = "CuongHeHe"
    channels = collect_m3u_playlist(
        source,
        CUONGHEHE_M3U_URL,
        "CuongHeHe",
        referer="",
        preserve_group=True,
        allow_non_m3u8=True,
        timeout=60,
        retries=3,
        default_referer_to_playlist=False,
        user_agent="",
        preserve_extinf=True,
    )
    selected = []
    sport_group_key = "thethaoquocte"
    for channel in channels:
        name = clean_text(channel.get("name"))
        group = clean_text(channel.get("group"))
        if "4k" in name.lower() or group_key(group) == sport_group_key:
            selected.append(channel)
    log(f"[{source}] {len(selected)} selected links")
    return selected


def collect_tt1_4k():
    source = "CuongHeHe4K"
    path = TT1_4K_M3U_PATH
    if not path.exists():
        log(f"[{source}] Skipped: {path} not found")
        return []

    channels = []
    seen_urls = set()
    current = {"title": "4K", "logo": ""}
    for raw_line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF"):
            current = parse_extinf(line)
            continue
        if line.startswith("http") and is_supported_playlist_url(line, allow_non_m3u8=True):
            if line in seen_urls:
                continue
            seen_urls.add(line)
            title = remove_icons(current.get("title") or "4K")
            title = re.sub(r"#+", "", title)
            title = re.sub(r"\s+", " ", title).strip(" -|")
            if not title.lower().startswith("4k"):
                title = f"4K | {title}"
            title_key = title.lower()
            if TT1_4K_ALLOWED_PREFIXES and not title_key.startswith(TT1_4K_ALLOWED_PREFIXES):
                continue
            title = re.sub(r"^4K\s*\|\s*(?:UK|VIP)\s*-\s*", "", title, flags=re.I)
            channels.append(
                {
                    "source": source,
                    "name": title,
                    "group": "4K",
                    "logo": current.get("logo", ""),
                    "stream_url": line,
                    "referer": "",
                    "user_agent": "",
                    "preserve_group_exact": True,
                }
            )

    log(f"[{source}] {len(channels)} raw links")
    return channels


VMTTV_VTV_CACHE_FIELDS = (
    "source",
    "name",
    "group",
    "logo",
    "stream_url",
    "referer",
    "user_agent",
    "preserve_group_exact",
    "skip_event_filter",
)


VTV_CHANNEL_NAME_KEYS = {
    "vtv1",
    "vtv2",
    "vtv3",
    "vtv4",
    "vtv5",
    "vtv6",
    "vtv7",
    "vtv8",
    "vtv9",
    "vtv10",
    "vtv5taynambo",
    "vtv5taynguyen",
    "vietnamtoday",
}


def is_wanted_vtv_channel(channel):
    name_key = compact_text_key(channel.get("name"))
    stream_url = clean_text(channel.get("stream_url")).lower()
    if ".mpd" in stream_url:
        return False
    return name_key in VTV_CHANNEL_NAME_KEYS or name_key == "vietnamtodayhd"


def load_vmttv_vtv_cache():
    try:
        payload = json.loads(VMTTV_VTV_CACHE.read_text(encoding="utf-8"))
    except Exception as exc:
        log(f"[VMTTV] VTV cache unavailable: {exc}")
        return []
    rows = payload.get("channels") if isinstance(payload, dict) else None
    if not isinstance(rows, list):
        return []
    channels = []
    for row in rows:
        if not isinstance(row, dict):
            continue
        stream_url = clean_text(row.get("stream_url"))
        if not stream_url:
            continue
        channel = {field: row.get(field, "") for field in VMTTV_VTV_CACHE_FIELDS}
        channel["source"] = row.get("source") or "VTV"
        channel["group"] = row.get("group") or "VTV"
        channel["stream_url"] = stream_url
        channel["skip_event_filter"] = True
        channels.append(channel)
    return channels


def save_vmttv_vtv_cache(channels):
    rows = []
    for channel in channels:
        row = {field: channel.get(field, "") for field in VMTTV_VTV_CACHE_FIELDS}
        row["source"] = channel.get("source") or "VTV"
        row["group"] = channel.get("group") or "VTV"
        row["skip_event_filter"] = True
        rows.append(row)
    try:
        existing_payload = json.loads(VMTTV_VTV_CACHE.read_text(encoding="utf-8"))
        if isinstance(existing_payload, dict) and existing_payload.get("channels") == rows:
            return False
    except Exception:
        pass
    payload = {
        "source": f"{VIETNG_VTV_M3U_URL} + {BACBENNY_FILM4K_URL}",
        "updated": now_ict(),
        "channels": rows,
    }
    temporary_path = VMTTV_VTV_CACHE.with_suffix(".json.tmp")
    temporary_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary_path.replace(VMTTV_VTV_CACHE)
    return True


def collect_vtvgo_fast():
    base = "https://fast-origin-stg.next.vtvdigital.vn/playout/releases/go-20261013/channels/"
    logos = "https://vtvgo-next-assets.vtvdigital.vn/prod/images/channel/20261022/2026102204/"
    entries = (
        ("thieu-nhi", "Thiếu nhi", "auto-thieu-nhi", "af4a5db5-15f7-4c91-92db-025d79003d06-VTVgo-Thieu-Nhi-150x90.png"),
        ("phim-truyen", "Phim truyện", "auto-phim-truyen", "fda07157-8a3c-40b1-9dd7-4af2b3f3b2bc-VTVgo-Phim-VFC150x90.png"),
        ("game-show", "Game show", "auto-game-show", "3f9b4d58-6f86-4039-8584-98692e58fbc2-VTVgo-Gameshow.png"),
        ("tai-lieu", "Tài liệu", "auto-phim-tai-lieu", "083b12e1-ce64-4528-8933-725937595083-VTVgo-Phim-Tai-Lieu150x90.png"),
        ("ca-nhac", "Ca nhạc", "auto-ca-nhac", "ed4d3183-73e6-4bc3-89fa-ef4a25ae3e8b-VTVgo-Ca-Nhac150x90.png"),
        ("du-lich", "Du Lịch", "auto-du-lich-kham-pha", "4e47748f-603e-45d4-bc71-dad990260d72-VTVgo-Du-Lich150x90.png"),
        ("suc-khoe-nguoi-gia", "Sức Khỏe", "auto-suc-khoe-nguoi-gia", "93767f11-7633-4ca8-aa46-83a99688e141-VTVgo-Suc-Khoe150x90.png"),
    )
    channels = []
    for channel_id, label, slug, logo in entries:
        name = f"VTVgo - {label}"
        image = logos + logo
        channels.append({
            "source": "VTVgo", "group": "VTV", "name": name,
            "stream_url": base + slug + "/master.m3u8", "logo": image,
            "referer": "", "user_agent": "", "skip_event_filter": True,
            "preserve_extinf": True,
            "raw_extinf": f'#EXTINF:-1 tvg-id="vtvgo-fast-{channel_id}" tvg-name="{name}" tvg-logo="{image}" group-title="VTV",{name}',
        })
    return channels


BACBENNY_FILM4K_URL = "https://raw.githubusercontent.com/Bacbenny/dekiki/refs/heads/main/film4k.m3u"
VIETNG_VTV_M3U_URL = "https://raw.githubusercontent.com/vietng228/m3u/refs/heads/main/new.m3u"
TLCAB_VTV_M3U_URL = "https://raw.githubusercontent.com/cuncon150413-cmd/tl-ottiptv/refs/heads/main/vipTLCAB.m3u"


def tv_playlist_is_hls(channel):
    url = channel.get("stream_url", "")
    if ".mpd" in url.lower():
        return False
    try:
        with requests.get(url, timeout=15, stream=True) as response:
            response.raise_for_status()
            prefix = next(response.iter_content(4096), b"")
            return b"#EXTM3U" in prefix and ".mpd" not in response.url.lower()
    except Exception as exc:
        log(f"[TV360] Skip unverified {channel.get('name')}: {exc}")
        return False


def collect_tlcab_extras():
    rows = collect_m3u_playlist("TLCabExtras", TLCAB_VTV_M3U_URL, "TLCab",
                                preserve_group=True, allow_non_m3u8=True,
                                default_referer_to_playlist=False, user_agent="")
    result = []
    for row in rows:
        group = compact_text_key(row.get("group"))
        if group == "fptplayudp":
            row["group"] = "Sự kiện FPT Play"
        elif group == "vtvcab" and compact_text_key(row["name"]) in {"onfootball", "onsportsnews"}:
            row["group"] = "VTV"
        else:
            continue
        row.update(skip_event_filter=True, preserve_extinf=False, preserve_group_exact=True)
        result.append(row)
    return result


def collect_tv360_events():
    channels = collect_m3u_playlist(
        "BacbennyTV360", BACBENNY_FILM4K_URL, "Sự Kiện TV360",
        preserve_group=True, allow_non_m3u8=True,
        allowed_groups=("su kien tv360",), default_referer_to_playlist=False,
        user_agent="", preserve_extinf=False,
    )
    result = []
    with ThreadPoolExecutor(max_workers=8) as pool:
        for channel, is_hls in zip(channels, pool.map(tv_playlist_is_hls, channels)):
            if is_hls:
                channel.update(group="Sự Kiện TV360", skip_event_filter=True,
                               preserve_group_exact=True)
                result.append(channel)
    return result


def assign_vtv_role(channel):
    name = clean_text(channel.get("name"))
    if channel.get("group") == "VTV backup" or re.match(r"^VTV\s*(?:10|[1-9])\b", name, re.I) or compact_text_key(name) in {"onfootball", "onsports", "onsportsnews"}:
        channel["group"] = "VTV"
    return channel


def collect_vtv_backup():
    url = "https://raw.githubusercontent.com/minhtienth15/mynote/dfb3bfff35977f2f4bf0bd4126e099398607b283/a1x.m3u"
    cache = BASE_DIR / "vtv_backup_cache.json"
    rows = collect_m3u_playlist(
        "VTVBackup", url, "VTV backup", preserve_group=True,
        allowed_groups=["VTV"], default_referer_to_playlist=False,
        user_agent="", timeout=30, retries=2,
    )
    rows = [row for row in rows if group_key(row.get("group")) == "vtv" and is_hls_url(row.get("stream_url", ""))]
    for row in rows:
        row.update(group="VTV backup", skip_event_filter=True)
    if rows:
        save_source_cache(cache, rows, url)
        return rows
    return load_source_cache(cache, "VTVBackup", "VTV backup")


def collect_vtv_channels():
    source = "VTV"
    channels = []
    seen_names = set()
    seen_urls = set()

    def append_from(source_name, playlist_url, suffix="", whole_vtv_group=False):
        parsed = collect_m3u_playlist(
            source_name,
            playlist_url,
            "VTV",
            preserve_group=True,
            allow_non_m3u8=True,
            timeout=60,
            retries=3,
            allowed_groups=None,
            default_referer_to_playlist=False,
            user_agent="",
            preserve_extinf=False,
        )
        added = 0
        for channel in parsed:
            if whole_vtv_group:
                if group_key(channel.get("group")) != "vtv" or ".mpd" in channel.get("stream_url", "").lower():
                    continue
                if re.match(r"^VTV\s*(?:10|[1-9])\b", clean_text(channel.get("name")), re.I):
                    continue
            elif not is_wanted_vtv_channel(channel):
                continue
            if compact_text_key(channel.get("name")) == "vietnamtodayhd":
                channel["name"] = "Vietnam Today"
            channel["name"] = clean_text(channel["name"]) + suffix
            name_key = compact_text_key(channel.get("name"))
            stream_key = clean_text(channel.get("stream_url")).lower()
            if name_key in seen_names or (not whole_vtv_group and stream_key in seen_urls):
                continue
            seen_names.add(name_key)
            seen_urls.add(stream_key)
            channel["source"] = source
            channel["group"] = "VTV"
            channel["referer"] = ""
            channel["user_agent"] = ""
            channel["raw_options"] = []
            channel["preserve_extinf"] = False
            channel["skip_event_filter"] = True
            channels.append(channel)
            added += 1
        log(f"[{source}] {source_name} VTV selected: {added}")

    append_from("VietngVTV", VIETNG_VTV_M3U_URL)
    append_from("TLCabVTV", TLCAB_VTV_M3U_URL, "-1", whole_vtv_group=True)

    for channel in channels:
        assign_vtv_role(channel)

    if len(channels) >= max(1, VMTTV_VTV_MIN_GOOD_COUNT):
        cache_changed = save_vmttv_vtv_cache(channels)
        action = "updated" if cache_changed else "unchanged"
        log(f"[{source}] VTV cache {action}: {len(channels)} channels")
        return channels

    cached_vtv = [c for c in load_vmttv_vtv_cache()
                  if ".mpd" not in c.get("stream_url", "").lower()
                  and any(host in c.get("stream_url", "") for host in
                          (".vtvdigital.vn/", "vips-livecdn.fptplay.net/", "live.fptplay53.net/",
                           "ctrl.laotv.la/"))]
    if cached_vtv:
        log(f"[{source}] Incomplete VTV response ({len(channels)}); keep cache ({len(cached_vtv)})")
        return cached_vtv
    log(f"[{source}] Incomplete VTV response ({len(channels)}) and no cache")
    return channels


def collect_vmttv():
    source = "VMTTV"
    channels = collect_m3u_playlist(
        source,
        VMTTV_M3U_URL,
        "VMTTV",
        referer="https://github.com/vuminhthanh12/vuminhthanh12",
        preserve_group=True,
        allow_non_m3u8=True,
        timeout=60,
        retries=3,
        allowed_groups=("su kien vtvprime",),
    )
    event_group_keys = {"sukienvtvprime"}
    for channel in channels:
        channel_group_key = group_key(channel.get("group"))
        if channel_group_key in event_group_keys:
            channel["group"] = "Sự kiện"
            channel["skip_event_filter"] = True

    return channels


def collect_mytv_fpt_events():
    source = "MyTVFPTEvents"
    primary_channels = collect_m3u_playlist(
        source,
        MYTV_FPT_EVENTS_M3U_URL,
        source,
        preserve_group=True,
        allow_non_m3u8=True,
        timeout=60,
        retries=3,
        allowed_groups=("su kien fpt play",),
        default_referer_to_playlist=False,
        user_agent="",
        preserve_extinf=True,
    )

    supplement_channels = collect_m3u_playlist(
        source,
        LKVN_FPT_EVENTS_M3U_URL,
        source,
        preserve_group=True,
        allow_non_m3u8=True,
        timeout=60,
        retries=3,
        allowed_groups=("su kien",),
        default_referer_to_playlist=False,
        user_agent="",
        preserve_extinf=True,
    )

    channels = []
    seen_urls = set()
    for channel in primary_channels + supplement_channels:
        name_key = text_key(channel.get("name"))
        stream_key = clean_text(channel.get("stream_url")).lower()
        is_fpt_event = (
            "fpt" in name_key
            or "/live/media/event-" in stream_key
            or "/live/media/su-kien-" in stream_key
        )
        if not is_fpt_event:
            continue
        if stream_key in seen_urls:
            continue
        seen_urls.add(stream_key)
        channel["source"] = source
        channel["group"] = source
        channel["skip_event_filter"] = True
        channels.append(channel)
    return channels


def collect_thethaocoban():
    return collect_thethaocoban_reference_sources(preserve_extinf=True, preserve_group_exact=True)


THETHAOCOBAN_REFERENCE_CACHE = None


def discover_vanlinh_reference_urls():
    urls = [VANLINH_CHANNELS_JSON_URL, VANLINH_ALL_JSON_URL, VANLINH_SPORT_M3U_URL]
    try:
        page = fetch_text(VANLINH_LIST_URL, headers={"User-Agent": UA}, timeout=25)
        discovered = re.findall(r'https?://[^"\'<>\s]+\.(?:json|m3u)(?:\?[^"\'<>\s]*)?', page, re.I)
        discovered = [
            url for url in discovered
            if any(marker in url.lower() for marker in ("channels.json", "tonghop.json", "/tv.m3u", "sports-highfly.m3u"))
        ]
        urls = discovered + urls
    except Exception as exc:
        log(f"[TheThaoCoBanReference] VanLinh discovery error: {exc}")
    unique = []
    seen = set()
    for url in urls:
        url = html.unescape(clean_text(url).replace("\\/", "/"))
        if not url or url in seen:
            continue
        seen.add(url)
        unique.append(url)
    return unique


def collect_vanlinh_grouped_json(source, url):
    data = fetch_json_no_cache(url, headers={"Accept": "application/json, */*", "Referer": VANLINH_LIST_URL})
    channels = []
    for group in (data.get("groups") if isinstance(data, dict) else []) or []:
        group_name = clean_text(group.get("name")) or "TheThaoCoBan"
        for channel in group.get("channels") or []:
            title = clean_text(channel.get("name")) or group_name
            logo = ((channel.get("image") or {}).get("url")) or ""
            for stream_name, stream_url in iter_grouped_stream_links(channel):
                if not (is_valid_xoilacz_stream_url(stream_url) or is_valid_stream_url(stream_url)):
                    continue
                channels.append(
                    {
                        "source": source,
                        "name": f"{title} | {stream_name}",
                        "group": group_name,
                        "logo": logo,
                        "stream_url": stream_url,
                        "referer": "",
                        "user_agent": "",
                    }
                )
    return channels


def collect_thethaocoban_reference_sources(preserve_extinf=False, preserve_group_exact=False):
    channels = []
    for url in discover_vanlinh_reference_urls():
        try:
            if urlparse(url).path.lower().endswith(".json"):
                batch = collect_vanlinh_grouped_json("TheThaoCoBanReference", url)
            else:
                batch = collect_m3u_playlist(
                    "TheThaoCoBanReference",
                    url,
                    "TheThaoCoBan",
                    preserve_group=True,
                    allow_non_m3u8=True,
                    timeout=45,
                    retries=2,
                    default_referer_to_playlist=False,
                    user_agent="",
                    preserve_extinf=preserve_extinf,
                    preserve_group_exact=preserve_group_exact,
                )
            channels.extend(batch)
        except Exception as exc:
            log(f"[TheThaoCoBanReference] Skip {url}: {exc}")
    unique = []
    seen = set()
    for channel in channels:
        key = (group_key(channel.get("group")), tokenless_stream_key(channel.get("stream_url")))
        if not key[1] or key in seen:
            continue
        seen.add(key)
        unique.append(channel)
    log(f"[TheThaoCoBanReference] VanLinh current sources: {len(unique)} links")
    return unique


def write_vanlinh_sport_reference():
    channels = collect_thethaocoban_reference_sources(
        preserve_extinf=True,
        preserve_group_exact=True,
    )
    channels = dedupe_and_sort_channels(channels)
    write_m3u(VANLINH_SPORT_M3U, channels)
    log(f"[VanLinhReference] Wrote {len(channels)} links to {VANLINH_SPORT_M3U.name}")
    return len(channels)


def get_thethaocoban_reference_channels():
    global THETHAOCOBAN_REFERENCE_CACHE
    if THETHAOCOBAN_REFERENCE_CACHE is None:
        THETHAOCOBAN_REFERENCE_CACHE = collect_thethaocoban_reference_sources()
    return list(THETHAOCOBAN_REFERENCE_CACHE)


def thethaocoban_fallback_referer(target_source, stream_url):
    if target_source == "XoiLacZ":
        return xoilacz_stream_referer(stream_url)
    if target_source == "PhaoHoaTV":
        return PHAOHOA_API_BASE.rstrip("/") + "/"
    if target_source == "KhanDaiA":
        return KHANDAIA_FRONTEND_URL.rstrip("/") + "/"
    return ""


def collect_thethaocoban_source_fallback(
    target_source,
    target_group,
    allowed_groups,
    host_keywords=(),
    name_keywords=(),
    seen_urls=None,
):
    if not THETHAOCOBAN_SOURCE_FALLBACK:
        return []
    seen_urls = seen_urls if seen_urls is not None else set()
    channels = []
    for channel in get_thethaocoban_reference_channels():
        group = channel.get("group")
        stream_url = clean_text(channel.get("stream_url"))
        stream_key = stream_url.lower()
        name_key = group_key(channel.get("name"))
        group_ok = group_matches_any(group, allowed_groups) if allowed_groups else True
        host_ok = any(keyword in stream_key for keyword in host_keywords) if host_keywords else True
        name_ok = any(group_key(keyword) in name_key for keyword in name_keywords) if name_keywords else True
        has_any_filter = bool(allowed_groups or host_keywords or name_keywords)
        if has_any_filter and not (
            (bool(allowed_groups) and group_ok)
            or (bool(host_keywords) and host_ok)
            or (bool(name_keywords) and name_ok)
        ):
            continue
        seen_key = source_stream_seen_key(target_source, stream_url, channel.get("name"))
        if seen_key in seen_urls:
            continue
        seen_urls.add(seen_key)
        item = dict(channel)
        item.update(
            {
                "source": target_source,
                "group": target_group,
                "referer": thethaocoban_fallback_referer(target_source, stream_url),
                "user_agent": FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA,
                "raw_extinf": "",
                "raw_options": [],
                "preserve_extinf": False,
                "preserve_group_exact": False,
            }
        )
        channels.append(item)
    if channels:
        log(f"[{target_source}] TheThaoCoBan fallback {len(channels)} raw links")
    return channels


TTCB_SUPPLEMENT_RULES = [
    {
        "source": "GioVang",
        "group": "Gi\u1edd V\u00e0ng TV",
        "allowed_groups": ("gio vang", "giờ vàng"),
        "min_links": TTCB_SUPPLEMENT_MIN_LINKS,
    },
    {
        "source": "KhanDaiA",
        "group": "Khandai",
        "allowed_groups": ("khan dai", "khán đài", "khandaia", "khandai"),
        "host_keywords": ("phaohoa.live",),
        "min_links": KHANDAIA_TTCB_MIN_LINKS,
    },
    {
        "source": "XoiLacZ",
        "group": "X\u00f4i L\u1ea1c Z TV",
        "allowed_groups": ("xoi lac", "xôi lạc"),
        "min_links": TTCB_SUPPLEMENT_MIN_LINKS,
    },
    {
        "source": "GaVang",
        "group": "G\u00e0 V\u00e0ng",
        "allowed_groups": ("ga vang", "gà vàng", "ga vang tv", "gà vàng tv", "ga vang 33", "gà vàng 33"),
        "host_keywords": ("live2.zktsva.app",),
        "name_keywords": ("ga sieu", "ga o long"),
        "min_links": TTCB_SUPPLEMENT_MIN_LINKS,
    },
    {
        "source": "S8TV",
        "group": "S8 TV",
        "allowed_groups": ("s8 tv", "s8tv"),
        "min_links": TTCB_SUPPLEMENT_MIN_LINKS,
    },
    {
        "source": "SaoKeTV",
        "group": "Sao K\u00ea TV",
        "allowed_groups": ("sao ke", "sao kê"),
        "min_links": TTCB_SUPPLEMENT_MIN_LINKS,
    },
]


def supplement_from_thethaocoban_if_needed(channels, per_source_counts):
    if not THETHAOCOBAN_SOURCE_FALLBACK:
        return []
    supplements = []
    seen_urls = {stream_dedupe_key(channel) for channel in channels if clean_text(channel.get("stream_url"))}
    for rule in TTCB_SUPPLEMENT_RULES:
        source = rule["source"]
        group = rule["group"]
        current_count = sum(
            1
            for channel in channels
            if clean_text(channel.get("source")) == source or group_key(output_group(channel)) == group_key(group)
        )
        min_links = int(rule.get("min_links") or 0)
        if current_count >= min_links:
            continue
        extra = collect_thethaocoban_source_fallback(
            source,
            group,
            rule.get("allowed_groups") or (),
            host_keywords=rule.get("host_keywords") or (),
            name_keywords=rule.get("name_keywords") or (),
            seen_urls=seen_urls,
        )
        if not extra:
            continue
        extra = filter_current_and_future_events(verify_live_channels(extra))
        if not extra:
            continue
        supplements.extend(extra)
        per_source_counts[f"{source}TTCB"] = len(extra)
        log(f"[{source}] Supplemented from TheThaoCoBan: current={current_count}, add={len(extra)}")
    return supplements


def supplement_missing_flv_from_thethaocoban(channels, per_source_counts):
    if not THETHAOCOBAN_SOURCE_FALLBACK:
        return []
    existing_urls = {
        clean_text(channel.get("stream_url")).lower()
        for channel in channels
        if clean_text(channel.get("stream_url"))
    }
    extras = []
    for channel in get_thethaocoban_reference_channels():
        stream_url = clean_text(channel.get("stream_url"))
        stream_key = stream_url.lower()
        if not is_flv_url(stream_url) or stream_key in existing_urls:
            continue
        existing_urls.add(stream_key)
        item = dict(channel)
        item.update(
            {
                "source": "TheThaoCoBanFLV",
                "group": FLV_OTT_GROUP,
                "referer": xoilacz_stream_referer(stream_url),
                "user_agent": FLV_OTT_USER_AGENT,
                "raw_extinf": "",
                "raw_options": [],
                "preserve_extinf": False,
                "preserve_group_exact": False,
                "skip_event_filter": True,
            }
        )
        extras.append(item)
    if extras:
        per_source_counts["TheThaoCoBanFLV"] = len(extras)
        log(f"[TheThaoCoBanFLV] Added missing FLV links: {len(extras)}")
    return extras


def collect_cloudok_premier_league():
    return collect_m3u_playlist(
        "CloudOKPremierLeague",
        CLOUDOK_M3U_URL,
        "PREMIER LEAGUE",
        preserve_group=True,
        allow_non_m3u8=True,
        timeout=60,
        retries=3,
        allowed_groups=("premier league",),
        default_referer_to_playlist=False,
        user_agent="",
        preserve_extinf=True,
        request_headers={
            "Accept": "text/plain,application/octet-stream,*/*",
            "Cache-Control": "no-cache",
            "X-Auth-Token": CLOUDOK_AUTH_TOKEN,
        },
    )


_THTT_GROUP_CACHE = None


_empty_reference = None


def collect_empty_reference(group_names, source, output_group):
    global _empty_reference
    if _empty_reference is None:
        _empty_reference = collect_m3u_playlist(
            "SportsReference", "https://raw.githubusercontent.com/emptynguyenvnm-gif/iptv-playlist/main/playlist.m3u",
            "Reference", preserve_group=True, allow_non_m3u8=True, timeout=12, retries=1,
            default_referer_to_playlist=False, user_agent="")
    allowed = {text_key(group) for group in group_names}
    return filter_current_and_future_events([
        dict(row, source=source, group=output_group) for row in _empty_reference or []
        if text_key(row.get("group")) in allowed
        and (is_hls_url(row["stream_url"]) or is_flv_url(row["stream_url"]))])


def collect_thtt_group(source, group_names, output_group):
    global _THTT_GROUP_CACHE
    if _THTT_GROUP_CACHE is None:
        _THTT_GROUP_CACHE = collect_m3u_playlist(
            "THTTReference",
            THTT_M3U_URL,
            "THTT",
            preserve_group=True,
            allow_non_m3u8=True,
            timeout=45,
            retries=2,
            default_referer_to_playlist=False,
            user_agent="",
            preserve_extinf=False,
            preserve_group_exact=False,
        )
    allowed = {text_key(value) for value in group_names}
    channels = []
    for item in _THTT_GROUP_CACHE or []:
        if text_key(item.get("group")) not in allowed:
            continue
        channel = dict(item)
        channel["source"] = source
        channel["group"] = output_group
        channels.append(channel)
    return dedupe_and_sort_channels(channels + collect_empty_reference(group_names, source, output_group))


def collect_saoketv():
    source = "SaoKeTV"
    schedule_channels = collect_thtt_group(source, ("Sao Kê TV", "Sao Ke TV"), "Sao Kê TV")
    home_url = ""
    html_text = ""
    for candidate in (SAOKETV_DISCOVERY_URL, SAOKETV_BASE_URL):
        try:
            response = request_get(
                candidate,
                headers={"Accept": "text/html,application/xhtml+xml,*/*;q=0.9"},
                timeout=20,
            )
            if response.status_code != 200:
                continue
            html_text = response.text
            home_url = clean_text(getattr(response, "url", "") or candidate).rstrip("/") + "/"
            if html_text:
                log(f"[{source}] Active domain {home_url}")
                break
        except Exception as exc:
            log(f"[{source}] Discovery error {candidate}: {exc}")

    urls = []
    if html_text:
        urls.extend(
            decode_json_string(match.group(0))
            for match in re.finditer(
                r"https?://[^\s'\"<>\\]+?\.m3u8(?:\?[^\s'\"<>\\]*)?",
                html_text,
                re.I,
            )
        )
    urls.extend(
        [
            SAOKETV_STREAM_URL,
            "https://stm6dad62063600.stream.hdplaylink.com/sklive/ricky/playlist.m3u8",
            "https://stm6dad62063600.stream.hdplaylink.com/sklive/carot/playlist.m3u8",
        ]
    )

    channels = list(schedule_channels)
    seen_urls = {tokenless_stream_key(item.get("stream_url")) for item in channels}
    playlist_families = {
        re.sub(r"/(?:chunklist|playlist)\.m3u8$", "", urlparse(clean_text(url)).path, flags=re.I)
        for url in urls
        if "/playlist.m3u8" in clean_text(url).lower()
    }
    for stream_url in urls:
        stream_url = clean_text(stream_url)
        if not is_valid_stream_url(stream_url):
            continue
        path = urlparse(stream_url).path
        family = re.sub(r"/(?:chunklist|playlist)\.m3u8$", "", path, flags=re.I)
        if "/chunklist.m3u8" in path.lower() and family in playlist_families:
            continue
        stream_key = tokenless_stream_key(stream_url)
        if stream_key in seen_urls:
            continue
        seen_urls.add(stream_key)
        parts = [part for part in path.split("/") if part]
        label = parts[-2] if len(parts) >= 2 else urlparse(stream_url).hostname or "HD"
        label = re.sub(r"[-_]", " ", label).strip().title()
        channels.append(
            {
                "source": source,
                "name": f"SaoKeTV {label}",
                "group": "Sao Kê TV",
                "logo": "",
                "stream_url": stream_url,
                "referer": home_url or SAOKETV_REFERER,
                "user_agent": UA,
            }
        )
    log(f"[{source}] {len(channels)} links ({len(schedule_channels)} scheduled)")
    return channels


def vebotv_headers(referer=None, accept="text/html,application/xhtml+xml,*/*"):
    base_url = VEBOTV_SITE_URL.rstrip("/") + "/"
    return {
        "Accept": accept,
        "Origin": base_url.rstrip("/"),
        "Referer": referer or base_url,
        "User-Agent": UA,
    }


def extract_vebotv_match_urls(html_text, base_url):
    urls = []
    seen = set()
    for match in re.finditer(r"""href=["']([^"']*/truc-tiep/[^"']+\?blv=\d+[^"']*)["']""", html_text or "", re.I):
        url = urljoin(base_url, html.unescape(match.group(1)))
        if url not in seen:
            seen.add(url)
            urls.append(url)
    return urls


def extract_vebotv_post_id(html_text):
    patterns = [
        r"stream/resolve[^;]+?post_id['\"]?\s*,\s*['\"]?(\d+)",
        r"tracker-ticket\?post_id=(\d+)",
        r"/wp-json/wp/v2/truc-tiep/(\d+)",
        r"data-post-id=['\"](\d+)['\"]",
        r"\bpost_id['\"]?\s*[:=]\s*['\"]?(\d+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, html_text or "", re.I | re.S)
        if match:
            return clean_text(match.group(1))
    return ""


def extract_vebotv_stream_urls(value):
    urls = []
    if isinstance(value, str):
        stream_url = clean_text(value)
        if is_valid_stream_url(stream_url):
            urls.append(stream_url)
        return urls
    if isinstance(value, dict):
        for key in ("stream", "url", "m3u8", "flv", "hdM3u8", "sdM3u8", "hdFlv", "sdFlv"):
            urls.extend(extract_vebotv_stream_urls(value.get(key)))
        for item in value.values():
            if isinstance(item, (dict, list)):
                urls.extend(extract_vebotv_stream_urls(item))
    elif isinstance(value, list):
        for item in value:
            urls.extend(extract_vebotv_stream_urls(item))
    return list(dict.fromkeys(urls))


def vebotv_title_from_page(html_text, page_url):
    title = title_from_html_page(html_text, title_from_url_slug(page_url) or VEBOTV_GROUP)
    title = re.sub(r"\s*-\s*VEBOTV.*$", "", title, flags=re.I).strip()
    title = re.sub(r"^Link\s+Trực\s+Tiếp\s+", "", title, flags=re.I).strip()
    return clean_text(title) or VEBOTV_GROUP


def collect_vebotv():
    source = "VeboTV"
    base_url = VEBOTV_SITE_URL.rstrip("/") + "/"
    try:
        index_html = fetch_text(base_url, headers=vebotv_headers(), timeout=30)
    except Exception as exc:
        log(f"[{source}] index error: {exc}")
        return []

    match_urls = extract_vebotv_match_urls(index_html, base_url)[:VEBOTV_LIMIT]
    log(f"[{source}] {len(match_urls)} BLV pages")
    channels = []
    seen = set()

    def process(page_url):
        parsed = urlparse(page_url)
        blv = clean_text((parse_qs(parsed.query).get("blv") or [""])[0])
        if not blv:
            return []
        try:
            html_text = fetch_text(page_url, headers=vebotv_headers(page_url), timeout=25)
        except Exception as exc:
            log(f"[{source}] page error {page_url}: {exc}")
            return []
        post_id = extract_vebotv_post_id(html_text)
        if not post_id:
            return []
        resolver_url = urljoin(base_url, "wp-json/soco/v1/stream/resolve")
        data = fetch_json(
            f"{resolver_url}?{urlencode({'post_id': post_id, 'blv': blv})}",
            headers=vebotv_headers(page_url, accept="application/json"),
            timeout=25,
        )
        stream_urls = extract_vebotv_stream_urls(data)
        title = vebotv_title_from_page(html_text, page_url)
        event_datetime = None
        time_match = re.search(r'id=["\']player-stream["\'][^>]+data-time=["\'](\d+)["\']', html_text, re.I)
        if time_match:
            event_datetime = parse_epoch_to_ict_datetime(time_match.group(1))
        result = []
        for stream_url in stream_urls:
            if stream_url.lower().endswith(".flv"):
                stream_url = re.sub(r"\.flv(?=([?#]|$))", ".m3u8", stream_url, flags=re.I)
            if not is_valid_stream_url(stream_url):
                continue
            result.append(
                {
                    "source": source,
                    "name": f"{title} | BLV {blv}",
                    "group": VEBOTV_GROUP,
                    "logo": "",
                    "stream_url": stream_url,
                    "referer": page_url,
                    "user_agent": UA,
                    "event_datetime": event_datetime,
                    "event_date": event_datetime.date() if event_datetime else None,
                }
            )
        return result

    with ThreadPoolExecutor(max_workers=VEBOTV_WORKERS) as executor:
        futures = [executor.submit(process, url) for url in match_urls]
        for future in as_completed(futures):
            try:
                for channel in future.result():
                    key = source_stream_seen_key(
                        source,
                        channel.get("stream_url"),
                        channel.get("name"),
                        channel.get("event_datetime"),
                    )
                    if key in seen:
                        continue
                    seen.add(key)
                    channels.append(channel)
            except Exception as exc:
                log(f"[{source}] worker error: {exc}")

    log(f"[{source}] {len(channels)} raw links")
    return channels


def collect_cotivi_sports():
    return collect_m3u_playlist(
        "CoTiViSports",
        COTIVI_SPORTS_M3U_URL,
        "CoTiVi Sports",
        referer="",
        preserve_group=True,
        allow_non_m3u8=True,
        timeout=60,
        retries=3,
        default_referer_to_playlist=False,
        user_agent="",
        preserve_extinf=True,
    )


def collect_dekiki_sports():
    source = "DekikiSports"
    channels = collect_m3u_playlist(
        source,
        DEKIKI_M3U_URL,
        SPORT_INTERNATIONAL_GROUP,
        referer="",
        preserve_group=True,
        allow_non_m3u8=True,
        timeout=60,
        retries=3,
        allowed_groups=("bong da anh", "the thao quoc te"),
        default_referer_to_playlist=False,
        user_agent="",
        preserve_extinf=True,
    )
    for channel in channels:
        channel["group"] = SPORT_INTERNATIONAL_GROUP
        channel["raw_extinf"] = set_extinf_group_title(channel.get("raw_extinf", ""), SPORT_INTERNATIONAL_GROUP)
    log(f"[{source}] {len(channels)} selected links")
    return channels


def is_fbl_live_stream_url(url):
    url = clean_text(url)
    if not url.startswith(("http://", "https://")):
        return False
    lower = url.lower().split("?", 1)[0]
    if lower.endswith(".mpd") or ".mpd/" in lower:
        return False
    return is_hls_url(url) or lower.endswith((".txt", ".m3u"))


def fbl_live_stream_urls(value):
    value = html.unescape(clean_text(value).replace("\\/", "/"))
    urls = []
    seen = set()
    for match in re.finditer(r"https?://[^\s,]+", value):
        url = clean_text(match.group(0)).rstrip(".,);]")
        if "#" in url:
            parts = [part for part in url.split("#") if part]
        else:
            parts = [url]
        for part in parts:
            part = clean_text(part).rstrip(".,);]")
            if not is_fbl_live_stream_url(part):
                continue
            if part in seen:
                continue
            seen.add(part)
            urls.append(part)
    return urls


def collect_fbl_live_sports():
    source = "FBLInternationalSports"
    log(f"[{source}] Fetch FBL LIVE 1")
    try:
        text = fetch_text(FBL_LIVE_1_URL, headers={"User-Agent": UA, "Accept": "*/*"}, timeout=60)
    except Exception as exc:
        log(f"[{source}] Fetch error: {exc}")
        return []

    channels = []
    seen = set()
    current_section = ""
    last_title = ""
    for raw_line in text.splitlines():
        line = clean_text(raw_line)
        if not line:
            continue
        if line.lower().endswith(",#genre#"):
            current_section = clean_text(line.split(",", 1)[0])
            last_title = ""
            continue

        if "," in line:
            title_part, url_part = line.split(",", 1)
            title = clean_text(title_part) or current_section or SPORT_INTERNATIONAL_GROUP
            last_title = title
        else:
            title = last_title or current_section or SPORT_INTERNATIONAL_GROUP
            url_part = line

        stream_urls = fbl_live_stream_urls(url_part)
        if not stream_urls:
            continue
        for index, stream_url in enumerate(stream_urls, start=1):
            key = tokenless_stream_key(stream_url)
            if not key or key in seen:
                continue
            seen.add(key)
            display_name = title
            if len(stream_urls) > 1:
                display_name = f"{title} | Link {index}"
            channels.append(
                {
                    "source": source,
                    "name": display_name,
                    "group": SPORT_INTERNATIONAL_GROUP,
                    "logo": "",
                    "stream_url": stream_url,
                    "referer": "",
                    "user_agent": "",
                    "skip_event_filter": True,
                }
            )
    log(f"[{source}] {len(channels)} raw links")
    return channels


def mebong_headers(base_url, referer=None, accept="application/json, text/plain, */*"):
    base_url = base_url.rstrip("/") + "/"
    return {
        "Accept": accept,
        "Origin": base_url.rstrip("/"),
        "Referer": referer or base_url,
        "User-Agent": UA,
    }


def extract_mebong_embed_src(page_html):
    patterns = [
        r'<iframe[^>]+id=["\']iframe-stream["\'][^>]+src=["\']([^"\']+)',
        r'src=["\']([^"\']*/?api/hls-embed\?[^"\']+)',
        r'["\'](/api/hls-embed\?[^"\']+)',
    ]
    for pattern in patterns:
        match = re.search(pattern, page_html or "", re.I | re.S)
        if match:
            return html.unescape(match.group(1))
    return ""


def mebong_original_stream_url(embed_src):
    parsed = urlparse(html.unescape(embed_src or ""))
    query = parse_qs(parsed.query)
    stream_values = query.get("u") or query.get("url")
    if not stream_values:
        match = re.search(r"[?&](?:u|url)=([^&\"']+)", embed_src or "")
        if not match:
            return ""
        return clean_text(unquote(match.group(1)))
    return clean_text(stream_values[0])


def mebong_all_matches(data):
    if not isinstance(data, dict):
        return []
    result = []
    seen = set()

    def add_items(items):
        for item in items or []:
            if not isinstance(item, dict):
                continue
            key = clean_text(item.get("href") or item.get("slug") or item.get("fid") or item.get("text"))
            if not key or key in seen:
                continue
            seen.add(key)
            result.append(item)

    add_items(data.get("matches"))
    for items in (data.get("matchesBySport") or {}).values():
        add_items(items)
    return result


def fetch_mebong_detail_html(detail_url, base_url):
    headers = mebong_headers(base_url, referer=base_url, accept="text/html,application/xhtml+xml,*/*")
    for attempt in range(1, 4):
        try:
            return fetch_text(detail_url, headers=headers, timeout=25)
        except Exception:
            if attempt == 3:
                return ""
            time.sleep(0.4 * attempt)
    return ""


def collect_mebongtv():
    source = "MebongTV"
    base_url = MEBONG_SITE_URL.rstrip("/") + "/"
    api_url = urljoin(base_url, "api/home-matches")
    log(f"[{source}] Fetch home matches")
    data = fetch_json_no_cache(api_url, headers=mebong_headers(base_url), timeout=30)
    matches = mebong_all_matches(data)
    if not isinstance(matches, list) or not matches:
        log(f"[{source}] 0 matches")
        return []

    channels = []
    seen_urls = set()

    def resolve(item):
        if not isinstance(item, dict):
            return []
        href = clean_text(item.get("href"))
        if not href:
            return []
        detail_url = urljoin(base_url, href)
        page_html = fetch_mebong_detail_html(detail_url, base_url)
        if not page_html:
            return []

        embed_src = extract_mebong_embed_src(page_html)
        original_url = mebong_original_stream_url(embed_src)
        if not is_valid_stream_url(original_url):
            return []
        proxy_url = urljoin(
            base_url,
            "api/hls-proxy?"
            + urlencode(
                {
                    "u": original_url,
                    "ua": MEBONG_PROXY_UA,
                }
            ),
        )

        title = clean_text(item.get("text"))
        home = clean_text(item.get("home"))
        away = clean_text(item.get("away"))
        if not title:
            title = " vs ".join(part for part in (home, away) if part) or "MebongTV"
        league = clean_text(item.get("league"))
        status = clean_text(item.get("status") or item.get("liveLabel") or item.get("matchStatus"))
        commentator = clean_text(item.get("commentator"))
        event_datetime = parse_epoch_to_ict_datetime(item.get("runtime"))
        event_date = event_datetime.date() if event_datetime else date_from_text(item.get("timeLabel"))
        time_label = clean_text(item.get("timeLabel")) or (event_datetime.strftime("%H:%M %d/%m") if event_datetime else "")
        if time_label and title.startswith(time_label):
            title = clean_text(title[len(time_label) :])
        logo = clean_text(item.get("homeLogo") or item.get("awayLogo") or item.get("leagueLogo") or item.get("thumbnailUrl"))
        if logo and not logo.startswith(("http://", "https://")):
            logo = urljoin(base_url, logo)

        suffix_bits = [bit for bit in (league, status, commentator) if bit]
        suffix = f" | {' | '.join(suffix_bits)}" if suffix_bits else ""
        name = f"{f'[{time_label}] ' if time_label else ''}{title}{suffix} [HLS]"
        return [
            {
                "source": source,
                "name": name,
                "group": MEBONG_GROUP,
                "sport": detect_sport(league, title),
                "logo": logo,
                "stream_url": proxy_url,
                "referer": base_url,
                "user_agent": UA,
                "event_date": event_date,
                "event_datetime": event_datetime,
            }
        ]

    limited_matches = matches[: max(1, MEBONG_LIMIT)]
    with ThreadPoolExecutor(max_workers=max(1, MEBONG_WORKERS)) as executor:
        futures = [executor.submit(resolve, item) for item in limited_matches]
        for future in as_completed(futures):
            try:
                for channel in future.result():
                    stream_url = channel.get("stream_url")
                    seen_key = source_stream_seen_key(
                        source,
                        stream_url,
                        channel.get("name"),
                        channel.get("event_datetime"),
                    )
                    if seen_key in seen_urls:
                        continue
                    seen_urls.add(seen_key)
                    channels.append(channel)
            except Exception:
                continue

    log(f"[{source}] {len(channels)} raw links")
    return channels


def xoilacz_base_candidates():
    candidates = [
        "https://multicastmedia.com/",
        "https://thegardenofthegroves.com/",
        "https://xoilacxcp.tv/",
        "https://xoilacz.ca/",
        "https://xoilacz.live/",
        "https://xoilaczzzp.cc/",
        XOILACZ_SITE_URL,
        "https://xoilaczzw.cc/",
        "https://xoilactv51.com/",
        "https://xoilacwb.com/",
        "https://xoilac-7.tv/",
        "https://xoilactv.date/",
        "https://xoilaczzq.cc/",
        "https://xlz.domainkqt.cc/",
        "https://xoilacxbi.tv/",
        "https://90phutzac.tv/",
        "https://xoilaczzp.cc/",
        "https://xoilacxth.tv/",
        "https://xoilacxxf.cc/",
        "https://xoilacxtg.tv/",
        "https://xoilacxtv.tv/",
        "https://nmsba.com/",
        "https://xoilacz.io/",
        "https://xoilacz.vip/",
        "https://xoilacxtb.tv/",
        "https://xoilaczzrrz.tv/",
    ]
    seen = set()
    for candidate in candidates:
        base_url = candidate.rstrip("/") + "/"
        if base_url in seen:
            continue
        seen.add(base_url)
        yield base_url


def xoilacz_headers(base_url):
    origin_match = re.match(r"^https?://[^/]+", base_url)
    origin = origin_match.group(0) if origin_match else base_url.rstrip("/")
    return {
        "Accept": "application/json, text/plain, */*",
        "Origin": origin,
        "Referer": base_url,
        "User-Agent": UA,
    }


def extract_xoilacz_url_streams(stream_page_url, headers, detail_url=""):
    candidates = [stream_page_url]
    if "/off-tvc" not in stream_page_url:
        separator = "&" if "?" in stream_page_url else "?"
        candidates.append(f"{stream_page_url.rstrip('/')}/off-tvc{separator}is_off_add=true")
    if "xlz" in stream_page_url:
        candidates.extend([url.replace("xlz", "xl365") for url in list(candidates)])
        candidates.extend([url.replace("xlz", "xl") for url in list(candidates)])

    seen = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        try:
            request_headers = dict(headers or {})
            if detail_url and "/ajax/chanel/" in candidate:
                detail_origin = re.match(r"^https?://[^/]+", detail_url)
                if detail_origin:
                    request_headers["Origin"] = detail_origin.group(0)
                request_headers["Referer"] = detail_url
            html_text = fetch_text(candidate, headers=request_headers, timeout=XOILACZ_REQUEST_TIMEOUT)
        except Exception:
            continue
        match = re.search(r'(?:var|let|const)\s+urlStream\s*=\s*["\']([^"\']+)["\']', html_text)
        primary = clean_text(match.group(1).replace("\\/", "/")) if match else ""
        ad_urls = set()
        ads_match = re.search(r"var\s+adsTvc\s*=\s*(\[[\s\S]*?\]);", html_text)
        if ads_match:
            try:
                ads = json.loads(ads_match.group(1))
                for ad in ads:
                    if isinstance(ad, dict) and ad.get("file"):
                        ad_urls.add(clean_text(str(ad.get("file")).replace("\\/", "/")))
            except Exception:
                pass
        # Only quoted media URLs: do not cross markup or join adjacent JS expressions.
        media = re.findall(r"""["'](https?://[^\s"'<>\\]+?\.(?:m3u8|flv)(?:\?[^\s"'<>\\]*)?)["']""",
                           html.unescape(html_text.replace("\\/", "/")), re.I)
        real_urls = [url for url in [primary, *media] if url and url not in ad_urls
                     and is_valid_xoilacz_stream_url(url)]
        if real_urls:
            return list(dict.fromkeys(real_urls))
        src_match = re.search(r'(?:source|file)\s*[:=]\s*["\'](https?://[^"\']+)["\']', html_text, re.I)
        if src_match:
            source_url = clean_text(src_match.group(1).replace("\\/", "/"))
            if source_url not in ad_urls and is_valid_xoilacz_stream_url(source_url):
                return [source_url]
    return []


def extract_xoilacz_url_stream(stream_page_url, headers, detail_url=""):
    streams = extract_xoilacz_url_streams(stream_page_url, headers, detail_url)
    return streams[0] if streams else ""


def collect_sutbongtv():
    source = "SutBongTV"
    detail_urls = []
    seen_detail_urls = set()
    for site_url in SUTBONG_SITE_URLS:
        headers = {
            "Accept": "text/html,application/xhtml+xml,application/json;q=0.9,*/*;q=0.8",
            "Referer": site_url,
            "User-Agent": UA,
        }
        try:
            home_html = fetch_text(site_url, headers=headers, timeout=20)
        except Exception as exc:
            log(f"[{source}] homepage failed {site_url}: {exc}")
            continue
        for href in re.findall(r'href=["\']([^"\']+/truc-tiep/[^"\']+)["\']', home_html, re.I):
            detail_url = urljoin(site_url, html.unescape(href)).split("#", 1)[0].split("?", 1)[0]
            if detail_url in seen_detail_urls:
                continue
            seen_detail_urls.add(detail_url)
            detail_urls.append((detail_url, site_url))
    detail_urls = detail_urls[: max(1, SUTBONG_MAX_MATCHES)]

    def collect_match(detail_item):
        detail_url, site_url = detail_item
        try:
            page = fetch_text(
                detail_url,
                headers={"Accept": "text/html,*/*", "Referer": site_url, "User-Agent": UA},
                timeout=12,
            )
        except Exception:
            return []

        title_match = re.search(r"<title[^>]*>(.*?)</title>", page, re.I | re.S)
        title = clean_text(html.unescape(title_match.group(1))) if title_match else "Sút Bóng TV"
        title = re.sub(r"^Link\s+Trực\s+Tiếp\s+", "", title, flags=re.I)
        title = re.sub(r"\s+-\s+Sutbongtv(?:\.live)?\s*$", "", title, flags=re.I)

        post_match = re.search(r"\bpostId\s*=\s*(\d+)", page)
        resolver_match = re.search(r'\bresolverBase\s*=\s*["\']([^"\']+)', page)
        if not post_match or not resolver_match:
            return []
        post_id = post_match.group(1)
        resolver_url = clean_text(resolver_match.group(1).replace("\\/", "/"))

        event_dt = None
        time_match = re.search(r'\bmatch_time\s*=\s*["\']?(\d{10})', page)
        if time_match:
            try:
                event_dt = datetime.fromtimestamp(int(time_match.group(1)), TZ_VN)
            except Exception:
                event_dt = None

        anchors = []
        stream_data_match = re.search(r"window\.streamData\s*=\s*(\{.*?\});", page, re.S)
        if stream_data_match:
            try:
                stream_data = json.loads(stream_data_match.group(1))
                anchors = stream_data.get("anchors") or []
            except Exception:
                anchors = []
        if not anchors:
            anchors = [
                {"uid": uid, "nickName": f"BLV {uid}"}
                for uid in dict.fromkeys(re.findall(r"[?&]blv=(\d+)", page))
            ]
        room_match = re.search(r'\broomID\s*=\s*["\'](\d+)', page)
        if room_match and all(
            str(item.get("uid") or "") != room_match.group(1)
            for item in anchors
            if isinstance(item, dict)
        ):
            anchors.append({"uid": room_match.group(1), "nickName": f"BLV {room_match.group(1)}"})

        match_channels = []
        seen_streams = set()
        for index, anchor in enumerate(anchors, 1):
            if not isinstance(anchor, dict):
                continue
            uid = clean_text(str(anchor.get("uid") or anchor.get("roomID") or ""))
            if not uid:
                continue
            query_url = f"{resolver_url}?{urlencode({'post_id': post_id, 'blv': uid})}"
            resolver_headers = {"Accept": "application/json", "Referer": detail_url, "User-Agent": UA}
            try:
                data = fetch_json(query_url, headers=resolver_headers, timeout=12)
            except Exception:
                continue
            stream_urls = []
            direct = data.get("stream") if isinstance(data, dict) else ""
            if isinstance(direct, str):
                stream_urls.append(direct)
            nested = data.get("data") if isinstance(data, dict) else {}
            if isinstance(nested, dict):
                stream_value = nested.get("stream")
                if isinstance(stream_value, dict):
                    stream_urls.extend(str(value) for value in stream_value.values() if isinstance(value, str))
                elif isinstance(stream_value, str):
                    stream_urls.append(stream_value)
            blv_name = clean_text(str(anchor.get("nickName") or anchor.get("name") or f"BLV {uid}"))
            for stream_url in stream_urls:
                stream_url = clean_text(stream_url.replace("\\/", "/"))
                if not re.match(r"^https?://", stream_url) or stream_url in seen_streams:
                    continue
                if not (re.search(r"\.m3u8(?:[?#]|$)", stream_url, re.I) or is_flv_url(stream_url)):
                    continue
                seen_streams.add(stream_url)
                quality = "FLV" if is_flv_url(stream_url) else "HLS"
                match_channels.append(
                    {
                        "source": source,
                        "name": f"{title} ({blv_name}) | Link {index} [{quality}]",
                        "group": "Sút Bóng TV",
                        "logo": "",
                        "stream_url": stream_url,
                        "referer": "",
                        "user_agent": "",
                        "event_datetime": event_dt,
                    }
                )
        return match_channels

    channels = []
    with ThreadPoolExecutor(max_workers=max(1, min(SUTBONG_WORKERS, len(detail_urls) or 1))) as executor:
        futures = [executor.submit(collect_match, url) for url in detail_urls]
        for future in as_completed(futures):
            try:
                channels.extend(future.result())
            except Exception:
                continue
    merged = []
    seen = set()
    for channel in channels:
        stream_url = clean_text(channel.get("stream_url"))
        key = stream_url if "/stream/resolve?" in stream_url else tokenless_stream_key(stream_url)
        if not key or key in seen:
            continue
        seen.add(key)
        merged.append(channel)
    log(
        f"[{source}] {len(merged)} links from {len(detail_urls)} first-party matches "
        f"(footballvn.net/sutbong.net; all sports/BLVs)"
    )
    return merged


def extract_xoilacz_stream_links(detail_url, headers):
    try:
        html_text = fetch_text(detail_url, headers=headers, timeout=XOILACZ_REQUEST_TIMEOUT)
    except Exception:
        return []
    match = re.search(r"var\s+list_stream\s*=\s*(\[.*?\]);", html_text, re.S)
    if not match:
        return []
    try:
        list_stream = json.loads(match.group(1))
    except Exception:
        return []

    stream_page_urls = []
    for item in list_stream:
        if not isinstance(item, list) or not item:
            continue
        for value in item:
            stream_page_url = clean_text(str(value).replace("\\/", "/"))
            if stream_page_url.startswith(("http://", "https://")) and stream_page_url not in stream_page_urls:
                stream_page_urls.append(stream_page_url)

    stream_urls = []
    with ThreadPoolExecutor(max_workers=min(XOILACZ_STREAM_WORKERS, max(1, len(stream_page_urls)))) as executor:
        futures = {
            executor.submit(extract_xoilacz_url_streams, url, headers, detail_url): url
            for url in stream_page_urls
        }
        for future in as_completed(futures):
            try:
                resolved_urls = future.result()
            except Exception:
                continue
            for stream_url in resolved_urls:
                if is_valid_xoilacz_stream_url(stream_url) and stream_url not in stream_urls:
                    stream_urls.append(stream_url)
    return stream_urls


def extract_xoilacz_match_blocks(html_text):
    blocks = re.findall(
        r'(<div\s+class="grid-matches__item[^>]*grid-matches__item-match.*?)(?=<div\s+class="grid-matches__item|\Z)',
        html_text,
        re.S,
    )
    if blocks:
        return blocks
    fallback_blocks = []
    for match in re.finditer(r'<a[^>]+href="([^"]+)"[^>]+title="([^"]*)"', html_text, re.S):
        anchor = match.group(0)
        href = match.group(1)
        if "truc-tiep" not in href and "live" not in href:
            continue
        fallback_blocks.append(anchor)
    return fallback_blocks


def collect_khoga():
    page = fetch_text("https://khoga1.live/", timeout=25)
    match = re.search(r'<script[^>]+id="__NUXT_DATA__"[^>]*>(.*?)</script>', page, re.S)
    if not match:
        raise ValueError("KhoGa: missing Nuxt schedule payload")
    table = json.loads(match.group(1))

    def value(ref):
        return table[ref] if isinstance(ref, int) and 0 <= ref < len(table) else None

    def field(obj, name):
        return value(obj.get(name)) if isinstance(obj, dict) else None

    channels = []
    for item in table:
        if not isinstance(item, dict) or "start_time" not in item or "home_team_name" not in item:
            continue
        try:
            event_dt = datetime.fromisoformat(field(item, "start_time")).astimezone(TZ_VN)
        except (TypeError, ValueError):
            continue
        title = f'{field(item, "home_team_name")} vs {field(item, "away_team_name")}'
        variants = [(item, "")]
        for name in ("commentator_streams", "commentators"):
            for ref in field(item, name) or []:
                stream = value(ref)
                if isinstance(stream, dict):
                    commentator = field(stream, "commentator")
                    variants.append((stream, field(commentator or stream, "name") or ""))
                    if isinstance(commentator, dict):
                        variants.append((commentator, field(commentator, "name") or ""))
        seen = set()
        for variant, label in variants:
            for name in ("primary_stream_url", "stream_url", "backup_stream_url", "flv_stream_url"):
                url = field(variant, name)
                if not isinstance(url, str) or not re.match(r"^https?://", url):
                    continue
                if not re.search(r"\.(?:m3u8|flv)(?:[?#]|$)", url, re.I) or url in seen:
                    continue
                seen.add(url)
                channels.append({
                    "source": "KhoGa",
                    "group": "Khô Gà",
                    "name": f'{event_dt:%H:%M %d/%m} {title}' + (f' ({label})' if label else ''),
                    "stream_url": url,
                    "event_datetime": event_dt,
                    "referer": "https://khoga1.live/",
                    "logo": "",
                    "user_agent": UA,
                })
    if not channels:
        raise ValueError("KhoGa: schedule contains no public HLS/FLV links")
    log(f"[KhoGa] {len(channels)} public HLS/FLV links")
    return channels


XL_OTHER_SPORTS = {"basketball", "esports", "tennis", "badminton", "volleyball"}


def collect_xoilacz_sport_playlist():
    rows = collect_m3u_playlist(
        "XoiLacZ", "https://raw.githubusercontent.com/csev7n/xoilacz-iptv/refs/heads/main/playlist.m3u",
        "", preserve_group=True, allow_non_m3u8=True, default_referer_to_playlist=False,
        timeout=12, retries=1,
    )
    selected = []
    for row in rows:
        sport = clean_text(row['group']).lower()
        if sport not in XL_OTHER_SPORTS | {'football'} or not (is_hls_url(row['stream_url']) or is_flv_url(row['stream_url'])):
            continue
        row.update(sport=sport, group='XL-FLV' if sport in XL_OTHER_SPORTS else 'Xôi Lạc Z TV')
        for option in row.get('raw_options', []):
            if option.startswith('#EXTHTTP:'):
                try:
                    headers = json.loads(option.partition(':')[2])
                    row['referer'] = clean_text(headers.get('Referer'))
                    row['user_agent'] = clean_text(headers.get('User-Agent')) or UA
                except (ValueError, AttributeError):
                    pass
        selected.append(row)
    return filter_current_and_future_events(selected)


def collect_xoilacz():
    source = "XoiLacZ"
    channels = []
    seen_urls = set()
    started_at = time.monotonic()
    deadline = started_at + max(5, XOILACZ_TIME_BUDGET_SECONDS)

    def timed_out():
        return time.monotonic() >= deadline

    def remaining_timeout(default_timeout=None):
        remaining = max(1, int(deadline - time.monotonic()))
        if default_timeout is None:
            default_timeout = XOILACZ_REQUEST_TIMEOUT
        return max(1, min(int(default_timeout), remaining))

    def append_thethaocoban_fallback(reason):
        log(f"[{source}] {reason}; fallback TheThaoCoBan")
        channels.extend(
            collect_thethaocoban_source_fallback(
                "XoiLacZ",
                "Xôi Lạc Z TV",
                ("xoi lac", "xôi lạc"),
                (
                    "originpullstream.com",
                    "m3u8delivery.com",
                    "quickscoreboardz.com",
                    "cachefluxlive.com",
                    "playlistedgecdn.com",
                    "livecarriercdn.com",
                    "felnorastreamvault.com",
                    "pro2cdnlive.com",
                    "domaincdn.cc",
                    "zundrixmediapipeline.com",
                ),
                seen_urls,
            )
        )

    def append_tinhlagi_app_fallback(reason):
        if not TINHLAGI_APP_ENABLE:
            return
        log(f"[{source}] {reason}; fallback Tinhlagi app")
        for item in collect_tinhlagi_app_xoilac():
            stream_url = clean_text(item.get("stream_url"))
            seen_key = source_stream_seen_key(source, stream_url, item.get("name"))
            if not stream_url or seen_key in seen_urls:
                continue
            seen_urls.add(seen_key)
            channels.append(item)

    def append_thtt_fallback(reason):
        log(f"[{source}] {reason}; fallback THTT XoiLac")
        for item in collect_thtt_group("XoiLacZ", ("Xôi Lạc Z TV", "Xoi Lac Z TV", "Xoilac Z TV"), "Xôi Lạc Z TV"):
            stream_url = clean_text(item.get("stream_url"))
            seen_key = source_stream_seen_key(source, stream_url, item.get("name"))
            if not stream_url or seen_key in seen_urls:
                continue
            seen_urls.add(seen_key)
            item = dict(item)
            item["source"] = source
            item["group"] = "Xôi Lạc Z TV"
            item["referer"] = clean_text(item.get("referer")) or xoilacz_stream_referer(stream_url)
            item["user_agent"] = FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA
            channels.append(item)

    def collect_match(block):
        link_match = re.search(
            r'<a[^>]+class="[^"]*redirectPopup[^"]*"[^>]+href="([^"]+)"[^>]+title="([^"]*)"',
            block,
            re.S,
        )
        if not link_match:
            link_match = re.search(
                r'<a[^>]+href="([^"]+)"[^>]+title="([^"]*)"[^>]+class="[^"]*redirectPopup[^"]*"',
                block,
                re.S,
            )
        if not link_match:
            link_match = re.search(r'<a[^>]+href="([^"]+)"[^>]+title="([^"]*)"', block, re.S)
        if not link_match:
            return []

        href = clean_text(link_match.group(1))
        title = clean_text(html.unescape(link_match.group(2)))
        detail_url = urljoin(base_url, href)
        match_channels = []
        runtime = re.search(r'data-runtime="(\d{10})"', block)
        event_dt = datetime.fromtimestamp(int(runtime.group(1)), TZ_VN) if runtime else None
        sport_match = re.search(r'data-sport="([^"]+)"', block)
        for idx, stream_url in enumerate(extract_xoilacz_stream_links(detail_url, headers), 1):
            quality = "FLV" if is_flv_url(stream_url) else "HLS"
            match_channels.append(
                {
                    "source": source,
                        "event_datetime": event_dt,
                        "sport": sport_match.group(1) if sport_match else "",
                        "name": f"{title} | Link {idx} [{quality}]",
                        "group": "XL-FLV" if sport_match and sport_match.group(1).lower() in XL_OTHER_SPORTS else "Xôi Lạc Z TV",
                        "logo": "",
                        "stream_url": stream_url,
                        "referer": xoilacz_stream_referer(stream_url),
                        "user_agent": FLV_OTT_USER_AGENT,
                    }
                )
        return match_channels

    for base_url in xoilacz_base_candidates():
        if timed_out():
            break
        headers = xoilacz_headers(base_url)
        before_base = len(channels)
        overall_deadline = deadline
        for sport in XOILACZ_SPORTS:
            if time.monotonic() >= overall_deadline:
                break
            # Reserve time for every sport, even when football has many pages.
            deadline = min(overall_deadline, time.monotonic() + max(8, XOILACZ_TIME_BUDGET_SECONDS / max(1, len(XOILACZ_SPORTS))))
            for page in range(max(1, XOILACZ_PAGES)):
                if timed_out():
                    break
                url = f"{base_url.rstrip('/')}/sport/{sport}/load-more/home/page/{page}/per/20?t={int(time.time())}"
                log(f"[{source}] Fetch {base_url} {sport} page {page}")
                try:
                    data = fetch_json(url, headers=headers, timeout=remaining_timeout())
                except Exception as exc:
                    log(f"[{source}] {sport} page {page} failed: {exc}")
                    break
                html_text = ((data.get("data") or {}).get("html") or "") if isinstance(data, dict) else ""
                if not html_text:
                    break

                blocks = extract_xoilacz_match_blocks(html_text)
                blocks.sort(key=lambda block: "data-hot=\"1\"" not in block)
                executor = ThreadPoolExecutor(max_workers=XOILACZ_MATCH_WORKERS)
                futures = [executor.submit(collect_match, block) for block in blocks]
                try:
                    for future in as_completed(futures, timeout=remaining_timeout()):
                        try:
                            match_channels = future.result()
                        except Exception:
                            continue
                        for channel in match_channels:
                            stream_url = channel.get("stream_url")
                            seen_key = source_stream_seen_key(source, stream_url, channel.get("name"))
                            if seen_key in seen_urls:
                                continue
                            seen_urls.add(seen_key)
                            channels.append(channel)
                except Exception:
                    pass
                finally:
                    executor.shutdown(wait=False, cancel_futures=True)
                time.sleep(0.5)
        deadline = overall_deadline
        if len(channels) == before_base:
            for path in ("", "truc-tiep/"):
                if timed_out():
                    break
                page_url = urljoin(base_url, path)
                log(f"[{source}] Fetch fallback {page_url}")
                try:
                    html_text = fetch_text(page_url, headers=headers, timeout=remaining_timeout())
                except Exception as exc:
                    log(f"[{source}] Fallback error {page_url}: {exc}")
                    continue
                blocks = extract_xoilacz_match_blocks(html_text)
                if not blocks:
                    continue
                blocks.sort(key=lambda block: "data-hot=\"1\"" not in block)
                executor = ThreadPoolExecutor(max_workers=XOILACZ_MATCH_WORKERS)
                futures = [executor.submit(collect_match, block) for block in blocks]
                try:
                    for future in as_completed(futures, timeout=remaining_timeout()):
                        try:
                            match_channels = future.result()
                        except Exception:
                            continue
                        for channel in match_channels:
                            stream_url = channel.get("stream_url")
                            seen_key = source_stream_seen_key(source, stream_url, channel.get("name"))
                            if seen_key in seen_urls:
                                continue
                            seen_urls.add(seen_key)
                            channels.append(channel)
                except Exception:
                    pass
                finally:
                    executor.shutdown(wait=False, cancel_futures=True)
                if len(channels) > before_base:
                    break
        # A working primary domain already exposes several stream variants per
        # match. Stop here to avoid spending the whole time budget on stale
        # mirrors; fall through only when its result is genuinely too small.
        if len(channels) >= max(1, XOILACZ_PRIMARY_MIN_LINKS):
            log(f"[{source}] Primary domain supplied {len(channels)} links; skip stale mirrors")
            break

    append_thtt_fallback(f"Merge reference after {len(channels)} primary links")
    channels = collect_xoilacz_sport_playlist() + channels
    append_tinhlagi_app_fallback(f"Merge Tinhlagi app after {len(channels)} links")

    if len(channels) < XOILACZ_TTCB_MIN_LINKS:
        reason = f"Only {len(channels)} links after THTT fallback"
        append_thethaocoban_fallback(reason)

    log(f"[{source}] {len(channels)} raw links")
    return channels


def sportflow_title_from_url(url):
    match = re.search(r"/truc-tiep/([^/?#]+)", clean_text(url))
    if not match:
        return "SportflowLiveZ"
    slug = unquote(match.group(1))
    title_slug = slug
    time_label = ""
    event_datetime = None
    time_match = re.search(r"-luc-(\d{2})(\d{2})-ngay-(\d{2})-(\d{2})-(\d{4})", slug)
    if time_match:
        hour, minute, day, month, year = time_match.groups()
        time_label = f"{hour}:{minute} {day}/{month}"
        try:
            event_datetime = datetime(
                int(year),
                int(month),
                int(day),
                int(hour),
                int(minute),
                tzinfo=TZ_VN,
            )
        except Exception:
            event_datetime = None
        title_slug = slug[: time_match.start()]
    title = re.sub(r"[-_]+", " ", title_slug)
    title = re.sub(r"\s+", " ", title).strip().title()
    return f"{time_label} {title}".strip(), event_datetime


def parse_sportflow_source(text):
    text = clean_text(text)
    if "$" in text:
        text = text.split("$", 1)[1]
    pages = []
    seen = set()
    for block in text.split("!"):
        parts = [part for part in block.split("^") if part.strip()]
        if len(parts) < 2:
            continue
        match_id = clean_text(parts[0])
        for item in parts[1:]:
            if "|" not in item:
                continue
            page_url, mirror_name = item.rsplit("|", 1)
            page_url = clean_text(page_url)
            mirror_name = clean_text(mirror_name)
            if not page_url.startswith(("http://", "https://")) or "/truc-tiep/" not in page_url:
                continue
            key = (match_id, page_url)
            if key in seen:
                continue
            seen.add(key)
            pages.append((match_id, mirror_name, page_url))
    return pages


def sportflow_page_headers(page_url):
    parsed = urlparse(page_url)
    origin = f"{parsed.scheme}://{parsed.netloc}" if parsed.scheme and parsed.netloc else page_url
    return {
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Origin": origin,
        "Referer": origin + "/",
        "User-Agent": UA,
    }


def sportflow_player_headers(page_url):
    parsed = urlparse(page_url)
    origin = f"{parsed.scheme}://{parsed.netloc}" if parsed.scheme and parsed.netloc else ""
    headers = {
        "Accept": "text/html,*/*",
        "Referer": page_url,
        "User-Agent": UA,
    }
    if origin:
        headers["Origin"] = origin
    return headers


def extract_sportflow_player_urls(html_text):
    player_urls = []
    match = re.search(r"var\s+list_stream\s*=\s*(\[.*?\]);", html_text, re.S)
    if match:
        raw = match.group(1).replace("\\/", "/")
        try:
            data = json.loads(raw)
            stack = list(data if isinstance(data, list) else [])
            while stack:
                item = stack.pop(0)
                if isinstance(item, list):
                    stack.extend(item)
                elif isinstance(item, str) and item.startswith(("http://", "https://")):
                    player_urls.append(item)
        except Exception:
            player_urls.extend(re.findall(r"https?://[^\"'\],\s]+", raw))
    for src in re.findall(r'<iframe[^>]+src=["\']([^"\']+)["\']', html_text, re.I):
        src = clean_text(src).replace("\\/", "/")
        if src.startswith(("http://", "https://")) and "/ajax/chanel/" in src:
            player_urls.append(src)
    return list(dict.fromkeys(player_urls))


def extract_sportflow_streams_from_player(player_url, page_url):
    streams = []
    candidates = [player_url]
    candidates.append(player_url.rstrip("/") + "/off-tvc?is_off_add=false")
    candidates.append(player_url + ("&" if "?" in player_url else "?") + "is_off_add=false")
    seen = set()
    for candidate in candidates:
        if candidate in seen:
            continue
        seen.add(candidate)
        try:
            html_text = fetch_text(candidate, headers=sportflow_player_headers(page_url), timeout=12)
        except Exception:
            continue
        url_stream_match = re.search(r'\burlStream\s*=\s*["\']([^"\']+)["\']', html_text)
        if url_stream_match:
            streams.append(clean_text(url_stream_match.group(1).replace("\\/", "/")))
        for stream_url in re.findall(r'https?://[^"\']+\.(?:m3u8|flv)(?:\?[^"\']*)?', html_text, re.I):
            stream_url = clean_text(stream_url.replace("\\/", "/"))
            if "flv.min.js" in stream_url.lower() or "/static/" in stream_url.lower():
                continue
            streams.append(stream_url)
        if streams:
            break
    return [url for url in dict.fromkeys(streams) if is_valid_xoilacz_stream_url(url)]


def collect_sportflowlivez_flv():
    source = "SportflowLiveZ"
    log(f"[{source}] Fetch source")
    try:
        response = request_get(
            SPORTFLOW_SOURCE_URL,
            headers={
                "Accept": "text/plain,*/*",
                "Referer": "https://tvlive.sportflowlivez.com/",
                "User-Agent": UA,
            },
            timeout=45,
        )
        log(f"[{source}] HTTP {response.status_code}")
        if response.status_code != 200:
            return []
        pages = parse_sportflow_source(response.text)
    except Exception as exc:
        log(f"[{source}] Source error: {exc}")
        return []

    selected_pages = []
    now_ts = datetime.now(TZ_VN) - timedelta(minutes=PAST_EVENT_GRACE_MINUTES)
    seen_match_page = set()
    for match_id, mirror_name, page_url in pages:
        title, event_datetime = sportflow_title_from_url(page_url)
        if FILTER_PAST_EVENTS and event_datetime and event_datetime < now_ts:
            continue
        key = (match_id, urlparse(page_url).netloc.lower())
        if key in seen_match_page:
            continue
        seen_match_page.add(key)
        selected_pages.append((match_id, mirror_name, page_url, title, event_datetime))
        if len(selected_pages) >= SPORTFLOW_LIMIT:
            break

    channels = []
    seen_streams = set()

    def resolve(item):
        match_id, mirror_name, page_url, title, event_datetime = item
        try:
            page_html = fetch_text(page_url, headers=sportflow_page_headers(page_url), timeout=12)
        except Exception:
            return []
        player_urls = extract_sportflow_player_urls(page_html)
        resolved = []
        for player_url in player_urls[:4]:
            for stream_url in extract_sportflow_streams_from_player(player_url, page_url):
                quality = "FLV" if is_flv_url(stream_url) else "HLS"
                resolved.append(
                    {
                        "source": source,
                        "name": f"{title} [{mirror_name}] [{quality}]",
                        "group": SPORTFLOW_GROUP,
                        "logo": "",
                        "stream_url": stream_url,
                        "referer": page_url,
                        "user_agent": FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA,
                        "event_datetime": event_datetime,
                        "event_date": event_datetime.date() if event_datetime else None,
                        "match_id": match_id,
                    }
                )
        return resolved

    with ThreadPoolExecutor(max_workers=max(1, SPORTFLOW_WORKERS)) as executor:
        futures = [executor.submit(resolve, item) for item in selected_pages]
        try:
            completed = as_completed(futures, timeout=max(5, SPORTFLOW_TOTAL_TIMEOUT))
            for future in completed:
                try:
                    resolved_channels = future.result()
                except Exception:
                    continue
                for channel in resolved_channels:
                    key = source_stream_seen_key(
                        source,
                        channel.get("stream_url"),
                        channel.get("match_id"),
                        channel.get("name"),
                    )
                    if key in seen_streams:
                        continue
                    seen_streams.add(key)
                    channels.append(channel)
        except TimeoutError:
            pending = sum(1 for future in futures if not future.done())
            log(f"[{source}] Stop resolving after {SPORTFLOW_TOTAL_TIMEOUT}s; pending pages: {pending}")
            for future in futures:
                if not future.done():
                    future.cancel()

    log(f"[{source}] {len(channels)} raw links from {len(selected_pages)} pages")
    return channels


class LinkCardParser(HTMLParser):
    def __init__(self, base_url):
        super().__init__()
        self.base_url = base_url
        self.links = []
        self.current_href = None
        self.current_text = []
        self.images = []
        self.texts = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "a" and attrs.get("href"):
            self.current_href = attrs["href"]
            self.current_text = []
        if tag == "img":
            alt = clean_text(attrs.get("alt"))
            src = attrs.get("src") or ""
            if alt:
                self.images.append((alt, urljoin(self.base_url, src)))

    def handle_data(self, data):
        text = clean_text(data)
        if text:
            self.texts.append(text)
        if self.current_href is not None and text:
            self.current_text.append(text)

    def handle_endtag(self, tag):
        if tag == "a" and self.current_href is not None:
            href = self.current_href.strip()
            text = clean_text(" ".join(self.current_text))
            self.links.append((href, text))
            self.current_href = None
            self.current_text = []


STREAM_PATTERNS = [
    re.compile(r"(https?://[^\s'\"<>{}\\,\]]+?\.m3u8[^\s'\"<>{}\\,\]]*)"),
    re.compile(r'"(?:url|src|source|hls|stream|file|link)"\s*:\s*"(https?://[^"]+)"'),
    re.compile(r"(?:url|src|hls|file)\s*[=:]\s*['\"]?(https?://[^\s'\"]+?\.m3u8[^\s'\"]*)"),
    re.compile(r"<source[^>]+src=[\"']([^\"']+\.m3u8[^\"']*)[\"']", re.I),
]
TIME_RE = re.compile(r"(\d{1,2}:\d{2})\s*[\|\-]\s*(\d{1,2}/\d{1,2})")
MODE_RE = re.compile(r"[?&]mode=(\w+)")
MODE_LABEL = {
    "sd": "SD",
    "hd": "HD",
    "fullhd": "FullHD",
    "flv": "SD Nhanh",
    "flv2": "HD Nhanh",
    "ndsd": "Nha dai SD",
    "ndhd": "Nha dai HD",
}

S8TV_TITLE_URL_RE = re.compile(
    r'\\"title\\":\\"((?:\\\\.|[^\\"])*)\\"(?:(?!\\"title\\":).){0,4000}?'
    r'\\"(?:link_m3u8|videoUrl)\\":\\"((?:\\\\.|[^\\"])*)\\"',
    re.S,
)
S8TV_PLACEHOLDER_RE = re.compile(r'\\"link_video_placeholder\\":\\"((?:\\\\.|[^\\"])*)\\"')
S8TV_M3U8_RE = re.compile(r"https?://[^\s'\"<>\\]+?\.m3u8[^\s'\"<>\\]*")
VSC9_M3U8_RE = re.compile(
    r"https?://(?:(?!https?://)[^\s'\"<>{}\\,\]])+?\.m3u8"
    r"(?:\?(?:(?!https?://)[^\s'\"<>{}\\,\]])*)?",
    re.I,
)
VSC9_STREAM_RE = re.compile(
    r"https?://(?:(?!https?://)[^\s'\"<>{}\\,\]])+?\.(?:m3u8|flv)"
    r"(?:\?(?:(?!https?://)[^\s'\"<>{}\\,\]])*)?",
    re.I,
)
VSC9_DETAIL_RE = re.compile(r'(?:https?://[a-z0-9.-]+)?/truc-tiep/[^\s"\'<>\\]+', re.I)
VSC9_TIME_RE = re.compile(r"(\d{1,2}:\d{2}\s+\d{1,2}/\d{1,2})")


def decode_json_string(value):
    try:
        return json.loads(f'"{value}"')
    except Exception:
        return value.replace("\\/", "/").replace('\\"', '"')


def extract_vsc9_m3u8_urls(text):
    text = html.unescape(decode_json_string(clean_text(text)))
    urls = []
    seen = set()
    for match in VSC9_STREAM_RE.finditer(text):
        url = clean_text(match.group(0)).rstrip(".,);]")
        if (is_hls_url(url) or is_flv_url(url)) and url not in seen:
            seen.add(url)
            urls.append(url)
    return urls


def extract_vsc9_detail_urls(text):
    text = html.unescape(decode_json_string(clean_text(text)))
    urls = []
    seen = set()
    for match in VSC9_DETAIL_RE.finditer(text):
        url = clean_text(match.group(0)).rstrip(".,);]")
        url = url.replace("\\/", "/")
        url = urljoin(VSC9_URL, url)
        if url not in seen:
            seen.add(url)
            urls.append(url)
    return urls


def title_from_stream_url(url, prefix):
    path = unquote(url.split("?", 1)[0]).strip("/")
    parts = [part for part in path.split("/") if part and part.lower() != "master.m3u8"]
    label = parts[-1] if parts else prefix
    label = label.replace("+", " ").replace("_", " ").replace("-", " ")
    label = re.sub(r"\s+", " ", label).strip()
    return f"{prefix} {label}".strip()


def title_from_url_slug(url):
    path = urlparse(url).path.rstrip("/")
    slug = unquote(path.rsplit("/", 1)[-1]) if path else ""
    slug = re.sub(r"\bluc-\d{3,4}-ngay-\d{1,2}-\d{1,2}-\d{4}\b", "", slug, flags=re.I)
    slug = re.sub(r"-[a-z0-9]{8,}$", "", slug, flags=re.I)
    slug = slug.replace("+", " ").replace("_", " ").replace("-", " ")
    slug = re.sub(r"\s+", " ", slug).strip()
    return slug.title() if slug else ""


def escaped_json_field(context, field):
    matches = re.findall(rf'{re.escape(field)}\\":\\"((?:\\\\.|[^\\"])*)\\"', context)
    return clean_text(decode_json_string(matches[-1])) if matches else ""


def title_from_html_page(html_text, fallback):
    patterns = [
        r"<h1[^>]*>(.*?)</h1>",
        r'property="og:title"\s+content="([^"]+)"',
        r"<title>(.*?)</title>",
    ]
    for pattern in patterns:
        match = re.search(pattern, html_text, re.I | re.S)
        if not match:
            continue
        title = re.sub(r"<.*?>", " ", match.group(1))
        title = clean_text(html.unescape(title))
        title = re.sub(r"\s+-\s+Xoilacz\.TV\s*$", "", title, flags=re.I)
        if title:
            return title
    return fallback


def clean_highlight_title(title):
    title = clean_text(title)
    title = re.sub(r"\s*[-|]\s*(?:24h\.com\.vn|Bongdaplus\.vn|BongDaPlus\.vn)\s*$", "", title, flags=re.I)
    title = re.sub(r"^(?:xem\s+lại\s+video\s+)?h(?:igh|ight)light\s+", "", title, flags=re.I)
    title = re.sub(r"^(?:video\s+)?bóng\s+đá\s+", "", title, flags=re.I)
    title = re.sub(r"^(?:video\s+)?bong\s+da\s+", "", title, flags=re.I)
    title = re.sub(r"^(?:video\s+)?bóng\s+chuyền\s+", "Bóng chuyền ", title, flags=re.I)
    title = re.sub(r"^(?:video\s+)?bong\s+chuyen\s+", "Bóng chuyền ", title, flags=re.I)
    title = re.sub(r"^kết\s+quả\s+bóng\s+đá\s+", "", title, flags=re.I)
    title = re.sub(r"^ket\s+qua\s+bong\s+da\s+", "", title, flags=re.I)
    title = re.sub(r"^(?:video\s+)?tennis\s+", "Tennis ", title, flags=re.I)
    title = re.sub(r"\s+(?:highlights?|full match replay)(?:\s+20\d{2}\s+\d{1,2}\s+\d{1,2})?\s*$", "", title, flags=re.I)
    title = re.sub(r"\s+", " ", title).strip(" -|,")
    return title


def azabu_headers(referer=None):
    base_url = AZABU_BASE_URL.rstrip("/") + "/"
    return {
        "Accept": "text/html,application/xhtml+xml,application/json,*/*",
        "Cache-Control": "no-cache",
        "Origin": base_url.rstrip("/"),
        "Pragma": "no-cache",
        "Referer": referer or base_url,
        "User-Agent": UA,
    }


def collect_azabu_live():
    source = "AzabuLive"
    base_url = AZABU_BASE_URL.rstrip("/") + "/"
    log(f"[{source}] Fetch home")
    try:
        html_text = fetch_text(base_url, headers=azabu_headers(), timeout=30)
    except Exception as exc:
        log(f"[{source}] Error: {exc}")
        return []

    detail_urls = []
    for match in re.finditer(r'href="(/truc-tiep/[^"]+?/link/\d+)"', html_text, re.I):
        detail_url = urljoin(base_url, re.sub(r"/link/\d+/?$", "/", match.group(1)))
        if detail_url not in detail_urls:
            detail_urls.append(detail_url)
    detail_urls = detail_urls[: max(1, AZABU_LIVE_LIMIT)]

    def collect_detail(detail_url):
        try:
            detail_html = fetch_text(detail_url, headers=azabu_headers(detail_url), timeout=25)
        except Exception:
            return []
        title = title_from_html_page(detail_html, "Azabu Live")
        stream_urls = extract_xoilacz_stream_links(detail_url, azabu_headers(detail_url))
        result = []
        for idx, stream_url in enumerate(stream_urls, 1):
            quality = "FLV" if is_flv_url(stream_url) else "HLS"
            result.append(
                {
                    "source": source,
                    "name": f"{title} | Link {idx} [{quality}]",
                    "group": "Azabu Live",
                    "logo": "",
                    "stream_url": stream_url,
                    "referer": AZABU_BASE_URL.rstrip("/") + "/",
                    "user_agent": FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA,
                }
            )
        return result

    channels = []
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(collect_detail, detail_url) for detail_url in detail_urls]
        for future in as_completed(futures):
            try:
                channels.extend(future.result())
            except Exception:
                continue

    log(f"[{source}] {len(channels)} raw links")
    return channels


def collect_azabu_highlights():
    source = "AzabuHighlight"
    base_url = AZABU_BASE_URL.rstrip("/") + "/"
    highlight_url = urljoin(base_url, "highlight/")
    post_urls = []

    for page in range(1, max(1, AZABU_HIGHLIGHT_PAGES) + 1):
        page_url = highlight_url if page == 1 else urljoin(highlight_url, f"page/{page}/")
        log(f"[{source}] Fetch page {page}")
        try:
            html_text = fetch_text(page_url, headers=azabu_headers(page_url), timeout=30)
        except Exception:
            continue
        for match in re.finditer(r"https://azabuglobal\.com/highlight/[^\s'\"<>]+/", html_text, re.I):
            post_url = match.group(0)
            if "/page/" not in post_url and post_url not in post_urls:
                post_urls.append(post_url)

    # Archive feeds can spell the same match URL with and without a slash.
    post_urls = list(dict.fromkeys(url.split("?", 1)[0].rstrip("/") + "/" for url in post_urls))
    post_urls.sort(key=lambda url: dasfootball_date_from_url(url) or datetime.min.date(), reverse=True)

    def collect_post(post_url):
        try:
            html_text = fetch_text(post_url, headers=azabu_headers(post_url), timeout=25)
        except Exception:
            return []
        title = title_from_html_page(html_text, "Azabu Highlight")
        logo_match = re.search(r'property="og:image"\s+content="([^"]+)"', html_text, re.I)
        logo = logo_match.group(1) if logo_match else ""
        stream_urls = []
        for match in re.finditer(r"https?://[^\s'\"<>\\]+?\.m3u8[^\s'\"<>\\]*", html_text, re.I):
            stream_url = clean_text(match.group(0).replace("\\/", "/").replace("\\u0026", "&"))
            if is_valid_stream_url(stream_url) and stream_url not in stream_urls:
                stream_urls.append(stream_url)
        stream_url = best_highlight_url(stream_urls)
        if not stream_url:
            return []
        return [
            {
                "source": source,
                "name": title,
                "group": "Highlight | Azabu Global",
                "logo": logo,
                "stream_url": stream_url,
                "referer": post_url,
                "user_agent": UA,
            }
        ]

    channels = []
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(collect_post, post_url) for post_url in post_urls]
        for future in as_completed(futures):
            try:
                channels.extend(future.result())
            except Exception:
                continue

    log(f"[{source}] {len(channels)} raw links")
    return channels


def ninety_phutzi_headers(referer=None):
    base_url = NINETY_PHUTZI_BASE_URL.rstrip("/") + "/"
    return {
        "Accept": "text/html,application/xhtml+xml,application/json,*/*",
        "Origin": base_url.rstrip("/"),
        "Referer": referer or base_url,
        "User-Agent": UA,
    }


def ninety_phutzi_allowed_highlight_dates():
    today = datetime.now(TZ_VN).date()
    return {today - timedelta(days=offset) for offset in range(max(0, NINETY_PHUTZI_HIGHLIGHT_DAYS_BACK) + 1)}


def dasfootball_headers(referer=None):
    base_url = DASFOOTBALL_BASE_URL.rstrip("/") + "/"
    return {
        "Accept": "text/html,application/xhtml+xml,application/json,*/*",
        "Cache-Control": "no-cache",
        "Origin": base_url.rstrip("/"),
        "Pragma": "no-cache",
        "Referer": referer or base_url,
        "User-Agent": UA,
    }


def dasfootball_fetch_text(url, referer=None, timeout=30):
    last_error = None
    for attempt in range(2):
        try:
            response = request_get(
                url, headers=dasfootball_headers(referer or url),
                params={"t": int(time.time() * 1000)} if attempt == 0 else None,
                timeout=timeout,
            )
            response.raise_for_status()
            text = response.text
            if len(text) < 200 or any(marker in text.lower() for marker in (
                "<title>just a moment", "<title>access denied", "<title>403 forbidden",
            )):
                raise ValueError("Empty or challenge response, not a video page")
            return text
        except Exception as exc:
            last_error = exc
            if attempt == 0:
                time.sleep(1)
    raise RuntimeError(f"DasFootball fetch failed for {url}: {last_error}")


def dasfootball_allowed_highlight_dates():
    today = datetime.now(TZ_VN).date()
    return {today - timedelta(days=offset) for offset in range(max(0, DASFOOTBALL_HIGHLIGHT_DAYS_BACK) + 1)}


def dasfootball_date_from_url(value):
    text = clean_text(value)
    match = re.search(r"highlights?-(20\d{2})-(\d{1,2})-(\d{1,2})", text, re.I)
    if not match:
        return date_from_text(text)
    try:
        return datetime(int(match.group(1)), int(match.group(2)), int(match.group(3)), tzinfo=TZ_VN).date()
    except Exception:
        return None


def extract_dasfootball_highlight_urls(html_text, base_url):
    urls = []
    seen = set()
    text = html.unescape(decode_json_string(html_text or ""))
    patterns = (
        r"https?://dasfootball\.com/[^\s'\"<>\\]+?highlights?-\d{4}-\d{1,2}-\d{1,2}/?",
        r"""href=["']([^"']*?highlights?-\d{4}-\d{1,2}-\d{1,2}/?[^"']*)["']""",
        r"""href=["']([^"']*?/[a-z0-9-]*?highlights?[^"']*/?[^"']*)["']""",
    )
    for index, pattern in enumerate(patterns):
        for match in re.finditer(pattern, text, re.I):
            raw_url = match.group(1) if index else match.group(0)
            url = urljoin(base_url, html.unescape(raw_url)).split("#", 1)[0]
            url = clean_text(url).rstrip(".,);]")
            if not re.search(r"/[^/?#]*highlights?[^/?#]*/?$", url, re.I):
                continue
            if url and url not in seen:
                seen.add(url)
                urls.append(url)
    for match in re.finditer(r"""href=["']([^"']+)["']""", text, re.I):
        raw_url = html.unescape(match.group(1))
        url = urljoin(base_url, raw_url).split("#", 1)[0]
        url = clean_text(url).rstrip(".,);]")
        if not url or url in seen:
            continue
        parsed = urlparse(url)
        if "dasfootball.com" not in parsed.netloc.lower():
            continue
        path = parsed.path.strip("/")
        if not path or "." in path.rsplit("/", 1)[-1]:
            continue
        lower_path = path.lower()
        if any(
            lower_path == blocked or lower_path.startswith(blocked + "/")
            for blocked in (
                "wp-admin",
                "wp-content",
                "tag",
                "category",
                "author",
                "feed",
                "privacy-policy",
                "contact",
                "about",
            )
        ):
            continue
        context = text[max(0, match.start() - 700) : match.end() + 700].lower()
        if "highlight" not in context and "watch" not in context and "video" not in context:
            continue
        seen.add(url)
        urls.append(url)
    return urls


def extract_dasfootball_media_urls(html_text):
    urls = []
    seen = set()
    text = html.unescape(decode_json_string(html_text or ""))
    pattern = r"https?://[^\s'\"<>{}\\,\]]+?\.(?:m3u8|mp4|webm)(?:\?[^\s'\"<>{}\\,\]]*)?"
    for match in re.finditer(pattern, text, re.I):
        stream_url = clean_text(match.group(0).replace("\\/", "/")).rstrip("\\.,);]")
        if (
            is_valid_highlight_url(stream_url)
            and not is_hls_init_segment_url(stream_url)
            and stream_url not in seen
        ):
            seen.add(stream_url)
            urls.append(stream_url)
    for match in re.finditer(r"https?://(?:www\.)?streamable\.com/(?:e/|o/)?[A-Za-z0-9_-]+", text, re.I):
        stream_url = clean_text(match.group(0)).rstrip("\\.,);]")
        if stream_url and stream_url not in seen:
            seen.add(stream_url)
            urls.append(stream_url)
    return urls


def extract_dasfootball_m3u8_urls(html_text):
    return [url for url in extract_dasfootball_media_urls(html_text) if is_hls_url(url)]


def iter_dasfootball_jsonld_video_objects(html_text):
    text = html.unescape(html_text or "")
    for match in re.finditer(
        r'<script[^>]+type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
        text,
        re.I | re.S,
    ):
        raw_json = html.unescape(match.group(1)).strip()
        if not raw_json:
            continue
        try:
            payload = json.loads(raw_json)
        except Exception:
            continue
        stack = payload if isinstance(payload, list) else [payload]
        while stack:
            item = stack.pop(0)
            if isinstance(item, list):
                stack.extend(item)
                continue
            if not isinstance(item, dict):
                continue
            item_type = item.get("@type")
            if item_type == "VideoObject":
                yield item
            for value in item.values():
                if isinstance(value, (dict, list)):
                    stack.append(value)


def dasfootball_jsonld_channels(html_text, page_url, allowed_dates, source, base_url):
    channels = []
    for video in iter_dasfootball_jsonld_video_objects(html_text):
        title = clean_highlight_title(clean_text(video.get("name")) or title_from_url_slug(video.get("url")) or "DasFootball Highlight")
        post_url = clean_text(video.get("url")) or page_url
        event_date = parse_iso_to_ict_date(video.get("uploadDate")) or dasfootball_date_from_url(post_url)
        if event_date and event_date not in allowed_dates:
            continue
        raw_urls = []
        for key in ("embedUrl", "contentUrl", "url"):
            value = video.get(key)
            if isinstance(value, str):
                raw_urls.append(value)
        stream_urls = resolve_dasfootball_video_urls(urljoin(base_url, clean_text(url)) for url in raw_urls)
        stream_url = best_dasfootball_highlight_url(stream_urls)
        if not stream_url:
            continue
        logo = ""
        thumb = video.get("thumbnailUrl")
        if isinstance(thumb, list) and thumb:
            logo = clean_text(thumb[0])
        elif isinstance(thumb, str):
            logo = clean_text(thumb)
        channels.append(
            {
                "source": source,
                "name": title,
                "group": "Highlight | DasFootball",
                "logo": logo,
                "stream_url": stream_url,
                "referer": post_url,
                "user_agent": UA,
                "event_date": event_date,
                "skip_event_filter": True,
            }
        )
    return channels


def dasfootball_embedded_video_channels(html_text, page_url, allowed_dates, source, base_url):
    channels = []
    seen = set()
    text = html.unescape(decode_json_string(html_text or "").replace("\\/", "/").replace("\\u0026", "&"))
    pattern = re.compile(
        r'"name"\s*:\s*"(?P<title>(?:\\.|[^"\\])*)"'
        r'(?:(?!"@type"\s*:\s*"VideoObject").){0,1800}?'
        r'"url"\s*:\s*"(?P<post>https://dasfootball\.com/[^"]+)"'
        r'(?:(?!"@type"\s*:\s*"VideoObject").){0,1800}?'
        r'"embedUrl"\s*:\s*"(?P<stream>https?://[^"]+)"'
        r'(?:(?!"@type"\s*:\s*"VideoObject").){0,1800}?'
        r'"uploadDate"\s*:\s*"(?P<upload>[^"]+)"',
        re.I | re.S,
    )
    for match in pattern.finditer(text):
        stream_urls = resolve_dasfootball_video_urls([decode_json_string(match.group("stream"))])
        stream_url = best_dasfootball_highlight_url(stream_urls)
        if not stream_url:
            continue
        if stream_url in seen:
            continue
        post_url = clean_text(decode_json_string(match.group("post")).replace("\\/", "/")) or page_url
        event_date = parse_iso_to_ict_date(match.group("upload")) or dasfootball_date_from_url(post_url)
        if event_date and event_date not in allowed_dates:
            continue
        seen.add(stream_url)
        title = clean_highlight_title(decode_json_string(match.group("title")) or title_from_url_slug(post_url) or "DasFootball Highlight")
        channels.append(
            {
                "source": source,
                "name": title,
                "group": "Highlight | DasFootball",
                "logo": "",
                "stream_url": stream_url,
                "referer": post_url,
                "user_agent": UA,
                "event_date": event_date,
                "skip_event_filter": True,
            }
        )
    return channels


def collect_dasfootball_highlights():
    source = "DasFootballHighlight"
    base_url = DASFOOTBALL_BASE_URL.rstrip("/") + "/"
    allowed_dates = dasfootball_allowed_highlight_dates()
    page_urls = [
        base_url,
        urljoin(base_url, "football-highlights/"),
        urljoin(base_url, "highlights/"),
        urljoin(base_url, "premier-league-highlights/"),
        urljoin(base_url, "la-liga-highlights/"),
        urljoin(base_url, "bundesliga-highlights/"),
        urljoin(base_url, "serie-a-highlights/"),
        urljoin(base_url, "ligue-1-highlights/"),
        urljoin(base_url, "champions-league-highlights/"),
        urljoin(base_url, "europa-league-highlights/"),
        urljoin(base_url, "uefa-nations-league-highlights/"),
        urljoin(base_url, "dfb-pokal-highlights-202526/"),
        urljoin(base_url, "premier-league/"),
        urljoin(base_url, "la-liga/"),
        urljoin(base_url, "bundesliga/"),
        urljoin(base_url, "serie-a/"),
        urljoin(base_url, "ligue-1/"),
        urljoin(base_url, "champions-league/"),
        urljoin(base_url, "europa-league/"),
        urljoin(base_url, "world-cup/"),
        urljoin(base_url, "uefa-nations-league/"),
        urljoin(base_url, "other-leagues/"),
        urljoin(base_url, "feed.xml"),
        urljoin(base_url, "sitemap/posts.xml"),
    ]
    # The current site no longer exposes WordPress /page/N archives.
    page_urls = list(dict.fromkeys(page_urls))

    post_urls = []
    seen_posts = set()
    jsonld_channels = []
    seen_jsonld_streams = set()
    last_seed_title = ""
    for seed_url in DASFOOTBALL_SEED_URLS:
        seed_url = clean_text(seed_url)
        if not seed_url:
            continue
        if is_valid_highlight_url(seed_url):
            continue
        seed_date = dasfootball_date_from_url(seed_url)
        if seed_date and seed_date not in allowed_dates:
            continue
        if seed_url not in seen_posts:
            seen_posts.add(seed_url)
            post_urls.append(seed_url)
            last_seed_title = clean_highlight_title(title_from_url_slug(seed_url) or "")

    def fetch_archive(page_url):
        try:
            return dasfootball_fetch_text(page_url, page_url, timeout=20)
        except Exception as exc:
            log(f"[{source}] Archive failed {page_url}: {exc}")
            return ""

    with ThreadPoolExecutor(max_workers=8) as archive_executor:
        archive_html = list(archive_executor.map(fetch_archive, page_urls))
    for page_url, html_text in zip(page_urls, archive_html):
        log(f"[{source}] Fetch {page_url}")
        if not html_text:
            continue
        for channel in dasfootball_jsonld_channels(html_text, page_url, allowed_dates, source, base_url):
            stream_key = clean_text(channel.get("stream_url"))
            if not stream_key or stream_key in seen_jsonld_streams:
                continue
            seen_jsonld_streams.add(stream_key)
            jsonld_channels.append(channel)
        for channel in dasfootball_embedded_video_channels(html_text, page_url, allowed_dates, source, base_url):
            stream_key = clean_text(channel.get("stream_url"))
            if not stream_key or stream_key in seen_jsonld_streams:
                continue
            seen_jsonld_streams.add(stream_key)
            jsonld_channels.append(channel)
        for post_url in extract_dasfootball_highlight_urls(html_text, base_url):
            post_date = dasfootball_date_from_url(post_url)
            if post_date and post_date not in allowed_dates:
                continue
            if post_url in seen_posts:
                continue
            seen_posts.add(post_url)
            post_urls.append(post_url)
            if len(post_urls) >= max(1, DASFOOTBALL_HIGHLIGHT_LIMIT):
                break
        if len(post_urls) >= max(1, DASFOOTBALL_HIGHLIGHT_LIMIT):
            break

    def collect_post(post_url):
        try:
            html_text = dasfootball_fetch_text(post_url, post_url, timeout=25)
        except Exception as exc:
            log(f"[{source}] Match page failed {post_url}: {exc}")
            return []
        title = clean_highlight_title(title_from_html_page(html_text, title_from_url_slug(post_url) or "DasFootball Highlight"))
        title = re.sub(r"\s+(?:Highlights?|Full Match Replay).*$", "", title, flags=re.I).strip(" -|,") or title
        event_date = dasfootball_date_from_url(post_url)
        if event_date and event_date not in allowed_dates:
            return []
        logo_match = re.search(r'property="og:image"\s+content="([^"]+)"', html_text, re.I)
        logo = logo_match.group(1) if logo_match else ""
        stream_urls = resolve_dasfootball_video_urls(extract_dasfootball_media_urls(html_text))
        stream_url = best_dasfootball_highlight_url(stream_urls)
        if not stream_url:
            return []
        return [
            {
                "source": source,
                "name": title,
                "group": "Highlight | DasFootball",
                "logo": logo,
                "stream_url": stream_url,
                "referer": post_url,
                "user_agent": UA,
                "event_date": event_date,
                "skip_event_filter": True,
            }
        ]

    channels = []
    channels.extend(jsonld_channels)
    log(f"[{source}] Discovered {len(post_urls)} recent match pages; embedded videos: {len(jsonld_channels)}")
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(collect_post, post_url) for post_url in post_urls]
        for future in as_completed(futures):
            try:
                channels.extend(future.result())
            except Exception:
                continue

    log(f"[{source}] {len(channels)} raw links")
    return channels


def supersport_headers(referer=None):
    base_url = SUPERSPORT_BASE_URL.rstrip("/") + "/"
    return {
        "Accept": "text/html,application/xhtml+xml,application/json,*/*",
        "Origin": base_url.rstrip("/"),
        "Referer": referer or base_url,
        "User-Agent": UA,
    }


def supersport_allowed_highlight_dates():
    today = datetime.now(TZ_VN).date()
    return {today - timedelta(days=offset) for offset in range(max(0, SUPERSPORT_HIGHLIGHT_DAYS_BACK) + 1)}


def supersport_date_from_value(value):
    event_dt = parse_iso_to_ict_datetime(value)
    if event_dt:
        return event_dt.date()
    return date_from_text(clean_text(value))


def extract_supersport_video_urls(html_text, base_url):
    urls = []
    seen = set()
    text = html.unescape(decode_json_string(html_text or ""))
    patterns = (
        r"https?://supersport\.com/[a-z0-9-]+/video/[^\s'\"<>\\]+",
        r"""href=["']([^"']*?/[a-z0-9-]+/video/[^"']+)["']""",
    )
    for index, pattern in enumerate(patterns):
        for match in re.finditer(pattern, text, re.I):
            raw_url = match.group(1) if index else match.group(0)
            post_url = urljoin(base_url, html.unescape(raw_url)).split("#", 1)[0]
            post_url = clean_text(post_url).rstrip(".,);]")
            lower_url = post_url.lower()
            if not any(marker in lower_url for marker in ("highlight", "goals")):
                continue
            if post_url and post_url not in seen:
                seen.add(post_url)
                urls.append(post_url)
    return urls


def extract_supersport_embedded_video_posts(html_text, base_url):
    posts = []
    seen = set()
    text = html.unescape(decode_json_string(html_text or ""))
    pattern = re.compile(
        r'"documentId"\s*:\s*"(?P<document_id>[0-9a-f-]{32,36})"'
        r'(?:(?!"documentId").){0,2500}?'
        r'"publishedDate"\s*:\s*"(?P<published>[^"]+)"'
        r'(?:(?!"documentId").){0,2500}?'
        r'"title"\s*:\s*"(?P<title>(?:\\.|[^"\\])*)"'
        r'(?:(?!"documentId").){0,2500}?'
        r'"image"\s*:\s*"(?P<image>(?:\\.|[^"\\])*)"'
        r'(?:(?!"documentId").){0,2500}?'
        r'"slug"\s*:\s*"(?P<slug>[^"]+)"'
        r'(?:(?!"documentId").){0,1200}?'
        r'"sport"\s*:\s*"(?P<sport>[^"]+)"',
        re.I | re.S,
    )
    for match in pattern.finditer(text):
        document_id = clean_text(match.group("document_id"))
        slug = clean_text(match.group("slug"))
        sport = clean_text(match.group("sport") or "football").lower()
        if not document_id or not slug:
            continue
        title = clean_highlight_title(decode_json_string(match.group("title")))
        title_key = f"{title} {slug}".lower()
        if not any(marker in title_key for marker in ("highlight", "goals", "match-in-5")):
            continue
        event_date = supersport_date_from_value(match.group("published"))
        allowed_dates = supersport_allowed_highlight_dates()
        if event_date and event_date not in allowed_dates:
            continue
        sport = re.sub(r"[^a-z0-9-]+", "-", sport).strip("-") or "football"
        post_url = urljoin(base_url, f"{sport}/video/{document_id}/{slug}")
        if post_url in seen:
            continue
        seen.add(post_url)
        image = clean_text(decode_json_string(match.group("image")))
        posts.append(
            {
                "url": post_url,
                "title": title,
                "event_date": event_date,
                "logo": urljoin(base_url, image) if image else "",
            }
        )
    return posts


def supersport_daily_goal_exists(url, referer):
    headers = {
        "User-Agent": UA,
        "Accept": "application/vnd.apple.mpegurl,application/x-mpegURL,*/*",
        "Referer": referer,
    }
    try:
        if requests is not None:
            response = requests.head(url, headers=headers, timeout=2, allow_redirects=True)
        else:
            response = urllib_request("HEAD", url, headers=headers, timeout=2)
        if response.status_code in (200, 204, 206):
            return True
        if response.status_code not in (403, 405):
            return False
    except Exception:
        pass
    try:
        headers["Range"] = "bytes=0-512"
        response = request_get(url, headers=headers, timeout=3)
        text = getattr(response, "text", "") or ""
        return response.status_code in (200, 204, 206) and (
            "#EXTM3U" in text[:200] or url.lower().split("?", 1)[0].endswith(".m3u8")
        )
    except Exception:
        return False


def supersport_daily_goals_seed_channels(allowed_dates):
    source = "SuperSportHighlight"
    base_url = SUPERSPORT_BASE_URL.rstrip("/") + "/"
    channels = []
    code_labels = []
    for item in SUPERSPORT_DAILY_GOALS_CODES:
        if ":" in item:
            code, label = item.split(":", 1)
        else:
            code, label = item, item
        code = re.sub(r"[^A-Z0-9_]+", "", clean_text(code).upper())
        label = clean_text(label) or code
        if code:
            code_labels.append((code, label))
    today = datetime.now(TZ_VN).date()
    candidate_dates = [
        today - timedelta(days=offset)
        for offset in range(max(1, SUPERSPORT_DAILY_GOALS_LOOKBACK_DAYS))
    ]
    candidate_dates = [event_date for event_date in candidate_dates if event_date in allowed_dates]

    candidates = []
    for event_date in candidate_dates:
        stamp = event_date.strftime("%d%m%y")
        date_label = (
            event_date.strftime("%-d %B %Y")
            if os.name != "nt"
            else f"{event_date.day} {event_date.strftime('%B %Y')}"
        )
        for code, label in code_labels:
            stream_url = f"https://vod.supersport.com/2019/SOC_{stamp}_{code}_GOALS_500K.mp4.m3u8"
            candidates.append((event_date, date_label, label, stream_url))

    def build_if_exists(candidate):
        event_date, date_label, label, stream_url = candidate
        if SUPERSPORT_DAILY_GOALS_VALIDATE and not supersport_daily_goal_exists(stream_url, base_url):
            return None
        return {
            "source": source,
            "name": f"All Goals of the Day | {date_label} | {label}",
            "group": "Highlight | SuperSport",
            "logo": "",
            "stream_url": stream_url,
            "referer": base_url,
            "user_agent": UA,
            "event_date": event_date,
            "skip_event_filter": True,
        }

    with ThreadPoolExecutor(max_workers=min(10, max(1, len(candidates)))) as executor:
        futures = [executor.submit(build_if_exists, candidate) for candidate in candidates]
        for future in as_completed(futures):
            try:
                channel = future.result()
            except Exception:
                channel = None
            if channel:
                channels.append(channel)
    if channels:
        log(f"[SuperSportHighlight] Daily goals seeds {len(channels)}")
    return channels


def supersport_json_field(html_text, field):
    patterns = (
        rf'"{re.escape(field)}"\s*:\s*"((?:\\.|[^"\\])*)"',
        rf'{re.escape(field)}\\":\\"((?:\\\\.|[^\\"])*)\\"',
    )
    for pattern in patterns:
        match = re.search(pattern, html_text or "", re.I | re.S)
        if match:
            return clean_text(html.unescape(decode_json_string(match.group(1))))
    return ""


def extract_supersport_video_payload(html_text, page_url):
    source_url = supersport_json_field(html_text, "videoSource")
    title = supersport_json_field(html_text, "videoTitle")
    video_date = supersport_json_field(html_text, "videoDate") or supersport_json_field(html_text, "firstPublishedDate")
    image = supersport_json_field(html_text, "featuredImage") or supersport_json_field(html_text, "image")
    if not source_url:
        stream_urls = []
        text = html.unescape(decode_json_string(html_text or ""))
        for match in re.finditer(r"https?://vod\.supersport\.com/[^\s'\"<>{}\\,\]]+?\.m3u8", text, re.I):
            stream_url = clean_text(match.group(0).replace("\\/", "/")).rstrip(".,);]")
            if is_valid_highlight_url(stream_url) and stream_url not in stream_urls:
                stream_urls.append(stream_url)
        source_url = best_highlight_url(stream_urls)
    if not title:
        title = title_from_html_page(html_text, title_from_url_slug(page_url) or "SuperSport Highlight")
    title = clean_highlight_title(title)
    return {
        "title": title,
        "stream_url": source_url,
        "event_date": supersport_date_from_value(video_date),
        "logo": urljoin(SUPERSPORT_BASE_URL.rstrip("/") + "/", image) if image else "",
    }


def fetch_supersport_json(path, params=None):
    url = urljoin(SUPERSPORT_BASE_URL.rstrip("/") + "/", "apix/" + path.lstrip("/"))
    if params:
        url = f"{url}?{urlencode(params)}"
    try:
        response = request_get(
            url,
            headers=supersport_headers(SUPERSPORT_VIDEO_URL),
            timeout=25,
        )
        if response.status_code == 204:
            return None
        if response.status_code != 200:
            log(f"[SuperSportHighlight] HTTP {response.status_code} {url}")
            return None
        return response.json()
    except Exception as exc:
        log(f"[SuperSportHighlight] JSON error {url}: {exc}")
        return None


def supersport_feed_posts(base_url, allowed_dates):
    posts = []
    seen = set()
    page_size = max(1, SUPERSPORT_FEED_PAGE_SIZE)
    feed_items = []
    for page in range(max(1, SUPERSPORT_FEED_PAGES)):
        data = fetch_supersport_json(
            "feed/v6/newsvideos",
            {"top": page_size, "skip": page * page_size, "type": "video"},
        )
        feed = data.get("feed") if isinstance(data, dict) else []
        if not isinstance(feed, list) or not feed:
            break
        for item in feed:
            if not isinstance(item, dict):
                continue
            feed_id = clean_text(item.get("feedId"))
            if not feed_id or feed_id in seen:
                continue
            published_date = supersport_date_from_value(item.get("datePublished"))
            if published_date and published_date not in allowed_dates:
                continue
            seen.add(feed_id)
            feed_items.append((feed_id, published_date))

    def resolve_summary(feed_item):
        feed_id, published_date = feed_item
        summary = fetch_supersport_json(f"content/v5.1/video/{feed_id}/summary") or {}
        title = clean_highlight_title(clean_text(summary.get("title")))
        slug = clean_text(summary.get("url"))
        title_key = f"{title} {slug}".lower()
        if not any(marker in title_key for marker in ("highlight", "goals")):
            return None
        event_date = supersport_date_from_value(summary.get("publishedDate")) or published_date
        if event_date and event_date not in allowed_dates:
            return None
        post_url = urljoin(base_url, slug.lstrip("/")) if slug.startswith("/") else ""
        if not post_url:
            sport_slug = clean_text(summary.get("sport") or summary.get("sportName") or "football").lower()
            sport_slug = re.sub(r"[^a-z0-9-]+", "-", sport_slug).strip("-") or "football"
            post_url = urljoin(base_url, f"{sport_slug}/video/{feed_id}/{slug}".strip("/"))
        image = clean_text(summary.get("image"))
        return {
            "url": post_url,
            "title": title,
            "event_date": event_date,
            "logo": urljoin(base_url, image) if image else "",
        }

    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(resolve_summary, item) for item in feed_items]
        for future in as_completed(futures):
            try:
                post = future.result()
            except Exception:
                post = None
            if not post:
                continue
            posts.append(post)
            if len(posts) >= max(1, SUPERSPORT_HIGHLIGHT_LIMIT):
                break
    log(f"[SuperSportHighlight] Feed posts {len(posts)} from {len(feed_items)} videos")
    return posts


def collect_supersport_highlights():
    source = "SuperSportHighlight"
    base_url = SUPERSPORT_BASE_URL.rstrip("/") + "/"
    allowed_dates = supersport_allowed_highlight_dates()
    page_urls = []
    for page_url in [*SUPERSPORT_VIDEO_URLS, SUPERSPORT_VIDEO_URL, base_url]:
        page_url = clean_text(page_url)
        if page_url and page_url not in page_urls:
            page_urls.append(page_url)
    post_urls = []
    seen_posts = set()
    direct_seed_urls = []
    last_seed_title = ""
    daily_goal_channels = supersport_daily_goals_seed_channels(allowed_dates)

    for seed_url in SUPERSPORT_SEED_URLS:
        seed_url = clean_text(seed_url)
        if not seed_url:
            continue
        if is_valid_highlight_url(seed_url):
            if all(existing_url != seed_url for existing_url, _title in direct_seed_urls):
                direct_seed_urls.append((seed_url, last_seed_title))
            continue
        if re.search(r"/[a-z0-9-]+/video/", seed_url, re.I) and seed_url not in seen_posts:
            seen_posts.add(seed_url)
            post_urls.append({"url": seed_url, "title": "", "event_date": None, "logo": ""})
            last_seed_title = clean_highlight_title(title_from_url_slug(seed_url) or "")

    for post in supersport_feed_posts(base_url, allowed_dates):
        post_url = post.get("url")
        if not post_url or post_url in seen_posts:
            continue
        seen_posts.add(post_url)
        post_urls.append(post)
        if len(post_urls) >= max(1, SUPERSPORT_HIGHLIGHT_LIMIT):
            break

    for page_url in page_urls:
        log(f"[{source}] Fetch {page_url}")
        try:
            html_text = fetch_text(page_url, headers=supersport_headers(page_url), timeout=35)
        except Exception:
            continue
        for post in extract_supersport_embedded_video_posts(html_text, base_url):
            post_url = post.get("url")
            if not post_url or post_url in seen_posts:
                continue
            seen_posts.add(post_url)
            post_urls.append(post)
            if len(post_urls) >= max(1, SUPERSPORT_HIGHLIGHT_LIMIT):
                break
        if len(post_urls) >= max(1, SUPERSPORT_HIGHLIGHT_LIMIT):
            break
        for post_url in extract_supersport_video_urls(html_text, base_url):
            if post_url in seen_posts:
                continue
            seen_posts.add(post_url)
            post_urls.append({"url": post_url, "title": "", "event_date": None, "logo": ""})
            if len(post_urls) >= max(1, SUPERSPORT_HIGHLIGHT_LIMIT):
                break
        if len(post_urls) >= max(1, SUPERSPORT_HIGHLIGHT_LIMIT):
            break

    def direct_seed_channel(stream_url, seed_title=""):
        event_date = supersport_date_from_media_url(stream_url)
        if event_date and event_date not in allowed_dates:
            return None
        return {
            "source": source,
            "name": seed_title or title_from_stream_url(stream_url, "SuperSport Highlight"),
            "group": "Highlight | SuperSport",
            "logo": "",
            "stream_url": stream_url,
            "referer": base_url,
            "user_agent": UA,
            "event_date": event_date,
            "skip_event_filter": True,
        }

    def collect_post(post):
        post_url = post.get("url") if isinstance(post, dict) else clean_text(post)
        try:
            html_text = fetch_text(post_url, headers=supersport_headers(post_url), timeout=25)
        except Exception:
            return []
        payload = extract_supersport_video_payload(html_text, post_url)
        stream_url = clean_text(payload.get("stream_url"))
        if not is_valid_highlight_url(stream_url):
            return []
        event_date = payload.get("event_date") or (post.get("event_date") if isinstance(post, dict) else None)
        if event_date and event_date not in allowed_dates:
            return []
        title = payload.get("title") or (post.get("title") if isinstance(post, dict) else "")
        logo = payload.get("logo") or (post.get("logo") if isinstance(post, dict) else "")
        return [
            {
                "source": source,
                "name": title or title_from_url_slug(post_url) or "SuperSport Highlight",
                "group": "Highlight | SuperSport",
                "logo": logo or "",
                "stream_url": stream_url,
                "referer": post_url,
                "user_agent": UA,
                "event_date": event_date,
                "skip_event_filter": True,
            }
        ]

    channels = []
    channels.extend(daily_goal_channels)
    channels.extend(
        channel
        for stream_url, seed_title in direct_seed_urls
        for channel in [direct_seed_channel(stream_url, seed_title)]
        if channel
    )
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(collect_post, post_url) for post_url in post_urls]
        for future in as_completed(futures):
            try:
                channels.extend(future.result())
            except Exception:
                continue

    log(f"[{source}] {len(channels)} raw links")
    return channels


def footballorgin_headers(referer=None):
    base_url = FOOTBALLORGIN_BASE_URL.rstrip("/") + "/"
    return {
        "Accept": "application/json,text/html,application/xhtml+xml,*/*",
        "Origin": base_url.rstrip("/"),
        "Referer": referer or base_url,
        "User-Agent": UA,
    }


def footballorgin_allowed_highlight_dates():
    today = datetime.now(TZ_VN).date()
    return {today - timedelta(days=offset) for offset in range(max(0, FOOTBALLORGIN_HIGHLIGHT_DAYS_BACK) + 1)}


def footballorgin_get(url, referer=None, timeout=25):
    if requests is None:
        return request_get(url, headers=footballorgin_headers(referer), timeout=timeout)
    last_error = None
    for attempt in range(1, 4):
        try:
            with warnings.catch_warnings():
                warnings.simplefilter("ignore")
                return requests.get(
                    url,
                    headers=footballorgin_headers(referer),
                    timeout=timeout,
                    verify=False,
                    allow_redirects=True,
                )
        except Exception as exc:
            last_error = exc
            time.sleep(0.5 * attempt)
    raise last_error


def extract_dailymotion_ids(text):
    text = html.unescape(decode_json_string(text or ""))
    ids = []
    seen = set()
    patterns = (
        r"dailymotion\.com/(?:embed/)?video/([A-Za-z0-9]+)",
        r"geo\.dailymotion\.com/player\.html\?video=([A-Za-z0-9]+)",
        r"[?&]video=([A-Za-z0-9]+)",
    )
    for pattern in patterns:
        for match in re.finditer(pattern, text, re.I):
            video_id = clean_text(match.group(1))
            if video_id and video_id not in seen:
                seen.add(video_id)
                ids.append(video_id)
    return ids


def resolve_dailymotion_hls(video_id, referer):
    metadata_url = f"https://www.dailymotion.com/player/metadata/video/{video_id}"
    try:
        data = request_get(
            metadata_url,
            headers={"Accept": "application/json,*/*", "Referer": referer or FOOTBALLORGIN_BASE_URL},
            timeout=20,
        ).json()
    except Exception:
        return ""
    qualities = data.get("qualities") if isinstance(data, dict) else {}
    candidates = []
    if isinstance(qualities, dict):
        for quality in ("auto", "1080", "720", "480", "380", "240"):
            for item in qualities.get(quality) or []:
                if isinstance(item, dict):
                    stream_url = clean_text(item.get("url"))
                    if is_valid_highlight_url(stream_url):
                        candidates.append(stream_url)
    return best_highlight_url(candidates)


def footballorgin_date_from_value(value):
    event_dt = parse_iso_to_ict_datetime(value)
    if event_dt:
        return event_dt.date()
    return date_from_text(value)


def footballorgin_search_posts(allowed_dates):
    base_url = FOOTBALLORGIN_BASE_URL.rstrip("/") + "/"
    posts = []
    seen = set()
    page_size = max(1, min(100, FOOTBALLORGIN_PAGE_SIZE))
    for page in range(1, max(1, FOOTBALLORGIN_PAGES) + 1):
        api_url = urljoin(
            base_url,
            f"wp-json/wp/v2/posts?search=highlights&per_page={page_size}&page={page}&_fields=id,date,link,title",
        )
        try:
            response = footballorgin_get(api_url, base_url, timeout=25)
        except Exception as exc:
            log(f"[FootballOrginHighlight] WP error {api_url}: {exc}")
            continue
        if response.status_code != 200:
            log(f"[FootballOrginHighlight] HTTP {response.status_code} {api_url}")
            continue
        try:
            items = response.json()
        except Exception:
            continue
        if not isinstance(items, list) or not items:
            break
        for item in items:
            if not isinstance(item, dict):
                continue
            post_url = clean_text(item.get("link"))
            if not post_url or post_url in seen:
                continue
            raw_title = item.get("title", {}).get("rendered") if isinstance(item.get("title"), dict) else item.get("title")
            title = clean_highlight_title(html.unescape(re.sub(r"<.*?>", " ", clean_text(raw_title))))
            event_date = footballorgin_date_from_value(item.get("date")) or footballorgin_date_from_value(title)
            if event_date and event_date not in allowed_dates:
                continue
            seen.add(post_url)
            posts.append({"url": post_url, "title": title, "event_date": event_date})
            if len(posts) >= max(1, FOOTBALLORGIN_HIGHLIGHT_LIMIT):
                return posts
    return posts


def collect_footballorgin_highlights():
    source = "FootballOrginHighlight"
    base_url = FOOTBALLORGIN_BASE_URL.rstrip("/") + "/"
    allowed_dates = footballorgin_allowed_highlight_dates()
    posts = footballorgin_search_posts(allowed_dates)
    log(f"[{source}] Candidate posts {len(posts)}")

    def collect_post(post):
        post_url = post.get("url")
        try:
            response = footballorgin_get(post_url, base_url, timeout=25)
        except Exception:
            return []
        if response.status_code != 200:
            return []
        html_text = response.text
        title = post.get("title") or clean_highlight_title(title_from_html_page(html_text, title_from_url_slug(post_url)))
        event_date = post.get("event_date") or footballorgin_date_from_value(title)
        if event_date and event_date not in allowed_dates:
            return []
        logo_match = re.search(r'property="og:image"\s+content="([^"]+)"', html_text, re.I)
        logo = logo_match.group(1) if logo_match else ""
        results = []
        for video_id in extract_dailymotion_ids(html_text):
            stream_url = resolve_dailymotion_hls(video_id, post_url)
            if not stream_url:
                continue
            results.append(
                {
                    "source": source,
                    "name": title or f"FootballOrigin {video_id}",
                    "group": "Highlight | FootballOrigin",
                    "logo": logo,
                    "stream_url": stream_url,
                    "referer": post_url,
                    "user_agent": UA,
                    "event_date": event_date,
                    "dailymotion_id": video_id,
                    "skip_event_filter": True,
                }
            )
        return results

    channels = []
    for post in posts:
        try:
            channels.extend(collect_post(post))
        except Exception:
            continue
    log(f"[{source}] {len(channels)} raw links")
    return channels


def ninety_phutzi_date_from_url_or_title(value):
    text = clean_text(value)
    today = datetime.now(TZ_VN).date()
    patterns = (
        r"(?<!\d)(\d{1,2})(\d{2})[-_/](\d{1,2})[-_/](\d{1,2})(?!\d)",
        r"(?<!\d)(\d{1,2})[:h](\d{2})[-_/\s]+(\d{1,2})[-_/](\d{1,2})(?!\d)",
        r"(?<!\d)(\d{1,2})[-_/](\d{1,2})(?:[-_/](20\d{2}))?(?!\d)",
    )
    for index, pattern in enumerate(patterns):
        match = re.search(pattern, text)
        if not match:
            continue
        if index < 2:
            day, month = match.group(3), match.group(4)
            year = today.year
        else:
            day, month = match.group(1), match.group(2)
            year = int(match.group(3)) if match.group(3) else today.year
        try:
            return datetime(year, int(month), int(day), tzinfo=TZ_VN).date()
        except Exception:
            continue
    return date_from_text(text)


def extract_90phutzi_highlight_urls(html_text, base_url):
    urls = []
    seen = set()
    text = html.unescape(decode_json_string(html_text or ""))
    for match in re.finditer(r"https?://90phut[a-z0-9-]*\.tv/highlight/[^\s'\"<>\\]+/?", text, re.I):
        url = clean_text(match.group(0)).rstrip(".,);]")
        if url not in seen:
            seen.add(url)
            urls.append(url)
    for match in re.finditer(r"""href=["']([^"']*?/highlight/[^"']+)["']""", text, re.I):
        url = urljoin(base_url, html.unescape(match.group(1))).split("#", 1)[0]
        if url not in seen:
            seen.add(url)
            urls.append(url)
    return urls


def extract_90phutzi_m3u8_urls(html_text):
    urls = []
    seen = set()
    text = html.unescape(decode_json_string(html_text or ""))
    for match in re.finditer(r"https?://[^\s'\"<>{}\\,\]]+?\.m3u8(?:\?[^\s'\"<>{}\\,\]]*)?", text, re.I):
        stream_url = clean_text(match.group(0).replace("\\/", "/")).rstrip(".,);]")
        if is_valid_highlight_url(stream_url) and stream_url not in seen:
            seen.add(stream_url)
            urls.append(stream_url)
    return urls


def extract_90phutzi_embed_urls(html_text, base_url):
    urls = []
    seen = set()
    text = html.unescape(decode_json_string(html_text or ""))
    for match in re.finditer(r"https?://app\.videas\.fr/embed/media/[^\s'\"<>\\]+", text, re.I):
        embed_url = clean_text(match.group(0)).rstrip(".,);]")
        if embed_url not in seen:
            seen.add(embed_url)
            urls.append(embed_url)
    for match in re.finditer(r"""(?:src|data-src)=["']([^"']*app\.videas\.fr/embed/media/[^"']+)["']""", text, re.I):
        embed_url = urljoin(base_url, html.unescape(match.group(1))).rstrip(".,);]")
        if embed_url not in seen:
            seen.add(embed_url)
            urls.append(embed_url)
    return urls


def expand_90phutzi_variant_urls(master_url, referer):
    urls = []
    try:
        playlist_text = fetch_text(master_url, headers=ninety_phutzi_headers(referer), timeout=20)
    except Exception:
        return urls
    if "#EXT-X-STREAM-INF" not in playlist_text:
        return urls
    for raw_line in playlist_text.splitlines():
        line = clean_text(raw_line)
        if not line or line.startswith("#"):
            continue
        variant_url = urljoin(master_url, line)
        if is_valid_highlight_url(variant_url) and variant_url not in urls:
            urls.append(variant_url)
    return urls


def collect_90phutzi_highlights():
    source = "90PhutHighlight"
    base_url = NINETY_PHUTZI_BASE_URL.rstrip("/") + "/"
    allowed_dates = ninety_phutzi_allowed_highlight_dates()
    page_urls = [urljoin(base_url, "highlight/"), urljoin(base_url, "highlights/"), base_url]
    for page in range(2, max(1, NINETY_PHUTZI_HIGHLIGHT_PAGES) + 1):
        page_urls.append(urljoin(base_url, f"highlight/page/{page}/"))

    post_urls = []
    seen_posts = set()
    direct_seed_urls = []
    last_seed_title = ""
    for seed_url in NINETY_PHUTZI_SEED_URLS:
        seed_url = clean_text(seed_url)
        if not seed_url:
            continue
        if is_valid_highlight_url(seed_url):
            if all(existing_url != seed_url for existing_url, _title in direct_seed_urls):
                direct_seed_urls.append((seed_url, last_seed_title))
            continue
        if "/highlight/" in seed_url and seed_url not in seen_posts:
            post_date = ninety_phutzi_date_from_url_or_title(seed_url)
            if not post_date or post_date in allowed_dates:
                seen_posts.add(seed_url)
                post_urls.append(seed_url)
                last_seed_title = clean_highlight_title(title_from_url_slug(seed_url) or "")

    for page_url in page_urls:
        log(f"[{source}] Fetch {page_url}")
        try:
            html_text = fetch_text(page_url, headers=ninety_phutzi_headers(page_url), timeout=30)
        except Exception:
            continue
        for post_url in extract_90phutzi_highlight_urls(html_text, base_url):
            post_date = ninety_phutzi_date_from_url_or_title(post_url)
            if post_date not in allowed_dates:
                continue
            if post_url in seen_posts:
                continue
            seen_posts.add(post_url)
            post_urls.append(post_url)
            if len(post_urls) >= max(1, NINETY_PHUTZI_HIGHLIGHT_LIMIT):
                break
        if len(post_urls) >= max(1, NINETY_PHUTZI_HIGHLIGHT_LIMIT):
            break

    def direct_seed_channel(stream_url, seed_title=""):
        title = seed_title or title_from_url_slug(stream_url) or "90Phut Highlight"
        event_date = ninety_phutzi_date_from_url_or_title(stream_url)
        return {
            "source": source,
            "name": clean_highlight_title(title),
            "group": "Highlight | 90Phut",
            "logo": "",
            "stream_url": stream_url,
            "referer": base_url,
            "user_agent": UA,
            "event_date": event_date,
            "skip_event_filter": True,
        }

    def collect_post(post_url):
        try:
            html_text = fetch_text(post_url, headers=ninety_phutzi_headers(post_url), timeout=25)
        except Exception:
            return []
        title = clean_highlight_title(title_from_html_page(html_text, title_from_url_slug(post_url) or "90Phut Highlight"))
        event_date = ninety_phutzi_date_from_url_or_title(post_url) or ninety_phutzi_date_from_url_or_title(title)
        if event_date not in allowed_dates:
            return []
        logo_match = re.search(r'property="og:image"\s+content="([^"]+)"', html_text, re.I)
        logo = logo_match.group(1) if logo_match else ""
        stream_urls = extract_90phutzi_m3u8_urls(html_text)
        for embed_url in extract_90phutzi_embed_urls(html_text, base_url):
            try:
                embed_html = fetch_text(embed_url, headers=ninety_phutzi_headers(post_url), timeout=25)
            except Exception:
                continue
            for stream_url in extract_90phutzi_m3u8_urls(embed_html):
                if stream_url not in stream_urls:
                    stream_urls.append(stream_url)
                for variant_url in expand_90phutzi_variant_urls(stream_url, embed_url):
                    if variant_url not in stream_urls:
                        stream_urls.append(variant_url)
        result = []
        stream_url = best_highlight_url(stream_urls)
        if not stream_url:
            return []
        for idx, stream_url in enumerate([stream_url], 1):
            result.append(
                {
                    "source": source,
                    "name": f"{title} | Link {idx}",
                    "group": "Highlight | 90Phut",
                    "logo": logo,
                    "stream_url": stream_url,
                    "referer": post_url,
                    "user_agent": UA,
                    "event_date": event_date,
                    "skip_event_filter": True,
                }
            )
        return result

    channels = []
    channels.extend(direct_seed_channel(stream_url, seed_title) for stream_url, seed_title in direct_seed_urls)
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(collect_post, post_url) for post_url in post_urls]
        for future in as_completed(futures):
            try:
                channels.extend(future.result())
            except Exception:
                continue

    log(f"[{source}] {len(channels)} raw links")
    return channels


def h24_headers(referer=None):
    base_url = H24_BASE_URL.rstrip("/") + "/"
    return {
        "Accept": "text/html,application/xhtml+xml,application/json,*/*",
        "Origin": base_url.rstrip("/"),
        "Referer": referer or base_url,
        "User-Agent": UA,
    }


def h24_allowed_highlight_dates():
    today = datetime.now(TZ_VN).date()
    return {today - timedelta(days=offset) for offset in range(max(0, H24_HIGHLIGHT_DAYS_BACK) + 1)}


def h24_date_from_media_url(url):
    match = re.search(r"/(20\d{2})-(\d{1,2})-(\d{1,2})/", clean_text(url))
    if not match:
        return None
    try:
        return datetime(int(match.group(1)), int(match.group(2)), int(match.group(3)), tzinfo=TZ_VN).date()
    except Exception:
        return None


def h24_date_from_article_html(html_text):
    patterns = (
        r'property="article:published_time"\s+content="([^"]+)"',
        r'itemprop="datePublished"\s+content="([^"]+)"',
        r'"datePublished"\s*:\s*"([^"]+)"',
        r'(\d{1,2}/\d{1,2}/20\d{2})',
    )
    for pattern in patterns:
        match = re.search(pattern, html_text or "", re.I)
        if not match:
            continue
        parsed_dt = parse_iso_to_ict_datetime(match.group(1)) or datetime_from_text(match.group(1))
        if parsed_dt:
            return parsed_dt.date()
        parsed_date = date_from_text(match.group(1))
        if parsed_date:
            return parsed_date
    return None


def extract_h24_article_urls(html_text, base_url):
    urls = []
    seen = set()
    text = html.unescape(html_text or "")

    patterns = (
        r"""href=["']([^"']+\.html)["']""",
        r'''"v_url"\s*:\s*"([^"]+\.html)"''',
        r'''"url"\s*:\s*"([^"]+\.html)"''',
    )
    for pattern in patterns:
        matches = re.finditer(pattern, text, re.I | re.S)
        for match in matches:
            raw_url = decode_json_string(match.group(1)).replace("\\/", "/")
            article_url = urljoin(base_url, raw_url).split("#", 1)[0]
            if "24h.com.vn" not in article_url or article_url in seen:
                continue
            if not any(part in article_url.lower() for part in ("/bong-da/", "/the-thao/", "/tennis", "/bong-chuyen")):
                continue
            seen.add(article_url)
            urls.append(article_url)
    return urls


def extract_h24_sitemap_article_urls(xml_text):
    urls = []
    seen = set()
    text = html.unescape(xml_text or "")
    for match in re.finditer(r"<loc>\s*([^<]+\.html)\s*</loc>", text, re.I):
        article_url = clean_text(match.group(1))
        if not article_url or article_url in seen:
            continue
        lower_url = article_url.lower()
        if "24h.com.vn" not in lower_url:
            continue
        if not any(part in lower_url for part in ("/bong-da/", "/the-thao/", "/tennis", "/bong-chuyen")):
            continue
        seen.add(article_url)
        urls.append(article_url)
        if len(urls) >= max(1, H24_SITEMAP_LIMIT):
            break
    return urls


def extract_h24_video_sitemap_urls(xml_text):
    results = []
    seen = set()
    text = html.unescape(xml_text or "")
    for block_match in re.finditer(r"<url>\s*(.*?)\s*</url>", text, re.I | re.S):
        block = decode_json_string(block_match.group(1))
        loc_match = re.search(r"<loc>\s*([^<]+)\s*</loc>", block, re.I)
        media_match = re.search(r"<video:content_loc>\s*([^<]+)\s*</video:content_loc>", block, re.I)
        title_match = re.search(r"<video:title>\s*([^<]+)\s*</video:title>", block, re.I)
        thumb_match = re.search(r"<video:thumbnail_loc>\s*([^<]+)\s*</video:thumbnail_loc>", block, re.I)
        pub_match = re.search(r"<video:publication_date>\s*([^<]+)\s*</video:publication_date>", block, re.I)
        category_match = re.search(r"<video:category>\s*([^<]+)\s*</video:category>", block, re.I)
        if not media_match:
            continue
        article_url = clean_text(loc_match.group(1) if loc_match else "")
        media_url = clean_text(media_match.group(1).replace("\\/", "/"))
        lower_article = article_url.lower()
        lower_media = media_url.lower()
        if "24h.com.vn" not in lower_article and "cdn.24h.com.vn" not in lower_media:
            continue
        if not any(part in lower_article for part in ("/bong-da/", "/the-thao/", "/tennis", "/bong-chuyen")):
            continue
        if not H24_INCLUDE_MP4 and lower_media.split("?", 1)[0].endswith(".mp4"):
            continue
        if not is_valid_highlight_url(media_url):
            continue
        media_date = h24_date_from_media_url(media_url)
        pub_dt = parse_iso_to_ict_datetime(pub_match.group(1)) if pub_match else None
        event_date = media_date or (pub_dt.date() if pub_dt else None)
        if event_date not in h24_allowed_highlight_dates():
            continue
        family_key = h24_variant_family_key(media_url)
        if family_key in seen:
            continue
        seen.add(family_key)
        title = clean_highlight_title(title_match.group(1) if title_match else title_from_url_slug(article_url) or "24h Highlight")
        category = clean_text(category_match.group(1) if category_match else "")
        if category and category.lower() not in text_key(title):
            title = f"{title} ({category})"
        results.append(
            {
                "article_url": article_url,
                "media_url": media_url,
                "title": title,
                "logo": clean_text(thumb_match.group(1) if thumb_match else ""),
                "event_date": event_date,
            }
        )
        if len(results) >= max(1, H24_VIDEO_SITEMAP_LIMIT):
            break
    return results


def h24_video_sitemap_urls():
    base_url = H24_BASE_URL.rstrip("/") + "/"
    index_url = urljoin(base_url, "sitemap-video.xml")
    try:
        index_text = fetch_text(index_url, headers=h24_headers(base_url), timeout=30)
    except Exception:
        return []
    urls = []
    for match in re.finditer(r"<loc>\s*([^<]+sitemap-video-[^<]+\.xml)\s*</loc>", index_text, re.I):
        sitemap_url = clean_text(match.group(1))
        if sitemap_url and sitemap_url not in urls:
            urls.append(sitemap_url)
        if len(urls) >= max(1, H24_VIDEO_SITEMAP_FILES):
            break
    return urls


def is_h24_highlight_article(article_url, title):
    text = compact_text_key(f"{article_url} {title}")
    needles = (
        "videobongda",
        "videotennis",
        "videobongchuyen",
        "videothethao",
        "highlight",
        "hightlight",
    )
    return any(needle in text for needle in needles)


def prioritize_h24_article_urls(article_urls):
    def rank(article_url):
        key = compact_text_key(article_url)
        if "videobongda" in key:
            return 0
        if any(token in key for token in ("videotennis", "videobongchuyen", "videothethao", "highlight", "hightlight")):
            return 1
        if "video" in key:
            return 2
        return 3

    return sorted(article_urls, key=lambda article_url: (rank(article_url), article_url))


def extract_h24_category_urls(html_text, base_url):
    urls = []
    seen = set()
    text = html.unescape(html_text or "")
    for match in re.finditer(r"""href=["']([^"']*video[^"']*c\d+(?:e\d+)?\.html)["']""", text, re.I):
        category_url = urljoin(base_url, match.group(1)).split("#", 1)[0]
        if "24h.com.vn" not in category_url or category_url in seen:
            continue
        seen.add(category_url)
        urls.append(category_url)
    return urls


def normalize_h24_ajax_url(value):
    value = html.unescape(unquote(clean_text(value))).replace("\\/", "/")
    if not value:
        return ""
    if value.startswith("//"):
        value = "https:" + value
    if value.startswith("/"):
        return urljoin("https://24h.24hstatic.com/", value.lstrip("/"))
    if value.startswith("https://www.24h.com.vn/ajax/"):
        return value.replace("https://www.24h.com.vn/ajax/", "https://24h.24hstatic.com/ajax/", 1)
    if value.startswith("https://24h.24hstatic.com/"):
        return value.replace("https://24h.24hstatic.com//", "https://24h.24hstatic.com/")
    return ""


def h24_ajax_dedupe_key(ajax_url):
    parsed = urlparse(ajax_url)
    query = parse_qs(parsed.query, keep_blank_values=True)
    query.pop("t", None)
    normalized_query = []
    for key in sorted(query):
        for value in query[key]:
            normalized_query.append((key, value))
    return parsed._replace(query=urlencode(normalized_query, doseq=True)).geturl().rstrip("?&")


def h24_ajax_page_variants(ajax_url):
    ajax_url = normalize_h24_ajax_url(ajax_url)
    urls = [ajax_url] if ajax_url else []

    def add_variant(pattern):
        match = re.search(pattern, ajax_url)
        if not match:
            return
        current_page = int(match.group("page"))
        for page in range(1, max(1, H24_AJAX_PAGE_LIMIT) + 1):
            if page == current_page:
                continue
            variant = ajax_url[: match.start("page")] + str(page) + ajax_url[match.end("page") :]
            if variant not in urls:
                urls.append(variant)

    add_variant(r"/ajax/box_template_tin_noi_bat/index/\d+/(?P<page>\d+)/")
    add_variant(r"/ajax/box_bai_viet_trang_su_kien/index/\d+/\d+/(?P<page>\d+)/")
    return urls


def extract_h24_ajax_urls(html_text):
    urls = []
    seen = set()
    text = html.unescape(html_text or "")
    patterns = (
        r"AjaxAction\(\s*['\"][^'\"]+['\"]\s*,\s*['\"]([^'\"]+/ajax/[^'\"]+)['\"]",
        r"""(?:value|data-url)=["']([^"']+/ajax/[^"']+)["']""",
    )
    for pattern in patterns:
        for match in re.finditer(pattern, text, re.I | re.S):
            for ajax_url in h24_ajax_page_variants(match.group(1)):
                dedupe_key = h24_ajax_dedupe_key(ajax_url)
                if not ajax_url or dedupe_key in seen:
                    continue
                seen.add(dedupe_key)
                urls.append(ajax_url)
    return urls


def extract_h24_media_urls(html_text):
    urls = []
    seen = set()
    text = html.unescape(decode_json_string(html_text or ""))
    media_pattern = r"https?://cdn\.24h\.com\.vn/[^\s'\"<>{}\\,\]]+?\.(?:m3u8|mp4)(?:\?[^\s'\"<>{}\\,\]]*)?"
    if not H24_INCLUDE_MP4:
        media_pattern = r"https?://cdn\.24h\.com\.vn/[^\s'\"<>{}\\,\]]+?\.m3u8(?:\?[^\s'\"<>{}\\,\]]*)?"
    for match in re.finditer(media_pattern, text, re.I):
        stream_url = clean_text(match.group(0).replace("\\/", "/")).rstrip(".,);]")
        if "/videoclip/" not in stream_url.lower():
            continue
        if is_valid_highlight_url(stream_url) and stream_url not in seen:
            seen.add(stream_url)
            urls.append(stream_url)
    return urls


def extract_h24_m3u8_urls(html_text):
    return [url for url in extract_h24_media_urls(html_text) if is_hls_url(url)]


def load_h24_highlight_cache():
    try:
        payload = json.loads(H24_HIGHLIGHT_CACHE.read_text(encoding="utf-8"))
    except Exception:
        return []
    rows = payload.get("channels") if isinstance(payload, dict) else None
    if not isinstance(rows, list):
        return []
    today = datetime.now(TZ_VN).date()
    channels = []
    for row in rows:
        if not isinstance(row, dict) or not is_valid_highlight_url(row.get("stream_url")):
            continue
        first_seen = parse_iso_to_ict_date(row.get("first_seen"))
        if not first_seen:
            continue
        if today >= first_seen + timedelta(days=max(1, H24_HIGHLIGHT_RETENTION_DAYS)):
            continue
        channel = {field: row.get(field, "") for field in SOURCE_CACHE_FIELDS}
        channel["source"] = "24hHighlight"
        channel["group"] = "Highlight | 24h"
        channel["first_seen"] = first_seen.isoformat()
        channels.append(channel)
    return channels


def merge_and_save_h24_highlight_cache(fresh_channels):
    today = datetime.now(TZ_VN).date()
    cached_channels = load_h24_highlight_cache()
    cached_by_url = {
        (h24_variant_family_key(channel.get("stream_url")), h24_stream_part_number(channel.get("stream_url"))): channel
        for channel in cached_channels
        if h24_variant_family_key(channel.get("stream_url"))
    }
    merged = []
    seen = set()
    for channel in list(fresh_channels) + cached_channels:
        family_key = (h24_variant_family_key(channel.get("stream_url")), h24_stream_part_number(channel.get("stream_url")))
        if not family_key[0] or family_key in seen:
            continue
        seen.add(family_key)
        previous = cached_by_url.get(family_key)
        channel = dict(channel)
        channel["first_seen"] = clean_text((previous or {}).get("first_seen")) or today.isoformat()
        merged.append(channel)

    rows = []
    for channel in merged:
        row = {field: channel.get(field, "") for field in SOURCE_CACHE_FIELDS}
        for field in ("event_date", "event_datetime"):
            if hasattr(row.get(field), "isoformat"):
                row[field] = row[field].isoformat()
        row["first_seen"] = channel.get("first_seen") or today.isoformat()
        rows.append(row)
    payload = {"updated": now_ict(), "retention_days": H24_HIGHLIGHT_RETENTION_DAYS, "channels": rows}
    temporary_path = H24_HIGHLIGHT_CACHE.with_suffix(H24_HIGHLIGHT_CACHE.suffix + ".tmp")
    temporary_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    temporary_path.replace(H24_HIGHLIGHT_CACHE)
    return merged


def collect_24h_highlights():
    source = "24hHighlight"
    base_url = H24_BASE_URL.rstrip("/") + "/"
    allowed_dates = h24_allowed_highlight_dates()
    page_urls = [
        urljoin(base_url, "video-highlight-c953.html"),
        urljoin(base_url, "video-highlight-ngoai-hang-anh-c149e5903.html"),
        urljoin(base_url, "video-bong-da-c297.html"),
        urljoin(base_url, "video-ban-thang-c297.html"),
        urljoin(base_url, "video-bong-da-hot-c508.html"),
        urljoin(base_url, "bong-da-c48.html"),
        urljoin(base_url, "bong-da-ngoai-hang-anh-c149.html"),
        urljoin(base_url, "bong-da-tay-ban-nha-c151.html"),
        urljoin(base_url, "bong-da-duc-c152.html"),
        urljoin(base_url, "bong-da-phap-c344.html"),
        urljoin(base_url, "bong-da-y-c150.html"),
        urljoin(base_url, "bong-da-viet-nam-c182.html"),
        urljoin(base_url, "cac-giai-bong-da-khac-c315.html"),
        urljoin(base_url, "cup-c1-champions-league-c153.html"),
        urljoin(base_url, "clip-1-phut-bong-da-c946.html"),
        urljoin(base_url, "video-tennis-c448.html"),
        urljoin(base_url, "the-thao-c101.html"),
        urljoin(base_url, "tennis-c119.html"),
        urljoin(base_url, "bong-chuyen-c796.html"),
    ]
    seen_pages = set(page_urls)
    ajax_urls = []
    seen_ajax = set()
    article_urls = []
    seen_articles = set()

    def add_article_url(article_url):
        if not article_url or article_url in seen_articles:
            return False
        if len(article_urls) >= max(1, H24_HIGHLIGHT_LIMIT):
            return False
        seen_articles.add(article_url)
        article_urls.append(article_url)
        return True

    page_index = 0
    while page_index < len(page_urls) and page_index < max(1, H24_CATEGORY_LIMIT):
        page_url = page_urls[page_index]
        page_index += 1
        log(f"[{source}] Fetch {page_url}")
        try:
            html_text = fetch_text(page_url, headers=h24_headers(page_url), timeout=30)
        except Exception:
            continue
        for category_url in extract_h24_category_urls(html_text, base_url):
            if category_url not in seen_pages and len(seen_pages) < max(1, H24_CATEGORY_LIMIT):
                seen_pages.add(category_url)
                page_urls.append(category_url)
        for ajax_url in extract_h24_ajax_urls(html_text):
            ajax_key = h24_ajax_dedupe_key(ajax_url)
            if ajax_key not in seen_ajax and len(ajax_urls) < max(1, H24_AJAX_LIMIT):
                seen_ajax.add(ajax_key)
                ajax_urls.append(ajax_url)
        for article_url in extract_h24_article_urls(html_text, base_url):
            add_article_url(article_url)
            if len(article_urls) >= max(1, H24_HIGHLIGHT_LIMIT):
                break
        if len(article_urls) >= max(1, H24_HIGHLIGHT_LIMIT):
            break

    for ajax_url in ajax_urls:
        if len(article_urls) >= max(1, H24_HIGHLIGHT_LIMIT):
            break
        log(f"[{source}] Fetch ajax {ajax_url}")
        try:
            html_text = fetch_text(
                ajax_url,
                headers={**h24_headers(base_url), "X-Requested-With": "XMLHttpRequest"},
                timeout=30,
            )
        except Exception:
            continue
        for next_ajax_url in extract_h24_ajax_urls(html_text):
            ajax_key = h24_ajax_dedupe_key(next_ajax_url)
            if ajax_key not in seen_ajax and len(ajax_urls) < max(1, H24_AJAX_LIMIT):
                seen_ajax.add(ajax_key)
                ajax_urls.append(next_ajax_url)
        for article_url in extract_h24_article_urls(html_text, base_url):
            add_article_url(article_url)
            if len(article_urls) >= max(1, H24_HIGHLIGHT_LIMIT):
                break

    # Category pages contain the curated highlight list. Only after walking
    # those pages and their AJAX pagination do we fill remaining capacity from
    # broad news sitemaps, which otherwise crowd out the actual match videos.
    for sitemap_url in (
        urljoin(base_url, "sitemap-article-daily.xml"),
        urljoin(base_url, "sitemap-news.xml"),
    ):
        if len(article_urls) >= max(1, H24_HIGHLIGHT_LIMIT):
            break
        log(f"[{source}] Fetch article sitemap {sitemap_url}")
        try:
            sitemap_text = fetch_text(sitemap_url, headers=h24_headers(base_url), timeout=30)
        except Exception:
            continue
        for article_url in extract_h24_sitemap_article_urls(sitemap_text):
            add_article_url(article_url)
            if len(article_urls) >= max(1, H24_HIGHLIGHT_LIMIT):
                break

    if len(article_urls) < max(1, H24_HIGHLIGHT_LIMIT):
        for sitemap_url in h24_video_sitemap_urls():
            if len(article_urls) >= max(1, H24_HIGHLIGHT_LIMIT):
                break
            log(f"[{source}] Fetch video article sitemap {sitemap_url}")
            try:
                sitemap_text = fetch_text(sitemap_url, headers=h24_headers(base_url), timeout=30)
            except Exception:
                continue
            for article_url in extract_h24_sitemap_article_urls(sitemap_text):
                add_article_url(article_url)
                if len(article_urls) >= max(1, H24_HIGHLIGHT_LIMIT):
                    break

    sitemap_channels = []
    if H24_INCLUDE_MP4:
        seen_sitemap_media = set()
        for sitemap_url in h24_video_sitemap_urls():
            log(f"[{source}] Fetch video sitemap {sitemap_url}")
            try:
                video_sitemap_text = fetch_text(sitemap_url, headers=h24_headers(base_url), timeout=30)
            except Exception:
                continue
            for item in extract_h24_video_sitemap_urls(video_sitemap_text):
                media_key = (h24_variant_family_key(item.get("media_url")), h24_stream_part_number(item.get("media_url")))
                if not media_key[0] or media_key in seen_sitemap_media:
                    continue
                seen_sitemap_media.add(media_key)
                sitemap_channels.append(
                    {
                        "source": source,
                        "name": item.get("title") or "24h Highlight",
                        "group": "Highlight | 24h",
                        "logo": item.get("logo") or "",
                        "stream_url": item.get("media_url") or "",
                        "referer": item.get("article_url") or base_url,
                        "user_agent": UA,
                        "event_date": item.get("event_date"),
                        "skip_event_filter": True,
                    }
                )

    def collect_article(article_url):
        try:
            html_text = fetch_text(article_url, headers=h24_headers(article_url), timeout=25)
        except Exception:
            return []
        raw_title = title_from_html_page(html_text, title_from_url_slug(article_url) or "24h Highlight")
        title = clean_highlight_title(raw_title)
        stream_urls = extract_h24_media_urls(html_text)
        article_date = h24_date_from_article_html(html_text)
        valid_streams = []
        for stream_url in stream_urls:
            media_date = h24_date_from_media_url(stream_url)
            event_date = media_date or article_date
            if event_date not in allowed_dates:
                continue
            valid_streams.append((stream_url, event_date))
        if not valid_streams:
            return []
        valid_streams = expand_h24_companion_streams(valid_streams, article_url)
        if not H24_TAKE_ALL_M3U8:
            stream_url = best_24h_highlight_url([url for url, _event_date in valid_streams])
            valid_streams = [(stream_url, next(event_date for url, event_date in valid_streams if url == stream_url))]
        else:
            valid_streams = best_h24_stream_variants(valid_streams)
        logo_match = re.search(r'property="og:image"\s+content="([^"]+)"', html_text, re.I)
        logo = logo_match.group(1) if logo_match else ""
        results = []
        for index, (stream_url, event_date) in enumerate(valid_streams, start=1):
            item_title = title
            if H24_TAKE_ALL_M3U8 and len(valid_streams) > 1:
                part = h24_stream_part_label(stream_url)
                quality = h24_stream_quality_label(stream_url)
                suffix = " | ".join(value for value in (part, quality) if value) or f"link {index}"
                item_title = f"{title} [{suffix}]"
            results.append(
                {
                "source": source,
                "name": item_title,
                "group": "Highlight | 24h",
                "logo": logo,
                "stream_url": stream_url,
                "referer": base_url,
                "user_agent": UA,
                "event_date": event_date,
                "skip_event_filter": True,
                }
            )
        return results

    channels = []
    channels.extend(sitemap_channels)
    article_urls = prioritize_h24_article_urls(article_urls)
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(collect_article, article_url) for article_url in article_urls]
        for future in as_completed(futures):
            try:
                channels.extend(future.result())
            except Exception:
                continue

    deduped_channels = dedupe_h24_highlight_channels(channels)
    retained_channels = merge_and_save_h24_highlight_cache(deduped_channels)
    log(
        f"[{source}] {len(channels)} raw links, {len(deduped_channels)} fresh after dedupe, "
        f"{len(retained_channels)} after {H24_HIGHLIGHT_RETENTION_DAYS}-day cache"
    )
    return retained_channels


def bongdaplus_headers(referer=None):
    base_url = BONGDAPLUS_BASE_URL.rstrip("/") + "/"
    return {
        "Accept": "text/html,application/xhtml+xml,application/json,*/*",
        "Origin": base_url.rstrip("/"),
        "Referer": referer or base_url,
        "User-Agent": UA,
    }


def bongdaplus_allowed_highlight_dates():
    today = datetime.now(TZ_VN).date()
    return {today - timedelta(days=offset) for offset in range(max(0, BONGDAPLUS_HIGHLIGHT_DAYS_BACK) + 1)}


def bongdaplus_date_from_media_url(url):
    match = re.search(r"/Media/(20\d{2})/(\d{1,2})/(\d{1,2})/", clean_text(url), re.I)
    if not match:
        return None
    try:
        return datetime(int(match.group(1)), int(match.group(2)), int(match.group(3)), tzinfo=TZ_VN).date()
    except Exception:
        return None


def extract_bongdaplus_article_urls(html_text, base_url):
    urls = []
    seen = set()
    text = html.unescape(html_text or "")
    for match in re.finditer(r"""href=["']([^"']*(?:/)?video/highlight[^"']+\.html)["']""", text, re.I):
        article_url = urljoin(base_url, match.group(1)).split("#", 1)[0]
        if "bongdaplus.vn" not in article_url or article_url in seen:
            continue
        seen.add(article_url)
        urls.append(article_url)
    return urls


def extract_bongdaplus_media_urls(html_text):
    urls = []
    seen = set()
    text = html.unescape(decode_json_string(html_text or ""))
    pattern = r"https?://cdn\.bongdaplus\.vn/[^\s'\"<>{}\\,\]]+?\.(?:mp4|m3u8)(?:\?[^\s'\"<>{}\\,\]]*)?"
    for match in re.finditer(pattern, text, re.I):
        media_url = clean_text(match.group(0).replace("\\/", "/")).rstrip(".,);]")
        if not is_valid_highlight_url(media_url) or media_url in seen:
            continue
        seen.add(media_url)
        urls.append(media_url)
    return urls


def extract_bongdaplus_embed_urls(html_text, base_url):
    urls = []
    seen = set()
    text = html.unescape(html_text or "")
    for match in re.finditer(r"""(?:src|href)=["']([^"']*/video-embed/\d+\.html)["']""", text, re.I):
        embed_url = urljoin(base_url, match.group(1)).split("#", 1)[0]
        if embed_url in seen:
            continue
        seen.add(embed_url)
        urls.append(embed_url)
    return urls


def collect_bongdaplus_highlights():
    source = "BongDaPlusHighlight"
    base_url = BONGDAPLUS_BASE_URL.rstrip("/") + "/"
    allowed_dates = bongdaplus_allowed_highlight_dates()
    page_urls = [
        urljoin(base_url, "video"),
        urljoin(base_url, "video/highlight"),
    ]
    article_urls = []
    seen_articles = set()
    for page_url in page_urls:
        log(f"[{source}] Fetch {page_url}")
        try:
            html_text = fetch_text(page_url, headers=bongdaplus_headers(page_url), timeout=30)
        except Exception:
            continue
        for article_url in extract_bongdaplus_article_urls(html_text, base_url):
            if article_url in seen_articles:
                continue
            seen_articles.add(article_url)
            article_urls.append(article_url)
            if len(article_urls) >= max(1, BONGDAPLUS_HIGHLIGHT_LIMIT):
                break
        if len(article_urls) >= max(1, BONGDAPLUS_HIGHLIGHT_LIMIT):
            break

    def collect_article(article_url):
        try:
            html_text = fetch_text(article_url, headers=bongdaplus_headers(article_url), timeout=25)
        except Exception:
            return []
        media_urls = extract_bongdaplus_media_urls(html_text)
        for embed_url in extract_bongdaplus_embed_urls(html_text, base_url):
            try:
                embed_html = fetch_text(embed_url, headers=bongdaplus_headers(article_url), timeout=25)
            except Exception:
                continue
            for media_url in extract_bongdaplus_media_urls(embed_html):
                if media_url not in media_urls:
                    media_urls.append(media_url)
        media_dates = [bongdaplus_date_from_media_url(url) for url in media_urls]
        event_date = next((date for date in media_dates if date), None) or h24_date_from_article_html(html_text)
        if event_date not in allowed_dates:
            return []
        media_url = best_highlight_url(media_urls)
        if not media_url:
            return []
        title = title_from_html_page(html_text, title_from_url_slug(article_url) or "BongDaPlus Highlight")
        logo_match = re.search(r'property="og:image"\s+content="([^"]+)"', html_text, re.I)
        logo = logo_match.group(1) if logo_match else ""
        return [
            {
                "source": source,
                "name": title,
                "group": "Highlight",
                "logo": logo,
                "stream_url": media_url,
                "referer": base_url,
                "user_agent": UA,
                "event_date": event_date,
                "skip_event_filter": True,
            }
        ]

    channels = []
    with ThreadPoolExecutor(max_workers=8) as executor:
        futures = [executor.submit(collect_article, article_url) for article_url in article_urls]
        for future in as_completed(futures):
            try:
                channels.extend(future.result())
            except Exception:
                continue

    log(f"[{source}] {len(channels)} raw links")
    return channels


def fetch_vsc9_url(url):
    headers = {
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.9",
        "Referer": VSC9_REFERER,
    }
    for verify in (True, False):
        try:
            if requests is not None:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    response = requests.get(url, headers=headers, timeout=30, verify=verify)
            else:
                response = request_get(url, headers=headers, timeout=30)
            if response.status_code == 200 and response.text:
                return response.text
        except Exception:
            continue
    return ""


def fetch_vsc9_html():
    return fetch_vsc9_url(VSC9_URL)


def vsc9_title_from_context(html_text, url):
    pos = html_text.find(url)
    raw_context = html_text[max(0, pos - 2500):pos] if pos >= 0 else ""
    after_context = html_text[pos:pos + 700] if pos >= 0 else ""

    def last_json_value(pattern):
        matches = re.findall(pattern, raw_context)
        if not matches:
            return ""
        return clean_text(decode_json_string(matches[-1]))

    date_value = last_json_value(r'\\"date\\":\\"([^"]+)\\"')
    time_value = last_json_value(r'\\"time\\":\\"([^"]+)\\"')
    home_name = last_json_value(r'\\"home\\":\{(?:(?!\\"away\\").)*?\\"name\\":\\"([^"]+)\\"')
    away_name = last_json_value(r'\\"away\\":\{(?:(?!\\"lives\\").)*?\\"name\\":\\"([^"]+)\\"')
    commentator_after = re.search(r'\\"commentator\\":\\"([^"]+)\\"', after_context)
    commentator = clean_text(decode_json_string(commentator_after.group(1))) if commentator_after else ""
    if not commentator:
        commentator = last_json_value(r'\\"commentator\\":\\"([^"]+)\\"')

    day_label = ""
    date_match = re.match(r"(\d{4})-(\d{2})-(\d{2})", date_value)
    if date_match:
        day_label = f"{date_match.group(3)}/{date_match.group(2)}"
    time_label = clean_text(f"{time_value} {day_label}").strip()

    if home_name and away_name:
        title = clean_text(f"{time_label} ⚽ {home_name} vs {away_name}").strip()
        if commentator:
            title = f"{title} ({commentator})"
    else:
        context = decode_json_string(raw_context.replace("\\u0026", "&"))
        context = html.unescape(context)
        context = re.sub(r"<[^>]+>", " ", context)
        context = re.sub(r"\\[nrt]", " ", context)
        context = re.sub(r"\s+", " ", context).strip()
        time_match = VSC9_TIME_RE.search(context)
        time_label = time_match.group(1) if time_match else time_label
        title = title_from_stream_url(url, "VSC9")

    title = clean_text(title).strip(" ,")
    return title, time_label


def playlist_is_usable(url, referer):
    headers = {
        "User-Agent": UA,
        "Accept": "application/vnd.apple.mpegurl,application/x-mpegURL,*/*",
    }
    if referer:
        headers["Referer"] = referer
        headers["Origin"] = referer.rstrip("/")
    try:
        response = request_get(url, headers=headers, timeout=15)
        return response.status_code == 200 and response.text.lstrip().startswith("#EXTM3U")
    except Exception:
        return False


def extract_stream_url(text):
    for pattern in STREAM_PATTERNS:
        match = pattern.search(text)
        if not match:
            continue
        url = match.group(1).strip().strip("'\"")
        if any(bad in url.lower() for bad in ["facebook", "google", ".css", ".js", "jquery"]):
            continue
        return html.unescape(url)
    return ""


def fetch_text(url, headers=None, params=None, timeout=15):
    r = request_get(url, headers=headers, params=params, timeout=timeout)
    if r.status_code == 200:
        content = getattr(r, "content", None)
        if content is not None:
            return content.decode("utf-8", errors="replace")
        return r.text
    return ""


def collect_hoadaotv():
    source = "HoaDaoTV"
    site_url = "https://hoadaotv.info"
    headers = {
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.9",
        "Referer": site_url + "/",
        "Origin": site_url,
    }
    log(f"[{source}] Fetch home")
    try:
        home_html = fetch_text(site_url, headers=headers, timeout=15)
    except Exception as exc:
        log(f"[{source}] Error: {exc}")
        return []
    if not home_html:
        log(f"[{source}] Home not available")
        return []

    parser = LinkCardParser(site_url)
    parser.feed(home_html)

    image_logo = parser.images[0][1] if parser.images else ""
    time_match = TIME_RE.search(" ".join(parser.texts))
    time_label = f"[{time_match.group(2)} {time_match.group(1)}]" if time_match else ""
    matches = []
    seen_pages = set()
    for href, link_text in parser.links:
        if not href or href.startswith("javascript:"):
            continue
        low = href.lower()
        if any(skip in low for skip in ["bang-xep-hang", "ket-qua", "tin-tuc", "xemlai", "facebook", "telegram"]):
            continue
        if "vs" not in low and not re.search(r"-\d{6,}", low):
            continue
        page_url = urljoin(site_url + "/", href).split("?")[0]
        if page_url in seen_pages:
            continue
        seen_pages.add(page_url)
        slug = page_url.rstrip("/").split("/")[-1]
        title = clean_text(link_text)
        if not title or len(title) < 4:
            title = re.sub(r"-\d+$", "", slug).replace("-", " ").title()
        matches.append({"title": title, "url": page_url, "time_label": time_label, "logo": image_logo})

    log(f"[{source}] {len(matches)} match pages")
    channels = []
    for index, match in enumerate(matches, start=1):
        if index > 200:
            break
        try:
            detail = fetch_text(match["url"], headers=headers, timeout=12)
        except Exception:
            continue
        if not detail:
            continue
        modes = []
        for mode in MODE_RE.findall(detail):
            if mode not in modes and mode != "emulator":
                modes.append(mode)
        if not modes:
            modes = [""]
        seen_urls = set()
        for mode in modes:
            try:
                mode_html = detail if not mode else fetch_text(match["url"], headers=headers, params={"mode": mode}, timeout=12)
            except Exception:
                continue
            stream_url = extract_stream_url(mode_html)
            if not stream_url or stream_url in seen_urls:
                continue
            seen_urls.add(stream_url)
            label = MODE_LABEL.get(mode, mode.upper() if mode else "HD")
            prefix = f"{match['time_label']} " if match.get("time_label") else ""
            channels.append(
                {
                    "source": source,
                    "name": f"{prefix}{match['title']} [{label}]",
                    "group": source,
                    "logo": match.get("logo", ""),
                    "stream_url": stream_url,
                    "referer": site_url + "/",
                    "user_agent": UA,
                }
            )
            time.sleep(0.2)
    log(f"[{source}] {len(channels)} links")
    return channels


def collect_s8tv():
    source = "S8TV"
    site_url = S8TV_SITE_URL.rstrip("/") + "/"
    html_text = ""
    for candidate in dict.fromkeys([site_url, *S8TV_SITE_CANDIDATES]):
        headers = {
            "Accept": "text/html,application/xhtml+xml,*/*;q=0.9",
            "Referer": candidate,
        }
        log(f"[{source}] Fetch {candidate}")
        try:
            html_text = fetch_text(candidate, headers=headers, timeout=25)
        except Exception as exc:
            log(f"[{source}] Error {candidate}: {exc}")
            continue
        if html_text:
            site_url = candidate
            break
    if not html_text:
        log(f"[{source}] Home not available")
        return collect_thtt_group(source, ("S8 TV", "S8TV"), "S8 TV")

    schedule_channels = collect_thtt_group(source, ("S8 TV", "S8TV"), "S8 TV")
    channels = list(schedule_channels)
    seen_urls = {tokenless_stream_key(item.get("stream_url")) for item in channels}
    placeholder_urls = {
        clean_text(decode_json_string(match.group(1)))
        for match in S8TV_PLACEHOLDER_RE.finditer(html_text)
    }

    for match in S8TV_TITLE_URL_RE.finditer(html_text):
        title = clean_text(decode_json_string(match.group(1)))
        stream_url = clean_text(decode_json_string(match.group(2)))
        stream_key = tokenless_stream_key(stream_url)
        if not is_valid_stream_url(stream_url) or stream_key in seen_urls:
            continue
        seen_urls.add(stream_key)
        title = re.sub(r"\s+-\s+Xem lại.*$", "", title, flags=re.I).strip() or source
        channels.append(
            {
                "source": source,
                "name": title,
                "group": "S8 TV",
                "logo": "",
                "stream_url": stream_url,
                "referer": site_url,
                "user_agent": UA,
            }
        )

    for stream_url in S8TV_M3U8_RE.findall(html_text):
        stream_url = clean_text(decode_json_string(stream_url))
        stream_key = tokenless_stream_key(stream_url)
        if not is_valid_stream_url(stream_url) or stream_key in seen_urls or stream_url in placeholder_urls:
            continue
        if "live-bong.s3" not in stream_url.lower():
            continue
        seen_urls.add(stream_key)
        channels.append(
            {
                "source": source,
                "name": title_from_stream_url(stream_url, source),
                "group": "S8 TV",
                "logo": "",
                "stream_url": stream_url,
                "referer": site_url,
                "user_agent": UA,
            }
        )

    log(f"[{source}] {len(channels)} links ({len(schedule_channels)} scheduled)")
    return channels


def collect_vsc9_tinhlagi_fallback(seen_urls):
    if not VSC9_TINHLAGI_FALLBACK:
        return []
    fallback = collect_m3u_playlist(
        "VSC9TinhlagiFallback",
        TINHLAGI_SPORT_M3U_URL,
        "Vua Sân Cỏ TV",
        preserve_group=True,
        allow_non_m3u8=True,
        timeout=60,
        retries=2,
        allowed_groups=("vua san co", "vua sân cỏ"),
        default_referer_to_playlist=False,
        user_agent=UA,
        preserve_extinf=False,
        preserve_group_exact=False,
    )
    channels = []
    for channel in fallback:
        stream_url = clean_text(channel.get("stream_url"))
        if "ebaclofen.org" not in stream_url.lower():
            continue
        if stream_url in seen_urls:
            continue
        seen_urls.add(stream_url)
        channel["source"] = "VSC9"
        channel["group"] = "Vua Sân Cỏ TV"
        channel["referer"] = VSC9_REFERER
        channel["user_agent"] = UA
        channel["preserve_extinf"] = False
        channel["preserve_group_exact"] = False
        channels.append(channel)
    if channels:
        log(f"[VSC9] Tinhlagi fallback {len(channels)} raw links")
    return channels


def collect_vsc9_thethaocoban_fallback(seen_urls):
    return collect_thethaocoban_source_fallback(
        "VSC9",
        "Vua Sân Cỏ TV",
        ("vua san co", "vua sân cỏ"),
        ("ebaclofen.org",),
        seen_urls,
    )


def parse_miwam_schedule(data):
    relation = data.get("relation") or {}
    teams = {str(team.get("id")): team for team in relation.get("teams", [])}
    channels = []
    for match in data.get("matches") or []:
        info = match.get("info") or {}
        event = parse_iso_to_ict_datetime(info.get("matchTime")) or parse_epoch_to_ict_datetime(info.get("matchTime"))
        if not event:
            continue
        home = teams.get(str(info.get("homeTeamId"))) or info.get("homeTeam") or {}
        away = teams.get(str(info.get("awayTeamId"))) or info.get("awayTeam") or {}
        if not home.get("name") or not away.get("name"):
            continue
        for live in (match.get("livestreams") or {}).get("links") or []:
            urls = (live.get("url") or live.get("urlSecure"), live.get("streamUrl") or live.get("streamUrlSecure"))
            for url in dict.fromkeys(clean_text(value) for value in urls if value):
                if not (is_hls_url(url) or is_flv_url(url)):
                    continue
                commentator = clean_text(live.get("commentator"))
                name = f"{event:%H:%M %d/%m} {home['name']} vs {away['name']}"
                if commentator:
                    name += f" ({commentator})"
                channels.append({"source": "VSC9", "group": "Vua Sân Cỏ TV", "name": name,
                                 "logo": home.get("logo") or away.get("logo") or "",
                                 "stream_url": url, "referer": "", "user_agent": "",
                                 "event_datetime": event, "event_date": event.date()})
    return channels


def collect_vsc9_miwam():
    today = datetime.now(TZ_VN).date()
    endpoint = urljoin(VSC9_MIWAM_URL, "api/matches/")
    params = {"fromDate": f"{today.isoformat()}T00:00:00+07:00",
              "toDate": f"{(today + timedelta(days=1)).isoformat()}T23:59:59+07:00",
              "returnList": ["info", "livestreams"], "isIncludedRelation": "true",
              "statuses": ["LIVE", "UPCOMING"], "lang": "vi", "sortMatchTime": "asc", "limit": 50}

    def fetch(page):
        response = request_get(endpoint, params=dict(params, page=page), timeout=25)
        response.raise_for_status()
        payload = response.json()
        if payload.get("success") is not True or not isinstance(payload.get("data"), dict):
            raise ValueError("Invalid Miwam schedule response")
        return payload["data"]

    try:
        first = fetch(1)
    except Exception as exc:
        log(f"[VSC9] Miwam schedule unavailable: {exc}")
        return []
    channels = parse_miwam_schedule(first)
    total_pages = (int(first.get("total") or 0) + 49) // 50
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = {executor.submit(fetch, page): page for page in range(2, total_pages + 1)}
        for future in as_completed(futures):
            try:
                channels.extend(parse_miwam_schedule(future.result()))
            except Exception as exc:
                log(f"[VSC9] Miwam page {futures[future]} failed; keeping other pages: {exc}")
    channels = filter_current_and_future_events(channels)
    log(f"[VSC9] Miwam today/tomorrow: {len(channels)} links across {max(1, total_pages)} pages")
    return channels


def collect_vsc9_api():
    source = "VSC9"
    site_url = VSC9_URL.rstrip("/") + "/"
    headers = {
        "User-Agent": UA,
        "Accept": "application/json, text/plain, */*",
        "Content-Type": "application/json",
        "Origin": site_url.rstrip("/"),
        "Referer": site_url,
        "Cache-Control": "no-cache",
        "Pragma": "no-cache",
    }
    channels = collect_vsc9_miwam()
    legacy_attempts = 1 if channels else 2
    legacy_timeout = 7 if channels else 15
    seen = set()
    today = datetime.now(TZ_VN).date()

    def fetch_schedule_page(event_date, page):
        last_error = None
        for base in dict.fromkeys((site_url, "https://www.livinginterior.in/", "https://www.vsc9.top/", "https://vsc9.top/")):
            for attempt in range(legacy_attempts):
                try:
                    endpoint = urljoin(base, "/api/proxy/data/lives/matches")
                    for redirect in range(4):
                        response = requests.post(
                            endpoint, headers={**headers, "Origin": base.rstrip("/"), "Referer": base},
                            json={"date": event_date.isoformat(), "page": page, "pageSize": 100, "timezone": "Asia/Ho_Chi_Minh"},
                            timeout=legacy_timeout, allow_redirects=False,
                        )
                        if response.status_code not in (301, 302, 303, 307, 308):
                            break
                        target = urljoin(endpoint, response.headers.get("Location", ""))
                        if urlparse(target).hostname not in {"vsc9.top", "www.vsc9.top", "livinginterior.in", "www.livinginterior.in", urlparse(site_url).hostname}:
                            raise ValueError("Unexpected API redirect host")
                        endpoint = target
                    response.raise_for_status()
                    payload = response.json()
                    if isinstance(payload.get("result"), dict):
                        return payload["result"]
                    raise ValueError("Missing schedule result")
                except Exception as exc:
                    last_error = exc
        raise RuntimeError(str(last_error))

    for offset in range(2):
        event_date = today + timedelta(days=offset)
        try:
            if requests is None:
                continue
            result = fetch_schedule_page(event_date, 1)
            matches = result.get("data") if isinstance(result, dict) else []
            matches = list(matches or [])
            with ThreadPoolExecutor(max_workers=6) as executor:
                pages = {executor.submit(fetch_schedule_page, event_date, page): page
                         for page in range(2, int(result.get("totalPages") or 1) + 1)}
                for future in as_completed(pages):
                    try:
                        matches.extend(future.result().get("data") or [])
                    except Exception as exc:
                        log(f"[{source}] Keep fetched schedule; page {pages[future]} failed: {exc}")
        except Exception as exc:
            log(f"[{source}] Schedule API {event_date} error: {exc}")
            continue
        if not isinstance(matches, list):
            continue
        date_count = 0
        for item in matches:
            if not isinstance(item, dict):
                continue
            event_datetime = parse_epoch_to_ict_datetime(item.get("matchTime"))
            if not event_datetime:
                event_datetime = parse_iso_to_ict_datetime(
                    clean_text(f"{item.get('date', '')}T{item.get('time', '')}:00+07:00")
                )
            home = item.get("home") or {}
            away = item.get("away") or {}
            league = item.get("league") or {}
            home_name = clean_text(home.get("name")) or "Home"
            away_name = clean_text(away.get("name")) or "Away"
            time_label = event_datetime.strftime("%H:%M %d/%m") if event_datetime else ""
            variants = []
            for original in item.get("lives") or []:
                if not isinstance(original, dict):
                    continue
                for field in ("linkHls", "link", "linkFlv"):
                    if original.get(field):
                        variants.append({**original, "link": original[field]})
            for live in variants:
                if not isinstance(live, dict):
                    continue
                stream_url = clean_text(live.get("link")).rstrip(".,);]")
                if not (is_hls_url(stream_url) or is_flv_url(stream_url)):
                    continue
                commentator = clean_text(live.get("commentator"))
                name = clean_text(f"{time_label} {home_name} vs {away_name}")
                if commentator:
                    name += f" ({commentator})"
                seen_key = (stream_url, name, source)
                if seen_key in seen:
                    continue
                seen.add(seen_key)
                channels.append(
                    {
                        "source": source,
                        "name": name,
                        "group": "Vua Sân Cỏ TV",
                        "logo": clean_text(home.get("logo") or away.get("logo") or league.get("logo")),
                        "stream_url": stream_url,
                        "referer": site_url,
                        "user_agent": FLV_OTT_USER_AGENT if is_flv_url(stream_url) else UA,
                        "event_date": event_datetime.date() if event_datetime else event_date,
                        "event_datetime": event_datetime,
                    }
                )
                date_count += 1
        log(f"[{source}] Schedule API {event_date}: {len(matches)} matches across "
            f"{result.get('totalPages', 1)} pages; {date_count} HLS/FLV links")
    return channels


def collect_vsc9():
    source = "VSC9"
    channels = filter_current_and_future_events(collect_vsc9_api())
    reference = collect_empty_reference(("Vua Sân Cỏ TV",), source, "Vua Sân Cỏ TV")
    log(f"[VSC9] Current direct links: {len(channels)}; reference candidates: {len(reference)}")
    channels = dedupe_and_sort_channels(channels + reference)
    if channels:
        for channel in channels:
            channel["referer"] = ""
            channel["user_agent"] = ""
        cached = filter_current_and_future_events(load_source_cache(VSC9_CACHE, source, "Vua Sân Cỏ TV"))
        channels = dedupe_and_sort_channels(channels + cached)
        save_source_cache(VSC9_CACHE, channels, VSC9_URL)
        log(f"[{source}] Today and tomorrow API streams: {len(channels)}")
        return dedupe_and_sort_channels(channels)
    for site_url in dict.fromkeys((VSC9_URL, "https://www.vsc9.top/", "https://vsc9.top/")):
        for attempt in range(2):
            try:
                response = request_get(site_url, timeout=15)
                if response.status_code != 200:
                    continue
                page_html = response.text
                for stream_url in extract_vsc9_m3u8_urls(page_html):
                    title, time_label = vsc9_title_from_context(page_html, stream_url)
                    if " vs " not in title.lower():
                        continue
                    channels.append({
                        "source": source, "group": "Vua Sân Cỏ TV",
                        "name": title, "stream_url": stream_url,
                        "logo": urljoin(site_url, "favicon.ico"),
                        "referer": "", "user_agent": "",
                    })
                if channels:
                    channels = dedupe_and_sort_channels(channels)
                    log(f"[{source}] Website embedded streams: {len(channels)}")
                    return channels
            except Exception as exc:
                log(f"[{source}] Website attempt {attempt + 1}: {exc}")
    if RUN_MODE == "vsc9":
        raise RuntimeError("VSC9 fresh API and website requests failed; preserving snapshots without marking cache as refreshed")
    channels = filter_current_and_future_events(load_source_cache(VSC9_CACHE, source, "Vua Sân Cỏ TV"))
    if channels:
        log(f"[{source}] Cached fallback only (not refreshed): {len(channels)} links")
        return channels

    log(f"[{source}] Fetch home")
    html_text = fetch_vsc9_html()
    channels = []
    seen_urls = set()
    if not html_text:
        log(f"[{source}] Home not available")
        channels.extend(collect_vsc9_thethaocoban_fallback(seen_urls))
        if not channels:
            channels = load_source_cache(VSC9_CACHE, source, "Vua Sân Cỏ TV")
        log(f"[{source}] {len(channels)} raw links")
        return channels

    pages = [(VSC9_URL, html_text)]
    detail_urls = extract_vsc9_detail_urls(html_text)
    if detail_urls:
        log(f"[{source}] Fetch {len(detail_urls)} detail pages")
    for detail_url in detail_urls[:240]:
        detail_html = fetch_vsc9_url(detail_url)
        if detail_html:
            pages.append((detail_url, detail_html))

    for page_url, page_html in pages:
        for stream_url in extract_vsc9_m3u8_urls(page_html):
            title, time_label = vsc9_title_from_context(page_html, stream_url)
            seen_key = source_stream_seen_key(source, stream_url, title, time_label, page_url)
            if seen_key in seen_urls:
                continue
            seen_urls.add(seen_key)
            if not title:
                title = title_from_url_slug(page_url) or title_from_stream_url(stream_url, source)
            group = "Vua San Co TV"
            if time_label:
                group = f"{group} | {time_label}"
            channels.append(
                {
                    "source": source,
                    "name": title,
                    "group": group,
                    "logo": urljoin(VSC9_URL, "/favicon.ico"),
                    "stream_url": stream_url,
                    "referer": VSC9_REFERER,
                    "user_agent": UA,
                }
            )

    today = datetime.now(TZ_VN).date()
    today_count = sum(1 for channel in channels if channel_event_date(channel) == today)
    if today_count < VSC9_TTCB_MIN_TODAY_LINKS:
        log(f"[{source}] Today links low ({today_count}), use TheThaoCoBan VSC fallback")
        channels.extend(collect_vsc9_thethaocoban_fallback(seen_urls))

    if channels:
        save_source_cache(VSC9_CACHE, channels, VSC9_URL)
    else:
        channels = load_source_cache(VSC9_CACHE, source, "Vua Sân Cỏ TV")

    log(f"[{source}] {len(channels)} raw links")
    return channels


def collect_nauxoi_highlights():
    source = "NauXoiHighlight"
    api_url = f"{NAUXOI_API_BASE.rstrip('/')}/highlights"
    headers = {
        "Accept": "application/json, */*",
        "Origin": NAUXOI_SITE_URL.rstrip("/"),
        "Referer": NAUXOI_SITE_URL,
    }
    log(f"[{source}] Fetch highlights")
    data = fetch_json_no_cache(api_url, headers=headers, timeout=25)
    content = ((data.get("data") or {}).get("content") or []) if isinstance(data, dict) else []
    channels = []
    seen_urls = set()

    for item in content:
        stream_url = clean_text(item.get("videoUrl"))
        if not is_valid_highlight_url(stream_url) or stream_url in seen_urls:
            continue
        seen_urls.add(stream_url)
        home = item.get("homeTeam") or {}
        away = item.get("awayTeam") or {}
        title = clean_text(item.get("title"))
        if not title:
            title = clean_text(f"{home.get('name') or ''} vs {away.get('name') or ''}").strip(" vs") or source
        logo = clean_text(item.get("thumbnail"))
        if logo.startswith("/"):
            logo_base = NAUXOI_API_BASE.rstrip("/")
            if logo_base.endswith("/api"):
                logo_base = logo_base[:-4]
            logo = urljoin(logo_base + "/", logo.lstrip("/"))
        channels.append(
            {
                "source": source,
                "name": title,
                "group": "Highlight | Nau Xoi",
                "logo": logo,
                "stream_url": stream_url,
                "referer": NAUXOI_SITE_URL,
                "user_agent": UA,
            }
        )

    log(f"[{source}] {len(channels)} raw links")
    return channels


def collect_tieulamwc():
    source = "TieuLamWC"
    api_base = TIEULAMWC_API_BASE.rstrip("/")
    api_referer = TIEULAMWC_REFERERS[0] if TIEULAMWC_REFERERS else "https://sv2.tieulam2.xyz/"
    headers = {
        "Accept": "application/json, */*",
        "Referer": api_referer,
        "Origin": api_referer.rstrip("/"),
    }
    log(f"[{source}] Fetch matches")
    try:
        response = request_get_no_cache(f"{api_base}/matches/graph", headers=headers, timeout=25)
        if response.status_code == 405 and requests is not None:
            response = requests.post(
                f"{api_base}/matches/graph",
                headers={"User-Agent": UA, **headers},
                json={},
                timeout=25,
            )
        log(f"[{source}] HTTP {response.status_code}")
        if response.status_code != 200:
            return []
        data = response.json()
    except Exception as exc:
        log(f"[{source}] Error: {exc}")
        return []

    items = data.get("data") if isinstance(data, dict) else []
    channels = []
    for item in items or []:
        match_id = item.get("id")
        if not match_id or not (item.get("is_live") or item.get("source_live")):
            continue
        try:
            live = fetch_json_no_cache(f"{api_base}/match/{match_id}/live", headers=headers, timeout=20)
        except Exception:
            continue
        title = clean_text(item.get("title"))
        if not title:
            title = clean_text(f"{item.get('team_1') or ''} vs {item.get('team_2') or ''}").strip(" vs") or source
        league = clean_text(item.get("league"))
        sport = detect_sport(item.get("desc"), league, title)
        logo = clean_text(item.get("team_1_logo") or item.get("team_2_logo"))
        blv = clean_text(item.get("blv")) or "BLV"
        stream_candidates = [
            ("HD1", live.get("hd_1")),
            ("HD2", live.get("hd_2")),
            ("HD3", live.get("hd_3")),
            ("SRC", live.get("source")),
        ]
        seen_urls = set()
        referer_cache = {}
        for quality, stream_url in stream_candidates:
            stream_url = clean_text(stream_url)
            if not is_valid_stream_url(stream_url) or stream_url in seen_urls:
                continue
            seen_urls.add(stream_url)
            referer = referer_cache.get(stream_url)
            if referer is None:
                referer = first_working_referer(stream_url, TIEULAMWC_REFERERS)
                referer_cache[stream_url] = referer
            channels.append(
                {
                    "source": source,
                    "name": f"{title} [{league}] | {blv} [{quality}]",
                    "group": source,
                    "sport": sport,
                    "logo": logo,
                    "stream_url": stream_url,
                    "referer": referer,
                    "user_agent": UA,
                }
            )

    log(f"[{source}] {len(channels)} raw links")
    return channels


def collect_phalang():
    source = "PhaLangTV"
    headers = {
        "Accept": "application/json, */*",
        "Origin": PHALANG_SITE_URL.rstrip("/"),
        "Referer": PHALANG_SITE_URL,
        "User-Agent": UA,
    }
    items = []
    if requests is not None:
        try:
            response = requests.post(
                f"{PHALANG_API_BASE}/matches/graph",
                headers=headers,
                json={"limit": 500, "page": 1, "order_asc": "start_date"},
                timeout=35,
            )
            if response.status_code == 200:
                payload = response.json()
                items = payload.get("data") or [] if isinstance(payload, dict) else []
        except Exception as exc:
            log(f"[{source}] Schedule error: {exc}")

    today = datetime.now(TZ_VN).date()
    last_day = today + timedelta(days=1)
    candidates = []
    for item in items:
        if not isinstance(item, dict):
            continue
        event_dt = None
        raw_start = clean_text(item.get("start_date"))
        if raw_start:
            try:
                parsed = datetime.fromisoformat(raw_start.replace("Z", "+00:00"))
                if parsed.tzinfo is None:
                    parsed = parsed.replace(tzinfo=timezone.utc)
                event_dt = parsed.astimezone(TZ_VN)
            except Exception:
                event_dt = None
        if event_dt and not (today <= event_dt.date() <= last_day):
            continue
        if not item.get("source_live") and not item.get("is_live") and not item.get("is_hot"):
            continue
        candidates.append((item, event_dt))

    def collect_match(entry):
        item, event_dt = entry
        match_id = clean_text(item.get("id"))
        live = {}
        if match_id:
            try:
                live = fetch_json_no_cache(
                    f"{PHALANG_API_BASE}/match/{match_id}/live",
                    headers=headers,
                    timeout=18,
                )
            except Exception:
                live = {}
        title = clean_text(item.get("title"))
        if not title:
            title = clean_text(f"{item.get('team_1') or ''} vs {item.get('team_2') or ''}").strip(" vs")
        if event_dt:
            title = f"{event_dt:%H:%M %d/%m} {title}"
        blv = clean_text(item.get("blv"))
        if blv:
            title = f"{title} ({blv})"
        streams = [
            ("Nguồn", item.get("source_live")),
            ("Nguồn", live.get("source") if isinstance(live, dict) else ""),
            ("HD1", live.get("hd_1") if isinstance(live, dict) else ""),
            ("HD2", live.get("hd_2") if isinstance(live, dict) else ""),
            ("HD3", live.get("hd_3") if isinstance(live, dict) else ""),
        ]
        result = []
        seen = set()
        for quality, stream_url in streams:
            stream_url = clean_text(stream_url)
            key = tokenless_stream_key(stream_url)
            if not is_valid_stream_url(stream_url) or not key or key in seen:
                continue
            seen.add(key)
            result.append(
                {
                    "source": source,
                    "name": f"{title} [{quality}]",
                    "group": "Phá Làng TV",
                    "sport": detect_sport(item.get("desc"), item.get("league"), title),
                    "logo": clean_text(item.get("team_1_logo") or item.get("team_2_logo")),
                    "stream_url": stream_url,
                    "referer": PHALANG_SITE_URL,
                    "user_agent": UA,
                    "event_datetime": event_dt,
                }
            )
        return result

    api_channels = []
    with ThreadPoolExecutor(max_workers=min(12, max(1, len(candidates)))) as executor:
        for result in executor.map(collect_match, candidates):
            api_channels.extend(result)

    reference = collect_thtt_group(source, ("Phá Làng TV", "Pha Lang TV"), "Phá Làng TV")
    channels = []
    seen = set()
    for channel in api_channels + reference:
        key = tokenless_stream_key(channel.get("stream_url"))
        if not key or key in seen:
            continue
        seen.add(key)
        channels.append(channel)
    log(f"[{source}] {len(channels)} links ({len(api_channels)} API, {len(reference)} reference)")
    return channels


def decode_cdnlive_base64(value):
    value = clean_text(value).replace("-", "+").replace("_", "/")
    if not value:
        return ""
    value += "=" * ((4 - len(value) % 4) % 4)
    try:
        return base64.b64decode(value).decode("utf-8", errors="replace")
    except Exception:
        return ""


def resolve_cdnlive_playlist(player_url):
    player_url = clean_text(player_url)
    if not player_url:
        return ""
    headers = {
        "Accept": "text/html,application/xhtml+xml,*/*;q=0.9",
        "Referer": CDNLIVE_REFERER,
        "Origin": CDNLIVE_REFERER.rstrip("/"),
    }
    try:
        response = request_get(player_url, headers=headers, timeout=20)
    except Exception as exc:
        log(f"[CDNLive] Player error {player_url}: {exc}")
        return ""
    if response.status_code != 200:
        log(f"[CDNLive] Player HTTP {response.status_code} {player_url}")
        return ""
    page = response.text
    source_match = re.search(r"source\s*:\s*\{\s*src\s*:\s*([A-Za-z0-9_$]+)\s*,\s*format", page)
    if not source_match:
        return ""
    source_var = source_match.group(1)
    assign_match = re.search(r"var\s+" + re.escape(source_var) + r"\s*=\s*(.*?);", page, re.S)
    if not assign_match:
        return ""
    assign_expr = assign_match.group(1)
    fn_match = re.search(r"([A-Za-z0-9_$]+)\s*\(", assign_expr)
    if not fn_match:
        return ""
    decode_fn = fn_match.group(1)
    refs = re.findall(re.escape(decode_fn) + r"\s*\(\s*([A-Za-z0-9_$]+)\s*\)", assign_expr)
    if not refs:
        return ""
    values = {
        name: value
        for name, _, value in re.findall(r"""var\s+([A-Za-z0-9_$]+)\s*=\s*(["'])(.*?)\2""", page, re.S)
    }
    playlist_url = "".join(decode_cdnlive_base64(values.get(ref, "")) for ref in refs)
    return playlist_url if is_valid_stream_url(playlist_url) else ""


def collect_cdnlive():
    source = "CDNLive"
    headers = {
        "Accept": "application/json,text/plain,*/*",
        "Origin": CDNLIVE_REFERER.rstrip("/"),
        "Referer": CDNLIVE_REFERER,
    }
    log(f"[{source}] Fetch events")
    data = fetch_json_no_cache(CDNLIVE_EVENTS_URL, headers=headers, timeout=45)
    root = data.get("cdn-live-tv") if isinstance(data, dict) else {}
    if not isinstance(root, dict):
        return []

    candidates = []
    seen_player_urls = set()
    for sport_name, events in root.items():
        if not isinstance(events, list):
            continue
        for event in events:
            if not isinstance(event, dict):
                continue
            event_title = clean_text(event.get("event"))
            start_text = clean_text(event.get("start") or event.get("time"))
            tournament = clean_text(event.get("tournament") or event.get("country"))
            event_datetime = parse_utc_text_to_ict_datetime(event.get("start")) or datetime_from_text(start_text)
            event_date = event_datetime.date() if event_datetime else date_from_text(start_text)
            time_label = event_datetime.strftime("%H:%M %d/%m") if event_datetime else start_text
            logo = clean_text(event.get("homeTeamIMG") or event.get("awayTeamIMG") or event.get("countryIMG"))
            for channel in event.get("channels") or []:
                if not isinstance(channel, dict):
                    continue
                player_url = clean_text(channel.get("url"))
                if not player_url or player_url in seen_player_urls:
                    continue
                seen_player_urls.add(player_url)
                channel_name = clean_text(channel.get("channel_name") or channel.get("name") or "CDNLive")
                candidates.append(
                    {
                        "event_title": event_title,
                        "start_text": start_text,
                        "time_label": time_label,
                        "tournament": tournament,
                        "sport_name": clean_text(sport_name),
                        "event_date": event_date,
                        "event_datetime": event_datetime,
                        "logo": clean_text(channel.get("image")) or logo,
                        "channel_name": channel_name,
                        "player_url": player_url,
                    }
                )
                if len(candidates) >= CDNLIVE_LIMIT:
                    break
            if len(candidates) >= CDNLIVE_LIMIT:
                break
        if len(candidates) >= CDNLIVE_LIMIT:
            break

    channels = []
    seen_streams = set()

    def resolve(candidate):
        stream_url = resolve_cdnlive_playlist(candidate["player_url"])
        if not stream_url:
            return None
        start_prefix = f"[{candidate['time_label']}] " if candidate["time_label"] else ""
        tournament_suffix = f" | {candidate['tournament']}" if candidate["tournament"] else ""
        return {
            "source": source,
            "name": f"{start_prefix}{candidate['event_title']} - {candidate['channel_name']}{tournament_suffix}",
            "group": CDNLIVE_GROUP,
            "sport": detect_sport(candidate["sport_name"], candidate["tournament"], candidate["event_title"]),
            "logo": candidate["logo"],
            "stream_url": stream_url,
            "referer": CDNLIVE_REFERER,
            "user_agent": UA,
            "event_date": candidate["event_date"],
            "event_datetime": candidate["event_datetime"],
        }

    with ThreadPoolExecutor(max_workers=max(1, CDNLIVE_WORKERS)) as executor:
        futures = [executor.submit(resolve, candidate) for candidate in candidates]
        for future in as_completed(futures):
            channel = future.result()
            if not channel:
                continue
            stream_url = channel["stream_url"]
            if stream_url in seen_streams:
                continue
            seen_streams.add(stream_url)
            channels.append(channel)

    log(f"[{source}] {len(channels)} raw links")
    return channels


def parse_tivihub_matches_m3u(text):
    matches = []
    current = {}
    for raw_line in str(text or "").splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF"):
            attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', line))
            title = line.split(",", 1)[1].strip() if "," in line else attrs.get("match-name", "")
            current = {
                "id": clean_text(attrs.get("match-id") or attrs.get("tvg-id")),
                "title": clean_text(title or attrs.get("match-name")),
                "group": clean_text(attrs.get("group-title") or attrs.get("group")),
                "status": clean_text(attrs.get("match-status")),
                "league": clean_text(attrs.get("league-name")),
                "timestamp": clean_text(attrs.get("match-timestamp")),
                "logo": clean_text(attrs.get("localteam-logo") or attrs.get("visitorteam-logo")),
            }
            continue
        if line.startswith("http") and current.get("id"):
            matches.append(dict(current))
            current = {}
            if len(matches) >= TIVIHUB_LIMIT:
                break
    return matches


def collect_tivihub():
    source = "Tivihub"
    headers = {
        "Accept": "application/json,text/plain,*/*",
        "Referer": TIVIHUB_REFERER,
        "Origin": TIVIHUB_REFERER.rstrip("/"),
    }
    log(f"[{source}] Fetch M3U")
    try:
        response = request_get_no_cache(TIVIHUB_M3U_URL, headers={"Accept": "*/*"}, timeout=45)
        log(f"[{source}] HTTP {response.status_code}")
        if response.status_code != 200:
            return []
    except Exception as exc:
        log(f"[{source}] Error: {exc}")
        return []

    matches = parse_tivihub_matches_m3u(response.text)
    if not matches:
        log(f"[{source}] 0 matches")
        return []

    channels = []
    seen_streams = set()

    def resolve(match):
        match_id = match.get("id")
        if not match_id:
            return []
        detail_url = TIVIHUB_API_BASE_URL.rstrip("/") + "/" + match_id
        data = fetch_json_no_cache(detail_url, headers=headers, timeout=20)
        detail = data.get("data") if isinstance(data, dict) else {}
        if not isinstance(detail, dict):
            return []
        title = clean_text(detail.get("name") or match.get("title") or source)
        league = clean_text(detail.get("league_name") or match.get("league"))
        status = clean_text(detail.get("status") or match.get("status"))
        group_name = clean_text(match.get("group") or "LIVE")
        logo = clean_text(detail.get("localteam_logo") or detail.get("visitorteam_logo") or match.get("logo"))
        referer = clean_text(detail.get("referer")) or TIVIHUB_REFERER
        event_datetime = parse_epoch_to_ict_datetime(detail.get("timestamp") or detail.get("start_at") or match.get("timestamp"))
        event_date = event_datetime.date() if event_datetime else None
        time_label = event_datetime.strftime("%H:%M %d/%m") if event_datetime else ""
        results = []
        for stream in detail.get("link_live") or []:
            if not isinstance(stream, dict):
                continue
            stream_url = clean_text(stream.get("stream_link"))
            if not is_valid_stream_url(stream_url):
                continue
            quality = clean_text(stream.get("display_name") or stream.get("stream_name") or "HD")
            line = clean_text(stream.get("line"))
            suffix_bits = [bit for bit in (league, status, line) if bit]
            suffix = f" | {' | '.join(suffix_bits)}" if suffix_bits else ""
            results.append(
                {
                    "source": source,
                    "name": f"{f'[{time_label}] ' if time_label else ''}{title} [{quality}]{suffix}",
                    "group": f"{TIVIHUB_GROUP_PREFIX} - {group_name}",
                    "sport": detect_sport(group_name, league, title),
                    "logo": logo,
                    "stream_url": stream_url,
                    "referer": referer,
                    "user_agent": UA,
                    "event_date": event_date,
                    "event_datetime": event_datetime,
                }
            )
        return results

    with ThreadPoolExecutor(max_workers=max(1, TIVIHUB_WORKERS)) as executor:
        futures = [executor.submit(resolve, match) for match in matches]
        for future in as_completed(futures):
            for channel in future.result():
                stream_url = channel["stream_url"]
                if stream_url in seen_streams:
                    continue
                seen_streams.add(stream_url)
                channels.append(channel)

    log(f"[{source}] {len(channels)} raw links")
    return channels


def collect_missing_source(name):
    log(f"[{name}] Skipped: file in Downloads contains only HTTP 429 text, not scraper code")
    return []


def collect_source_channels(source_name, collector, grace_minutes=None):
    try:
        channels = collector()
    except Exception as exc:
        log(f"[{source_name}] Fatal error: {exc}")
        channels = []

    unique = []
    seen = set()
    for channel in channels:
        key = channel_key(channel)
        if not key[0] or key in seen:
            continue
        seen.add(key)
        unique.append(channel)

    selected = verify_live_channels(unique)
    selected = filter_current_and_future_events(selected, grace_minutes=grace_minutes)
    return dedupe_and_sort_channels(selected)


SLOW_SOURCE_COLLECTORS = (
    ("KhoGa", "Khô Gà", collect_khoga),
    ("KhanDaiA", "Khandai", collect_khandaia),
    ("PhaoHoaTV", "PhaoHoaTV", collect_phaohoa),
    ("SutBongTV", "Sút Bóng TV", collect_sutbongtv),
    ("PhaLangTV", "Phá Làng TV", collect_phalang),
    ("XoiLacZ", "Xôi Lạc Z TV", collect_xoilacz),
)

SLOW_SOURCE_MIN_GOOD_COUNTS = {
    "KhanDaiA": max(1, KHANDAIA_TTCB_MIN_LINKS // 2),
    "PhaoHoaTV": max(1, PHAOHOA_TTCB_MIN_LINKS // 2),
    "SutBongTV": 10,
    "PhaLangTV": 10,
    "XoiLacZ": 10,
}


def slow_source_name(group):
    normalized = group_key(group)
    for source, expected_group, _collector in SLOW_SOURCE_COLLECTORS:
        if normalized == group_key(expected_group):
            return source
    return ""


def channel_to_cache_row(channel):
    row = {field: channel.get(field, "") for field in SOURCE_CACHE_FIELDS}
    for field in ("event_date", "event_datetime"):
        if hasattr(row.get(field), "isoformat"):
            row[field] = row[field].isoformat()
    return row


def row_to_cached_channel(row, source=None, group=None):
    if not isinstance(row, dict) or not is_valid_stream_url(row.get("stream_url")):
        return None
    channel = {field: row.get(field, "") for field in SOURCE_CACHE_FIELDS}
    if source:
        channel["source"] = source
    if group:
        channel["group"] = group
    return channel


def load_slow_source_archive():
    try:
        payload = json.loads(SLOW_SOURCES_ARCHIVE.read_text(encoding="utf-8"))
    except Exception as exc:
        log(f"[SlowSources] Archive unavailable: {exc}")
        return []
    sources = payload.get("sources") if isinstance(payload, dict) else None
    if not isinstance(sources, dict):
        return []
    channels = []
    source_groups = {source: group for source, group, _collector in SLOW_SOURCE_COLLECTORS}
    for source, rows in sources.items():
        if not isinstance(rows, list):
            continue
        group = source_groups.get(source, "")
        for row in rows:
            channel = row_to_cached_channel(row, source, group)
            if channel:
                channels.append(channel)
    channels = dedupe_and_sort_channels(filter_current_and_future_events(channels, grace_minutes=SLOW_SOURCE_GRACE_MINUTES))
    if channels:
        log(f"[SlowSources] Loaded archive: {len(channels)} links from {SLOW_SOURCES_ARCHIVE.name}")
    return channels


def save_slow_source_archive(channels_by_source):
    existing = {}
    try:
        payload = json.loads(SLOW_SOURCES_ARCHIVE.read_text(encoding="utf-8"))
        existing = payload.get("sources") if isinstance(payload, dict) and isinstance(payload.get("sources"), dict) else {}
    except Exception:
        existing = {}

    source_groups = {source: group for source, group, _collector in SLOW_SOURCE_COLLECTORS}
    next_sources = dict(existing)
    for source, channels in channels_by_source.items():
        channels = dedupe_and_sort_channels(filter_current_and_future_events(channels or [], grace_minutes=SLOW_SOURCE_GRACE_MINUTES))
        if not channels:
            continue
        existing_rows = existing.get(source) if isinstance(existing.get(source), list) else []
        min_good_count = SLOW_SOURCE_MIN_GOOD_COUNTS.get(source, 1)
        if existing_rows and len(channels) < min_good_count:
            log(
                f"[SlowSources] Keep archive for {source}: "
                f"current={len(channels)} archive={len(existing_rows)} min={min_good_count}"
            )
            continue
        rows = []
        seen = set()
        for channel in channels:
            channel = dict(channel)
            channel["source"] = source
            channel["group"] = channel.get("group") or source_groups.get(source, source)
            key = channel_key(channel)
            if not key[0] or key in seen:
                continue
            seen.add(key)
            rows.append(channel_to_cache_row(channel))
        if rows:
            next_sources[source] = rows

    payload = {"updated": now_ict(), "sources": next_sources}
    tmp_path = SLOW_SOURCES_ARCHIVE.with_suffix(SLOW_SOURCES_ARCHIVE.suffix + ".tmp")
    tmp_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp_path.replace(SLOW_SOURCES_ARCHIVE)


def collect_slow_sources():
    previous = load_slow_sources()
    previous.extend(load_slow_source_archive())
    previous = dedupe_and_sort_channels(previous)
    previous_by_source = {}
    for channel in previous:
        previous_by_source.setdefault(channel.get("source"), []).append(channel)

    channels = []
    counts = {}
    selected_by_source = {}
    for source, _group, collector in SLOW_SOURCE_COLLECTORS:
        log("")
        selected = collect_source_channels(source, collector, grace_minutes=SLOW_SOURCE_GRACE_MINUTES)
        min_good_count = SLOW_SOURCE_MIN_GOOD_COUNTS.get(source, 1)
        cached = previous_by_source.get(source, [])
        if cached and (len(selected) < min_good_count or source == "XoiLacZ"):
            log(f"[{source}] Keep cached snapshot: current={len(selected)} cache={len(cached)} min={min_good_count}")
            selected = dedupe_and_sort_channels(filter_current_and_future_events(selected + cached, grace_minutes=SLOW_SOURCE_GRACE_MINUTES))
        counts[source] = len(selected)
        selected_by_source[source] = selected
        channels.extend(selected)
    channels = dedupe_and_sort_channels(channels)
    save_slow_source_archive(selected_by_source)
    write_slow_sources_m3u(channels)
    log(f"[DONE] Slow-source playlist: {len(channels)} links -> {SLOW_SOURCES_M3U}")
    for source, count in counts.items():
        log(f"[DONE] {source}: {count}")
    return channels, counts


def write_slow_sources_m3u(channels):
    channels = scheduled_output_channels(channels)
    with SLOW_SOURCES_M3U.open("w", encoding="utf-8") as f:
        f.write("#EXTM3U\n")
        f.write(f"# Updated : {now_ict()}\n")
        f.write(f"# Total   : {len(channels)}\n\n")
        for channel in channels:
            source = clean_text(channel.get("source"))
            group = output_group(channel)
            name = remove_icons(channel.get("name", group or source or "Unknown"))
            logo = clean_text(channel.get("logo"))
            f.write(
                f'#EXTINF:-1 tvg-id="{source}" tvg-logo="{logo}" '
                f'group-title="{group}",{name}\n'
            )
            referer = clean_text(channel.get("referer"))
            user_agent = clean_text(channel.get("user_agent"))
            if referer and should_write_referrer(channel):
                f.write(f"#EXTVLCOPT:http-referrer={referer}\n")
            if user_agent and should_write_user_agent(channel):
                f.write(f"#EXTVLCOPT:http-user-agent={user_agent}\n")
            f.write(f'{channel.get("stream_url", "")}\n\n')


def load_slow_sources():
    if not SLOW_SOURCES_M3U.exists():
        return []
    try:
        text = SLOW_SOURCES_M3U.read_text(encoding="utf-8")
    except Exception as exc:
        log(f"[SlowSources] Read error: {exc}")
        return []

    channels = []
    current = {"title": "", "logo": "", "group": "", "raw_options": []}
    for raw_line in text.splitlines():
        line = raw_line.strip()
        if not line:
            continue
        if line.startswith("#EXTINF"):
            current = parse_extinf(line)
            source_match = re.search(r'tvg-id="([^"]*)"', line)
            current["source"] = clean_text(source_match.group(1)) if source_match else ""
            current["raw_extinf"] = line
            current["raw_options"] = []
            continue
        if line.startswith("#EXTGRP:"):
            current["group"] = clean_text(line.split(":", 1)[1])
            continue
        if line.startswith(("#EXTVLCOPT", "#KODIPROP", "#EXTHTTP")):
            current.setdefault("raw_options", []).append(line)
            continue
        if not line.startswith(("http://", "https://")):
            continue
        group = clean_text(current.get("group"))
        source = clean_text(current.get("source")) or slow_source_name(group)
        if not source:
            continue
        referer = ""
        user_agent = ""
        for option in current.get("raw_options") or []:
            lowered = option.lower()
            if lowered.startswith("#extvlcopt:http-referrer="):
                referer = clean_text(option.split("=", 1)[1])
            elif lowered.startswith("#extvlcopt:http-user-agent="):
                user_agent = clean_text(option.split("=", 1)[1])
        channels.append(
            {
                "source": source,
                "name": current.get("title") or group or source,
                "group": group,
                "logo": current.get("logo", ""),
                "stream_url": line,
                "referer": referer,
                "user_agent": user_agent,
                "raw_extinf": current.get("raw_extinf", ""),
                "raw_options": list(current.get("raw_options") or []),
                "preserve_extinf": False,
            }
        )
    channels = filter_current_and_future_events(channels)
    channels = dedupe_and_sort_channels(channels)
    log(f"[SlowSources] Loaded {len(channels)} links from {SLOW_SOURCES_M3U.name}")
    return channels


def split_m3u_text_blocks(text):
    header = []
    blocks = []
    current = []
    in_block = False
    for line in (text or "").splitlines():
        if line.startswith("#EXTINF"):
            if current:
                blocks.append(current)
            current = [line]
            in_block = True
        elif in_block:
            current.append(line)
            if line and not line.startswith("#"):
                blocks.append(current)
                current = []
                in_block = False
        else:
            header.append(line)
    if current:
        blocks.append(current)
    return header, blocks


def merge_slow_source_playlists(channels, previous=()):
    """Publish collected snapshots without fetching any other source."""
    if not channels:
        log("[SlowSources] Empty snapshot; keep combined playlists unchanged")
        return
    sources = {ch.get("source") for ch in channels}
    groups = {group_key(group) for source, group, _ in SLOW_SOURCE_COLLECTORS if source in sources}
    groups.update(group_key(ch.get("group", "")) for ch in channels
                  if ch.get("source") in {"TraDaTV", "NemBienTV", "AntLive"})
    if "XoiLacZ" in sources:
        groups.update({group_key("XL-FLV"), group_key("XL-Sports")})
    urls = {ch.get("stream_url") for ch in list(previous) + list(channels)
            if ch.get("source") in sources}
    for target, ott in ((ALL_M3U, False), (OTT_M3U, True)):
        if not target.exists():
            raise RuntimeError(f"Missing {target.name}; cannot merge sports snapshot")
        header, blocks = split_m3u_text_blocks(target.read_text(encoding="utf-8-sig"))
        kept = []
        for block in blocks:
            info = parse_extinf(block[0])
            group = next((line.split(":", 1)[1] for line in block if line.startswith("#EXTGRP:")), info["group"])
            if group_key(group) in groups or m3u_block_stream_url(block) in urls:
                continue
            kept.append(block)
        temporary = target.with_suffix(".merge-slow.tmp.m3u")
        try:
            if ott:
                write_ott_m3u(temporary, select_ott_compatible_channels(channels))
            else:
                main_channels, _flv = split_ott_channels(channels)
                write_m3u(temporary, main_channels)
            _, additions = split_m3u_text_blocks(temporary.read_text(encoding="utf-8-sig"))
            write_m3u_text_blocks(target, header, kept + additions)
        finally:
            temporary.unlink(missing_ok=True)
        log(f"[SlowSources] Merged {len(additions)} entries into {target.name}")


def m3u_block_is_highlight(block):
    joined = "\n".join(block).lower()
    return any(tag in joined for tag in ('group-title="highlight', '#extgrp:highlight',
                                         'group-title="hl24h"', '#extgrp:hl24h'))


def m3u_block_stream_url(block):
    for line in block:
        line = clean_text(line)
        if line.startswith(("http://", "https://")):
            return line
    return ""


def m3u_block_highlight_date(block):
    stream_url = m3u_block_stream_url(block)
    title = next((parse_extinf(line)["title"] for line in block if line.startswith("#EXTINF")), "")
    referer = extvlcopt_value(block, "http-referrer")
    return (
        h24_date_from_media_url(stream_url)
        or supersport_date_from_media_url(stream_url)
        or dasfootball_date_from_url(referer)
        or date_from_text(title)
    )


def filter_recent_highlight_blocks(blocks, retention_days=None):
    retention_days = max(1, int(retention_days or HIGHLIGHT_RETENTION_DAYS))
    cutoff = datetime.now(TZ_VN).date() - timedelta(days=retention_days - 1)
    kept = []
    removed = 0
    for block in blocks:
        if not m3u_block_is_highlight(block):
            kept.append(block)
            continue
        event_date = m3u_block_highlight_date(block)
        if event_date and event_date < cutoff:
            removed += 1
            continue
        kept.append(block)
    if removed:
        log(f"[Highlight] Removed old M3U blocks older than {retention_days} days: {removed}")
    return kept


def update_m3u_header(header, total):
    result = []
    wrote_total = False
    for line in header:
        if line.startswith("# Updated :"):
            result.append(f"# Updated : {now_ict()}")
        elif line.startswith("# Total   :"):
            result.append(f"# Total   : {total}")
            wrote_total = True
        else:
            result.append(line)
    if not result or not result[0].startswith("#EXTM3U"):
        result.insert(0, "#EXTM3U")
    if not wrote_total:
        result.insert(1, f"# Total   : {total}")
    while result and result[-1] == "":
        result.pop()
    return result


def write_m3u_text_blocks(path, header, blocks):
    blocks = normalize_scheduled_playlist_blocks(blocks, ott=path.name.lower() == "ott.m3u")
    header = update_m3u_header(header[:4], len(blocks))
    output = "\n".join(header).rstrip() + "\n\n"
    if blocks:
        output += "\n\n".join("\n".join(block).rstrip() for block in blocks).rstrip() + "\n"
    path.write_text(output, encoding="utf-8")


def normalize_scheduled_playlist_blocks(blocks, ott=False):
    rows = []
    group_order = {}
    for index, original in enumerate(blocks):
        block = list(original)
        inf_index = next((i for i, line in enumerate(block) if line.startswith("#EXTINF")), None)
        if inf_index is None:
            rows.append(((len(group_order), 9_999_999_999, index), block))
            continue
        info = parse_extinf(block[inf_index])
        group = next((line.split(":", 1)[1] for line in block if line.startswith("#EXTGRP:")), info["group"])
        group_order.setdefault(group, len(group_order))
        ch = {"name": info["title"], "group": group, "raw_extinf": block[inf_index],
              "stream_url": m3u_block_stream_url(block)}
        highlight = m3u_block_is_highlight(block)
        if not highlight:
            ch = normalize_match_schedule(ch)
            block[inf_index] = ch["raw_extinf"]
        time_value = channel_time_sort_value(ch) if not highlight else 9_999_999_999
        if ott:
            key = (1 if highlight else 0, time_value, index if highlight else ott_match_sort_title(ch), index)
        else:
            key = (group_order[group], time_value, index)
        rows.append((key, block))
    return [block for _, block in sorted(rows, key=lambda row: row[0])]


def replace_highlight_blocks(path, highlight_blocks):
    if not path.exists():
        return 0, len(highlight_blocks), len(highlight_blocks)
    header, blocks = split_m3u_text_blocks(path.read_text(encoding="utf-8"))
    kept = [block for block in blocks if not m3u_block_is_highlight(block)]
    merged = kept + filter_recent_highlight_blocks(list(highlight_blocks))
    write_m3u_text_blocks(path, header, merged)
    return len(kept), len(highlight_blocks), len(merged)


def highlight_blocks_from_file():
    if not HIGHLIGHT_M3U.exists():
        return []
    _header, blocks = split_m3u_text_blocks(HIGHLIGHT_M3U.read_text(encoding="utf-8"))
    return filter_recent_highlight_blocks([block for block in blocks if m3u_block_is_highlight(block)])


def ott_highlight_blocks_from_channels(channels):
    blocks = []
    for channel in channels:
        stream_url = clean_text(channel.get("stream_url"))
        if not stream_url:
            continue
        name = ott_display_text(channel.get("name", "Unknown"))
        group = "HL24h" if output_group(channel) == "HL24h" else "Highlight"
        blocks.append([f"#EXTINF:0,{name}", f"#EXTGRP:{group}", stream_url])
    return blocks


def ott_highlight_blocks_from_file():
    blocks = []
    for block in highlight_blocks_from_file():
        title = "Highlight"
        stream_url = ""
        for line in block:
            if line.startswith("#EXTINF"):
                title = ott_display_text(line.rsplit(",", 1)[-1].strip() or "Highlight")
            elif line and not line.startswith("#"):
                stream_url = clean_text(line)
        if stream_url:
            group = "HL24h" if urlparse(stream_url).hostname == "cdn.24h.com.vn" else "Highlight"
            blocks.append([f"#EXTINF:0,{title}", f"#EXTGRP:{group}", stream_url])
    return blocks


def refresh_dasfootball_order():
    try:
        page = dasfootball_fetch_text(DASFOOTBALL_BASE_URL, timeout=20)
        fixtures = {}
        for index, url in enumerate(extract_dasfootball_highlight_urls(page, DASFOOTBALL_BASE_URL)):
            day = dasfootball_date_from_url(url)
            title = re.sub(r"\s+highlights?.*$", "", title_from_url_slug(url), flags=re.I)
            key = highlight_fixture_key({"name": title})
            if day and key.startswith("match:"):
                fixtures.setdefault(key, {"date": day.isoformat(), "order": index})
        if fixtures:
            (BASE_DIR / "dasfootball_order.json").write_text(
                json.dumps({"updated": now_ict(), "fixtures": fixtures}, ensure_ascii=False, indent=2) + "\n",
                encoding="utf-8",
            )
            log(f"[Highlight] DasFootball reference order: {len(fixtures)} fixtures")
    except Exception as exc:
        log(f"[Highlight] Keep previous DasFootball order: {exc}")


def repair_h24_missing_halves(channels):
    halves = {}
    media_fixtures = {}
    for channel in channels:
        if "cdn.24h.com.vn" in clean_text(channel.get("stream_url")):
            part = h24_stream_part_number(channel.get("stream_url"))
            if part:
                halves.setdefault(highlight_fixture_key(channel), set()).add(part)
                media_fixtures[h24_variant_family_key(channel.get("stream_url"))] = highlight_fixture_key(channel)
    missing = {key for key, parts in halves.items() if parts != {"1", "2"}}
    if not missing:
        return channels
    try:
        listing = fetch_text(urljoin(H24_BASE_URL, "video-highlight-c953.html"), headers=h24_headers(), timeout=20)
        articles = extract_h24_article_urls(listing, H24_BASE_URL)
    except Exception as exc:
        log(f"[24hHighlight] Half repair listing failed: {exc}")
        return channels

    def repair_article(url):
        try:
            page = fetch_text(url, headers=h24_headers(url), timeout=15)
            title = clean_highlight_title(title_from_html_page(page, ""))
            key = highlight_fixture_key({"name": title})
            media = extract_h24_media_urls(page)
            related = {media_fixtures.get(h24_variant_family_key(u)) for u in media}
            if key not in missing and not (related & missing):
                return []
            # Prefer the match article over opinion articles reusing its video.
            if not key.startswith("match:"):
                return []
            result = []
            for stream, day in best_h24_stream_variants([(u, h24_date_from_media_url(u)) for u in media]):
                part = h24_stream_part_label(stream)
                if not part or not day or day not in h24_allowed_highlight_dates():
                    continue
                if not is_working_m3u8(stream, referer=H24_BASE_URL, user_agent=UA):
                    continue
                result.append({"source": "24hHighlight", "group": "Highlight", "name": f"{title} [{part}]",
                               "stream_url": stream, "logo": "", "referer": H24_BASE_URL,
                               "user_agent": UA, "event_date": day, "skip_event_filter": True})
            return result
        except Exception:
            return []
    with ThreadPoolExecutor(max_workers=8) as executor:
        repaired = [ch for result in executor.map(repair_article, articles[:80]) for ch in result]
    if repaired:
        log(f"[24hHighlight] Re-read articles: {len(repaired)} half links")
        channels = dedupe_and_sort_channels(channels + repaired)
        merge_and_save_h24_highlight_cache([ch for ch in channels if ch.get("source") == "24hHighlight"])
    return channels


def previous_vsc_highlights():
    if not HIGHLIGHT_M3U.exists():
        return []
    today = datetime.now(TZ_VN).date()
    cutoff = today - timedelta(days=4)
    rows = []
    _, blocks = split_m3u_text_blocks(HIGHLIGHT_M3U.read_text(encoding="utf-8-sig"))
    for block in blocks:
        url = m3u_block_stream_url(block)
        if urlparse(url).hostname != "storage-api.sports-data.online":
            continue
        info = next((parse_extinf(line) for line in block if line.startswith("#EXTINF")), {})
        day = date_from_text(info.get("title", ""))
        if day and cutoff <= day <= today:
            rows.append(dict(source="VSCHighlight", group="Highlight", stream_url=url,
                             name=info["title"], logo=info.get("logo", ""), event_date=day,
                             skip_event_filter=True))
    return rows


def collect_vsc_highlights():
    site = VSC9_URL.rstrip("/")
    today = datetime.now(TZ_VN).date()
    cutoff = today - timedelta(days=4)
    rows = {}
    for page in range(1, 6):
        try:
            response = request_get(site + "/api/proxy/data/lives/highlights",
                                   params=dict(page=page, pageSize=100, timezone="Asia/Ho_Chi_Minh"),
                                   headers={"Referer": site + "/highlight"}, timeout=12)
            response.raise_for_status()
            result = response.json()["result"]
            items = result["data"]
        except Exception as exc:
            log(f"[VSCHighlight] Page {page} unavailable: {exc}")
            break
        for item in items:
            dt = parse_epoch_to_ict_datetime(item.get("matchTimeEpoch"))
            url = clean_text(item.get("urlM3u8") or item.get("url"))
            title = clean_text(item.get("title"))
            if not (dt and cutoff <= dt.date() <= today and title and is_hls_url(url)):
                continue
            rows.setdefault(url, dict(source="VSCHighlight", group="Highlight",
                                      name=f"{title} [{dt.date().isoformat()}]", logo=item.get("thumbnail") or "",
                                      stream_url=url, event_date=dt.date(), skip_event_filter=True))
        if not items or page >= int(result.get("totalPages") or 1):
            break
    log(f"[VSCHighlight] {len(rows)} distinct recent HLS links")
    for cached in previous_vsc_highlights():
        rows.setdefault(cached["stream_url"], cached)
    return list(rows.values())


def collect_current_highlights():
    refresh_dasfootball_order()
    highlight_sources = []
    highlight_sources.extend(collect_vsc_highlights())
    from youtube_highlight_collector import load_channels
    highlight_sources.extend(load_channels())
    highlight_sources.extend(filter_recent_highlights(collect_source_channels("SuperSportHighlight", collect_supersport_highlights)))
    dasfootball_channels = []
    dasfootball_channels = filter_recent_highlights(dasfootball_channels)
    previous_dasfootball = collect_previous_dasfootball_playlist()
    if previous_dasfootball:
        dasfootball_channels = filter_recent_highlights(dedupe_and_sort_channels(dasfootball_channels + previous_dasfootball))
        log(f"[DasFootballHighlight] After cache merge: {len(dasfootball_channels)}")
    highlight_sources.extend(dasfootball_channels)
    if INCLUDE_MYSPORT_HIGHLIGHTS:
        highlight_sources.extend(filter_recent_highlights(collect_source_channels("MySportHighlights", collect_mysport_highlights)))
    highlight_sources.extend(filter_recent_highlights(collect_source_channels("24hHighlight", collect_24h_highlights)))
    if INCLUDE_TINHLAGI_HIGHLIGHTS:
        highlight_sources.extend(filter_recent_highlights(collect_source_channels("TinhlagiAppHighlight", collect_tinhlagi_app_highlights)))
    highlight_channels = filter_recent_highlights(dedupe_and_sort_channels(highlight_sources))
    if HIGHLIGHT_KEEP_PREVIOUS_ON_LOW and len(highlight_channels) < max(1, HIGHLIGHT_MIN_GOOD_COUNT):
        log(
            f"[Highlight] Low count {len(highlight_channels)} < {HIGHLIGHT_MIN_GOOD_COUNT}; "
            "merge previous highlight.m3u"
        )
        previous_highlights = collect_previous_highlight_playlist()
        if previous_highlights:
            highlight_channels = filter_recent_highlights(dedupe_and_sort_channels(highlight_channels + previous_highlights))
            log(f"[Highlight] After previous merge: {len(highlight_channels)}")
    return dedupe_and_sort_channels(repair_h24_missing_halves(highlight_channels))


def merge_local_dasfootball_playlists():
    """Merge committed playlists only: never fetch sources or probe streams."""
    if not DASFOOTBALL_M3U.exists():
        raise RuntimeError("Missing dasfootball.m3u; preserving combined playlists")
    channels = collect_previous_dasfootball_playlist(local_only=True)
    if not channels:
        raise RuntimeError("DasFootball snapshot is empty; preserving combined playlists")
    if HIGHLIGHT_M3U.exists():
        _, blocks = split_m3u_text_blocks(HIGHLIGHT_M3U.read_text(encoding="utf-8-sig"))
        for block in blocks:
            url = m3u_block_stream_url(block)
            referer = extvlcopt_value(block, "http-referrer")
            if "dasfootball.com" in referer.lower():
                continue
            info = next((parse_extinf(line) for line in block if line.startswith("#EXTINF")), None)
            if not info or not url:
                continue
            source = ("24hHighlight" if "cdn.24h.com.vn" in url else
                      "SuperSportHighlight" if "vod.supersport.com" in url else "PreviousHighlight")
            channels.append({"source": source, "group": "Highlight", "name": info["title"],
                             "stream_url": url, "logo": info["logo"], "referer": referer,
                             "user_agent": extvlcopt_value(block, "http-user-agent"),
                             "event_date": m3u_block_highlight_date(block), "skip_event_filter": True})
    for channel in channels:
        channel["group"] = "Highlight"
    channels = filter_recent_highlights(dedupe_and_sort_channels(channels))
    write_m3u(HIGHLIGHT_M3U, channels)
    replace_highlight_blocks(ALL_M3U, highlight_blocks_from_file())
    replace_highlight_blocks(OTT_M3U, ott_highlight_blocks_from_channels(channels))
    log(f"[MergeOnly] {len(channels)} highlights merged from local M3U files; no network requests")


def main():
    log("=" * 60)
    mode = "verify live links" if VERIFY_STREAMS else "raw m3u8 collection"
    log(f"Combined M3U collector - {now_ict()} - {mode} - run_mode={RUN_MODE}")
    log("=" * 60)

    if RUN_MODE == "merge_dasfootball":
        merge_local_dasfootball_playlists()
        return

    if RUN_MODE == "merge_youtube":
        from youtube_highlight_collector import load_channels
        channels = filter_recent_highlights(dedupe_and_sort_channels(repair_h24_missing_halves(
            load_channels() + collect_previous_highlight_playlist())))
        write_m3u(HIGHLIGHT_M3U, channels)
        replace_highlight_blocks(ALL_M3U, highlight_blocks_from_file())
        replace_highlight_blocks(OTT_M3U, ott_highlight_blocks_from_channels(channels))
        return

    if RUN_MODE == "vsc9":
        channels = filter_current_and_future_events(collect_vsc9())
        if not channels:
            raise RuntimeError("VSC9 returned no current streams; preserving previous outputs")
        for channel in channels:
            channel["referer"] = ""
            channel["user_agent"] = ""
        save_source_cache(VSC9_CACHE, channels, VSC9_URL)
        snapshot = BASE_DIR / "vsc9.m3u"
        write_m3u(snapshot, channels)
        for target, ott in ((ALL_M3U, False), (OTT_M3U, True)):
            if not target.exists():
                continue
            header, blocks = split_m3u_text_blocks(target.read_text(encoding="utf-8-sig"))
            kept = []
            for block in blocks:
                label = " ".join(block[:2])
                if "Vua Sân Cỏ" in label or "Vua San Co" in label:
                    continue
                title = block[0].split(",", 1)[-1]
                if not m3u_block_is_highlight(block) and not filter_current_and_future_events([{"name": title}]):
                    continue
                kept.append(block)
            temporary = BASE_DIR / "vsc9_merge.tmp.m3u"
            try:
                if ott:
                    write_ott_m3u(temporary, select_ott_compatible_channels(channels))
                else:
                    write_m3u(temporary, channels)
                _, additions = split_m3u_text_blocks(temporary.read_text(encoding="utf-8-sig"))
                write_m3u_text_blocks(target, header, kept + additions)
            finally:
                temporary.unlink(missing_ok=True)
        return

    if RUN_MODE == "slow":
        previous = load_slow_sources()
        channels, _counts = collect_slow_sources()
        merge_slow_source_playlists(channels, previous)
        return

    if RUN_MODE == "merge_slow":
        merge_slow_source_playlists(load_slow_sources())
        return

    if RUN_MODE in {"dasfootball", "dasfootball_snapshot", "merge_dasfootball"}:
        fresh = (filter_recent_highlights(collect_source_channels("DasFootballHighlight", collect_dasfootball_highlights))
                 if RUN_MODE in {"dasfootball", "dasfootball_snapshot"} else [])
        previous = collect_previous_dasfootball_playlist(local_only=RUN_MODE == "dasfootball_snapshot")
        channels = filter_recent_highlights(dedupe_and_sort_channels(fresh + previous))
        if RUN_MODE in {"dasfootball", "dasfootball_snapshot"} and not fresh:
            raise RuntimeError("DasFootball returned no fresh videos; preserving previous files")
        if RUN_MODE == "dasfootball_snapshot":
            write_m3u(DASFOOTBALL_M3U, channels)
            log("[DasFootball] Standalone snapshot ready; combined playlists are unchanged")
            return
        if RUN_MODE != "merge_dasfootball":
            refresh_dasfootball_order()
            channels = dedupe_and_sort_channels(channels)
        write_m3u(DASFOOTBALL_M3U, channels)
        if RUN_MODE == "dasfootball_snapshot":
            return
        other = collect_previous_highlight_playlist()
        merged = filter_recent_highlights(dedupe_and_sort_channels(repair_h24_missing_halves(channels + other)))
        write_m3u(HIGHLIGHT_M3U, merged)
        replace_highlight_blocks(ALL_M3U, highlight_blocks_from_file())
        replace_highlight_blocks(OTT_M3U, ott_highlight_blocks_from_channels(merged))
        return

    if RUN_MODE == "highlight":
        highlight_channels = collect_current_highlights()
        if WRITE_HIGHLIGHT_M3U:
            write_m3u(HIGHLIGHT_M3U, highlight_channels)
        all_counts = replace_highlight_blocks(ALL_M3U, highlight_blocks_from_file())
        ott_counts = replace_highlight_blocks(OTT_M3U, ott_highlight_blocks_from_channels(highlight_channels))
        log("")
        log(f"[DONE] Highlight unique links: {len(highlight_channels)}")
        log(f"[DONE] Updated all.m3u highlight blocks: kept={all_counts[0]} add={all_counts[1]} total={all_counts[2]}")
        log(f"[DONE] Updated ott.m3u highlight blocks: kept={ott_counts[0]} add={ott_counts[1]} total={ott_counts[2]}")
        log(f"[DONE] HIGHLIGHT M3U: {HIGHLIGHT_M3U}")
        return

    collectors = [
        ("HoiQuan3", collect_hoiquan3),
        ("HoiQuan1", collect_hoiquan1),
        (
            "HoiQuan2",
            lambda: collect_grouped_json(
                "HoiQuan2",
                "https://pub-26bab83910ab4b5781549d12d2f0ef6f.r2.dev/hoiquan1.json",
                "Hoi Quan",
                HOIQUAN1_REFERER,
            ),
        ),
        (
            "ThienDinh",
            lambda: collect_standard_api(
                "ThienDinh",
                "https://sv.thiendinhtv.xyz/api/v1/external/fixtures/unfinished",
                "",
                "Thien Dinh",
            ),
        ),
        (
            "XayCon",
            lambda: collect_standard_api(
                "XayCon",
                "https://sv.xaycontv.xyz/api/v1/external/fixtures/unfinished",
                XAYCON_REFERER,
                "Xay Con",
            ),
        ),
        ("VongCamTV", collect_vongcam),
        ("BiaomTV", collect_biaom),
        ("TamQuocTV", collect_tamquoc),
        ("LuongSonTV", collect_luongson),
        ("TieuLamWC", collect_tieulamwc),
        (
            "QueChoaTV",
            lambda: collect_grouped_json(
                "QueChoaTV",
                "https://apithethao1.vercel.app/quechoatv",
                "Que Choa TV",
                QUECHOA_HOME_URL,
            ),
        ),
        ("GioVang", collect_giovang_api),
        ("SocoliveTV", collect_socolive),
        (
            "AllChannelM3U",
            lambda: collect_m3u_playlist(
                "AllChannelM3U",
                ALL_CHANNEL_M3U_URL,
                "All Channel",
                referer="",
                preserve_group=True,
                allow_non_m3u8=True,
                timeout=60,
                retries=3,
                default_referer_to_playlist=False,
                user_agent="",
                preserve_extinf=True,
            ),
        ),
        ("VTV", collect_vtv_channels),
        ("VTVBackup", collect_vtv_backup),
        ("VTVgo", collect_vtvgo_fast),
        ("BacbennyTV360", collect_tv360_events),
        ("TLCabExtras", collect_tlcab_extras),
        ("CloudOKPremierLeague", collect_cloudok_premier_league),
        ("SaoKeTV", collect_saoketv),
        ("TraDaTV", collect_tradatv),
        ("NemBienTV", collect_nembientv),
        ("AntLive", collect_antlive),
        ("S8TV", collect_s8tv),
        ("GaVang", collect_gavang),
        ("VSC9", collect_vsc9),
        ("VeboTV", collect_vebotv),
        ("MebongTV", collect_mebongtv),
        ("AzabuLive", collect_azabu_live),
        (
            "TV365KidsInternational",
            lambda: collect_m3u_playlist(
                "TV365KidsInternational",
                TV365_ERROR_M3U_URL,
                "TV365",
                preserve_group=True,
                allow_non_m3u8=True,
                timeout=60,
                retries=3,
                allowed_groups=("thieu nhi", "quoc te"),
                default_referer_to_playlist=False,
                user_agent="",
                preserve_extinf=True,
            ),
        ),
        (
            "TieuLamTV",
            lambda: collect_m3u_playlist(
                "TieuLamTV",
                "https://raw.githubusercontent.com/Bacbenny/testtieulam/refs/heads/main/output/iptv.m3u",
                "Tieu Lam TV",
                referer=TIEULAMWC_REFERERS[0] if TIEULAMWC_REFERERS else "https://sv2.tieulam2.xyz/",
            ),
        ),
        ("HoaDaoTV", collect_hoadaotv),
        ("QueChoa8", lambda: collect_missing_source("QueChoa8")),
    ]

    all_channels = load_slow_sources()
    per_source_counts = {}
    for source, _group, _collector in SLOW_SOURCE_COLLECTORS:
        per_source_counts[source] = sum(1 for channel in all_channels if channel.get("source") == source)
    missing_slow_sources = [
        source
        for source, _group, _collector in SLOW_SOURCE_COLLECTORS
        if source in REQUIRED_SLOW_SOURCES and per_source_counts.get(source, 0) <= 0
    ]
    if not all_channels or missing_slow_sources:
        if missing_slow_sources:
            log(f"[SlowSources] Missing sources in snapshot: {', '.join(missing_slow_sources)}; refresh now")
        else:
            log("[SlowSources] Playlist unavailable; collect directly for this run")
        all_channels, slow_counts = collect_slow_sources()
        per_source_counts.update(slow_counts)
    for source_name, collector in collectors:
        log("")
        selected = collect_source_channels(source_name, collector)
        per_source_counts[source_name] = len(selected)
        if selected:
            all_channels.extend(selected)

    supplemental_channels = supplement_from_thethaocoban_if_needed(all_channels, per_source_counts)
    if supplemental_channels:
        all_channels.extend(supplemental_channels)
    missing_flv_channels = supplement_missing_flv_from_thethaocoban(all_channels, per_source_counts)
    if missing_flv_channels:
        all_channels.extend(missing_flv_channels)

    # Reference supplements and cached sources must obey the same expiry rule.
    all_channels = filter_current_and_future_events(all_channels)
    base_deduped_with_ott = dedupe_and_sort_channels(all_channels)
    base_deduped, _base_flv_channels = split_ott_channels(base_deduped_with_ott)
    base_ott_deduped = select_ott_compatible_channels(base_deduped_with_ott)
    write_m3u(ALL_M3U, base_deduped)
    write_ott_m3u(OTT_M3U, base_ott_deduped)

    if RUN_MODE in {"live", "base"}:
        highlight_blocks = highlight_blocks_from_file()
        ott_highlight_blocks = ott_highlight_blocks_from_file()
        all_counts = replace_highlight_blocks(ALL_M3U, highlight_blocks) if highlight_blocks else (len(base_deduped), 0, len(base_deduped))
        ott_counts = (
            replace_highlight_blocks(OTT_M3U, ott_highlight_blocks)
            if ott_highlight_blocks
            else (len(base_ott_deduped), 0, len(base_ott_deduped))
        )
        log("")
        log(f"[DONE] Live unique links: {len(base_deduped)}")
        log(f"[DONE] OTT live unique links: {len(base_ott_deduped)}")
        log(f"[DONE] Kept highlight blocks in all.m3u: add={all_counts[1]} total={all_counts[2]}")
        log(f"[DONE] Kept highlight blocks in ott.m3u: add={ott_counts[1]} total={ott_counts[2]}")
        for source_name, count in per_source_counts.items():
            log(f"[DONE] {source_name}: {count}")
        log(f"[DONE] M3U: {ALL_M3U}")
        log(f"[DONE] OTT M3U: {OTT_M3U}")
        return

    highlight_channels = []
    log("")
    highlight_channels = collect_current_highlights()
    per_source_counts["Highlight"] = len(highlight_channels)
    if WRITE_HIGHLIGHT_M3U:
        write_m3u(HIGHLIGHT_M3U, highlight_channels)
    if INCLUDE_HIGHLIGHT_IN_MAIN and highlight_channels:
        all_channels.extend(highlight_channels)

    deduped_with_ott = dedupe_and_sort_channels(all_channels)
    deduped, _flv_channels = split_ott_channels(deduped_with_ott)
    ott_deduped = select_ott_compatible_channels(deduped_with_ott)
    write_m3u(ALL_M3U, deduped)

    write_ott_m3u(OTT_M3U, ott_deduped)
    tinhlagi_raw_count = 0
    thethaocoban_raw_count = 0
    if WRITE_RAW_REFERENCE_M3U:
        tinhlagi_raw_count = write_raw_playlist(TINHLAGI_M3U, "TinhLaGiRaw", TINHLAGI_SPORT_M3U_URL)
        thethaocoban_raw_count = write_raw_playlist(THETHAOCOBAN_M3U, "TheThaoCoBanRaw", THETHAOCOBAN_M3U_URL)

    log("")
    log(f"[DONE] Total unique links: {len(deduped)}")
    log(f"[DONE] OTT unique links: {len(ott_deduped)}")
    if WRITE_HIGHLIGHT_M3U:
        log(f"[DONE] Highlight unique links: {len(highlight_channels)}")
    if WRITE_RAW_REFERENCE_M3U:
        log(f"[DONE] TinhLaGi raw links: {tinhlagi_raw_count}")
        log(f"[DONE] TheThaoCoBan raw links: {thethaocoban_raw_count}")
    for source_name, count in per_source_counts.items():
        log(f"[DONE] {source_name}: {count}")
    log(f"[DONE] M3U: {ALL_M3U}")
    log(f"[DONE] OTT M3U: {OTT_M3U}")
    if WRITE_HIGHLIGHT_M3U:
        log(f"[DONE] HIGHLIGHT M3U: {HIGHLIGHT_M3U}")
    if WRITE_RAW_REFERENCE_M3U:
        log(f"[DONE] TINHLAGI M3U: {TINHLAGI_M3U}")
        log(f"[DONE] THETHAOCOBAN M3U: {THETHAOCOBAN_M3U}")


if __name__ == "__main__":
    main()
