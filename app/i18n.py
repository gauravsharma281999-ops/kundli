"""Hindi support. English sentences are the dictionary keys (static/hi.json).

`tr` translates a template and any string arguments (planet and sign names). The
language is held per request. Missing keys are recorded so tests can find them.
"""
import contextvars
import json
from pathlib import Path

LANG = contextvars.ContextVar("lang", default="en")
_PATH = Path(__file__).resolve().parent.parent / "static" / "hi.json"
HI = json.loads(_PATH.read_text(encoding="utf-8"))
MISSING = set()
HINDI_SYLLABLES = [row.split() for row in (
    "चू चे चो ला,ली लू ले लो,अ ई उ ए,ओ वा वी वू,वे वो का की,कु घ ङ छ,के को हा ही,हू हे हो डा,डी डू डे डो,"
    "मा मी मू मे,मो टा टी टू,टे टो पा पी,पू ष ण ठ,पे पो रा री,रू रे रो ता,ती तू ते तो,ना नी नू ने,नो या यी यू,"
    "ये यो भा भी,भू धा फा ढा,भे भो जा जी,खी खू खे खो,गा गी गू गे,गो सा सी सू,से सो दा दी,दू थ झ ञ,दे दो चा ची").split(",")]


def is_hindi():
    return LANG.get() == "hi"


def _lookup(text):
    if text not in HI:
        if any(c.isascii() and c.isalpha() for c in text):
            MISSING.add(text)
        return text
    return HI[text]


def tr(text, **values):
    if is_hindi():
        text = _lookup(text)
        values = {k: _lookup(v) if isinstance(v, str) and k != "raw" else v for k, v in values.items()}
    return text.format(**values) if values else text


def names(items):
    return ", ".join(tr(x) for x in items)


_HINDI_ORDINALS = ["पहले", "दूसरे", "तीसरे", "चौथे", "पाँचवें", "छठे", "सातवें", "आठवें",
                   "नौवें", "दसवें", "ग्यारहवें", "बारहवें"]


def ordinal(n):
    if is_hindi():
        return _HINDI_ORDINALS[n - 1]
    return f"{n}{'th' if 10 < n % 100 < 14 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
