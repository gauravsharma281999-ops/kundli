"""Kundli Milan: Ashtakoota Guna Milan (36 points) and the usual supporting checks.

All koota scores come from the two Moon positions. Tables are directional, so
which chart is the bride's matters. Traditions differ, notably on Vashya.
Cancellation rules are reported next to a dosha but never added to the score.
"""
from .i18n import tr
from .constants import (GANA, GANA_NAMES, NADI_PATTERN, NAKSHATRAS, NATURAL, SIGN_LORDS,
                        SIGNS, YONI)

NAK = 360 / 27

VARNA_NAMES = ["Shudra", "Vaishya", "Kshatriya", "Brahmin"]      # ascending rank
VARNA_OF_ELEMENT = [2, 1, 0, 3]                                  # fire earth air water

VASHYA_NAMES = ["Chatushpada", "Manava", "Jalachara", "Vanachara", "Keeta"]
# rows = bride, columns = groom
VASHYA = [[2, 1, 1, 0, 1],
          [1, 2, 0.5, 0, 1],
          [1, 0.5, 2, 1, 1],
          [0, 0, 1, 2, 0],
          [1, 0, 1, 0, 2]]

YONI_NAMES = ["Horse", "Elephant", "Sheep", "Serpent", "Dog", "Cat", "Rat", "Cow",
              "Buffalo", "Tiger", "Deer", "Monkey", "Mongoose", "Lion"]
YONI_POINTS = [
    [4, 2, 2, 3, 2, 2, 2, 1, 0, 1, 1, 3, 2, 1],
    [2, 4, 3, 3, 2, 2, 2, 2, 3, 1, 2, 3, 2, 0],
    [2, 3, 4, 2, 1, 2, 1, 3, 3, 1, 2, 0, 3, 1],
    [3, 3, 2, 4, 2, 1, 1, 1, 1, 2, 2, 2, 0, 2],
    [2, 2, 1, 2, 4, 2, 1, 2, 2, 1, 0, 2, 1, 1],
    [2, 2, 2, 1, 2, 4, 0, 2, 2, 1, 3, 3, 2, 1],
    [2, 2, 1, 1, 1, 0, 4, 2, 2, 2, 2, 2, 1, 2],
    [1, 2, 3, 1, 2, 2, 2, 4, 3, 0, 3, 2, 2, 1],
    [0, 3, 3, 1, 2, 2, 2, 3, 4, 1, 2, 2, 2, 1],
    [1, 1, 1, 2, 1, 1, 2, 0, 1, 4, 1, 1, 2, 1],
    [1, 2, 2, 2, 0, 3, 2, 3, 2, 1, 4, 2, 2, 1],
    [3, 3, 0, 2, 2, 3, 2, 2, 2, 1, 2, 4, 3, 2],
    [2, 2, 3, 0, 1, 2, 1, 2, 2, 2, 2, 3, 4, 2],
    [1, 0, 1, 2, 1, 1, 2, 1, 1, 1, 1, 2, 2, 4]]

# rows = bride, columns = groom; order Deva, Manushya, Rakshasa
GANA_POINTS = [[6, 6, 0], [5, 6, 0], [1, 0, 6]]

RAJJU = {"Head (Shiro)": [5, 14, 23], "Neck (Kantha)": [4, 6, 13, 15, 22, 24],
         "Navel (Nabhi)": [3, 7, 12, 16, 21, 25], "Hip (Kati)": [2, 8, 11, 17, 20, 26],
         "Feet (Pada)": [1, 9, 10, 18, 19, 27]}
VEDHA = [{1, 18}, {2, 17}, {3, 16}, {4, 15}, {6, 22}, {7, 21}, {8, 20}, {9, 19}, {10, 27},
         {11, 26}, {12, 25}, {13, 24}, {5, 14}, {5, 23}, {14, 23}]


def vashya_group(lon):
    sign, deg = int(lon // 30), lon % 30
    if sign in (0, 1) or (sign == 8 and deg >= 15) or (sign == 9 and deg < 15):
        return 0
    if sign in (2, 5, 6, 10) or sign == 8:
        return 1
    if sign in (3, 11) or sign == 9:
        return 2
    return 3 if sign == 4 else 4


def moon_facts(lon):
    sign, nak = int(lon // 30), int(lon // NAK)
    return {"sign": sign, "nak": nak, "pada": int((lon % NAK) / (NAK / 4)) + 1,
            "lord": SIGN_LORDS[sign], "varna": VARNA_OF_ELEMENT[sign % 4],
            "vashya": vashya_group(lon), "yoni": YONI_NAMES.index(YONI[nak]),
            "gana": GANA[nak], "nadi": NADI_PATTERN[nak % 6]}


def _relation(a, b):
    friends, enemies = NATURAL[a]
    return 1 if b in friends else -1 if b in enemies else 0


def maitri_points(a, b):
    if a == b:
        return 5
    pair = tuple(sorted((_relation(a, b), _relation(b, a))))
    return {(1, 1): 5, (0, 1): 4, (0, 0): 3, (-1, 1): 1, (-1, 0): 0.5, (-1, -1): 0}[pair]


def _count(a, b, n):
    """Inclusive count from a to b on a circle of n."""
    return (b - a) % n + 1


def score(bride_moon, groom_moon):
    b, g = moon_facts(bride_moon), moon_facts(groom_moon)
    kootas = []

    def add(name, about, points, maximum, bride, groom, cancel=()):
        kootas.append({"name": name, "about": about, "points": points, "max": maximum,
                       "bride": bride, "groom": groom, "cancellations": list(cancel)})

    add("Varna", "Temperament and values", int(g["varna"] >= b["varna"]), 1,
        VARNA_NAMES[b["varna"]], VARNA_NAMES[g["varna"]])
    add("Vashya", "Mutual influence", VASHYA[b["vashya"]][g["vashya"]], 2,
        VASHYA_NAMES[b["vashya"]], VASHYA_NAMES[g["vashya"]])

    # Counts leaving remainder 3, 5 or 7 (Vipat, Pratyari, Vadha) are unfavourable.
    taras = [_count(b["nak"], g["nak"], 27) % 9, _count(g["nak"], b["nak"], 27) % 9]
    names = ["Parama Mitra", "Janma", "Sampat", "Vipat", "Kshema", "Pratyari", "Sadhaka", "Vadha", "Mitra"]
    add("Tara", "Health and well-being", sum(1.5 for t in taras if t not in (3, 5, 7)), 3,
        names[taras[1]], names[taras[0]])

    add("Yoni", "Physical compatibility", YONI_POINTS[b["yoni"]][g["yoni"]], 4,
        YONI_NAMES[b["yoni"]], YONI_NAMES[g["yoni"]])

    friendship = maitri_points(b["lord"], g["lord"])
    add("Graha Maitri", "Mental rapport (Moon-sign lords)", friendship, 5, b["lord"], g["lord"])
    lords_friendly = b["lord"] == g["lord"] or friendship == 5

    gana = GANA_POINTS[b["gana"]][g["gana"]]
    add("Gana", "Nature and behaviour", gana, 6, GANA_NAMES[b["gana"]], GANA_NAMES[g["gana"]],
        [tr("The Moon-sign lords are the same or mutual friends.")] if gana <= 1 and lords_friendly else [])

    apart = _count(b["sign"], g["sign"], 12)
    bhakoot = 0 if apart in (2, 5, 6, 8, 9, 12) else 7
    add("Bhakoot", "Emotional bond, family prosperity", bhakoot, 7, SIGNS[b["sign"]], SIGNS[g["sign"]],
        [tr("The Moon-sign lords are the same or mutual friends.")] if not bhakoot and lords_friendly else [])

    same_nadi = b["nadi"] == g["nadi"]
    cancel = []
    if same_nadi:
        if b["sign"] == g["sign"] and b["nak"] != g["nak"]:
            cancel.append(tr("Same Moon sign with different nakshatras."))
        if b["nak"] == g["nak"] and b["sign"] != g["sign"]:
            cancel.append(tr("Same nakshatra falling in different Moon signs."))
        if b["nak"] == g["nak"] and b["sign"] == g["sign"] and b["pada"] != g["pada"]:
            cancel.append(tr("Same nakshatra but different padas."))
    add("Nadi", "Health and progeny", 0 if same_nadi else 8, 8, b["nadi"], g["nadi"], cancel)

    total = sum(k["points"] for k in kootas)
    return {"kootas": kootas, "total": total, "max": 36, "extra": _extra_checks(b, g)}


def _extra_checks(b, g):
    """South Indian poruthams that are not part of the 36 points."""
    bn, gn = b["nak"] + 1, g["nak"] + 1
    rajju = {n: name for name, group in RAJJU.items() for n in group}
    count = _count(b["nak"], g["nak"], 27)
    blocked = {bn, gn} in VEDHA
    return [
        {"name": "Rajju", "good": rajju[bn] != rajju[gn],
         "detail": tr("Bride: {a}; groom: {b}. Different groups are wanted.", a=rajju[bn], b=rajju[gn])},
        {"name": "Vedha", "good": not blocked,
         "detail": tr("{a} and {b} obstruct each other." if blocked else "{a} and {b} do not obstruct each other.",
                      a=NAKSHATRAS[b["nak"]], b=NAKSHATRAS[g["nak"]])},
        {"name": "Mahendra", "good": count in (4, 7, 10, 13, 16, 19, 22, 25),
         "detail": tr("Groom's star is number {n} counted from the bride's.", n=count)},
        {"name": "Stree Deergha", "good": count > 13,
         "detail": tr("Count from bride's star is {n}; more than 13 is preferred.", n=count)},
    ]


def verdict(total):
    if total < 18:
        return tr("Below 18: traditionally not recommended")
    if total < 25:
        return tr("18 to 24: acceptable")
    if total < 33:
        return tr("25 to 32: good")
    return tr("33 to 36: excellent")


def _manglik(chart):
    d = chart["doshas"][0]
    return {"present": d["present"], "detail": d["detail"], "notes": d["notes"]}


def match(bride, groom):
    """bride and groom are full charts from kundli.build."""
    from . import detail      # detail uses the friendship table above
    people = {"bride": bride, "groom": groom}
    result = score(bride["planets"][1]["lon"], groom["planets"][1]["lon"])
    result["verdict"] = verdict(result["total"])
    a, b = _manglik(bride), _manglik(groom)
    if a["present"] and b["present"]:
        text = tr("Both charts are Manglik, which tradition treats as balancing out.")
    elif not a["present"] and not b["present"]:
        text = tr("Neither chart is Manglik.")
    elif a["present"]:
        text = tr("Only the bride's chart is Manglik.")
    else:
        text = tr("Only the groom's chart is Manglik.")
    result["manglik"] = {"balanced": a["present"] == b["present"], "summary": text, "bride": a, "groom": b}
    for k in result["kootas"]:
        k["meaning"] = detail.explain_koota(k)
    first_year = int(bride["transit"]["date"][:4]) + 1
    result["perspectives"] = detail.perspectives(bride, groom, result["kootas"])
    result["connections"] = detail.connections(bride, groom)
    result["papa"] = detail.papa_samyam(bride, groom)
    result["timeline"] = detail.timeline(bride, groom, first_year)
    result["sandhi"] = detail.dasha_sandhi(bride, groom, first_year)
    result["doshas"] = detail.dosha_board(bride, groom, result)
    for role, chart in people.items():
        moon = chart["planets"][1]
        result[role] = {
            "name": chart["input"]["name"], "date": chart["input"]["date"], "time": chart["input"]["time"],
            "place": chart["input"]["place"], "warnings": chart["warnings"],
            "lagna": chart["ascendant"]["sign_name"], "moon_sign": moon["sign_name"],
            "nakshatra": moon["nakshatra"], "pada": moon["pada"],
            "charts": [chart["charts"][0], chart["charts"][5]],
            "retro": {p["name"]: p["retro"] for p in chart["planets"]},
        }
    return result
