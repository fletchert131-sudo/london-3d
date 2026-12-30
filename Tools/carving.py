# Design contribution, Claude Opus 5.6
"""Shipwrights Arms caryatid and projecting oval sign."""

from math import sin, cos, pi, exp, hypot
from mesh import tri

NAVY, CREAM, STONE, GOLD, RED = 215, 172, 171, 217, 223


def surf(f, p, nu, nv, m):
    g = [[p(i / nu, j / nv) for i in range(nu + 1)] for j in range(nv + 1)]
    for r, s in zip(g, g[1:]):
        for i in range(nu):
            f.face(r[i], r[i + 1], s[i + 1], s[i], m)


def lerp(t, rows):
    for a, b in zip(rows, rows[1:]):
        if t <= b[0]:
            k = (t - a[0]) / (b[0] - a[0])
            return [q + (r - q) * k for q, r in zip(a[1:], b[1:])]
    return rows[-1][1:]


def caryatid(f):
    C, S = CREAM, STONE

    def skirt(u, v):  # knees push out; U folds hang between them
        z = 0.045 + 0.465 * v
        y = (0.115 + 0.215 * (1 - v**4)) * cos(pi * u)
        fall = 0.10 if z > 0.34 else 0.22
        knee = 0.085 * exp(-(((abs(y) - 0.19) / 0.085) ** 2) - ((z - 0.34) / fall) ** 2)
        mid = exp(-((y / 0.13) ** 2)) * min(1, max(0, (z - 0.08) / 0.12))
        pleat = cos(22 * pi * u)
        fold = (1 - mid) * (0.004 + 0.009 * (1 - v)) * pleat + mid * 0.011 * cos(75 * (z - 3.5 * y * y))
        return -(0.175 + knee + fold) * abs(sin(pi * u)) ** 0.5, y, z + 0.011 * pleat * (1 - v) ** 6

    def torso(u, v):
        a, z = 2 * pi * u, 0.47 + 0.28 * v
        ry, rx = lerp(
            v,
            [
                (0, 0.105, 0.075),
                (0.2, 0.10, 0.072),
                (0.5, 0.128, 0.082),
                (0.75, 0.145, 0.078),
                (0.88, 0.125, 0.062),
                (1, 0.036, 0.034),
            ],
        )
        y, front = -ry * sin(a), max(0, cos(a))
        x = -0.10 - 0.035 * v - rx * cos(a)
        x -= front * 0.024 * exp(-(((abs(y) - 0.06) / 0.042) ** 2) - ((z - 0.635) / 0.045) ** 2)
        return x - front * (1 - v) * 0.009 * cos(120 * (z - 0.9 * abs(y))), y, z

    def peplum(u, v):
        a, w = 2 * pi * u, 1 - v
        k = 1 + 0.07 * w * cos(10 * a)
        return (
            -0.10 - (0.08 + 0.035 * w) * k * cos(a),
            -(0.108 + 0.05 * w) * k * sin(a),
            0.41 + 0.12 * v + 0.014 * w * cos(10 * a),
        )

    def girdle(u, v):
        a, b = 2 * pi * u, 2 * pi * v
        return (
            -0.107 - (0.083 + 0.009 * cos(b)) * cos(a),
            -(0.110 + 0.009 * cos(b)) * sin(a),
            0.528 + 0.011 * sin(b),
        )

    f.block(-0.145, 0, 0, 0.29, 0.72, 0.03, S)
    surf(f, skirt, 66, 22, C)
    surf(f, torso, 36, 15, C)
    surf(f, peplum, 40, 4, C)
    surf(f, girdle, 28, 4, S)
    for s in (-1, 1):

        def drape(u, v):  # mantle falling from the raised arm
            t = 1 - u if s > 0 else u
            y, w = 0.12 + 0.46 * t, 1 - v
            wave = cos(12 * pi * t)
            drop = 0.05 + 0.26 * (1 - t) ** 1.3 + 0.014 * wave
            return (
                -0.105 - 0.03 * v - 0.02 * wave * (1 - 0.6 * v),
                s * y,
                0.70 + max(0, y - 0.4) * 1.085 - drop * w,
            )

        surf(f, drape, 36, 7, C)
        shoulder, elbow, wrist = (-0.135, s * 0.125, 0.70), (-0.16, s * 0.40, 0.70), (-0.15, s * 0.635, 0.955)
        f.limb(shoulder, elbow, 0.046, 0.036, C, 10)
        f.limb(elbow, wrist, 0.034, 0.021, C, 10)
        f.limb(wrist, (-0.15, s * 0.665, 1.005), 0.021, 0.023, C, 10)
        f.ball(*shoulder, 0.048, 0.048, 0.046, C)
        f.ball(*elbow, 0.036, 0.037, 0.036, C)
        f.ball(-0.15, s * 0.675, 1.014, 0.034, 0.042, 0.026, C, 8, 5)
        for d in (-0.024, -0.008, 0.008, 0.024):
            f.limb(
                (-0.15 + d, s * 0.70, 1.022),
                (-0.15 + d * 1.2, s * (0.767 - abs(d) * 0.4), 1.025),
                0.009,
                0.007,
                C,
            )
        f.limb((-0.176, s * 0.665, 1.015), (-0.200, s * 0.64, 1.027), 0.010, 0.007, C)
        for j in range(3):  # chiton sleeve buttons
            f.ball(-0.178 - 0.004 * j, s * (0.18 + 0.075 * j), 0.722, 0.008, 0.009, 0.008, S, 6, 4)
        f.ball(-0.225, s * 0.17, 0.047, 0.05, 0.032, 0.019, C, 10, 4)
        f.ball(-0.201, s * 0.018, 0.868, 0.005, 0.009, 0.0045, C, 6, 4)
        f.limb((-0.206, s * 0.007, 0.880), (-0.196, s * 0.028, 0.881), 0.003, 0.002, C)
        for j in range(5):  # ringlets
            f.ball(-0.15 - 0.003 * j, s * (0.050 + 0.004 * j), 0.848 - 0.021 * j, 0.014, 0.012, 0.014, C, 6, 4)
    f.limb((-0.135, 0, 0.735), (-0.145, 0, 0.81), 0.036, 0.032, C, 10)
    f.ball(-0.155, 0, 0.86, 0.052, 0.046, 0.064, C, 18, 12)
    f.ball(-0.135, 0, 0.878, 0.056, 0.057, 0.062, C, 16, 8)
    f.ball(-0.11, 0, 0.935, 0.03, 0.034, 0.026, C)
    f.limb((-0.205, 0, 0.876), (-0.212, 0, 0.850), 0.004, 0.0075, C)
    f.ball(-0.202, 0, 0.8345, 0.005, 0.011, 0.0028, S, 8, 4)
    f.ball(-0.201, 0, 0.8295, 0.005, 0.009, 0.003, S, 8, 4)
    f.ball(-0.192, 0, 0.812, 0.012, 0.015, 0.010, C, 8, 4)
    for i in range(11):  # curls framing the brow
        a = pi * i / 10
        f.ball(-0.168 - 0.012 * sin(a), 0.052 * cos(a), 0.872 + 0.052 * sin(a), 0.013, 0.011, 0.012, C, 7, 4)


def board(f):
    T, N = 0.034, 56

    def oval(a, w, h):
        return w * cos(a), h * sin(a)

    surf(f, lambda u, v: (T * (2 * v - 1), *oval(2 * pi * u, 0.498, 0.623)), N, 1, NAVY)
    for s in (-1, 1):  # half-turn: ship sails right on both faces

        def P(q, e):
            return s * (T + e), s * q[0], q[1]

        def poly(pts, e, m):
            for b, c in zip(pts[1:], pts[2:]):
                tri(f.p(*P(pts[0], e)), f.p(*P(b, e)), f.p(*P(c, e)), m, f.key)

        def strip(bot, top, e, m):
            for i in range(len(bot) - 1):
                poly([bot[i], bot[i + 1], top[i + 1], top[i]], e, m)

        def line(a, b, w, e, m):
            dx, dz = b[0] - a[0], b[1] - a[1]
            k = w / 2 / hypot(dx, dz)
            x, z = -dz * k, dx * k
            poly([(a[0] - x, a[1] - z), (b[0] - x, b[1] - z), (b[0] + x, b[1] + z), (a[0] + x, a[1] + z)], e, m)

        poly([oval(2 * pi * i / N, 0.498, 0.623) for i in range(N)], 0, NAVY)
        surf(
            f,
            lambda u, v: P(
                oval(2 * pi * u, 0.48 + 0.0185 * cos(pi * v), 0.605 + 0.0185 * cos(pi * v)), 0.0185 * sin(pi * v)
            ),
            N,
            5,
            GOLD,
        )
        surf(
            f,
            lambda u, v: P(oval(2 * pi * u, 0.439 + 0.006 * (1 - v), 0.564 + 0.006 * (1 - v)), 0.002),
            N,
            1,
            GOLD,
        )
        hs = [-0.27 + 0.052 * i for i in range(11)]
        deck = [(h, -0.205 + 0.75 * h * h) for h in hs]
        strip([(h * 0.86, -0.31 + 2.4 * abs(h) ** 3) for h in hs], deck, 0.005, CREAM)
        strip([(h, z - 0.030) for h, z in deck], [(h, z - 0.018) for h, z in deck], 0.0065, GOLD)
        for h in (-0.16, -0.08, 0, 0.08, 0.16):
            line((h - 0.009, -0.247 + 0.75 * h * h), (h + 0.009, -0.247 + 0.75 * h * h), 0.014, 0.0065, NAVY)
        line((0.23, -0.17), (0.37, -0.065), 0.011, 0.004, GOLD)
        for h, top, w in ((-0.17, 0.32, 0.070), (0, 0.44, 0.088), (0.16, 0.34, 0.070)):
            line((h, -0.20), (h, top), 0.010, 0.003, GOLD)
            poly([(h, top - 0.028), (h + 0.075, top - 0.012), (h, top)], 0.004, RED)
            for d in (-1, 1):
                line((h + d * 0.055, -0.185), (h, top - 0.05), 0.003, 0.002, GOLD)
            for lo, hi, a, b in ((0.04, 0.36, 1, 0.88), (0.40, 0.67, 0.84, 0.68), (0.71, 0.89, 0.62, 0.46)):
                z0, z1 = -0.18 + (top + 0.18) * lo, -0.18 + (top + 0.18) * hi
                q = [-1 + 0.4 * i for i in range(6)]
                strip(
                    [(h + 0.010 + i * w * a, z0 + 0.020 * (1 - i * i)) for i in q],
                    [(h + i * w * b, z1) for i in q],
                    0.006,
                    CREAM,
                )
                line((h - w * b - 0.010, z1), (h + w * b + 0.010, z1), 0.008, 0.0075, GOLD)
        for a, b in (((0.36, -0.07), (0.16, 0.30)), ((-0.17, 0.29), (0, 0.40)), ((0, 0.40), (0.16, 0.31))):
            line(a, b, 0.003, 0.002, GOLD)
        poly([(0.250, -0.125), (0.350, -0.062), (0.225, 0.13)], 0.005, CREAM)
        poly([(-0.325, -0.10), (-0.245, -0.12), (-0.245, 0.02), (-0.300, 0.055)], 0.005, CREAM)
        for z, w, m in ((-0.305, 0.35, CREAM), (-0.362, 0.31, GOLD), (-0.420, 0.26, CREAM)):
            q = [-1 + i / 12 for i in range(25)]
            crest = [(w * i, z + 0.013 * cos(6 * pi * i)) for i in q]
            strip([(h, y - 0.013 * (1 - abs(i) ** 3) - 0.001) for i, (h, y) in zip(q, crest)], crest, 0.009, m)
