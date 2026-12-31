"""Lord's, in Test season after completion of the Compton and Edrich stands.

The local x axis points up the pitch to the Media Centre. Heights follow
the fall of the outfield from the Grand Stand to the Tavern side.
"""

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
    "Allen": [(-78.4, -35.8, -98.7, -34.5), (-77.2, -46.4, -98, -50.7), (-75.4, -53.3, -93.9, -61.6)],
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
    shell([BASE.p(x, y, 0.056) for x, y in shape], [BASE.p(x, y, level(y)) for x, y in shape], 210, 54900)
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
        x = rng.uniform(-12.2, 12.2) if i % 3 == 0 else rng.gauss(9.832, 1.07) * (-1 if i % 2 else 1)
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
            f.lathe(0, y, [(0, 0.018), (0.245, 0.019), (0.611, 0.019), (0.709, 0.017)], 187, 10)
            for k in range(3):
                f.lathe(0, y, [(0.252 + 0.091 * k, 0.0196), (0.289 + 0.091 * k, 0.0196)], 223, 8)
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
            shell([f.p(*p) for p in rows[j - 1]], [f.p(*p) for p in r], 228 if j == 1 else WHITE, f.key)
    for j in range(72):
        tri(f.p(0.11, 0, -0.015), f.p(*rows[0][j - 1]), f.p(*rows[0][j]), 201, f.key)
        tri(f.p(21.328, 0, 0.127), f.p(*rows[-1][j - 1]), f.p(*rows[-1][j]), WHITE, f.key)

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
            [(-22.12, 3.211), (-20.14, 3.182), (-9.231, 3.113), (-6.953, 3.467), (-4.89, 3.561)],
            203,
            28,
        )
        for i in range(5):
            f.lathe(
                10.707, s * 7.933, [(-20.149 + 2.773 * i, 3.221), (-20.063 + 2.773 * i, 3.218)], STEEL, 24
            )
        for j in range(5):
            for k in range(5):
                f.block(8.058, s * 7.933 + (k - 2) * 0.821, -19.85 + j * 2.731, 1.014, 0.619, 1.511, GLASS)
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
                g.rail((-0.099, y - 0.211 * s, z + 0.151), (-0.099, y + 0.202 * s, z + 0.873), 0.042, 203)


def pavilion():
    f = BASE.child(-85.74, AXIS, pi, z=1.819, key=54906)
    f.block(8.16, 0, -1.731, 16.301, 66.749, 11.896, RED)
    f.block(11.406, 0, 9.792, 9.885, 48.11, 3.144, CLAY)
    f.block(16.197, 0, 4.109, 4.261, 63.988, 7.541, RED)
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
                    [(z, 0.126), (z + 0.273, 0.092), (z + 4.877, 0.082), (z + 5.049, 0.171)],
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
        f.lathe(-2.694, p, [(10.022, 0.119), (10.39, 0.077), (15.991, 0.083), (16.228, 0.166)], 203, 9)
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
                    0, j * 3.031, [(13.211, 0.126), (13.352, 0.094), (15.873, 0.091), (16.193, 0.146)], 203, 8
                )
            t.face(
                (-0.461, -6.563, 16.179),
                (-0.461, 6.563, 16.179),
                (2.416, 3.686, 17.951),
                (2.416, -3.686, 17.951),
                LEAD,
            )
            for j in range(-6, 7):
                t.rail((-0.471, j * 1.073, 16.21), (2.409, j * 0.606, 17.989), 0.067, 203)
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
            tri(h.p(0, 0, 20.994), b.p(-0.263, -3.982, 19.544), b.p(-0.263, 3.982, 19.544), LEAD, b.key)
        h.lathe(0, 0, [(20.911, 0.18), (21.326, 0.139), (21.663, 0.081), (22.016, 0.037)], GILT, 8)
        h.lathe(-7.42, 0, [(0.623, 0.136), (18.021, 0.076), (23.342, 0.042)], 203, 9)
        h.face(
            (-7.41, 0, 21.593),
            (-6.697, 2.37, 21.71),
            (-6.697, 2.37, 23.118),
            (-7.41, 0, 23.228),
            223 if s > 0 else 185,
        )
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
            -2.756, s * 1.969, [(-1.612, 0.161), (-1.274, 0.116), (2.938, 0.089), (3.144, 0.179)], BRONZE, 9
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
            f.block(-6.823 + 0.737 * k, y, z, 0.414, 5.387, 0.286, 203)
            f.block(-6.567 + 0.737 * k, y, z, 0.131, 5.431, 0.489, WHITE)
    f.block(-3.497, 0, -0.121, 7.124, 5.571, 0.187, ASH)
    for sign in (-1, 1):
        railing(f.child(-7.303, sign * 18.134), 30.407, 0.018)


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def stand(name, index):
    f = BASE.child(0, 0, key=54910 + index)
    controls = STANDS[name]
    nursery = name in ("Compton", "Edrich")
    mound = name == "Mound"
    grand = name == "Grand"

    def length(a, b):
        return sqrt((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2)

    ribs = [controls[0]]
    for i in range(1, len(controls)):
        a, b = controls[i - 1 : i + 1]
        n = max(1, round(length(a, b) / 9.36))
        ribs.extend(mix(a, b, j / n) for j in range(1, n + 1))
    for i in range(len(ribs) - 1):
        l, r = ribs[i : i + 2]

        # Each cross section follows the mapped inner and outer edges.
        def pt(t, u, z, l=l, r=r):
            a, b, c, d = mix(l, r, t)
            return a + (c - a) * u, b + (d - b) * u, z

        def width(u, pt=pt):
            return length(pt(0, u, 0), pt(1, u, 0))

        def surface(start, a, end, b, mat, left=0, right=1, pt=pt):
            f.face(pt(left, start, a), pt(right, start, a), pt(right, end, b), pt(left, end, b), mat)

        def seating(rows, start, end, z, rise, pt=pt, width=width, surface=surface):
            step = (end - start) / rows
            for j in range(rows):
                u = start + j * step
                h = z + j * rise
                surface(u, h, u + step, h, 229)
                surface(u + step, h, u + step, h + rise, 229)
                n = max(3, round((width(u) - 0.96) / 0.556))
                d = 0.465 / width(u)
                for k in range(n):
                    a = d + (1 - 2 * d) * (k + 0.064) / n
                    b = d + (1 - 2 * d) * (k + 0.936) / n
                    surface(
                        u + 0.649 * step,
                        h + 0.262,
                        u + 0.837 * step,
                        h + 0.707,
                        WHITE if k % 11 else 203,
                        a,
                        b,
                    )
                surface(u + 0.129 * step, h + 0.244, u + 0.654 * step, h + 0.265, 203, d, 1 - d)
                surface(u + 0.687 * step, h + 0.706, u + 0.904 * step, h + 0.703, WHITE, d, 1 - d)
            f.rail(pt(0.014, start, z + 0.782), pt(0.014, end, z + rows * rise + 0.79), 0.062, STEEL)
            for j in range(0, rows, 4):
                f.rail(
                    pt(0.014, start + j * step, z + j * rise),
                    pt(0.014, start + j * step, z + j * rise + 0.826),
                    0.052,
                    STEEL,
                )

        z0 = max(level(l[1]), level(r[1])) + 0.223
        close = nursery and abs((l[1] + r[1]) / 2 - AXIS) < 20.211
        rows = 13 if close else 21 if nursery else 15
        u = 0.301 if close else 0.493 if nursery else 0.594
        surface(0.0, 0.071, 0.0, z0 + 0.629, 203)
        surface(0.0, z0, 0.043, z0, EDGE)
        seating(rows, 0.042, u, z0, 0.236 if nursery else 0.259)
        for t in (0.036, 0.962):
            f.rail(pt(t, 0.012, z0 - 0.37), pt(t, 0.012, z0 + 0.761), 0.089, 203)
        f.rail(pt(0.013, 0.012, z0 + 0.749), pt(0.987, 0.012, z0 + 0.749), 0.079, WHITE)
        surface(-0.009, z0 - 0.202, -0.009, z0 + 0.548, (183, 185, 223)[i % 3])
        if close:
            for t in (0.001, 0.999):
                f.face(pt(t, 0, 0.086), pt(t, u, 0.086), pt(t, u, z0 + 0.236 * rows), pt(t, 0, z0), EDGE)
            surface(u, z0 + 0.236 * rows, u, 0.099, 228)
            continue
        middle = 8.41 if nursery else 9.249 if grand else 7.783 if mound else 8.496
        face = 0.423 if nursery else 0.313
        top = middle + (4.686 if nursery else 3.876)
        surface(0.639, 0.081, 0.639, middle, 228)
        surface(0.638, middle, face, middle - 0.407, EDGE)
        surface(face, middle - 0.41, face, middle + 0.233, 185)
        surface(face, middle + 0.231, 0.986, middle + 0.231, 229)
        surface(0.609, middle + 0.21, 0.609, top, GLASS)
        for j in range(5):
            a = (j + 0.014) / 5
            f.rail(pt(a, 0.608, middle + 0.219), pt(a, 0.608, top), 0.083, STEEL)
        seating(3, face + 0.011, 0.584, middle + 0.251, 0.336)
        surface(face + 0.003, middle + 1.219, face + 0.003, middle + 0.247, 191)
        surface(face, top - 0.442, 0.619, top - 0.739, EDGE)
        surface(face, top - 0.441, face, top + 0.256, 223 if mound else 228)
        surface(face, top + 0.258, 0.991, top + 0.258, EDGE)
        upper = 19 if nursery else 15 if grand else 6 if mound else 10
        seating(upper, face + 0.016, 0.913, top + 0.311, 0.429 if nursery else 0.396)
        height = top + upper * (0.429 if nursery else 0.396) + 2.492
        surface(0.993, 0.088, 0.993, middle, RED if mound or name == "Tavern" else EDGE)
        surface(0.993, middle, 0.993, top + 0.417, GLASS)
        surface(0.993, top + 0.412, 0.993, height, 203)
        for j in range(4):
            a = (j + 0.07) / 4
            f.rail(pt(a, 0.997, middle), pt(a, 0.997, top + 0.491), 0.089, STEEL)
        for j in range(1, 5):
            surface(0.995, j * middle / 5, 0.995, j * middle / 5 + 0.113, STEEL)
        f.rail(pt(0.017, 0.991, 0.067), pt(0.017, 0.991, height), 0.275, 203)
        for j in range(5):
            t = j / 5 + 0.01
            f.rail(pt(t, 0.874, 0.069), pt(t, 0.874, top), 0.305, 229)
        # Close the ends of each stepped tier, exposing the raked undersides.
        for t in (0, 1):
            if (not t and ((i == 0 and name != "Tavern") or (nursery and abs(l[1] - AXIS) < 21))) or (
                t and (i == len(ribs) - 2 or (nursery and abs(r[1] - AXIS) < 21))
            ):
                f.face(pt(t, 0, 0.075), pt(t, 0.992, 0.075), pt(t, 0.992, z0 - 0.151), pt(t, 0, z0), EDGE)
                for start, a, end, b in (
                    (0.041, z0, u, z0 + rows * 0.238),
                    (face, top + 0.32, 0.925, height - 1.912),
                ):
                    f.face(pt(t, start, a), pt(t, end, b), pt(t, 0.992, b), pt(t, 0.992, a - 0.151), EDGE)
                f.face(pt(t, 0.611, middle), pt(t, 0.991, middle), pt(t, 0.991, top), pt(t, 0.611, top), 191)
        if mound:
            # The Mound Stand's individual white fabric peaks and suspended rims.
            crown = height + 4.578
            centre = pt(0.501, 0.732, crown)

            def edge(j, pt=pt, height=height):
                k = j % 12
                a = (k % 3) / 3
                t, u = ((a, 0.171), (1, 0.171 + 0.881 * a), (1 - a, 1.052), (0, 1.052 - 0.881 * a))[k // 3]
                return pt(t, u, height + 0.227 * cos(a * tau))

            def point(j, u, edge=edge, centre=centre):
                x, y, z = mix(edge(j), centre, u)
                return x, y, z - 1.251 * sin(u * pi)

            for j in range(12):
                tri(f.p(*point(j, 0.868)), f.p(*point(j + 1, 0.868)), f.p(*centre), WHITE, f.key)
                for k in range(4):
                    a, b = k * 0.217, (k + 1) * 0.217
                    f.face(point(j, a), point(j + 1, a), point(j + 1, b), point(j, b), WHITE)
                if j < 3:
                    f.rail(edge(j), edge(j + 1), 0.174, 203)
            f.lathe(
                centre[0],
                centre[1],
                [
                    (crown - 0.229, 0.371),
                    (crown + 0.07, 0.318),
                    (crown + 0.22, 0.129),
                    (crown + 1.592, 0.069),
                ],
                WHITE,
                10,
            )
            f.rail(pt(0.498, 0.987, top), centre, 0.183, STEEL)
            for s in (0.012, 0.988):
                f.rail(centre, pt(s, 0.971, height), 0.047, 228)
            continue

        def roof(t, u, pt=pt, i=i, height=height):
            wave = sin(pi * (i + t) / (len(ribs) - 1))
            if nursery:
                z = height + 0.63 + 2.712 * wave - 0.378 * u - 3.441 * max(0, u - 0.792) ** 2
                v = 1.049 - 0.729 * wave**0.392 * (1 - u)
            elif name == "Warner":
                z = height + 0.652 * (1 - u) + 0.374 * abs(0.5 - t)
                v = 0.169 + 0.884 * u
            else:
                z = height + (1 - u) * 0.293 + 0.791 * sin(pi * u)
                v = 0.204 + 0.838 * u
            return pt(t, v, z)

        for j in range(4):
            for k in range(5):
                a, b, c, d = j * 0.25, (j + 1) * 0.25, k * 0.2, (k + 1) * 0.2
                f.face(roof(a, c), roof(b, c), roof(b, d), roof(a, d), WHITE if nursery or grand else 203)
        for t in (0.012, 0.512):
            for k in range(5):
                a = roof(t, k / 5)
                b = roof(t, (k + 1) / 5)
                f.rail(
                    (*a[:2], a[2] - 0.106),
                    (*b[:2], b[2] - 0.109),
                    0.202,
                    208 if nursery or name == "Warner" else STEEL,
                )
            f.rail(pt(t, 0.973, height - 0.726), roof(t, 0.801), 0.141, STEEL)
        for j in range(4):
            f.rail(roof(j / 4, 0), roof((j + 0.997) / 4, 0), 0.302, WHITE)
        if grand:
            f.rail(roof(0.382, 0.041), (1.28, 87.21, 38.24), 0.063, 228)
    if grand:
        f.lathe(1.28, 87.21, [(0.067, 0.521), (14.233, 0.423), (31.675, 0.261), (39.838, 0.115)], 203, 12)
        for s in (-1, 1):
            f.rail((1.28, 87.21, 38.23), (s * 33.416, 89.102, 2.522), 0.082, 228)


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
        [(0.08, 0.783), (2.141, 0.739), (27.466, 0.447), (28.431, 0.448), (43.221, 0.312), (45.112, 0.286)],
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
        f.rail((x + 0.127, y, 43.5 + inset * 0.57), (x - 1.049, y, 48.493 - inset * 0.57), 0.132, 228)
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


def scoreboard():
    for i, (x, y, t) in enumerate(((68.874, -52.481, -0.667), (-76.4, -37.751, -2.827))):
        f = BASE.child(x, y, t, key=54927 + i)
        f.block(0.843, 0, 12.718, 1.827, 14.117, 9.442, EDGE)
        block(f, -0.049, 0, 12.917, 13.697, 0.286, 8.997, 185)
        for j in range(-3, 4):
            f.block(0.876, 1.909 * j, 0.116, 0.246, 0.206, 12.861, 228)
        letters(f, "LORDS", -0.361, 0, 19.361, 6.511, 1.173, 137, serif=True)
        letters(f, "TEST MATCH", -0.372, 0, 17.625, 7.143, 0.746, 203)
        for j, name in enumerate(("RUNS", "WKTS", "OVERS")):
            y = 3.831 * (1 - j)
            letters(f, name, -0.372, y, 15.989, 2.744, 0.476, 137)
            letters(f, "0", -0.372, y, 13.938, 0.837, 1.299, 137)


CAMERAS = [
    ("Lord’s Cricket Ground", BASE.p(-128, -191, 119), BASE.p(6, 1, 8), 41),
    ("Lord’s Pavilion", BASE.p(-24, 1.62, 4.49), BASE.p(-85, 2, 11.161), 40),
    ("Long Room balcony", BASE.p(-61, -11.25, 7.713), BASE.p(-84, 3, 10.369), 47),
    ("Media Centre", BASE.p(24, 15, 5.771), BASE.p(95, 2, 15.344), 36),
    ("Nursery End", BASE.p(62, -44, 27.116), BASE.p(98, 6, 18.729), 42),
    ("Pavilion End", BASE.p(-14, 3.42, 3.039), BASE.p(8, 2.221, 3.214), 52),
    ("Grand Stand", BASE.p(25, -48, 12.3), BASE.p(-9, 64, 11.42), 35),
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
