"""Station, river and low contextual silhouettes. No additional map area."""

from mesh import *


def watercraft():

    theta = -0.224

    def at(u, v, z):
        return (220 + u * cos(theta) - v * sin(theta), -377 + u * sin(theta) + v * cos(theta), z)

    def eb(u, v, z, w, d, h, m):
        box(*at(u, v, z), w, d, h, m, 400, theta)

    outline = [
        (-87, 0),
        (-72, -8),
        (-54, -10),
        (48, -10),
        (69, -8),
        (89, 0),
        (69, 8),
        (48, 10),
        (-54, 10),
        (-72, 8),
    ]
    loft([[at(x * t, y * t, z) for x, y in outline] for z, t in [(-6.8, 0.9), (0.5, 1)]], 18, 776)
    eb(0, 0, 0.5, 107, 17, 2.4, 18)
    eb(7, 0, 3, 53, 14, 4, 34)
    eb(25, 0, 7, 13, 12, 9, 18)
    for u in (-8, 8):
        shaft(*at(u, 0, 6), 10, 2.7, 18, 57)
        shaft(*at(u, 0, 16), 1, 2.84, 14, 57)
    for u in (33, -25):
        beam(at(u, 0, 6), at(u, 0, 33), 0.72, 14, 4)
        for sign in (-1, 1):
            beam(at(u + sign * 5, sign * 3, 6), at(u, 0, 23), 0.38, 18, 4)
        for z in (19, 23, 28, 32):
            eb(u, 0, z, 1, 11, 0.27, 14)
    for u in (48, 62, -44, -59):
        eb(u, 0, 1 if abs(u) > 55 else 3, 8, 9, 3.8, 18)
        sign = 1 if u > 0 else -1
        for v in (-2, 0, 2):
            beam(at(u, v, 4.7), at(u + sign * 12, v, 6.5), 0.31, 14, 4)

    for x, y, f in [
        (-512, -116, -0.14),
        (-133, -273, -0.24),
        (92, -327, -0.32),
        (417, -314, -0.43),
        (-665, -167, -0.29),
    ]:
        box(x, y, -6, 24, 5, 1.1, 14, 0, f)
        box(x, y, -4.9, 18, 4.8, 2.1, 35, 0, f)
        box(x, y, -2.8, 18.8, 5.2, 0.24, 13, 0, f)
        box(x, y, -2.56, 8, 3.8, 0.6, 17, 0, f)


def skyline():

    rnd = random.Random(720)
    U = rnd.uniform

    for sign, start, mid, width in [(1, 740, -545.91, 130.30), (-1, -740, -88.12, 107.82)]:

        def edge(x):
            d = abs(x) - 740
            w = width + 22 * math.sin(d * 0.003)
            y = mid - sign * math.sin(d * 0.0022) * 192
            return y - w, y + w

        for j in range(194):
            x = start + sign * j * 15
            X = x + sign * 15
            for k in [0, 1]:
                y = edge(x)[k]
                Y = edge(X)[k]
                top = 3600 * (2 * k - 1)
                quad((x, y, 0), (X, Y, 0), (X, top, 0), (x, top, 0), 45, j)
                quad((x, y, 0), (X, Y, 0), (X, Y, -6), (x, y, -6), 18, j)
    for y, t in [(-865, -3600), (905, 3600)]:
        quad((-740, y, 0), (740, y, 0), (740, t, 0), (-740, t, 0), 45, 1)

    for i in range(19000):
        x = U(-3080, 3080)
        y = U(-3060, 3060)
        if -763 < x < 763 and -887 < y < 928:
            continue
        if abs(x) > 710:
            sign = 1 if x > 0 else -1
            d = abs(x) - 740
            mid = -545.91 if sign > 0 else -88.12
            if abs(y - mid + sign * math.sin(d * 0.0022) * 192) < (160 if sign > 0 else 135) + 22 * math.sin(
                d * 0.003
            ):
                continue
        w = U(11, 39)
        depth = U(14, 43)
        H = U(6, 23) + 7 * sin(x * 0.007) * cos(y * 0.004)
        if rnd.random() < 0.05:
            H += U(10, 29)
        if H < 5:
            continue
        a = U(-0.34, 0.34) + int(x // 250 + y // 400) * 0.21
        z = min(H, 38)
        box(x, y, -0.3, w, depth, z + 0.3, 40 + i % 5, i, a)
        if abs(x) < 1620 and abs(y) < 1550:
            box(x, y, z, w * U(0.22, 0.72), depth * U(0.32, 0.74), U(1, 3.2), 40 + (i + 2) % 5, i + 7100, a)
            box(x + w * 0.29, y, z, 2.1, 3.2, 1.2, 40, i + 8100, a)


def station():

    for j in range(12):
        prev = None
        for x in range(0, 581, 10):
            X = -86 + 3 * j + x
            Y = -521 - j * 11.55 - 0.285 * x - 0.00019 * x * x
            if Y < -855:
                break
            if prev:
                a, b = prev
                u = 0.285 + 0.00038 * x
                if x < 263:

                    def section(t, k):
                        return [
                            (t, k + 5.8 * math.cos(m * pi / 7), 14.5 + 3.5 * math.sin(m * pi / 7))
                            for m in range(8)
                        ]

                    r, s = section(a, b), section(X, Y)
                    for m in range(7):
                        quad(r[m], r[m + 1], s[m + 1], s[m], 13 if m not in (2, 3) else 12, 881)
                        beam(r[m], s[m], 0.11, 18, 7)
                        beam(r[m], r[m + 1], 0.135, 14, 7)
                    beam(r[0], s[0], 0.48, 14, 1)
                else:
                    for sign in (-1, 1):
                        t = sign * 4
                        beam((a, b + t, 13.9), (X, Y + t, 13.9), 1.24, 18, 6)
                    for t in (-1, 1):
                        beam((a, b + t, 14.15), (X, Y + t, 14.15), 0.17, 13, 1)
                quad((a, b + 5.9, 13.85), (a, b - 5.9, 13.85), (X, Y - 5.9, 13.85), (X, Y + 5.9, 13.85), 14, 8)
                if x == 10 or x % 50 == 0:
                    box(a, b, 0, 0.61, 0.6, 14, 13, 1)
            prev = (X, Y)
