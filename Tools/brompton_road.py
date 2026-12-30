"""The Brompton Road forecourt and London bus stops on the current street layer."""

from math import pi

from bank_forms import BLACK, ENAMEL, IRONWORK, LANTERN, RED, WHITE, YELLOW
from fleet import rect
from lettering import letters
from ned_street import taxi
from omnibuses import london_bus
from route import station
from shapely import LineString, Point
from wren import BRONZE, IRON, LEAD, SHADE, TRIM


def shelter(f):
    # Facing the road, -y. A 4.14 m cantilever, floating red fascia,
    # slatted perch, two map cabinets and an illuminated timetable.
    for x in (-1.84, 0, 1.84):
        f.block(x, 0.47, 0, 0.093, 0.134, 2.47, IRON)
        f.block(x, 0.47, 0.012, 0.165, 0.21, 0.106, BLACK)
        f.rail((x, 0.49, 2.06), (x, -0.43, 2.55), 0.072, LEAD)
    for j in range(6):
        y = -0.818 + j * 0.281
        z = 2.45 + 0.15 * (1 - (j / 3 - 1) ** 2)
        f.block(0, y, z, 4.198, 0.292, 0.066, SHADE)
        for x in (-2.046, 2.046):
            f.block(x, y, z - 0.144, 0.128, 0.302, 0.2, RED)
    f.block(0, -0.907, 2.313, 4.21, 0.192, 0.24, RED)
    f.block(0, -0.897, 2.288, 4.13, 0.146, 0.043, LANTERN)
    f.block(0, 0.612, 2.293, 4.23, 0.15, 0.233, RED)
    for x in (-1.27, 1.27):
        f.block(x, 0.438, 1.113, 0.702, 0.111, 0.974, BLACK)
        f.block(x, 0.376, 1.159, 0.619, 0.028, 0.859, ENAMEL)
        f.block(x, 0.347, 1.872, 0.642, 0.043, 0.106, RED)
        for j in range(7):
            f.block(x, 0.342, 1.258 + j * 0.076, 0.536 - 0.045 * (j % 3), 0.031, 0.022, IRON)
    for x in (-0.85, 0.85):
        f.block(x, 0.16, 0.01, 0.089, 0.17, 0.489, IRON)
    for j in range(4):
        f.block(0, -0.05 + j * 0.12, 0.47, 2.29, 0.104, 0.084, RED)
    f.block(0, 0.463, 0.743, 2.36, 0.078, 0.149, RED)
    for x in (-1.9, 1.9):
        f.block(x, 0.13, 0.196, 0.156, 0.812, 1.985, IRON)
        for a in (-1, 1):
            t = f.child(x, 0.13, pi if a > 0 else 0)
            t.block(-0.084, 0, 0.3, 0.027, 0.706, 1.691, ENAMEL)
            t.block(-0.103, 0, 1.79, 0.022, 0.673, 0.186, RED)
            letters(t, "LONDON", -0.121, 0, 1.841, 0.577, 0.082, ENAMEL)
            for i in range(7):
                t.block(-0.113, -0.281 + i * 0.089, 0.392, 0.014, 0.042, 0.983, LEAD if i % 2 else BRONZE)
                t.disk(-0.124, -0.28 + i * 0.089, 1.456, 0.029, RED, 8)


def markings(g, w):
    from lanes import panel

    for j in range(14):
        panel(g, (j - 6.5) * 1.22, w - 2.85, 0.716, 0.115, 0.166, YELLOW)
    for x in (-8.78, 8.78):
        panel(g, x, w - 1.567, 0.109, 2.64, 0.166, YELLOW)
    panel(g, 0, w - 0.286, 17.66, 0.169, 0.166, YELLOW)
    for x, n in ((-3.29, "BUS"), (0.2, "STOP")):
        letters(g, n, x, w - 1.553, 0.168, 1.79, 2.41, YELLOW, road=True, weight=0.067)


def road(f, lines, points):
    # The original carriageway almost grazed the shop doors. Shift the
    # painted centre by up to two metres inside the surveyed corridor.
    def correct(x, y):
        u, v = (x - f.x) * f.c + (y - f.y) * f.s, (y - f.y) * f.c - (x - f.x) * f.s
        if not -18 < u < -6 or abs(v) >= 109:
            return x, y
        d = 2.06 * min(1, (109 - abs(v)) / 40)
        return x - f.c * d, y - f.s * d

    new = []
    focus = Point(f.x, f.y)
    for n, w, q in lines:
        if n in ("Brompton Road", "Hans Road", "Lancelot Place") and q.distance(focus) < 104:
            q = LineString([correct(*p) for p in q.coords])
            if n == "Brompton Road":
                w = 5.18 if q.distance(focus) < 60 else 5.67
        new.append((n, w, q))
    for row in points["crossings"]:
        row[:2] = correct(*row[:2])
    return new


def frontage(f, lines):
    from lanes import panel

    roads = [(w, q) for n, w, q in lines if n == "Brompton Road"]

    def kerb(y):
        p = Point(*f.p(-10, y)[:2])
        w, q = min(roads, key=lambda item: item[1].distance(p))
        t = station(q, q.project(p))
        if t.c * (-f.s) + t.s * f.c < 0:
            t = t.child(0, 0, pi)
        return t, w

    # Keep the pedestrian sightline clear from Lancelot Place.
    breaks = []
    for y, side in [(-41, 1), (-30, -1)]:
        t, w = kerb(y)
        g = t.child(0, 0, 0 if side == 1 else pi)
        markings(g, w)
        breaks.append(rect(g, 0, w - 1.54, 18, 3.28))
        if side == 1:
            london_bus(g.child(0, w - 1.61, pi, 0.152, key=60802), "14", "PUTNEY")
    for y, side in ((-59, -1), (24, 1), (48, -1)):
        t, w = kerb(y)
        taxi(t.child(0, side * 2.19, 0 if side > 0 else pi, 0.152, key=60882 + y))
    # Centre lines stop before the crossing and interrupted side roads.
    for y in (-67, -61, -55, -49, -43, -37, -31, -25, 22, 27, 42, 48, 54, 60):
        t, w = kerb(y)
        panel(t, 0, 0, 1.87, 0.108, 0.164, WHITE)
    # Stone landing and paired rows of inset brass studs at the main entry.
    for y in range(-64, 65):
        t, w = kerb(y)
        u = (t.x - f.x) * f.c + (t.y - f.y) * f.s + w
        for i in range(2):
            panel(f, u + 0.57 + i * 0.119, y, 0.036, 0.961, 0.237, IRONWORK)
        if abs(y) <= 4:
            continue
        if y % 4 == 0:
            t = f.child(u + 0.706, y, 0, 0.227)
            t.lathe(
                0,
                0,
                [
                    (0, 0.113),
                    (0.071, 0.115),
                    (0.16, 0.089),
                    (0.76, 0.066),
                    (0.87, 0.091),
                    (0.97, 0.077),
                    (1.029, 0.019),
                ],
                IRON,
                10,
            )
            t.lathe(0, 0, [(0.782, 0.085), (0.825, 0.085)], TRIM, 10)
        if y % 3 == 0:
            panel(f, -0.735, y, 1.394, 0.83, 0.233, IRONWORK)
            for k in range(8):
                panel(f, -0.737, y - 0.343 + 0.098 * k, 1.352, 0.038, 0.236, 113)
    return breaks
