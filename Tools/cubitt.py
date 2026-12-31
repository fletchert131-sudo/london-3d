"""Blackfriars road bridge. Local y heads north, with the C6 on the west.

The OSM survey captures the cantilevered bays and both bus islands. The
longitudinal profile is fitted to the local elevations of this model. See
Tests/CityAtlas.md for the sources and the deliberately simplified features.
"""

from itertools import pairwise
from math import atan2, atan, cos, pi, sin, sqrt

import mesh
from bank_forms import Frame
import embankment
from bank_street import signal
from fleet_roads import stop_post
from fulham import Frame as View
from lettering import letters

# Survey way 123464163. The three central clear spans are unequal.
ANGLE = -atan(0.025)
F = Frame(-1380.32, 0, ANGLE, key=60612)
VIEW = View(F.x, F.y, ANGLE, 60612)
PIERS = (-95.48, -36.18, 26.83, 86.23)
BEARINGS = (-150.44, *PIERS, 132.01)
WEST, EAST = -16.68, 16.79
IRON, TRIM, STONE, SLATE, GILT = 184, 222, 182, 190, 186
CHARCOAL, LANTERN, LINE, YELLOW, RED = 228, 193, 107, 108, 129
ROAD, FLAGS, KERB = 104, 105, 106


def lerp(y, profile):
    if y <= profile[0][0]:
        return profile[0][1]
    for (a, l), (b, r) in pairwise(profile):
        if y <= b:
            return l + (r - l) * (y - a) / (b - a)
    return profile[-1][1]


def grade(y):
    # A shallow camber over the river. Retain the walk below the northern end.
    if y < -142:
        return lerp(y, [(-175.29, 0.212), (-161, 1.04), (-142, 1.903)])
    # The flat street model has no excavated cutting at the northern end.
    # Lift the north spans to preserve the real stacked pedestrian, cycle,
    # vehicle and bridge routes, then meet the old junction on its datum.
    if y >= 90:
        return lerp(
            y,
            [
                (90, 5.603),
                (109, 5.722),
                (123, 5.62),
                (127, 5.39),
                (132, 4.821),
                (158, 0.76),
                (164, 0.228),
            ],
        )
    if y >= -14:
        t = (y + 14) / 104
        return 3.884 + 1.719 * t * t * (2.66 - 1.66 * t)
    return 3.884 - 0.000121 * (y + 14) ** 2


def track(y):
    # Way 408852873, including the island opposite the south bank stop.
    return lerp(
        y,
        [
            (-175, -6.1),
            (-162.6, -9.39),
            (-156.1, -10.01),
            (-132.8, -9.97),
            (-110.3, -9.54),
            (-102, -8.49),
            (86.9, -9.53),
            (101.7, -10.81),
            (107, -11.93),
            (119, -14.41),
            (128, -16.25),
            (140, -17.31),
            (164, -17.64),
        ],
    )


def road(y):
    left = lerp(
        y,
        [
            (-175, -2.51),
            (-162, -4.39),
            (-105, -5.04),
            (83, -5.73),
            (108, -6.63),
            (128, -10.41),
            (147, -13.2),
            (164, -13.67),
        ],
    )
    middle = lerp(
        y,
        [
            (-175, 2.81),
            (-161, 2.61),
            (-105, 2.14),
            (84, 1.46),
            (109, 0.52),
            (140, -0.18),
            (164, -0.7),
        ],
    )
    right = lerp(
        y,
        [
            (-175, 9.39),
            (-162, 10.16),
            (-102, 9.61),
            (89, 9.03),
            (132, 8.41),
            (164, 10.2),
        ],
    )
    return left, middle, right


def west(y):
    return lerp(
        y,
        [
            (-175, -13.87),
            (-161, WEST),
            (87, WEST),
            (109, -19.87),
            (125, -25.82),
            (164, -22.02),
        ],
    )


def bridgeway(x, y, h=0.0):
    return F.p(x, y, h + grade(y))


def stripe(a, b, left, right, m, h=0, key=60613):
    def point(v, y):
        return bridgeway(v(y) if callable(v) else v, y, h)

    mesh.quad(point(left, a), point(right, a), point(right, b), point(left, b), m, key)


def trim(a, b, x, width, z1, z2, m):
    def at(y):
        return x(y) if callable(x) else x

    for u in (-width * 0.5, width * 0.5):
        mesh.quad(
            bridgeway(at(a) + u, a, z1),
            bridgeway(at(b) + u, b, z1),
            bridgeway(at(b) + u, b, z2),
            bridgeway(at(a) + u, a, z2),
            m,
            60613,
        )
    stripe(a, b, lambda y: at(y) - width * 0.5, lambda y: at(y) + width * 0.5, m, z2)


def curb(x, y, z, angle=pi / 2):
    return F.child(x, y, angle, grade(y) + z)


def carriageways():
    def left(y):
        return road(y)[0]

    def centre(y):
        return road(y)[1]

    def right(y):
        return road(y)[2]

    def inner(y):
        return track(y) - 1.986

    def outer(y):
        return track(y) + 1.986

    def edge_a(y):
        return centre(y) - 0.448

    def edge_b(y):
        return centre(y) + 0.448

    # The bands meet at the same cross sections. This keeps steering lines
    # and the curb returns continuous even through the northern flare.
    marks = sorted(
        {
            *range(-175, 165, 3),
            -175.29,
            -162,
            -142,
            -105,
            -102,
            -96,
            84,
            87,
            94,
            100,
            105,
            110,
            116,
            90,
            109,
            123,
            127,
            158,
            122,
            128,
            132,
            140,
            164,
        }
    )
    for a, b in pairwise(marks):
        stripe(a, b, west, EAST, SLATE, -0.109, 60616)
        stripe(a, b, left, edge_a, ROAD)
        stripe(a, b, edge_b, right, ROAD)
        stripe(a, b, inner, outer, ROAD, -0.002, 60615)
        for l, r, z in [
            (west, inner, 0.147),
            (outer, left, 0.125),
            (edge_a, edge_b, 0.131),
            (right, EAST, 0.147),
        ]:
            if a >= 116 and r == left:
                z = 0.025
            if 105 <= a < 116:
                z = 0.028
            stripe(a, b, l, r, FLAGS, z)
            for x in (l, r):
                trim(a, b, x, 0.173, -0.108, z + 0.003, KERB)
        for x in (west, EAST):
            trim(a, b, x, 0.415, -0.822, 0.205, STONE)
            if a >= 132 or b <= -151:
                continue
            trim(a, b, x, 0.479, -0.828, -0.715, IRON)
            trim(a, b, x, 0.544, -0.407, -0.297, TRIM)
            trim(a, b, x, 0.526, 0.168, 0.295, STONE)
            trim(a, b, x, 0.371, 1.208, 1.365, STONE)
        if not (102 <= a < 132):
            for edge, sign in [(left, 1), (right, -1)]:
                for offset in (0.246, 0.406):
                    stripe(
                        a,
                        b,
                        lambda y, x=edge, s=sign, t=offset: x(y) + s * t - 0.046,
                        lambda y, x=edge, s=sign, t=offset: x(y) + s * t + 0.046,
                        RED,
                        0.022,
                    )
        for x, sgn in [(inner, 1), (outer, -1)]:
            stripe(
                a,
                b,
                lambda y, x=x, s=sgn: x(y) + s * 0.142 - 0.048,
                lambda y, x=x, s=sgn: x(y) + s * 0.142 + 0.048,
                LINE,
                0.015,
            )
    # Left-hand traffic. The outside lanes are bus lanes on the marked sections.
    for j in range(-167, 102, 3):
        stripe(
            j,
            j + 1.31,
            lambda y: track(y) - 0.049,
            lambda y: track(y) + 0.049,
            LINE,
            0.016,
        )
        for side in (-1, 1):

            def split(y, side=side):
                a, c, b = road(y)
                return (c + (a if side < 0 else b)) / 2 + 0.22 * side

            bus = (side < 0 and -98 < j < 10) or (side > 0 and -130 < j < 65)
            stripe(
                j,
                j + (3 if bus else 1.81),
                lambda y, f=split: f(y) - 0.083,
                lambda y, f=split: f(y) + 0.083,
                LINE,
                0.019,
            )
    for x, y, side in [
        (-3.114, -86, 1),
        (-3.49, -34, 1),
        (7.47, -71, -1),
        (7.33, 6, -1),
        (7.17, 44, -1),
    ]:
        for text, t in [("BUS", 0), ("LANE", -2.72)]:
            letters(
                curb(x, y + t * side, 0.026, side * pi / 2),
                text,
                0,
                0,
                0,
                1.98,
                2.06,
                LINE,
                True,
                0.072,
            )
    for y in [-148, -86, -23, 31, 75]:
        for s in (-1, 1):
            g = curb(track(y) - s * 0.932, y, 0.027, s * pi / 2)
            for u in (-0.518, 0.518):

                def p(j, w, u=u, g=g):
                    return g.p(u + 0.287 * w * cos(j), 0.204 * w * sin(j), 0)

                for j in range(12):
                    t = pi * j / 6
                    mesh.quad(
                        p(t, 1),
                        p(t + pi / 6, 1),
                        p(t + pi / 6, 0.761),
                        p(t, 0.761),
                        LINE,
                        60613,
                    )
            for start, end in [
                ((-0.48, 0), (0.23, 0.171)),
                ((0.21, 0.171), (0.29, -0.187)),
                ((0.29, -0.187), (-0.142, 0.142)),
                ((-0.142, 0.142), (-0.24, -0.201)),
                ((0.512, 0), (0.201, -0.176)),
            ]:
                u, v = start
                i, j = end
                g.rail((u, v, 0), (i, j, 0), 0.042, LINE)
    for side, x, y in [(1, -7.25, -124.34), (-1, 12.56, 78.97)]:
        stop_post(curb(x, y, -0.024, side * pi / 2), "BLACKFRIARS")
        s = road(y)
        u = s[0] + 1.697 if side == 1 else s[2] - 1.82
        for i, name in enumerate(["BUS", "STOP"]):
            letters(
                curb(u, y - side * (2 + i * 2.79), 0.032, side * pi / 2),
                name,
                0,
                0,
                0,
                2.18,
                2.2,
                YELLOW,
                True,
                0.076,
            )
        for v in [-7, 7]:
            stripe(y + v, y + v + 0.139, u - 1.48, u + 1.48, YELLOW, 0.036)
        for v in range(-7, 7, 2):
            stripe(
                y + v, y + v + 1.24, u + 0.971 * side, u + 1.12 * side, YELLOW, 0.036
            )
    for y in (-154, -129, -96, -69, -29, 4, 38, 76, 98):
        a, _, b = road(y)
        for u in (a + 0.641, b - 0.633):
            g = curb(u, y, 0.011)
            g.block(0, 0, 0, 0.598, 0.322, 0.013, 228)
            for j in range(-3, 4):
                g.block(j * 0.074, 0, 0.013, 0.027, 0.322, 0.009, 227)
    for y in (106.5, 111.6):
        a, b, c = road(y)
        for j in range(round((c - track(y) + 2) / 0.611)):
            u = track(y) - 1.667 + j * 0.611
            if a < u < b - 0.53 or b + 0.55 < u < c or abs(track(y) - u) < 1.76:
                stripe(y, y + 0.14, u - 0.072, u + 0.072, LINE, 0.024)
    for x, y, sign in [
        (-7.26, 108, 1),
        (0.67, 109, -1),
        (9.21, 113, -1),
        (-14.95, 106.7, 1),
    ]:
        signal(curb(x, y, 0, sign * pi / 2), 2 if sign < 0 else 0)


def ribs():
    # The iron rib pairs share the stone springings. Nine parallel sections
    # are sampled on the ellipse, more closely at its steeper ends.
    # On the reclaimed north foreshore the road box cuts behind the
    # ironwork. End the exposed arch on the river side of Paul's Walk.
    for span, (a, b) in enumerate(pairwise((*BEARINGS[:-1], 112.02))):
        run = 0.5 * (b - a) - 2.07
        y = 0.5 * (a + b)
        arch = grade(y) - 1.71

        def p(t, x, h=0, run=run, y=y, arch=arch):
            return F.p(x, y + run * sin(t), -2.917 + (2.917 + arch) * cos(t) + h)

        for j in range(32):
            start = -pi / 2 + pi * j / 32
            end = start + pi / 32
            y0, y1 = y + run * sin(start), y + run * sin(end)
            stripe(y0, y1, WEST, EAST, 228, -0.914, 60614)
            for band in range(9):
                x = -16.58 + 4.149 * band
                show = band in (0, 8)
                w = 0.238 if show else 0.152
                mat = IRON if show else SLATE
                for edge in (x - w, x + w):
                    mesh.quad(
                        p(start, edge),
                        p(end, edge),
                        p(end, edge, 0.751),
                        p(start, edge, 0.751),
                        mat,
                        60614,
                    )
                for h, width in ((0, w + 0.093), (0.749, w)):
                    mesh.quad(
                        p(start, x - width, h),
                        p(start, x + width, h),
                        p(end, x + width, h),
                        p(end, x - width, h),
                        mat,
                        60614,
                    )
                if show:
                    side = -1 if band == 0 else 1
                    # Red spandrel, beading, fan ribs and narrow gold fillets.
                    X = x + side * 0.129
                    mesh.quad(
                        p(start, X, 0.748),
                        p(end, X, 0.748),
                        bridgeway(X, y1, -0.612),
                        bridgeway(X, y0, -0.612),
                        184,
                        60614,
                    )
                    for rise, size, material in [
                        (0, 0.081, STONE),
                        (0.714, 0.065, STONE),
                        (0.582, 0.031, GILT),
                    ]:
                        mesh.beam(
                            p(start, x + side * 0.251, rise),
                            p(end, x + side * 0.251, rise),
                            size,
                            material,
                            60614,
                        )
                    if j % 2 == 0:
                        mesh.beam(
                            p(start, x + side * 0.173, 0.747),
                            bridgeway(x + side * 0.173, y0, -0.686),
                            0.069,
                            IRON,
                            60614,
                        )
        for s in (-1, 1):
            for q in (-0.924, -0.845, -0.763, -0.67, 0.67, 0.763, 0.845, 0.924):
                Y = y + run * q
                base = -2.917 + (2.917 + arch) * sqrt(1 - q * q) + 0.794
                height = grade(Y) - base - 0.747
                if height < 0.19:
                    continue
                g = F.child(
                    16.87 * s, Y, 0 if s == -1 else pi, base + height * 0.48, key=60614
                )
                r = min(0.34, height * 0.38)
                g.disk(-0.024, 0, 0, r, CHARCOAL, 16)
                g.disk(-0.036, 0, 0, r * 0.75, GILT, 16)
                for k in range(6):
                    g.disk(
                        -0.043,
                        r * 0.567 * cos(k * pi / 3),
                        r * 0.567 * sin(k * pi / 3),
                        r * 0.247,
                        CHARCOAL,
                        7,
                    )


def pier(y):
    g = F.child(0, y, key=60617)
    top = grade(y)
    g.block(0, 0, -6.641, 34.131, 4.344, top + 6.43, SLATE)
    for side in (-1, 1):
        a = g.child(17.286 * side, 0, 0 if side == 1 else pi)
        # Rounded granite cutwater with projecting columns and Portland caps.
        a.lathe(
            1.769,
            0,
            [
                (-6.71, 3.114),
                (-3.98, 3.11),
                (-3.87, 3.24),
                (-3.47, 3.24),
                (-3.31, 2.72),
                (-2.772, 2.61),
                (-2.58, 2.14),
                (top - 0.697, 2.147),
                (top - 0.53, 2.36),
            ],
            SLATE,
            20,
        )
        a.lathe(
            1.768,
            0,
            [
                (top - 1.05, 2.21),
                (top - 0.91, 2.593),
                (top - 0.391, 2.79),
                (top - 0.29, 3.075),
                (top + 0.161, 3.09),
                (top + 0.258, 2.982),
            ],
            STONE,
            26,
        )
        a.block(1.012, 0, top - 0.59, 2.22, 5.67, 0.814, STONE)
        for j in range(-7, 8):
            t = j * pi / 17
            a.limb(
                (1.77 + 2.127 * cos(t), 2.127 * sin(t), top - 1.42),
                (1.77 + 2.77 * cos(t), 2.77 * sin(t), top - 0.45),
                0.097,
                0.202,
                STONE,
                5,
            )
        for j in range(-15, 16):
            t = j * pi / 30
            a.lathe(
                1.77 + 2.821 * cos(t),
                2.821 * sin(t),
                [
                    (top + 0.216, 0.082),
                    (top + 0.461, 0.076),
                    (top + 0.587, 0.113),
                    (top + 1.136, 0.056),
                    (top + 1.259, 0.104),
                ],
                STONE,
                6,
            )
        for z, r in [(top + 0.27, 0.151), (top + 1.273, 0.123)]:
            for j in range(-12, 12):
                t = j * pi / 24

                def point(t, z=z):
                    return 1.77 + 2.826 * cos(t), 2.826 * sin(t), z

                a.rail(point(t), point(t + pi / 24), r * 2, STONE)
        lamp(a.child(2.63, 0, z=top + 0.192))


def lamp(g):
    # Faceted cast-iron column and a pair of lanterns with gilded collars.
    g.lathe(
        0,
        0,
        [
            (0, 0.265),
            (0.137, 0.294),
            (0.279, 0.246),
            (0.741, 0.217),
            (0.796, 0.243),
            (0.908, 0.171),
            (1.48, 0.132),
            (1.569, 0.152),
            (1.59, 0.118),
            (4.129, 0.079),
            (4.204, 0.161),
            (4.373, 0.112),
            (4.772, 0.092),
            (4.89, 0.031),
        ],
        CHARCOAL,
        10,
    )
    for z, r in [(0.784, 0.242), (1.481, 0.174), (4.221, 0.153), (4.551, 0.111)]:
        g.lathe(0, 0, [(z, r), (z + 0.054, r)], GILT, 12)
    for side in (-1, 1):
        y = side * 0.746
        g.rail((0, 0, 3.83), (0, y, 4.366), 0.114, CHARCOAL)
        g.rail((0, 0, 4.293), (0, y, 4.41), 0.095, CHARCOAL)
        g.lathe(
            0,
            y,
            [(4.348, 0.173), (4.419, 0.159), (4.485, 0.241), (4.537, 0.203)],
            GILT,
            8,
        )
        g.lathe(0, y, [(4.541, 0.166), (4.93, 0.298), (5.141, 0.293)], LANTERN, 8)
        for i in range(4):
            a = i * pi / 2
            g.rail(
                (0.167 * cos(a), y + 0.167 * sin(a), 4.512),
                (0.301 * cos(a), y + 0.301 * sin(a), 5.131),
                0.038,
                CHARCOAL,
            )
        g.lathe(
            0,
            y,
            [
                (5.121, 0.341),
                (5.167, 0.354),
                (5.309, 0.151),
                (5.372, 0.067),
                (5.49, 0.023),
            ],
            CHARCOAL,
            8,
        )


def balustrade():
    for s in (-1, 1):
        x = WEST if s < 0 else EAST
        # Narrow, foiled openings with individual stone uprights.
        for a, b in pairwise(BEARINGS):
            start = a + 2.98
            end = b - 2.98 if s == 1 else min(85.93, b - 2.98)
            if end <= start:
                continue
            n = round((end - start) / 0.714)
            for j in range(n):
                y = start + (end - start) * j / n
                f = curb(x, y, 0.295, pi / 2)
                w = (end - start) / n
                f.block(0, 0, 0, 0.137, 0.263, 0.965, STONE)
                f.block(0, 0, 0.45, 0.206, 0.283, 0.209, STONE)
                for r in (-1, 1):
                    f.rail(
                        (w * 0.5, 0, 0.882),
                        (w * (0.5 + 0.464 * r), 0, 0.546),
                        0.117,
                        STONE,
                    )
            lamp(curb(x, (a + b) * 0.5, 0.261, 0))
    # The west coping curves out beyond the fourth pier. Align each
    # stone with its tangent, including across the flared abutment.
    for a, b in [(89.21, 109), (109, 125), (125, 128.92)]:
        n = round((b - a) / 0.708)
        for j in range(n):
            y = a + (b - a) * j / n
            v = a + (b - a) * (j + 1) / n
            x = west(y)
            w = sqrt((west(v) - x) ** 2 + (v - y) ** 2)
            f = curb(x, y, 0.293, atan2(v - y, west(v) - x))
            f.block(0, 0, 0, 0.159, 0.282, 1.014, STONE)
            f.block(0, 0, 0.411, 0.227, 0.313, 0.215, STONE)
            f.rail((0.033, 0, 0.59), (w * 0.5, 0, 0.903), 0.112, STONE)
            f.rail((w * 0.5, 0, 0.903), (w - 0.033, 0, 0.59), 0.112, STONE)
    lamp(curb(west(109), 109, 0.295, 0))
    for y in (-147, 129):
        for s in (-1, 1):
            x = west(y) if s < 0 else EAST
            g = curb(x, y, 0.14, 0)
            g.block(0, 0, -0.39, 1.388, 1.392, 1.551, STONE)
            g.block(0, 0, 1.16, 1.521, 1.541, 0.241, TRIM)
            lamp(g.child(0, 0, z=1.41))


def run():
    carriageways()
    ribs()
    for y in PIERS:
        pier(y)
    balustrade()
    embankment.lower(F, grade, west, EAST)


CAMERAS = [
    VIEW.view("Blackfriars Bridge", (-134, -83, 19), (-2, -18, 2), 52),
    VIEW.view("The road arches", (-92, 3.1, 1.83), (0, 7, 0.45), 57),
    VIEW.view(
        "Northbound cycle track",
        (-9.18, -82, grade(-82) + 1.886),
        (-9.42, 40, grade(40) + 1.24),
        56,
    ),
    VIEW.view(
        "Bridge lamps",
        (14.57, 51, grade(51) + 1.836),
        (16.346, 81, grade(81) + 2.8),
        60,
    ),
    VIEW.view(
        "Bus stop on the Thames",
        (-13.018, -135.62, grade(-135.62) + 1.978),
        (-7.3, -124.34, grade(-124.34) + 2.04),
        56,
    ),
    VIEW.view("River bridges", (-207, 55, 122), (54, -21, 2.7), 65),
    VIEW.view("Bridge piers", (-48, -71, 2.33), (-19, -40, 1.28), 49),
    VIEW.view("The two bridges", (16.04, -18, grade(-18) + 2.5), (84, 5, 7.692), 51),
    VIEW.view(
        "Blackfriars junction", (8.75, 95.64, grade(96) + 2.08), (2.1, 154.46, 2.15), 55
    ),
    VIEW.view(
        "Blackfriars south ramp",
        (14.2, -109, grade(-109) + 1.98),
        (10.27, -179, 1.95),
        54,
    ),
]

CAMERAS.extend(
    [
        VIEW.view("Blackfriars Underpass", (-53, 120.55, 1.958), (-3, 120.4, 2.19), 55),
        VIEW.view(
            "Cycleway below the bridge", (12, 125.1, 1.909), (-31, 124.38, 1.93), 58
        ),
        VIEW.view("Paul’s Walk", (-33, 101.59, 1.997), (11, 102.59, 1.82), 54),
        VIEW.view(
            "Victoria Embankment slip", (-121, 127.29, 2.23), (-64, 136.82, 1.97), 58
        ),
        VIEW.view("The north abutment", (-63, 73, 21), (-12, 111, 1.86), 57),
    ]
)
