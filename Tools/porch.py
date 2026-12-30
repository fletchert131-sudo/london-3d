# Design contribution, Claude Opus 5.6
import math
from wren import ASH, TRIM, SHADE, GILT, IRON, OAK, LEAD
from elizabeth import ogive

PINK, BLUE, BRICK, SPRING, APEX, RAKE = 238, 215, 174, 4.1, 10.7, 1.65


def arc(a, n=12):  # right half of a pointed arch; every order shares one centre
    r = a + 0.9
    e = math.acos(0.9 / r)
    return [(r * math.cos(e * k / n) - 0.9, SPRING + r * math.sin(e * k / n)) for k in range(n + 1)]


def quad(f, s, pts, m):
    f.face(*(pts if s > 0 else pts[::-1]), m)


def ring(f, x, y, z, r, w, m, n=12):
    p = [(x, y + r * math.cos(math.tau * k / n), z + r * math.sin(math.tau * k / n)) for k in range(n + 1)]
    for a, b in zip(p, p[1:]):
        f.rail(a, b, w, m)


def disc(f, x, y, z, r, m, n=12):
    p = [(x, y + r * math.cos(math.tau * k / n), z + r * math.sin(math.tau * k / n)) for k in range(n + 1)]
    for k in range(0, n, 2):
        f.face((x, y, z), p[k + 2], p[k + 1], p[k], m)


def bud(f, x, y, z, r, m=TRIM, petals=0):
    f.ball(x, y, z, r, r, r, m, 5, 3)
    for k in range(petals):
        t = math.tau * k / petals + math.pi / 2
        f.ball(x + 0.02, y + 1.7 * r * math.cos(t), z + 1.7 * r * math.sin(t), r, r, r, TRIM, 5, 3)


def shaft(f, x, y, m):
    f.block(x, y, 0.155, 0.25, 0.25, 0.5, ASH)
    f.lathe(x, y, [(0.655, 0.125), (0.72, 0.125), (0.76, 0.09), (0.82, 0.11), (0.87, 0.085)], TRIM, 10)
    f.lathe(x, y, [(0.87, 0.078), (3.6, 0.078)], m, 12)
    f.lathe(x, y, [(2.2, 0.08), (2.24, 0.11), (2.3, 0.11), (2.34, 0.08)], TRIM, 10)
    f.lathe(x, y, [(3.6, 0.08), (3.64, 0.105), (3.69, 0.082), (3.97, 0.135)], TRIM, 10)
    for i in (-1, 1):
        for j in (-1, 1):
            bud(f, x + i * 0.08, y + j * 0.08, 3.88, 0.05)
    f.block(x, y, 3.97, 0.27, 0.27, 0.13, TRIM)


def buttress(f, s):
    y = s * 3.06
    for z, h, w, d in (
        (0.155, 0.5, 0.88, 1.3),
        (0.655, 0.12, 0.82, 1.18),
        (0.775, 3.3, 0.74, 1.04),
        (4.075, 0.16, 0.88, 1.2),
        (4.235, 2.3, 0.7, 1.0),
        (6.535, 0.15, 0.84, 1.14),
        (6.685, 1.3, 0.62, 0.9),
        (7.985, 0.13, 0.78, 1.06),
    ):
        f.block(-d / 2, y, z, d, w, h, TRIM if h < 0.2 else ASH)
    for z, top, x in ((1.1, 3.3, -1.05), (4.5, 5.9, -1.01), (6.85, 7.4, -0.91)):  # blind lancets
        f.block(x, y, z, 0.03, 0.36, top - z, SHADE)
        for q in (-0.2, 0.2):
            f.limb((x - 0.03, y + q, z), (x - 0.03, y + q, top), 0.04, 0.04, PINK, 6)
        ogive(f, x - 0.03, y, top, 0.4, 0.36, 0.06, TRIM, 4)
        bud(f, x - 0.02, y, top + 0.1, 0.06)
    f.block(-0.53, y, 8.115, 0.56, 0.56, 0.55, ASH)
    for q in (-1, 1):
        f.rail((-0.84, y + q * 0.34, 8.13), (-0.84, y, 8.75), 0.09, TRIM)
        f.rail((-0.53 + q * 0.34, y + s * 0.31, 8.13), (-0.53, y + s * 0.31, 8.75), 0.09, TRIM)
    f.lathe(-0.53, y, [(8.665, 0.37), (8.73, 0.4), (8.79, 0.33), (10.5, 0.04)], ASH, 4, math.pi / 4)
    for k in range(16):
        t = (k // 4 + 0.5) / 4.4
        r = 0.35 - 0.29 * t
        a = math.pi / 4 + k * math.pi / 2
        bud(f, -0.53 + r * math.cos(a), y + r * math.sin(a), 8.79 + 1.71 * t, 0.055)
    f.lathe(-0.53, y, [(10.45, 0.04), (10.55, 0.1), (10.62, 0.04), (10.72, 0.12), (10.9, 0.01)], TRIM, 8)


def door(f):
    f.block(-0.55, 0, 0.155, 1.1, 2.68, 0.12, ASH)
    f.block(-0.175, 0, 0.155, 0.35, 2.68, 0.245, TRIM)
    f.block(-0.03, 0, 0.155, 0.06, 2.68, 3.95, SHADE)
    f.block(-0.14, 0, 3.65, 0.28, 2.68, 0.45, TRIM)
    for k in range(8):
        f.block(-0.08, (k - 3.5) * 0.29, 0.4, 0.08 + 0.02 * (k % 2), 0.275, 3.25, OAK)
    for k in range(9):
        bud(f, -0.29, (k - 4) * 0.29, 3.87, 0.065, ASH)
    f.rail((-0.135, 0, 0.4), (-0.135, 0, 3.65), 0.035, IRON)
    for s in (-1, 1):
        f.limb((-0.13, s * 1.24, 0.4), (-0.13, s * 1.24, 3.65), 0.06, 0.06, TRIM, 6)
        ring(f, -0.17, s * 0.15, 1.65, 0.08, 0.03, IRON, 8)
        for z in (0.95, 2.05, 3.15):  # strap hinges with split, curling tails
            f.rail((-0.15, s * 1.14, z), (-0.15, s * 0.2, z), 0.07, IRON)
            bud(f, -0.15, s * 0.2, z, 0.06, IRON)
            for q in (-1, 1):
                f.rail((-0.15, s * 0.8, z), (-0.15, s * 0.57, z + q * 0.18), 0.045, IRON)
                f.rail((-0.15, s * 0.57, z + q * 0.18), (-0.15, s * 0.42, z + q * 0.12), 0.04, IRON)


def michael(f):
    def chain(pts, m, x=-0.22):
        for (a, b, r), (c, d, q) in zip(pts, pts[1:]):
            f.limb((x, a, b), (x, c, d), r, q, m, 6)

    chain(
        [
            (0.98, 4.62, 0.02),
            (1.06, 4.42, 0.04),
            (0.8, 4.27, 0.07),
            (0.45, 4.36, 0.1),
            (0.1, 4.42, 0.12),
            (-0.3, 4.33, 0.11),
            (-0.62, 4.4, 0.085),
            (-0.78, 4.62, 0.07),
            (-0.62, 4.76, 0.06),
        ],
        ASH,
        -0.18,
    )
    for y, z in ((-0.42, 4.86), (-0.4, 4.69)):
        chain([(-0.62, 4.76, 0.05), (y, z, 0.015)], ASH)
    for y, z in ((0.55, 4.88), (0.76, 4.82), (0.92, 4.7)):
        chain([(0.38, 4.4, 0.05), (y, z, 0.015)], ASH, -0.16)
    chain([(-0.04, 4.98, 0.075), (-0.16, 4.5, 0.045)], TRIM)
    chain([(0.06, 4.98, 0.075), (0.24, 4.5, 0.045)], TRIM)
    chain([(0, 4.84, 0.16), (0, 5.1, 0.095), (0, 5.36, 0.13)], TRIM)
    bud(f, -0.25, 0, 5.54, 0.085)
    chain([(-0.1, 5.34, 0.055), (-0.366, 5.42, 0.035)], TRIM, -0.26)
    chain([(0.1, 5.34, 0.055), (0.28, 5.12, 0.035)], TRIM)
    chain([(-0.28, 5.72, 0.018), (-0.55, 4.78, 0.022)], GILT, -0.29)
    bud(f, -0.23, 0.3, 5.1, 0.12, PINK)
    ring(f, -0.17, 0, 5.54, 0.15, 0.03, GILT, 8)
    for s in (-1, 1):
        for k, n in enumerate((0.58, 0.6, 0.64, 0.58, 0.46)):
            t = math.radians(58 - 22 * k)
            chain(
                [(s * 0.1, 5.3, 0.055), (s * (0.1 + n * math.cos(t)), 5.3 + n * math.sin(t), 0.025)], TRIM, -0.14
            )


def porch(f):
    door(f)
    for (a, b), (c, d) in zip(arc(1.34), arc(1.34)[1:]):
        f.face((-0.1, -a, b), (-0.1, -c, d), (-0.1, c, d), (-0.1, a, b), SHADE)
    michael(f)
    for s in (-1, 1):
        buttress(f, s)
        for i in range(4):  # four receding orders, each with its nook shaft and roll
            a, x = 1.34 + 0.3 * i, -0.28 - 0.24 * i
            w = 0.46 if i == 3 else 0.3
            back = x + 0.24 if i else 0
            f.block(x / 2, s * (a + w / 2), 0.155, -x, w, SPRING - 0.155, ASH)
            shaft(f, x - 0.11, s * (a + 0.15), TRIM if i % 2 else PINK)
            p, q, r = arc(a), arc(a + w), arc(a + 0.15)
            for k in range(12):
                (y0, z0), (y1, z1), (u0, v0), (u1, v1) = p[k], p[k + 1], q[k], q[k + 1]
                m = TRIM if (k + i) % 2 else (ASH, PINK, BRICK, ASH)[i]
                quad(f, s, [(x, s * y0, z0), (x, s * y1, z1), (x, s * u1, v1), (x, s * u0, v0)], m)
                quad(f, s, [(x, s * y0, z0), (back, s * y0, z0), (back, s * y1, z1), (x, s * y1, z1)], ASH)
                f.limb(
                    (x - 0.07, s * r[k][0], r[k][1]),
                    (x - 0.07, s * r[k + 1][0], r[k + 1][1]),
                    0.065,
                    0.065,
                    PINK if i == 2 else TRIM,
                    5,
                )
        hood, wall = arc(2.66), [(2.74, SPRING)] + arc(2.64)
        for (a, b), (c, d) in zip(hood, hood[1:]):
            f.limb((-1.02, s * a, b), (-1.02, s * c, d), 0.06, 0.06, TRIM, 5)
        for a, b in arc(2.54)[1:]:
            bud(f, -1.03, s * a, b, 0.052)
        for (a, b), (c, d) in zip(wall, wall[1:]):
            quad(
                f,
                s,
                [
                    (-0.92, s * c, d),
                    (-0.92, s * c, APEX - RAKE * c),
                    (-0.92, s * a, APEX - RAKE * a),
                    (-0.92, s * a, b),
                ],
                ASH,
            )
        foot = APEX - RAKE * 2.72
        quad(f, s, [(-0.92, 0, APEX), (0, 0, APEX), (0, s * 2.72, foot), (-0.92, s * 2.72, foot)], LEAD)
        f.rail((-0.86, s * 2.72, foot), (-0.86, 0, APEX), 0.3, TRIM)
        f.rail((-1.02, s * 2.72, foot), (-1.02, 0, APEX), 0.09, PINK)
        for k in range(7):  # crockets climbing the gable
            y = 2.45 - 0.35 * k
            bud(f, -0.88, s * (y + 0.18), APEX - RAKE * y + 0.11, 0.105)
        for y, z, r in ((1.8, 6.9, 0.24), (1.2, 7.75, 0.32)):  # carved spandrel roundels
            disc(f, -0.935, s * y, z, r, SHADE, 10)
            ring(f, -0.95, s * y, z, r, 0.06, TRIM, 10)
            bud(f, -0.97, s * y, z, r * 0.28, GILT, 5)
        bud(f, -0.94, s * 2.33, 6.32, 0.065)
        bud(f, -0.94, s * 0.62, 7.98, 0.07, TRIM, 3)
    disc(f, -0.935, 0, 8.75, 0.66, BLUE, 16)
    ring(f, -0.97, 0, 8.75, 0.66, 0.1, TRIM, 16)
    for y, z in ((0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3)):
        ring(f, -0.96, y, 8.75 + z, 0.25, 0.055, TRIM, 8)
    bud(f, -0.98, 0, 8.75, 0.09, GILT, 4)
    f.lathe(
        -0.86,
        0,
        [(10.7, 0.17), (10.95, 0.09), (11.2, 0.07), (11.28, 0.16), (11.36, 0.07), (11.6, 0.13), (11.9, 0.01)],
        TRIM,
        10,
    )
    for a, b in ((0.15, 0), (-0.15, 0), (0, 0.15), (0, -0.15)):
        bud(f, -0.86 + a, b, 11.42, 0.085)
