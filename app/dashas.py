"""Vimshottari and Yogini dasha periods."""
from datetime import timedelta

from .constants import VIMSHOTTARI, YOGINIS

NAK = 360 / 27
YEAR_DAYS = 365.25


def _add_years(dt, years):
    return dt + timedelta(days=years * YEAR_DAYS)


def _subperiods(start, maha_index, years, depth):
    """Divide a period among the nine lords, beginning with its own lord."""
    out, cursor = [], start
    for k in range(9):
        i = (maha_index + k) % 9
        lord, lord_years = VIMSHOTTARI[i]
        span = years * lord_years / 120
        end = _add_years(cursor, span)
        item = {"lord": lord, "start": cursor, "end": end}
        if depth > 1:
            item["sub"] = _subperiods(cursor, i, span, depth - 1)
        out.append(item)
        cursor = end
    return out


def _clip(periods, birth):
    """Drop periods that ended before birth and start the running one at birth."""
    out = []
    for p in periods:
        if p["end"] <= birth:
            continue
        q = dict(p, start=max(p["start"], birth))
        if "sub" in q:
            q["sub"] = _clip(q["sub"], birth)
        out.append(q)
    return out


def vimshottari(moon_lon, birth):
    nak = int(moon_lon // NAK)
    elapsed = (moon_lon % NAK) / NAK
    first = nak % 9
    lord, years = VIMSHOTTARI[first]
    cursor = _add_years(birth, -elapsed * years)
    periods = []
    # Ten mahadashas so that a full 120 years after birth are covered.
    for k in range(10):
        i = (first + k) % 9
        name, span = VIMSHOTTARI[i]
        end = _add_years(cursor, span)
        periods.append({"lord": name, "start": cursor, "end": end,
                        "sub": _subperiods(cursor, i, span, 2)})
        cursor = end
    return {"balance_lord": lord, "balance_years": (1 - elapsed) * years,
            "periods": _clip(periods, birth)}


def yogini(moon_lon, birth, span_years=108):
    nak = int(moon_lon // NAK) + 1
    elapsed = (moon_lon % NAK) / NAK
    first = (nak + 3) % 8 or 8
    idx = first - 1
    cursor = _add_years(birth, -elapsed * YOGINIS[idx][2])
    limit = _add_years(birth, span_years)
    out = []
    while cursor < limit:
        name, lord, years = YOGINIS[idx]
        end = _add_years(cursor, years)
        out.append({"yogini": name, "lord": lord, "start": cursor, "end": end})
        cursor, idx = end, (idx + 1) % 8
    return _clip(out, birth)
