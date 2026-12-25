"""Astronomical core: time conversion and Swiss Ephemeris positions.

The built-in Moshier ephemeris is used (no data files): planets are accurate to
well under 1 arc-second and the Moon to a few arc-seconds.
"""
import threading
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import swisseph as swe

from .i18n import tr

# swisseph keeps the sidereal mode in global state, so requests must not interleave.
LOCK = threading.RLock()

FLAGS = swe.FLG_MOSEPH | swe.FLG_SPEED
AYANAMSAS = {
    "lahiri": (swe.SIDM_LAHIRI, "Lahiri (Chitrapaksha)"),
    "raman": (swe.SIDM_RAMAN, "B.V. Raman"),
    "kp": (swe.SIDM_KRISHNAMURTI, "Krishnamurti (KP)"),
    "true_chitra": (swe.SIDM_TRUE_CITRA, "True Chitrapaksha"),
}
BODIES = {"Sun": swe.SUN, "Moon": swe.MOON, "Mars": swe.MARS, "Mercury": swe.MERCURY,
          "Jupiter": swe.JUPITER, "Venus": swe.VENUS, "Saturn": swe.SATURN}


def set_ayanamsa(name):
    swe.set_sid_mode(AYANAMSAS[name][0])


def jd_from_utc(dt):
    hour = dt.hour + dt.minute / 60 + (dt.second + dt.microsecond / 1e6) / 3600
    return swe.julday(dt.year, dt.month, dt.day, hour, swe.GREG_CAL)


def utc_from_jd(jd):
    y, m, d, h = swe.revjul(jd, swe.GREG_CAL)
    return datetime(y, m, d, tzinfo=timezone.utc) + timedelta(seconds=round(h * 3600))


def to_utc(local_naive, tz_name, lon, manual_offset=None):
    """Return (utc datetime, offset hours, label, warnings) for a local birth time."""
    warnings = []
    if manual_offset is not None:
        off = timedelta(hours=manual_offset)
        label = "manual offset"
    else:
        zone = ZoneInfo(tz_name)
        a = local_naive.replace(tzinfo=zone, fold=0)
        b = local_naive.replace(tzinfo=zone, fold=1)
        off, label = a.utcoffset(), a.tzname()
        if label == "LMT":
            # Before standard time each town kept its own mean solar time, so use the
            # birthplace longitude rather than the zone's reference city.
            off = timedelta(seconds=round(lon * 240))
            warnings.append(tr("This date precedes standard time here, so Local Mean Time of the "
                               "birthplace longitude was used."))
        elif a.utcoffset() != b.utcoffset():
            back = a.astimezone(timezone.utc).astimezone(zone).replace(tzinfo=None)
            if back != local_naive:
                warnings.append(tr("This clock time did not exist (clocks jumped forward). "
                                   "Please check the birth time."))
            else:
                warnings.append(tr("This clock time occurred twice (clocks were set back). The "
                                   "earlier one was used; set the UTC offset manually if it was the later."))
    utc = (local_naive - off).replace(tzinfo=timezone.utc)
    return utc, off.total_seconds() / 3600, label, warnings


def ayanamsa_value(jd):
    return swe.get_ayanamsa_ex_ut(jd, swe.FLG_MOSEPH)[1]


def body(jd, name, sidereal=True):
    """(longitude, latitude, speed deg/day) of one of the seven visible grahas."""
    flags = FLAGS | (swe.FLG_SIDEREAL if sidereal else 0)
    xx = swe.calc_ut(jd, BODIES[name], flags)[0]
    return xx[0] % 360, xx[1], xx[3]


def node(jd, true_node=False, sidereal=True):
    flags = FLAGS | (swe.FLG_SIDEREAL if sidereal else 0)
    xx = swe.calc_ut(jd, swe.TRUE_NODE if true_node else swe.MEAN_NODE, flags)[0]
    return xx[0] % 360, xx[3]


def positions(jd, true_node=False):
    out = {}
    for name in BODIES:
        lon, lat, speed = body(jd, name)
        out[name] = {"lon": lon, "lat": lat, "speed": speed, "retro": speed < 0}
    lon, speed = node(jd, true_node)
    out["Rahu"] = {"lon": lon, "lat": 0.0, "speed": speed, "retro": speed < 0}
    out["Ketu"] = {"lon": (lon + 180) % 360, "lat": 0.0, "speed": speed, "retro": speed < 0}
    return out


def ascendant_and_cusps(jd, lat, lon):
    """Sidereal ascendant, MC and Sripati bhava madhyas (the middle of each house)."""
    _, ascmc = swe.houses_ex(jd, lat, lon, b"W", swe.FLG_SIDEREAL)
    asc, mc = ascmc[0] % 360, ascmc[1] % 360
    # Porphyry cusps are exactly Sripati's bhava madhyas (angles trisected).
    cusps, _ = swe.houses_ex(jd, lat, lon, b"O", swe.FLG_SIDEREAL)
    return asc, mc, [c % 360 for c in cusps]


def ascendant(jd, lat, lon):
    return swe.houses_ex(jd, lat, lon, b"W", swe.FLG_SIDEREAL)[1][0] % 360


def _rise_set(jd, lat, lon, kind):
    res, times = swe.rise_trans(jd, swe.SUN, kind, (lon, lat, 0.0), 1013.25, 15.0, swe.FLG_MOSEPH)
    return times[0] if res == 0 else None


def sun_day(jd, lat, lon):
    """Sunrise at or before jd, the following sunset and next sunrise (None in polar day/night).

    Uses apparent sunrise: upper limb on the horizon, with refraction.
    """
    rise, probe = None, jd - 1.6
    for _ in range(5):
        t = _rise_set(probe, lat, lon, swe.CALC_RISE)
        if t is None or t > jd:
            break
        rise, probe = t, t + 0.01
    if rise is None:
        return None
    sunset = _rise_set(rise + 0.01, lat, lon, swe.CALC_SET)
    next_rise = _rise_set(rise + 0.01, lat, lon, swe.CALC_RISE)
    if sunset is None or next_rise is None or next_rise - rise > 1.5:
        return None
    return {"rise": rise, "set": sunset, "next_rise": next_rise}
