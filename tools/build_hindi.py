"""Writes static/hi.json (English sentence -> Hindi). Run after changing any Hindi text:
    .venv/bin/python tools/build_hindi.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tools")]

import hindi_readings as hr
from hindi_more import PAIRS as MORE
from hindi_ui import PAIRS

from app import constants as c, interpret, milan

out = {}


def zipped(english, hindi):
    assert len(english) == len(hindi), (english[:2], len(english), len(hindi))
    out.update(zip(english, hindi))


zipped(interpret.LAGNA, hr.LAGNA)
zipped(interpret.MOON_NAKSHATRA, hr.MOON_NAKSHATRA)
zipped(interpret.HOUSE_THEME, hr.HOUSE_THEME)
for planet, texts in interpret.PLANET_HOUSE.items():
    zipped(texts, hr.PLANET_HOUSE[planet])
for planet, text in interpret.MAHA_THEME.items():
    out[text] = hr.MAHA_THEME[planet]
zipped(c.SIGNS, hr.SIGNS)
zipped(c.NAKSHATRAS, hr.NAKSHATRAS)
zipped(c.WEEKDAYS, hr.WEEKDAYS)
zipped(c.TITHIS, hr.TITHIS)
zipped(c.NITYA_YOGAS, hr.NITYA_YOGAS)
zipped(c.MOVABLE_KARANAS, hr.MOVABLE_KARANAS)
zipped(milan.YONI_NAMES, hr.YONI_NAMES)
out.update(PAIRS)
out.update(MORE)

(ROOT / "static" / "hi.json").write_text(json.dumps(out, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
print(len(out), "entries")
