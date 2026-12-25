"""Assemble a complete kundli from birth details."""
from datetime import datetime, timedelta, timezone

from . import ashtakavarga, astro, dashas, detail, interpret, panchang, strength, yogas
from .constants import (NAKSHATRAS, SEVEN, SIGN_LORDS, SIGNS, SIGNS_SA, GRAHAS, VIMSHOTTARI)
from .i18n import HINDI_SYLLABLES, is_hindi, tr
from .vargas import VARGAS, varga_sign

NAK = 360 / 27


def dms(deg):
    total = int(deg * 3600 + 1e-6)
    return f"{total // 3600:02d}°{total % 3600 // 60:02d}'{total % 60:02d}\""


def point(lon):
    nak = int(lon // NAK) % 27
    return {
        "lon": lon, "sign": int(lon // 30), "sign_name": SIGNS[int(lon // 30)],
        "degree": dms(lon % 30), "nakshatra": NAKSHATRAS[nak],
        "pada": int((lon % NAK) / (NAK / 4)) + 1, "nakshatra_lord": VIMSHOTTARI[nak % 9][0],
    }


def _arudha(asc_sign, signs, house):
    start = (asc_sign + house - 1) % 12
    lord_sign = signs[SIGN_LORDS[start]]
    result = (lord_sign + (lord_sign - start)) % 12
    if (result - start) % 12 in (0, 6):
        result = (result + 9) % 12
    return result


def _special_points(jd, lat, lon, data, sun_times):
    out = []
    sun = data["Sun"]["lon"]
    dhuma = (sun + 133 + 20 / 60) % 360
    vyatipata = (360 - dhuma) % 360
    parivesha = (vyatipata + 180) % 360
    chapa = (360 - parivesha) % 360
    if sun_times:
        rise, sset, nrise = sun_times["rise"], sun_times["set"], sun_times["next_rise"]
        minutes = (jd - rise) * 1440
        sun_rise = astro.body(rise, "Sun")[0]
        for name, rate in (("Bhava Lagna", 0.25), ("Hora Lagna", 0.5), ("Ghati Lagna", 1.25)):
            out.append((name, (sun_rise + minutes * rate) % 360))
        # Gulika: ascendant at the start of Saturn's eighth of the day or night.
        weekday = int((rise + lon / 360 + 1.5) // 1) % 7
        if jd < sset:
            start, length, first = rise, (sset - rise) / 8, weekday
        else:
            start, length, first = sset, (nrise - sset) / 8, (weekday + 4) % 7
        out.append(("Gulika", astro.ascendant(start + ((6 - first) % 7) * length, lat, lon)))
    out += [("Dhuma", dhuma), ("Vyatipata", vyatipata), ("Parivesha", parivesha),
            ("Indrachapa", chapa), ("Upaketu", (chapa + 16 + 40 / 60) % 360)]
    return [dict(point(v), name=n) for n, v in out]


def _stability(jd, lat, lon):
    """Minutes the birth time can move earlier/later before each ascendant changes."""
    out = []
    for n, label in ((1, "Rashi ascendant (D1)"), (9, "Navamsha ascendant (D9)"),
                     (10, "Dashamsha ascendant (D10)"), (60, "Shashtiamsha ascendant (D60)")):
        now = varga_sign(astro.ascendant(jd, lat, lon), n)
        limits = []
        for direction in (-1, 1):
            step, found = 10 / 86400, None
            k = 1
            while k * step < 0.25:
                if varga_sign(astro.ascendant(jd + direction * k * step, lat, lon), n) != now:
                    found = k * step * 1440
                    break
                k += 1
            limits.append(found)
        out.append({"label": label, "sign": SIGNS[now], "earlier_min": limits[0], "later_min": limits[1]})
    return out


def _iso(value, offset):
    """Convert datetimes and Julian days inside a structure to local ISO strings."""
    if isinstance(value, datetime):
        return value.astimezone(offset).strftime("%Y-%m-%dT%H:%M")
    if isinstance(value, dict):
        return {k: _iso(v, offset) for k, v in value.items()}
    if isinstance(value, list):
        return [_iso(v, offset) for v in value]
    return value


def _avakhada(moon_lon):
    result = panchang.avakhada(moon_lon)
    if is_hindi():
        nak = int(moon_lon // NAK)
        result["name_syllable"] = HINDI_SYLLABLES[nak][int((moon_lon % NAK) / (NAK / 4))]
    return result


def build(*, date, time, lat, lon, tz_name, place="", name="", gender="",
          ayanamsa="lahiri", true_node=False, utc_offset=None, now=None):
    local = datetime.fromisoformat(f"{date}T{time}")
    now = now or datetime.now(timezone.utc)
    with astro.LOCK:
        astro.set_ayanamsa(ayanamsa)
        utc, offset_hours, tz_label, warnings = astro.to_utc(local, tz_name, lon, utc_offset)
        jd = astro.jd_from_utc(utc)
        offset = timezone(timedelta(hours=offset_hours))
        as_time = lambda j: astro.utc_from_jd(j).astimezone(offset)

        data = astro.positions(jd, true_node)
        asc, mc, madhya = astro.ascendant_and_cusps(jd, lat, lon)
        asc_sign = int(asc // 30)
        signs = {p: int(data[p]["lon"] // 30) for p in GRAHAS}
        sun_times = astro.sun_day(jd, lat, lon)
        if sun_times is None:
            warnings.append(tr("The Sun does not rise and set normally at this latitude and date, so "
                               "Shadbala and sunrise-based points are omitted."))
        if abs(lat) > 66:
            warnings.append(tr("Near the poles the ascendant and houses behave abnormally."))

        def house_of(longitude):
            """Sripati bhava (chalit) house of a longitude."""
            starts = [(madhya[i - 1] + ((madhya[i] - madhya[i - 1]) % 360) / 2) % 360 for i in range(12)]
            for i in range(12):
                if (longitude - starts[i]) % 360 < (starts[(i + 1) % 12] - starts[i]) % 360:
                    return i + 1
            return 1

        planets = []
        for p in GRAHAS:
            d = data[p]
            row = point(d["lon"])
            row.update(name=p, retro=d["retro"] and p not in ("Rahu", "Ketu"),
                       speed=d["speed"], house=(signs[p] - asc_sign) % 12 + 1,
                       bhava=house_of(d["lon"]), combust=strength.combust(p, data),
                       dignity=strength.dignity(p, d["lon"], signs),
                       navamsha=SIGNS[varga_sign(d["lon"], 9)])
            planets.append(row)

        charts = []
        for n, title, about in VARGAS:
            charts.append({"id": f"D{n}", "name": title, "about": about,
                           "asc": varga_sign(asc, n),
                           "planets": {p: varga_sign(data[p]["lon"], n) for p in GRAHAS}})
        houses = [{"house": i + 1, "sign": SIGNS[(asc_sign + i) % 12],
                   "sign_sa": SIGNS_SA[(asc_sign + i) % 12],
                   "lord": SIGN_LORDS[(asc_sign + i) % 12],
                   "occupants": [p for p in GRAHAS if (signs[p] - asc_sign) % 12 == i],
                   "madhya": SIGNS[int(madhya[i] // 30)] + " " + dms(madhya[i] % 30)}
                  for i in range(12)]

        pan = panchang.compute(jd, lon, sun_times)
        for key in ("tithi_ends", "nakshatra_ends", "yoga_ends", "karana_ends"):
            pan[key] = as_time(pan[key])
        pan["sunrise"] = as_time(sun_times["rise"]) if sun_times else None
        pan["sunset"] = as_time(sun_times["set"]) if sun_times else None

        birth = utc.astimezone(offset)
        moon_lon = data["Moon"]["lon"]
        vim = dashas.vimshottari(moon_lon, birth)
        yog = dashas.yogini(moon_lon, birth)
        ashtak = ashtakavarga.compute(dict(signs, Lagna=asc_sign))
        bala = strength.shadbala(jd, lon, data, asc, mc, sun_times)

        sat = yogas.saturn_transits(signs["Moon"], jd)
        for s in sat:
            s["start"], s["end"] = as_time(s["start"]), as_time(s["end"])

        jd_now = astro.jd_from_utc(now)
        current = astro.positions(jd_now, true_node)
        transit = {
            "date": now.astimezone(offset),
            "asc": asc_sign,
            "planets": {p: int(current[p]["lon"] // 30) for p in GRAHAS},
            "rows": [dict(point(current[p]["lon"]), name=p,
                          retro=current[p]["retro"] and p not in ("Rahu", "Ketu"),
                          from_lagna=(int(current[p]["lon"] // 30) - asc_sign) % 12 + 1,
                          from_moon=(int(current[p]["lon"] // 30) - signs["Moon"]) % 12 + 1,
                          bindus=ashtak["bhinna"][p][int(current[p]["lon"] // 30)] if p in SEVEN else None)
                     for p in GRAHAS],
        }

        karaka_names = ["Atmakaraka", "Amatyakaraka", "Bhratrikaraka", "Matrikaraka",
                        "Putrakaraka", "Gnatikaraka", "Darakaraka"]
        ranked = sorted(SEVEN, key=lambda p: data[p]["lon"] % 30, reverse=True)
        jaimini = {
            "karakas": [{"karaka": k, "planet": p} for k, p in zip(karaka_names, ranked)],
            "arudhas": [{"house": h, "label": "Arudha Lagna (AL)" if h == 1 else
                         "Upapada (UL)" if h == 12 else f"A{h}",
                         "sign": SIGNS[_arudha(asc_sign, signs, h)]} for h in range(1, 13)],
        }

        result = {
            "input": {"name": name, "gender": gender, "date": date, "time": time, "place": place,
                      "lat": lat, "lon": lon, "timezone": tz_name},
            "meta": {
                "utc": utc.strftime("%Y-%m-%d %H:%M:%S UTC"),
                "utc_offset": offset_hours, "tz_label": tz_label,
                "ayanamsa": astro.AYANAMSAS[ayanamsa][1],
                "ayanamsa_value": dms(astro.ayanamsa_value(jd)),
                "node": "True node" if true_node else "Mean node",
                "julian_day": round(jd, 6),
            },
            "warnings": warnings,
            "ascendant": point(asc),
            "planets": planets,
            "houses": houses,
            "charts": charts,
            "chalit": {p["name"]: p["bhava"] for p in planets},
            "panchang": pan,
            "avakhada": _avakhada(moon_lon),
            "vimshottari": vim,
            "yogini": yog,
            "ashtakavarga": ashtak,
            "shadbala": bala,
            "yogas": yogas.yogas(data, asc_sign),
            "doshas": yogas.doshas(data, asc_sign),
            "saturn": sat,
            "transit": transit,
            "jaimini": jaimini,
            "special_points": _special_points(jd, lat, lon, data, sun_times),
            "stability": _stability(jd, lat, lon),
        }
        result["reading"] = interpret.reading(result, birth, now)
        result["areas"] = detail.life_areas(result, now)
    return _iso(result, offset)
