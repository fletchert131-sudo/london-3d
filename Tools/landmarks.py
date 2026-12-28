"""Landmark envelopes in metres, with east, north and up as the local axes."""

import math
from math import cos, sin, pi, radians, hypot
from mesh import quad, tri, beam, box, loft


def towers():
    shard()
    gherkin()
    fenchurch()
    leadenhall()
    scalpel()


def shard():
    seed, Z, ax, ay = 101, 346.0, -140.0, -609.0
    P = [
        (-141, -573),
        (-165, -594),
        (-174, -620),
        (-155, -633),
        (-136, -646),
        (-118, -635),
        (-108, -601),
        (-123, -586),
    ]

    def inset_point(p, z, inset):
        k = 1 - z / Z - inset / 28.0
        return (ax + (p[0] - ax) * k, ay + (p[1] - ay) * k, z)

    loft([[inset_point(p, z, 1.6) for p in P] for z in (0, 244)], 11, seed)

    blades = [
        (310, 305, 0.5, 1.3, 1.3),
        (254, 260, 0.0, -1.2, 1.3),
        (235, 231, 0.0, -0.6, -0.3),
        (304, 310, 1.0, 1.5, 1.3),
        (254, 249, 0.0, -0.6, -1.0),
        (284, 290, 0.3, 1.3, -0.3),
        (310, 306, 0.9, 0.8, 1.5),
        (248, 252, 0.0, -0.6, -0.6),
    ]
    for i, (z0, z1, off, e0, e1) in enumerate(blades):
        A, B = P[i], P[(i + 1) % 8]
        L = hypot(B[0] - A[0], B[1] - A[1])
        ex, ey = (B[0] - A[0]) / L, (B[1] - A[1]) / L
        nx, ny = ey, -ex

        def blade_point(p, z, along, o, extra=0.0):
            s = 1 - z / Z
            m = along * (0.3 + 0.7 * s) + extra
            return (ax + (p[0] - ax) * s + ex * m + nx * o, ay + (p[1] - ay) * s + ey * m + ny * o, z)

        loft(
            [
                [
                    blade_point(A, a, -e0, off),
                    blade_point(B, b, e1, off),
                    blade_point(B, b, e1, off - 0.45),
                    blade_point(A, a, -e0, off - 0.45),
                ]
                for a, b in ((5.5, 5.5), (z0, z1))
            ],
            10,
            seed,
        )
        if e0 > 0:
            beam(
                blade_point(A, 5.5, -e0, off - 0.22, -0.3),
                blade_point(A, z0, -e0, off - 0.22, -0.3),
                0.5,
                13,
                seed,
            )
        if e1 > 0:
            beam(
                blade_point(B, 5.5, e1, off - 0.22, 0.3), blade_point(B, z1, e1, off - 0.22, 0.3), 0.5, 13, seed
            )

        for j in range(1, 8):
            z = 245.0 + 7.3 * j
            if min(z0, z1) > z:
                beam(blade_point(A, z, -e0, off + 0.08), blade_point(B, z, e1, off + 0.08), 0.19, 13, seed)

        quad(
            inset_point(A, 0.4, 1.35),
            inset_point(B, 0.4, 1.35),
            inset_point(B, 5, 1.35),
            inset_point(A, 5, 1.35),
            20,
            seed,
        )
        beam(inset_point(A, 0, 0.2), inset_point(A, 5.3, 0.2), 0.8, 13, seed)

    lev = [244 + 8 * j for j in range(8)]
    for i in range(8):
        A, B = P[i], P[(i + 1) % 8]
        beam(inset_point(A, 244, 1.6), inset_point(A, 300, 1.6), 0.45, 13, seed)
        for j in range(1, 8):
            beam(inset_point(A, lev[j], 1.6), inset_point(B, lev[j], 1.6), 0.3, 13, seed)
            if (i + j) % 2:
                beam(inset_point(A, lev[j - 1], 1.6), inset_point(B, lev[j], 1.6), 0.24, 13, seed)

    box(ax, ay, 244, 3.4, 3.4, 46, 14, seed)
    for j in range(12):
        z = 245 + j * 3.92
        r = 4.85 - j * 0.235
        box(ax, ay, z, r * 2, r * 2, 0.23, 18, seed)
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            beam(
                (ax + sx * r, ay + sy * r, z),
                (ax + sx * (r - 0.235), ay + sy * (r - 0.235), z + 3.92),
                0.205,
                13,
                seed,
            )
            if j % 2 == 0:
                beam(
                    (ax + sx * r, ay + sy * r, z),
                    (ax - sy * (r - 0.235), ay + sx * (r - 0.235), z + 3.92),
                    0.19,
                    13,
                    seed,
                )
    for j in range(4):
        beam((-144 + j * 0.45, -612, 244), (-142 + j * 0.27, -610.6, 294), 0.23, 18 if j % 2 else 13, seed)
    box(ax, ay, 290, 0.7, 0.7, 0.7, 21, seed)


def gherkin():
    from mesh import shaft, ring, cap

    gx, gy = 289.5, 503.5

    def at(k, z, r):
        a = radians(5 * k)
        return gx + cos(a) * r, gy + sin(a) * r, z

    def rad(z):
        if z < 70:
            return 28.075 - 3.58 * ((70 - z) / 70) ** 2
        q = (z - 70) / 110
        return 28.075 * math.sqrt(max(0, 1 - q * q)) * (1 - 0.063 * q**3)

    def band(z, r, w, h, m):
        loft([ring(gx, gy, z, r, 72), ring(gx, gy, z + h, r + w, 72)], m, 202)

    def rib(a, b, w, m=70):
        beam(a, b, w, m, 202)

    base = 8.4
    stop = 155.28
    levels = [base + j * 2.04 for j in range(73)]
    start = math.asin((stop - 70) / 110)
    end = math.acos(1.2 / (28.075 * 0.937))
    levels.extend(70 + 110 * math.sin(start + (end - start) * j / 14) for j in range(1, 15))

    def radius(i):
        return 1.2 if i == len(levels) - 1 else rad(levels[i])

    def point(i, k, delta=0):
        return at(k + (i % 2) * 0.5, levels[i], radius(i) + delta)

    for i, (lo, hi) in enumerate(zip(levels, levels[1:])):
        offset = i % 2
        for j in range(72):
            a, b = point(i, j), point(i, j + 1)
            c, d = point(i + 1, j + offset), point(i + 1, j + offset - 1)
            tri(a, b, c, 16, 4000 + i)
            tri(a, c, d, 16, 4000 + i)
        for side in [-1, 1]:
            for k in range(0, 72, 4):
                x = k + side * i * 0.5
                y = k + side * (i + 1) * 0.5
                r = 0.078 if i < 72 else 0.031
                w = (0.105 if side < 0 else 0.19) if i < 72 else max(0.032, 0.119 * radius(i) / 16.0)
                rib(at(x, lo, radius(i) + r), at(y, hi, radius(i + 1) + r), w, 70 if side > 0 or i > 71 else 71)
        if i in (0, 1, 71, 72, 75, 78, 82):
            for j in range(72):
                rib(
                    point(i, j, 0.064),
                    point(i, j + 1, 0.064),
                    0.177 if i < 74 else 0.073,
                    71 if i == 71 else 70,
                )
    cap([[point(len(levels) - 1, k) for k in range(72)]], 72, 202)
    shaft(gx, gy, levels[-1], 0.077, 1.19, 72, 202, 36)
    shaft(gx, gy, 179.96, 0.39, 0.36, 14, 202)
    shaft(gx, gy, 180.25, 3.25, 0.064, 71, 202)
    shaft(gx, gy, 183.45, 0.22, 0.136, 21, 202)
    band(0, 21.87, 0.33, 8.45, 73)
    band(8.19, rad(base) - 0.02, 0, 0.21, 71)
    for j in range(18):
        k = 4 * j + 2
        a = at(k, 0, 24.53)
        shaft(*a, 1.05, 0.46, 17, 202)
        for sign in (-1, 1):
            rib(a, at(k + sign * 2, base, rad(base) + 0.18), 0.63, 70)
            rib(at(k + sign * 2.02, 0.03, 22.1), at(k + sign * 2.02, 8.25, 22.22), 0.155, 71)
        if j % 3 == 1:
            angle = radians(k * 5)
            cx, cy, h = at(k, 3.84, 23.46)
            box(cx, cy, h, 4.4, 7.1, 0.21, 71, 202, angle)
            for q in (-1, 1):
                rib(at(k + q * 1.47, 3.98, 25.27), at(k + q * 1.47, 6.11, 22.31), 0.05, 70)
        for q in range(4):
            rib(at(k + q, 3.67, 22.11), at(k + q + 1, 3.67, 22.11), 0.11, 70)
    for k in (5, 17, 29, 41, 53, 65):
        for j in range(-4, 4):
            a, b = at(k + 0.55 * j, 0.47, 29.45), at(k + 0.55 * (j + 1), 0.47, 29.45)
            rib((a[0], a[1], 0.227), (b[0], b[1], 0.227), 0.46, 18)
            rib(a, b, 0.19, 17)


def fenchurch():
    theta = -0.165
    ca, sa = cos(theta), sin(theta)

    def world(x, y, z):
        return (66 + x * ca - y * sa, 144 + x * sa + y * ca, z)

    def point(f, g, z, offset=0):
        t = min(1, z / 138)
        w = 22.15 + 3.61 * t + 1.85 * t * t
        back = 24.6 + 10.8 * t**1.64
        front = -24.75 - 9.2 * t**1.98
        centre = (front + back) * 0.5
        x = f * (w + 1.85 * (1 - g * g) + offset)
        y = centre + g * ((back - front) * 0.5 - 2.37 * (1 - f * f))
        return world(x, y, z)

    def outline(z, inset):
        return (
            [point(i / 10, -1, z, inset) for i in range(-10, 10)]
            + [point(1, i / 12, z, inset) for i in range(-12, 12)]
            + [point(-i / 10, 1, z, inset) for i in range(-10, 10)]
            + [point(-1, -i / 12, z, inset) for i in range(-12, 12)]
        )

    def slab(z, h, m):
        loft([outline(z, 0.1), outline(z + h, 0.1)], m, 303)

    box(*world(0, 0, 0), 40, 40, 9.2, 20, 303, theta)
    for s in (-1, 1):
        for i in range(-2, 3):
            beam(world(9 * i, s * 21.75, 0), point(i * 0.39, s, 9), 0.81, 13, 303)
        for j in range(-3, 4):
            beam(world(s * 22, 6.7 * j, 0), point(s, j / 3, 9), 0.79, 13, 303)
    slab(8.1, 1.1, 14)
    slab(9.2, 0.34, 13)
    heights = [9.54 + 4.01 * k for k in range(33)]
    loft([outline(z, 0) for z in heights], 50, 303)

    def hood(f, g):
        peak = 159.8 - 5.55 * (g - 0.12) ** 2 - 2.16 * max(-g, 0)
        return peak - 9.3 * (1 - math.sqrt(max(0, 1 - f * f)))

    def roof(a, g, dr=0):
        f = sin(a * pi / 2)
        return point(f, g, hood(f, g) + dr * cos(a * pi / 2), dr)

    for s in (-1, 1):
        for z in heights:
            rail = [point(i / 10, s, z) for i in range(-10, 11)]
            for a, b in zip(rail, rail[1:]):
                beam(a, b, 0.15 if z < 137 else 0.53, 14, 303)
        for k in range(-16, 16):
            a, b = k / 16, (k + 1) / 16
            top = roof(a, s)
            foot = point(sin(a * pi / 2), s, heights[-1])
            quad(foot, point(sin(b * pi / 2), s, heights[-1]), roof(b, s), top, 51, 303)
            beam(top, roof(b, s), 0.89, 52, 303)
            beam(foot, top, 0.18, 52, 303)
        for j in (-1, 1):
            rim = [point(j, s, z, 0.3) for z in heights] + [roof(j, s, 0.28)]
            for a, b in zip(rim, rim[1:]):
                beam(a, b, 0.98, 52, 303)
        for i in range(24):
            a, b = i / 12 - 1, (i + 1) / 12 - 1
            quad(point(s, a, heights[-1]), point(s, b, heights[-1]), roof(s, b), roof(s, a), 51, 303)
    for i in range(32):
        a, b = i / 16 - 1, (i + 1) / 16 - 1
        for j in range(24):
            l, h = j / 12 - 1, (j + 1) / 12 - 1
            quad(roof(a, l), roof(b, l), roof(b, h), roof(a, h), 51, 303)
    for j in range(1, 39):
        g = j / 19.5 - 1
        arc = (
            [point(-1, g, z, 0.52) for z in heights[::2]]
            + [roof(i / 14, g, 0.54) for i in range(-14, 15)]
            + [point(1, g, z, 0.52) for z in reversed(heights[::2])]
        )
        for a, b in zip(arc, arc[1:]):
            beam(a, b, 0.41, 52, 303)
    for j in (-1, 1):
        for s in (-1, 1):
            beam(roof(j * 0.56, s * 0.65, 0.78), roof(j * 0.56, s * 0.27, 0.78), 0.6, 13, 303)
    box(*world(0, 6, 159.5), 9, 10, 0.79, 14, 303, theta)
    for x in (-4, 4):
        beam(world(x, 5, 160), world(x, 5, 162.4), 0.18, 13, 303)
        beam(world(x, 5, 162.4), world(x, 5, 162.75), 0.31, 21, 303)


def leadenhall():
    seed = 404

    def south_edge(z):
        return 408.7 + 36.6 * z / 224.0

    def frame_point(x, z):
        return (x, south_edge(z), z)

    loft(
        [
            [
                (130.4, south_edge(z) + 0.9, z),
                (175.6, south_edge(z) + 0.9, z),
                (175.6, 452.5, z),
                (130.4, 452.5, z),
            ]
            for z in (28, 224.5)
        ],
        10,
        seed,
    )

    box(153, 444.5, 0, 38, 16, 9, 20, seed)
    box(153, 443.5, 9, 40, 18, 19, 12, seed)
    box(153, 428.5, 19, 40, 12, 9, 12, seed)

    xs = [129.7, 145.3, 160.7, 176.3]
    for x in xs:
        beam(frame_point(x, 0), frame_point(x, 224), 0.95, 14, seed)
    for i in range(1, 9):
        z = 28 * i
        beam(frame_point(xs[0], z), frame_point(xs[3], z), 0.8, 14, seed)
        if i < 8:
            for j in range(3):
                a, b = (xs[j], xs[j + 1]) if (i + j) % 2 else (xs[j + 1], xs[j])
                beam(frame_point(a, z), frame_point(b, z + 28), 0.65, 14, seed)
    for x in (xs[0], xs[3]):
        beam((x, 452, 0), (x, 452, 224), 0.95, 14, seed)
        for y in (424, 438):
            beam((x, y, 0), (x, y, (y - 408.7) / 36.6 * 224), 0.6, 14, seed)
        for i in range(8):
            z = 28 * i
            beam(frame_point(x, z + 28), (x, 452, z + 28), 0.8, 14, seed)
            beam(frame_point(x, z), (x, 452, z + 28), 0.7, 14, seed)
            beam((x, 452, z), frame_point(x, z + 28), 0.6, 14, seed)

    box(153, 458.5, 0, 40, 12, 214, 14, seed)
    for x in (141, 153, 165):
        box(x, 465.15, 0, 5.5, 1.3, 206, 12, seed)
    for i in range(1, 8):
        beam((133, 464.8, 28 * i), (173, 464.8, 28 * i), 0.8, 15, seed)
    box(153, 458.5, 214, 28, 8, 4.5, 19, seed)
    box(153, 458.5, 218.5, 0.7, 0.7, 0.7, 21, seed)


def scalpel():
    seed = 505

    G = [(203, 386), (219, 360), (232, 341), (261, 341), (259, 361), (257, 385)]
    lo = [(x, y, 0) for x, y in G]
    hi = [(217, 381, 128), (234, 360, 163), (234, 341, 164), (261, 341, 164), (259, 361, 190), (256, 379, 136)]
    tip = hi[4]
    for j in range(6):
        a, b, c, d = lo[j - 1], lo[j], hi[j], hi[j - 1]
        quad(a, b, c, d, 11 if j == 3 else 10, seed)
        beam(b, c, 0.48, 13, seed)
        beam(c, d, 0.68, 13, seed)
    for i in (5, 0, 1, 2):
        tri(hi[i], hi[(i + 1) % 6], tip, 11 if i == 0 else 10, seed)
    for i in (0, 1, 2):
        beam(hi[i], tip, 0.7, 13, seed)
