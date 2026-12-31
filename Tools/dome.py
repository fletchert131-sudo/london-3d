"""Millennium Dome, North Greenwich. The tension net and roof walk share a profile."""

from math import atan2, cos, pi, sin, sqrt, tau

import shapely as sh
from bank_forms import Frame
from lettering import letters
from mesh import beam, cap, quad, shell, tri
from shapely.affinity import scale
from wren import block, panel

EXCLUDE = {
    1895281,
    4320517,
    140106710,
    140111163,
    *range(151983290, 151983302),
    985238639,
    1203940978,
    1203940979,
    1203955585,
    31897943,
    497338001,
    168484527,
    195459791,
    195533928,
}
D = Frame(6088.46, -780.44, 0, key=51400)
CLEARANCE = sh.Point(D.x, D.y).buffer(183)
WALK = -1.19653
FOOTPRINT = scale(sh.Point(-77, -91.84).buffer(1, quad_segs=24), 25.08, 21.55)
ICE, GLASS, BLUE, SHADOW, YELLOW, STEEL, SLATE, LIGHT = 206, 191, 215, 228, 177, 227, 229, 214
WHITE, FOIL, CORD, DARK = 132, 222, 134, 178
RAYS = 288
BANDS = 20


def point(r, a, z):
    return r * cos(a), r * sin(a), z


def membrane(a, t):
    # The main cable net reaches 160 m. Tension peaks pull the scalloped
    # perimeter out between the larger arched door heads.
    fan = 0.5 - 0.5 * cos((a - WALK) * 12)
    u = t**8
    r = 160 * t + 14.46 * u * fan
    z = 50.41 - 39.27 * t * t - 8.03 * fan * u + 0.289 * sin((a - WALK) * 48) ** 2 * t
    # Above Peninsula Square the edge clears a double-height entrance.
    theta = (a - WALK - pi / 12 + pi) % tau - pi
    z += 9.76 * u * max(0, 1 - (theta / 0.216) ** 2) ** 2
    return point(r, a, z)


def border(a):
    x = -77 + 25.08 * cos(a)
    y = -91.84 + 21.55 * sin(a)
    return x, y, 50.41 - 39.27 * (x * x + y * y) / 25600


def surface():
    f = D
    for i in range(RAYS):
        a, b = WALK + tau * i / RAYS, WALK + tau * (i + 1) / RAYS
        for j in range(BANDS):
            s, t = j / BANDS, (j + 1) / BANDS
            p, q, r, u = membrane(a, s), membrane(a, t), membrane(b, t), membrane(b, s)
            if j == 0:
                tri(f.p(*p), f.p(*q), f.p(*r), WHITE, f.key)
                continue
            # Clip the cloth to the vent opening before raising its hem.
            if 10 <= j <= 18 and q[0] < -32 and q[1] < -52:
                patch = sh.Polygon([v[:2] for v in (p, q, r, u)])
                if patch.intersects(FOOTPRINT):
                    for part in sh.get_parts(patch.difference(FOOTPRINT)):
                        if part.area > 0.001:
                            cap(
                                [
                                    [
                                        f.p(x, y, 50.41 - 39.27 * (x * x + y * y) / 25600)
                                        for x, y in list(part.exterior.coords)[:-1]
                                    ]
                                ],
                                WHITE,
                                f.key,
                            )
                    continue
            f.face(p, q, r, u, WHITE)
            if i % 3 == 0:
                f.rail(p, q, 0.092, STEEL)
        p, q = membrane(a, 1), membrane(b, 1)
        f.rail(p, q, 0.376, STEEL)
        f.rail(
            (*p[:2], p[2] - 0.34),
            (*q[:2], q[2] - 0.34),
            0.146,
            LIGHT if i % 24 < 6 or i % 24 > 17 else SHADOW,
        )
        # Recessed lower drum and deep soffit between the curtain and edge.
        l = point(155, a, p[2] - 0.49)
        r = point(155, b, q[2] - 0.49)
        f.face(p, q, r, l, SLATE)
        f.face((*l[:2], 0.15), (*r[:2], 0.15), r, l, GLASS if i % 24 < 7 or i % 24 > 16 else SLATE)
        f.rail((*l[:2], 0.15), l, 0.222, STEEL)
        f.rail((*l[:2], 2.41), (*r[:2], 2.41), 0.134, STEEL)
        if i % 3 == 0:
            edge = membrane(a, 0.97)
            f.rail(edge, (*edge[:2], edge[2] + 0.472), 0.306, SLATE)
    for j in range(96):
        p, q = border(j * tau / 96), border((j + 1) * tau / 96)
        f.rail(p, q, 0.461, SLATE)
        f.face(p, q, (*q[:2], 0.16), (*p[:2], 0.16), SHADOW)
    shaft = f.child(-77, -91.84)
    shaft.lathe(0, 0, [(0.08, 13.41), (7.5, 13.24)], SLATE, 28)
    for x, h, w, d in ((2.58, 32.5, 3.48, 6.45), (-7.76, 25, 3.12, 5.27)):
        for z, t, m, r in ((7.49, h - 6, 176, 1), (h - 6, h - 0.45, SHADOW, 1), (h - 0.45, h, STEEL, 1.03)):
            rings = [
                [shaft.p(x + w * r * cos(a * pi / 14), d * r * sin(a * pi / 14), k) for a in range(28)]
                for k in (z, t)
            ]
            shell(*rings, m, f.key)
            cap([rings[1]], SLATE, f.key)
        for i in range(9):
            a = tau * i / 9
            shaft.block(x + w * cos(a), d * sin(a), h - 6, 0.26, 0.26, 5.68, STEEL)


def mast(i):
    a = WALK + (i + 0.5) * tau / 12
    f = D.child(0, 0, a, key=51401)

    def pole(u, k=0, r=1):
        b = k * tau / 8
        w = (1.89 + 0.198 * sin(pi * u) - 1.216 * u**3) * r
        return 85.1 + 16.51 * u + w * cos(b), w * sin(b), 11.52 + 88.48 * u - 0.1866 * w * cos(b)

    for k in range(8):
        for j in range(14):
            u = 0.193 + j * 0.807 / 14
            v = 0.193 + (j + 1) * 0.807 / 14
            f.rail(pole(u, k), pole(v, k), 0.333, YELLOW)
            f.rail(pole(u, k), pole(u, k + 1), 0.251, YELLOW)
        f.rail(pole(1, k), pole(1, k + 1), 0.198, YELLOW)
        f.rail(pole(0.193, k), pole(0.0, k, 0.69), 0.291, YELLOW)
        if k % 2 == 0:
            f.limb(
                pole(0.0, k, 0.69),
                (85.1 + 6.53 * cos(k * pi / 4), 6.53 * sin(k * pi / 4), 0.18),
                0.409,
                0.624,
                YELLOW,
                8,
            )
        f.rail(pole(0.991, k), pole(1, k + 1), 0.242, YELLOW)
    f.lathe(101.61, 0, [(99.42, 1.041), (100.08, 0.928)], YELLOW, 12)
    f.lathe(101.61, 0, [(100.09, 0.17), (101.28, 0.12)], STEEL, 8)
    f.lathe(101.61, 0, [(101.19, 0.211), (101.56, 0.15)], 125, 8)
    # Eight chords passing through the fabric inside an annular weather seal.
    radial = 89.79
    z = membrane(a, radial / 160)[2]
    for j in range(24):
        p = point(3.272, j * tau / 24, 0)
        q = point(3.272, (j + 1) * tau / 24, 0)
        p = radial + p[0], p[1], z + 0.741 - p[0] * 0.294
        q = radial + q[0], q[1], z + 0.741 - q[0] * 0.294
        f.face(p, q, (*q[:2], q[2] - 1.5), (*p[:2], p[2] - 1.5), SLATE)
        f.rail(p, q, 0.159, STEEL)
    for k in range(-3, 4):
        b = k * tau / 96
        for j, t in enumerate((0.292, 0.452, 0.719, 0.856, 0.989)):
            x, y, z = membrane(a + b, t)
            if FOOTPRINT.contains(sh.Point(x, y)):
                continue
            start = point(160 * t + 14.46 * (0.5 - 0.5 * cos((a + b - WALK) * 12)) * t**8, b, z)
            knot = (*start[:2], z + 1.52)
            f.rail(start, knot, 0.128, SLATE)
            f.rail(knot, pole(0.961 + 0.006 * j, k + 4, 0.8), 0.079 if j % 2 else 0.094, CORD)
            f.rail((*start[:2], z + 0.36), (*start[:2], z + 0.721), 0.306, STEEL)
    for s in (-1, 1):
        tip = pole(0.97, 2 * s)
        f.rail(tip, point(175.31, s * (0.123 if i == 0 else 0.05), 0.24), 0.123, CORD)
        f.rail(pole(0.989, s), point(101.61, s * pi / 6, 98.81), 0.069, CORD)


def climb():
    f = D.child(0, 0, WALK, key=51402)

    def deck(x, y=0, dz=0):
        u = abs(x) / 160
        z = 52.51 - 39.18 * min(1, u) ** 2 - 0.491 * max(0, abs(x) - 160)
        return x, y, z + dz

    for sign, end in ((1, 186.56), (-1, 181)):
        for i in range(38):
            a = sign * (5.52 + i * (end - 5.52) / 38)
            b = sign * (5.52 + (i + 1) * (end - 5.52) / 38)
            f.face(deck(a, -1.387), deck(a, 1.387), deck(b, 1.387), deck(b, -1.387), SLATE)
            f.rail(deck(a, -1.43), deck(a, 1.43), 0.169, STEEL)
            for k in (-1, 1):
                y = k * 1.372
                f.rail(deck(a, y), deck(b + sign * 0.007, y), 0.19, WHITE)
                f.rail(deck(a, y, 1.16), deck(b + sign * 0.007, y, 1.16), 0.073, STEEL)
                f.rail(deck(a, y), deck(a, y, 1.16), 0.062, STEEL)
                if i % 2 == 0:
                    f.rail(deck(a, y, 0.12), deck(b, y, 0.12), 0.069, LIGHT)
                if abs(a) < 165 and i % 4 == 1:
                    f.rail(deck(a, y), deck(a, y * 1.43, -2.417), 0.154, STEEL)
            if i >= 29:
                for j in range(1, 10):
                    x = a + (b - a) * j / 10
                    f.rail(deck(x, -1.34, 0.034), deck(x, 1.34, 0.034), 0.061, ASH)
    f.lathe(0, 0, [(49.95, 4.36), (52.19, 6.04), (52.51, 6.04)], STEEL, 48)
    for i in range(48):
        a, b = i * tau / 48, (i + 1) * tau / 48
        if 2 <= i % 24 <= 21:
            f.rail(point(6, a, 52.5), point(6, a, 53.74), 0.096, STEEL)
            f.rail(point(6, a, 53.74), point(6, b, 53.74), 0.081, STEEL)
            f.face(point(6, a, 52.52), point(6, a, 53.51), point(6, b, 53.51), point(6, b, 52.52), GLASS)
    base = Frame(6130.42, -955.6, 0.201, key=51402)
    base.block(0, 0, 0.1, 15.76, 14.42, 4.2, GLASS)
    base.block(0, 0, 4.29, 16.32, 15.6, 0.304, WHITE)
    t = base.child(0, -7.28, pi / 2)
    for i in range(-5, 6):
        block(t, 0.04, i * 1.471, 0.134, 0.093, 0.164, 4.23, STEEL)
    block(t, -0.021, 0, 2.74, 14.61, 0.322, 1.216, BLUE)
    letters(t, "UP AT THE O2", -0.375, 0, 3.004, 9, 0.62, LIGHT)
    f.block(-181, 0, 0.12, 4.171, 4.93, 2.97, SLATE)


ASH = 176
VENTS = (
    (5937.6, -694.9),
    (6140.8, -615.3),
    (6205.5, -908.7),
    (6036, -946.1),
    (6238, -692.5),
    (5919.1, -817.9),
    (6239.2, -866),
    (6257.8, -743),
    (5938.9, -868.5),
    (6089.7, -954),
    (6087.1, -607),
    (5971.5, -652.4),
    (5996.6, -635),
)


def vents():
    for i, (x, y) in enumerate(VENTS):
        g = Frame(x, y, atan2(y - D.y, x - D.x), key=51403)
        h = 33.5 if i == 8 else 20.0
        g.lathe(0, 0, [(0.12, 6.91), (5.57, 6.91), (6.12, 5.96)], ASH, 24)
        g.lathe(0, 0, [(6.11, 5.99), (h - 5.63, 5.98)], SLATE, 24)
        g.lathe(0, 0, [(h - 5.64, 3.24), (h - 1.71, 3.24)], SHADOW, 24)
        for z in (5.51, h - 9.42, h - 5.59, h - 0.35):
            a = [point(7.15, k * pi / 12, z) for k in range(24)]
            for j in range(24):
                p, q = a[j], a[j - 1]
                g.face(p, q, (*q[:2], z + 0.296), (*p[:2], z + 0.296), STEEL)
                if z > h - 1:
                    g.face(p, q, point(6.4, (j - 1) * pi / 12, z), point(6.4, j * pi / 12, z), ASH)
        for j in range(24):
            a = j * pi / 12
            g.rail(point(7.043, a, 5.52), point(7.043, a, h), 0.203, STEEL)
            g.rail(point(6.02, a, h - 5.59), point(7.043, a, h - 0.29), 0.127, SLATE)
            if j % 3 == 0:
                g.rail(point(7.04, a, 5.54), point(7.04, a + pi / 6, h - 5.59), 0.116, SHADOW)
                g.rail(point(6.129, a, h - 9.17), point(7.04, a, h - 9.17), 0.221, LIGHT)
        if i % 3 == 0:
            panel(g.child(6.968, 0, pi), -0.117, 0, 0.17, 3.352, 4.556, SHADOW)
        for j in range(6):
            g.lathe(0, 0, [(6.81 + 0.529 * j, 6.044), (6.94 + 0.529 * j, 6.044)], STEEL, 18)


def entrance():
    f = Frame(6181.02, -907.19, 2.196, key=51404)
    f.block(1.51, 0, 0.121, 5.38, 29.1, 7.91, 20)
    for k in range(-10, 11):
        block(f, -1.171, k * 1.41, 0.121, 0.154, 0.199, 7.88, STEEL)
        if k % 2 == 0 and abs(k) < 9:
            panel(f, -1.394, k * 1.41, 1.21, 2.68, 0.171, WHITE)
            panel(f, -1.381, k * 1.41, 3.12, 2.68, 0.298, BLUE)
    for z in (3.86, 5.88, 7.83):
        block(f, -1.127, 0, z, 29.18, 0.311, 0.186, STEEL)
    for y in (-12, 12):
        f.lathe(-3.29, y, [(0.16, 0.392), (8.86, 0.392)], STEEL, 12)
        for sign in (-1, 1):
            f.rail((-3.29, y, 5.06), (-6.8, y + sign * 2.831, 8.39), 0.262, WHITE)
    block(f, -1, 0, 7.89, 30.216, 6.11, 0.498, BLUE)
    block(f, -6.91, 0, 7.816, 30.344, 0.313, 0.143, LIGHT)
    block(f, -6.54, 0, 5.44, 13.06, 0.589, 2.351, BLUE)
    letters(f, "THE", -7.197, 1.691, 6.48, 2.16, 0.51, LIGHT, weight=0.103)
    letters(f, "O", -7.198, -0.961, 5.79, 1.51, 1.661, LIGHT, weight=0.135)
    letters(f, "2", -7.198, -2.26, 5.63, 0.721, 0.803, LIGHT, weight=0.139)
    for y in (-5.67, 5.67):
        f.block(-6.81, y, 7.72, 0.119, 0.126, 0.234, STEEL)
        f.block(-6.81, y, 5.46, 0.119, 0.126, 2.39, STEEL)
    for s in (-1, 1):
        for i in range(7):
            y = s * (6.06 + i * 1.376)
            f.lathe(-8.36, y, [(0.131, 0.165), (1.092, 0.166)], SLATE, 8)
            f.lathe(-8.36, y, [(1.092, 0.164), (1.139, 0.166)], LIGHT, 8)
    # Project the fan of entrance paving and the covered route to Peninsula Square.
    f.face((-41, -28, 0.118), (-45, 37, 0.118), (5, 44, 0.118), (5, -37, 0.118), 105)
    route = [
        (6175.06, -917.94),
        (6183.45, -953.24),
        (6192.02, -990.67),
        (6191.1, -1003.61),
        (6187.3, -1013.03),
        (6181.21, -1021.1),
        (6157.22, -1038.71),
        (6128.22, -1060.12),
    ]
    last = None
    for index, (u, v) in enumerate(route[1:]):
        x, y = route[index]
        length = sqrt((x - u) ** 2 + (y - v) ** 2)
        t = Frame(x, y, atan2(v - y, u - x), key=51405)
        n = round(length / 4.82)
        for k in range(n + 1):
            p = length * k / n
            if k % 2 == 0 and k < n:
                for s in (-1, 1):
                    t.lathe(p, s * 3.58, [(0.16, 0.166), (4.68, 0.146)], STEEL, 8)
                    t.rail((p, s * 3.58, 3.91), (p, s * 2.27, 5.149), 0.089, WHITE)
            if k == 0:
                for s in (-1, 1):
                    t.rail((p, s * 3.906, 4.61), (length, s * 3.906, 4.61), 0.167, STEEL)
                    t.rail((p, s * 2.971, 4.84), (length, s * 2.971, 4.84), 0.091, LIGHT)
            new = []
            for j in range(-4, 5):
                zz = 5.43 - 0.813 * (j / 4) ** 2
                new.append(t.p(p, j * 0.976, zz))
                if len(new) > 1:
                    beam(new[-2], new[-1], 0.146, WHITE, t.key)
                    if last and k > 0:
                        quad(new[-2], new[-1], last[j + 4], last[j + 3], ICE, t.key)
            if k == 0 and last:
                continue
            last = new


CAMERAS = [
    ("The O2", (6481, -515, 179), (6077, -781, 34), 36),
    ("Millennium Dome", (5783, -1043, 256), (6088, -780, 25), 39),
    ("Dome cables", (6193, -856, 92), (6080, -782, 57), 41),
    ("Up at The O2", (6115, -848, 58), (6088, -780, 55), 45),
    ("Peninsula Square", (6196, -931, 1.94), (6181, -907, 4.83), 44),
    ("Greenwich Peninsula", (5943, -418, 47), (6061, -724, 36), 40),
]


def run():
    surface()
    for i in range(12):
        mast(i)
    vents()
    climb()
    entrance()
