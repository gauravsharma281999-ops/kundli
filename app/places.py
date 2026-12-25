"""Offline place search (GeoNames data bundled with geonamescache)."""
import unicodedata
from functools import lru_cache

import geonamescache
from timezonefinder import TimezoneFinder

INDIA_STATES = {
    "01": "Andaman and Nicobar", "02": "Andhra Pradesh", "03": "Assam", "05": "Chandigarh",
    "07": "Delhi", "09": "Gujarat", "10": "Haryana", "11": "Himachal Pradesh", "12": "Jammu and Kashmir",
    "13": "Kerala", "14": "Lakshadweep", "16": "Maharashtra", "17": "Manipur", "18": "Meghalaya",
    "19": "Karnataka", "20": "Nagaland", "21": "Odisha", "22": "Puducherry", "23": "Punjab",
    "24": "Rajasthan", "25": "Tamil Nadu", "26": "Tripura", "28": "West Bengal", "29": "Sikkim",
    "30": "Arunachal Pradesh", "31": "Mizoram", "33": "Goa", "34": "Bihar", "35": "Madhya Pradesh",
    "36": "Uttar Pradesh", "37": "Chhattisgarh", "38": "Jharkhand", "39": "Uttarakhand",
    "40": "Telangana", "41": "Ladakh", "52": "Dadra, Nagar Haveli, Daman and Diu",
}


def _fold(text):
    return unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode().lower().strip()


@lru_cache(maxsize=1)
def _index():
    gc = geonamescache.GeonamesCache(min_city_population=500)
    countries = {code: c["name"] for code, c in gc.get_countries().items()}
    rows = []
    for c in gc.get_cities().values():
        region = INDIA_STATES.get(c.get("admin1code", ""), "") if c["countrycode"] == "IN" else (
            c.get("admin1code", "") if c["countrycode"] in ("US", "CA") else "")
        if region.isdigit():
            region = ""
        label = ", ".join(x for x in (c["name"], region, countries.get(c["countrycode"], c["countrycode"])) if x)
        names = {_fold(c["name"])} | {_fold(a) for a in c.get("alternatenames", [])}
        names.discard("")
        rows.append((_fold(c["name"]), names, _fold(label), c.get("population", 0),
                     {"label": label, "lat": c["latitude"], "lon": c["longitude"], "timezone": c["timezone"]}))
    rows.sort(key=lambda r: -r[3])
    return rows


@lru_cache(maxsize=1)
def _finder():
    return TimezoneFinder()


def timezone_at(lat, lon):
    return _finder().timezone_at(lat=lat, lng=lon)


def search(query, limit=10):
    """Match 'city' or 'city, region or country'; exact names first, then by population."""
    head, _, tail = query.partition(",")
    head, tail = _fold(head), _fold(tail)
    if len(head) < 2:
        return []
    buckets = ([], [], [])
    for name, names, label, _, item in _index():
        if tail and tail not in label:
            continue
        if head == name or head in names:
            buckets[0].append(item)
        elif name.startswith(head):
            buckets[1].append(item)
        elif len(head) > 3 and any(n.startswith(head) for n in names):
            buckets[2].append(item)
    return (buckets[0] + buckets[1] + buckets[2])[:limit]
