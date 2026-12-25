"""Web server. Birth details are never written to disk or sent to another service."""
from datetime import datetime, timedelta
from pathlib import Path
from typing import Literal, Optional
from zoneinfo import ZoneInfo

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import astro, i18n, kundli, milan, places
from .i18n import tr

STATIC = Path(__file__).resolve().parent.parent / "static"
app = FastAPI(title="Kundli", docs_url=None, redoc_url=None)


class Person(BaseModel):
    name: str = Field("", max_length=80)
    gender: str = Field("", max_length=20)
    date: str = Field(pattern=r"^\d{4}-\d{2}-\d{2}$")
    time: str = Field(pattern=r"^\d{2}:\d{2}(:\d{2})?$")
    place: str = Field("", max_length=200)
    lat: float = Field(ge=-89, le=89)
    lon: float = Field(ge=-180, le=180)
    timezone: Optional[str] = None
    utc_offset: Optional[float] = Field(None, ge=-14, le=14)


class Settings(BaseModel):
    ayanamsa: Literal["lahiri", "raman", "kp", "true_chitra"] = "lahiri"
    node: Literal["mean", "true"] = "mean"
    lang: Literal["en", "hi"] = "en"


class Birth(Person, Settings):
    pass


class Couple(Settings):
    bride: Person
    groom: Person


class Query(BaseModel):
    q: str = Field(max_length=100)


# Both endpoints are POST so that birth details and places never appear in URLs or logs.
@app.post("/api/places")
def search_places(body: Query):
    return places.search(body.q)


def _chart(person, settings):
    if not "1800" <= person.date[:4] <= "2100":
        raise HTTPException(400, tr("Please use a birth year between 1800 and 2100."))
    tz = person.timezone or places.timezone_at(person.lat, person.lon)
    try:
        ZoneInfo(tz)
        return kundli.build(date=person.date, time=person.time, lat=person.lat, lon=person.lon,
                            tz_name=tz, place=person.place, name=person.name,
                            gender=person.gender, ayanamsa=settings.ayanamsa,
                            true_node=settings.node == "true", utc_offset=person.utc_offset)
    except (ValueError, KeyError) as exc:
        raise HTTPException(400, tr("Could not read those birth details: {raw}", raw=str(exc)))


@app.post("/api/kundli")
def make_kundli(b: Birth):
    i18n.LANG.set(b.lang)
    return _chart(b, b)


def _moon_warnings(chart, settings, minutes=15):
    """Warn when a small birth-time error would move the Moon to another pada (and the score)."""
    offset = timedelta(hours=chart["meta"]["utc_offset"])
    utc = datetime.fromisoformat(f"{chart['input']['date']}T{chart['input']['time']}") - offset
    with astro.LOCK:
        astro.set_ayanamsa(settings.ayanamsa)
        padas = {int(astro.body(astro.jd_from_utc(utc + timedelta(minutes=m)), "Moon")[0] // (360 / 108))
                 for m in (-minutes, 0, minutes)}
    if len(padas) > 1:
        chart["warnings"].append(tr("The Moon changes nakshatra pada within {n} minutes of this birth "
                                    "time, so confirm the time: the match score may depend on it.", n=minutes))


@app.post("/api/match")
def make_match(c: Couple):
    i18n.LANG.set(c.lang)
    charts = [_chart(c.bride, c), _chart(c.groom, c)]
    for chart in charts:
        _moon_warnings(chart, c)
    return milan.match(*charts)


@app.middleware("http")
async def no_store(request, call_next):
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self' 'unsafe-inline'"
    return response


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")


app.mount("/static", StaticFiles(directory=STATIC), name="static")
