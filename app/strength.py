"""Planetary dignity and Shadbala.

Shadbala follows B.V. Raman's "Graha and Bhava Balas" / BPHS. Two points where
schools differ: the year and month lords are taken from the weekday of the Sun's
sidereal ingress into Aries and into the current sign, and Saptavargaja uses the
five-fold relationship read from the Rashi chart.
"""
import swisseph as swe

from . import astro
from .constants import (COMBUST_ORB, COMBUST_ORB_RETRO, EXALTATION, MOOLATRIKONA,
                        NATURAL, OWN_SIGNS, SEVEN, SIGN_LORDS, WEEKDAY_LORDS)
from .vargas import varga_sign


def arc(a, b):
    """Shortest separation between two longitudes, 0..180."""
    d = abs(a - b) % 360
    return 360 - d if d > 180 else d


def relationship(planet, other, signs):
    """Five-fold (compound) relationship of `planet` towards `other`."""
    friends, enemies = NATURAL[planet]
    natural = 1 if other in friends else -1 if other in enemies else 0
    house = (signs[other] - signs[planet]) % 12 + 1
    temporal = 1 if house in (2, 3, 4, 10, 11, 12) else -1
    return ["Great enemy", "Enemy", "Neutral", "Friend", "Great friend"][natural + temporal + 2]


def dignity(planet, lon, signs):
    if planet not in SEVEN:
        return ""
    sign, deg = int(lon // 30), lon % 30
    if sign == int(EXALTATION[planet] // 30):
        # Moon and Mercury share their exaltation sign with their moolatrikona.
        limit = {"Moon": 3, "Mercury": 15}.get(planet, 30)
        if deg < limit:
            return "Exalted"
    if sign == int((EXALTATION[planet] + 180) % 360 // 30):
        return "Debilitated"
    ms, lo, hi = MOOLATRIKONA[planet]
    if sign == ms and lo <= deg < hi:
        return "Moolatrikona"
    if sign in OWN_SIGNS[planet]:
        return "Own sign"
    return relationship(planet, SIGN_LORDS[sign], signs)


def combust(planet, data):
    if planet not in COMBUST_ORB:
        return False
    orb = COMBUST_ORB[planet]
    if data[planet]["retro"]:
        orb = COMBUST_ORB_RETRO.get(planet, orb)
    return arc(data[planet]["lon"], data["Sun"]["lon"]) <= orb


# ---------------------------------------------------------------- Shadbala
NAISARGIKA = {"Sun": 60.0, "Moon": 51.43, "Venus": 42.85, "Jupiter": 34.28,
              "Mercury": 25.70, "Mars": 17.14, "Saturn": 8.57}
REQUIRED = {"Sun": 390, "Moon": 360, "Mars": 300, "Mercury": 420,
            "Jupiter": 390, "Venus": 330, "Saturn": 300}
_POINTS = {"Great friend": 22.5, "Friend": 15, "Neutral": 7.5, "Enemy": 3.75, "Great enemy": 1.875}
_DISC = {"Mars": 9.4, "Mercury": 6.6, "Jupiter": 190.4, "Venus": 16.6, "Saturn": 158.0}


def kranti(tropical_lon):
    """Raman's declination table: from longitude only, maximum 24 degrees (signed, north +)."""
    x = tropical_lon % 360
    north = 1 if x < 180 else -1
    bhuja = x % 180
    bhuja = 180 - bhuja if bhuja > 90 else bhuja
    table = [0, 362, 703, 1002, 1238, 1388, 1440]  # arc-minutes every 15 degrees
    i = min(int(bhuja // 15), 5)
    return north * (table[i] + (table[i + 1] - table[i]) * (bhuja - 15 * i) / 15) / 60


def drishti(angle, planet):
    """Aspect value (0-60) cast over `angle` degrees ahead of the aspecting planet."""
    a = angle % 360
    if 30 <= a < 60:
        v = (a - 30) / 2
    elif 60 <= a < 90:
        v = a - 60 + 15
    elif 90 <= a < 120:
        v = (120 - a) / 2 + 30
    elif 120 <= a < 150:
        v = 150 - a
    elif 150 <= a < 180:
        v = (a - 150) * 2
    elif 180 <= a < 300:
        v = (300 - a) / 2
    else:
        v = 0
    if planet == "Mars" and (90 <= a < 120 or 210 <= a < 240):
        v += 15
    elif planet == "Jupiter" and (120 <= a < 150 or 240 <= a < 270):
        v += 30
    elif planet == "Saturn" and (60 <= a < 90 or 270 <= a < 300):
        v += 45
    return min(v, 60)


def _weekday_of(jd, lon):
    """Weekday index (0 = Sunday) in local mean time."""
    return int((jd + lon / 360 + 1.5) // 1) % 7


def _last_ingress(jd, target):
    """Time the Sun last reached sidereal longitude `target`."""
    t = jd - ((astro.body(jd, "Sun")[0] - target) % 360) / 0.9856
    for _ in range(8):
        lon, _, speed = astro.body(t, "Sun")
        t -= ((lon - target + 180) % 360 - 180) / speed
    return t


def _mean_longitudes(jd):
    """Tropical mean longitudes of date (Meeus)."""
    t = (jd + swe.deltat(jd) - 2451545.0) / 36525
    sun = (280.466457 + 36000.7698278 * t) % 360
    return {"Sun": sun,
            "Mercury": (252.250906 + 149474.0722491 * t) % 360,
            "Venus": (181.979801 + 58519.2130302 * t) % 360,
            "Mars": (355.433 + 19141.6964471 * t) % 360,
            "Jupiter": (34.351519 + 3036.3027748 * t) % 360,
            "Saturn": (50.077444 + 1223.5110686 * t) % 360}


def shadbala(jd, lon_geo, data, asc, mc, sun_times):
    """Returns {planet: components in virupas} or None where there is no sunrise."""
    if sun_times is None:
        return None
    signs = {p: int(data[p]["lon"] // 30) for p in SEVEN}
    asc_sign = int(asc // 30)
    rise, sset, nrise = sun_times["rise"], sun_times["set"], sun_times["next_rise"]

    elong = (data["Moon"]["lon"] - data["Sun"]["lon"]) % 360
    waxing = elong < 180
    paksha_base = (elong if elong <= 180 else 360 - elong) / 3
    malefics = {"Sun", "Mars", "Saturn"}
    if not waxing:
        malefics.add("Moon")
    if any(signs["Mercury"] == signs[m] for m in ("Sun", "Mars", "Saturn")):
        malefics.add("Mercury")

    # Apparent solar time in hours, for Natonnata bala.
    lat_time = ((jd + lon_geo / 360 + swe.time_equ(jd) + 0.5) % 1) * 24
    diurnal = (1 - abs(lat_time - 12) / 12) * 60

    if jd < sset:
        third = int((jd - rise) / ((sset - rise) / 3))
        tribhaga = ["Mercury", "Sun", "Saturn"][min(third, 2)]
    else:
        third = int((jd - sset) / ((nrise - sset) / 3))
        tribhaga = ["Moon", "Venus", "Mars"][min(third, 2)]

    vara = _weekday_of(rise, lon_geo)
    sun_sid = data["Sun"]["lon"]
    abda_lord = WEEKDAY_LORDS[_weekday_of(_last_ingress(jd, 0), lon_geo)]
    masa_lord = WEEKDAY_LORDS[_weekday_of(_last_ingress(jd, int(sun_sid // 30) * 30), lon_geo)]
    vara_lord = WEEKDAY_LORDS[vara]
    chaldean = ["Saturn", "Jupiter", "Mars", "Sun", "Venus", "Mercury", "Moon"]
    hora_no = int((jd - rise) * 24)
    hora_lord = chaldean[(chaldean.index(vara_lord) + hora_no) % 7]

    means = _mean_longitudes(jd)
    out = {}
    for p in SEVEN:
        lon = data[p]["lon"]
        sign = signs[p]
        r = {}
        r["uccha"] = arc(lon, (EXALTATION[p] + 180) % 360) / 3

        sv = 0
        for n in (1, 2, 3, 7, 9, 12, 30):
            vs = varga_sign(lon, n)
            ms, lo, hi = MOOLATRIKONA[p]
            if n == 1 and vs == ms and lo <= lon % 30 < hi:
                sv += 45
            elif vs in OWN_SIGNS[p]:
                sv += 30
            else:
                sv += _POINTS[relationship(p, SIGN_LORDS[vs], signs)]
        r["saptavargaja"] = sv

        female = p in ("Moon", "Venus")
        r["ojayugma"] = sum(15 for vs in (sign, varga_sign(lon, 9)) if (vs % 2 == 1) == female)
        house = (sign - asc_sign) % 12 + 1
        r["kendradi"] = 60 if house in (1, 4, 7, 10) else 30 if house in (2, 5, 8, 11) else 15
        dec = int((lon % 30) // 10)
        wanted = 2 if female else 1 if p in ("Mercury", "Saturn") else 0
        r["drekkana"] = 15 if dec == wanted else 0
        r["sthana"] = sum(r[k] for k in ("uccha", "saptavargaja", "ojayugma", "kendradi", "drekkana"))

        weak = {"Sun": mc + 180, "Mars": mc + 180, "Jupiter": asc + 180, "Mercury": asc + 180,
                "Moon": mc, "Venus": mc, "Saturn": asc}[p]
        r["dig"] = arc(lon, weak % 360) / 3

        if p == "Mercury":
            r["natonnata"] = 60.0
        elif p in ("Sun", "Jupiter", "Venus"):
            r["natonnata"] = diurnal
        else:
            r["natonnata"] = 60 - diurnal
        paksha = 60 - paksha_base if p in malefics else paksha_base
        if p == "Moon":
            paksha *= 2
        r["paksha"] = paksha
        r["tribhaga"] = 60 if p in (tribhaga, "Jupiter") else 0
        r["abda"] = 15 if p == abda_lord else 0
        r["masa"] = 30 if p == masa_lord else 0
        r["vara"] = 45 if p == vara_lord else 0
        r["hora"] = 60 if p == hora_lord else 0
        decl = kranti(astro.body(jd, p, sidereal=False)[0])
        if p == "Mercury":
            north = abs(decl)
        elif p in ("Moon", "Saturn"):
            north = -decl
        else:
            north = decl
        ayana = (24 + north) * 1.25
        r["ayana"] = ayana * 2 if p == "Sun" else ayana
        r["yuddha"] = 0.0

        if p == "Sun":
            r["cheshta"] = ayana
        elif p == "Moon":
            r["cheshta"] = paksha_base
        else:
            true = astro.body(jd, p, sidereal=False)[0]
            if p in ("Mercury", "Venus"):
                mean, apogee = means["Sun"], means[p]
            else:
                mean, apogee = means[p], means["Sun"]
            midpoint = mean + ((true - mean + 180) % 360 - 180) / 2
            r["cheshta"] = arc(apogee, midpoint) / 3

        r["naisargika"] = NAISARGIKA[p]

        drik = 0
        for q in SEVEN:
            if q == p:
                continue
            v = drishti(lon - data[q]["lon"], q)
            drik += -v if q in malefics else v
        r["drik"] = drik / 4
        out[p] = r

    kala_keys = ("natonnata", "paksha", "tribhaga", "abda", "masa", "vara", "hora", "ayana")
    _planetary_war(out, data, kala_keys)
    for p, r in out.items():
        r["kala"] = sum(r[k] for k in kala_keys) + r["yuddha"]
        r["total"] = sum(r[k] for k in ("sthana", "dig", "kala", "cheshta", "naisargika", "drik"))
        r["rupas"] = r["total"] / 60
        r["required"] = REQUIRED[p] / 60
        r["ratio"] = r["total"] / REQUIRED[p]
    return out


def _planetary_war(out, data, kala_keys):
    stars = list(_DISC)
    for i, a in enumerate(stars):
        for b in stars[i + 1:]:
            if arc(data[a]["lon"], data[b]["lon"]) >= 1:
                continue
            total = {p: out[p]["sthana"] + out[p]["dig"] + sum(
                out[p][k] for k in kala_keys if k != "ayana") for p in (a, b)}
            # The planet with the greater northern latitude wins.
            win, lose = (a, b) if data[a]["lat"] > data[b]["lat"] else (b, a)
            diff = abs(total[a] - total[b]) / abs(_DISC[a] - _DISC[b])
            out[win]["yuddha"] += diff
            out[lose]["yuddha"] -= diff
