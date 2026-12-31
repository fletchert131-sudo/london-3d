"""Lord's, in the 2026 Test season with the new Allen seats in use.

The local x axis points up the pitch to the Media Centre. Heights follow
the fall of the outfield from the Grand Stand to the Tavern side.
"""

import itertools
from math import atan2, cos, pi, sin, sqrt, tau
from random import Random

from bank_forms import Frame
from lettering import letters
from mesh import cap, pieces, shell, tri
from shapely.geometry import Polygon, box
from wren import (
    ASH,
    BRONZE,
    EDGE,
    GILT,
    IRON,
    LEAD,
    OAK,
    TRIM,
    around,
    block,
    fan,
    panel,
)

EXCLUDE = {
    19790003,
    224810338,
    429408669,
    429408670,
    429408671,
    429408672,
    429408674,
    429408675,
    429408676,
    429408677,
}
BASE = Frame(-6129.03, 2169.91, 0.632, key=54900)
STEEL, DARK, WHITE, RED, GLASS, CLAY = 227, 228, 132, 196, 191, 199
AXIS = 2.65
# Front and back of each tier, from the OSM outlines in the ground frame.
STANDS = {
    "Allen": [
        (-78.4, -35.8, -98.7, -34.5),
        (-77.2, -46.4, -98, -50.7),
        (-75.4, -53.3, -93.9, -61.6),
    ],
    "Tavern": [
        (-75.4, -53.3, -93.9, -61.6),
        (-71.7, -59.1, -85.9, -73.7),
        (-66.4, -63.1, -73.6, -83),
        (-59.1, -66.3, -65.4, -85.8),
        (-52.4, -67.4, -53.7, -88.1),
        (-5.9, -65.9, -5.5, -86.8),
    ],
    "Mound": [
        (-5.9, -65.9, -5.5, -93.2),
        (39.7, -64.7, 43.7, -92.3),
        (49, -62.7, 58.8, -89.4),
        (60.5, -57.2, 73.9, -82.2),
        (68.7, -48.5, 91.3, -69.6),
    ],
    "Edrich": [
        (68.7, -48.5, 102.6, -77.4),
        (75.9, -37.8, 113.2, -59.7),
        (80.1, -26.5, 119, -36.1),
        (80.39, -18.1, 118.93, -19.2),
        (81, -2.3, 118.8, -2.3),
    ],
    "Compton": [
        (80.9, 6.7, 118.5, 6.7),
        (80.63, 23.1, 118.19, 24.7),
        (80.4, 37.3, 117.2, 31.1),
        (77.9, 47.5, 115.9, 51.9),
        (75.5, 52.2, 110.6, 68.1),
        (68.9, 59.7, 101.6, 79.5),
        (62, 63.4, 81.7, 85.2),
        (51.8, 65.6, 51.7, 80.7),
    ],
    "Grand": [(51.8, 65.6, 51.4, 88.2), (-49, 64, -49.4, 86.7)],
    "Warner": [
        (-49, 64, -49.4, 86.7),
        (-59.4, 62.2, -80.3, 86.4),
        (-66, 58.1, -93.6, 77.5),
        (-71.4, 52.8, -96.3, 68.9),
        (-74.5, 46.9, -96.7, 48.2),
        (-76, 36.4, -100.5, 36.2),
    ],
}


def world(points):
    return Polygon([BASE.p(x, y)[:2] for x, y in points])


CLEARANCE = world(
    [
        (-110, -32),
        (-99, -51),
        (-86, -74),
        (-54, -89),
        (-6, -93),
        (49, -92),
        (74, -83),
        (103, -78),
        (116, -53),
        (119, -36),
        (119, 34),
        (111, 69),
        (102, 80),
        (77, 87),
        (52, 88),
        (-49, 87),
        (-81, 87),
        (-94, 81),
        (-99, 69),
        (-101, 37),
        (-110, 27),
    ]
)
FIELD = Polygon(
    [
        (-78.3, -31),
        (-78.6, 36.4),
        (-76, 36.4),
        (-74.5, 46.9),
        (-71.4, 52.8),
        (-65, 58.9),
        (-60.5, 61.5),
        (-49, 64),
        (54.6, 65.5),
        (64.9, 62.3),
        (68.9, 59.7),
        (75.5, 52.2),
        (77.9, 47.5),
        (80.4, 37.3),
        (81, -2.3),
        (80.1, -26.5),
        (75.9, -37.8),
        (68.7, -48.5),
        (60.5, -57.2),
        (55.7, -59.8),
        (50.4, -62.5),
        (39.7, -64.7),
        (-49.2, -67.4),
        (-58.7, -66.5),
        (-66.4, -63.1),
        (-73.2, -57.1),
        (-75.4, -53.3),
        (-77.2, -46.4),
    ]
)


def level(y):
    return 1.657 + 0.01851 * y


def grass():
    for j in range(-12, 12):
        for k in range(-10, 10):
            x, y = 7.37 * j, AXIS + 7.37 * k
            for p in pieces(FIELD.intersection(box(x, y, x + 7.37, y + 7.37))):
                cap(
                    [[BASE.p(a, b, level(b)) for a, b in list(p.exterior.coords)[:-1]]],
                    194,
                    54900 + (j + k) % 2,
                )
    shape = list(FIELD.exterior.coords)[:-1]
    shell(
        [BASE.p(x, y, 0.056) for x, y in shape],
        [BASE.p(x, y, level(y)) for x, y in shape],
        210,
        54900,
    )
    rope = list(FIELD.buffer(-2.852, quad_segs=3).exterior.coords)
    for j, (x, y) in enumerate(rope[:-1]):
        u, v = rope[j + 1]
        BASE.rail((x, y, level(y) + 0.067), (u, v, level(v) + 0.067), 0.112, WHITE)

    def strip(x, y, w, d, z, key, mat=194):
        g = BASE.child(0, AXIS, key=key)
        a, b = y - d / 2, y + d / 2
        l, r = x - w / 2, x + w / 2
        u, v = level(a + AXIS) + z, level(b + AXIS) + z
        g.face((l, a, u), (r, a, u), (r, b, v), (l, b, v), mat)

    for k in range(-5, 6):
        strip(0, k * 3.048, 24.861, 3.048, 0.021, 54903 if k % 2 else 54901)
    strip(0, 0, 25.017, 3.064, 0.032, 54902)
    rng = Random(7639)
    for i in range(420):
        x = (
            rng.uniform(-12.2, 12.2)
            if i % 3 == 0
            else rng.gauss(9.832, 1.07) * (-1 if i % 2 else 1)
        )
        strip(
            x,
            rng.uniform(-1.46, 1.46),
            rng.uniform(0.032, 0.26),
            rng.uniform(0.021, 0.074),
            0.041 + i * 0.000009,
            54904,
            186 if i % 4 else 187,
        )
    # A 22-yard strip, two full wickets, the popping, bowling and return
    # creases. Pegs and bails have separate turned profiles.
    for s in (-1, 1):
        x = s * 10.0584
        strip(x - 0.027 * s, 0, 0.054, 2.644, 0.049, 54904, WHITE)
        strip(x - 1.247 * s, 0, 0.054, 3.899, 0.053, 54904, WHITE)
        f = BASE.child(x, AXIS, z=level(AXIS) + 0.031, key=54904)
        for k in (-1, 1):
            strip(x + 0.022 * s, k * 1.345, 2.534, 0.049, 0.058, 54904, WHITE)
            for j in range(-3, 4):
                r = 0.031 if j in (-3, 3) else 0.018 if j % 2 == 0 else 0.014
                a = k * 0.095 * (j + 3) / 7
                b = k * 0.095 * (j + 4) / 7
                f.limb((0, a, 0.716), (0, b, 0.716), r * 0.419, r * 0.397, 208, 7)
        for y in (-0.095, 0, 0.095):
            f.lathe(
                0,
                y,
                [(0, 0.018), (0.245, 0.019), (0.611, 0.019), (0.709, 0.017)],
                187,
                10,
            )
            for k in range(3):
                f.lathe(
                    0,
                    y,
                    [(0.252 + 0.091 * k, 0.0196), (0.289 + 0.091 * k, 0.0196)],
                    223,
                    8,
                )
    f = BASE.child(-8.182, AXIS + 0.395, z=level(AXIS + 0.395) + 0.071, key=54904)
    # One red ball on the dry strip. Raised seam and twin lines of stitching.
    hoops = [
        [
            f.p(
                0.036 * cos(i * pi / 10) * cos(j * tau / 16),
                0.036 * cos(i * pi / 10) * sin(j * tau / 16),
                0.036 * sin(i * pi / 10),
            )
            for j in range(16)
        ]
        for i in range(-4, 5)
    ]
    for i in range(1, len(hoops)):
        shell(hoops[i - 1], hoops[i], 184, f.key)
    for s, row in ((-1, hoops[0]), (1, hoops[-1])):
        for j, p in enumerate(row):
            tri(f.p(0, 0, s * 0.036), p, row[j - 1], 184, f.key)

    def seam(t, z):
        return 0.0368 * cos(t), 0.0368 * sin(t), z

    for i in range(16):
        a, b = tau * i / 16, tau * (i + 1) / 16
        f.face(seam(a, -0.002), seam(b, -0.002), seam(b, 0.002), seam(a, 0.002), 223)
        for s in (-1, 1):
            f.face(
                seam(a, s * 0.002),
                seam(b - 0.102, s * 0.003),
                seam(b - 0.104, s * 0.0055),
                seam(a, s * 0.0046),
                203,
            )


def press():
    f = BASE.child(91.68, AXIS, z=22.196, key=54905)

    # Full 3D aluminium shell. Cross sections taper towards the nursery
    # ground while the broad front glass rakes down towards the square.
    def profile(x, w, h, offset, power, lean):
        row = []
        for j in range(72):
            a = j * tau / 72
            c, s = cos(a), sin(a)
            u = (1 if c >= 0 else -1) * abs(c) ** power
            v = (1 if s >= 0 else -1) * abs(s) ** power
            row.append((x - lean * v, w * u, offset + h * v))
        return row

    contours = [
        (0.11, 17.33, 4.594, -0.015, 0.414, 1.43),
        (0.071, 17.51, 4.771, 0, 0.442, 1.439),
        (0.317, 18.083, 5.211, 0, 0.487, 1.369),
        (1.692, 19.049, 5.969, 0, 0.554, 1.182),
        (3.603, 19.782, 6.589, 0, 0.576, 0.978),
        (6.31, 20.063, 6.978, 0.077, 0.622, 0.411),
        (9.014, 19.527, 7.037, 0.139, 0.677, 0.159),
        (11.32, 18.423, 6.819, 0.163, 0.708, 0),
        (14.613, 16.243, 6.036, 0.168, 0.768, 0),
        (17.32, 13.452, 5.143, 0.131, 0.812, 0),
        (19.14, 10.394, 3.923, 0.118, 0.859, 0),
        (20.63, 6.349, 2.403, 0.101, 0.927, 0),
        (21.04, 3.156, 1.35, 0.119, 0.977, 0),
        (21.293, 0.882, 0.415, 0.127, 1, 0),
    ]
    rows = [profile(*r) for r in contours]
    for j, r in enumerate(rows):
        if j:
            shell(
                [f.p(*p) for p in rows[j - 1]],
                [f.p(*p) for p in r],
                228 if j == 1 else WHITE,
                f.key,
            )
    for j in range(72):
        tri(f.p(0.11, 0, -0.015), f.p(*rows[0][j - 1]), f.p(*rows[0][j]), 201, f.key)
        tri(
            f.p(21.328, 0, 0.127),
            f.p(*rows[-1][j - 1]),
            f.p(*rows[-1][j]),
            WHITE,
            f.key,
        )

    def pt(y, z):
        return (0.083 - 1.43 * (z + 0.015) / 4.594, y, z)

    for j in range(-9, 10):
        y = j * 1.834
        h = 4.572 * (1 - abs(y / 17.331) ** 4.83) ** 0.207
        f.rail(pt(y, -h), pt(y, h), 0.043, 228)
    for z in (-2.973, 0.439, 2.673):
        w = 17.309 * (1 - abs(z / 4.594) ** 4.831) ** 0.207
        f.rail(pt(-w, z), pt(w, z), 0.074, 228)
    for s in (-1, 1):
        f.lathe(
            10.707,
            s * 7.933,
            [
                (-22.12, 3.211),
                (-20.14, 3.182),
                (-9.231, 3.113),
                (-6.953, 3.467),
                (-4.89, 3.561),
            ],
            203,
            28,
        )
        for i in range(5):
            f.lathe(
                10.707,
                s * 7.933,
                [(-20.149 + 2.773 * i, 3.221), (-20.063 + 2.773 * i, 3.218)],
                STEEL,
                24,
            )
        for j in range(5):
            for k in range(5):
                f.block(
                    8.058,
                    s * 7.933 + (k - 2) * 0.821,
                    -19.85 + j * 2.731,
                    1.014,
                    0.619,
                    1.511,
                    GLASS,
                )
        for j in range(6):
            y = s * (2.372 + j * 1.989)
            f.block(9.29, y, -8.533, 1.7, 0.137, 2.794, STEEL)
    f.block(6.767, 0, -8.611, 5.817, 26.23, 2.192, 201)
    f.block(6.767, 0, -8.861, 6.416, 26.682, 0.317, 203)
    for j in range(-10, 11):
        f.block(3.863, j * 1.286, -8.58, 0.143, 0.071, 2.172, STEEL)
    f.block(5.628, 0, -12.905, 1.129, 2.683, 4.125, 228)
    f.block(3.271, 0, -11.387, 3.863, 5.996, 0.278, 203)
    f.block(2.843, 0, -10.977, 3.544, 5.64, 1.411, GLASS)
    f.block(2.646, 0, -9.588, 4.127, 6.03, 0.163, 203)
    # The white sight screen closes off the view through the opening behind the bowler.
    g = BASE.child(82.33, AXIS, key=54905)
    g.block(0.166, 0, 1.518, 0.493, 10.74, 5.133, EDGE)
    for j in range(22):
        block(g, -0.061, 0, 1.671 + j * 0.219, 10.17, 0.147, 0.203, WHITE)
    for s in (-1, 1):
        block(g, 0.18, 5.242 * s, 1.531, 0.211, 0.489, 5.171, 203)


def railing(g, width, z, ornate=False):
    block(g, 0.039, 0, z, width, 0.213, 0.129, 203)
    block(g, 0.034, 0, z + 0.918, width, 0.174, 0.088, WHITE)
    n = int(width / (0.533 if ornate else 0.696))
    for j in range(n):
        y = (j + 0.5 - n / 2) * width / n
        block(g, 0.021, y, z + 0.104, 0.061, 0.122, 0.834, WHITE)
        if ornate:
            for s in (-1, 1):
                g.rail(
                    (-0.099, y - 0.211 * s, z + 0.151),
                    (-0.099, y + 0.202 * s, z + 0.873),
                    0.042,
                    203,
                )


def pavilion():
    f = BASE.child(-85.74, AXIS, pi, z=1.819, key=54906)
    f.block(8.16, 0, -1.731, 16.301, 66.749, 11.896, RED)
    f.block(11.406, 0, 9.792, 9.885, 48.11, 3.144, CLAY)
    f.block(16.197, 0, 4.109, 4.261, 63.988, 7.541, RED)
    # A level terrace meets the sloping edge of the outfield. The central
    # opening and shallow landing keep the walk from the players' door clear.
    f.block(-3.648, 0, -1.796, 7.367, 66.732, 1.799, RED)
    f.block(-3.675, 0, -0.348, 7.423, 66.826, 0.353, 199)
    for sign in (-1, 1):
        g = f.child(-7.354, sign * 18.071)
        block(g, -0.023, 0, -0.326, 30.553, 0.151, 0.359, 198)
        fencing(g, 30.43)
    # Long Room and the pair of deep, open viewing levels in front.
    for j in range(-7, 8):
        t = f.child(0, j * 2.748)
        for z, h in ((1.089, 4.014), (6.312, 2.583)):
            panel(t, -0.056, 0, z, 2.014, h, 201)
            for l in (-1, 0, 1):
                block(t, -0.022, l * 0.991, z, 0.081, 0.169, h, 203)
            block(t, -0.117, 0, z + 0.627 * h, 2.069, 0.083, 0.082, 203)
            block(t, 0.031, 0, z - 0.084, 2.127, 0.269, 0.111, ASH)
        block(t, 0.046, 1.331, 0.139, 0.48, 0.401, 9.966, RED)
        block(t, 0.092, 1.331, 0.797, 0.574, 0.591, 0.254, CLAY)
        block(t, 0.092, 1.331, 4.94, 0.613, 0.559, 0.367, CLAY)
        if j % 2 == 0:
            for z in (0.663, 6.068):
                f.lathe(
                    -2.381,
                    j * 2.752,
                    [
                        (z, 0.126),
                        (z + 0.273, 0.092),
                        (z + 4.877, 0.082),
                        (z + 5.049, 0.171),
                    ],
                    BRONZE,
                    9,
                )
    for s in (-1, 1):
        t = f.child(-0.271, 0.483 * s)
        block(t, 0.079, 0, 0.074, 0.953, 0.137, 3.072, OAK)
        panel(t, -0.077, 0, 0.796, 0.754, 2.169, 201)
        block(t, -0.05, s * 0.376, 1.152, 0.059, 0.138, 0.41, GILT)
        block(t, -0.077, 0, 1.281, 0.817, 0.048, 0.072, BRONZE)
    for z in (5.738, 10.013):
        f.block(-1.281, 0, z - 0.412, 3.514, 43.136, 0.424, 203)
        f.block(-1.351, 0, z - 0.249, 3.682, 43.351, 0.083, WHITE)
        railing(f.child(-3.059, 0), 42.93, z, z > 7)
    for j in range(-15, 16):
        f.block(-2.341, 1.339 * j, 9.219, 1.033, 0.132, 0.413, RED)
    f.block(2.116, 0, 9.711, 10.027, 43.188, 0.342, 228)
    for k in range(8):
        f.block(-2.146 + k * 1.056, 0, 10.013, 0.971, 41.641, 0.211 + 0.373 * k, 229)
        f.block(-1.943 + k * 1.056, 0, 10.164 + 0.373 * k, 0.432, 41.569, 0.452, 203)
    for j in range(-6, 7):
        p = j * 3.312
        f.lathe(
            -2.694,
            p,
            [(10.022, 0.119), (10.39, 0.077), (15.991, 0.083), (16.228, 0.166)],
            203,
            9,
        )
        f.rail((-2.729, p, 15.997), (3.941, p, 17.056), 0.113, 203)
        f.rail((3.941, p, 17.055), (11.796, p, 15.964), 0.138, 203)
    for a, b, z, t in ((-3.027, 3.941, 16.031, 17.117), (3.941, 12.301, 17.117, 15.97)):
        f.face((a, -21.702, z), (a, 21.702, z), (b, 21.702, t), (b, -21.702, t), LEAD)
        for j in range(-24, 25):
            f.rail((a, 0.889 * j, z), (b, 0.889 * j, t), 0.078, STEEL)
    for s in (-1, 1):
        g = f.child(-1.911, s * 26.895)
        g.block(6.118, 0, -0.312, 12.392, 12.986, 13.642, RED)
        for i in (-1, 1):
            block(g, 0.043, i * 5.624, 0.273, 0.994, 0.334, 12.984, CLAY)
            for y in (1.763, 3.289, 4.783):
                panel(g, -0.144, i * y, 1.241, 1.071, 3.592, GLASS)
                block(g, -0.134, i * y, 3.169, 1.131, 0.153, 0.094, 203)
            g.disk(-0.146, i * 4.431, 11.464, 0.852, CLAY)
            g.disk(-0.189, i * 4.431, 11.464, 0.683, GILT)
            g.disk(-0.217, i * 4.431, 11.464, 0.596, GLASS)
            block(g, -0.205, i * 4.431, 10.868, 0.093, 0.092, 1.203, TRIM)
            block(g, -0.213, i * 4.431, 11.418, 1.255, 0.116, 0.076, TRIM)
            panel(g, -0.134, i * 4.458, 6.439, 0.977, 1.881, GLASS)
            block(g, 0.014, i * 4.458, 6.311, 1.348, 0.308, 0.164, TRIM)
        for j in range(-2, 3):
            panel(g, -0.147, j * 1.333, 10.611, 1.097, 1.89, GLASS)
            block(g, -0.157, j * 1.333, 12.337, 1.167, 0.109, 0.091, TRIM)
        fan(g, -0.149, 0, 5.731, 2.648, 1.313, 0.338, GLASS, 3)
        for j in (-1, 0, 1):
            block(g, -0.147, j * 1.353, 1.149, 0.121, 0.229, 4.017, TRIM)
        panel(g, -0.102, 0, 1.149, 5.096, 4.117, GLASS)
        for z in (0.951, 5.318, 9.647, 12.941):
            block(g, 0.073, 0, z, 13.163, 0.571, 0.276, CLAY)
        block(g, 0.027, 0, 5.291, 6.216, 1.112, 0.431, TRIM)
        railing(g.child(-1.014, 0), 6.001, 5.712, True)
        railing(g.child(-0.281, 0), 12.844, 13.011)
        h = g.child(5.771, 0)
        h.block(0, 0, 12.986, 12.031, 12.816, 0.321, RED)
        for t in around(h, 4, 6.102):
            for j in (-2, -1, 0, 1):
                t.lathe(
                    0,
                    j * 3.031,
                    [
                        (13.211, 0.126),
                        (13.352, 0.094),
                        (15.873, 0.091),
                        (16.193, 0.146),
                    ],
                    203,
                    8,
                )
            t.face(
                (-0.461, -6.563, 16.179),
                (-0.461, 6.563, 16.179),
                (2.416, 3.686, 17.951),
                (2.416, -3.686, 17.951),
                222,
            )
            for j in range(-6, 7):
                t.rail(
                    (-0.471, j * 1.073, 16.21), (2.409, j * 0.606, 17.989), 0.067, 203
                )
            b = t.child(2.383, 0)
            block(b, 0.174, 0, 17.924, 7.504, 0.364, 1.671, 203)
            block(b, -0.164, 0, 18.102, 7.166, 0.074, 1.123, 229)
            for j in range(-6, 7):
                for d in (-1, 1):
                    b.rail(
                        (-0.279, 0.538 * j + d * 0.231, 18.108),
                        (-0.279, 0.538 * j - d * 0.231, 19.228),
                        0.054,
                        TRIM,
                    )
            b.disk(-0.312, 0, 18.671, 0.583, GILT)
            tri(
                h.p(0, 0, 20.994),
                b.p(-0.263, -3.982, 19.544),
                b.p(-0.263, 3.982, 19.544),
                WHITE,
                b.key,
            )
        h.lathe(
            0,
            0,
            [(20.911, 0.18), (21.326, 0.139), (21.663, 0.081), (22.016, 0.037)],
            GILT,
            8,
        )
        h.lathe(-7.42, 0, [(0.623, 0.136), (18.021, 0.076), (23.342, 0.042)], 203, 9)
        pennant(h, -7.421, 0, 21.589, 2.781, 1.637)
        masonry(g, s)
        side = f.child(7.611, s * 33.412, -pi * s / 2)
        for k in range(-2, 3):
            for z in (1.241, 6.377):
                panel(side, -0.093, 3.472 * k, z, 1.759, 2.994, GLASS)
                block(side, 0.015, 3.472 * k, z - 0.183, 1.93, 0.377, 0.207, TRIM)
        for j in range(4):
            y = s * (18.11 + j * 3.687)
            f.block(14.211, y, 11.21, 0.931, 0.97, 3.818, RED)
            f.block(14.211, y, 14.902, 1.167, 1.11, 0.23, CLAY)
    # Rear entrance and linked wings facing the museum.
    g = f.child(18.361, 0, pi)
    block(g, 2.06, 0, -1.704, 63.903, 2.074, 6.131, RED)
    for side in (-1, 1):
        block(g, 0.048, 21.104 * side, -1.656, 10.691, 4.328, 14.111, RED)
        block(g, 0.061, 21.104 * side, 12.046, 11.309, 4.801, 0.449, CLAY)
        t = g.child(-4.328, 21.104 * side)
        for j in range(-1, 2):
            for z in (-0.196, 3.773, 7.682):
                block(t, 0.031, j * 3.041, z - 0.169, 2.096, 0.271, 0.198, CLAY)
                panel(t, -0.117, j * 3.041, z, 1.638, 2.536, GLASS)
                block(t, -0.071, j * 3.041, z, 0.078, 0.132, 2.563, TRIM)
                block(t, -0.121, j * 3.041, z + 1.782, 1.649, 0.109, 0.103, TRIM)
        for y in (3.243, 6.862, 10.381, 13.901, 28.319, 31.033):
            for z in (-0.312, 4.137, 8.129):
                if y > 25 and z > 8:
                    continue
                panel(g, -0.062, y * side, z, 1.916, 2.568, GLASS)
                block(g, -0.021, y * side, z - 0.157, 2.14, 0.281, 0.161, CLAY)
                block(g, -0.053, y * side, z, 0.091, 0.116, 2.533, 203)
                block(g, -0.108, y * side, z + 1.896, 1.911, 0.11, 0.078, 203)
            block(g, 0.034, y * side, 3.431, 3.212, 0.246, 0.398, CLAY)
        for z in (3.321, 7.218, 11.482):
            block(t, 0.025, 0, z, 10.996, 0.359, 0.209, CLAY)
    for z in (3.321, 7.218, 11.482):
        block(g, 0.025, 0, z, 31.729, 0.359, 0.209, CLAY)
    fan(g, -0.123, 0, -1.544, 1.441, 3.001, 0.262, OAK, 2)
    block(g, -0.063, 0, 3.107, 4.388, 2.931, 0.339, 228)
    block(g, -2.874, 0, 3.113, 4.391, 0.231, 0.577, 183)
    letters(g, "PAVILION", -3.146, 0, 3.244, 2.951, 0.301, GILT, serif=True)
    for s in (-1, 1):
        g.lathe(
            -2.756,
            s * 1.969,
            [(-1.612, 0.161), (-1.274, 0.116), (2.938, 0.089), (3.144, 0.179)],
            BRONZE,
            9,
        )
        for y in (0.657, 1.212):
            block(g, -0.131, s * y, -1.421, 0.069, 0.081, 2.891, GILT)
    # Pavilion benches and the central aisle onto the square.
    for j in range(-5, 6):
        if j == 0:
            continue
        y = 5.992 * j
        for k in range(5):
            z = 0.011 + 0.138 * k
            f.block(-6.87 + 0.737 * k, y, z - 0.443, 0.773, 5.658, 0.477, 229)
            # Independent slats catch the highlights. The rear posts on
            # the first and last bays stop the line of benches at each aisle.
            x = -6.824 + 0.737 * k
            for r in range(3):
                u = x + (r - 1) * 0.154
                v = x + 0.207 + r * 0.014
                f.face(
                    (u - 0.068, y - 2.656, z + 0.309),
                    (u - 0.068, y + 2.656, z + 0.309),
                    (u + 0.068, y + 2.656, z + 0.317),
                    (u + 0.068, y - 2.656, z + 0.317),
                    WHITE,
                )
                h = z + 0.386 + r * 0.132
                f.face(
                    (v, y - 2.648, h),
                    (v, y + 2.648, h),
                    (v + 0.022, y + 2.648, h + 0.109),
                    (v + 0.022, y - 2.648, h + 0.109),
                    222,
                )
            for sign in (-1, 1):
                f.rail(
                    (x + 0.173, y + sign * 2.391, z),
                    (x + 0.271, y + sign * 2.391, z + 0.762),
                    0.044,
                    STEEL,
                )
                f.rail(
                    (x - 0.184, y + sign * 2.391, z + 0.092),
                    (x - 0.177, y + sign * 2.391, z + 0.301),
                    0.046,
                    STEEL,
                )
            f.block(x + 0.283, y, z + 0.037, 0.071, 5.102, 0.269, 203)
    f.block(-3.483, 0, -0.126, 6.984, 5.571, 0.187, ASH)
    f.face(
        (-6.94, -2.78, 0.061),
        (-6.94, 2.78, 0.061),
        (-7.581, 2.78, level(AXIS - 2.78) - 1.803),
        (-7.581, -2.78, level(AXIS + 2.78) - 1.803),
        212,
    )
    for sign in (-1, 1):
        for y in (2.922, 32.93):
            g = f.child(-7.322, sign * y)
            g.block(0, 0, -0.012, 0.192, 0.182, 1.054, 203)
            g.block(0, 0, 1.026, 0.228, 0.238, 0.124, WHITE)
        g = f.child(-7.731, 2.937 * sign, sign * pi / 2)
        g.rail((0.008, -0.423, 0.815), (0.008, 2.681, 0.826), 0.046, WHITE)
    veranda(f)


def fencing(g, w):
    # The perimeter is a white timber paling. Only the top of each slat
    # sticks up above the two continuous rails.
    for z in (0.211, 0.756):
        g.block(0.008, 0, z, 0.104, w, 0.069, 203)
    n = round(w / 0.173)
    for j in range(n):
        y = w * ((j + 0.5) / n - 0.5)
        x = -0.053
        g.face(
            (x, y - 0.046, 0.033),
            (x, y + 0.046, 0.033),
            (x, y + 0.046, 0.907),
            (x, y - 0.046, 0.907),
            WHITE,
        )
        g.face(
            (x, y + 0.046, 0.034),
            (x + 0.06, y + 0.046, 0.034),
            (x + 0.06, y + 0.046, 0.907),
            (x, y + 0.046, 0.907),
            203,
        )
        tri(
            g.p(x, y - 0.046, 0.907),
            g.p(x, y + 0.046, 0.907),
            g.p(x, y, 0.996),
            WHITE,
            g.key,
        )
    for j in range(1, 13):
        y = w * (j / 13 - 0.5)
        g.block(-0.019, y, -0.022, 0.142, 0.136, 1.019, WHITE)
        g.block(-0.023, y, 0.992, 0.182, 0.183, 0.068, 203)


def veranda(f):
    # Open lattice, ventilated canopy, cast brackets and slender mullions.
    for j in range(-7, 8):
        t = f.child(-0.182, j * 2.748)
        if j:
            for sign in (-1, 1):
                block(t, 0.042, sign * 0.473, 1.102, 0.054, 0.072, 3.967, 222)
                block(t, 0.042, sign * 0.473, 6.36, 0.052, 0.072, 2.513, 222)
        block(t, 0.034, 0, 5.061, 2.261, 0.239, 0.168, 199)
        for h in (1.017, 4.072, 6.132, 8.821):
            block(t, 0.027, 1.321, h, 0.657, 0.344, 0.086, 199)
    for j in range(-6, 7):
        y = j * 3.312
        for d in (-1, 1):
            f.rail((-2.697, y, 14.809), (-2.692, y + 0.902 * d, 15.948), 0.091, 203)
            f.rail((-2.717, y, 15.499), (-2.717, y + 0.941 * d, 15.951), 0.041, 227)
    for j in range(-12, 13):
        y = j * 1.646
        f.block(-3.026, y, 15.977, 0.202, 1.636, 0.239, 222)
        f.block(-3.125, y, 15.884, 0.172, 1.567, 0.129, 203)
        f.block(-2.941, y, 9.541, 0.441, 0.261, 0.347, 199)
        f.block(-2.949, y, 9.719, 0.524, 0.307, 0.129, 203)
        f.rail((-2.552, y, 8.871), (-2.914, y, 9.658), 0.113, 199)
    for j in range(-20, 21):
        for z in (5.594, 9.896):
            f.block(-3.189, j * 1.027, z, 0.123, 0.483, 0.104, WHITE)
    for z in (5.401, 9.746):
        f.block(-3.146, 0, z, 0.183, 43.168, 0.076, 203)
    # Tie the front colonnade back to the Long Room wall.
    for y in (-16.511, -11.009, -5.504, 0, 5.504, 11.009, 16.511):
        f.block(-1.267, y, 5.184, 2.625, 0.217, 0.173, 203)
        f.block(-1.287, y, 9.231, 2.657, 0.184, 0.214, 203)
        for z in (5.216, 9.263):
            f.rail((-2.389, y, z - 0.659), (-1.783, y, z), 0.098, 203)


def masonry(g, s):
    # Red brick wing, deep arch spandrels and side returns. The open
    # balcony sits on a continuous stone shelf over the Long Room.
    for j in range(-8, 9):
        a, b = pi * (j + 8) / 17, pi * (j + 9) / 17

        def spring(angle, r, x):
            return x, r * cos(angle), 7.032 + r * sin(angle)

        g.face(
            spring(a, 2.652, -0.601),
            spring(a, 3.041, -0.601),
            spring(b, 3.041, -0.601),
            spring(b, 2.652, -0.601),
            196 if j % 3 else 199,
        )
        g.face(
            spring(a, 3.041, -0.601),
            spring(a, 3.041, -0.069),
            spring(b, 3.041, -0.069),
            spring(b, 3.041, -0.601),
            199,
        )
        g.face(
            spring(a, 2.652, -0.598),
            spring(a, 2.652, -0.224),
            spring(b, 2.652, -0.224),
            spring(b, 2.652, -0.598),
            196,
        )
    for side in (-1, 1):
        for y in (3.092, 5.849):
            block(g, -0.097, side * y, 0.073, 0.633, 0.454, 12.829, 196)
            for z in (0.492, 1.004, 4.921, 5.377, 7.032, 9.291, 12.17, 12.751):
                block(g, -0.468, side * y, z, 0.776, 0.192, 0.133, 199)
            block(g, -0.548, side * y, 9.926, 0.182, 0.093, 2.272, 199)
        for z in (1.381, 4.647, 6.115, 9.161):
            block(g, -0.299, side * 4.451, z, 1.788, 0.094, 0.127, 199)
        for z in (2.216, 3.453, 6.587):
            block(g, -0.316, side * 4.461, z, 1.26, 0.074, 0.067, 222)
        g.rail((-0.386, 2.512 * side, 4.187), (-1.007, 2.512 * side, 5.347), 0.179, 199)
        g.block(-0.622, side * 3.066, 5.819, 1.158, 0.097, 0.082, 203)
        for j in (-1, 0, 1):
            g.block(-0.555 + 0.344 * j, side * 3.037, 5.844, 0.054, 0.063, 0.799, WHITE)
        g.block(-0.592, side * 3.035, 6.632, 1.009, 0.092, 0.091, 203)
        # Raised brick parapet with panels and Victorian chimney caps.
        for j in range(4):
            y = side * (0.64 + 1.521 * j)
            block(g, -0.109, y, 12.569, 1.442, 0.313, 0.761, RED)
            block(g, -0.419, y, 12.698, 1.246, 0.072, 0.489, 199)
            block(g, -0.466, y, 12.786, 0.991, 0.034, 0.302, 196)
            block(g, -0.115, y, 13.259, 1.495, 0.392, 0.134, 199)
        for j in range(7):
            g.block(
                -0.272, side * (j + 0.489) * 0.888, 9.516, 0.579, 0.186, 0.208, CLAY
            )
    block(g, -0.437, 0, 5.297, 6.462, 0.828, 0.249, 198)
    block(g, -0.422, 0, 5.532, 6.573, 0.906, 0.169, 199)
    block(g, -0.368, 0, 5.661, 6.697, 0.968, 0.116, 222)
    block(g, -0.121, 0, 9.769, 12.917, 0.537, 0.162, 199)
    for j in (-1, 0, 1):
        block(g, -0.288, j * 1.148, 7.046, 0.079, 0.156, 1.648 if j else 2.534, 222)
    for j in (-2, -1, 0, 1, 2):
        block(g, -0.192, j * 1.328, 10.781, 0.069, 0.143, 1.471, 222)
        block(g, -0.192, j * 1.328, 11.707, 1.134, 0.137, 0.094, 222)
    for k in range(-6, 7):
        g.block(-0.693, k * 1.012, 16.018, 0.279, 0.978, 0.176, WHITE)
    edge = g.child(6.309, s * 6.508, -pi * s / 2)
    for j in (-3, -2, -1, 0, 1, 2, 3):
        y = 1.772 * j
        block(edge, 0.012, y, 12.761, 1.594, 0.197, 0.666, 199)
        block(edge, 0.032, y, 13.364, 1.749, 0.246, 0.152, 196)
        for h in (1.264, 6.382):
            block(edge, -0.034, y, h - 0.145, 1.356, 0.239, 0.191, 199)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


# Shared raked seating with independent plans for each of the stands. Distances
# along the edge follow the footprint even at the dogleg on the south side.
def ribs(name):
    split = {
        "Allen": (1, 1),
        "Warner": (2, 2, 2, 2, 2),
        "Grand": (11,),
        "Tavern": (1, 1, 1, 1, 5),
        "Mound": (5, 2, 2, 2),
        "Edrich": (2, 2, 1, 2),
        "Compton": (2, 2, 1, 1, 1, 1, 1),
    }[name]
    controls = STANDS[name]
    result = [controls[0]]
    for i, n in enumerate(split):
        a, b = controls[i : i + 2]
        result.extend(mix(a, b, j / n) for j in range(1, n + 1))
    # Stand linings fit inside the mapped drip line along the plane trees.
    out = []
    for x, y, u, v in result:
        if name == "Mound" and 5 < u < 35:
            v = max(v, -91.18)
        if name == "Allen":
            u = max(u, -97.42)
        out.append((x, y, u, v))
    return out


def shifted(p, z):
    return p[0], p[1], p[2] + z


def ribbon(f, a, b, z, m):
    f.face(a, b, shifted(b, z), shifted(a, z), m)


def tapered(f, a, b, w, h, k, m, ends=(0, 1)):
    # Box beam with constant stock width and varying edge depth.
    x, y = b[0] - a[0], b[1] - a[1]
    q = w * 0.5 / sqrt(x * x + y * y)

    def edge(p, d):
        return [
            f.p(p[0] - i * q * y, p[1] + i * q * x, p[2] - j * d)
            for i, j in ((1, 0), (-1, 0), (-1, 1), (1, 1))
        ]

    p, r = edge(a, h), edge(b, k)
    shell(p, r, m, f.key)
    for idx in ends:
        face = (p, r)[idx]
        tri(*face[:3], m, f.key)
        tri(face[0], face[2], face[3], m, f.key)


def pennant(f, x, y, z, w, h):
    # MCC colours in three strips, lifted at the fly.
    def point(i, j):
        t = i / 9
        return (
            x + 0.031 + 0.193 * t + 0.238 * sin(8 * t),
            y + w * t,
            z + h * (j / 3) - 0.236 * t + 0.071 * sin(7 * t + j * 0.429),
        )

    for i in range(9):
        for j, m in enumerate((184, 186, 184)):
            f.face(
                point(i, j), point(i + 1, j), point(i + 1, j + 1), point(i, j + 1), m
            )


class Bay:
    def __init__(self, name, index, left, right):
        self.name = name
        self.f = BASE.child(0, 0, key=54910 + index)
        self.left, self.right = left, right
        self.length = self.width(0.991)

    def p(self, t, u, z):
        x, y, v, w = mix(self.left, self.right, t)
        return x + u * (v - x), y + u * (w - y), z

    def width(self, u):
        x, y, _ = self.p(0, u, 0)
        a, b, _ = self.p(1, u, 0)
        return sqrt((x - a) ** 2 + (y - b) ** 2)

    def slab(self, start, z, end, h, m, l=0, r=1):
        p = self.p
        self.f.face(p(l, start, z), p(r, start, z), p(r, end, h), p(l, end, h), m)

    def post(self, t, u, z, h, w, m):
        self.f.rail(self.p(t, u, z), self.p(t, u, h), w, m)

    def rail(self, u, z, w, m):
        self.f.rail(self.p(0.004, u, z), self.p(0.996, u, z), w, m)

    def seating(self, rows, start, end, z, rise):
        slab, p, f = self.slab, self.p, self.f
        step = (end - start) / rows
        for j in range(rows):
            u = start + j * step
            h = z + j * rise
            slab(u, h, u + step, h, 229)
            slab(u + step, h, u + step, h + rise, 229)
            n = max(3, round((self.width(u) - 0.977) / 0.546))
            d = 0.468 / self.width(u)
            for k in range(n):
                a = d + (1 - 2 * d) * (k + 0.053) / n
                b = d + (1 - 2 * d) * (k + 0.947) / n
                slab(
                    u + 0.643 * step,
                    h + 0.272,
                    u + 0.831 * step,
                    h + 0.694,
                    WHITE if (j * 13 + k) % 19 else 222,
                    a,
                    b,
                )
            slab(
                u + 0.107 * step, h + 0.249, u + 0.652 * step, h + 0.269, 203, d, 1 - d
            )
            slab(
                u + 0.679 * step,
                h + 0.684,
                u + 0.895 * step,
                h + 0.697,
                WHITE,
                d,
                1 - d,
            )
        f.rail(
            p(0.008, start, z + 0.794),
            p(0.008, end, z + rows * rise + 0.795),
            0.063,
            227,
        )
        for j in range(0, rows, 4):
            self.post(
                0.008,
                start + j * step,
                z + j * rise,
                z + j * rise + 0.853,
                0.051,
                STEEL,
            )

    def baluster(self, u, z, m, n=5):
        self.rail(u, z + 0.994, 0.064, m)
        self.slab(u, z + 0.456, u, z + 0.507, m)
        for j in range(n):
            self.post((j + 0.026) / n, u, z, z + 1.004, 0.049, m)

    def back(self, i, mid, top, high, material):
        f, p, s = self.f, self.p, self.slab
        nursery = self.name in ("Compton", "Edrich")
        arches = self.name == "Mound"
        # A recessed ground elevation behind the timber and steel frame.
        s(0.938, 0.049, 0.938, mid, DARK if arches or nursery else material)
        s(0.938, mid, 0.994, mid, EDGE)
        s(0.975, mid, 0.975, top, GLASS)
        s(0.976, top - 0.004, 0.976, high, 229 if nursery else 212)
        self.post(0.024, 0.982, 0.081, high, 0.279, 203)
        for z in (mid, top):
            s(0.996, z - 0.163, 0.996, z + 0.111, WHITE if nursery else STEEL)
            s(0.996, z - 0.163, 0.955, z - 0.163, EDGE)
        for j in range(max(2, round(self.length / 1.622))):
            self.post(
                (j + 0.1) / max(2, round(self.length / 1.622)),
                0.978,
                mid,
                top,
                0.089,
                STEEL,
            )
        if arches:
            # The surviving brick arcade beneath the suspended hospitality deck.
            a, b = p(0, 0.973, 0), p(1, 0.973, 0)
            x, y, _ = mix(a, b, 0.5)
            g = f.child(x, y, atan2(b[1] - a[1], b[0] - a[0]) + pi / 2)
            n = max(1, round(self.length / 5.88))
            w = self.width(0.973) / n
            for j in range(n):
                y = w * ((j + 0.5) - 0.5 * n)
                r = w * 0.379
                spring = mid - 1.062 - r
                g.block(0.283, y, 0.063, 0.276, w, mid - 0.093, RED)
                g.block(
                    0.09,
                    y,
                    0.118,
                    0.154,
                    2 * r,
                    spring - 0.119,
                    GLASS if (i + j) % 3 else DARK,
                )
                g.block(-0.023, y, 0.153, 0.14, 0.066, spring - 0.149, 227)
                g.block(-0.014, y, spring - 0.821, 0.082, w * 0.782, 0.113, 203)
                for k in range(12):
                    a, b = pi * k / 12, pi * (k + 1) / 12

                    def xy(angle, rad, offset=0, y=y, spring=spring):
                        return (offset, y + rad * cos(angle), spring + rad * sin(angle))

                    tri(
                        g.p(0.009, y, spring),
                        g.p(*xy(a, r, 0.009)),
                        g.p(*xy(b, r, 0.009)),
                        191,
                        g.key,
                    )
                    g.face(
                        xy(a, r, -0.026),
                        xy(a, r + 0.272, -0.026),
                        xy(b, r + 0.272, -0.026),
                        xy(b, r, -0.026),
                        199 if k % 2 else 196,
                    )
                for side in (-1, 1):
                    g.block(
                        0.038,
                        y + side * (r + 0.124),
                        0.09,
                        0.326,
                        0.242,
                        spring - 0.078,
                        199,
                    )
                    g.block(
                        -0.026,
                        y + side * (r + 0.124),
                        spring - 0.134,
                        0.426,
                        0.461,
                        0.19,
                        198,
                    )
            g.block(-0.044, 0, mid - 0.591, 0.479, self.width(0.973), 0.246, 199)
        elif nursery:
            for j in range(4):
                a, b = j * 0.25 + 0.008, (j + 1) * 0.25 - 0.01
                s(0.941, 0.245, 0.941, 4.181, GLASS if (i + j) % 4 else 228, a, b)
                s(0.945, 4.161, 0.945, 4.41, 208, a, b)
            for t in (0.219, 0.786):
                f.rail(p(0.505, 0.993, 0.19), p(t, 0.987, mid), 0.307, WHITE)
            for j in range(4):
                a, b = j / 4, (j + 1) / 4
                h = high if j % 2 else top
                k = top if j % 2 else high
                f.rail(p(a, 0.988, h), p(b, 0.988, k), 0.157, WHITE)
            self.baluster(0.997, mid + 0.071, 213)
            self.rail(0.992, top + 0.218, 0.107, 208)
        else:
            count = max(2, round(self.length / 2.512))
            for k in range(count):
                a, b = (k + 0.066) / count, (k + 0.936) / count
                s(0.94, 0.201, 0.94, 3.673, 191, a, b)
                s(0.942, 3.744, 0.942, 4.614, 229, a, b)
                s(0.942, 5.971, 0.942, mid - 0.311, 191, a, b)
                s(0.945, 2.85, 0.945, 2.932, WHITE, a, b)
            if self.name == "Grand":
                f.rail(p(0.874, 0.987, 0.152), p(0.134, 0.987, mid), 0.214, WHITE)
                f.rail(p(0.047, 0.982, top), p(0.934, 0.982, high), 0.162, WHITE)
        self.slab(0.937, 0.107, 0.981, 0.107, 210)


def lower(bay, rows, end, nursery):
    left, right = bay.left, bay.right
    z = max(level(left[1]), level(right[1])) + 0.223
    s = bay.slab
    s(0.0, 0.058, 0.0, z + 0.547, 203)
    s(0.0, z, 0.042, z, EDGE)
    rise = 0.236 if nursery else 0.259
    bay.seating(rows, 0.042, end, z, rise)
    for t in (0.031, 0.966):
        bay.post(t, 0.013, z - 0.129, z + 0.786, 0.081, 203)
    bay.rail(0.013, z + 0.702, 0.072, WHITE)
    s(-0.008, z - 0.187, -0.008, z + 0.474, 185)
    s(-0.009, z + 0.424, -0.009, z + 0.513, WHITE)
    return z, z + rows * rise


def entry(bay, mid, top, face, n, name):
    s = bay.slab
    s(0.629, 0.061, 0.629, mid, 228)
    s(0.629, mid, face, mid - 0.371, EDGE)
    s(face, mid - 0.398, face, mid + 0.239, 185 if name != "Allen" else 222)
    s(face, mid + 0.225, 0.977, mid + 0.225, 229)
    rear = 0.638 if name == "Allen" else 0.609
    s(rear, mid + 0.219, rear, top, GLASS)
    for j in range(6):
        bay.post((j + 0.037) / 6, rear - 0.002, mid + 0.218, top, 0.079, 227)
    bay.seating(n, face + 0.018, rear - 0.024, mid + 0.247, 0.289)
    s(face + 0.006, mid + 1.137, face + 0.006, mid + 0.232, 191)
    bay.baluster(face - 0.002, mid + 0.238, WHITE)
    s(face, top - 0.442, 0.62, top - 0.734, EDGE)
    s(
        face,
        top - 0.441,
        face,
        top + 0.256,
        223 if name == "Mound" else 222 if name == "Allen" else 228,
    )
    s(face, top + 0.258, 0.982, top + 0.258, EDGE)
    bay.baluster(face - 0.001, top + 0.279, 227)
    if bay.width(face) > 6.519 and name in (
        "Compton",
        "Edrich",
        "Grand",
        "Tavern",
        "Mound",
        "Allen",
    ):
        x, y, z = bay.p(0.5, face - 0.006, top - 0.315)
        a = bay.p(0, face, 0)
        g = bay.f.child(x, y, atan2(y - a[1], x - a[0]) - pi / 2)
        letters(
            g,
            "LORDS",
            -0.041,
            0,
            z,
            1.271,
            0.316,
            228 if name == "Allen" else 222,
            serif=True,
        )


def sides(bay, t, z, end, z1, face, mid, top, back, seat_top):
    f, p = bay.f, bay.p
    for a, b, c, d in (
        (0, 0.067, 0.938, z),
        (0.042, z, end, z1),
        (face, top + 0.316, back, seat_top),
    ):
        # Triangular rake cheek plus the vertical end under its rear landing.
        if a == 0:
            f.face(p(t, 0, b), p(t, c, b), p(t, c, d), p(t, 0, d), EDGE)
        else:
            tri(f.p(*p(t, a, b)), f.p(*p(t, c, d)), f.p(*p(t, c, b)), EDGE, f.key)
            f.face(p(t, c, b), p(t, c, d), p(t, 0.938, d), p(t, 0.938, b), EDGE)
            f.rail(p(t, a, b + 0.912), p(t, c, d + 0.903), 0.059, WHITE)
            for j in range(6):
                h = b + (j + 0.25) * (d - b) / 6
                bay.post(t, a + (j + 0.25) * (c - a) / 6, h, h + 0.931, 0.058, WHITE)
    f.face(p(t, 0.613, mid), p(t, 0.977, mid), p(t, 0.977, top), p(t, 0.613, top), 191)
    f.face(p(t, 0.624, z1), p(t, 0.94, z1), p(t, 0.94, mid), p(t, 0.624, mid), 229)


def nursery_end(name, index, rs):
    first, last = (0, 5) if name == "Edrich" else (2, len(rs) - 1)
    for i, (a, b) in enumerate(itertools.pairwise(rs)):
        bay = Bay(name, index, a, b)
        f, p, s = bay.f, bay.p, bay.slab
        shut = i < first or i >= last
        end = 0.297 if shut else 0.492
        z, z1 = lower(bay, 13 if shut else 21, end, True)
        if shut:
            s(end, 0.081, end, z1, 228)
            for t in (0, 1):
                f.face(
                    p(t, 0.001, 0.074),
                    p(t, end, 0.074),
                    p(t, end, z1),
                    p(t, 0.001, z),
                    EDGE,
                )
            continue
        mid, top, face = 8.483, 13.448, 0.431
        entry(bay, mid, top, face, 3, name)

        def ratio(t, i=i):
            return (i + t - first) / (last - first)

        def wave(t, ratio=ratio):
            return sqrt(max(0, 1 - (ratio(t) * 2 - 1) ** 2))

        n = round(7 + 15 * wave(0.5))
        back = face + 0.065 + 0.425 * n / 22
        bay.seating(n, face + 0.015, back, top + 0.316, 0.447)
        rim = top + 0.316 + n * 0.447
        s(back, rim, 0.975, rim, 229)
        bay.baluster(0.963, rim, STEEL)
        bay.back(i, mid, top, rim + 0.793, EDGE)
        if i == first or i == last - 1:
            sides(bay, 0 if i == first else 1, z, end, z1, face, mid, top, back, rim)

        # The upper end of each white lens curls down on both sides.
        # Two layers under the skin pick out the timber grille and steel ribs.
        def roof(t, u, p=p, wave=wave):
            k = wave(t)
            a = 1.004 - (0.08 + 0.602 * k) * (1 - u)
            h = 22.041 + 6.917 * k - (0.329 + 0.721 * u * u) * k
            return p(t, a, h)

        intervals = 7
        for j in range(intervals):
            a, b = j / intervals, (j + 1) / intervals
            v, w = roof(a, 0), roof(b, 0)
            f.rail(v, w, 0.27, WHITE)
            ribbon(f, v, w, -0.512, WHITE)
            v, w = roof(a, 1), roof(b, 1)
            ribbon(f, v, w, -0.667, 203)
            for r in range(4):
                c, d = r / 4, (r + 1) / 4
                f.face(roof(a, c), roof(b, c), roof(b, d), roof(a, d), WHITE)
                q = shifted(roof(a, c), -0.168)
                h = shifted(roof(b, c), -0.168)
                ribbon(f, q, h, -0.184, 208)
        for j in range(5):
            a = (j + 0.031) / 5
            q, h = roof(a, 0.002), roof(a, 1)
            tapered(
                f,
                shifted(q, -0.081),
                shifted(h, -0.129),
                0.287 if j == 0 else 0.177,
                0.258,
                0.553,
                WHITE if j == 0 else 208,
            )
        f.rail(
            p(0.076, 0.966, rim + 0.016),
            shifted(roof(0.076, 0.922), -0.279),
            0.24,
            WHITE,
        )
        f.rail(
            p(0.076, 0.966, rim + 0.862),
            shifted(roof(0.076, 0.521), -0.162),
            0.206,
            WHITE,
        )
    # The connecting gallery passes behind the two Media Centre cores.
    if name == "Edrich":
        g = BASE.child(114.864, AXIS, key=54913)
        g.block(0, 0, 8.068, 4.781, 44.417, 0.632, WHITE)
        for t in (-1, 1):
            g.block(t * 2.304, 0, 8.688, 0.125, 44.316, 2.713, 191)
            for j in range(-13, 14):
                g.block(t * 2.376, j * 1.659, 8.659, 0.093, 0.107, 2.883, 227)
            g.block(t * 2.48, 0, 9.661, 0.087, 44.418, 0.161, 208)
        g.block(0, 0, 11.384, 4.933, 44.327, 0.249, WHITE)
        for t in (-1, 1):
            g.lathe(0, 12.321 * t, [(0.068, 0.427), (8.263, 0.375)], 227, 10)


def mound_roof(bay, i):
    # Eleven continuous fabric cones. Six stay high on the mast line and five
    # intermediate rings hang from pairs of inclined stays.
    f, p = bay.f, bay.p
    height = 16.379
    high = i % 2 == 0
    apex = p(0.5, 0.723, height + (5.311 if high else 4.269))

    def rim(j):
        k = j % 16
        a = (k % 4) / 4
        t, u = (
            (a, 0.205),
            (1, 0.205 + 0.789 * a),
            (1 - a, 0.994),
            (0, 0.994 - 0.789 * a),
        )[k // 4]
        return p(t, u, height - 0.414 * sin(pi * a))

    def point(j, t):
        x, y, z = mix(rim(j), apex, t)
        return x, y, z - 1.091 * sin(pi * t)

    for j in range(16):
        for k in range(5):
            a, b = k * 0.186, (k + 1) * 0.186
            f.face(point(j, a), point(j + 1, a), point(j + 1, b), point(j, b), WHITE)
        tri(f.p(*point(j, 0.93)), f.p(*point(j + 1, 0.93)), f.p(*apex), 203, f.key)
        if j < 4 or 8 <= j < 12:
            f.rail(rim(j), rim(j + 1), 0.11, 203)
            ribbon(f, rim(j), rim(j + 1), -0.209, WHITE)
        if j % 4 == 0:
            for k in range(4):
                f.rail(point(j, k * 0.25), point(j, (k + 1) * 0.25), 0.056, 227)
    x, y, z = apex
    f.lathe(x, y, [(z - 0.386, 0.493), (z + 0.02, 0.331), (z + 0.148, 0.277)], 203, 12)
    if high:
        f.lathe(
            x,
            y,
            [(0.084, 0.211), (height, 0.207), (z + 0.223, 0.161), (z + 1.539, 0.069)],
            WHITE,
            10,
        )
        for s in (0, 1):
            f.rail((x, y, z + 1.49), p(s, 0.983, height), 0.063, 227)
        for t in (0.042, 0.959):
            f.rail(
                p(t, 0.23, height - 0.24), p(0.5, 0.72, height - 0.162), 0.227, WHITE
            )
    else:
        for t in (0, 1):
            f.rail(p(t, 0.723, z + 0.893), (x, y, z + 0.021), 0.078, 227)
    bay.rail(0.963, height - 0.501, 0.247, WHITE)
    bay.rail(0.21, height - 0.569, 0.111, 203)


def warner_roof(bay, i):
    p, f = bay.p, bay.f

    def roof(t, u):
        a = (i + t) / 10
        wave = sin(pi * a)
        far = 0.988
        x, y = p(t, 0, 0)[:2]
        v, w = p(t, 1, 0)[:2]
        length = sqrt((x - v) ** 2 + (y - w) ** 2)
        near = far - min(23.36 / length, 0.931)
        return p(
            t,
            near + (far - near) * u,
            18.776 + 1.359 * wave + 0.331 * (1 - u) - 0.229 * sin(pi * t),
        )

    for j in range(4):
        a, b = j / 4, (j + 1) / 4
        f.face(roof(a, 0), roof(b, 0), roof(b, 1), roof(a, 1), WHITE)
        f.rail(roof(a, 0), roof(b, 0), 0.153, WHITE)
        ribbon(f, roof(a, 0), roof(b, 0), -0.208, 203)
        for k in range(1, 6):
            u = k / 6
            ribbon(
                f,
                shifted(roof(a, u), -0.014),
                shifted(roof(b, u), -0.014),
                -0.133,
                STEEL,
            )
    # Eleven radiating glulam rafters, with pronounced haunches on split supports.
    for t in (0.014, 0.985) if i == 9 else (0.014,):
        q = roof(t, 0.004)
        v = roof(t, 0.73)
        h = roof(t, 1)
        tapered(f, q, v, 0.454, 0.237, 1.129, 208, (0,))
        tapered(f, v, h, 0.454, 1.129, 0.507, 208, (1,))
        f.rail(p(t, 0.939, 10.217), shifted(v, -1.082), 0.289, 229)
        f.rail(p(t, 0.977, 14.838), shifted(v, -1.043), 0.178, 227)
        f.rail(shifted(v, -1.129), shifted(v, -1.493), 0.415, WHITE)


def flat_roof(bay, i, grand, height):
    f, p = bay.f, bay.p

    def roof(t, u):
        return p(
            t,
            0.226 + u * 0.78,
            height + (0.318 + 0.581 * sin(pi * u) if grand else 0.431 * (1 - u)),
        )

    for j in range(5):
        a, b = j * 0.2, (j + 1) * 0.2
        f.face(roof(0, a), roof(1, a), roof(1, b), roof(0, b), WHITE if grand else 212)
        f.rail(roof(0.011, a), roof(0.011, b if j == 4 else b + 0.002), 0.146, WHITE)
        f.rail(
            shifted(roof(0.47, a), -0.137),
            shifted(roof(0.47, b if j == 4 else b + 0.002), -0.137),
            0.149,
            227,
        )
    ribbon(f, roof(0, 0), roof(1, 0), -0.42, WHITE)
    ribbon(f, roof(0, 1), roof(1, 1), -0.612, 227)
    for t in (0.046, 0.54):
        f.rail(p(t, 0.958, height - 4.743), roof(t, 0.949), 0.236, STEEL)
        f.rail(p(t, 0.958, height - 2.611), roof(t, 0.548), 0.123, STEEL)
    if grand:
        # A long white Warren truss reads against the sky over the slate shadow band.
        a, b = roof(0, 0.034), roof(1, 0.034)
        f.rail(a, mix(a, b, 1.006), 0.223, WHITE)
        f.rail(shifted(a, 1.273), shifted(mix(a, b, 1.003), 1.273), 0.162, WHITE)
        for j in range(4):
            f.rail(
                shifted(mix(a, b, j / 4), 1.268 * (j % 2)),
                shifted(mix(a, b, (j + 1) / 4), 1.268 * (1 - j % 2)),
                0.157,
                WHITE,
            )
        if i % 2 == 0:
            f.rail(shifted(mix(a, b, 0.25), 1.256), (1.28, 87.21, 38.24), 0.078, 227)
        bay.rail(0.801, height + 0.39, 0.198, 227)
    else:
        bay.rail(0.237, height - 0.135, 0.17, WHITE)
        bay.rail(0.612, height + 0.287, 0.18, 227)


def stand(name, index):
    rs = ribs(name)
    if name in ("Compton", "Edrich"):
        nursery_end(name, index, rs)
        return
    # During the 2026 summer the Allen seats had opened. The roof and
    # permanent fit-out belonged to phase two. Tavern kept its old frame.
    mid, top, face, n0, n1, n2 = {
        "Allen": (6.548, 10.951, 0.306, 13, 6, 8),
        "Tavern": (7.976, 12.188, 0.336, 15, 3, 10),
        "Mound": (7.184, 11.106, 0.314, 17, 3, 6),
        "Warner": (9.021, 9.242, 0.281, 17, 0, 13),
        "Grand": (9.249, 13.125, 0.313, 15, 3, 15),
    }[name]
    for i, (left, right) in enumerate(itertools.pairwise(rs)):
        bay = Bay(name, index, left, right)
        f, p, s = bay.f, bay.p, bay.slab
        end = 0.557 if name == "Allen" else 0.596
        z, z1 = lower(bay, n0, end, False)
        if name == "Warner":
            s(0.651, 0.081, 0.651, top, 229)
            s(face, top - 0.506, 0.661, top - 0.849, 176)
            s(face, top - 0.511, face, top + 0.273, 222)
            s(face, top + 0.262, 0.974, top + 0.262, EDGE)
            bay.baluster(face, top + 0.264, WHITE)
        else:
            entry(bay, mid, top, face, n1, name)
        bay.seating(n2, face + 0.017, 0.902, top + 0.319, 0.396)
        rim = top + 0.319 + n2 * 0.396
        s(0.902, rim, 0.973, rim, 229)
        high = rim + (0.994 if name == "Allen" else 2.211)
        bay.back(
            i,
            mid if name != "Warner" else 5.036,
            top,
            high,
            RED if name in ("Mound", "Tavern") else EDGE,
        )
        if i in (0, len(rs) - 2):
            sides(bay, 0 if i == 0 else 1, z, end, z1, face, mid, top, 0.902, rim)
        if name == "Allen":
            bay.baluster(0.959, rim, 227)
            bay.rail(0.962, rim + 0.854, 0.184, WHITE)
            for t in (0.021, 0.494, 0.959):
                bay.post(t, 0.931, top - 0.356, rim + 1.536, 0.286, 227)
                bay.post(t, 0.931, rim + 1.432, rim + 1.611, 0.46, 229)
            s(0.941, 0.307, 0.941, 4.666, 204)
            for k in range(7):
                t = (k + 0.097) / 7
                s(0.945, 0.454, 0.945, 4.534, 185, t, t + 0.126)
        elif name == "Warner":
            warner_roof(bay, i)
        elif name == "Mound":
            mound_roof(bay, i)
        else:
            flat_roof(bay, i, name == "Grand", high)
        if i % 2 == 0:
            # A shaded break in the fascia above the aisle, with a beam and
            # a pair of guards cantilevered from the front of the terrace.
            f.rail(
                p(0.085, face - 0.045, top + 0.243),
                p(0.085, face + 0.162, top + 0.237),
                0.137,
                EDGE,
            )
            f.rail(
                p(0.089, face - 0.042, top + 0.284),
                p(0.089, face - 0.042, top + 1.312),
                0.071,
                STEEL,
            )
            f.rail(
                p(0.089, face - 0.042, top + 1.297),
                p(0.089, face + 0.097, top + 1.91),
                0.066,
                STEEL,
            )
    if name == "Grand":
        f.lathe(
            1.28,
            87.21,
            [
                (0.067, 0.521),
                (14.233, 0.423),
                (31.675, 0.261),
                (39.838, 0.115),
                (42.619, 0.071),
            ],
            WHITE,
            12,
        )
        for sign in (-1, 1):
            f.rail((1.28, 87.21, 38.23), (sign * 33.416, 89.102, 2.522), 0.082, 228)
        pennant(f, 1.28, 87.21, 40.508, 4.034, 1.998)


def scoreboard():
    # The outer edge of Edrich carries a framed display. The former
    # Allen scoreboard was removed before construction started.
    g = BASE.child(87.427, -66.726, -0.638, key=54927)
    g.block(0.562, 0, 15.382, 1.051, 12.717, 6.816, 227)
    block(g, 0.112, 0, 15.662, 12.24, 0.342, 6.266, 185)
    for j in (-1, 1):
        g.block(0.849, 5.112 * j, 0.112, 0.336, 0.303, 15.382, 228)
        for u in range(5):
            g.rail(
                (0.933, 5.067 * j, u * 3.02 + 0.111),
                (0.935, 0, u * 3.02 + 3.113),
                0.119,
                STEEL,
            )
    letters(g, "LORDS", -0.264, 0, 19.986, 5.222, 1.121, 137, serif=True)
    for j, name in enumerate(("RUNS", "WKTS", "OVERS")):
        y = 3.697 * (1 - j)
        letters(g, name, -0.277, y, 18.54, 2.606, 0.442, 137)
        letters(g, "0", -0.273, y, 16.546, 0.887, 1.284, 137)


def clock():
    f = BASE.child(-5.662, -67.694, -pi / 2, key=54920)
    f.block(2.387, 0, 0.088, 4.812, 3.329, 17.133, 203)
    f.block(0.459, 0, 16.036, 3.053, 3.867, 3.767, WHITE)
    for z in (7.799, 12.186, 19.751):
        f.block(0.594, 0, z, 3.434, 4.063, 0.154, STEEL)
    f.disk(-1.113, 0, 17.903, 1.612, 228)
    f.disk(-1.171, 0, 17.903, 1.393, 187)
    for i in range(12):
        a = pi * i / 6
        f.rail(
            (-1.219, 1.124 * sin(a), 17.903 + 1.124 * cos(a)),
            (-1.219, 1.374 * sin(a), 17.903 + 1.374 * cos(a)),
            0.089,
            IRON,
        )
    f.rail((-1.229, 0, 17.902), (-1.229, 0.824, 18.411), 0.126, IRON)
    f.rail((-1.261, 0, 17.894), (-1.261, -0.021, 19.018), 0.101, IRON)
    f.lathe(0.293, 0, [(19.881, 0.069), (22.489, 0.053)], 228, 8)
    f.rail((0.293, -0.788, 21.914), (0.293, 0.868, 21.914), 0.069, IRON)
    f.rail((0.293, -0.364, 21.953), (0.293, -0.231, 22.837), 0.137, IRON)
    f.rail((0.293, -0.258, 22.837), (0.293, 0.343, 22.588), 0.127, IRON)
    f.rail((0.293, 0.343, 22.588), (0.293, 0.733, 21.974), 0.106, IRON)


def lighting(i, x, y):
    f = BASE.child(x, y, atan2(y, x), key=54921 + i)
    f.lathe(
        0,
        0,
        [
            (0.08, 0.783),
            (2.141, 0.739),
            (27.466, 0.447),
            (28.431, 0.448),
            (43.221, 0.312),
            (45.112, 0.286),
        ],
        203,
        12,
    )
    for s in (-1, 1):
        f.rail((0, 0, 42.515), (-0.36, s * 3.573, 45.139), 0.227, STEEL)
    # Four telescopic banks, each carrying 100 lamps. Two lamps are
    # omitted at each outer corner and one at the next post in.
    for j in range(14):
        y = 0.755 * (j - 6.5)
        x = 0.0186 * y * y
        inset = max(0, 2 - min(j, 13 - j))
        f.rail(
            (x + 0.127, y, 43.5 + inset * 0.57),
            (x - 1.049, y, 48.493 - inset * 0.57),
            0.132,
            228,
        )
        for k in range(inset, 8 - inset):
            z = 43.824 + k * 0.617
            u = x - 0.147 * k
            f.block(u, y, z - 0.286, 0.494, 0.704, 0.566, 229)
            f.disk(u - 0.268, y, z, 0.249, 137, 10)
    for z in (43.581, 45.914, 48.342):
        for j in range(-3, 3):
            width = 1.614 if z == 45.914 else 1.129
            a = j * width
            b = (j + 1) * width
            u = 0.269 - (z - 43.581) * 0.226
            f.rail((u + 0.0186 * a * a, a, z), (u + 0.0186 * b * b, b, z), 0.129, 203)


CAMERAS = [
    ("Lord’s Cricket Ground", BASE.p(-128, -191, 119), BASE.p(6, 1, 8), 41),
    ("Lord’s Pavilion", BASE.p(-24, 1.62, 4.49), BASE.p(-85, 2, 11.161), 40),
    ("Long Room balcony", BASE.p(-61, -11.25, 7.713), BASE.p(-84, 3, 10.369), 47),
    ("Media Centre", BASE.p(24, 15, 5.771), BASE.p(95, 2, 15.344), 36),
    ("Nursery End", BASE.p(62, -44, 27.116), BASE.p(98, 6, 18.729), 42),
    ("Pavilion End", BASE.p(-14, 3.42, 3.039), BASE.p(8, 2.221, 3.214), 52),
    ("Grand Stand", BASE.p(25, -48, 12.3), BASE.p(-9, 64, 11.42), 35),
]

# Separate QA list preserves the seven original stops and the release directory.
STUDIES = CAMERAS + [
    ("Grand truss", BASE.p(-20, 17, 8.18), BASE.p(1.28, 77, 20.65), 40),
    ("Mound seams", BASE.p(32, -35, 40.88), BASE.p(33, -80, 16.19), 54),
    ("Mound arches", BASE.p(29, -101.44, 2.609), BASE.p(32, -90, 4.018), 62),
    ("Compton", BASE.p(28, 12, 10.47), BASE.p(96, 47.25, 15.31), 36),
    ("Nursery gallery", BASE.p(154, -24, 7.42), BASE.p(116, -29, 11.7), 51),
    ("Allen", BASE.p(-35, -9, 5.181), BASE.p(-84, -44, 9.13), 38),
    ("Warner sail", BASE.p(-29, 7, 6.091), BASE.p(-73, 58, 13.272), 45),
    ("White oak", BASE.p(-63, 45, 14.659), BASE.p(-76, 73, 18.55), 57),
    ("Players gate", BASE.p(-68, 3.314, 3.874), BASE.p(-83.741, 2.651, 5.481), 67),
    ("South belvedere", BASE.p(-64, -29.46, 9.864), BASE.p(-85, -25, 10.383), 48),
    ("Warner end benches", BASE.p(-67, 15, 4.712), BASE.p(-84, 25, 4.207), 59),
    ("Wind-vane", BASE.p(-1, -41, 11.691), BASE.p(-5.663, -69, 16.371), 53),
    ("Edrich lens", BASE.p(61, -18, 45), BASE.p(95, -48, 25), 57),
]


def run():
    grass()
    press()
    pavilion()
    for i, name in enumerate(STANDS):
        stand(name, i)
    clock()
    for j, (x, y) in enumerate(((-50, 77), (53, 72), (72, -76), (-68, -78))):
        lighting(j, x, y)
    scoreboard()
