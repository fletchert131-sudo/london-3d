"""Kerbs on the combined carriageway, paved aprons, riverside railings and street furniture."""

import math
from shapely import prepare
from mesh import Point, poly, pieces, unary_union, box, shaft, beam, quad, data, cos, sin, pi

iron, timber, setts = 81, 82, 83


def rail(a, b, river):
    length = math.dist(a, b)
    ux, uy = (b[0] - a[0]) / length, (b[1] - a[1]) / length
    sign = 1 if river.contains(Point((a[0] + b[0]) / 2 - uy * 0.5, (a[1] + b[1]) / 2 + ux * 0.5)) else -1

    def point(x, y, z):
        return a[0] + ux * x - uy * y * sign, a[1] + uy * x + ux * y * sign, z

    n = math.ceil(length / 2.0)
    for k in range(n):
        s = k * length / n
        beam(point(s, 0, 0.53), point(s, 0, 1.11), 0.084, iron, 7)
    beam(point(0, 0, 0.81), point(length, 0, 0.81), 0.04, iron, 7)
    if length < 6:
        return
    c = length * 0.5
    if length > 17.5:
        for offset in (-0.32, 0.32):
            beam(point(c + offset, 0.1, 0.53), point(c + offset, 0.5, 0.58), 0.093, 15, 7)
            beam(point(c + offset, 0.52, 0.58), point(c + offset, 0.52, -5.6), 0.088, 15, 7)
        for k in range(18):
            z = 0.34 - k * 0.34
            beam(point(c - 0.32, 0.52, z), point(c + 0.32, 0.52, z), 0.065, 15, 7)
    for x in range(2, int(length) - 1, 9):
        beam(point(x, 0.14, -5.77), point(x, 0.14, -0.44), 0.46, setts, 7)
        for z in (-4.5, -1.4):
            beam(point(x - 0.29, 0.356, z), point(x + 0.29, 0.356, z), 0.127, iron, 7)


def furnish(x, y, theta, kind):
    def P(a, b, h):
        return x + cos(theta) * a - sin(theta) * b, y + sin(theta) * a + cos(theta) * b, h

    def B(a, b, h, w, d, r, m=iron):
        box(*P(a, b, h), w, d, r, m, 995, theta)

    def tube(a, b, r, m=iron):
        beam(P(*a), P(*b), r, m, 995)

    if kind == "seat":
        for side in (-0.81, 0.81):
            B(side, 0, 0.01, 0.087, 0.46, 0.409)
            tube((side, 0.21, 0.22), (side, 0.36, 0.96), 0.061)
            B(side, 0, 0.39, 0.075, 0.585, 0.24)
            B(side, 0, 0.63, 0.07, 0.556, 0.058, timber)
        for j in range(4):
            B(0, -0.211 + j * 0.14, 0.424, 2.08, 0.124, 0.053, timber)
        for j in range(3):
            B(0, 0.257 + 0.024 * j, 0.57 + j * 0.127, 2.07, 0.06, 0.108, timber)
    if kind == "cycles":

        def spoke(a, b, thick, m):
            aa = P(*a)
            bb = P(*b)

            def off(q, t):
                return (q[0] + cos(theta) * t, q[1] + sin(theta) * t, q[2])

            quad(off(aa, -thick), off(aa, thick), off(bb, thick), off(bb, -thick), m, 995)

        for u in (-0.82, 0, 0.82):
            for b in (-0.376, 0.376):
                B(u, b, 0, 0.055, 0.055, 0.772)
                tube((u, b, 0.766), (u, b * 0.81, 0.833), 0.055)
            B(u, 0, 0.804, 0.055, 0.641, 0.055)
        for u, c in [(-0.936, 39), (0.128, 37)]:
            for b in (-0.54, 0.54):

                def rim(i):
                    return u, b + 0.335 * cos(i * pi / 8), 0.351 + 0.335 * sin(i * pi / 8)

                for i in range(16):
                    tube(rim(i), rim(i + 1), 0.043)
                    if i % 2 == 0:
                        spoke(rim(i), (u, b, 0.351), 0.0095, 85)
            vertices = [(-0.54, 0.35), (-0.17, 0.79), (-0.046, 0.35), (0.388, 0.77), (0.54, 0.35)]
            for i, j in [(0, 1), (1, 2), (2, 3), (3, 4), (1, 3), (0, 2)]:
                tube((u, *vertices[i]), (u, *vertices[j]), 0.041, c)
            tube((u, -0.17, 0.79), (u, -0.22, 0.96), 0.042)
            B(u, -0.22, 0.94, 0.144, 0.22, 0.066)
            tube((u, 0.388, 0.77), (u, 0.33, 1.03), 0.041)
            B(u, 0.33, 1.03, 0.517, 0.032, 0.04)
    if kind == "bed":
        B(0, 0, 0, 2.86, 0.924, 0.43, 83)
        B(0, 0, 0.43, 2.94, 0.956, 0.112, 75)
        B(0, 0, 0.542, 2.62, 0.77, 0.077, 81)
        for j in range(7):
            shaft(*P(-1.101 + 0.368 * j, 0, 0.56), 0.32 + 0.135 * sin(j * 2.7), 0.381, 2, j, 6)
    if kind == "lamp":
        for h, r, z, m in [
            (0, 0.142, 0.33, iron),
            (0.33, 0.097, 0.72, iron),
            (1, 0.066, 3.0, iron),
            (4, 0.241, 0.1, iron),
            (4.1, 0.192, 0.38, 76),
            (4.48, 0.277, 0.065, iron),
        ]:
            shaft(x, y, h, z, r, m, 712, 8)


def pavement(roads, river):
    network = unary_union(roads).simplify(0.16, preserve_topology=True)
    lots = unary_union([poly(r) for i, r, h, k, n, s, m in data["buildings"] if k != "roof"])
    trees = unary_union([Point(q).buffer(0.7, quad_segs=3) for q in data["trees"]])
    forbidden = unary_union([network, lots, trees, river])
    prepare(forbidden)
    placed = []

    def install(x, y, theta, kind):
        from cheapside import contains
        if contains(x,y):return
        if any((a - x) ** 2 + (b - y) ** 2 < 10 for a, b in placed):
            return
        if forbidden.intersects(Point(x, y).buffer(0.49 if kind == "lamp" else 1.65, quad_segs=4)):
            return
        furnish(x, y, theta, kind)
        placed.append((x, y))

    for x, y, r, start, stop in [(289.5, 503.5, 36, 0, 28), (66, 144, 46, 0, 30), (-140, -609, 53, 0, 30)]:
        for i in range(start, stop):
            theta = i * 2 * pi / stop
            kind = ("lamp", "seat", "bed", "seat", "cycles", "lamp", "seat")[i % 7]
            install(x + r * cos(theta), y + r * sin(theta), theta + pi * 0.5, kind)
    for x, y, t, kind in [
        (288, 471, 0, "seat"),
        (314, 475, 0.67, "seat"),
        (278, 469, -0.3, "cycles"),
        (301, 463, 0, "lamp"),
        (88, 115, 0.58, "seat"),
        (86, 113, 0.58, "lamp"),
        (75, 107, 0.175, "cycles"),
        (95, 117, 0.5, "bed"),
    ]:
        install(x, y, t, kind)
    for p in pieces(network):
        if p.area < 22:
            continue
        for line in [p.exterior, *p.interiors]:
            coords = list(line.coords)
            if line.length < 12:
                continue
            for a, b in zip(coords, coords[1:]):
                L = math.dist(a, b)
                if L < 0.29:
                    continue
                x, y = (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5
                near = (
                    min(
                        math.dist((x, y), pt)
                        for pt in [(289, 503), (66, 144), (-140, -609), (-193, -84), (162, -136)]
                    )
                    < 205
                )
                if not near:
                    continue
                dx, dy = (b[0] - a[0]) / L, (b[1] - a[1]) / L
                if max(abs(x), abs(y)) >= 733.8:
                    continue

                def lip(pt, v, h):
                    return pt[0] - dy * v, pt[1] + dx * v, h

                quad(
                    lip(a, -0.09, 0.168), lip(b, -0.09, 0.168), lip(b, 0.09, 0.168), lip(a, 0.09, 0.168), 75, 41
                )
                for off in (-0.09, 0.09):
                    quad(lip(a, off, 0.168), lip(b, off, 0.168), lip(b, off, 0.001), lip(a, off, 0.001), 75, 41)
                if L < 4.5:
                    continue
                sign = 1 if network.contains(Point(x - dy * 0.21, y + dx * 0.21)) else -1
                angle = math.atan2(dy, dx)

                def offset(u, v):
                    return x + u * dx - v * dy * sign, y + u * dy + v * dx * sign

                if L > 12:
                    for u in (-0.33 * L, 0.33 * L):

                        def drain(s, w, z):
                            return *offset(u + s, w), z

                        quad(
                            drain(-0.30, 0.14, 0.065),
                            drain(0.30, 0.14, 0.065),
                            drain(0.30, 0.5, 0.065),
                            drain(-0.30, 0.5, 0.065),
                            81,
                            41,
                        )
                        for k in range(6):
                            a0 = -0.253 + 0.095 * k
                            quad(
                                drain(a0, 0.15, 0.073),
                                drain(a0 + 0.03, 0.15, 0.073),
                                drain(a0 + 0.03, 0.49, 0.073),
                                drain(a0, 0.49, 0.073),
                                85,
                                41,
                            )
                if L > 10:
                    j = abs(int(x) + int(y) * 3)
                    install(
                        *offset(0, -2.25),
                        angle + (0.0 if sign < 0 else pi),
                        ("seat", "cycles", "lamp", "bed", "lamp", "seat")[j % 6],
                    )
                if L < 8 or L > 18:
                    continue
                for u in (-0.33 * L, 0.33 * L):
                    bx, by = offset(u, -0.637)
                    if forbidden.intersects(Point(bx, by).buffer(0.143)):
                        continue
                    for h, r, z, m in [
                        (0, 0.094, 0.808, 81),
                        (0.808, 0.103, 0.07, 75),
                        (0.878, 0.091, 0.092, 81),
                    ]:
                        shaft(bx, by, h, z, r, m, 191, 6)
    print("Street furniture groups", len(placed))
