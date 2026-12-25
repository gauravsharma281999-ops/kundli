"""Bhinna and Sarva Ashtakavarga (Parashara)."""
from .constants import SEVEN

CONTRIBUTORS = SEVEN + ["Lagna"]

# For each planet: benefic houses counted from Sun, Moon, Mars, Mercury, Jupiter,
# Venus, Saturn, Lagna.
_T = {
    "Sun": ["1 2 4 7 8 9 10 11", "3 6 10 11", "1 2 4 7 8 9 10 11", "3 5 6 9 10 11 12",
            "5 6 9 11", "6 7 12", "1 2 4 7 8 9 10 11", "3 4 6 10 11 12"],
    "Moon": ["3 6 7 8 10 11", "1 3 6 7 10 11", "2 3 5 6 9 10 11", "1 3 4 5 7 8 10 11",
             "1 4 7 8 10 11 12", "3 4 5 7 9 10 11", "3 5 6 11", "3 6 10 11"],
    "Mars": ["3 5 6 10 11", "3 6 11", "1 2 4 7 8 10 11", "3 5 6 11",
             "6 10 11 12", "6 8 11 12", "1 4 7 8 9 10 11", "1 3 6 10 11"],
    "Mercury": ["5 6 9 11 12", "2 4 6 8 10 11", "1 2 4 7 8 9 10 11", "1 3 5 6 9 10 11 12",
                "6 8 11 12", "1 2 3 4 5 8 9 11", "1 2 4 7 8 9 10 11", "1 2 4 6 8 10 11"],
    "Jupiter": ["1 2 3 4 7 8 9 10 11", "2 5 7 9 11", "1 2 4 7 8 10 11", "1 2 4 5 6 9 10 11",
                "1 2 3 4 7 8 10 11", "2 5 6 9 10 11", "3 5 6 12", "1 2 4 5 6 7 9 10 11"],
    "Venus": ["8 11 12", "1 2 3 4 5 8 9 11 12", "3 5 6 9 11 12", "3 5 6 9 11",
              "5 8 9 10 11", "1 2 3 4 5 8 9 10 11", "3 4 5 8 9 10 11", "1 2 3 4 5 8 9 11"],
    "Saturn": ["1 2 4 7 8 10 11", "3 6 11", "3 5 6 10 11 12", "6 8 9 10 11 12",
               "5 6 11 12", "6 11 12", "3 5 6 11", "1 3 4 6 10 11"],
}
TABLES = {p: [[int(x) for x in row.split()] for row in rows] for p, rows in _T.items()}


def compute(signs):
    """signs: {planet or 'Lagna': sign index}. Returns bhinna (per sign) and sarva."""
    bhinna = {}
    for planet, rows in TABLES.items():
        pts = [0] * 12
        for contributor, houses in zip(CONTRIBUTORS, rows):
            for h in houses:
                pts[(signs[contributor] + h - 1) % 12] += 1
        bhinna[planet] = pts
    sarva = [sum(bhinna[p][i] for p in bhinna) for i in range(12)]
    return {"bhinna": bhinna, "sarva": sarva}
