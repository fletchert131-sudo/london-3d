"""Ground plane around the Kennington guide frame, in metres from its centre.

Permanent map footprints and public ways have priority. Features within the
unmapped gardens use the landscape architect's two spaces and the rill between.
"""

from math import cos, pi, sin, tau

from mesh import tri
from riverside import crown, understorey
from shapely.geometry import LineString, Polygon
from shrubs import shrub

from ovalvillage import (
    BRONZE,
    BUFF,
    DARK,
    FIR,
    IVORY,
    PANE,
    SILVER,
    SITE,
    STEEL,
    WORKS,
    blades,
    lid,
    rim,
)

STONE, SETTS, GRASS, OAK, COPPER, LEAF, WATER = 105, 106, 194, 186, 189, 183, 188
PLACE = SITE.at(-32.17, 93.92, index=50)
CIRCUS = SITE.at(-30.8, 43.5, index=51)
FRAME = SITE.at(0, 0, index=52)
FLOOR = 0.095
CAMERAS = [
    SITE.view("Piazza and rill", (-37.2, 61.8, 1.9), (-31.1, 98.6, 4.1), 52),
    SITE.view("From Gasholder Place", (-47.5, 114.2, 4.1), (-30.0, 58.8, 6.1), 54),
    SITE.view("The southern garden", (-25.49, 56.18, 2.16), (-27, 23.0, 11.7), 58),
    WORKS.view("Oval Works arrival", (-3.2, 17.9, 1.86), (1.44, 35.1, 4.4), 60),
    SITE.view("Village gardens", (49, 53, 101), (-31, 64, 2), 49),
    SITE.view("Phoenix Court garden", (-156, 229, 78), (-108, 148, 14), 48),
]


def polar(r, t, z=0):
    return r * cos(t), r * sin(t), z


def ring(f, r0, r1, z, m, a=0, b=tau, n=72):
    for j in range(n):
        u, v = a + (b - a) * j / n, a + (b - a) * (j + 1) / n
        if r0 < 0.001:
            tri(f.p(0, 0, z), f.p(*polar(r1, u, z)), f.p(*polar(r1, v, z)), m, f.k)
        else:
            f.plate(
                polar(r0, u, z), polar(r1, u, z), polar(r1, v, z), polar(r0, v, z), m
            )


def wall(f, r, z, h, m, a, b, n):
    for j in range(n):
        u, v = a + (b - a) * j / n, a + (b - a) * (j + 1) / n
        f.plate(
            polar(r, u, z), polar(r, v, z), polar(r, v, z + h), polar(r, u, z + h), m
        )


def curve(f, r, width, z, h, m, a, b, n):
    for radius in [r, r + width]:
        wall(f, radius, z, h, m, a, b, n)
    ring(f, r, r + width, z + h, m, a, b, n)
    for u in (a, b):
        f.plate(
            polar(r, u, z),
            polar(r + width, u, z),
            polar(r + width, u, z + h),
            polar(r, u, z + h),
            m,
        )


def sapling(f, x, y, z, number, scale=1):
    height = 5.91 + 1.41 * sin(number * 2.29)
    crown(
        *f.p(x, y, z),
        scale * height,
        scale * (1.43 + 0.33 * cos(number * 1.78)),
        5880 + number,
        True,
    )


def bed(f, x, y, w, d, number):
    f.b(x, y, FLOOR, w, d, 0.392, COPPER)
    f.flat(x, y, 0.491, w - 0.13, d - 0.13, FIR)
    n = max(2, round(w * 0.67))
    for i in range(n):
        u = x + w * ((i + 0.5) / n - 0.5)
        shrub(f, u, y, 0.49, w / n, d - 0.09, 0.738 + 0.36 * cos(i * 1.62 + number))
    if d > 1.32:
        sapling(f, x, y, 0.49, number)


def seat(f, w=2.19):
    for s in (-1, 1):
        f.b(s * w * 0.33, 0, FLOOR, 0.09, 0.54, 0.38, STEEL)
        f.b(s * w * 0.33, 0.235, 0.39, 0.058, 0.076, 0.53, STEEL)
    for j in range(6):
        f.b(0, -0.252 + j * 0.101, 0.465, w, 0.086, 0.068, OAK)
    for j in range(3):
        f.b(0, 0.186, 0.649 + j * 0.103, w, 0.055, 0.087, OAK)


def grille(f):
    f.flat(0, 0, 0.115, 1.86, 1.86, DARK)
    for i in range(22):
        x = (i - 10.5) * 0.081
        if abs(x) < 0.345:
            for s in (-1, 1):
                f.flat(x, s * 0.623, 0.119, 0.059, 0.542, STEEL)
        else:
            f.flat(x, 0, 0.119, 0.059, 1.78, STEEL)
    for t in (-0.89, -0.365, 0.365, 0.89):
        f.flat(0, t, 0.121, 1.846, 0.044, SILVER)


def drain(f, w=0.85):
    f.flat(0, 0, 0.126, w, 0.39, STEEL)
    for j in range(12):
        f.flat((j - 5.5) * w / 13, 0, 0.13, 0.033, 0.323, DARK)
    f.flat(0, 0, 0.134, w - 0.045, 0.041, STEEL)


def marker(f):
    f.b(0, 0, FLOOR, 0.143, 0.143, 0.759, STEEL)
    f.b(0, 0, 0.86, 0.109, 0.109, 0.109, 193)
    f.b(0, 0, 0.969, 0.145, 0.145, 0.044, BRONZE)


def walk(f, xy, width):
    shape = LineString(xy).buffer(width * 0.5, cap_style=2, join_style=2)
    lid(f, shape, FLOOR, STONE)
    border = shape.difference(shape.buffer(-0.19, join_style=2))
    lid(f, border, FLOOR + 0.006, SETTS)


def street():
    # Vauxhall Street. Keep the entire centre line open to the recessed entrance.
    f = WORKS.at(0, 0, index=43)
    lid(
        f,
        Polygon([(-5.84, 1.24), (0.433, 1.24), (0.433, 65.67), (-8.04, 65.67)]),
        FLOOR,
        STONE,
    )
    for j in range(35):
        y = 2.63 + j * 1.814
        x = -5.71 - 0.0343 * y
        f.flat(x * 0.5 + 0.194, y, 0.098, 0.388 - x, 0.047, SETTS)
    h = f.at(-5.13, 1.72, pi / 2 + 0.0343)
    h.flat(31.4, 0, 0.109, 62.8, 0.428, SETTS)
    h.flat(31.4, -0.014, 0.119, 62.8, 0.041, DARK)
    for j in range(6):
        drain(h.at(6.83 + j * 9.94, 0))
    for i, y in enumerate((4.55, 13.19, 22.06, 28.88, 40.82, 50.21, 61.49)):
        g = f.at(-3.68 - 0.029 * y, y)
        grille(g)
        sapling(g, 0, 0, 0.115, i, 0.946)
    for i, y in enumerate((9.04, 45.26, 56.39)):
        seat(f.at(-3.82 - 0.028 * y, y, pi / 2))
    # Kerbside cycle hoops. A level strip remains unobstructed beside the shopfronts.
    for i in range(3):
        g = f.at(-4.31, 17.15 + i * 0.92)
        for x in (-0.46, 0.46):
            g.bar((x, 0, 0.092), (x, 0, 0.913), 0.06, STEEL)
        g.bar((-0.46, 0, 0.896), (0.46, 0, 0.896), 0.059, STEEL)
    for i in range(2):
        marker(f.at(-3.83, 31.51 + i * 3.79))
    # Gasholder Place south pavement west of the entrance court.
    g = SITE.at(-140.22, 106.71, 0.0676, index=54)
    g.flat(29.9, 0, FLOOR, 59.8, 3.58, STONE)
    g.flat(29.9, 1.2, FLOOR + 0.008, 59.8, 0.293, SETTS)
    for i, x in enumerate((2.88, 13.61, 23.47, 31.38, 40.87, 48.64, 57.29)):
        t = g.at(x, 0.13)
        grille(t)
        sapling(t, 0, 0, 0.115, 10 + i)
    for x in (8, 28, 51.9):
        seat(g.at(x, -0.32, pi))
        drain(g.at(x, 1.23))


def apron():
    # Radial sett bands and short planted arcs leave the view through the frame.
    def radius(a):
        # Taper into the projecting corner of the Montford Place walk.
        return 35.21 - 0.606 * max(0, cos(a - 0.217)) ** 32

    for j in range(168):
        a, b = tau * j / 168, tau * (j + 1) / 168
        ra, rb = radius(a), radius(b)
        FRAME.plate(
            polar(33.12, a, FLOOR),
            polar(ra, a, FLOOR),
            polar(rb, b, FLOOR),
            polar(33.12, b, FLOOR),
            STONE,
        )
        FRAME.plate(
            polar(ra - 0.3, a, 0.104),
            polar(ra - 0.03, a, 0.104),
            polar(rb - 0.03, b, 0.104),
            polar(rb - 0.3, b, 0.104),
            SETTS,
        )
    ring(FRAME, 33.21, 33.59, 0.102, SETTS, n=168)

    for i in range(96):
        a = tau * i / 96
        FRAME.at(*polar((radius(a) + 33.27) / 2, a)[:2], a).flat(
            0, 0, 0.106, radius(a) - 33.95, 0.037, STEEL
        )
    for i in range(12):
        a = tau * (i + 0.3) / 12
        drain(FRAME.at(*polar(radius(a) - 0.2, a)[:2], a + pi / 2), 0.749)
    arcs = [
        (26, 57),
        (70, 96),
        (151, 167),
        (197, 214),
        (234, 247),
        (263, 277),
        (321, 340),
    ]
    for j, (a, b) in enumerate(arcs):
        u, v = a * pi / 180, b * pi / 180
        n = round((b - a) * 0.71)
        ring(FRAME, 35.63, 37.31, 0.183, GRASS, u, v, n)
        curve(FRAME, 35.34, 0.29, 0.054, 0.307, IVORY, u, v, n)
        curve(FRAME, 37.31, 0.109, 0.054, 0.211, COPPER, u, v, n)
        for i in range(round(n * 0.64)):
            t = u + (v - u) * (i + 0.5) / round(n * 0.64)
            shrub(
                FRAME, *polar(36.45, t, 0.18), 1.48, 1.44, 0.66 + 0.38 * cos(i * 1.93)
            )
        if j != 2:
            t = 0.45 * u + 0.55 * v
            sapling(FRAME, *polar(36.66, t, 0.18), 20 + j, 0.88)
    # A planted centre visible through the circular inner court.
    ring(FRAME, 0, 7.22, 1.247, GRASS, n=40)
    ring(FRAME, 7.22, 7.61, 1.252, SETTS, n=40)
    for i in range(5):
        t = i * tau / 5
        sapling(FRAME, *polar(4.96, t, 1.247), 29 + i, 0.934)
        shrub(FRAME, *polar(5.28, t + 0.23, 1.249), 2.36, 2.37, 1.15)


def piazza():
    f = PLACE
    ring(f, 0, 12.2, 0.107, STONE)
    for i, r in enumerate((2.38, 3.02, 6.02, 9.51, 10.19, 11.72)):
        ring(f, r, r + (0.18 if i % 2 == 0 else 0.36), 0.113, SETTS)
        ring(f, r - 0.046, r, 0.116, STEEL)
    for i in range(48):
        t = tau * i / 48
        f.at(*polar(8.04, t)[:2], t).flat(0, 0, 0.118, 7.82, 0.041, BUFF)
    # Reused iron lattice panels and dark, shallow water between weathering steel cheeks.
    g = f.at(0, 4.65)
    g.b(0, 0.37, 0.111, 7.28, 0.59, 2.876, BUFF)
    g.wall(0, 0.045, 0.24, 5.79, 2.543, WATER)
    for i in range(31):
        g.wall(
            5.49 * (i - 15) / 30,
            0.025,
            0.245,
            0.024 + 0.015 * cos(i * 2.43),
            2.531,
            190,
        )
    g.b(0, 0.129, 2.781, 5.87, 0.39, 0.089, BRONZE)
    for i in range(8):
        s = g.at(-8.47 + i * 2.42, 0.49)
        s.b(0, 0, 0.1, 0.141, 0.228, 3.95, LEAF)
        s.b(0, 0, 0.099, 0.32, 0.41, 0.41, STEEL)
        if i == 7:
            continue
        for h in (3.14, 3.98):
            s.b(1.21, 0, h, 2.42, 0.195, 0.074, LEAF)
        for j in range(3):
            x = j * 0.807
            s.bar((x, 0, 3.16), (x + 0.807, 0, 3.97), 0.066, LEAF)
            s.bar((x, 0, 3.97), (x + 0.807, 0, 3.16), 0.052, LEAF)
        if i in (0, 1, 5, 6):
            shrub(s, 1.21, 0.042, 3.16, 2.15, 0.61, 1.171)
    g.b(0, -0.87, 0.118, 6.44, 1.88, 0.171, COPPER)
    g.flat(0, -0.87, 0.295, 6.22, 1.72, WATER)
    # Curved seats look across the piazza. A through path stays open on both banks.
    for sign in (-1, 1):
        a = -0.56 if sign > 0 else pi - 0.56
        b = a + 0.86
        curve(f, 9.16, 0.57, 0.114, 0.41, IVORY, a, b, 13)
        curve(f, 9.78, 0.079, 0.114, 0.47, COPPER, a, b, 13)
        ring(f, 9.88, 11.58, 0.229, GRASS, a, b, 13)
        curve(f, 11.58, 0.19, 0.114, 0.268, IVORY, a, b, 13)
        for j in range(7):
            ang = a + (j + 0.5) * (b - a) / 7
            shrub(f, *polar(10.67, ang, 0.216), 1.6, 1.6, 0.91 + 0.42 * sin(j))
            if j in (1, 5):
                sapling(f, *polar(10.52, ang, 0.218), 39 + j + 8 * sign)
    # To the north, a pair of offset green entrances by Juniper Gardens.
    for i, x in enumerate((-13.54, -4.61, 4.09)):
        bed(SITE, x, 101.22, 5.63, 2.34, 61 + i)
        seat(SITE.at(x, 99.52))
        marker(SITE.at(x + 3.41, 102.17))
    walk(SITE, [(-19.72, 104.91), (9.42, 106.08)], 3.44)
    walk(SITE, [(-44.65, 104.72), (-32.18, 104.13), (-19.51, 104.91)], 3.41)


def spine():
    g = SITE.at(-32.17, 0, index=55)
    # West and east footways meet the circular piazza north of the rill.
    walk(g, [(-6.38, 42.71), (-6.97, 57.91), (-5.19, 72.84), (-5.4, 84.9)], 3.68)
    walk(g, [(5.77, 45.7), (6.72, 60.92), (6.81, 83.12)], 4.03)
    walk(g, [(-14.12, 72.61), (4.26, 72.61), (28.4, 71.82)], 3.61)
    walk(g, [(25.41, 101.16), (26.42, 72.01), (29.59, 43.91)], 3.58)
    walk(g, [(9.22, 43.31), (38.79, 44.22), (71.35, 37.16)], 4.27)
    # Raised rust edging and slow reflective water, with level paving at the crossing.
    for lo, hi in ((49.1, 70.71), (74.51, 96.80)):
        mid = (lo + hi) / 2
        span = hi - lo
        g.b(0, mid, 0.095, 2.32, span, 0.141, STEEL)
        g.flat(0, mid, 0.241, 2.27, span, WATER)
        for x in (-1.19, 1.19):
            g.b(x, mid, 0.084, 0.095, span, 0.205, COPPER)
        for i in range(7):
            y = lo + span * (i + 0.5) / 7
            understorey(*g.p(0.878 * (-1) ** i, y, 0.238), round(y * 151))
    for x in (-1.27, 1.27):
        g.b(x, 72.61, 0.095, 0.106, 3.74, 0.093, STEEL)
    for i in range(11):
        g.flat(0, 70.94 + i * 0.336, 0.159, 2.47, 0.312, OAK)
    for i, y in enumerate((55.4, 64.17, 79.72, 89.49)):
        for sign in (-1, 1):
            if i < 3:
                h = g.at(2.85 * sign, y, pi / 2)
                bed(h, 0, 0, 6.32, 1.68, 81 + i * 2 + sign)
                marker(g.at(sign * 2.94, y + 3.56))
            else:
                marker(g.at(sign * 1.69, y))
    # Shrub borders mark the outer edge of the public paths.
    for j, (x, y) in enumerate(
        [
            (-10.88, 57.84),
            (-11.38, 78.85),
            (11.56, 60.67),
            (12.92, 76.93),
            (13.11, 87.16),
        ]
    ):
        h = g.at(x, y, pi / 2)
        bed(h, 0, 0, 8.09, 3.12, 96 + j)
        seat(g.at(x + (2 if x < 0 else -2), y, pi / 2 if x < 0 else -pi / 2))
    for i in range(5):
        bed(g, 17.72 + i * 9.18, 48.83 - max(0, i - 2) * 1.72, 5.94, 2.87, 107 + i)
    # Southern circular lawn, pond and low retaining walls. Leave two radial paths clear.
    h = CIRCUS
    ring(h, 0, 10.512, FLOOR + 0.008, STONE)
    ring(h, 0, 7.4, 0.118, GRASS)
    ring(h, 7.4, 7.67, 0.121, SETTS)
    ring(h, 10.22, 10.51, 0.129, SETTS)
    pond = h.at(-1.37, 2.12)
    ring(pond, 0, 4.16, 0.211, WATER, n=52)
    curve(pond, 4.16, 0.106, 0.11, 0.14, COPPER, 1.91, 7.51, 49)
    for i in range(8):
        t = 3.09 + 0.401 * i
        understorey(*pond.p(*polar(3.9, t, 0.21)), 1775 + i)
    for i, (a, b) in enumerate(
        ((0.02, 0.842), (2.69, 3.52), (3.84, 4.67), (4.89, 5.61))
    ):
        curve(h, 6.58, 0.546, 0.114, 0.42, IVORY, a, b, 15)
        sapling(h, *polar(5.53, (a + b) / 2, 0.124), 126 + i, 1.143)
        for j in range(4):
            shrub(
                h,
                *polar(5.81, a + (j + 0.5) * (b - a) / 4, 0.12),
                1.84,
                1.48,
                0.787 + 0.214 * sin(j),
            )
    # Green edge of the east pedestrian link, away from the later building plots.
    for i, (x, y) in enumerate(
        ((3, 37.31), (12.71, 35.48), (22.44, 32.92), (30.91, 29.39))
    ):
        t = FRAME.at(x, y, -0.213)
        grille(t)
        sapling(t, 0, 0, 0.117, 141 + i)
    for i, (x, y) in enumerate(((-17.14, 37.21), (-2.1, 86.32), (5.72, 81.81))):
        bed(g, x + 32.17, y, 4.88, 2.08, 152 + i)


def panelwork():
    # OSM 1466746499 is anonymous. Retain the height cell and its shell,
    # filtering the generic all-glass finish with modest framed openings.
    f = SITE.at(0, 0, index=56)
    shape = Polygon([(13.06, 103.9), (18.87, 76.50), (28.91, 78.62), (23.11, 106.02)])
    for side, (g, w) in enumerate(rim(f, shape)):
        n = max(3, round(w / 3.129))
        pitch = w / n
        g.wall(0, -0.056, 0.066, w, 16.69, 190)
        for i in range(n):
            t = g.at((i + 0.5 - 0.5 * n) * pitch, 0, index=side % 3)
            for j in range(5):
                z = j * 3.32
                t.wall(
                    0, -0.073, z + 0.224, pitch - 0.12, 3.077, IVORY if j > 0 else STEEL
                )
                if (i == 0 or i == n - 1) and w > 17:
                    t.wall(0.092, -0.098, z + 0.661, pitch * 0.51, 2.11, STEEL)
                    blades(
                        t.at(0.092, 0), pitch * 0.49, -0.112, z + 0.754, 1.94, 10, 190
                    )
                elif i == 1 and j == 0 and w > 17:
                    t.wall(0, -0.11, 0.129, 1.84, 2.675, DARK)
                    for s in (-0.465, 0.465):
                        t.wall(s, -0.121, 0.37, 0.843, 2.36, PANE)
                        t.b(s * 0.18, -0.17, 0.8, 0.036, 0.048, 0.65, SILVER)
                    t.b(0, -0.46, 2.926, 2.58, 1.03, 0.112, STEEL)
                else:
                    t.wall(0, -0.091, z + 0.817, pitch - 0.636, 1.935, STEEL)
                    t.wall(0, -0.104, z + 0.894, pitch - 0.854, 1.797, PANE)
                    t.wall(0, -0.118, z + 0.86, 0.087, 1.803, STEEL)
                    t.flat(0, -0.151, z + 0.817, pitch - 0.599, 0.233, STEEL)
                    t.flat(0, -0.179, z + 2.764, pitch - 0.621, 0.273, 190)
            if i:
                t.b(-pitch * 0.5, -0.113, 0.142, 0.094, 0.11, 16.63, STEEL)
        g.b(0, -0.039, 16.743, w, 0.251, 0.211, STEEL)
        if w > 17:
            for j in (-1, 1):
                g.b(j * (w * 0.5 - 0.224), -0.203, 0.109, 0.095, 0.118, 16.75, STEEL)
    lid(f, shape, 16.838, 190)
    for i in range(4):
        g = f.at(18.34 + i * 0.885, 99.42, -1.371)
        g.b(7.01, 0, 16.853, 13.93, 0.649, 0.296, STEEL)
        g.flat(7.01, 0, 17.158, 13.69, 0.558, DARK)


def run():
    apron()
    street()
    spine()
    piazza()
    panelwork()
