# Design contribution, Claude Opus 5.6
from math import cos, sin, pi, tau

from mesh import loft
from bank_forms import Frame, ENAMEL, LANTERN
from lettering import letters
from wren import TRIM, SHADE, LEAD, IRON, around, block, panel, bezel

HONEY, DARK, SLATE, BLACK, OPAL, BLUE, GOLD, GREEN = 211, 202, 204, 205, 214, 215, 217, 218
TIERS = [1.5, 6.5, 15.6, 25.6, 35.6, 45.4]
R = 3.5


def ogive(f, x, y, z, w, h, t, m=TRIM, n=3):
    for s in (-1, 1):
        p = [
            (x, y + s * w * (cos(pi * i / 3 / n) - 0.5), z + h * sin(pi * i / 3 / n) / 0.866)
            for i in range(n + 1)
        ]
        for a, b in zip(p, p[1:]):
            f.rail(a, b, t, m)


def lozenge(f, x, y, z, w, h, t, m=TRIM):
    p = [(x, y - w / 2, z), (x, y, z + h / 2), (x, y + w / 2, z), (x, y, z - h / 2)]
    for i in range(4):
        f.rail(p[i - 1], p[i], t, m)
    f.block(x, y, z - t, 1.5 * t, 2 * t, 2 * t, m)


def quatrefoil(f, x, y, z, r, t, m):
    for u, v in [(0, 1), (1, 0), (0, -1), (-1, 0)]:
        bezel(f, x, y + u * r * 0.48, z + v * r * 0.48, r * 0.46, t, m, 8)


def cross(f, x, y, z, h):
    f.rail((x, y, z), (x, y, z + h), 0.09 * h, GOLD)
    f.rail((x, y - 0.3 * h, z + 0.62 * h), (x, y + 0.3 * h, z + 0.62 * h), 0.09 * h, GOLD)
    for u, v in [(-0.3, 0.62), (0.3, 0.62), (0, 1)]:
        f.ball(x, y + u * h, z + v * h, 0.08 * h, 0.08 * h, 0.08 * h, GOLD, 6, 4)


def pinnacle(f, x, y, z, h, r, m=HONEY):
    f.lathe(
        x,
        y,
        [
            (z, r),
            (z + 0.42 * h, r),
            (z + 0.44 * h, 1.4 * r),
            (z + 0.48 * h, 1.4 * r),
            (z + 0.5 * h, 0.95 * r),
            (z + 0.86 * h, 0.16 * r),
        ],
        m,
        8,
        pi / 8,
    )
    for k in range(4):
        q = r * (0.95 - 0.19 * k)
        for a in range(4):
            f.ball(
                x + q * cos(a * pi / 2),
                y + q * sin(a * pi / 2),
                z + h * (0.53 + 0.085 * k),
                0.2 * r,
                0.2 * r,
                0.25 * r,
                m,
                5,
                3,
            )
    cross(f, x, y, z + 0.85 * h, 0.15 * h)


def polar(a, u, v, x):
    """Clockwise dial angle a, u to the reader's right, v outward."""
    return (x, -(v * sin(a) + u * cos(a)), v * cos(a) - u * sin(a))


def hand(g, a, stations, x):
    rows = []
    for v, w in stations:
        rows.append([g.p(*polar(a, u, v, q)) for u, q in [(-w, x), (w, x), (w, x + 0.07), (-w, x + 0.07)]])
    loft(rows, BLUE, g.key)


def numeral(g, a, text):
    widths = {"I": 0.057, "V": 0.105, "X": 0.105}
    u = -sum(widths[c] for c in text) / 2
    lo, hi = 0.595 * R, 0.765 * R

    def bar(p, q, t):
        g.rail(polar(a, p[0], p[1], -0.13), polar(a, q[0], q[1], -0.13), t, BLUE)

    for c in text:
        w = widths[c] * R
        m = u * R + w / 2
        k = 0.33 * w
        if c == "I":
            bar((m, lo), (m, hi), 0.095)
            ends = [(m, lo), (m, hi)]
        elif c == "V":
            bar((m - k, hi), (m, lo), 0.095)
            bar((m + k, hi), (m, lo), 0.05)
            ends = [(m - k, hi), (m + k, hi)]
        else:
            bar((m - k, hi), (m + k, lo), 0.095)
            bar((m + k, hi), (m - k, lo), 0.05)
            ends = [(m + i * k, v) for i in (-1, 1) for v in (lo, hi)]
        for q, v in ends:
            bar((q - 0.085, v), (q + 0.085, v), 0.045)
        u += widths[c]


def dial(g):
    # The dark board carries opal glass, blue castings and gilt mouldings in separate planes.
    block(g, 0.4, 0, -4.1, 8.2, 0.4, 8.2, BLACK)
    g.disk(-0.035, 0, 0, R, OPAL, 72)
    for r, w, m, x in [
        (3.76, 0.17, GOLD, -0.13),
        (3.59, 0.15, GOLD, -0.08),
        (3.46, 0.08, BLUE, -0.1),
        (3.22, 0.07, BLUE, -0.11),
        (2.8, 0.07, BLUE, -0.11),
        (1.99, 0.055, BLUE, -0.1),
        (1.86, 0.09, BLUE, -0.11),
    ]:
        bezel(g, x, 0, 0, r, w, m, 60)
    for j in range(60):
        a = tau * j / 60
        g.rail(polar(a, 0, 2.8, -0.105), polar(a, 0, 3.22, -0.105), 0.055, BLUE)
        g.rail(polar(a, 0, 1.99, -0.065), polar(a, 0, 2.8, -0.065), 0.018, BLUE)
        if j % 5 == 0:
            g.rail(polar(a, 0, 2.72, -0.15), polar(a, 0, 3.42, -0.15), 0.1, BLUE)
            g.rail(polar(a, -0.19, 3.01, -0.15), polar(a, 0.19, 3.01, -0.15), 0.1, BLUE)
            for u, v in [(-0.19, 3.01), (0.19, 3.01), (0, 3.34), (0, 2.74)]:
                g.ball(*polar(a, u, v, -0.16), 0.045, 0.075, 0.075, BLUE, 6, 4)
    names = ["XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI"]
    for j, name in enumerate(names):
        numeral(g, j * tau / 12, name)
    rings = [0.28, 0.58, 0.92, 1.3, 1.6, 1.83]
    for k in range(5):
        for j in range(16):
            a = tau * (j + k / 2) / 16
            for s in (-0.5, 0.5):
                g.rail(
                    polar(a, 0, rings[k], -0.075),
                    polar(a + s * tau / 16, 0, rings[k + 1], -0.075),
                    0.027,
                    GOLD,
                )
    # 10:09. The hour hand has advanced beyond ten.
    hand(
        g,
        tau * 10.15 / 12,
        [
            (-0.85, 0.24),
            (-0.68, 0.27),
            (-0.42, 0.12),
            (0, 0.2),
            (0.5, 0.15),
            (1.25, 0.11),
            (1.38, 0.27),
            (1.52, 0.29),
            (1.64, 0.15),
            (1.76, 0.2),
            (2.28, 0.01),
        ],
        -0.3,
    )
    hand(
        g,
        tau * 9 / 60,
        [
            (-1.12, 0.2),
            (-0.98, 0.24),
            (-0.65, 0.1),
            (0, 0.17),
            (0.8, 0.12),
            (2.85, 0.075),
            (2.93, 0.12),
            (3.3, 0.008),
        ],
        -0.45,
    )
    g.ball(-0.45, 0, 0, 0.13, 0.27, 0.27, BLUE, 16, 6)
    for q, t in [(4.02, 0.11), (3.86, 0.045)]:
        for s in (-1, 1):
            g.rail((-0.06, -q, s * q), (-0.06, q, s * q), t, GOLD)
            g.rail((-0.06, s * q, -q), (-0.06, s * q, q), t, GOLD)
    for s in (-1, 1):
        for v in (-1, 1):
            y, z = s * 3.27, v * 3.27
            quatrefoil(g, -0.07, y, z, 0.48, 0.055, GOLD)
            bezel(g, -0.06, y, z, 0.53, 0.05, GOLD, 20)
            g.ball(-0.09, y, z, 0.13, 0.22, 0.18, GOLD, 9, 5)
            g.ball(-0.16, y + 0.13, z + 0.12, 0.1, 0.1, 0.12, GOLD, 7, 4)
            for a, b in [(2.35, 3.58), (3.58, 2.35)]:
                bezel(g, -0.06, s * a, v * b, 0.2, 0.045, GOLD, 10)
                g.ball(-0.06, s * a, v * b, 0.05, 0.08, 0.08, GOLD, 6, 4)


def shaft(g):
    for z0, z1 in zip(TIERS, TIERS[1:]):
        for j in range(8):
            block(g, -5.55, (j - 3.5) * 1.2, z0, 0.23, 0.48, z1 - z0, HONEY)
            block(g, -6.02, (j - 3.5) * 1.2, z0, 0.09, 0.1, z1 - z0, TRIM)
        for j in range(-3, 4):
            y = j * 1.2
            lozenge(g, -5.68, y, z0 + 0.72, 0.82, 0.88, 0.09)
            block(g, -5.58, y, z0 + 1.25, 0.97, 0.22, 0.14, TRIM)
            ogive(g, -5.72, y, z1 - 1.0, 0.94, 0.72, 0.11)
            if abs(j) in (1, 2):
                panel(g, -5.63, y, z0 + 1.42, 0.36, z1 - z0 - 2.4, DARK)
                for s in (-1, 1):
                    block(g, -5.58, y + s * 0.24, z0 + 1.4, 0.11, 0.2, z1 - z0 - 2.35, TRIM)
                ogive(g, -5.7, y, z1 - 1.0, 0.44, 0.38, 0.08)
            else:
                block(g, -5.58, y, z0 + 1.4, 0.1, 0.2, z1 - z0 - 1.9, TRIM)
        for dz, d, h, m in [(-0.3, 0.55, 0.16, SHADE), (-0.14, 0.72, 0.16, TRIM), (0.02, 0.6, 0.13, HONEY)]:
            block(g, -5.55, 0, z1 + dz, 8.7, d, h, m)


def clock_stage(g):
    # Corbel table and shadowed arcade below the dial.
    for j in range(-3, 4):
        y = j * 1.2
        ogive(g, -6.0, y, 45.75, 1.05, 0.75, 0.15)
        panel(g, -6.08, y, 47.7, 0.62, 1.3, DARK)
        ogive(g, -6.24, y, 48.75, 0.98, 0.78, 0.13)
        lozenge(g, -6.16, y, 47.3, 0.8, 0.5, 0.075)
        block(g, -6.03, y, 47.6, 0.09, 0.17, 1.6, TRIM)
    for j in range(8):
        y = (j - 3.5) * 1.2
        block(g, -6.03, y, 47.0, 0.2, 0.35, 2.7, HONEY)
        g.limb((-6.1, y, 48.7), (-6.6, y, 49.75), 0.09, 0.17, TRIM, 6)
    for z, d, h, m in [
        (46.55, 0.42, 0.2, SHADE),
        (46.75, 0.6, 0.2, TRIM),
        (49.7, 0.62, 0.22, TRIM),
        (50.84, 0.5, 0.06, GOLD),
        (59.16, 0.52, 0.1, GOLD),
        (60.0, 0.68, 0.18, TRIM),
    ]:
        block(g, -6.03, 0, z, 8.8, d, h, m)
    block(g, -6.03, 0, 49.94, 8.2, 0.44, 0.88, BLUE)
    letters(
        g,
        "DOMINE SALVAM FAC REGINAM NOSTRAM VICTORIAM PRIMAM",
        -6.51,
        0,
        50.16,
        7.8,
        0.43,
        GOLD,
        weight=0.07,
        serif=True,
    )
    dial(g.child(-6.45, 0, 0, 55))
    block(g, -6.03, 0, 59.27, 8.2, 0.4, 0.72, GREEN)
    for j in range(6):
        y = (j - 2.5) * 1.3
        block(g, -6.43, y, 59.36, 0.46, 0.08, 0.55, ENAMEL)
        block(g, -6.51, y, 59.36, 0.1, 0.03, 0.55, 196)
        block(g, -6.51, y, 59.61, 0.46, 0.025, 0.1, 196)
        g.ball(-6.46, y + 0.65, 59.63, 0.07, 0.17, 0.17, GOLD, 7, 4)
    for s in (-1, 1):
        y = s * 4.34
        block(g, -6.03, y, 49.8, 0.42, 0.64, 11.7, BLACK)
        for k in range(38):
            block(g, -6.67, y + (0.1 if k % 2 else -0.1), 50.0 + k * 0.29, 0.18, 0.04, 0.2, GOLD)
        for z in (49.8, 53.2, 56.7, 60.0, 61.4):
            block(g, -6.02, y, z, 0.54, 0.76, 0.14, GOLD)
        g.lathe(
            -6.36,
            y,
            [(61.5, 0.14), (62.1, 0.12), (62.25, 0.34), (62.55, 0.4), (62.72, 0.2), (63.2, 0.03)],
            GOLD,
            8,
        )
        cross(g, -6.36, y, 63.1, 0.6)
    # Gilded zigzag parapet in front of the bell chamber.
    for j in range(-3, 4):
        y = j * 1.16
        for s in (-1, 1):
            g.rail((-6.45, y + s * 0.58, 60.75), (-6.45, y, 61.5), 0.12, TRIM)
            g.rail((-6.53, y + s * 0.58, 60.68), (-6.53, y, 61.43), 0.05, GOLD)
            for u in (0.3, 0.5):
                block(g, -6.4, y + s * u, 60.18, 0.06, 0.08, 1.15 - u, HONEY)
        quatrefoil(g, -6.47, y, 60.78, 0.27, 0.045, GOLD)
        g.lathe(-6.45, y, [(61.48, 0.08), (61.7, 0.16), (61.83, 0.06), (62.1, 0.015)], GOLD, 6)


def belfry(g):
    for j in range(8):
        y = (j - 3.5) * 1.22
        block(g, -4.8, y, 60.6, 0.27, 0.68, 3.9, HONEY)
        block(g, -5.47, y, 60.6, 0.1, 0.13, 3.9, TRIM)
    for j in range(-3, 4):
        y = j * 1.22
        for k in range(10):
            block(g, -4.72, y, 60.9 + k * 0.27, 0.94, 0.27, 0.07, LEAD)
        for x, w in [(-5.4, 1.08), (-5.18, 0.84)]:
            ogive(g, x, y, 63.25, w, 0.86, 0.13)
        block(g, -5.05, y, 60.7, 0.07, 0.12, 3.0, TRIM)
    for z, d, h, m in [(64.4, 0.65, 0.18, TRIM), (64.58, 0.76, 0.34, GREEN), (64.92, 0.92, 0.13, GOLD)]:
        block(g, -5.0, 0, z, 10 + 2 * d, d, h, m)
    for j in range(24):
        g.ball(-5.78, (j - 11.5) * 0.46, 64.75, 0.05, 0.15, 0.11, GOLD, 6, 4)


def slope(g, z0, h0, z1, h1, step):
    n = int(h0 / step)
    for j in range(-n, n + 1):
        y = j * step
        t = min(1, (h0 - abs(y)) / (h0 - h1))
        if t > 0.03:
            g.rail((-h0 - 0.02, y, z0), (-h0 - 0.02 + t * (h0 - h1), y, z0 + t * (z1 - z0)), 0.06, LEAD)
    rows = int((z1 - z0) / 0.62)
    for k in range(1, rows):
        t = k / rows
        h = h0 + t * (h1 - h0)
        g.rail((-h - 0.01, -h, z0 + t * (z1 - z0)), (-h - 0.01, h, z0 + t * (z1 - z0)), 0.045, LEAD)
    g.rail((-h0, h0, z0), (-h1, h1, z1), 0.17, GOLD)
    count = int((z1 - z0) / 0.55)
    for k in range(count):
        t = (k + 0.5) / count
        h = h0 + t * (h1 - h0) + 0.1
        g.ball(-h, h, z0 + t * (z1 - z0) + 0.1, 0.13, 0.13, 0.17, GOLD, 6, 4)


def dormer(g, x, y, z, w):
    block(g, x + 0.75 * w, y, z, w, w, 1.15 * w, SLATE)
    panel(g, x - 0.25 * w - 0.02, y, z + 0.1 * w, 0.68 * w, w, DARK)
    g.gable(x - 0.32 * w, y, z + 1.15 * w, 0.62 * w, 0.85 * w, 1.4 * w, SLATE)
    for s in (-1, 1):
        g.rail(
            (x - 0.35 * w, y + s * 0.66 * w, z + 1.1 * w), (x - 0.35 * w, y, z + 2.05 * w), 0.1 * w, GOLD
        )
    g.ball(x - 0.35 * w, y, z + 2.15 * w, 0.09 * w, 0.09 * w, 0.2 * w, GOLD, 6, 4)


def cresting(g, h, z, n):
    for v in (0.08, 0.62):
        g.rail((-h, -h, z + v), (-h, h, z + v), 0.055, IRON)
    for j in range(n):
        y = h * (2 * (j + 0.5) / n - 1)
        g.rail((-h, y, z), (-h, y, z + 0.8), 0.04, IRON)
        g.ball(-h, y, z + 0.84, 0.05, 0.07, 0.1, GOLD, 5, 3)
        lozenge(g, -h, y + h / n, z + 0.35, 1.3 * h / n, 0.42, 0.03, GOLD)


def roofs(g):
    slope(g, 65.05, 5.75, 71.6, 3.25, 0.5)
    cresting(g, 5.82, 65.05, 22)
    for z, ys in [(66.1, (-3, -1, 1, 3)), (68.3, (-2, 0, 2))]:
        for y in ys:
            dormer(g, -5.75 + (z - 65.05) * 2.5 / 6.55, y, z, 0.6)
    # The open Ayrton lantern, with warm lamps behind the gilt arcade.
    cresting(g, 3.5, 71.95, 14)
    for j in range(9):
        y = (j - 4) * 0.68
        g.lathe(
            -2.75, y, [(71.9, 0.13), (72.2, 0.075), (74.9, 0.075), (75.05, 0.16), (75.2, 0.09)], GOLD, 6
        )
        if j < 8:
            ogive(g, -2.77, y + 0.34, 75.05, 0.62, 0.65, 0.07, GOLD)
            lozenge(g, -2.77, y + 0.34, 75.95, 0.5, 0.36, 0.045, GOLD)
            g.ball(-2.2, y + 0.34, 74.0, 0.1, 0.1, 0.18, LANTERN, 6, 4)
    for j in range(13):
        g.ball(-3.12, (j - 6) * 0.47, 76.48, 0.05, 0.15, 0.12, GOLD, 6, 4)
    slope(g, 76.85, 3.15, 79.5, 2.25, 0.4)
    slope(g, 79.5, 2.25, 90.3, 0.3, 0.4)
    cresting(g, 3.18, 76.8, 12)
    for z, ys in [(77.9, (-1.3, 0, 1.3)), (80.3, (-0.8, 0.8)), (82.9, (0,)), (85.4, (0,))]:
        h = 3.15 - (z - 76.85) * 0.34 if z < 79.5 else 2.25 - (z - 79.5) * 0.1806
        for y in ys:
            dormer(g, -h, y, z, 0.4)


def corner(c):
    c.lathe(0, 0, [(0.2, 1.3), (1.1, 1.3), (1.5, 1.04), (46.4, 1.04)], HONEY, 8, pi / 8)
    for j in range(16):
        a = j * pi / 8
        r = 1.04 if j % 2 else 0.98
        c.rail((r * cos(a), r * sin(a), 1.4), (r * cos(a), r * sin(a), 46.2), 0.12, TRIM)
    for z in TIERS[1:]:
        c.lathe(
            0, 0, [(z - 0.32, 1.06), (z - 0.12, 1.27), (z + 0.06, 1.27), (z + 0.18, 1.07)], TRIM, 8, pi / 8
        )
        for j in range(-2, 3):
            h = c.child(0, 0, j * pi / 4)
            ogive(h, -1.0, 0, z - 1.05, 0.7, 0.6, 0.085)
            lozenge(h, -1.0, 0, z + 0.72, 0.6, 0.8, 0.075)
    for j in (-1, 1):
        h = c.child(0, 0, j * pi / 4)
        h.gable(-1.22, 0, 14.0, 0.5, 1.15, 0.3, TRIM)
    # Enlarged clock-stage turret, gargoyle and free-standing pinnacle.
    d = c.child(-0.5, 0)
    d.lathe(
        0,
        0,
        [(46.2, 0.95), (46.9, 1.16), (60.0, 1.16), (60.2, 1.38), (60.45, 1.38), (60.65, 1.1)],
        HONEY,
        8,
        pi / 8,
    )
    for j in range(-2, 3):
        h = d.child(0, 0, j * pi / 4)
        for y in (-0.4, 0, 0.4):
            h.rail((-1.1, y, 47), (-1.1, y, 59.9), 0.085, TRIM)
        for z in (48.4, 52.2, 55.0, 57.8):
            lozenge(h, -1.13, 0, z, 0.72, 0.9, 0.075)
        ogive(h, -1.12, 0, 59.1, 0.78, 0.65, 0.09)
    d.limb((-1.0, 0, 59.6), (-2.0, 0, 60.1), 0.25, 0.14, TRIM)
    d.ball(-2.05, 0, 60.15, 0.28, 0.17, 0.18, TRIM, 7, 4)
    pinnacle(d, -0.45, 0, 60.5, 6.2, 0.3)
    d.rail((-0.4, 0, 62.4), (1.0, 0, 63.6), 0.18, TRIM)


def draw():
    f = Frame(-2781.84, -1028.98, -0.119, key=2710)
    f.block(0, 0, 0.2, 12.4, 12.4, 1.1, SHADE)
    f.block(0, 0, 1.3, 11.2, 11.2, 45.4, HONEY)
    f.block(0, 0, 46.6, 12.1, 12.1, 14.0, HONEY)
    f.block(0, 0, 60.6, 9.4, 9.4, 3.8, DARK)
    f.block(0, 0, 64.35, 10.7, 10.7, 0.65, HONEY)
    f.block(0, 0, 71.55, 7.1, 7.1, 0.38, GOLD)
    f.block(0, 0, 71.93, 3.6, 3.6, 4.1, DARK)
    f.block(0, 0, 76.15, 6.2, 6.2, 0.6, GREEN)
    f.block(0, 0, 76.72, 6.5, 6.5, 0.12, GOLD)
    for stations in ([(65.0, 5.75), (71.6, 3.25)], [(76.82, 3.15), (79.5, 2.25), (90.3, 0.3)]):
        loft(
            [[f.p(u * h, v * h, z) for u, v in [(-1, -1), (1, -1), (1, 1), (-1, 1)]] for z, h in stations],
            SLATE,
            f.key,
        )
    for g in around(f, 4):
        shaft(g)
        clock_stage(g)
        belfry(g)
        roofs(g)
    root = 2**0.5
    for c in around(f, 4, 5.2 * root, 0.5):
        corner(c)
    for c in around(f, 4, 4.95 * root, 0.5):
        c.lathe(0, 0, [(60.6, 0.72), (64.4, 0.72)], HONEY, 8, pi / 8)
    for r, z, h in [(5.85, 65.0, 5.0), (3.5, 71.9, 8.2)]:
        for c in around(f, 4, r * root, 0.5):
            pinnacle(c, 0, 0, z, h, 0.13, GOLD)
    f.lathe(
        0,
        0,
        [
            (90.1, 0.36),
            (90.6, 0.3),
            (90.8, 0.75),
            (91.1, 0.8),
            (91.25, 0.3),
            (92.3, 0.16),
            (92.6, 0.42),
            (92.95, 0.42),
            (93.2, 0.13),
            (95.0, 0.08),
            (96.3, 0.015),
        ],
        GOLD,
        12,
    )
    for g in around(f, 8):
        g.limb((-0.7, 0, 91.05), (-0.85, 0, 91.6), 0.07, 0.02, GOLD, 5)
    for g in around(f, 4):
        g.rail((0, 0, 94.3), (-0.8, 0, 94.3), 0.1, GOLD)
        g.ball(-0.85, 0, 94.3, 0.15, 0.15, 0.15, GOLD, 7, 4)
        g.limb((-0.1, 0, 93.4), (-0.55, 0, 93.85), 0.06, 0.03, GOLD, 5)
    f.ball(0, 0, 95.2, 0.2, 0.2, 0.2, GOLD, 10, 6)
