"""Harrods showcase: jewelled window displays and the Art Nouveau main portal.

Local x points inward, y is lateral, z is up. All dimensions are metres.
Doors and tracery stand at x -.63, in front of the existing entrance glazing.
"""

from math import copysign, cos, pi, sin, sqrt, tau

from bank_forms import BLACK, ENAMEL, GLASS, IVORY, LANTERN
from mesh import loft
from shops import CLARET as RUBY
from shops import GREEN
from wren import BRONZE, GILT, MARBLE, OAK

X = -0.32


def path(f, pts, r, m=GILT, n=5):
    for a, b in zip(pts, pts[1:]):
        f.limb(a, b, r, r, m, n)


def arc(x, y, z, ry, rz, a=0, b=tau, n=12):
    return [(x, y + ry * cos(a + (b - a) * i / n), z + rz * sin(a + (b - a) * i / n)) for i in range(n + 1)]


def curl(f, x, y, z, r, s=1, v=1, w=0.01):
    pts = []
    for i in range(9):
        q = r * (1 - 0.1 * i)
        pts.append((x, y + s * q * cos(0.72 * i), z + v * q * sin(0.72 * i)))
    path(f, pts, w, GILT, 4)


def form(f, x, y, rows, m, n=16, pleat=0, p=1):
    """An elliptical casting; pleat flutes it and a low p squares its corners."""
    loops = []
    for z, rx, ry in rows:
        loop = []
        for i in range(n):
            c, s, k = cos(tau * i / n), sin(tau * i / n), 1 + pleat * (-1) ** i
            u, v = copysign(abs(c) ** p, c), copysign(abs(s) ** p, s)
            loop.append(f.p(x + rx * k * u, y + ry * k * v, z))
        loops.append(loop)
    loft(loops, m, f.key)


def gem(f, x, y, z, r, m):
    f.lathe(x, y, [(z - 0.9 * r, 0.004), (z, r), (z + 0.32 * r, 0.62 * r)], m, 8)


def bead(f, x, y, z, r, m):
    f.ball(x, y, z, r, r, r, m, 6, 3)


def plinth(f, y, w, h):
    f.block(X, y, 0.75, 0.25, w, h, MARBLE)
    for z in (0.78, 0.7 + h):
        f.block(X, y, z, 0.27, w + 0.02, 0.022, GILT)
    return 0.755 + h


def drape(f, y, w, m, side):
    """A tall fluted curtain drawn towards one side."""
    rows = []
    for j in range(5):
        k = 1 - 0.55 * sin(pi * j / 4) ** 2
        rows.append(
            [
                (
                    -0.145 + 0.027 * cos(i * pi / 2),
                    y + side * w * (1 - k) / 2 + (i / 32 - 0.5) * w * k,
                    0.77 + 0.6 * j,
                )
                for i in range(33)
            ]
        )
    for lo, hi in zip(rows, rows[1:]):
        for i in range(32):
            f.face(lo[i], hi[i], hi[i + 1], lo[i + 1], m)
    path(f, [(-0.19, y + side * w * 0.5 - side * q * w * 0.47, 1.97 - 0.05 * q) for q in (0, 0.5, 1)], 0.016)


def bust(f, y, z, m):
    form(
        f,
        X,
        y,
        [
            (z, 0.07, 0.12),
            (z + 0.08, 0.085, 0.21),
            (z + 0.3, 0.085, 0.2),
            (z + 0.38, 0.06, 0.09),
            (z + 0.52, 0.05, 0.065),
        ],
        BLACK,
    )
    for i in range(11):
        a = pi * i / 10
        u = 0.11 * cos(a)
        bead(
            f,
            X - 0.09 * sqrt(1 - (u / 0.16) ** 2),
            y + u,
            z + 0.34 - 0.18 * sin(a),
            0.018,
            m if i % 2 else GILT,
        )
    gem(f, -0.415, y, z + 0.1, 0.038, m)


def mannequin(f, y, z, m, s):
    form(
        f,
        X,
        y,
        [
            (z, 0.112, 0.36),
            (z + 0.5, 0.1, 0.22),
            (z + 0.95, 0.07, 0.105),
            (z + 1.2, 0.09, 0.15),
            (z + 1.38, 0.065, 0.17),
            (z + 1.43, 0.035, 0.045),
        ],
        m,
        28,
        0.045,
    )
    form(f, X, y, [(z + 0.92, 0.083, 0.122), (z + 0.98, 0.083, 0.122)], GILT)
    for q in (-0.75, -0.4, 0, 0.4, 0.75):
        k = sqrt(1 - q * q)
        path(
            f,
            [
                (X - rx * k, y + ry * q, z + h)
                for h, rx, ry in ((0.02, 0.115, 0.36), (0.5, 0.103, 0.22), (0.91, 0.075, 0.11))
            ],
            0.007,
        )
    f.limb((X, y, z + 1.4), (X, y, z + 1.58), 0.036, 0.032, IVORY)
    f.ball(X, y, z + 1.66, 0.075, 0.075, 0.115, IVORY)
    form(
        f,
        X,
        y + 0.02 * s,
        [(z + 1.72, 0.125, 0.3), (z + 1.74, 0.125, 0.3), (z + 1.75, 0.082, 0.11), (z + 1.87, 0.07, 0.095)],
        BLACK,
        20,
    )
    path(f, [(X, y + s * u, z + v) for u, v in ((0.15, 1.33), (0.32, 1.12), (0.13, 0.95))], 0.024, IVORY)
    path(f, [(X, y - s * u, z + v) for u, v in ((0.15, 1.33), (0.23, 1.08), (0.33, 0.86))], 0.024, IVORY)


def bag(f, y, z, m):
    form(
        f,
        X,
        y,
        [(z, 0.095, 0.26), (z + 0.03, 0.105, 0.27), (z + 0.3, 0.075, 0.21), (z + 0.33, 0.06, 0.19)],
        m,
        20,
        0,
        0.4,
    )
    flap = []
    for i in range(9):
        q = i / 4 - 1
        h = 0.29 - 0.15 * (1 - q * q)
        flap.append((X - 0.108 + 0.11 * (h - 0.03), y + 0.17 * q, z + h))
    path(f, flap, 0.009)
    f.ball(-0.42, y, z + 0.14, 0.018, 0.035, 0.035, GILT, 8, 4)
    path(f, arc(X, y, z + 0.32, 0.12, 0.22, 0, pi, 10), 0.014, m)


def shoe(f, y, z):
    f.ball(X, y - 0.2, z + 0.045, 0.06, 0.13, 0.043, RUBY)
    pts = [(X, y + u, z + v) for u, v in ((-0.15, 0.04), (0, 0.09), (0.17, 0.26), (0.26, 0.29))]
    path(f, pts, 0.036, RUBY, 8)
    f.ball(X, y + 0.23, z + 0.32, 0.052, 0.08, 0.085, RUBY)
    f.limb((X, y + 0.27, z + 0.27), (X, y + 0.28, z), 0.026, 0.008, GILT)


def lamp(f, y, z, m):
    f.lathe(
        X,
        y,
        [(z, 0.11), (z + 0.03, 0.11), (z + 0.06, 0.03), (z + 0.2, 0.07), (z + 0.34, 0.02), (z + 0.6, 0.016)],
        GILT,
        12,
    )
    f.ball(X, y, z + 0.6, 0.06, 0.06, 0.07, LANTERN, 8, 4)
    form(f, X, y, [(z + 0.58, 0.115, 0.32), (z + 0.76, 0.1, 0.23), (z + 0.9, 0.05, 0.09)], m, 32, 0.05)


def jewel(f, y, index):
    g = f.child(0, y)
    a, b, c, d = -1.7625, -0.5875, 0.5875, 1.7625
    g.block(-0.3, 0, 3.21, 0.05, 4.4, 0.04, BRONZE)
    for q in (a, b, c, d):
        for s in (-1, 1):
            bead(g, -0.3, q + s * 0.25, 3.18, 0.03, LANTERN)
    for q, s in ((a, -1), (b, 1), (c, -1), (d, 1)):
        curl(g, -0.43, q + s * 0.34, 3.05, 0.13, s, -1)
    kind = index % 4
    if kind == 0:
        drape(g, a, 0.94, GREEN, -1)
        drape(g, d, 0.94, GREEN, 1)
        bust(g, a, plinth(g, a, 0.5, 0.85), RUBY)
        bust(g, d, plinth(g, d, 0.5, 0.55), GREEN)
        z = plinth(g, b, 0.62, 0.3)
        path(g, arc(X, b, z + 0.2, 0.18, 0.18), 0.022)
        gem(g, X, b, z + 0.5, 0.12, GLASS)
        for n, drop in ((13, 1.35), (9, 0.75)):
            for i in range(n):
                t = i / (n - 1)
                bead(g, X, c + (t - 0.5) * 0.8, 3.15 - drop * sin(pi * t), 0.028, IVORY)
    elif kind == 1:
        drape(g, b, 0.94, RUBY, 1)
        mannequin(g, a, plinth(g, a, 0.85, 0.18), GREEN, 1)
        mannequin(g, c, plinth(g, c, 0.85, 0.32), ENAMEL, -1)
        bag(g, d, plinth(g, d, 0.65, 0.5), BLACK)
    elif kind == 2:
        drape(g, a, 0.94, IVORY, -1)
        bag(g, a, plinth(g, a, 0.65, 0.65), GREEN)
        z = 0.755
        for w, h, m in ((0.96, 0.42, OAK), (0.82, 0.34, GREEN), (0.64, 0.26, BLACK)):
            g.block(X, b, z, 0.24, w, h, m)
            for s in (-1, 1):
                g.block(X, b + s * w * 0.3, z + 0.004, 0.262, 0.055, h, GILT)
            g.ball(-0.445, b, z + h * 0.65, 0.012, 0.045, 0.03, GILT, 8, 4)
            z += h + 0.012
        shoe(g, c, plinth(g, c, 0.7, 0.95))
        bag(g, d, plinth(g, d, 0.65, 0.3), RUBY)
    else:
        drape(g, d, 0.94, GREEN, 1)
        lamp(g, a, plinth(g, a, 0.6, 0.6), IVORY)
        lamp(g, d, plinth(g, d, 0.6, 0.35), RUBY)
        g.ball(X, b, 2.1, 0.035, 0.2, 0.2, GLASS, 16, 6)
        path(g, arc(X, b, 2.1, 0.21, 0.21, n=16), 0.02)
        for i in range(24):
            t, r = tau * i / 24, 0.44 if i % 2 else 0.33
            g.limb(
                (X, b + 0.23 * cos(t), 2.1 + 0.23 * sin(t)),
                (X, b + r * cos(t), 2.1 + r * sin(t)),
                0.014,
                0.003,
                GILT,
            )
        path(g, [(X, c, 3.21), (X, c, 1.65)], 0.018)
        for z, r in ((2.55, 0.25), (2.1, 0.36), (1.7, 0.2)):
            for s in (-1, 1):
                path(g, arc(X, c + s * r / 2, z, s * r / 2, 0.13, pi, tau, 6), 0.013)
                g.ball(X, c + s * r, z + 0.07, 0.06, 0.06, 0.075, LANTERN, 8, 4)


def fan(f, x, z, r):
    """Whiplash ribs, nested arches and curled buds within a semicircle."""
    for q in (0.2, 0.58, 1):
        path(f, arc(x, 0, z, r * q, r * q, 0, pi, 20), 0.028)
    for i in range(1, 10):
        pts = []
        for j in range(6):
            t = j / 5
            a = pi * i / 10 + 0.13 * sin(tau * t) * (1 if i < 5 else -1 if i > 5 else 0)
            q = r * (0.2 + 0.8 * t)
            pts.append((x, q * cos(a), z + q * sin(a)))
        path(f, pts, 0.02)
    for i in range(10):
        a = pi * (i + 0.5) / 10
        y, h = r * 0.79 * cos(a), z + r * 0.79 * sin(a)
        curl(f, x - 0.035, y, h, r * 0.075, 1 if y > 0 else -1)
        gem(f, x - 0.035, y, h, 0.035, GREEN)
    f.ball(x, 0, z + 0.08, 0.06, 0.17, 0.17, LANTERN, 12, 6)


def scallops(f, a, b, n, dx, dy):
    """An emerald valance with a brass hem and a lamp at every cusp."""

    def at(t, z, k=0):
        return a[0] + (b[0] - a[0]) * t + k * dx, a[1] + (b[1] - a[1]) * t + k * dy, z

    hem = [(i / (6 * n), 5.8 - 0.2 * sin(pi * (i % 6) / 6)) for i in range(6 * n + 1)]
    for (t, z), (u, w) in zip(hem, hem[1:]):
        f.face(at(t, z), at(t, 5.94), at(u, 5.94), at(u, w), GREEN)
        f.face(at(u, w, 1), at(u, 5.94, 1), at(t, 5.94, 1), at(t, z, 1), GREEN)
    path(f, [at(t, z, 0.5) for t, z in hem], 0.018, GILT, 4)
    path(f, [at(0, 5.95, 0.5), at(1, 5.95, 0.5)], 0.032)
    for i in range(n):
        bead(f, *at((i + 0.5) / n, 5.72, 3), 0.045, LANTERN)


def portal(g):
    x = -0.58
    g.block(x, 0, 3.1, 0.14, 4.7, 0.13, GILT)
    for s in (-1, 1):
        y = s * 0.6
        g.block(x, y, 0.3, 0.03, 0.94, 2.7, GLASS)
        for q in (0.08, 1.12):
            g.block(x, s * q, 0.22, 0.1, 0.12, 2.86, OAK)
        for z, h in ((0.22, 0.42), (1.12, 0.09), (2.94, 0.14)):
            g.block(x, y, z, 0.085, 0.92, h, OAK)
        g.block(-0.635, s * 0.08, 1.24, 0.014, 0.09, 0.48, GILT)
        path(
            g,
            [(-0.64, s * 0.2, 1.22), (-0.72, s * 0.2, 1.29), (-0.72, s * 0.2, 1.83), (-0.64, s * 0.2, 1.9)],
            0.018,
            GILT,
            8,
        )
        for z in (1.22, 1.9):
            g.block(-0.62, s * 0.17, z - 0.03, 0.05, 0.1, 0.06, GILT)
        for z, v in ((1.65, -1), (2.45, 1)):
            curl(g, -0.61, y + s * 0.12, z, 0.27, s, v, 0.014)
        path(g, [(-0.61, y + 0.12 * sin(t * pi / 4), 1.22 + 0.215 * t) for t in range(9)], 0.014)
        # Slender sidelights keep the double doors dominant.
        g.block(x, s * 1.77, 0.3, 0.03, 1.1, 2.7, GLASS)
        g.block(x, s * 1.77, 0.22, 0.09, 1.14, 0.42, MARBLE)
        path(g, arc(-0.61, s * 1.77, 2.45, 0.48, 0.5, 0, pi, 10), 0.018)
        curl(g, -0.61, s * 1.77, 2.45, 0.24, -s, 1, 0.014)
        p = s * 2.68
        g.lathe(-0.98, p, [(0.18, 0.21), (0.42, 0.21), (0.5, 0.17)], MARBLE, 20)
        form(g, -0.98, p, [(0.5, 0.15, 0.15), (5.45, 0.13, 0.13)], GREEN, 32, 0.07)
        for z in (0.52, 2.9, 5.38):
            g.lathe(-0.98, p, [(z, 0.165), (z + 0.04, 0.18), (z + 0.08, 0.165)], GILT, 20)
        form(g, -0.98, p, [(5.46, 0.13, 0.13), (5.85, 0.2, 0.2), (6.04, 0.23, 0.23)], GILT, 24, 0.08)
        path(g, [(-1.5, s * 2.3, 6.96), (-2.38, s * 2.3, 5.99)], 0.025)
        scallops(g, (-0.8, s * 2.95), (-2.48, s * 2.95), 4, 0, -s * 0.03)
    fan(g, -0.63, 3.25, 2.3)
    for i in range(12):
        u, v = -2.94 + 0.49 * i, -2.45 + 0.49 * i
        for z, a, b in ((0, u, v), (-0.04, v, u)):
            g.face(
                (-2.46, a, 5.96 + z), (-0.76, a, 6.22 + z), (-0.76, b, 6.22 + z), (-2.46, b, 5.96 + z), GREEN
            )
    for i in range(13):
        q = -2.94 + 0.49 * i
        path(g, [(-0.76, q, 6.22), (-2.46, q, 5.96)], 0.022)
    scallops(g, (-2.5, -2.94), (-2.5, 2.94), 12, 0.03, 0)
    fan(g, -0.78, 15.7, 2.22)
