import random
from datetime import datetime, timedelta, timezone

import pytest
import swisseph as swe
from fastapi.testclient import TestClient

from app import ashtakavarga, astro, dashas, i18n, kundli, milan, places, strength
from app.constants import SEVEN
from app.main import app
from app.vargas import VARGAS, varga_sign

DELHI = dict(lat=28.6519, lon=77.2315, tz_name="Asia/Kolkata")

# Apparent tropical longitudes from NASA JPL Horizons, 2000-01-01 12:00 UT.
JPL_J2000 = {"Sun": 280.3689, "Moon": 223.3238, "Mercury": 271.8892, "Venus": 241.5656,
             "Mars": 327.9634, "Jupiter": 25.2529, "Saturn": 40.3956}


@pytest.mark.parametrize("name,expected", JPL_J2000.items())
def test_positions_match_jpl(name, expected):
    jd = swe.julday(2000, 1, 1, 12)
    assert astro.body(jd, name, sidereal=False)[0] == pytest.approx(expected, abs=0.002)


def test_lahiri_reference_value():
    astro.set_ayanamsa("lahiri")
    # Official Lahiri value on 1956-03-21: 23°15'00.66"
    assert astro.ayanamsa_value(swe.julday(1956, 3, 21, 0)) == pytest.approx(23.250183, abs=0.001)


@pytest.mark.parametrize("n,lon,sign", [
    (1, 45, 1), (2, 5, 4), (2, 20, 3), (2, 35, 3), (3, 25, 8), (4, 25, 9), (7, 31, 7),
    (9, 0, 0), (9, 30, 9), (9, 60, 6), (9, 90, 3), (9, 359.99, 11), (10, 33, 10),
    (12, 29, 11), (30, 3, 0), (30, 7, 10), (30, 15, 8), (30, 33, 1), (60, 10.2, 8)])
def test_varga_rules(n, lon, sign):
    assert varga_sign(lon, n) == sign


def test_every_varga_stays_in_range():
    for n, _, _ in VARGAS:
        for i in range(3600):
            assert 0 <= varga_sign(i / 10, n) < 12


def test_ashtakavarga_totals():
    result = ashtakavarga.compute({**{p: i for i, p in enumerate(SEVEN)}, "Lagna": 9})
    assert [sum(result["bhinna"][p]) for p in SEVEN] == [48, 49, 39, 54, 56, 52, 39]
    assert sum(result["sarva"]) == 337


def test_vimshottari_continuity_and_balance():
    birth = datetime(2000, 1, 1, tzinfo=timezone.utc)
    result = dashas.vimshottari(360 / 27 * 3.5, birth)     # halfway through Rohini
    assert result["balance_lord"] == "Moon" and result["balance_years"] == pytest.approx(5)
    periods = result["periods"]
    assert periods[0]["start"] == birth
    for a, b in zip(periods, periods[1:]):
        assert a["end"] == b["start"]
    for p in periods:
        assert p["sub"][0]["start"] == p["start"]
        assert abs(p["sub"][-1]["end"] - p["end"]) < timedelta(seconds=1)
    # Moon-Moon, -Mars, -Rahu, -Jupiter, -Saturn had already passed at birth.
    assert periods[0]["sub"][0]["lord"] == "Saturn"


@pytest.mark.parametrize("when,tz,offset", [
    ("1990-08-15T10:30", "Asia/Kolkata", 5.5),
    ("1943-06-01T12:00", "Asia/Kolkata", 6.5),      # wartime daylight saving
    ("2020-07-01T12:00", "America/New_York", -4.0),
    ("2020-01-01T12:00", "America/New_York", -5.0)])
def test_historical_offsets(when, tz, offset):
    assert astro.to_utc(datetime.fromisoformat(when), tz, 0)[1] == offset


def test_local_mean_time_uses_birth_longitude():
    _, offset, label, warnings = astro.to_utc(datetime(1850, 1, 1, 12), "Asia/Kolkata", 77.25)
    assert label == "LMT" and offset == pytest.approx(5.15) and warnings


def test_shadbala_parts_are_in_range():
    result = kundli.build(date="1990-08-15", time="10:30", **DELHI)
    for planet, row in result["shadbala"].items():
        assert 0 <= row["uccha"] <= 60 and 0 <= row["dig"] <= 60
        assert 0 <= row["ayana"] <= 120 and 0 <= row["cheshta"] <= 60
        assert row["total"] == pytest.approx(sum(row[k] for k in (
            "sthana", "dig", "kala", "cheshta", "naisargika", "drik")))


def test_full_chart_is_consistent():
    r = kundli.build(date="1990-08-15", time="10:30", **DELHI)
    assert r["meta"]["utc"] == "1990-08-15 05:00:00 UTC"
    assert r["panchang"]["vara"] == "Wednesday"
    assert len(r["charts"]) == 16 and len(r["planets"]) == 9
    rahu, ketu = (r["planets"][i]["lon"] for i in (7, 8))
    assert (ketu - rahu) % 360 == pytest.approx(180)
    assert r["reading"]["history"][0]["state"] == "past"


def test_vara_changes_at_sunrise_not_midnight():
    r = kundli.build(date="1990-08-15", time="03:00", **DELHI)
    assert r["panchang"]["vara"] == "Tuesday"


def test_polar_day_does_not_crash():
    r = kundli.build(date="2020-06-21", time="12:00", lat=78.2, lon=15.6, tz_name="Arctic/Longyearbyen")
    assert r["shadbala"] is None and r["warnings"]


def test_place_search_and_api():
    assert places.search("Bombay")[0]["label"].startswith("Mumbai")
    client = TestClient(app)
    body = dict(date="1990-08-15", time="10:30", lat=19.07, lon=72.88)
    ok = client.post("/api/kundli", json=body)
    assert ok.status_code == 200 and ok.json()["input"]["timezone"] == "Asia/Kolkata"
    assert client.post("/api/kundli", json={**body, "date": "1990-02-30"}).status_code == 400
    assert client.post("/api/kundli", json={**body, "lat": 120}).status_code == 422


def moon_at(nakshatra, pada):
    """Longitude in the middle of a pada (nakshatra counted from 1)."""
    return ((nakshatra - 1) * 4 + pada - 0.5) * 360 / 108


def points(bride, groom):
    return {k["name"]: k["points"] for k in milan.score(bride, groom)["kootas"]}


def test_milan_identical_moons():
    r = milan.score(moon_at(4, 2), moon_at(4, 2))
    assert [k["points"] for k in r["kootas"]] == [1, 2, 3, 4, 5, 6, 7, 0] and r["total"] == 28


def test_milan_maximums_and_range():
    for b in range(0, 108, 3):
        for g in range(108):
            r = milan.score((b + 0.5) * 360 / 108, (g + 0.5) * 360 / 108)
            assert all(0 <= k["points"] <= k["max"] for k in r["kootas"])
            assert sum(k["max"] for k in r["kootas"]) == 36


def test_milan_is_directional_for_gana():
    deva, rakshasa = moon_at(1, 1), moon_at(3, 1)      # Ashwini, Krittika
    assert points(rakshasa, deva)["Gana"] == 1 and points(deva, rakshasa)["Gana"] == 0


def test_milan_bhakoot_and_nadi():
    assert points(15, 45)["Bhakoot"] == 0      # 2/12
    assert points(15, 195)["Bhakoot"] == 7     # 1/7
    assert points(moon_at(1, 1), moon_at(6, 1))["Nadi"] == 0   # Ashwini and Ardra are both Adi
    nadi = milan.score(moon_at(4, 1), moon_at(4, 3))["kootas"][-1]
    assert nadi["points"] == 0 and nadi["cancellations"]


def test_yoni_table_is_symmetric():
    for i, row in enumerate(milan.YONI_POINTS):
        assert row[i] == 4 and row == [r[i] for r in milan.YONI_POINTS]


def test_match_api():
    client = TestClient(app)
    person = dict(date="1990-08-15", time="10:30", lat=19.07, lon=72.88)
    res = client.post("/api/match", json={"bride": person, "groom": {**person, "date": "1988-02-03"}})
    assert res.status_code == 200
    body = res.json()
    assert body["total"] == sum(k["points"] for k in body["kootas"]) and len(body["bride"]["charts"]) == 2


def test_every_server_sentence_has_hindi():
    client = TestClient(app)
    rng = random.Random(3)
    i18n.MISSING.clear()
    people = []
    for _ in range(60):
        people.append(dict(date=f"{rng.randint(1900, 2025)}-{rng.randint(1, 12):02d}-{rng.randint(1, 28):02d}",
                           time=f"{rng.randint(0, 23):02d}:{rng.randint(0, 59):02d}",
                           lat=rng.uniform(8, 34), lon=rng.uniform(70, 90), lang="hi"))
    for person in people:
        assert client.post("/api/kundli", json=person).status_code == 200
    for bride, groom in zip(people[::2], people[1::2]):
        assert client.post("/api/match", json={"bride": bride, "groom": groom, "lang": "hi"}).status_code == 200
    assert not i18n.MISSING


def test_language_changes_words_not_numbers():
    client = TestClient(app)
    body = dict(date="1990-08-15", time="10:30", lat=19.07, lon=72.88)
    en = client.post("/api/kundli", json=body).json()
    hi = client.post("/api/kundli", json={**body, "lang": "hi"}).json()
    assert [p["lon"] for p in en["planets"]] == [p["lon"] for p in hi["planets"]]
    assert en["vimshottari"] == hi["vimshottari"] and en["shadbala"] == hi["shadbala"]
    assert en["reading"]["nature"][0]["text"] != hi["reading"]["nature"][0]["text"]


def test_life_areas_explain_their_verdicts():
    r = kundli.build(date="1990-08-15", time="10:30", **DELHI)
    assert [a["house"] for a in r["areas"]] == [1, 2, 3, 4, 5, 7, 9, 10, 11, 12]
    for area in r["areas"]:
        score = sum({"+": 1, "−": -1, "·": 0}[x["sign"]] for x in area["reasons"])
        assert area["level"] == ("good" if score >= 2 else "care" if score <= -1 else "mixed")


def test_match_perspectives_and_timeline():
    client = TestClient(app)
    person = dict(date="1990-08-15", time="10:30", lat=19.07, lon=72.88)
    body = client.post("/api/match", json={"bride": person, "groom": {**person, "date": "1988-02-03"}}).json()
    assert len(body["perspectives"]) == 10 and len(body["timeline"]) == 10
    assert all(row["bride"] and row["groom"] for row in body["timeline"])
    assert all(k["meaning"] for k in body["kootas"])
    nadi = next(d for d in body["doshas"] if d["name"] == "Nadi dosha")
    assert nadi["present"] == (body["kootas"][-1]["points"] == 0)
