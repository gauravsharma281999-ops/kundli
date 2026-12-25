"""Classical yogas, doshas and Saturn's Sade Sati."""
from . import astro
from .constants import ASPECTS, EXALTATION, OWN_SIGNS, SEVEN, SIGN_LORDS, SIGNS
from .i18n import names, tr
from .strength import arc

KENDRA = (1, 4, 7, 10)
MAHAPURUSHA = {"Mars": "Ruchaka", "Mercury": "Bhadra", "Jupiter": "Hamsa",
               "Venus": "Malavya", "Saturn": "Shasha"}


def house_from(sign, ref):
    return (sign - ref) % 12 + 1


def yogas(data, asc_sign):
    signs = {p: int(data[p]["lon"] // 30) for p in data}
    house = {p: house_from(signs[p], asc_sign) for p in data}
    moon = signs["Moon"]
    lord_of = lambda h: SIGN_LORDS[(asc_sign + h - 1) % 12]
    out = []

    def add(name, why, meaning, kind="good"):
        out.append({"name": name, "why": why, "meaning": meaning, "kind": kind})

    def aspects(a, b):
        return house_from(signs[b], signs[a]) in ASPECTS[a]

    def linked(a, b):
        if signs[a] == signs[b]:
            return "are conjunct"
        if aspects(a, b) and aspects(b, a):
            return "aspect each other"
        if SIGN_LORDS[signs[a]] == b and SIGN_LORDS[signs[b]] == a:
            return "exchange signs"
        return None

    for p, name in MAHAPURUSHA.items():
        dignified = signs[p] in OWN_SIGNS[p] or signs[p] == int(EXALTATION[p] // 30)
        if dignified and house[p] in KENDRA:
            add(tr("{name} Mahapurusha Yoga", name=name),
                tr("{p} is in its own or exaltation sign in house {h}.", p=p, h=house[p]),
                tr("Marked strength of {p}'s qualities, traditionally a sign of distinction.", p=p))
    if house_from(signs["Jupiter"], moon) in KENDRA:
        add(tr("Gajakesari Yoga"), tr("Jupiter is in a kendra from the Moon."),
            tr("Reputation, good judgement and support from others."))
    if signs["Sun"] == signs["Mercury"]:
        add(tr("Budhaditya Yoga"), tr("Sun and Mercury share a sign."),
            tr("Intelligence and skill in speech or analysis (weaker if Mercury is deeply combust)."))
    if signs["Moon"] == signs["Mars"]:
        add(tr("Chandra-Mangala Yoga"), tr("Moon and Mars share a sign."),
            tr("Drive to earn; enterprise with some emotional heat."))

    five = ["Mars", "Mercury", "Jupiter", "Venus", "Saturn"]
    second = [p for p in five if house_from(signs[p], moon) == 2]
    twelfth = [p for p in five if house_from(signs[p], moon) == 12]
    if second and twelfth:
        add(tr("Durudhura Yoga"), tr("Planets flank the Moon in the 2nd and 12th from it."),
            tr("Resources and support on both sides."))
    elif second:
        add(tr("Sunapha Yoga"), tr("{raw} in the 2nd from the Moon.", raw=names(second)),
            tr("Self-made wealth and standing."))
    elif twelfth:
        add(tr("Anapha Yoga"), tr("{raw} in the 12th from the Moon.", raw=names(twelfth)),
            tr("Poise, good health and generosity."))
    else:
        cancel = any(house[p] in KENDRA or house_from(signs[p], moon) in KENDRA for p in five)
        if cancel:
            add(tr("Kemadruma Yoga (cancelled)"),
                tr("No planet in the 2nd or 12th from the Moon. Planets in kendras cancel it."),
                tr("Cancelled: self-reliance without the usual isolation."), "neutral")
        else:
            add(tr("Kemadruma Yoga"), tr("No planet in the 2nd or 12th from the Moon."),
                tr("Periods of loneliness or having to rely on oneself."), "hard")

    s2 = [p for p in five if house_from(signs[p], signs["Sun"]) == 2]
    s12 = [p for p in five if house_from(signs[p], signs["Sun"]) == 12]
    if s2 and s12:
        add(tr("Ubhayachari Yoga"), tr("Planets on both sides of the Sun."), tr("Balanced, capable and well-spoken."))
    elif s2:
        add(tr("Vesi Yoga"), tr("{raw} in the 2nd from the Sun.", raw=names(s2)), tr("Steadiness and truthfulness."))
    elif s12:
        add(tr("Vasi Yoga"), tr("{raw} in the 12th from the Sun.", raw=names(s12)), tr("Skill, charity and learning."))

    benefics = ["Mercury", "Jupiter", "Venus"]
    for ref, label in ((asc_sign, "Lagna"), (moon, "Moon")):
        tenth = [p for p in benefics if house_from(signs[p], ref) == 10]
        if tenth:
            add(tr("Amala Yoga"), tr("{raw} in the 10th from the {ref}.", raw=names(tenth), ref=label),
                tr("A clean, lasting reputation."))
            break
    if all(house_from(signs[p], moon) in (6, 7, 8) for p in benefics):
        add(tr("Adhi Yoga"), tr("All natural benefics are in the 6th, 7th and 8th from the Moon."),
            tr("Leadership, comfort and victory over opposition."))

    seen = set()
    for k in (1, 4, 7, 10):
        for t in (1, 5, 9):
            a, b = lord_of(k), lord_of(t)
            pair = frozenset((a, b))
            if a == b or pair in seen:
                continue
            how = linked(a, b)
            if how:
                seen.add(pair)
                add(tr("Raja Yoga"),
                    tr("{a} (lord of house {k}) and {b} (lord of house {t}) {how}.", a=a, k=k, b=b, t=t, how=how),
                    tr("Rise in position and authority, felt most in their dasha periods."))
    for p in SEVEN:
        ruled = [h for h in range(1, 13) if lord_of(h) == p]
        if any(h in (4, 7, 10) for h in ruled) and any(h in (5, 9) for h in ruled):
            add(tr("Yogakaraka"),
                tr("{p} rules both a kendra and a trikona (houses {houses}).", p=p, houses=", ".join(map(str, ruled))),
                tr("{p} is especially helpful for this ascendant.", p=p))
    seen = set()
    for w in (2, 11):
        for t in (1, 5, 9):
            a, b = lord_of(w), lord_of(t)
            pair = frozenset((a, b))
            if a != b and pair not in seen and linked(a, b):
                seen.add(pair)
                add(tr("Dhana Yoga"), tr("{a} (lord {w}) and {b} (lord {t}) {how}.", a=a, w=w, b=b, t=t, how=linked(a, b)),
                    tr("Gains and accumulation of wealth."))
    for h, name in ((6, "Harsha"), (8, "Sarala"), (12, "Vimala")):
        if house[lord_of(h)] in (6, 8, 12):
            add(tr("{name} Vipareeta Raja Yoga", name=name),
                tr("Lord of house {h} ({p}) is in house {at}.", h=h, p=lord_of(h), at=house[lord_of(h)]),
                tr("Gains that come out of difficulty or a rival's setback."))

    for p in SEVEN:
        if signs[p] != int((EXALTATION[p] + 180) % 360 // 30):
            continue
        dispositor = SIGN_LORDS[signs[p]]
        exalt_here = [q for q in SEVEN if int(EXALTATION[q] // 30) == signs[p]]
        helpers = [q for q in [dispositor] + exalt_here
                   if house[q] in KENDRA or house_from(signs[q], moon) in KENDRA]
        if helpers:
            add(tr("Neecha Bhanga"),
                tr("{p} is debilitated but {q} is in a kendra from Lagna or Moon.", p=p, q=helpers[0]),
                tr("The weakness is cancelled and can turn into strength after early struggle."))
        else:
            add(tr("Debilitated {p}", p=p), tr("{p} is in {sign}.", p=p, sign=SIGNS[signs[p]]),
                tr("{p}'s matters need extra effort.", p=p), "hard")
    pairs = set()
    for p in SEVEN:
        q = SIGN_LORDS[signs[p]]
        if q != p and SIGN_LORDS[signs[q]] == p and frozenset((p, q)) not in pairs:
            pairs.add(frozenset((p, q)))
            hard = {house[p], house[q]} & {6, 8, 12}
            add(tr("Parivartana Yoga"),
                tr("{p} and {q} exchange signs (houses {a} and {b}).", p=p, q=q, a=house[p], b=house[q]),
                tr("The two houses become closely tied together."), "neutral" if hard else "good")
    return out


def doshas(data, asc_sign):
    signs = {p: int(data[p]["lon"] // 30) for p in data}
    mars = signs["Mars"]
    refs = {"Lagna": asc_sign, "Moon": signs["Moon"], "Venus": signs["Venus"]}
    hits = {name: house_from(mars, ref) for name, ref in refs.items()}
    active = [n for n, h in hits.items() if h in (1, 2, 4, 7, 8, 12)]
    cancels = []
    if active:
        if mars in (0, 7, 9):
            cancels.append(tr("Mars is in its own or exaltation sign, which tradition treats as reducing or cancelling the dosha."))
        if signs["Jupiter"] == mars:
            cancels.append(tr("Mars is joined by Jupiter, which tradition treats as reducing or cancelling the dosha."))
        elif house_from(mars, signs["Jupiter"]) in (5, 7, 9):
            cancels.append(tr("Mars is aspected by Jupiter, which tradition treats as reducing or cancelling the dosha."))
        if signs["Moon"] == mars:
            cancels.append(tr("Mars is joined by the Moon, which tradition treats as reducing or cancelling the dosha."))
    detail = ", ".join(tr("house {h} from {ref}", h=h, ref=n) for n, h in hits.items())
    result = [{
        "name": "Manglik (Kuja) Dosha", "present": bool(active),
        "detail": tr("Mars is in {raw}.", raw=detail) + " " + (
            tr("Counted from {raw}.", raw=names(active)) if active else tr("Not in houses 1, 2, 4, 7, 8 or 12.")),
        "notes": cancels,
    }]

    rahu = data["Rahu"]["lon"]
    offsets = [(data[p]["lon"] - rahu) % 360 for p in SEVEN]
    all_after, all_before = all(o < 180 for o in offsets), all(o > 180 for o in offsets)
    near = [p for p in SEVEN if min(arc(data[p]["lon"], rahu), arc(data[p]["lon"], rahu + 180)) < 3]
    present = all_after or all_before
    if all_after:
        detail = tr("All seven planets lie on one side of the Rahu-Ketu axis (Rahu to Ketu).")
    elif all_before:
        detail = tr("All seven planets lie on one side of the Rahu-Ketu axis (Ketu to Rahu).")
    else:
        detail = tr("Planets fall on both sides of the Rahu-Ketu axis.")
    notes = []
    if present:
        if near:
            notes.append(tr("{raw} within 3° of a node; schools differ on whether this breaks it.", raw=names(near)))
        notes.append(tr("This yoga does not appear in the older classical texts."))
    result.append({"name": "Kaal Sarp Yoga", "present": present, "detail": detail, "notes": notes})
    return result


def saturn_transits(moon_sign, jd_birth, years=100):
    """Sade Sati (Saturn in 12th, 1st, 2nd from the Moon) and Dhaiya (4th, 8th)."""
    end = jd_birth + years * 365.25
    sign_at = lambda t: int(astro.body(t, "Saturn")[0] // 30)
    changes = []
    t, current = jd_birth, sign_at(jd_birth)
    start = jd_birth
    while t < end:
        nxt = t + 5
        s = sign_at(nxt)
        if s != current:
            lo, hi = t, nxt
            for _ in range(20):
                mid = (lo + hi) / 2
                lo, hi = (mid, hi) if sign_at(mid) == current else (lo, mid)
            changes.append((start, hi, current))
            start, current, nxt = hi, sign_at(hi), hi
        t = nxt
    changes.append((start, t, current))

    labels = {12: ("Sade Sati", "Rising (first phase)"), 1: ("Sade Sati", "Peak (second phase)"),
              2: ("Sade Sati", "Setting (third phase)"), 4: ("Dhaiya", "4th from Moon"),
              8: ("Dhaiya", "8th from Moon")}
    out = []
    for a, b, s in changes:
        h = house_from(s, moon_sign)
        if h in labels:
            kind, phase = labels[h]
            out.append({"type": kind, "phase": phase, "sign": SIGNS[s], "start": a, "end": b})
    return out
