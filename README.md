# Janma Kundli

Live: https://kundli-rouge.vercel.app

Vedic birth-chart and matching website, with plain-language summaries. Nothing is stored and no outside service is called.

    ./run.sh            # then open http://127.0.0.1:8321
    .venv/bin/python -m pytest

## Detail views
- **Life areas** (single kundli): ten areas, each with a verdict, every point behind it, and the sub-periods
  that bring it forward.
- **Matching**: ten perspectives beyond the 36 points, cross-chart links, Papa Samyam, a dosha board,
  a ten-year period table with Sade Sati and Dasha Sandhi, and discussion questions.

The verdicts in these views are point rules written for this app (`app/detail.py`), not classical formulas.

## Hindi
Switch with the button at the top (or open `/#hi`). The text lives in `tools/hindi_ui.py` and
`tools/hindi_readings.py`; after editing run `.venv/bin/python tools/build_hindi.py`.

## Deploy to Vercel
    npx vercel login     # once
    npx vercel --prod    # from this folder

`index.py` is the entry point. Tests need `pip install -r requirements-dev.txt`.

## Conventions
- Swiss Ephemeris (Moshier mode), apparent geocentric positions, Lahiri ayanamsa by default, mean node by default.
- Houses: whole sign; Bhava Chalit uses Sripati.
- Divisional charts: Parashari rules (Hora is the Leo/Cancer hora).
- Vimshottari year = 365.25 days (some software uses solar returns, shifting dates by about a day).
- Ashtakavarga: B.V. Raman's tables. Shadbala: Raman / BPHS; year and month lords from solar ingress.
- Sunrise: upper limb with refraction.

## Kundli Milan
Ashtakoota (36 gunas) from the two Moon positions, Manglik comparison, and Rajju, Vedha, Mahendra
and Stree Deergha. Vashya follows onlinejyotish's table; other traditions differ. Dosha exceptions
are shown but never added to the score.

## Verification
- `verify/check_jpl.py`: planet longitudes against NASA JPL Horizons (worst 2" up to 2024; Moon 10" in 2090).
- `verify/check_pyjhora.py`: divisional charts, dashas and Shadbala against PyJHora.

Shadbala and yogas have no single authoritative reference, so expect small differences between programs.
## Licence
GNU Affero General Public License v3 (see `LICENSE`), as required by Swiss Ephemeris.
If you run a changed version as a public website, offer its source to your visitors.
Source: https://github.com/gauravsharma281999-ops/kundli
