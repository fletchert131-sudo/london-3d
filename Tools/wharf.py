"""The Queen's Walk from the Oxo Tower to Blackfriars Bridge.

Northern elevations look over the Thames. Draw from the same four west.json
parcels as the retained city, using local datums for the stepped upper parts.
"""

import json
from itertools import pairwise
from math import atan2, cos, dist, pi, sin, tau

import mesh
from fulham import Frame
from shapely import get_parts
from shapely.geometry import LineString, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from stockedge import casting

OXO, SEA, DOG, COURT = 25298098, 28967337, 77739560, 121558828
REPLACE = {OXO, SEA, DOG, COURT}
O, S, D, C = [k % 65521 for k in (OXO, SEA, DOG, COURT)]
(
    BRICK,
    STOCK,
    STONE,
    CLAY,
    DARKBRICK,
    WARM,
    VOID,
    CREAM,
    STEEL,
    GLASS,
    SILVER,
    PANE,
    BRASS,
    STUCCO,
    FIR,
) = range(196, 211)
PALE, DARK, LIGHT, OAK, IRON, COPPER, LAMP, WHITE, WINE, RED, BLUE = (
    212,
    228,
    227,
    186,
    181,
    160,
    193,
    222,
    223,
    219,
    215,
)
OX = Frame(-1691.36, -168.86, 0.109752095, O)
LANTERN = Frame(-1652.935, -175.578, 0.128422, O)
SHIP = Frame(-1567.28, -147.31, -0.031165863, S)
RIVER = Frame(-1457.21, -152.67, -0.027678985, C)
PUB = Frame(-1417.99, -159.26, -0.015253054, D)
CAMERAS = [
    OX.view("Oxo Tower Wharf", (41.5, 91, 21), (39, -9, 27), 40),
    OX.view("The Oxo lantern", (62, 18, 46.2), (39, -10.8, 42.6), 42),
    OX.view("The river terrace", (16.2, 14.2, 32), (42, -6.3, 30.1), 39),
    OX.view("Gallery at Oxo", (4.21, 1.75, 1.82), (20, -2.88, 2.73), 56),
    SHIP.view("Sea Containers House", (67, 131, 19), (24, -17, 22), 35),
    SHIP.view("Sea Containers roof", (-10, 35, 59.7), (28, -10, 46), 44),
    SHIP.view("The Queen’s Walk", (-22.54, -3.03, 2.097), (-5.98, -7.21, 2.89), 62),
    RIVER.view("River Court", (-17, 69, 20), (10, -10, 20), 46),
    PUB.view("Doggett’s Coat and Badge", (35, 8, 10), (7, -6.8, 9.27), 47),
    PUB.view("The south bank", (99, 135, 62), (-103, -11, 22), 41),
]


def plots():
    data = json.loads((mesh.root / "Model/west.json").read_bytes())
    return {
        uid: orient(mesh.poly(r)) for uid, r, _, _ in data["plots"] if uid in REPLACE
    }


def world(f, poly):
    return f.outline(poly.exterior.coords[:-1])


def frame(a, b, k):
    return Frame(
        (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, atan2(b[1] - a[1], b[0] - a[0]), k
    ), dist(a, b)


def outlines(p):
    for shape in get_parts(p):
        if shape.area > 0.0001:
            q = orient(shape)
            yield [q.exterior, *q.interiors]


def edges(p, k):
    for group in outlines(p):
        for loop in group:
            for a, b in pairwise(loop.coords):
                if dist(a, b) > 0.001:
                    yield frame(a, b, k)


def lid(p, z, m, k):
    for group in outlines(p):
        mesh.cap([[(*q, z) for q in ring.coords[:-1]] for ring in group], m, k)


def walls(p, z, top, m, k):
    for f, w in edges(p, k):
        f.wall(0, 0, z, w, top - z, m)


def sill(f, w, z, h, d, m):
    f.wall(0, -d, z, w, h, m)
    f.flat(0, -d / 2, z, w, d, STEEL)
    f.flat(0, -d / 2, z + h, w, d, m)


def post(f, x, y, z, w, d, h, m):
    f.wall(x, y - d, z, w, h, m)
    for u in (x - w / 2, x + w / 2):
        f.plate((u, y, z), (u, y - d, z), (u, y - d, z + h), (u, y, z + h), m)


def rail(f, w, z, h=1.04, spacing=0.37, m=DARK):
    f.wall(0, 0, z + h - 0.059, w, 0.059, m)
    f.wall(0, 0, z + 0.078, w, 0.047, m)
    n = max(2, round(w / spacing))
    for j in range(n + 1):
        f.wall((w - 0.034) * (j / n - 0.5), -0.007, z, 0.034, h, m)


def slats(f, w, h, z, m, n):
    for j in range(n):
        f.wall(0, -0.083, z + (j + 0.5) * h / n, w, 0.61 * h / n, m)


def plant(f, w, d, z, h):
    f.b(0, 0, z, w, d, h, STEEL)
    for i in range(4):
        width, offset = (w, d) if i % 2 == 0 else (d, w)
        g = f.at(0, 0, i * pi / 2).at(0, -offset / 2)
        slats(g, width - 0.14, h - 0.16, z + 0.08, DARK, 11)
        for x in (-0.27, 0.27):
            g.wall(x * width, -0.105, z, 0.112, h, LIGHT)
    f.b(0, 0, z + h, w + 0.21, d + 0.21, 0.134, LIGHT)
    for x in (-0.24, 0.24):
        casting(f).lathe(
            w * x, 0, [(z + h + 0.12, 0.83), (z + h + 0.48, 0.81)], STEEL, 12
        )
        casting(f).lathe(
            w * x, 0, [(z + h + 0.484, 0.62), (z + h + 0.498, 0.62)], DARK, 12
        )


def doors(f, w, z, h, colour):
    f.wall(0, -0.074, z, w, h, DARK)
    for sign in (-1, 1):
        x = sign * w * 0.244
        f.wall(x, -0.103, z + 0.169, w * 0.462, h - 0.277, PANE)
        f.b(sign * 0.119, -0.163, z + 0.71, 0.043, 0.094, 0.84, colour)
        f.b(sign * w * 0.486, -0.124, z, 0.071, 0.155, h, colour)
    f.wall(0, -0.152, z, 0.064, h, colour)
    f.wall(0, -0.167, z + h - 0.086, w, 0.116, colour)


def cafe(f, z=0):
    casting(f).lathe(
        0,
        0,
        [
            (z + 0.04, 0.32),
            (z + 0.072, 0.29),
            (z + 0.11, 0.056),
            (z + 0.724, 0.059),
            (z + 0.752, 0.391),
            (z + 0.796, 0.391),
        ],
        OAK,
        9,
    )
    for x in (-0.685, 0.685):
        f.b(x, 0, z + 0.415, 0.424, 0.446, 0.052, OAK)
        for y in (-0.18, 0.18):
            f.bar((x - 0.17, y, z + 0.033), (x - 0.131, y, z + 0.431), 0.039, STEEL)
            f.bar((x + 0.17, y, z + 0.033), (x + 0.131, y, z + 0.431), 0.039, STEEL)
        f.b(x * 1.24, 0, z + 0.453, 0.046, 0.434, 0.372, OAK)


def tube(f, x, z, r, w, y, m, n=44):
    for j in range(n):

        def point(t, a):
            return x + a * cos(t), y, z + a * sin(t)

        a, b = tau * j / n, tau * (j + 1) / n
        f.plate(point(a, r), point(b, r), point(b, r - w), point(a, r - w), m)


def diag(f, x, z, width, sign, y, m):
    t = width * 0.70711
    f.plate(
        (-x + sign * t, y, z - sign * x - t),
        (x + sign * t, y, z + sign * x - t),
        (x - sign * t, y, z + sign * x + t),
        (-x - sign * t, y, z - sign * x + t),
        m,
    )


def lantern():
    # Measured tower shaft 6.37 m wide. The O/X/O openings are worked into
    # all four sides, with a recessed glazed reveal behind each red edge.
    f = LANTERN
    f.b(0, 0, 26.78, 6.37, 6.37, 22.73, STONE)
    for z, w, h, m in [
        (31.77, 7.03, 0.36, CREAM),
        (32.13, 6.84, 0.64, STUCCO),
        (32.77, 6.67, 0.29, CREAM),
        (48.98, 6.92, 0.32, STUCCO),
        (49.3, 7.43, 0.38, CREAM),
        (49.68, 6.61, 0.39, PALE),
    ]:
        f.b(0, 0, z, w, w, h, m)
    for i in range(4):
        g = f.at(0, 0, pi * i / 2).at(0, -3.185)
        for sign in (-1, 1):
            g.b(sign * 2.906, -0.098, 33.05, 0.423, 0.283, 15.93, WHITE)
            g.b(sign * 2.58, -0.087, 33.09, 0.124, 0.171, 15.84, PALE)
            g.b(sign * 2.894, -0.242, 48.51, 0.53, 0.405, 0.79, CREAM)
        for j, z in enumerate((36.121, 41.087, 46.046)):
            if j == 1:
                # Square reveal with a glazed diagonal crossing.
                g.wall(0, -0.036, z - 2.073, 4.146, 4.146, STUCCO)
                g.wall(0, -0.058, z - 1.931, 3.862, 3.862, PALE)
                for sign in (-1, 1):
                    diag(g, 1.599, z, 0.592, sign, -0.071, DARK)
                    diag(g, 1.572, z, 0.444, sign, -0.083, GLASS)
                    diag(g, 1.57, z, 0.305, sign, -0.096, RED)
                for x in (-1.89, 1.89):
                    g.b(x, -0.118, z - 1.89, 0.145, 0.177, 3.78, CREAM)
                for y in (-1.89, 1.89):
                    g.b(0, -0.119, z + y, 3.85, 0.18, 0.136, CREAM)
            else:
                tube(g, 0, z, 2.127, 0.183, -0.061, STUCCO)
                tube(g, 0, z, 1.961, 1.839, -0.079, DARK)
                tube(g, 0, z, 1.769, 0.848, -0.106, RED)
                tube(g, 0, z, 0.956, 0.906, -0.122, STONE)
                tube(g, 0, z, 1.957, 0.097, -0.124, WHITE)
                tube(g, 0, z, 0.979, 0.104, -0.138, STUCCO)
                for k in range(12):
                    t = tau * k / 12

                    def spoke(r, da, t=t, z=z):
                        return r * cos(t + da), -0.136, z + r * sin(t + da)

                    g.plate(
                        spoke(1.023, -0.017),
                        spoke(1.85, -0.01),
                        spoke(1.85, 0.01),
                        spoke(1.023, 0.017),
                        IRON,
                    )
                # Project the stone reveal. A dark side return gives depth from the bridge.
                for k in range(40):
                    u, v = tau * k / 40, tau * (k + 1) / 40
                    x, y = 1.911 * cos(u), 1.911 * sin(u)
                    a, b = 1.911 * cos(v), 1.911 * sin(v)
                    g.plate(
                        (x, -0.095, z + y),
                        (a, -0.095, z + b),
                        (a, -0.221, z + b),
                        (x, -0.221, z + y),
                        PALE,
                    )
                tube(g, 0, z, 2.047, 0.14, -0.222, WHITE, 40)
        for z in (33.37, 38.51, 43.55, 48.49):
            sill(g, 5.27, z, 0.147, 0.219, CREAM)
        for t in range(7):
            g.b((t - 3) * 0.713, -0.253, 48.801, 0.264, 0.298, 0.291, PALE)
    # Hipped stone cap, canted ribs and the finial above the mapped 52 m roof.
    for i in range(4):
        g = f.at(0, 0, i * pi / 2)
        mesh.tri(
            g.p(-3.34, -3.34, 50.07),
            g.p(3.34, -3.34, 50.07),
            g.p(0, 0, 52.07),
            STUCCO,
            O,
        )
        g.bar((-3.35, -3.35, 50.07), (0, 0, 52.09), 0.134, PALE)
        g.bar((0, -3.34, 50.07), (0, 0, 52.09), 0.09, CREAM)
    casting(f).lathe(
        0,
        0,
        [
            (51.73, 0.531),
            (52.25, 0.514),
            (52.52, 0.297),
            (53.08, 0.314),
            (53.17, 0.441),
            (53.27, 0.421),
            (53.55, 0.138),
            (55.94, 0.053),
        ],
        IRON,
        16,
    )
    casting(f).lathe(
        0,
        0,
        [
            (53.49 + 0.31 * sin(t * pi / 8), 0.27 * cos(t * pi / 8))
            for t in range(-3, 4)
        ],
        BRASS,
        12,
    )


def store(f, w, label="", m=STEEL):
    f.wall(0, -0.038, 0.134, w, 3.66, m)
    f.wall(0, -0.084, 0.422, w - 0.25, 2.77, PANE)
    for j in range(1, 5):
        f.wall(w * (j / 5 - 0.5), -0.111, 0.377, 0.067, 2.923, m)
    f.wall(0, -0.141, 2.65, w, 0.089, m)
    doors(f.at(0.216 * w, -0.111), 1.47, 0.123, 2.534, BRASS)
    sill(f.at(0, -0.135), w, 3.185, 0.596, 0.257, m)
    if label:
        f.sign(label, 0, -0.407, 3.317, w * 0.87, 0.297, WHITE, 0.11)
    f.b(0, -0.201, 0.13, w, 0.332, 0.139, PALE)
    f.flat(0, -0.331, 3.162, w * 0.654, 0.069, LAMP)


def warehouse(f, w, n, signage):
    # Arcaded base under the riverside studios. The upper brickwork sits
    # behind both the white running bands and open steel access galleries.
    pitch = w / n
    f.wall(0, 2.77, 0.015, w, 4.001, BRICK)
    f.flat(0, 1.385, 4.015, w, 2.77, PALE)
    f.wall(0, 0.38, 4.01, w, 22.991, BRICK)
    for j in range(n):
        g = f.at((j + 0.5 - n * 0.5) * pitch, 0)
        store(g.at(0, 2.769), pitch - 0.33, signage.get(j, ""), DARK if j % 3 else FIR)
        if j:
            g.b(-pitch * 0.5, 0.643, 0.022, 0.465, 0.703, 3.979, BRICK)
            g.b(-pitch * 0.5, 0.643, 0.023, 0.576, 0.813, 0.361, PALE)
            g.b(-pitch * 0.5, 0.643, 3.59, 0.62, 0.837, 0.439, STONE)
        g.flat(0, 1.08, 3.991, 0.527, 0.232, 128)
        for k in range(7):
            z = 4.025 + 3.274 * k
            home = k >= 2
            width = pitch - (0.774 if home else 0.441)
            g.wall(0, 0.347, z + 0.414, width, 2.38, DARK)
            g.wall(
                0,
                0.321,
                z + 0.488,
                width - 0.123,
                2.194,
                WARM if (j + 3 * k) % 8 == 4 else PANE,
            )
            panels = 4 if home else 6
            for r in range(1, panels):
                g.wall(width * (r / panels - 0.5), 0.297, z + 0.453, 0.062, 2.266, DARK)
            g.wall(0, 0.278, z + 2.097, width, 0.062, DARK)
            g.b(0, 0.233, z + 0.342, width + 0.157, 0.326, 0.104, CREAM)
            g.wall(0, 0.278, z + 2.782, width + 0.144, 0.151, CLAY)
            if home and (j % 3 == 1 or j == n - 1):
                depth = 0.879
                g.b(0, 0.365 - depth / 2, z + 0.069, width + 0.199, depth, 0.113, STEEL)
                rail(g.at(0, 0.382 - depth), width + 0.176, z + 0.179, spacing=0.266)
                for sign in (-1, 1):
                    rail(
                        g.at((width + 0.14) * 0.5 * sign, 0.36 - depth * 0.5, pi * 0.5),
                        depth,
                        z + 0.18,
                        spacing=0.293,
                    )
        if j:
            post(g, -pitch * 0.5, 0.373, 4.04, 0.432, 0.267, 22.94, CLAY)
            g.wall(-pitch * 0.5, 0.092, 4.17, 0.226, 22.39, BRICK)
    for k in range(8):
        z = 4.04 + 3.274 * k
        sill(f.at(0, 0.381), w, z - 0.127, 0.221, 0.391, CREAM)
        if 0 < k < 7:
            f.wall(0, 0.089, z + 0.129, w, 0.063, CLAY)
    for k in (0, 1):
        z = 4.054 + 3.274 * k
        f.b(0, -0.131, z + 0.044, w, 0.968, 0.136, DARK)
        rail(f.at(0, -0.582), w, z + 0.173, spacing=0.232)
        for i in range(2 * n):
            x = w * ((i + 0.5) / (2 * n) - 0.5)
            f.bar((x, 0.319, z + 0.008), (x, -0.533, z + 0.125), 0.069, IRON)
    sill(f.at(0, 0.35), w, 26.686, 0.371, 0.58, CREAM)


def restaurant(f, w):
    # Swept roof: elliptical leading edge, soffit, glazed head and open deck.
    f.wall(0, 7.11, 27.03, w, 5.32, STEEL)
    f.wall(0, 7.028, 27.17, w, 4.93, PANE)
    n = round(w / 1.719)
    for j in range(n):
        g = f.at(w * ((j + 0.5) / n - 0.5), 7)
        g.b(0, 0, 27.12, 0.084, 0.17, 5.081, LIGHT)
        if j % 3 == 0:
            g.bar((0, 0, 31.001), (0, -3.669, 32.292), 0.121, SILVER)
            g.flat(0, -1.08, 31.688, 0.238, 0.174, LAMP)
        if j % 4 == 2:
            cafe(g.at(0, -2.03), 27.137)
    f.b(0, 3.553, 26.991, w, 7.11, 0.147, PALE)
    rail(f.at(0, 0.064), w, 27.11, 1.132, 0.329, STEEL)
    for j in range(2 * n):
        x = w * ((j + 0.5) / (n * 2) - 0.5)
        f.flat(x, 3.649, 27.143, 0.022, 6.781, OAK)
    profile = [
        (1.61, 32.311),
        (2.13, 32.513),
        (5.92, 32.903),
        (11.17, 33.24),
        (17.51, 32.91),
        (19.34, 32.495),
        (17.42, 32.34),
        (9.11, 32.16),
        (2.18, 32.195),
        (1.61, 32.311),
    ]
    for k, ((a, b), (c, d)) in enumerate(pairwise(profile)):
        end = w / 2
        f.plate(
            (-end, a, b),
            (end, a, b),
            (end, c, d),
            (-end, c, d),
            LIGHT if k < 5 else STEEL,
        )
    for s in (-1, 1):
        x = s * w / 2
        for (a, b), (c, d) in pairwise(profile):
            mesh.tri(f.p(x, 9.22, 32.533), f.p(x, a, b), f.p(x, c, d), LIGHT, O)
    f.wall(0, 1.588, 32.211, w, 0.089, BLUE)
    for i in range(n):
        x = w * ((i + 0.5) / n - 0.5)
        f.bar((x, 2.31, 32.543), (x, 10.93, 33.263), 0.069, STEEL)


def oxo(p):
    # Ways 310173230–2 and 333226160 separate the deep works, overhang and tower.
    fronts = [(-1691.36, -168.86), (-1638, -162.98), (-1616.01, -162.74)]
    ground = Polygon(
        [
            (-1691.01, -171.7),
            (-1638.04, -165.59),
            (-1616.13, -165.59),
            (-1616.22, -170.66),
            (-1613.15, -170.7),
            (-1613.11, -184.08),
            (-1636.78, -183.75),
            (-1692.62, -190.08),
            (-1693.18, -183.9),
            (-1694.13, -183.95),
            (-1694.65, -177.3),
            (-1690.47, -176.87),
        ]
    )
    for f, w in edges(ground, O):
        if cos(f.a) < -0.91 and f.y > -174 and w > 10:
            continue
        f.wall(0, 0, 0.008, w, 26.992, BRICK)
        if w < 3.08:
            continue
        # Three masonry cores interrupt the open metal galleries on Barge House Street.
        rear = cos(f.a) > 0.91
        n = max(1, round(w / 3.578))
        a = w / n
        for j in range(n):
            g = f.at((j + 0.5 - n * 0.5) * a, 0)
            core = rear and (j == n // 2 or j == 0 and n > 10 or j == n - 1 and n < 10)
            if core:
                g.b(0, -0.478, 0, a - 0.098, 0.956, 28.77, CLAY)
                for k in range(8):
                    g.wall(0, -0.989, 1.24 + k * 3.267, 1.06, 1.919, PANE)
                    g.wall(0, -1.027, 1.29 + k * 3.267, 0.077, 1.81, STEEL)
                g.b(0, -0.417, 28.77, a + 0.132, 1.43, 0.212, STONE)
            else:
                for k in range(8):
                    z = 0.77 if k == 0 else 4.53 + 3.274 * (k - 1)
                    g.wall(0, -0.047, z, a - 0.68, 2.194, STEEL)
                    g.wall(0, -0.091, z + 0.1, a - 0.842, 2.013, PANE)
                    g.wall(0, -0.12, z + 0.102, 0.093, 2.017, STEEL)
                if rear and j % 3 == 2:
                    store(g, a - 0.16, "", STEEL)
        if rear:
            for k in range(7):
                z = 4.061 + k * 3.274
                f.b(0, -0.507, z, w, 1.034, 0.14, STEEL)
                rail(f.at(0, -0.991), w, z + 0.138, 1.049, 0.398)
            for j in range(n):
                post(f, (j / n - 0.5) * w, -0.921, 4.082, 0.115, 0.161, 20.661, DARK)
    # Connect the end returns of the arcaded strip.
    for a, b in ((fronts[0], (-1691.01, -171.70)), (fronts[2], (-1616.13, -165.59))):
        f, w = frame(a, b, O)
        f.wall(0, 0, 4.017, w, 22.989, BRICK)
    lid(p, 27, STEEL, O)
    for i, (a, b) in enumerate(pairwise(fronts)):
        f, w = frame(b, a, O)
        labels = {11: "GALLERY OXO"} if i == 0 else {1: "BRAND ACADEMY"}
        warehouse(f, w, 12 if i == 0 else 5, labels)
        restaurant(f, w)
    # End walls and rear skin of the suspended glass restaurant.
    for q in [
        (-1691.01, -171.7, -1692.62, -190.08),
        (-1692.62, -190.08, -1636.78, -183.75),
        (-1636.78, -183.75, -1613.11, -184.08),
        (-1613.11, -184.08, -1616.13, -165.59),
    ]:
        f, w = frame(q[:2], q[2:], O)
        f.wall(0, 0.012, 27, w, 5.322, PANE)
        n = round(w / 1.888)
        for j in range(n):
            f.b(w * ((j + 0.5) / n - 0.5), -0.043, 27, 0.103, 0.112, 5.336, STEEL)
    lantern()


def facing(f):
    return f.a - SHIP.a


def sea_band(f, w, z, floors, step, river, frame_colour):
    h = floors * step
    f.wall(0, 0, z, w, h, STONE)
    if w < 1.44:
        return
    n = max(1, round(w / (1.963 if river else 2.618)))
    a = w / n
    for i in range(n):
        x = (i + 0.5 - 0.5 * n) * a
        g = f.at(x, 0)
        g.wall(0, -0.027, z, a - 0.196, h, GLASS)
        for j in range(floors):
            y = z + j * step
            g.wall(
                0,
                -0.064,
                y + 0.334,
                a - 0.281,
                step - 0.836,
                WARM if (i * 3 + j * 5) % 19 < 2 else PANE,
            )
            if river:
                g.wall(0, -0.071, y + step - 0.981, a - 0.271, 0.069, STEEL)
                # Blue LEDs sit in the narrow grey inserts. Break at every sill.
                g.wall(a * 0.5 - 0.083, -0.126, y + 0.291, 0.062, step - 0.739, BLUE)
        if i:
            g.wall(-0.5 * a, -0.098, z, 0.191, h, STEEL)
            g.wall(-0.5 * a, -0.113, z, 0.051, h, LIGHT)
    for k in range(floors):
        y = z + k * step
        sill(f, w, y + step - 0.449, 0.643, 0.228, frame_colour)
        f.wall(0, -0.243, y + step - 0.314, w, 0.061, STEEL)
    if river:
        for j in range(0, n, 4):
            post(f, (j / n - 0.5) * w + 0.19, -0.261, z, 0.259, 0.183, h, CREAM)


def seabase(f, w):
    f.wall(0, 0, 0.003, w, 4.653, STEEL)
    if w < 1.5:
        return
    n = max(1, round(w / 3.51))
    a = w / n
    quay = cos(facing(f)) < -0.941 and f.y > -160
    for i in range(n):
        x = (i + 0.5 - 0.5 * n) * a
        g = f.at(x, 0)
        g.wall(
            0, -0.047, 0.193, a - 0.186, 4.211, WARM if quay and i % 3 == 1 else PANE
        )
        g.wall(0, -0.085, 0.227, 0.064, 4.093, BRASS)
        g.wall(0, -0.097, 3.267, a - 0.152, 0.081, DARK)
        g.wall(0, -0.103, 0.742, a - 0.19, 0.052, BRASS)
        if w > 10 and i % 9 == 2:
            doors(g.at(0, -0.097), 1.833, 0.167, 3.104, COPPER)
        if i:
            post(g, -a * 0.5, 0, 0.074, 0.218, 0.272, 4.323, STEEL)
        if quay:
            g.flat(0, -0.489, 4.076, 1.136, 0.097, LAMP)
    sill(f, w, 4.12, 0.528, 0.619 if quay else 0.277, DARK)
    f.wall(0, -0.648 if quay else -0.298, 4.269, w, 0.105, COPPER)
    if quay and w > 35:
        label = "SEA CONTAINERS" if w > 60 else "RESTAURANT"
        f.sign(label, 0, -0.676, 4.151, 6.64, 0.371, WHITE)
    elif w > 12:
        for i in range(n):
            if i % 3 == 0:
                slats(
                    f.at((i + 0.5 - n * 0.5) * a, -0.099),
                    a - 0.39,
                    2.98,
                    0.32,
                    STEEL,
                    13,
                )


def sea(p):
    # Above Upper Ground the hotel wing spans the vehicular route. The
    # underside stays continuous over both the lane and its clear shoulders.
    # Leave an actual reveal to the adjoining two party walls and extra
    # space where the Queen's Walk narrows beside the aluminium inserts.
    p = p.buffer(-0.694, join_style=2)
    void = world(SHIP, box(16.5, -69.82, 43.1, -45.59))
    street = p.difference(void)
    for f, w in edges(street, S):
        seabase(f, w)
    lid(p.intersection(void), 7.97, DARK, S)
    for f, w in edges(street, S):
        if f.y < -190:
            continue
        f.wall(0, 0, 4.64, w, 3.34, STEEL)
        if w > 1.84:
            f.wall(0, -0.061, 4.83, w - 0.372, 2.837, PANE)
            n = max(1, round(w / 1.756))
            for j in range(n):
                post(f, w * ((j + 0.5) / n - 0.5), 0, 4.644, 0.173, 0.163, 3.291, DARK)
    # Wrap the reveal around the open soffit without any supports in the lane.
    for f, w in edges(street, S):
        if f.y < -190:
            f.wall(0, 0, 4.64, w, 3.34, LIGHT)
            if w > 1.38:
                f.wall(0, -0.072, 4.793, w - 0.27, 2.87, STEEL)
                slats(f.at(0, -0.058), w - 0.38, 2.65, 4.931, DARK, 12)
    for x in (23.8, 37.76):
        for j in range(6):
            SHIP.flat(x, -47.67 - 3.97 * j, 7.927, 0.184, 1.817, LAMP)
    # Continuous precast grid to level twelve and a central two-storey setback.
    step = 3.307
    top = 7.97 + 10 * step
    for f, w in edges(p, S):
        river = cos(facing(f)) < -0.89 and f.y > -160
        sea_band(f, w, 7.97, 10, step, river, PALE)
    upper = world(SHIP, box(1.19, -30.22, 70.81, -1.69))
    spine = world(SHIP, box(20.86, -73.91, 40.31, -25.43))
    upper = upper.union(spine)
    lid(p.difference(upper), top, STEEL, S)
    for f, w in edges(upper, S):
        sea_band(f, w, top, 2, step, cos(facing(f)) < -0.89 and f.y > -160, LIGHT)
    top += step * 2
    lid(upper, top, PALE, S)
    for f, w in edges(upper, S):
        sill(f, w, top, 0.391, 0.21, STEEL)
        rail(f.at(0, 0.076), w - 0.051, top + 0.386, 0.927, 0.565, LIGHT)
    # Ribbed funnel in warm copper and perforated metal, with soft horizontal
    # strips behind the letters on the fourteenth-floor terrace.
    body = box(23.11, -23.88, 57.71, -15.82).buffer(4.14, quad_segs=10)
    outer = world(SHIP, body)
    walls(outer, top, top + 5.97, DARK, S)
    lid(outer, top + 5.97, STEEL, S)
    for f, w in edges(outer, S):
        for j in range(10):
            z = top + 0.279 + j * 0.554
            f.wall(0, -0.075, z, w, 0.306, COPPER)
            f.wall(0, -0.096, z + 0.322, w, 0.074, LAMP)
        for j in range(max(1, round(w / 0.942))):
            count = max(1, round(w / 0.942))
            f.wall(w * ((j + 0.5) / count - 0.5), -0.111, top, 0.052, 5.89, IRON)
    # Letters face the river. The backing and supports are visible from the roof.
    g = SHIP.at(39.54, -2.19, pi)
    for i in range(16):
        u = 2.475 * (i - 7.5)
        g.b(u, 0.55, top, 0.072, 0.072, 3.44, DARK)
        g.bar((u, 1.86, top + 0.062), (u, 0.57, top + 2.24), 0.071, DARK)
    for v in (0.368, 0.498):
        for z in (0.601, 3.31):
            g.b(0, v, top + z, 39.347, 0.069, 0.071, DARK)
    g.sign("SEA CONTAINERS", 0, 0.326, top + 0.61, 39.08, 2.92, DARK, 0.188)
    g.sign("SEA CONTAINERS", 0, 0.28, top + 0.61, 39.08, 2.92, BLUE, 0.149)
    g.sign("SEA CONTAINERS", 0, 0.242, top + 0.648, 38.996, 2.841, WHITE, 0.083)
    plant(SHIP.at(30.31, -53.4), 13.61, 23.17, top, 2.517)
    for x in (24, 31, 38, 45, 52):
        cafe(SHIP.at(x, -8), top)
    # Lower glass pavilion, rooftop lounge and open-air wind screen.
    lounge = world(SHIP, box(-26.21, -26.71, -1.41, -11.56))
    z = top - 2 * step
    for f, w in edges(lounge, S):
        f.wall(0, 0, z, w, 4.011, PANE)
        for j in range(12):
            post(f, (j / 12 - 0.5) * w, 0, z, 0.104, 0.13, 4.01, BRASS)
    SHIP.b(-13.81, -19.135, z + 4.011, 25.31, 15.77, 0.318, STEEL)
    rail(SHIP.at(-14, -6.81, pi), 26.42, z, 1.53, 0.729, STEEL)
    for i in range(7):
        cafe(SHIP.at(-24.21 + 3.424 * i, -8.923), z)
    plant(SHIP.at(-8.18, -35.54), 16.56, 8.74, z, 1.83)


def court_facade(f, w, z, count, step):
    h = count * step
    f.wall(0, 0, z, w, h, PALE)
    if w < 2.6:
        return
    n = max(1, round(w / 3.761))
    a = w / n
    for j in range(n):
        g = f.at((j + 0.5 - n * 0.5) * a, 0)
        g.wall(0, -0.04, z, a - 0.28, h, DARK)
        balcony = (j % 3 != 1 and w > 6.63) or 3.42 < w < 5.12
        for i in range(count):
            base = z + i * step
            g.wall(0, -0.076, base + 0.24, a - 0.479, step - 0.623, PANE)
            g.wall(a * 0.141, -0.108, base + 0.19, 0.086, step - 0.546, LIGHT)
            g.wall(0, -0.117, base + step - 0.833, a - 0.437, 0.078, DARK)
            if balcony:
                # Deep balcony edge with the vertical precast blade behind it.
                g.b(0, -0.624, base, a - 0.087, 1.231, 0.198, PALE)
                g.wall(0, -1.214, base + 0.197, a - 0.228, 0.747, CREAM)
                g.wall(0, -1.225, base + 0.282, a - 0.254, 0.041, STEEL)
                g.wall(0, -1.207, base + 1.178, a - 0.275, 0.063, DARK)
                for t in (-0.391, 0, 0.391):
                    g.wall(t * a, -1.211, base + 0.917, 0.042, 0.289, DARK)
                for s in (-1, 1):
                    f2 = g.at(s * (a / 2 - 0.113), -0.62, pi * 0.5)
                    f2.wall(0, 0, base + 0.19, 1.174, 0.812, PALE)
            else:
                g.wall(0, -0.15, base + 0.166, a - 0.33, 0.79, STEEL)
                g.wall(0, -0.178, base + 0.867, a - 0.299, 0.095, CREAM)
        if j:
            post(g, -a * 0.5, 0, z, 0.274, 1.225 if balcony else 0.412, h, STONE)
    for j in range(count):
        sill(f, w, z + (j + 1) * step - 0.232, 0.198, 0.288, STUCCO)


def river_court(p):
    # The south-east corner abuts the short spur of Upper Ground. Keep
    # the continuous river podium clear of the road and the adjoining pub.
    p = p.intersection(world(RIVER, box(-23.1, -42.2, 36.049, 2)))
    for f, w in edges(p, C):
        f.wall(0, 0, 0.003, w, 4.827, PALE)
        if w < 2.321:
            continue
        n = max(1, round(w / 4.036))
        a = w / n
        sill(f, w, 4.153, 0.657, 0.242, CREAM)
        for i in range(n):
            g = f.at((i + 0.5 - 0.5 * n) * a, 0)
            g.wall(0, -0.044, 0.224, a - 0.501, 3.844, STEEL)
            if cos(f.a) > 0.89 and i % 3 != 1:
                slats(g, a - 0.694, 3.56, 0.449, DARK, 16)
            else:
                g.wall(0, -0.082, 0.469, a - 0.72, 3.31, PANE)
                g.wall(0, -0.113, 0.471, 0.102, 3.315, DARK)
            if i:
                g.b(-a / 2, -0.148, 0.062, 0.481, 0.31, 4.12, STONE)
        if w > 30 and cos(f.a) > 0.87:
            doors(f.at(-0.193 * w, -0.17), 2.619, 0.064, 3.268, BRASS)
            f.sign("RIVER COURT", -0.193 * w, -0.274, 4.312, 5.51, 0.29, DARK)
    # Offset bays around the inner roof garden. The eastern element rises
    # to twelve storeys over the podium, following the Blackfriars inquiry.
    west = box(-21.52, -19.92, -3.12, -0.12)
    spine = box(-6.79, -18.13, 19.59, -2.59)
    east = box(16.74, -22.44, 34.39, -1.29)
    tail = box(19.87, -38.44, 34.39, -14.12)
    plates = [
        (unary_union([west, spine, east, tail]), 6),
        (unary_union([spine, east, tail]), 2),
        (unary_union([east, tail]), 2),
        (east, 2),
    ]
    z = 4.832
    previous = p
    for base, count in plates:
        shape = world(RIVER, base.simplify(0.002))
        assert shape.difference(previous).area < 0.0001
        lid(previous.difference(shape), z, PALE, C)
        for f, w in edges(shape, C):
            court_facade(f, w, z, count, 3.057)
        z += count * 3.057
        previous = shape
    lid(previous, z, STEEL, C)
    plant(RIVER.at(25.319, -11.564), 7.842, 9.61, z, 1.934)
    plant(RIVER.at(-13.78, -10.84), 7.621, 7.831, 4.832 + 6 * 3.057, 1.616)
    # Low-level courtyard services and parapet beds.
    for i in range(4):
        RIVER.b(-17 + 8.127 * i, -33, 4.832, 5.89, 1.992, 0.519, PALE)
        RIVER.flat(-17 + 8.127 * i, -33, 5.358, 5.59, 1.672, FIR)
        RIVER.b(-17 + 8.127 * i, -32.94, 5.367, 4.89, 1.189, 0.455, 194)


def dog_name(f, y, z, w, h, m):
    f.sign("DOGGETT", -0.084 * w, y, z, 0.811 * w, h, m)
    f.sign("S", 0.439 * w, y, z, 0.105 * w, h, m)
    f.wall(0.352 * w, y, z + 0.827 * h, w * 0.019, 0.202 * h, m)


def doggett(p):
    # Bowed corner under the bridge-side vertical sign, inset from the mapped wall.
    base = orient(p.buffer(-1.036, quad_segs=5).buffer(0.843, quad_segs=5))
    z_roof = 14.44
    for f, w in edges(base, D):
        c = cos(f.a)
        end = abs(c) > 0.75
        f.wall(0, 0, 0.004, w, z_roof, STONE)
        if w < 1.041:
            for h in (4.13, 8.76, 13.37):
                f.wall(0, -0.029, h, w, 0.602, CREAM)
            continue
        n = max(1, round(w / 2.812))
        a = w / n
        for j in range(3):
            z = 0.091 + j * 4.608
            sill(f, w, z + 4.031, 0.649, 0.253, CREAM)
            f.wall(0, -0.063, z + 0.27, w - 0.224, 3.791, STEEL if j else FIR)
            for i in range(n):
                g = f.at((i + 0.5 - 0.5 * n) * a, 0)
                g.wall(
                    0,
                    -0.098,
                    z + 0.52,
                    a - 0.304,
                    3.077,
                    WARM if (j + i) % 3 == 2 else PANE,
                )
                g.wall(0, -0.12, z + 0.41, 0.073, 3.332, BRASS)
                g.wall(0, -0.151, z + 2.844, a - 0.144, 0.078, BRASS)
                if i:
                    post(g, -a * 0.5, 0, z + 0.115, 0.22, 0.22, 3.94, STONE)
            f.wall(0, -0.27, z + 3.488, w, 0.637, FIR if j == 0 else DARK)
            if w > 2.509 and j == 0:
                if c < -0.83 or c > 0.81:
                    dog_name(f, -0.293, z + 3.611, min(w * 0.83, 5.46), 0.34, 217)
                    doors(f.at(0, -0.173), 1.81, 0.118, 2.823, BRASS)
                    # Small blue hoods and gold-edged under-valance.
                    f.plate(
                        (-1.29, -0.143, 3.476),
                        (1.29, -0.143, 3.476),
                        (1.236, -1.012, 2.918),
                        (-1.236, -1.012, 2.918),
                        BLUE,
                    )
                    f.wall(0, -1.013, 2.793, 2.472, 0.163, BLUE)
                    f.wall(0, -1.014, 2.79, 2.477, 0.042, 217)
                elif w > 9:
                    f.sign(
                        "CASK ALES    FINE WINES",
                        0,
                        -0.295,
                        z + 3.597,
                        w * 0.888,
                        0.35,
                        217,
                    )
            if j == 2 and end and c < 0 and w > 3.18:
                dog_name(f, -0.302, z + 3.60, w * 0.854, 0.356, 217)
        if w > 4.61:
            for sign in (-1, 1):
                f.b(
                    sign * (w * 0.5 - 0.173),
                    -0.147,
                    0.092,
                    0.308,
                    0.369,
                    z_roof - 0.127,
                    PALE,
                )
    lid(base, z_roof, STEEL, D)
    # Roof terrace and set-back glazed bar.
    lounge = world(PUB, box(1.05, -18.35, 12.55, -8.97).buffer(0.746, quad_segs=6))
    for f, w in edges(lounge, D):
        f.wall(0, 0, z_roof, w, 3.892, CREAM)
        if w > 2:
            f.wall(0, -0.062, z_roof + 0.251, w - 0.326, 3.203, PANE)
            n = round(w / 1.251)
            for i in range(1, n):
                f.wall((i / n - 0.5) * w, -0.091, z_roof + 0.213, 0.072, 3.31, BRASS)
    lid(lounge, z_roof + 3.892, PALE, D)
    plant(PUB.at(6.19, -14.7), 5.13, 3.842, 18.332, 1.629)
    for f, w in edges(base, D):
        rail(f, w, z_roof, 1.103, 0.26)
    for x in (2.5, 5.52, 8.62):
        for y in (-2, -5.98):
            cafe(PUB.at(x, y), z_roof)
    # Bridge approach: lettering follows a separate projecting blade.
    g = PUB.at(15.71, -9.43, pi / 2)
    g.b(0, -0.237, 0.193, 1.639, 0.557, 15.316, PALE)
    for i, ch in enumerate("DOGGETTS"):
        z = 13.846 - 1.527 * i
        g.sign(ch, 0, -0.546, z, 1.175, 1.27, DARK, 0.193)
        g.sign(ch, 0, -0.562, z + 0.039, 1.039, 1.182, 217, 0.115)
        if i == 6:
            g.wall(0.606, -0.579, z + 1.077, 0.131, 0.242, 217)
    for i in (-1, 1):
        tube(g, i * 2.763, 8.894, 0.643, 0.536, -0.297, 217, n=28)
        tube(g, i * 2.763, 8.894, 0.494, 0.423, -0.32, WINE, n=28)
        tube(g, i * 2.763, 8.894, 0.317, 0.213, -0.336, 217, n=28)


# Shoreline vertices coincide with the land and water polygons in west.json.
QUAY = [
    (-1694.35, -166.09),
    (-1612.49, -159.11),
    (-1609.9, -156.45),
    (-1609.76, -147.25),
    (-1549.79, -144.63),
    (-1443.17, -145.13),
    (-1399.46, -146.314),
]
WALK = [
    (-1692.78, -170.81),
    (-1692.95, -167.97),
    (-1683.23, -166.85),
    (-1677.03, -166.14),
    (-1653.99, -163.78),
    (-1651.61, -163.57),
    (-1649.09, -163.38),
    (-1638, -162.31),
    (-1635.99, -162.1),
    (-1613.99, -160.72),
    (-1608.12, -160.43),
    (-1607.61, -150.60),
    (-1605.19, -149.01),
    (-1557.52, -146.30),
    (-1484.69, -147.90),
    (-1443.17, -148.49),
    (-1399.91, -148.94),
]


def lamp(g):
    casting(g).lathe(
        0,
        0,
        [
            (0.042, 0.208),
            (0.278, 0.184),
            (0.312, 0.126),
            (0.876, 0.115),
            (1.029, 0.071),
            (3.72, 0.059),
            (3.82, 0.186),
            (3.93, 0.215),
        ],
        IRON,
        9,
    )
    casting(g).lathe(0, 0, [(3.92, 0.174), (4.38, 0.259)], 128, 8)
    casting(g).lathe(
        0, 0, [(4.39, 0.298), (4.47, 0.331), (4.6, 0.162), (4.77, 0.041)], IRON, 8
    )
    for a in (0, pi / 2, pi, pi * 1.5):
        t = g.at(0, 0, a)
        t.bar((0.175, 0, 3.91), (0.259, 0, 4.395), 0.026, DARK)


def quay(p):
    land = unary_union(
        [
            mesh.poly(r)
            for r in json.loads((mesh.root / "Model/west.json").read_bytes())["land"]
        ]
    )
    paths = LineString(WALK).buffer(4.17, join_style=2, cap_style=2)
    # Keep the arcade open and retain the east-west kink between the two quays.
    surface = land.intersection(paths).difference(unary_union(list(p.values())))
    lid(surface, 0.084, 105, O)
    for j, (a, b) in enumerate(pairwise(QUAY)):
        key = O if j < 3 else S if j < 5 else C
        f, w = frame(b, a, key)
        # Dark river wall and weathered band above the low-water mark.
        f.wall(0, -0.026, -6.39, w, 6.44, 225)
        f.wall(0, -0.052, -5.99, w, 1.713, 181)
        f.b(0, 0.061, -0.24, w, 0.476, 0.389, PALE)
        f.flat(0, 0.472, 0.091, w, 0.323, 106)
        for z in (0.385, 0.745, 1.193):
            f.b(0, 0.063, z, w, 0.078, 0.064, IRON)
        n = round(w / 2.281)
        for i in range(n):
            x = (i / n - 0.5) * w
            g = f.at(x, 0.064)
            g.b(0, 0, 0.13, 0.076, 0.089, 1.136, DARK)
            g.b(0, 0, 0.143, 0.16, 0.161, 0.182, IRON)
            g.b(0, 0, 1.226, 0.109, 0.111, 0.067, BRASS)
            if i % 5 == 0 and w > 9:
                g.b(0, -0.36, -6.249, 0.298, 0.297, 5.732, IRON)
                for z in (-4.14, -1.43, -0.746):
                    g.b(0, -0.366, z, 0.343, 0.382, 0.146, STEEL)
            if i % 9 == 3 and w > 30:
                g.flat(0, 0.379, 0.098, 0.827, 0.258, DARK)
                for k in range(9):
                    g.flat((k - 4) * 0.088, 0.379, 0.103, 0.052, 0.256, STEEL)
        if w > 15:
            for i in range(1, n * 6):
                f.flat((i / (n * 6) - 0.5) * w, 0.452, 0.097, 0.018, 0.301, STEEL)
    for x, y in [
        (-1683.13, -169.36),
        (-1611.08, -158.12),
        (-1602.71, -151.23),
        (-1484.93, -146.11),
        (-1467.21, -149.54),
        (-1433.16, -150.47),
        (-1411.41, -150.19),
    ]:
        lamp(Frame(x, y, 0, C if x > -1482 else O))
    # Benches face the river. Preserve the through route between benches and rail.
    for x, y in [
        (-1600.619, -151.16),
        (-1582.18, -151.85),
        (-1464.22, -149.84),
        (-1439.78, -150.31),
        (-1427.42, -150.55),
    ]:
        g = Frame(x, y, pi - 0.026, C if x > -1482 else S)
        for t in (-0.737, 0.737):
            g.b(t, 0, 0.084, 0.098, 0.517, 0.389, DARK)
            g.bar((t, 0.21, 0.38), (t, 0.286, 0.916), 0.055, DARK)
        for i in range(6):
            g.b(0, -0.214 + i * 0.087, 0.454, 2.132, 0.078, 0.059, OAK)
        for i in range(3):
            g.b(0, 0.216 + 0.012 * i, 0.613 + 0.114 * i, 2.132, 0.057, 0.091, OAK)


def run():
    p = plots()
    assert p.keys() == REPLACE
    oxo(p[OXO])
    sea(p[SEA])
    river_court(p[COURT])
    doggett(p[DOG])
    quay(p)
