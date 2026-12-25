"""The sixteen divisional charts (Shodashavarga), Parashari rules."""

VARGAS = [
    (1, "Rashi", "Body and life as a whole"),
    (2, "Hora", "Wealth"),
    (3, "Drekkana", "Siblings and courage"),
    (4, "Chaturthamsha", "Property and fortune"),
    (7, "Saptamsha", "Children"),
    (9, "Navamsha", "Marriage, dharma, inner strength"),
    (10, "Dashamsha", "Career and status"),
    (12, "Dwadashamsha", "Parents"),
    (16, "Shodashamsha", "Vehicles and comforts"),
    (20, "Vimshamsha", "Spiritual practice"),
    (24, "Chaturvimshamsha", "Education and learning"),
    (27, "Saptavimshamsha", "Strengths and weaknesses"),
    (30, "Trimshamsha", "Misfortunes"),
    (40, "Khavedamsha", "Maternal legacy"),
    (45, "Akshavedamsha", "Paternal legacy"),
    (60, "Shashtiamsha", "Past karma (needs a very exact birth time)"),
]


def varga_sign(lon, n):
    """Sign (0-11) occupied in the D-n chart by a sidereal longitude."""
    lon %= 360
    s = int(lon // 30)
    d = lon - 30 * s
    odd = s % 2 == 0          # Aries (index 0) is an odd sign
    modality = s % 3          # 0 movable, 1 fixed, 2 dual
    if n == 30:
        if odd:
            table = [(5, 0), (10, 10), (18, 8), (25, 2), (30, 6)]
        else:
            table = [(5, 1), (12, 5), (20, 11), (25, 9), (30, 7)]
        return next(sign for end, sign in table if d < end)
    p = int(d * n / 30)
    if n == 1:
        return s
    if n == 2:
        return 4 if (odd == (p == 0)) else 3
    if n == 3:
        return (s + 4 * p) % 12
    if n == 4:
        return (s + 3 * p) % 12
    if n == 7:
        return (s + (0 if odd else 6) + p) % 12
    if n == 9:
        return (s * 9 + p) % 12
    if n == 10:
        return (s + (0 if odd else 8) + p) % 12
    if n == 12:
        return (s + p) % 12
    if n == 16 or n == 45:
        return ([0, 4, 8][modality] + p) % 12
    if n == 20:
        return ([0, 8, 4][modality] + p) % 12
    if n == 24:
        return ((4 if odd else 3) + p) % 12
    if n == 27:
        return (s * 27 + p) % 12
    if n == 40:
        return ((0 if odd else 6) + p) % 12
    if n == 60:
        return (s + p) % 12
    raise ValueError(f"unsupported varga D{n}")
