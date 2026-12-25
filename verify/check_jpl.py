"""Compare apparent tropical longitudes with NASA JPL Horizons (needs internet)."""
import sys, time, urllib.parse, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import swisseph as swe
from app import astro

IDS = {"Sun": "10", "Moon": "301", "Mercury": "199", "Venus": "299",
       "Mars": "499", "Jupiter": "599", "Saturn": "699"}
DATES = ["1850-03-10 06:00", "1900-01-01 00:00", "1947-08-14 18:30", "1975-06-21 12:00",
         "1990-08-15 05:00", "2000-01-01 12:00", "2024-04-08 18:18", "2060-11-05 03:45",
         "2090-07-19 21:10"]

def horizons(code, jds):
    q = {"format": "text", "COMMAND": f"'{code}'", "OBJ_DATA": "NO", "MAKE_EPHEM": "YES",
         "EPHEM_TYPE": "OBSERVER", "CENTER": "'500@399'", "QUANTITIES": "'31'",
         "TLIST": " ".join(f"'{j:.8f}'" for j in jds), "TIME_TYPE": "UT", "CSV_FORMAT": "YES",
         "ANG_FORMAT": "DEG", "EXTRA_PREC": "YES"}
    url = "https://ssd.jpl.nasa.gov/api/horizons.api?" + urllib.parse.urlencode(q)
    text = urllib.request.urlopen(url, timeout=60).read().decode()
    body = text.split("$$SOE")[1].split("$$EOE")[0]
    return [float(line.split(",")[3]) for line in body.strip().splitlines()]

jds = []
for d in DATES:
    date, t = d.split()
    y, m, day = map(int, date.split("-")); h, mi = map(int, t.split(":"))
    jds.append(swe.julday(y, m, day, h + mi / 60))
worst = {}
for name, code in IDS.items():
    ref = horizons(code, jds)
    diffs = [abs((astro.body(j, name, sidereal=False)[0] - r + 180) % 360 - 180) * 3600
             for j, r in zip(jds, ref)]
    worst[name] = max(diffs)
    print(f"{name:8s} max difference {max(diffs):7.2f}\"  per date:", " ".join(f"{x:.1f}" for x in diffs))
    time.sleep(1)
print("overall worst (arc-seconds):", round(max(worst.values()), 2))
astro.set_ayanamsa("lahiri")
for label, y, m, d in (("1956-03-21", 1956, 3, 21), ("2000-01-01", 2000, 1, 1)):
    v = astro.ayanamsa_value(swe.julday(y, m, d, 0))
    print("Lahiri ayanamsa", label, int(v), int(v * 60) % 60, round(v * 3600 % 60, 1))
