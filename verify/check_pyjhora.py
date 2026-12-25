"""Cross-check Vedic rules against PyJHora. Run in a separate venv: pip install PyJHora."""
import random, sys, warnings, io, contextlib
from datetime import datetime, timedelta
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
warnings.filterwarnings("ignore")
import swisseph as swe
from jhora import const, utils
from jhora.panchanga import drik
from jhora.horoscope.chart import charts, strength as jstr
from jhora.horoscope.dhasa.graha import vimsottari
from app import astro, dashas, strength, vargas, ashtakavarga
from app.constants import SEVEN

random.seed(7)
# 1. All sixteen vargas on random longitudes
longs = [random.uniform(0, 360) for _ in range(3000)]
print("VARGAS (mismatches out of 3000, Parashari method)")
for n, _, _ in vargas.VARGAS:
    if n == 1:
        continue
    pos = [[i, (int(l // 30), l % 30)] for i, l in enumerate(longs)]
    res = charts.divisional_positions_from_rasi_positions(pos, divisional_chart_factor=n, chart_method=2 if n == 2 else 1)  # 2 = Leo/Cancer hora
    bad = sum(vargas.varga_sign(l, n) != res[i][1][0] for i, l in enumerate(longs))
    print(f"  D{n}: {bad}")

# 2. Ashtakavarga tables cell by cell
print("ASHTAKAVARGA table differences")
for i, p in enumerate(SEVEN):
    for j, src in enumerate(ashtakavarga.CONTRIBUTORS):
        theirs = sorted(const.ashtaka_varga_dict[str(i)][j])
        if ashtakavarga.TABLES[p][j] != theirs:
            print(f"  {p} from {src}: ours {ashtakavarga.TABLES[p][j]} theirs {theirs}")

# 3. Vimshottari and Shadbala on sample births
drik.set_ayanamsa_mode("LAHIRI")
SAMPLES = [((1990, 8, 15), (10, 30, 0), 28.6519, 77.2315, 5.5),
           ((1975, 1, 3), (23, 45, 0), 19.076, 72.8777, 5.5),
           ((2003, 11, 27), (4, 10, 0), 13.0827, 80.2707, 5.5),
           ((1962, 5, 9), (15, 5, 0), 51.5074, -0.1278, 1.0)]
for date, time, lat, lon, tz in SAMPLES:
    jd_local = utils.julian_day_number(date, time)
    place = drik.Place("x", lat, lon, tz)
    utc = datetime(*date, *time) - timedelta(hours=tz)
    jd = astro.jd_from_utc(utc)
    astro.set_ayanamsa("lahiri")
    data = astro.positions(jd)
    asc, mc, _ = astro.ascendant_and_cusps(jd, lat, lon)
    print("BIRTH", date, time, lat, lon)
    ours = dashas.vimshottari(data["Moon"]["lon"], datetime(*date, *time))
    with contextlib.redirect_stdout(io.StringIO()):
        theirs = vimsottari.vimsottari_mahadasa(jd_local, place)
    starts = dict(theirs)
    names = dict(enumerate(SEVEN + ["Rahu", "Ketu"]))
    for period in ours["periods"][1:4]:
        match = [v for k, v in starts.items() if names[k] == period["lord"]]
        if match:
            y, m, d, h = utils.jd_to_gregorian(match[0])
            diff = (period["start"] - (datetime(y, m, d) + timedelta(hours=h))).total_seconds() / 86400
            print(f"  {period['lord']:8s} maha start ours {period['start']:%Y-%m-%d} theirs {y}-{m:02d}-{d:02d} diff {diff:+.1f} d")
    mine = strength.shadbala(jd, lon, data, asc, mc, astro.sun_day(jd, lat, lon))
    drik.set_ayanamsa_mode("LAHIRI")
    parts = {"sthana": "_sthana_bala", "dig": "_dig_bala", "paksha": "_paksha_bala",
             "natonnata": "_nathonnath_bala", "tribhaga": "_tribhaga_bala", "ayana": "_ayana_bala",
             "cheshta": "_cheshta_bala_new", "drik": "_drik_bala"}
    for key, fn in parts.items():
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                ref = getattr(jstr, fn)(jd_local, place)
            print(f"  {key:10s} ours " + " ".join(f"{mine[p][key]:7.1f}" for p in SEVEN))
            print(f"  {'':10s} ref  " + " ".join(f"{float(ref[i]):7.1f}" for i in range(7)))
        except Exception as e:
            print(f"  {key}: PyJHora failed: {e!r}")

# 4. Kundli Milan against PyJHora for every bride/groom nakshatra-pada pair
from jhora.horoscope.match.compatibility import Ashtakoota
from app import milan
print("MILAN (mismatches out of 11664 pairs). Expected: Varna (PyJHora swaps Taurus and Gemini), Vashya\n  (different tradition), Bhakoot 81 (one PyJHora cell breaks the 6/8 rule).")
fns = {"Varna": "varna_porutham", "Vashya": "vasiya_porutham", "Tara": "tara_porutham",
       "Yoni": "yoni_porutham", "Graha Maitri": "maitri_porutham", "Gana": "gana_porutham",
       "Bhakoot": "raasi_porutham", "Nadi": "naadi_porutham"}
bad = dict.fromkeys(fns, 0)
for bride in range(108):
    for groom in range(108):
        ours = milan.score((bride + 0.5) * 360 / 108, (groom + 0.5) * 360 / 108)
        ref = Ashtakoota(groom // 4 + 1, groom % 4 + 1, bride // 4 + 1, bride % 4 + 1, method="North")
        for k in ours["kootas"]:
            theirs = getattr(ref, fns[k["name"]])()[0]
            if k["name"] == "Tara":
                theirs = 3 - theirs      # PyJHora awards points for the 3rd/5th/7th taras
            bad[k["name"]] += k["points"] != theirs
for name, count in bad.items():
    print(f"  {name}: {count}")
