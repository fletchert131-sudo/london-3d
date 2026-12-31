"""Lords View, St John's Wood Road at Oak Tree Road.

The district footprints and service alignments are from OpenStreetMap
contributors, ODbL. Local x on each street facade increases to the west.
The two separate roof treatments reflect the refurbishment of One.
"""

from itertools import pairwise
from math import cos, pi, sin
from random import Random

import district
import mesh
import riverside
from dulwich import cover, drains, edge, loop
from fulham import Frame
from lords import BASE
from stockedge import elevation

ONE, TWO = 224810343, 502126475
EXCLUDE = {ONE, TWO}
KEY = 60430
F = Frame(BASE.x, BASE.y, BASE.a, KEY)
STOCK, STONE, BRICK, GLASS, LINE, CHALK, IRON, INK, METAL, FLAT, WOOD = (
    197,
    198,
    200,
    201,
    202,
    203,
    204,
    205,
    206,
    207,
    208,
)
BRASS, LIGHT, IVORY, SLATE, STEEL, BLUE = 186, 214, 222, 227, 228, 229
PAVE, EDGE, PAINT = 105, 106, 107
CAMERAS = [
    F.view("Lords View pair", (76, -58, 38.9), (96, -131, 18.6), 51),
    F.view("View Two forecourt", (61, -108.02, 2.13), (65.12, -130.79, 5.22), 53),
    F.view("The middle balcony", (65.26, -130.46, 33.518), (36.62, -78, 17.49), 55),
    F.view("From the Mound Stand", (29, -92.43, 2.461), (65, -131.28, 6.293), 52),
    F.view("The new penthouses", (141, -110, 42.81), (121.11, -136, 37.87), 46),
    F.view("Cricket from the terrace", (99.48, -131.57, 38.26), (36, -76, 12), 54),
    F.view("West lobby at One", (104.12, -117.76, 1.97), (106.81, -132.73, 2.69), 51),
    F.view("St John's Wood Road", (35.61, -110.98, 2.21), (65, -131.28, 6.293), 49),
    F.view("Behind the apartments", (128.51, -185.46, 31.05), (101, -140, 14.15), 53),
]
STOREYS = 10


def pane(f, x, z, w, h, n, i, colour=IVORY):
    f.wall(x, -0.018, z - 0.032, w + 0.074, h + 0.082, LINE)
    f.wall(x, -0.041, z, w, h, FLAT if i % 5 else GLASS)
    for s in (-1, 1):
        f.wall(x, -0.077, z + h * (0.5 + s * 0.484), w + 0.068, 0.063, colour)
    for j in range(n + 1):
        u = x + w * (j / n - 0.5)
        f.wall(u, -0.069, z, 0.062 if j in (0, n) else 0.054, h, colour)
        if j == n:
            continue
        if i % 9 in (2, 6) and j == 0:
            f.wall(
                u + w / (2 * n),
                -0.087,
                z + h * 0.728,
                w / n - 0.03,
                h * 0.259,
                SLATE if i % 2 else CHALK,
            )
        # One top-hung casement left ajar.
        if i % 11 == 1 and j == n - 1 and h < 2 and w / n > 1.08:
            a, b = u + 0.02, u + w / n - 0.02
            f.plate(
                (a, -0.377, z + 0.606),
                (b, -0.377, z + 0.606),
                (b, -0.086, z + h - 0.043),
                (a, -0.086, z + h - 0.043),
                BLUE,
            )
            f.b((a + b) / 2, -0.373, z + 0.58, b - a, 0.064, 0.046, colour)


def spandrel(f, w, z, h, i, light, front=True):
    # The repeating triplet is narrow / broad / narrow, divided by brick fins.
    p = IVORY if light else IRON
    for j, (x, t, n) in enumerate(
        [(0.137, 0.218, 2), (0.5, 0.42, 3), (0.863, 0.218, 2)]
    ):
        x *= w
        t *= w
        f.wall(x, -0.011, z + 0.061, t + 0.032, h * 0.328, CHALK if light else STONE)
        pane(f, x, z + h * 0.353, t, h * 0.486, n, i * 7 + j, p)
        f.wall(x, -0.079, z + h * 0.691, t, 0.045, p)
    if front:
        f.b(w / 2, -0.051, z - 0.122, w, 0.158, 0.123, CHALK)
    else:
        f.wall(w / 2, -0.041, z - 0.096, w, 0.089, CHALK)


def balustrade(f, w, z, tone=IVORY, glass=True):
    # Keep a clear eye line over the rail. The inset panel is below elbow height.
    f.b(w / 2, 0, z + 0.974, w, 0.085, 0.062, tone)
    f.wall(w / 2, -0.013, z + 0.154, w, 0.069, SLATE)
    if glass:
        f.wall(w / 2, 0, z + 0.193, w - 0.068, 0.716, 191)
    count = max(2, round(w / (1.09 if glass else 0.157)))
    for j in range(count + 1):
        f.wall(j * w / count, -0.026, z, 0.041 if glass else 0.027, 1.002, tone)


def loggia(f, w, h, z, rise, light, i):
    # Open void, two real returns, slab below and white soffit overhead.
    d = 1.559 if light else 1.295
    f.wall(w / 2, d, 0, w, h, BRICK)
    for x in (0, w):
        f.plate((x, 0, 0), (x, d, 0), (x, d, h), (x, 0, h), BRICK)
    g = f.at(0, d)
    for j in range(STOREYS):
        q = z + j * rise
        pane(
            g,
            w * 0.5,
            q + 0.121,
            w - 0.264,
            rise * 0.811,
            3,
            i + j,
            IVORY if light else STEEL,
        )
        f.flat(w / 2, d * 0.5, q, w, d + 0.122, STONE)
        f.wall(w / 2, -0.066, q - 0.163, w, 0.163, CHALK)
        f.flat(w / 2, d * 0.5, q - 0.163, w, d + 0.122, CHALK)
        balustrade(f.at(0, 0.046), w, q, IVORY if light else IRON)
        if (i + j) % 6 == 2:
            f.b(0.6, 0.662, q, 0.594, 0.513, 0.387, IRON)
            for n in range(14):
                riverside.spray(
                    f.p(0.62, 0.662, q + 0.382), n * 2.4, 0.615, 1.074, 0.112 * n, f.k
                )
    f.flat(w / 2, d * 0.5, h - 0.122, w, d + 0.118, CHALK)
    f.wall(w / 2, -0.061, h - 0.122, w, 0.127, CHALK)
    pane(g, w * 0.5, 0.531, w - 0.474, 2.17, 3, 3)


def entry(g, light, label):
    w = 10.41 if light else 6.762
    tone = CHALK if light else STONE
    g.b(0, -1.916, 0.061, w, 3.846, 0.119, PAVE)
    for s in (-1, 1):
        g.b(s * (w / 2 - 0.631), -1.701, 0.139, 0.412, 3.19, 2.802, tone)
        g.b(1.517 * s, -0.35, 0.169, 0.16, 0.457, 2.793, STEEL)
        g.b(s * (w / 2 - 1.177), -3.748, 0.081, 1.517, 1.227, 0.473, tone)
        g.b(s * (w / 2 - 1.177), -3.748, 0.536, 1.336, 1.088, 0.039, BRICK)
        shrub(g, s * (w / 2 - 1.177), -3.748, 0.574, 1.135, s + 8)
    # Projecting front edge wraps round both returns.
    g.b(0, -1.724, 2.914, w, 3.557, 0.324, tone)
    g.b(0, -1.826, 2.892, w - 0.208, 3.267, 0.041, SLATE)
    g.b(0, -3.524, 2.925, 4.021, 0.091, 0.31, STEEL)
    g.sign(label, 0, -3.581, 2.972, 3.513, 0.214, BRASS)
    for x in (-1.83, 0, 1.83):
        g.flat(x, -2.779, 2.889, 0.287, 0.147, LIGHT)
    depth = 1.58 if light else 2.44
    g.b(0, depth / 2, 0.074, 3.51, depth, 3.144, STEEL)
    g.wall(0, -0.128, 0.181, 3.128, 2.712, LINE)
    for sign in (-1, 1):
        g.wall(0.726 * sign, -0.159, 0.195, 1.339, 2.598, 191)
        g.b(0.164 * sign, -0.261, 0.918, 0.037, 0.128, 0.637, BRASS)
        g.b(0.046 * sign, -0.227, 0.173, 0.065, 0.134, 2.671, WOOD)
        g.b(1.969 * sign, -0.621, 0.142, 0.105, 0.105, 0.93, BRASS)


def view_two(row):
    a, b, c, d = row[1][0]
    f, w = elevation(d, a, KEY)
    ends = loop(f, [b, c])
    dep = (ends[0][1] + ends[1][1]) * 0.5
    lobby, rise = 3.681, 3.119
    z = lobby + rise * STOREYS
    # 2026 facade plate measured as fractions from right and left brick spines.
    for i, (a, b) in enumerate([(0.016, 0.127), (0.444, 0.556), (0.873, 0.984)]):
        loggia(f.at(a * w, 0), w * (b - a), z, lobby, rise, True, 2 * i)
    for a, b in [(0, 0.016), (0.127, 0.444), (0.556, 0.873), (0.984, 1)]:
        f.wall(w * (a + b) / 2, 0, 0, w * (b - a), z, BRICK)
    for i, (a, b) in enumerate([(0.181, 0.436), (0.564, 0.819)]):
        g = f.at(a * w, 0)
        for j in range(STOREYS):
            z0 = lobby + j * rise
            spandrel(g, w * (b - a), z0, rise, j + 2 * i, True)
            # The thin pale concrete band crosses the blind corner piers.
            f.wall(
                (0.279 if i == 0 else 0.721) * w,
                -0.024,
                z0 - 0.119,
                0.318 * w,
                0.112,
                IVORY,
            )
        for u in (2.05, 5.976):
            pane(g, u, 0.61, 2.325, 2.016, 2, 13 + i)
    entry(f.at(w / 2, 0), True, "LORDS VIEW TWO")
    a, b, c, d = row[1][0]
    for edge_index, (u, v) in enumerate([(a, b), (b, c), (c, d)]):
        q, t = elevation(u, v, KEY + 1)
        q.wall(t / 2, 0, 0, t, z, BRICK)
        for i in range(10):
            k = lobby + i * rise
            q.wall(t / 2, -0.032, k - 0.12, t, 0.108, IVORY)
            if edge_index == 1:
                for x in (0, t / 3, 2 * t / 3):
                    spandrel(q.at(x, 0), t / 3, k, rise, i + int(x), True, False)
            else:
                pane(q, t * 0.513, k + 0.988, 2.812, 1.285, 3, i)
        for x in (t * 0.21, t * 0.739):
            pane(q, x, 0.681, 2.14, 1.806, 2, 9)
    # The roof balustrade and the curved head over the central service enclosure.
    f.flat(w / 2, dep / 2, z, w, dep, SLATE)
    for y in (0, dep):
        f.b(w / 2, y, z, w, 0.242, 0.423, BRICK)
        f.b(w / 2, y, z + 1.241, w, 0.156, 0.133, IRON)
        for j in range(21):
            f.b(w * j / 20, y, z + 0.419, 0.103, 0.131, 0.824, CHALK)
    for x in (0.129, w - 0.129):
        f.b(x, dep / 2, z, 0.258, dep, 1.338, BRICK)
    g = f.at(w / 2, 3.139)
    g.b(0, 3, z, 3.85, 6.15, 1.748, SLATE)
    for j in range(12):

        def arc(i, y):
            return 2.03 * cos(i * pi / 12), y, z + 1.748 + 0.76 * sin(i * pi / 12)

        g.plate(arc(j, -0.18), arc(j + 1, -0.18), arc(j + 1, 6.23), arc(j, 6.23), IRON)
        for y in (-0.18, 6.23):
            mesh.tri(
                g.p(*arc(j, y)), g.p(*arc(j + 1, y)), g.p(0, y, z + 1.748), SLATE, g.k
            )
    for s in (-1, 1):
        g.b(s * 7.813, 3.178, z, 4.817, 3.227, 0.642, BLUE)
        for j in range(7):
            g.flat(s * 7.813, 1.95 + j * 0.431, z + 0.647, 4.377, 0.142, STEEL)


def penthouse(f, w, z, i):
    # Projecting limestone fins at each pair of glazing panels. Duplexes
    # step back above the lower bedrooms, opening the full upper terraces.
    cut = 1.29 + 0.276 * (i % 2)
    for j in range(2):
        v = cut + j * 1.364
        b = z + j * 3.213
        d = 12.488 - v - j * 0.707
        f.b(w / 2, v + d / 2, b, w - 0.027, d, 3.222, STONE)
        for g in (f.at(0, v), f.at(w, v + d, pi)):
            pane(g, w / 2, b + 0.138, w - 1.248, 2.928, 7, i * 4 + j, STEEL)
            for x in (0.343, w - 0.343):
                g.b(x, -0.136, b, 0.624, 0.302, 3.214, STONE)
                g.b(x, -0.299, b, 0.033, 0.055, 3.214, IRON)
            for k in (2, 5):
                g.b(0.641 + k * (w - 1.248) / 7, -0.124, b, 0.178, 0.225, 3.194, STEEL)
            g.b(w / 2, -0.211, b + 3.008, w - 0.027, 0.436, 0.201, STONE)
        if i in (0, 3):
            for x in (0, w):
                g = f.at(x, v + d * 0.5, -pi / 2 if x == 0 else pi / 2)
                pane(g, 0, b + 0.182, d - 1.447, 2.512, 5, i, IRON)
        f.b(w / 2, (v + 0.075) / 2, b - 0.13, w - 0.014, v - 0.024, 0.142, STONE)
        balustrade(f.at(0, 0.195), w, b + 0.012, STEEL, False)
        for x in (0.115, w - 0.115):
            f.b(x, v / 2, b, 0.172, v, 2.992, STONE)
        if j:
            f.b(3.353, 1.547, b + 0.012, 2.853, 0.796, 0.426, BLUE)
            f.b(3.353, 1.912, b + 0.416, 2.853, 0.146, 0.462, SLATE)
            f.b(3.344, 0.626, b + 0.012, 1.782, 0.463, 0.312, WOOD)
            for x in (8.81, 10.427):
                f.b(x, 1.66, b + 0.012, 0.673, 0.697, 0.414, CHALK)
                f.b(x, 1.984, b + 0.417, 0.673, 0.149, 0.379, SLATE)
    top = z + 6.426
    f.b(w / 2, 6.377, top - 0.096, w - 0.008, 9.968, 0.176, STONE)
    f.flat(w / 2, 6.377, top + 0.087, w - 0.038, 9.901, SLATE)
    for y in (1.537, 11.15):
        balustrade(f.at(0, y), w, top + 0.089, IRON, False)
    for x in (0.227, w - 0.227):
        f.b(x, 6.34, top + 0.081, 0.267, 9.834, 1.106, STONE)
    # Stair lantern over the roof garden.
    g = f.at(w * 0.473, 7.005)
    g.b(0, 0, top + 0.086, 3.59, 4.28, 1.842, IRON)
    for s in (-1, 1):
        pane(
            g.at(0, s * 2.14, pi if s == 1 else 0),
            0,
            top + 0.186,
            3.307,
            1.538,
            3,
            i,
            STEEL,
        )
    g.b(0, 0, top + 1.926, 3.771, 4.446, 0.157, STONE)
    for k in (-1, 0, 1):
        g.flat(k * 1.114, 0, top + 2.098, 0.987, 4.106, GLASS)
    for x in (2.071, w - 2.417):
        f.b(x, 2.695, top + 0.087, 2.874, 0.687, 0.506, IRON)
        for j in range(4):
            shrub(f, x - 0.973 + j * 0.664, 2.694, top + 0.583, 0.804, j + 52)
    f.b(w - 0.956, 6.725, top + 0.088, 1.337, 5.363, 0.545, STONE)
    for j in range(5):
        shrub(f, w - 1.095, 4.694 + j, top + 0.62, 1.064, j + 41 + i * 3)


def view_one(row):
    pts = row[1][0]
    f, w = elevation(pts[12], pts[0], KEY + 2)
    lobby, rise = 3.629, 2.911
    z = lobby + 10 * rise
    # Use the kinked curtain lines rather than drawing through the two
    # entrance recesses. Each broad bay is a separate wall alignment.
    for i, (a, b) in enumerate(pairwise(pts + [pts[0]])):
        g, t = elevation(a, b, KEY + 2)
        if i in (14, 19):
            loggia(g, t, z, lobby, rise, False, i)
            continue
        if i in (12, 21):
            side = 3.513
            loggia(g if i == 12 else g.at(t - side, 0), side, z, lobby, rise, False, i)
            if i == 12:
                g = g.at(side, 0)
            t -= side
        g.wall(t / 2, 0, 0.014, t, z - 0.014, BRICK)
        if t < 4.5:
            continue
        for j in range(STOREYS):
            b = lobby + j * rise
            g.wall(t / 2, -0.025, b - 0.134, t, 0.133, CHALK)
            if i in (0, 11):
                pane(g, t / 2, b + 1.186, 3.633, 1.113, 3, j, IRON)
                g.wall(t / 2, -0.011, b + 0.157, 3.619, 0.932, STONE)
            else:
                spandrel(g.at(0.583, 0), t - 1.175, b, rise, j + i, False, i > 11)
        for j in range(3):
            pane(g, t * (j + 0.5) / 3, 0.647, t * 0.227, 2.022, 3, i + j, STEEL)
        g.b(t / 2, -0.069, z - 0.353, t, 0.156, 0.289, STONE)
    for j in (14, 19):
        g, t = elevation(pts[j], pts[j + 1], KEY + 3)
        entry(g.at(t / 2, -1.127), False, "LORDS VIEW ONE")
    mesh.cap([[(*p, z) for p in pts]], SLATE, f.k)
    for j in range(4):
        penthouse(f.at(w * j / 4, 0, index=2 + j), w / 4, z, j)


def shrub(f, x, y, z, h, seed):
    rng = Random(seed * 2391 + round(x * 116))
    for i in range(21):
        a = i * 2.39996
        r = 0.311 * rng.random()
        p = f.p(x + r * cos(a), y + r * sin(a), z)
        for j in range(3):
            riverside.spray(
                p,
                j * 2.436 + a,
                h * rng.uniform(0.61, 1.149),
                rng.uniform(0.812, 1.44),
                rng.uniform(0, pi),
                f.k,
            )


def drives():
    # Oak Tree Road's asphalt and paving are already in the core. Add the
    # adjacent access drives, keeping the public paths and the tree line.
    import shapely as sh

    f = F.at(0, 0, index=9)
    lanes = []
    for path, w in [
        ([(49.32, -113.536), (48.6, -147.01), (82.19, -146.43)], 1.571),
        ([(90.79, -118.03), (150.08, -118.49)], 1.954),
        ([(90.3, -147.858), (149.28, -147.265), (150.421, -112.516)], 1.782),
        ([(57.86, -158.414), (81.967, -158.245)], 1.729),
        ([(90.135, -159.28), (147.91, -159.833)], 1.779),
    ]:
        lanes.append(
            sh.LineString(path).buffer(w, join_style="mitre", cap_style="flat")
        )
    for x, y, w, d in [
        (64.67, -121.095, 30.26, 9.306),
        (105.919, -123.713, 8.825, 9.063),
        (132.061, -123.612, 8.573, 8.88),
    ]:
        lanes.append(sh.box(x - w / 2, y - d / 2, x + w / 2, y + d / 2))

    def flat(g, z, m):
        for p in mesh.pieces(g):
            mesh.cap(
                [
                    [f.p(x, y, z) for x, y in list(r.coords)[:-1]]
                    for r in [p.exterior, *p.interiors]
                ],
                m,
                f.k,
            )

    street = sh.union_all(lanes)
    flat(street, 0.118, 104)
    flat(street.buffer(0.165, join_style="mitre").difference(street), 0.127, EDGE)
    for x, y, w in [
        (65.312, -131.21, 10.02),
        (106.73, -131.89, 6.051),
        (131.827, -131.53, 6.063),
    ]:
        f.flat(x, y + 3.164, 0.138, w, 6.35, PAVE)
        for side in (-1, 1):
            xx = x + side * (w * 0.5 + 0.608)
            f.b(xx, y + 3.014, 0.058, 0.871, 4.443, 0.303, STONE)
            for j in range(5):
                shrub(
                    f,
                    xx,
                    y + 1.239 + j * 0.919,
                    0.341,
                    0.724 + j % 2 * 0.223,
                    j + int(xx),
                )
            f.b(
                x + side * (w * 0.5 - 0.367),
                y + 5.71,
                0.122,
                0.141,
                0.141,
                0.932,
                STEEL,
            )
            f.b(
                x + side * (w * 0.5 - 0.367),
                y + 5.71,
                1.052,
                0.149,
                0.149,
                0.067,
                LIGHT,
            )
    for x, top in [
        (59.09, -125.711),
        (71.271, -125.711),
        (93.998, -126.207),
        (115.81, -126.325),
        (136.749, -126.279),
    ]:
        f.flat(x + 3.512, top + 2.495, 0.111, 7.101, 5.029, 104)
        for i in range(4):
            f.flat(x + i * 2.348, top + 2.488, 0.136, 0.065, 4.673, PAINT)
    for a, b in [
        ((53.261, -115.135), (76.848, -115.096)),
        ((94.531, -114.552), (139.7, -114.014)),
    ]:
        g, w = edge(f, a, b)
        g.b(w / 2, 0, 0.052, w, 0.374, 0.395, BRICK)
        g.b(w / 2, 0, 0.427, w + 0.191, 0.425, 0.088, STONE)
        for j in range(1, int(w), 2):
            shrub(g, j, -0.576, 0.075, 0.745, j)
    for x, y, h, r in [
        (38, -119.7, 8.36, 3.328),
        (30, -125.41, 7.553, 2.786),
        (42, -137.7, 6.91, 2.503),
        (24, -116, 9.256, 3.447),
        (56, -115.69, 4.574, 1.711),
        (78.7, -115.48, 4.738, 1.811),
        (96.971, -115.41, 4.887, 1.712),
        (123.55, -115.02, 4.446, 1.624),
        (138.404, -115.15, 4.876, 1.796),
    ]:
        riverside.crown(*f.p(x, y, 0.029), h, r, f.k, h < 6)
    # Only add the coarse drive throat on the far side of each footpath.
    # Preserve the existing dropped pavement, the crossing at x 98 and poles.
    g, w = edge(f, (10.2, -103.74), (153.63, -101.047))
    for i in range(6):
        drains(g, 6.199 + 22.39 * i, -2.958)
        if i != 3:
            cover(g, 11.47 + 21.91 * i, 0.863)
    for i in range(24):
        x = 2.17 + i * 5.91
        if 68.7 < x < 91.8:
            continue
        g.flat(x, 0, 0.162, 1.919, 0.089, PAINT)


def run():
    db = district.data()
    rows = {r[0]: r for r in db["buildings"] if r[0] in EXCLUDE}
    view_one(rows[ONE])
    view_two(rows[TWO])
    drives()
