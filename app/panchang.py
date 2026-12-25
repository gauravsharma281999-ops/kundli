"""Panchang (tithi, vara, nakshatra, yoga, karana) and avakhada details at birth."""
from . import astro
from .constants import (ELEMENTS, GANA, GANA_NAMES, MOVABLE_KARANAS, NADI_PATTERN,
                        NAKSHATRAS, NAME_SYLLABLES, NITYA_YOGAS, TITHIS, VARNA,
                        VIMSHOTTARI, WEEKDAY_LORDS, WEEKDAYS, YONI)

NAK = 360 / 27


def _sun_moon(jd):
    return astro.body(jd, "Sun")[0], astro.body(jd, "Moon")[0]


def _end_of(jd, angle, step):
    """Time when angle(jd), increasing, next reaches a multiple of `step`."""
    start = angle(jd)
    target = (int(start // step) + 1) * step
    remaining = lambda t: (target - angle(t) + 180) % 360 - 180
    lo, hi = jd, jd
    while remaining(hi) > 0:
        lo, hi = hi, hi + 0.25
    for _ in range(32):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if remaining(mid) > 0 else (lo, mid)
    return hi


def karana_name(index):
    """index 0..59: half-tithi number from the new moon."""
    if index == 0:
        return "Kimstughna"
    if index >= 57:
        return ["Shakuni", "Chatushpada", "Naga"][index - 57]
    return MOVABLE_KARANAS[(index - 1) % 7]


def compute(jd, lon_geo, sun_times):
    sun, moon = _sun_moon(jd)
    elong = lambda t: (lambda s, m: (m - s) % 360)(*_sun_moon(t))
    total = lambda t: sum(_sun_moon(t)) % 360
    moon_at = lambda t: astro.body(t, "Moon")[0]

    e = (moon - sun) % 360
    t = int(e // 12)
    paksha = "Shukla" if t < 15 else "Krishna"
    name = "Purnima" if t == 14 else "Amavasya" if t == 29 else TITHIS[t % 15]
    nak = int(moon // NAK)
    ref = sun_times["rise"] if sun_times else jd
    day = int((ref + lon_geo / 360 + 1.5) // 1) % 7
    return {
        "vara": WEEKDAYS[day], "vara_lord": WEEKDAY_LORDS[day],
        "tithi": f"{paksha} {name}", "tithi_number": t + 1,
        "tithi_ends": _end_of(jd, elong, 12),
        "nakshatra": NAKSHATRAS[nak], "nakshatra_pada": int((moon % NAK) / (NAK / 4)) + 1,
        "nakshatra_lord": VIMSHOTTARI[nak % 9][0],
        "nakshatra_ends": _end_of(jd, moon_at, NAK),
        "yoga": NITYA_YOGAS[int(((sun + moon) % 360) // NAK)],
        "yoga_ends": _end_of(jd, total, NAK),
        "karana": karana_name(int(e // 6)),
        "karana_ends": _end_of(jd, elong, 6),
    }


def avakhada(moon_lon):
    sign = int(moon_lon // 30)
    deg = moon_lon % 30
    nak = int(moon_lon // NAK)
    pada = int((moon_lon % NAK) / (NAK / 4)) + 1
    if sign in (0, 1) or (sign == 8 and deg >= 15) or (sign == 9 and deg < 15):
        vashya = "Chatushpada (quadruped)"
    elif sign in (2, 5, 6, 10) or (sign == 8 and deg < 15):
        vashya = "Manava (human)"
    elif sign in (3, 11) or (sign == 9 and deg >= 15):
        vashya = "Jalachara (aquatic)"
    elif sign == 4:
        vashya = "Vanachara (wild)"
    else:
        vashya = "Keeta (insect)"
    syllables = NAME_SYLLABLES[nak].split()
    return {
        "varna": {"Fire": "Kshatriya", "Earth": "Vaishya", "Air": "Shudra",
                  "Water": "Brahmin"}[ELEMENTS[sign % 4]],
        "vashya": vashya,
        "yoni": YONI[nak],
        "gana": GANA_NAMES[GANA[nak]],
        "nadi": NADI_PATTERN[nak % 6],
        "tatva": ELEMENTS[sign % 4],
        "name_syllable": syllables[pada - 1],
        "gandmool": nak in (0, 8, 9, 17, 18, 26),
    }
