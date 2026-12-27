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
    seed, gx, gy = 202, 289.5, 503.5

    def radius_at(z):
        if z <= 68:
            return 28 - 3.5 * ((68 - z) / 68.0) ** 2
        u = min(1.0, (z - 68) / 112.0)
        return max(0.35, 28 * max(0.0, 1 - u * u) ** 0.535)

    def surface_point(deg, z, o=0.0):
        r, t = radius_at(z) + o, radians(deg)
        return (gx + r * cos(t), gy + r * sin(t), z)

    zs = [68 * j / 12.0 for j in range(12)]
    zs += [68 + 112 * sin(j * pi / 36) for j in range(18)] + [180.0]
    loft([[surface_point(5 * k, z) for k in range(72)] for z in zs], 16, seed)
    for k in range(36):
        za, zb = (0, 9) if k % 2 == 0 else (9, 0)
        beam(surface_point(10 * k, za, 0.5), surface_point(10 * k + 10, zb, 0.5), 0.55, 13, seed)
        beam(surface_point(10 * k, 9.4, 0.5), surface_point(10 * k + 10, 9.4, 0.5), 0.4, 13, seed)


def fenchurch():
    seed, rot = 303, -0.15
    ca, sa = cos(rot), sin(rot)

    def world_point(x, y, z):
        return (66 + x * ca - y * sa, 144 + x * sa + y * ca, z)

    def floor_extents(z):
        t = z / 142.0
        return 19.5 + 7 * t**1.5, -22 - 10.5 * t**1.8, 22 + 10.5 * t**1.6

    def half(z):
        w, s, n = floor_extents(z)
        c, q = 5.0, pi / 6
        r = [(w - c - 8, s + c * (1 - cos(q))), (w - c, s)]
        r += [(w - c + c * sin(k * q), s + c - c * cos(k * q)) for k in (1, 2, 3)]
        r += [(w, s + c + (n - s - 2 * c) * k / 8.0) for k in range(1, 9)]
        r += [(w - c + c * cos(k * q), n - c + c * sin(k * q)) for k in (1, 2, 3)]
        return r

    zs = [142 * j / 14.0 for j in range(15)]
    rings = []
    for z in zs:
        r = half(z)
        rings.append([world_point(x, y, z) for x, y in r] + [world_point(-x, y, z) for x, y in reversed(r)])
    loft(rings, 10, seed)

    top = half(142)
    _, ys, yn = floor_extents(142)

    def arch(y):
        t = (y - ys) / (yn - ys)
        if t < 0.6:
            return 160 - 15 * ((0.6 - t) / 0.6) ** 2
        return 160 - 9 * ((t - 0.6) / 0.4) ** 2

    R = [(x, y, arch(y)) for x, y in top]
    M = [(-x, y, z) for x, y, z in R]
    rim = R + M[::-1]
    for i in range(len(rim)):
        p, q = rim[i], rim[(i + 1) % len(rim)]
        quad(
            world_point(p[0], p[1], 142),
            world_point(q[0], q[1], 142),
            world_point(*q),
            world_point(*p),
            12,
            seed,
        )
    for j in range(0, 15):
        quad(world_point(*R[j]), world_point(*R[j + 1]), world_point(*M[j + 1]), world_point(*M[j]), 12, seed)

    for i in range(4, 13):
        beam(world_point(*R[i]), world_point(*M[i]), 0.45, 13, seed)
    for sg in (-1, 1):

        path = [half(z)[4] + (z,) for z in zs]
        path += [(x, y, z + 0.2) for x, y, z in R[4:13]]
        path += [half(z)[12] + (z,) for z in reversed(zs)]
        path = [world_point(sg * (x + 0.2), y, z) for x, y, z in path]
        for a, b in zip(path, path[1:]):
            beam(a, b, 0.9, 13, seed)

        for k in range(34):
            f = k / 33
            pts = []
            for z in zs:
                w, s, n = floor_extents(z)
                y = s + 5 + (n - s - 10) * f
                pts.append(world_point(sg * (w + 0.18), y, z))
            pts.append(world_point(sg * (w + 0.18), y, arch(y) + 0.25))
            for a, b in zip(pts, pts[1:]):
                beam(a, b, 0.43, 13, seed)
            if sg > 0:
                beam(pts[-1], world_point(-(w + 0.18), y, arch(y) + 0.25), 0.46, 13, seed)
    for j in range(34):
        z = 9 + 3.95 * j
        w, y, _ = floor_extents(z)
        beam(world_point(5 - w, y - 0.2, z), world_point(w - 5, y - 0.2, z), 0.34, 13, seed)
    for x, y in ((6.3, -21.65), (13.0, 22.35)):
        quad(
            world_point(-x, y, 0.4),
            world_point(x, y, 0.4),
            world_point(x, y, 8),
            world_point(-x, y, 8),
            20,
            seed,
        )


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
