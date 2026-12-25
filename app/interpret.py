"""Plain-language readings composed from traditional significations.

These are interpretive traditions, not calculations, and are worded as such.
"""
from datetime import timedelta

from .constants import SIGNS
from .i18n import is_hindi, ordinal, tr

LAGNA = [
    "Direct, energetic and quick to act. You like to lead and dislike waiting; patience is your growth area.",
    "Steady, practical and fond of comfort and beauty. Reliable and persistent, sometimes slow to change.",
    "Curious, verbal and adaptable. You learn fast and juggle many interests; depth takes deliberate effort.",
    "Sensitive, protective and intuitive. Home and family matter greatly, and moods can colour decisions.",
    "Confident, generous and dignified. You want to matter and to be seen; pride needs watching.",
    "Analytical, careful and service-minded. A sharp eye for detail that can turn into worry or criticism.",
    "Diplomatic, fair and relationship-oriented. You weigh every side, sometimes at the cost of deciding.",
    "Intense, private and resilient. You go deep, keep your counsel and recover strongly from setbacks.",
    "Optimistic, principled and freedom-loving. Drawn to meaning, teaching and distant places.",
    "Disciplined, ambitious and patient. You take responsibility early and tend to improve with age.",
    "Independent, humane and unconventional. You think in systems and groups, and can seem detached.",
    "Compassionate, imaginative and spiritual. Very receptive; clear boundaries help you.",
]

MOON_NAKSHATRA = [
    "quick, pioneering, with a healer's instinct", "intense and capable of bearing great responsibility",
    "sharp, purifying and frank", "charming, creative and growth-loving", "searching, curious and gentle",
    "transformative and deeply analytical, often growing through storms", "optimistic, able to begin again",
    "nurturing, dependable and dharmic", "penetrating, strategic and perceptive", "regal, tied to ancestry and honour",
    "warm, artistic and pleasure-loving", "helpful, loyal and contract-keeping", "skilful with the hands, witty and resourceful",
    "a designer's eye, brilliant and distinctive", "independent, flexible and business-minded",
    "goal-driven and determined", "devoted, friendly and able to thrive far from home",
    "protective, senior-minded and intense", "a root-seeker who questions everything", "invincible in spirit and persuasive",
    "principled, with lasting achievements", "a listener and learner who values reputation",
    "rhythmic, ambitious and generous", "private, scientific and healing", "idealistic and intense",
    "deep, calm and wise", "kind, protective of travellers and imaginative",
]

HOUSE_THEME = [
    "self, body and temperament", "money, family and speech", "courage, siblings and own effort",
    "home, mother, property and peace of mind", "children, creativity, study and past merit",
    "health, debts, competition and service", "marriage and partnerships", "longevity, sudden change and hidden things",
    "fortune, father, teachers and higher learning", "career, status and public action",
    "income, networks and fulfilment of wishes", "expenses, foreign lands, rest and release",
]

PLANET_HOUSE = {
    "Sun": ["strong will and visible presence; watch ego", "earnings through authority; forthright speech",
            "bold, self-made and competitive", "restlessness at home; drive to own property", "keen intelligence; high hopes around children",
            "defeats rivals; good stamina for service", "partner is strong-willed; friction over pride", "interest in the hidden; care for vitality",
            "principled, with a complex bond with the father", "a powerful placement for authority and recognition",
            "gains through influential people and government", "work far from home; need for solitude"],
    "Moon": ["expressive, changeable and likeable", "fluctuating but recurring wealth; sweet speech", "enterprising mind, fond of short travel",
             "emotional comfort and attachment to mother and home", "imaginative, affectionate with children", "sensitive health and worries; service to others",
             "seeks an emotionally close partnership", "deep, private emotions; intuition", "faithful, fortunate, fond of pilgrimage",
             "public-facing work with changes of direction", "many friends and steady gains", "vivid inner life; foreign links and restful retreat"],
    "Mars": ["energetic, courageous, sometimes impatient", "frank or sharp speech; money earned by effort", "great courage and initiative",
             "property matters are active; home can be heated", "quick, competitive intellect", "excellent for overcoming enemies and debt",
             "passionate and sometimes combative partnership", "sudden events; take care with accidents", "crusading beliefs; friction with teachers",
             "drive for command, engineering or action-based careers", "strong gains through enterprise", "spending runs high; energy goes into distant places"],
    "Mercury": ["youthful, quick-witted and talkative", "skilled speech and money sense", "writing, media and clever initiative",
                "a studious home and many interests", "sharp learning, advisory ability", "analytical in disputes; watch nerves",
                "a partner who is a friend and talks things through", "research mind, interest in the occult or finance",
                "scholarly and philosophical", "success through communication, trade or analysis", "gains from networks and business",
                "private thinking, foreign communication, scattered spending"],
    "Jupiter": ["wise, optimistic and protected", "prosperity, learned speech and family support", "measured courage; guidance to siblings",
                "contentment, good home and education", "very favourable for children, wisdom and counsel", "overcomes obstacles through service; watch weight and liver",
                "a supportive, principled partner", "long life and interest in deeper knowledge", "one of the most fortunate placements: faith and good teachers",
                "respected, ethical career", "large gains and helpful friends", "charitable, spiritually inclined, spends on good causes"],
    "Venus": ["attractive, refined and sociable", "comfort, good food, artistic speech and wealth", "creative skills and pleasant siblings",
              "vehicles, comforts and a beautiful home", "romance and artistic talent", "relationship or health strains from indulgence",
              "strong desire for partnership and harmony", "gains through partner; secret attachments", "fortune through art, travel and grace",
              "career in arts, design, luxury or diplomacy", "abundant gains and social pleasures", "enjoys private comforts; spends on pleasure"],
    "Saturn": ["serious, cautious and enduring; a slow start", "careful with money; reserved speech", "persistent effort pays off",
               "responsibilities at home; property comes late", "delays around children or study; deep thinking", "very good for defeating opposition through discipline",
               "a mature or delayed marriage that asks for commitment", "long life with periods of hardship", "traditional, tested faith",
               "steady climb to responsibility through hard work", "lasting gains that build with time", "solitude, expenses and work far from home"],
    "Rahu": ["unusual, ambitious persona", "hunger for wealth; unconventional family matters", "daring and media-savvy", "restlessness at home; foreign property",
             "unconventional ideas about romance and study", "strong against competitors", "partner from a different background", "sudden upheavals and research interests",
             "unorthodox beliefs, foreign teachers", "intense career ambition and sudden rises", "large, unexpected gains", "foreign residence and vivid dreams"],
    "Ketu": ["introspective, hard to read, spiritual", "detached from family wealth; terse speech", "quiet courage", "distance from the birthplace or a need for inner peace",
             "intuitive intelligence", "good at defeating illness and rivals", "detachment in partnership; needs conscious attention", "mystical bent; sudden insight",
             "seeks truth beyond ritual", "changes of career or work behind the scenes", "modest wants, occasional windfalls", "strongly associated with spiritual release"],
}

MAHA_THEME = {
    "Sun": "identity, authority, father and recognition", "Moon": "emotions, home, mother, travel and the public",
    "Mars": "action, property, siblings, competition and courage", "Mercury": "study, business, communication and skill",
    "Jupiter": "growth, learning, children, faith and good counsel", "Venus": "relationships, comfort, art, vehicles and pleasure",
    "Saturn": "duty, hard work, delay, endurance and lasting results", "Rahu": "ambition, the unfamiliar, foreign links and sudden turns",
    "Ketu": "letting go, introspection, breaks with the past and spiritual seeking",
}

GOOD = {"Exalted", "Moolatrikona", "Own sign", "Great friend", "Friend"}
BAD = {"Debilitated", "Enemy", "Great enemy"}


def _lord_houses(chart, planet):
    return [h["house"] for h in chart["houses"] if h["lord"] == planet]


def _tone(chart, planet):
    """A rough supportive/testing weighting from dignity, house and lordship."""
    p = next(x for x in chart["planets"] if x["name"] == planet)
    score = 0
    score += 2 if p["dignity"] in ("Exalted", "Moolatrikona", "Own sign") else 1 if p["dignity"] in GOOD else 0
    score -= 2 if p["dignity"] == "Debilitated" else 1 if p["dignity"] in BAD else 0
    score += 1 if p["house"] in (1, 4, 5, 7, 9, 10, 11) else -1 if p["house"] in (6, 8, 12) else 0
    ruled = _lord_houses(chart, planet)
    score += 1 if set(ruled) & {1, 5, 9} else 0
    score -= 1 if set(ruled) & {6, 8, 12} and not set(ruled) & {1, 5, 9} else 0
    score -= 1 if p["combust"] else 0
    return "supportive" if score >= 2 else "testing" if score <= -1 else "mixed"


def _period_text(chart, planet):
    p = next(x for x in chart["planets"] if x["name"] == planet)
    ruled = _lord_houses(chart, planet)
    theme = lambda h: tr("the {n} ({theme})", n=ordinal(h), theme=HOUSE_THEME[h - 1])
    sits = tr("{planet} sits in your {n} house ({theme})", planet=planet, n=ordinal(p["house"]),
              theme=HOUSE_THEME[p["house"] - 1])
    if ruled:
        sits += tr(" and rules {raw}", raw=tr(" and ").join(theme(h) for h in ruled))
    sits += tr(", so those areas tend to come to the front.")
    parts = [tr("Themes of {theme}.", theme=MAHA_THEME[planet]), sits]
    if p["dignity"]:
        label = tr(p["dignity"])
        parts.append(tr("Dignity: {raw}.", raw=label if is_hindi() else label.lower()))
    return " ".join(parts)


def _age(birth, when):
    return max(0, int((when - birth) / timedelta(days=365.25)))


def _sentence(text):
    return text[0].upper() + text[1:] + ("" if is_hindi() else ".")


def reading(chart, birth, now):
    asc = chart["ascendant"]
    moon = next(p for p in chart["planets"] if p["name"] == "Moon")
    sun = next(p for p in chart["planets"] if p["name"] == "Sun")
    drive = tr(LAGNA[sun["sign"]]).split("।" if is_hindi() else ".")[0]
    drive = drive + "।" if is_hindi() else drive.lower() + "."
    nature = [
        {"title": tr("{sign} ascendant (Lagna)", sign=asc["sign_name"]), "text": tr(LAGNA[asc["sign"]])},
        {"title": tr("Moon in {sign} (Rashi)", sign=moon["sign_name"]),
         "text": tr("Your emotional nature: {raw}", raw=tr(LAGNA[moon["sign"]])), "plain": tr(LAGNA[moon["sign"]])},
        {"title": tr("Birth star: {star}, pada {pada}", star=moon["nakshatra"], pada=moon["pada"]),
         "text": tr("Traditionally described as {what}.", what=MOON_NAKSHATRA[int(moon["lon"] // (360 / 27))])},
        {"title": tr("Sun in {sign}", sign=sun["sign_name"]),
         "text": tr("Core drive follows {sign}: {raw}", sign=SIGNS[sun["sign"]], raw=drive),
         "plain": tr("You are {raw}", raw=drive)},
    ]
    placements = []
    for p in chart["planets"]:
        extra = []
        if p["dignity"] in ("Exalted", "Moolatrikona", "Own sign"):
            extra.append(tr("Its dignity strengthens the better side of this."))
        if p["dignity"] == "Debilitated":
            extra.append(tr("Being debilitated, it asks for more effort here."))
        if p["retro"]:
            extra.append(tr("Retrograde: results turn inward or come on the second attempt."))
        if p["combust"]:
            extra.append(tr("Combust: its significations can be overshadowed."))
        placements.append({"title": tr("{p} in house {h} ({sign})", p=p["name"], h=p["house"], sign=p["sign_name"]),
                           "text": " ".join([_sentence(tr(PLANET_HOUSE[p["name"]][p["house"] - 1]))] + extra)})

    history = []
    for maha in chart["vimshottari"]["periods"]:
        if maha["start"] > birth + timedelta(days=100 * 365.25):
            break
        state = "past" if maha["end"] <= now else "current" if maha["start"] <= now else "future"
        subs = [{"lord": s["lord"], "start": s["start"], "end": s["end"],
                 "tone": _tone(chart, s["lord"]),
                 "themes": tr(MAHA_THEME[s["lord"]]),
                 "state": "past" if s["end"] <= now else "current" if s["start"] <= now else "future"}
                for s in maha["sub"]]
        history.append({"lord": maha["lord"], "start": maha["start"], "end": maha["end"], "state": state,
                        "ages": f"{_age(birth, maha['start'])}–{_age(birth, maha['end'])}",
                        "tone": _tone(chart, maha["lord"]), "text": _period_text(chart, maha["lord"]),
                        "sub": subs})
    return {"nature": nature, "placements": placements, "history": history}
