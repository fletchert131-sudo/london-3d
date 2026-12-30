"""Praed Street interiors. Call furnish(f, w, kind); metres, x inward, z up."""

import math
from random import Random

from lettering import letters

DARK, OAK, WALNUT, CREAM, JADE, STEEL, BRASS, RED, INK, PAPER, HONEY, GLOW, CLAY, MINT, COCOA = range(
    200, 215
)

RICH = (RED, INK, HONEY, JADE, CLAY, BRASS, CREAM)
CUP = [(0, 0), (0, 3.2), (9, 4.4), (9, 3.8), (2, 2.8)]


def kit(f, x, y, z, s=1):
    """Block, turning and rod helpers in scaled centimetres about one object."""
    s /= 100

    def b(X, Y, Z, l, w, h, m):
        f.block(x + X * s, y + Y * s, z + Z * s, l * s, w * s, h * s, m)

    def t(p, m, n=8, X=0, Y=0):
        f.lathe(x + X * s, y + Y * s, [(z + a * s, max(r * s, 0.0005)) for a, r in p], m, n)

    def r(p, q, d, m):
        f.rail(*[(x + v[0] * s, y + v[1] * s, z + v[2] * s) for v in (p, q)], d * s, m)

    return b, t, r


def spread(n, a, b):
    return [a + (b - a) * (i + 0.5) / n for i in range(n)]


def ball(r, z, k=4):
    return [(z + r - r * math.cos(math.pi * i / k), r * math.sin(math.pi * i / k)) for i in range(k + 1)]


def fronts(w):
    """Side sign, centre and width of the window zones flanking the door."""
    q = w / 2 - 0.8
    return [(s, s * (0.7 + q / 2), q) for s in (-1, 1)]


def wall(f, w, s, x):
    return f.child(x, s * (w / 2 - 0.05), s * math.pi / 2)


# Shared joinery and lighting
def bay(f, w, h, n, d, m, back):
    """Shelving with its back at local x=0, open toward -x; returns shelf tops."""
    f.block(-0.015, 0, 0, 0.03, w, h, back)
    x, l = -d / 2 - 0.015, d - 0.03
    for s in (-1, 1):
        f.block(x, s * (w / 2 - 0.02), 0, l, 0.04, h, m)
    zs = [0.12 + (h - 0.2) * i / n for i in range(n)]
    for z in zs + [h]:
        f.block(x, 0, z - 0.04, l, w - 0.08, 0.04, m)
        if z > 0.12:
            f.block(-d + 0.05, 0, z - 0.052, 0.02, w - 0.12, 0.012, GLOW)
    return zs


def counter(f, x, y, w, m, top, n):
    f.block(x, y, 0, 0.5, w - 0.08, 0.1, DARK)
    f.block(x, y, 0.1, 0.56, w - 0.04, 0.82, m)
    f.block(x, y, 0.92, 0.66, w, 0.05, top)
    for q in spread(n, y - w / 2 + 0.03, y + w / 2 - 0.03):
        f.block(x - 0.29, q, 0.14, 0.02, 0.035, 0.74, m)


def swing(f, y, w, z, m):
    f.block(0.4, y, z - 0.02, 0.22, w, 0.02, m)
    f.block(0.4, y, z - 0.032, 0.02, w - 0.1, 0.012, GLOW)
    for s in (-1, 1):
        e = y + s * (w / 2 - 0.02)
        f.rail((0.4, e, z), (0.4, e, 2.92), 0.01, BRASS)


def pendant(f, x, y, z, m):
    f.rail((x, y, z + 0.2), (x, y, 2.92), 0.012, DARK)
    _, t, _ = kit(f, x, y, z)
    t([(0, 14), (10, 11), (20, 2)], m, 10)
    t(ball(4.5, 1), GLOW, 6)


def track(f, w, x):
    h = w / 2 - 0.3
    f.rail((x, -h, 2.86), (x, h, 2.86), 0.025, DARK)
    for y in spread(4, -h, h):
        f.block(x, y, 2.872, 0.05, 0.05, 0.048, DARK)
        kit(f, x, y, 2.7)[1]([(0, 0), (0, 4), (14.7, 4), (14.7, 0)], DARK, 6)
        f.block(x, y, 2.69, 0.05, 0.05, 0.01, GLOW)


def pedestal(f, x, y, r, z, m):
    kit(f, x, y, 0)[1](
        [(0, 0), (0, r * 0.8), (2, r * 0.8), (4, 2.5), (z - 5, 2.5), (z - 4, r), (z, r), (z, 0)], m, 10
    )


def till(f, x, y):
    b, _, _ = kit(f, x, y, 0.97)
    b(0, 0, 0, 16, 16, 2, DARK)
    b(0, 0, 2, 3, 3, 16, STEEL)
    b(2.5, 0, 12, 2, 30, 20, DARK)


# Merchandise
def stack(f, x, y, z, i=0):
    p = [(0, 0), (0, 2.8), (10, 4)]
    for k in (12, 14, 16):
        p += [(k - 1.5, 3.6), (k, 4)]
    kit(f, x, y, z, 1.2)[1](p + [(16, 0)], (PAPER, MINT)[i % 2])


def pouch(f, x, y, z, i=0):
    b, _, _ = kit(f, x, y, z, 1.1)
    b(0, 0, 0, 7, 11, 18, (JADE, CREAM, COCOA)[i % 3])
    b(0, 0, 18, 2, 11, 3, BRASS)


def plant(f, x, y, z):
    _, t, r = kit(f, x, y, z)
    t([(0, 0), (0, 5), (11, 7), (11, 0)], CLAY)
    for i in range(8):
        a = i * 2.4
        r((0, 0, 11), (13 * math.cos(a), 13 * math.sin(a), 24 + i * 2), 1.6, JADE)


def gift(f, x, y, z, i, s=1.6):
    b, t, r = kit(f, x, y, z, s)
    k, c = i % 7, RICH[(i * 3 + i // 7) % 7]
    if k == 0:  # telephone box
        b(0, 0, 0, 8, 8, 1, DARK)
        b(0, 0, 1, 7, 7, 14, RED)
        b(-3.6, 0, 3, 0.2, 5, 9, PAPER)
        b(-3.8, 0, 3, 0.2, 0.5, 9, RED)
        b(0, 0, 15, 8, 8, 1.5, RED)
    elif k == 1:  # mug
        t(CUP, c, 6)
        for p, q in (((0, 4, 7.5), (0, 7, 7.5)), ((0, 7, 7.5), (0, 7, 3)), ((0, 7, 3), (0, 3.5, 3))):
            r(p, q, 0.9, c)
    elif k == 2:  # clock tower
        b(0, 0, 0, 6, 6, 13, HONEY)
        b(0, 0, 13, 7, 7, 5, CREAM)
        b(-3.6, 0, 14, 0.2, 3, 3, INK)
        t([(18, 4.5), (24, 0)], JADE, 4)
    elif k == 3:  # teapot
        t([(0, 0), (0, 3), (3, 5), (7, 4), (9, 1), (10, 1), (11, 0)], c, 6)
        r((0, 4, 4), (0, 8, 8), 1.4, c)
        r((0, -4, 7), (0, -7, 6), 1, c)
        r((0, -7, 6), (0, -4, 2.5), 1, c)
    elif k == 4:  # teddy bear
        t(ball(4, 1, 3), COCOA, 6)
        t(ball(3, 8.5, 3), COCOA, 6)
        for e in (-1, 1):
            b(0, e * 2.3, 13, 1.2, 2, 2, COCOA)
            b(-3.5, e * 2.2, 0, 5, 2.2, 2.2, HONEY)
    elif k == 5:  # tea caddy
        b(0, 0, 0, 8, 11, 8, c)
        b(0, 0, 8, 8.6, 11.6, 1.5, BRASS)
        b(-4.1, 0, 2, 0.2, 7, 4, CREAM)
    else:  # snow globe
        t([(0, 0), (0, 5), (3, 4), (3, 0)], WALNUT, 6)
        t(ball(4.5, 2.8), MINT, 6)


def jar(f, x, y, z, i):
    b, t, _ = kit(f, x, y, z, 1.2)
    t([(0, 0), (0, 5), (11, 5.5), (13, 4)], (RED, HONEY, CLAY, JADE, COCOA)[i % 5], 6)
    b(0, 0, 13, 7, 7, 2, OAK)


def dallah(f, x, y, z):
    _, t, r = kit(f, x, y, z)
    t([(0, 0), (0, 7), (8, 9), (14, 4), (20, 5), (26, 1), (30, 0)], BRASS)
    r((0, 7, 11), (0, 14, 19), 1.6, BRASS)
    r((0, -4, 19), (0, -12, 17), 1.2, DARK)
    r((0, -12, 17), (0, -8, 7), 1.2, DARK)


def tier(f, x, y, z):
    _, t, _ = kit(f, x, y, z)
    t([(0, 0), (0, 10), (1, 10), (3, 1), (46, 1), (48, 0)], BRASS, 6)
    for k, R in enumerate((17, 13, 9)):
        Z, n = 8 + 15 * k, 8 - 2 * k
        t([(Z, 1), (Z, R), (Z + 1, R), (Z + 1, 1)], CREAM, 10)
        for j in range(n):
            a, d = math.tau * j / n, (R - 4) / 100
            f.block(
                x + d * math.cos(a),
                y + d * math.sin(a),
                z + (Z + 1) / 100,
                0.055,
                0.04,
                0.035,
                (HONEY, COCOA, JADE)[(j + k) % 3],
                a,
            )


def chair(f):
    f.block(0, 0, 0.43, 0.4, 0.4, 0.04, OAK)
    for x in (-0.17, 0.17):
        for y in (-0.17, 0.17):
            f.block(x, y, 0, 0.035, 0.035, 0.43, WALNUT)
    for y in (-0.17, 0.17):
        f.block(-0.18, y, 0.47, 0.03, 0.035, 0.4, WALNUT)
    for z in (0.58, 0.7, 0.82):
        f.block(-0.18, 0, z, 0.02, 0.305, 0.05, OAK)


def espresso(f, x, y, z):
    """Three-group machine, working side toward the street."""
    b, t, r = kit(f, x, y, z)
    b(0, 0, 4, 50, 82, 7, STEEL)
    b(10, 0, 11, 30, 82, 30, MINT)
    b(0, 0, 41, 50, 86, 8, STEEL)
    for s in (-1, 1):
        b(0, s * 42, 4, 50, 2, 37, OAK)
        for X in (-20, 20):
            b(X, s * 36, 0, 4, 4, 4, DARK)
        r((-16, s * 36, 41), (-22, s * 36, 30), 1, STEEL)
        r((-22, s * 36, 30), (-19, s * 36, 16), 1, STEEL)
        r((-23, s * 40, 49), (-23, s * 40, 53), 1, BRASS)
    r((-23, -40, 53), (-23, 40, 53), 1, BRASS)
    for Y in range(-32, 33, 8):
        b(-15, Y, 11, 18, 3, 1, DARK)
    for Y in (-25, 0, 25):
        t([(28, 0), (28, 4), (33, 5), (41, 4)], STEEL, 10, -14, Y)
        t([(24, 0), (24, 3), (28, 3.5)], DARK, 8, -14, Y)
        r((-17.5, Y, 27), (-33, Y, 25), 2.2, WALNUT)
        b(-14, Y, 22.5, 1, 4, 1.5, STEEL)
        t([(12 + a, q) for a, q in CUP], PAPER, 8, -14, Y)
        for k in (-1, 0, 1):
            b(-25.3, Y + k * 4, 44, 0.6, 2, 2, DARK if k else GLOW)
    for Y in range(-30, 31, 15):
        t([(49 + a, q) for a, q in CUP], PAPER, 6, 5, Y)


# Shop compositions
def coffee(f, w):
    h = w / 2 - 0.05
    for s, c, q in fronts(w):
        f.block(0.4, c, 0.96, 0.38, q, 0.04, OAK)
        for e in (-1, 1):
            f.block(0.4, c + e * (q / 2 - 0.04), 0, 0.3, 0.04, 0.96, JADE)
        swing(f, c, q, 1.55, OAK)
        for j, y in enumerate(spread(4, c - q / 2, c + q / 2)):
            (stack if j % 2 else pouch)(f, 0.4, y, 1.55, j)
        plant(f, 0.4, c + s * q * 0.33, 1)
        stack(f, 0.4, c - s * q * 0.08, 1)
        pouch(f, 0.4, c - s * q * 0.3, 1)
        for y in spread(2, c - q / 2, c + q / 2):
            pedestal(f, 0.97, y, 17, 70, OAK)
    g = wall(f, w, 1, 1.85)
    for k, z in enumerate(bay(g, 1, 2.15, 4, 0.3, OAK, MINT)):
        for j, y in enumerate(spread(4, -0.46, 0.46)):
            pouch(g, -0.16, y, z, j + k)
    f.block(1.85, -h + 0.22, 0, 1, 0.4, 0.42, OAK)
    f.block(1.85, -h + 0.26, 0.42, 1, 0.32, 0.08, JADE)
    f.block(1.85, -h + 0.06, 0.42, 1, 0.08, 0.5, JADE)
    pedestal(f, 1.85, -h + 0.68, 20, 68, CREAM)
    kit(f, 1.85, -h + 0.68, 0.68)[1](CUP, PAPER)
    counter(f, 2.9, 0.45, w - 1, JADE, CREAM, 18)
    counter(f, 4.43, 0, w - 0.1, JADE, CREAM, 0)
    till(f, 2.9, -h + 1.25)
    for d in (0.2, 0.35):
        stack(f, 2.9, h - d, 0.97)
    espresso(f, 4.43, 0, 0.97)
    for y in (-0.66, 0.66):  # grinders
        b, t, _ = kit(f, 4.43, y, 0.97)
        b(0, 0, 0, 20, 16, 4, STEEL)
        b(3, 0, 4, 14, 14, 26, DARK)
        b(-7, 0, 20, 6, 4, 5, STEEL)
        t([(30, 4), (34, 8), (46, 9), (46, 0)], HONEY, 8, 3)
    for y in spread(16, -h, h):
        f.block(4.76, y, 0.98, 0.02, 0.04, 0.6, MINT)
    f.block(4.64, 0, 1.62, 0.24, w - 0.1, 0.03, OAK)
    f.block(4.56, 0, 1.608, 0.02, w - 0.3, 0.012, GLOW)
    for j, y in enumerate(spread(6, -h, h)):
        (stack if j % 2 else pouch)(f, 4.64, y, 1.65, j)
    v = 2 * h / 3 - 0.1
    drinks = [
        ("COFFEE", "ESPRESSO", "FLAT WHITE", "LATTE"),
        ("MATCHA", "STRAWBERRY", "VANILLA", "ICED MATCHA"),
        ("BAKERY", "CROISSANT", "BANANA LOAF", "COOKIES"),
    ]
    for y, menu in zip(spread(3, -h, h), drinks):
        f.block(4.75, y, 2.05, 0.03, v, 0.62, WALNUT)
        f.block(4.73, y, 2.08, 0.01, v - 0.06, 0.56, DARK)
        for k, text in enumerate(menu):
            letters(
                f,
                text,
                4.717,
                y,
                2.509 - 0.115 * k,
                min(v * 0.87, len(text) * 0.064),
                0.066 if k else 0.081,
                CREAM if k else MINT,
                weight=0.141,
            )
    for y in spread(3, -h + 0.9, h):
        pendant(f, 2.9, y, 2.2, MINT)


def gifts(f, w):
    # The entrance is a bay to the left. Leave the aisle behind it open.
    for s, c, q in [(-1, -0.944, 1.932), (1, 1.702, 0.386)]:
        f.block(0.35, c, 0, 0.3, q, 0.75, RED)
        f.block(0.64, c, 0, 0.26, q, 1.1, INK)
        swing(f, c, q, 1.6, WALNUT)
        for n, x, z, k, o in ((4, 0.35, 0.75, 1.4, 1), (3, 0.64, 1.1, 2, 0), (3, 0.4, 1.6, 1.1, 4)):
            for j, y in enumerate(spread(n, c - q / 2, c + q / 2)):
                gift(f, x, y, z, j * 2 + o + (s > 0) * 3, k)
        g = wall(f, w, s, 2.05)
        for k, z in enumerate(bay(g, 1.8, 2.2, 4, 0.32, WALNUT, INK)):
            for j, y in enumerate(spread(4, -0.86, 0.86)):
                i = k * 4 + j + (s > 0) * 2
                gift(g, -0.17, y - 0.06, z, i)
                g.block(-0.16, y + 0.16, z, 0.2, 0.09, 0.18 + 0.04 * (i % 3), RICH[(i + k) % 7])
    f.block(2.55, 0, 0.7, 0.6, 0.9, 0.05, OAK)
    for x in (2.3, 2.8):
        for y in (-0.4, 0.4):
            f.block(x, y, 0, 0.05, 0.05, 0.7, WALNUT)
    for j, y in enumerate(spread(4, -0.45, 0.45)):
        gift(f, 2.55, y, 0.75, j * 2, 1.3)
    for y in (-0.25, 0.25):
        pendant(f, 2.55, y, 2.1, BRASS)
    counter(f, 3.5, 0, w - 1.9, RED, WALNUT, 12)
    till(f, 3.5, 0.5)
    g = f.child(4.77, 0)
    for k, z in enumerate(bay(g, w - 0.1, 2.3, 4, 0.3, WALNUT, RED)[1:]):
        for j, y in enumerate(spread(6, -w / 2 + 0.1, w / 2 - 0.1)):
            gift(g, -0.16, y, z, k * 6 + j + 1)


def grill(f, w):
    """Cleopatra. An open servery, hot bar, brass skewers and salads under the sneeze rail."""
    counter(f, 1.28, 0, w - 0.18, JADE, STEEL, 19)
    for s in (-1, 1):
        f.block(1.29, s * (w / 2 - 0.18), 0.968, 0.07, 0.056, 0.524, BRASS)
        f.block(1.28, s * (w / 2 - 0.18), 1.492, 0.52, 0.07, 0.043, BRASS)
    f.block(1.07, 0, 1.515, 0.18, w - 0.28, 0.068, STEEL)
    f.block(1.073, 0, 1.496, 0.024, w - 0.36, 0.02, GLOW)
    for j, y in enumerate(spread(10, -w / 2 + 0.18, w / 2 - 0.18)):
        q = f.child(1.195, y)
        # A rolled steel lip and a recessed pan. Stable scatter never touches the city RNG.
        rng = Random(15037 + j)
        q.block(0, 0, 0.967, 0.39, 0.313, 0.091, STEEL)
        q.block(0, 0, 1.055, 0.346, 0.27, 0.005, DARK)
        for side in (-1, 1):
            q.block(0, side * 0.143, 1.055, 0.38, 0.013, 0.011, STEEL)
            q.block(side * 0.178, 0, 1.055, 0.013, 0.281, 0.011, STEEL)
        mix = [
            (CLAY, CLAY, COCOA),
            (RED, RED, CLAY),
            (JADE, MINT, JADE),
            (CREAM, CREAM, HONEY),
            (COCOA, DARK, COCOA),
            (HONEY, HONEY, CLAY),
            (JADE, JADE, MINT),
            (RED, CLAY, RED),
            (OAK, CREAM, CREAM),
            (CLAY, COCOA, CLAY),
        ][j]
        q.block(0, 0, 1.058, 0.332, 0.249, 0.007, mix[0])
        for row in range(5):
            for col in range(4):
                x = (row - 2) * 0.061 + rng.uniform(-0.013, 0.013)
                dy = (col - 1.5) * 0.059 + rng.uniform(-0.012, 0.012)
                r = rng.uniform(0.023, 0.038)
                h = r * (0.67 if j in (2, 3, 6, 8) else 1.25)
                q.lathe(
                    x,
                    dy,
                    [(1.061, r), (1.063 + h * 0.64, 0.86 * r), (1.061 + h, 0.004)],
                    rng.choice(mix),
                    6,
                    phase=rng.random(),
                )
        if j in (0, 3, 5, 8):
            q.rail((0.089, 0.036, 1.091), (0.175, 0.088, 1.245), 0.014, STEEL)
            q.rail((0.175, 0.088, 1.241), (0.204, 0.106, 1.292), 0.021, DARK)
        if j in (0, 2, 4, 6, 8):
            word = ("LAMB", "MINT", "OLIVES", "HERBS", "HUMMUS")[j // 2]
            q.block(-0.212, 0, 1.006, 0.019, 0.213, 0.079, DARK)
            letters(q, word, -0.224, 0, 1.031, len(word) * 0.028, 0.029, CREAM, weight=0.14)
    counter(f, 3.96, 0, w - 0.05, DARK, STEEL, 12)
    for s in (-1, 1):
        q = f.child(3.87, s * 0.721)
        q.block(0.123, 0, 0.966, 0.118, 0.738, 1.008, STEEL)
        q.lathe(0, 0, [(0.969, 0.222), (0.99, 0.222), (0.994, 0.026), (2.036, 0.026)], STEEL, 12)
        for k in range(18):
            r = 0.092 + 0.0057 * k
            q.lathe(
                0, 0, [(1.05 + 0.049 * k, r), (1.099 + 0.049 * k, r + 0.013)], CLAY if k % 3 else HONEY, 10
            )
    for i in range(4):
        q = f.child(3.935, w * 0.238 * (i - 1.5))
        q.block(0, 0, 2.14, 0.085, w * 0.229, 0.583, DARK)
        for j, text in enumerate(
            (
                ("WRAPS", "CHICKEN", "LAMB"),
                ("SIDES", "HALLOUMI", "FALAFEL"),
                ("MEZZE", "OLIVES", "HUMMUS"),
                ("DRINKS", "WATER", "JUICES"),
            )[i]
        ):
            letters(
                q,
                text,
                -0.052,
                0,
                2.549 - 0.156 * j,
                0.075 * len(text),
                0.087,
                CREAM if j else HONEY,
                weight=0.142,
            )
    for s in (-1, 1):
        for j in range(3):
            jx = s * (w * 0.5 - 0.25 - j * 0.136)
            jar(f, 1.075, jx, 1.583, j)


def deli(f, w):
    h = w / 2 - 0.05
    for s, c, q in fronts(w):
        f.block(0.48, c, 0, 0.5, q, 0.75, CLAY)
        f.block(0.48, c, 0.75, 0.54, q, 0.03, OAK)
        for y in spread(2, c - q / 2, c + q / 2):
            tier(f, 0.5, y, 0.78)
        swing(f, c, q, 1.55, WALNUT)
        for j, y in enumerate(spread(5, c - q / 2, c + q / 2)):
            jar(f, 0.4, y, 1.55, j)
        y = s * (h - 0.42)
        pedestal(f, 1.6, y, 30, 74, WALNUT)
        chair(f.child(1.05, y))
        chair(f.child(2.15, y, math.pi))
        dallah(f, 1.6, y, 0.74)
        for x in (1.42, 1.78):
            kit(f, x, y, 0.74, 0.7)[1](CUP, PAPER, 6)
        v = h - 0.65
        g = f.child(4.77, s * (0.65 + v / 2), 0, 0.97)
        for k, z in enumerate(bay(g, v, 1.4, 4, 0.26, WALNUT, CREAM)):
            for j, y in enumerate(spread(4, -v / 2 + 0.05, v / 2 - 0.05)):
                jar(g, -0.14, y, z, j + k * 2)
    counter(f, 2.95, 0.45, w - 1, CLAY, WALNUT, 18)
    counter(f, 4.43, 0, w - 0.1, CLAY, WALNUT, 0)
    till(f, 2.95, -h + 1.2)
    for i, y in enumerate(spread(3, -h + 1.5, h - 0.05)):  # baklava trays
        f.block(2.95, y, 0.97, 0.4, 0.34, 0.02, BRASS)
        for j in range(10):
            f.block(
                2.88 + 0.14 * (j % 2),
                y + (j // 2 - 2) * 0.06,
                0.99,
                0.09,
                0.045,
                0.04,
                (HONEY, COCOA, JADE)[(i + j % 2) % 3],
            )
        pendant(f, 2.95, y, 2.15, BRASS)
    # Lit arch framing a carved mihbaj, the wooden coffee mortar
    f.block(4.755, 0, 0.97, 0.02, 1.2, 1.4, INK)
    for y in (-0.5, 0.5):
        f.block(4.71, y, 0.97, 0.05, 0.05, 0.78, BRASS)
    for R, d, m in ((0.5, 0.05, BRASS), (0.43, 0.02, GLOW)):
        p = [(4.71, R * math.cos(math.pi * i / 8), 1.75 + R * math.sin(math.pi * i / 8)) for i in range(9)]
        for a, b in zip(p, p[1:]):
            f.rail(a, b, d, m)
    _, t, _ = kit(f, 4.43, 0, 0.97)
    t([(0, 0), (0, 14), (4, 14), (8, 9), (20, 13), (36, 12), (36, 9), (30, 0)], WALNUT, 10)
    t([(30, 3), (60, 2), (66, 4), (78, 3), (82, 0)], OAK)
    for y in (-0.36, 0.36):
        dallah(f, 4.43, y, 0.97)


def furnish(f, w, kind):
    """Fit out one shop: coffee, gifts, grill or deli."""
    {"coffee": coffee, "gifts": gifts, "grill": grill, "deli": deli}[kind](f, w)
    track(f, w, 1.5)
