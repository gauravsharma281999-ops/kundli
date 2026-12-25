"""Detailed, explainable judgements: life areas for one chart, perspectives for a couple.

The levels come from simple point rules written for this app (not a classical
formula). Every point is listed beside the result so a reader can check it.
"""
from .constants import ASPECTS, SIGN_LORDS, SIGNS
from .i18n import names, tr
from .milan import maitri_points

GOOD_DIGNITY = ("Exalted", "Moolatrikona", "Own sign", "Great friend", "Friend")
BAD_DIGNITY = ("Debilitated", "Enemy", "Great enemy")
MALEFIC = ("Sun", "Mars", "Saturn", "Rahu", "Ketu")

# house: (title, what it covers, a question worth discussing)
AREAS = {
    1: ("Self and wellbeing", "Personality, energy and how you carry yourself.", "How do you each look after your health and handle stress?"),
    2: ("Money and family", "Savings, family ties and the way you speak.", "How will you share income, savings and support for parents?"),
    3: ("Courage and siblings", "Initiative, effort and brothers and sisters.", "How much will brothers and sisters be part of your life?"),
    4: ("Home and happiness", "Home, mother, property and peace of mind.", "Where will you live, and with whom?"),
    5: ("Children and learning", "Children, study, creativity and romance.", "Do you both want children, and when?"),
    7: ("Marriage and partnership", "The partner, married life and business partnerships.", "What does each of you expect from a husband or wife?"),
    9: ("Luck and beliefs", "Fortune, father, teachers, faith and long journeys.", "How do your religious and family customs fit together?"),
    10: ("Career and reputation", "Work, position and public standing.", "Whose career moves where, if a choice has to be made?"),
    11: ("Income and friends", "Earnings, networks and wishes fulfilled.", "What big goals do you want to reach in ten years?"),
    12: ("Spending and foreign places", "Expenses, travel abroad, rest and letting go.", "How do you each like to spend, and how much is too much?"),
}


def level(score):
    return "good" if score >= 2 else "care" if score <= -1 else "mixed"


def _planet(chart, name):
    return next(p for p in chart["planets"] if p["name"] == name)


def _aspects_house(chart, planet, house):
    return (house - _planet(chart, planet)["house"]) % 12 + 1 in ASPECTS[planet]


def judge_house(chart, house):
    """(score, reasons) for one house. Each reason is (points, sentence)."""
    info = chart["houses"][house - 1]
    sign_no = SIGNS.index(info["sign"])
    points = chart["ashtakavarga"]["sarva"][sign_no]
    reasons = []
    if points >= 30:
        reasons.append((1, tr("Its sign has {n} Ashtakavarga points, above the average of 28.", n=points)))
    elif points < 25:
        reasons.append((-1, tr("Its sign has only {n} Ashtakavarga points; the average is 28.", n=points)))
    else:
        reasons.append((0, tr("Its sign has {n} Ashtakavarga points, close to the average of 28.", n=points)))

    lord = _planet(chart, info["lord"])
    if lord["dignity"] in GOOD_DIGNITY:
        reasons.append((1, tr("Its lord {p} is well placed by sign ({d}).", p=lord["name"], d=lord["dignity"])))
    elif lord["dignity"] in BAD_DIGNITY:
        reasons.append((-1, tr("Its lord {p} is uncomfortable by sign ({d}).", p=lord["name"], d=lord["dignity"])))
    if lord["house"] in (1, 4, 5, 7, 9, 10, 11):
        reasons.append((1, tr("Its lord sits in house {h}, a supportive place.", h=lord["house"])))
    elif lord["house"] in (6, 8, 12):
        reasons.append((-1, tr("Its lord sits in house {h}, one of the difficult houses.", h=lord["house"])))
    if lord["combust"]:
        reasons.append((-1, tr("Its lord is combust (very close to the Sun).")))

    helpers = [p for p in ("Jupiter", "Venus", "Mercury") if p in info["occupants"]]
    if helpers:
        reasons.append((1, tr("Gentle planets sit in this house: {raw}.", raw=names(helpers))))
    harsh = [p for p in MALEFIC if p in info["occupants"] and p != info["lord"]]
    if harsh:
        reasons.append((-1, tr("Harsh planets sit in this house: {raw}.", raw=names(harsh))))
    if "Jupiter" not in info["occupants"] and _aspects_house(chart, "Jupiter", house):
        reasons.append((1, tr("Jupiter looks at this house, which protects it.")))
    return sum(r[0] for r in reasons), reasons


def _lines(reasons):
    return [{"sign": "+" if n > 0 else "−" if n < 0 else "·", "text": text} for n, text in reasons]


def life_areas(chart, now):
    """Detailed reading of each area, with the sub-periods that activate it next."""
    horizon = now.replace(year=now.year + 15, day=1)
    subs = [(m["lord"], s) for m in chart["vimshottari"]["periods"] for s in m["sub"]
            if s["end"] > now and s["start"] < horizon]
    out = []
    for house, (title, covers, _) in AREAS.items():
        score, reasons = judge_house(chart, house)
        info = chart["houses"][house - 1]
        active = {info["lord"], *info["occupants"]}
        times = [{"period": f"{maha} – {s['lord']}", "start": s["start"], "end": s["end"],
                  "running": s["start"] <= now, "strong": maha in active}
                 for maha, s in subs if s["lord"] in active]
        summary = {
            "good": tr("This area has good support. It is a strength to build on."),
            "mixed": tr("This area is balanced: some things come easily, others need work."),
            "care": tr("This area asks for patience and steady effort. It is not a bad omen."),
        }[level(score)]
        out.append({"house": house, "title": tr(title), "covers": tr(covers), "level": level(score),
                    "summary": summary, "reasons": _lines(reasons),
                    "lord": info["lord"], "sign": info["sign"], "occupants": info["occupants"],
                    "times": times[:6]})
    return out


# ------------------------------------------------------------------ couple
def _apart(a, b):
    """Relation of two signs: (+1 / 0 / -1, sentence)."""
    n = (b - a) % 12 + 1
    if n in (1, 7):
        return 1, tr("same or facing signs, which usually click")
    if n in (3, 11, 4, 10):
        return 1, tr("signs that cooperate well")
    if n in (5, 9):
        return 0, tr("signs of a like nature, with different priorities at times")
    return -1, tr("signs that need adjustment (2/12 or 6/8 apart)")


def _sign_link(what, a_sign, b_sign):
    n, how = _apart(a_sign, b_sign)
    out = [(n, tr("{what}: bride {a}, groom {b} are {how}.", what=what, a=SIGNS[a_sign], b=SIGNS[b_sign], how=how))]
    friend = maitri_points(SIGN_LORDS[a_sign], SIGN_LORDS[b_sign])
    if SIGN_LORDS[a_sign] == SIGN_LORDS[b_sign]:
        out.append((1, tr("Both signs share the same lord, {a}.", a=SIGN_LORDS[a_sign])))
    elif friend >= 4:
        out.append((1, tr("Their sign lords {a} and {b} are friendly.", a=SIGN_LORDS[a_sign], b=SIGN_LORDS[b_sign])))
    elif friend <= 1:
        out.append((-1, tr("Their sign lords {a} and {b} are not friendly.", a=SIGN_LORDS[a_sign], b=SIGN_LORDS[b_sign])))
    return out


def _sign(chart, planet):
    return _planet(chart, planet)["sign"]


def _both_houses(bride, groom, house):
    reasons, levels = [], []
    for who, chart in (("Bride", bride), ("Groom", groom)):
        score, _ = judge_house(chart, house)
        levels.append(level(score))
        word = {"good": "well supported", "mixed": "balanced", "care": "in need of care"}[level(score)]
        n = 1 if level(score) == "good" else -1 if level(score) == "care" else 0
        reasons.append((n, tr("{who}: house {h} is {word}.", who=who, h=house, word=word)))
    return reasons


def _card(title, about, reasons, talk, rule):
    score = sum(n for n, _ in reasons)
    return {"title": tr(title), "about": tr(about), "level": level(score), "reasons": _lines(reasons),
            "talk": tr(talk), "rule": tr(rule)}


def perspectives(bride, groom, kootas):
    k = {x["name"]: x for x in kootas}
    moons = _sign(bride, "Moon"), _sign(groom, "Moon")
    lagnas = bride["ascendant"]["sign"], groom["ascendant"]["sign"]
    signs_rule = "Judged from how far apart the two signs are and whether their lords are friends."
    house_rule = "Judged from that house in each chart: its points, its lord and the planets in or looking at it. The Life areas tab of a single kundli shows every point."
    cards = []

    emotional = _sign_link(tr("Moon signs"), *moons)
    if k["Gana"]["points"] >= 5:
        emotional.append((1, tr("Their temperaments (Gana) suit each other.")))
    elif k["Gana"]["points"] == 0:
        emotional.append((-1, tr("Their temperaments (Gana) differ sharply.")))
    cards.append(_card("Feelings and emotional bond", "Whether you feel at ease and understood with each other.",
                       emotional, "When one of you is upset, what helps and what makes it worse?", signs_rule))
    cards.append(_card("Personality and daily life", "How your outward natures and habits fit under one roof.",
                       _sign_link(tr("Rising signs (Lagna)"), *lagnas),
                       "What does an ordinary weekday and a free Sunday look like for each of you?", signs_rule))
    cards.append(_card("Talking and understanding", "How you think, argue and explain things.",
                       _sign_link(tr("Mercury signs"), _sign(bride, "Mercury"), _sign(groom, "Mercury")),
                       "How do you settle a disagreement so that both feel heard?", signs_rule))

    love = _sign_link(tr("Venus signs"), _sign(bride, "Venus"), _sign(groom, "Venus"))
    if k["Yoni"]["points"] >= 3:
        love.append((1, tr("Their Yoni animals are comfortable together.")))
    elif k["Yoni"]["points"] <= 1:
        love.append((-1, tr("Their Yoni animals are not naturally comfortable.")))
    for a, b, text in ((bride, groom, "The bride's Venus and the groom's Mars are together or facing: strong attraction."),
                       (groom, bride, "The groom's Venus and the bride's Mars are together or facing: strong attraction.")):
        if (_sign(a, "Venus") - _sign(b, "Mars")) % 6 == 0:
            love.append((1, tr(text)))
    cards.append(_card("Love and attraction", "Romance, affection and physical closeness.", love,
                       "How does each of you like to show and receive affection?",
                       "Judged from the two Venus signs, the Yoni score and any Venus–Mars link between the charts."))

    cards.append(_card("Marriage promise in each chart", "How steady the house of marriage is for each person on their own.",
                       _both_houses(bride, groom, 7), AREAS[7][2], house_rule))

    d9 = [chart["charts"][5] for chart in (bride, groom)]
    nav = _sign_link(tr("Navamsha rising signs"), d9[0]["asc"], d9[1]["asc"])
    for who, chart in (("Bride", d9[0]), ("Groom", d9[1])):
        venus = chart["planets"]["Venus"]
        if venus in (1, 6, 11):
            nav.append((1, tr("{who}: Venus is strong in the Navamsha.", who=who)))
        elif venus == 5:
            nav.append((-1, tr("{who}: Venus is weak in the Navamsha.", who=who)))
    cards.append(_card("Navamsha (D9): the deeper marriage chart", "Tradition reads this chart for how a marriage matures over time.",
                       nav, "What would you want your marriage to feel like after ten years?",
                       "Judged from the two Navamsha rising signs and the strength of Venus in each."))

    for title, about, houses, talk in (
            ("Home and family life", "Peace at home, property and relations with parents.", (4,), AREAS[4][2]),
            ("Money together", "Saving, earning and family finances.", (2, 11), AREAS[2][2]),
            ("Children", "Children and how you might raise them.", (5,), AREAS[5][2]),
            ("Work and ambition", "Careers and public life.", (10,), AREAS[10][2])):
        reasons = [r for h in houses for r in _both_houses(bride, groom, h)]
        if title == "Children" and k["Nadi"]["points"] == 0:
            reasons.append((-1, tr("Nadi dosha is present, which tradition links with health and children.")))
        cards.append(_card(title, about, reasons, talk, house_rule))
    return cards


def connections(bride, groom):
    """Notable cross-links between the two charts."""
    out = []
    for who, other, a, b in (("Bride", "Groom", bride, groom), ("Groom", "Bride", groom, bride)):
        seventh = (b["ascendant"]["sign"] + 6) % 12
        if _sign(a, "Moon") == seventh:
            out.append(tr("{who}'s Moon falls in {other}'s house of marriage.", who=who, other=other))
        if a["ascendant"]["sign"] == seventh:
            out.append(tr("{who}'s rising sign is {other}'s house of marriage.", who=who, other=other))
        if _sign(a, "Moon") == b["ascendant"]["sign"]:
            out.append(tr("{who}'s Moon sits on {other}'s rising sign.", who=who, other=other))
        lord = SIGN_LORDS[seventh]
        if lord in (SIGN_LORDS[a["ascendant"]["sign"]], SIGN_LORDS[_sign(a, "Moon")]):
            out.append(tr("{other}'s marriage lord {p} also rules {who}'s rising or Moon sign.", other=other, p=lord, who=who))
    return out


def papa_samyam(bride, groom):
    """Count of harsh planets in marriage-sensitive houses from Lagna, Moon and Venus."""
    def count(chart):
        refs = (chart["ascendant"]["sign"], _sign(chart, "Moon"), _sign(chart, "Venus"))
        return sum((_sign(chart, p) - r) % 12 + 1 in (1, 2, 4, 7, 8, 12)
                   for p in ("Sun", "Mars", "Saturn", "Rahu") for r in refs)
    a, b = count(bride), count(groom)
    balanced = abs(a - b) <= 2
    text = tr("The two charts carry a similar load of harsh-planet placements." if balanced else
              "One chart carries clearly more harsh-planet placements than the other.")
    return {"bride": a, "groom": b, "balanced": balanced, "text": text}


def _running(chart, when):
    for maha in chart["reading"]["history"]:
        for sub in maha["sub"]:
            if sub["start"] <= when < sub["end"]:
                return {"maha": maha["lord"], "sub": sub["lord"], "tone": sub["tone"]}
    return None


def timeline(bride, groom, first_year, years=10):
    """Where each partner stands in the middle of each coming year."""
    out = []
    for year in range(first_year, first_year + years):
        when = f"{year}-07-01T00:00"
        row = {"year": year}
        for role, chart in (("bride", bride), ("groom", groom)):
            row[role] = _running(chart, when)
            row[role + "_sade"] = any(s["type"] == "Sade Sati" and s["start"] <= when < s["end"] for s in chart["saturn"])
        tones = [row[r]["tone"] for r in ("bride", "groom") if row[r]]
        hard = tones.count("testing") + row["bride_sade"] + row["groom_sade"]
        row["level"] = "care" if hard >= 2 else "good" if hard == 0 and "supportive" in tones else "mixed"
        out.append(row)
    return out


def dasha_sandhi(bride, groom, first_year, years=20):
    """Main periods of both partners changing within a year of each other."""
    def changes(chart):
        return [m["start"] for m in chart["reading"]["history"][1:]
                if first_year <= int(m["start"][:4]) < first_year + years]
    month = lambda s: int(s[:4]) * 12 + int(s[5:7])
    return [{"bride": a, "groom": b} for a in changes(bride) for b in changes(groom)
            if abs(month(a) - month(b)) <= 12]


KOOTA_MEANING = {
    "Varna": ("Your outlooks sit comfortably together.", "", "Your basic attitudes differ; respect for each other's way of thinking matters."),
    "Vashya": ("You can easily influence and accommodate each other.", "Some give and take comes naturally, some takes effort.", "Neither yields easily; decide early how joint decisions are made."),
    "Tara": ("The birth stars support each other's well-being.", "One direction is supportive and the other is not.", "Tradition reads the birth stars as unhelpful to each other."),
    "Yoni": ("Physical and intimate comfort is read as natural.", "Closeness is workable and grows with understanding.", "Intimacy may need patience and open talk."),
    "Graha Maitri": ("You are likely to think alike and be good friends.", "Friendship is possible with some effort.", "You may see the world quite differently."),
    "Gana": ("Your temperaments match well.", "Temperaments differ a little.", "Temperaments clash; watch how anger is handled."),
    "Bhakoot": ("Good for affection and family prosperity.", "", "Tradition reads strain in emotions or money."),
    "Nadi": ("No Nadi dosha: read as good for health and children.", "", "Same Nadi: tradition's most serious objection, linked with health and children."),
}


def explain_koota(koota):
    high, middle, low = KOOTA_MEANING[koota["name"]]
    share = koota["points"] / koota["max"]
    return tr(high if share >= 0.75 else middle if share >= 0.3 and middle else low)


def dosha_board(bride, groom, result):
    k = {x["name"]: x for x in result["kootas"]}
    extra = {x["name"]: x for x in result["extra"]}
    free = "Customary and free: prayer, charity, and an honest family discussion."
    board = []

    def add(name, present, meaning, suggestion, eased=False):
        board.append({"name": name, "present": present, "eased": present and eased,
                      "meaning": tr(meaning) if present else tr("Not found in this match."), "suggestion": tr(suggestion) if present else ""})

    add("Nadi dosha", k["Nadi"]["points"] == 0, "Both birth stars share the same Nadi.",
        "Ask a knowledgeable astrologer about exceptions. A pre-marriage health check is sensible for any couple.",
        bool(k["Nadi"]["cancellations"]))
    add("Bhakoot dosha", k["Bhakoot"]["points"] == 0, "The two Moon signs are 2/12, 5/9 or 6/8 apart.",
        "Agree openly on money and family duties.", bool(k["Bhakoot"]["cancellations"]))
    add("Gana dosha", k["Gana"]["points"] <= 1, "The two temperaments are far apart.",
        "Agree on how to cool down before arguing.", bool(k["Gana"]["cancellations"]))
    add("Manglik mismatch", not result["manglik"]["balanced"], "Only one partner is Manglik.", free,
        bool(result["manglik"]["bride"]["notes"] or result["manglik"]["groom"]["notes"]))
    add("Rajju dosha", not extra["Rajju"]["good"], "Both birth stars are in the same Rajju group.", free)
    add("Vedha dosha", not extra["Vedha"]["good"], "The two birth stars obstruct each other.", free)
    add("Kaal Sarp Yoga", bride["doshas"][1]["present"] or groom["doshas"][1]["present"],
        "All planets on one side of Rahu and Ketu in at least one chart.", free)
    return board
