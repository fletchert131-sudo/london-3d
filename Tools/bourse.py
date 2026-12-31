"""10 Paternoster Square before the announced refurbishment.

The upper plates follow parts of OSM relation 11199935.
Local x points east. Locations in metres.
Map data © OpenStreetMap contributors, ODbL. See the elevations register.
"""

from itertools import pairwise
from math import atan2, cos, pi, sin, tau

import mesh
from bank_forms import Frame as Cast
from fulham import Frame
from shapely.geometry import LineString, Polygon

F = Frame(-1012, 566, 0, 60680)
FRONT = F.at(-31.06, -24.88, atan2(-15.83, 49.58), 2)
STONE, LIGHT, RECESS, WARM, ROOM, BRONZE = 161, 162, 163, 164, 165, 166
BLACK, GOLD, IRON, WOOD, CREAM, GLASS, BULB, LEAF = (
    170,
    177,
    178,
    180,
    182,
    191,
    193,
    194,
)
LEAD, PALE, RUST = 221, 182, 163
ZINC, RED, METAL, DARK, BLUE = 221, 223, 227, 228, 229
CAMERAS = [
    F.view("Paternoster Square", (11.8, -69.4, 2.03), (-5, -26, 11), 44),
    F.view("The covered walk", (-31.46, -26.51, 1.87), (16, -38.646, 4), 53),
    F.view("Square shops", (-7, -38, 1.87), (-10, -25.26, 2.88), 48),
    F.view("The Happenstance", (24.43, -41.427, 1.87), (10, -30.33, 3.1), 53),
    F.view("Queens Head Passage", (39.93, -28.7, 1.89), (35, -11.1, 3.81), 50),
    F.view("King Edward Court", (8, 56.42, 2.19), (-1.31, 36.022, 7.31), 51),
    F.view("The Newgate curve", (-32.62, 68.9, 5.64), (-13, 38.297, 13), 53),
    F.view("Behind the cathedral", (103, -127, 99), (-1, 0, 16), 48),
    F.view("The flaming urn", (1.98, -55.9, 7.1), (-22.244, -43.641, 15.925), 48),
]

# Chords separated at actual changes in the skin. The Newgate glass tower
# sits behind the outer Portland stone, with the lower wing to the east.
ROUND = [
    (-4.38, 40.22),
    (-14.12, 44.28),
    (-21.87, 43.68),
    (-25.59, 42.04),
    (-28.43, 40.12),
    (-31.46, 37.41),
    (-33.79, 34.18),
    (-36.77, 25.86),
]
INNER = [
    (-4.83, 39.41),
    (-13.4, 42),
    (-15.3, 42.5),
    (-20.5, 42.3),
    (-23.2, 41.1),
    (-26.2, 39.3),
    (-28.9, 37.2),
    (-32, 33.4),
    (-35.4, 25.6),
]
EAST = [
    (37.56, -24.34),
    (33.67, 17.7),
    (32.19, 21.66),
    (30.21, 23.61),
    (23.46, 28.03),
    (1.83, 36.05),
]
SEAM = [(1.86, 37.41), (-4.83, 39.41)]
WEST = [ROUND[-1], (-34.51, -16.2), (-32.99, -18.19), (-29.09, -19.54)]
TEN = [(-20.9, -22.08), (-10.3, -25.2), (3.24, -29.08)]
DINER = [(4.31, -25.94), (19.91, -30.63), (19.9, -34.08), (38.34, -32.51)]
SOUTH = [
    (-31.06, -24.88),
    (-22.99, -27.70),
    (0.83, -34.99),
    (18.52, -40.71),
    (38.77, -38.79),
]
WALK = [(-1.32, 43), (-1.82, 17), (-22.11, -11.34), (-23.94, -21.18), (-25, -27)]


def edge(a, b, k=0):
    x, y = b[0] - a[0], b[1] - a[1]
    return F.at(*a, atan2(y, x), k), (x * x + y * y) ** 0.5


def cast(f):
    return Cast(f.x, f.y, f.a, key=f.k)


def cap(f, p, z, m):
    for s in mesh.pieces(p):
        mesh.cap([[f.p(*q) for q in row] for row in mesh.plan(s, z)], m, f.k)


def mass(p, z, h, m, roof=ZINC, underside=None):
    p = Polygon(p) if isinstance(p, list) else p
    assert p.is_valid
    if roof:
        cap(F, p, h, roof)
    if underside:
        cap(F, p, z, underside)
    for section in mesh.pieces(p):
        for r in [section.exterior, *section.interiors]:
            for a, b in pairwise(r.coords):
                F.plate((*a, z), (*b, z), (*b, h), (*a, h), m)


def arc(f, x, y, z, r, m, n=32):
    for i in range(n):
        a, b = tau * i / n, tau * (i + 1) / n
        mesh.tri(
            f.p(x, y, z),
            f.p(x + r * cos(a), y, z + r * sin(a)),
            f.p(x + r * cos(b), y, z + r * sin(b)),
            m,
            f.k,
        )


def glass(f, x, y, z, w, h, n, seed, shop=False):
    for j in range(n):
        q = x + w * ((j + 0.5) / n - 0.5)
        m = (
            (ROOM if (seed + 2 * j) % 4 == 1 else GLASS)
            if not shop
            else (GLASS if j % 4 == 2 else WARM)
        )
        f.wall(q, y, z, w / n, h, m)
        f.wall(q, y - 0.018, z, w / n, 0.29 if shop else 0.406, BLUE)
        f.wall(q, y - 0.022, z + h - 0.117, w / n, 0.104, DARK)
    for j in range(n + 1):
        q = x + w * (j / n - 0.5)
        f.b(q, y - 0.04, z, 0.062, 0.108, h, METAL if not shop else DARK)
    f.b(x, y - 0.039, z - 0.046, w + 0.06, 0.142, 0.069, BLUE)


def elevation(a, b, n, low=0, top=24, side=0):
    """Pale deep reveals at the square and pairs of glazing panels on Newgate."""
    f, w = edge(a, b, side)
    first = 8.246
    bay = w / n
    levels = round((top - first) / 3.93)
    dy = (top - first) / levels
    pier = min(0.701, 0.184 * bay)
    for i in range(n + 1):
        x = i * bay
        if low == 0:
            f.b(x, -0.223, 0.086, pier, 0.492, first - 0.06, STONE)
        f.b(x, -0.229, first, pier, 0.507, top - first, LIGHT)
    for i in range(n):
        x = bay * (i + 0.5)
        if low == 0:
            glass(f, x, -0.091, 0.225, bay - pier, 3.93, 4, i)
        if low < first:
            glass(
                f,
                x,
                -0.099,
                4.578,
                bay - pier,
                3.152,
                max(3, round(bay / 0.692)),
                i + 1,
            )
            for j in range(4):
                f.b(x, -0.123, 4.217 + j * 0.074, bay - pier, 0.207, 0.041, BLUE)
        for j in range(levels):
            z = first + j * dy
            glass(f, x, -0.084, z + 0.042, bay - pier, dy - 0.482, 2, i + 2 * j)
            f.b(x, -0.124, z + 0.489, bay - pier, 0.18, 0.063, METAL)
    if low < first:
        f.b(w / 2, -0.206, 7.831, w, 0.526, 0.405, STONE)
    for j in range(levels):
        f.b(w / 2, -0.185, first + (j + 1) * dy - 0.419, w, 0.456, 0.424, CREAM)
    f.b(w / 2, -0.189, top, w + 0.048, 0.586, 0.129, METAL)


def fins(a, b, z, h, n=0):
    f, w = edge(a, b, 1)
    n = n or max(1, round(w / 2.501))
    pitch = w / n
    count = max(1, round((h - z) / 3.854))
    d = (h - z) / count
    for i in range(n):
        x = pitch * (i + 0.5)
        for j in range(count):
            glass(f, x, -0.085, z + j * d + 0.169, pitch - 0.074, d - 0.239, 2, i + j)
        f.b(x - 0.41 * pitch, -0.173, z, 0.277, 0.376, h - z, METAL)
        for j in range(5):
            f.wall(x - 0.41 * pitch - 0.095 + j * 0.047, -0.367, z, 0.02, h - z, BLUE)
    for j in range(count + 1):
        f.b(w / 2, -0.137, z + d * j, w, 0.535, 0.146, METAL)


def shell():
    # Keep a continuous arcade from the Newgate portico to the square.
    base = Polygon([*WEST, *TEN, *DINER, *EAST, *SEAM, *ROUND[:-1]])
    corridor = LineString(WALK).buffer(1.52, join_style=2)
    mass(base.difference(corridor), 0, 4.786, RECESS, None)
    mass(base, 4.786, 8.207, STONE, ZINC, CREAM)
    # Each main plate meets its neighbour at the surveyed line of the overhang.
    top = [
        *WEST,
        (-26.72, -20.31),
        (-24.9, -14.9),
        (-19.02, -16.63),
        (0.66, -22.08),
        (0.64, -19.54),
    ]
    mass([*top, *EAST[-1:], *SEAM, *ROUND[:-1]], 8.207, 24.034, STONE, ZINC)
    mass(
        [(0.64, -19.54), (5.91, -20.98), (20.84, -25.57), *EAST],
        8.207,
        23.972,
        STONE,
        ZINC,
    )
    mass(
        [
            TEN[0],
            SOUTH[1],
            SOUTH[2],
            TEN[-1],
            DINER[0],
            (5.91, -20.98),
            (0.64, -19.54),
            (0.66, -22.08),
            (-19.02, -16.63),
        ],
        8.207,
        24.043,
        STONE,
        ZINC,
        CREAM,
    )
    mass([*DINER, EAST[0], (20.84, -25.57), (5.91, -20.98)], 8.207, 20.114, STONE, ZINC)
    high = [
        *INNER,
        (-33.562, -6.155),
        (-25.401, -7.762),
        (-14.063, -10.237),
        (0.74, -13.739),
        SEAM[0],
    ]
    mass(high, 24.019, 32.089, BLUE, ZINC)
    for a, b in pairwise(high + [high[0]]):
        fins(a, b, 24.153, 32.109)
    # Monitor skylights, service runs and louvred plant behind the parapets.
    for x, y, w, d, z in [
        (-19.44, 12.6, 21, 36.62, 32.089),
        (-14.9, 33.51, 16.7, 5.137, 32.089),
        (14.49, -3.073, 18.76, 12.87, 23.972),
        (27.54, -7.823, 5.62, 19.568, 23.972),
    ]:
        F.b(x, y, z - 0.012, w, d, 1.702, LEAD)
        F.b(x, y, z + 1.69, w + 0.186, d + 0.18, 0.17, METAL)
        for j in range(9):
            F.b(x, y - d / 2, z + 0.144 + j * 0.158, w - 0.206, 0.107, 0.059, DARK)
        n = max(2, round(d / 2.15))
        for j in range(n):
            F.flat(
                x,
                y + d * ((j + 0.5) / n - 0.5),
                z + 1.869,
                w - 0.699,
                d / n - 0.296,
                BLUE if j % 4 else GLASS,
            )
            F.b(x, y + d * (j / n - 0.5), z + 1.812, w + 0.137, 0.143, 0.141, LEAD)
    for i in range(13):
        F.b(-3.6, -6.421 + i * 2.79, 32.098, 4.176, 2.43, 0.346, LEAD)
    for i in range(8):
        F.b(8.5 + 2.726 * i, 18.46, 23.97, 2.44, 7.702, 0.132, METAL)
        F.flat(8.5 + 2.726 * i, 18.46, 24.119, 2.272, 7.257, GLASS)
    for a, b in pairwise(WALK[1:-1]):
        f, w = edge(a, b, 1)
        for j in range(round(w / 3.21)):
            f.flat(1.6 + j * 3.21, 0, 4.763, 0.611, 0.416, BULB)
            f.flat(1.6 + j * 3.21, 0, 0.092, 0.052, 2.994, 106)


def king_edward():
    for j, (a, b) in enumerate(pairwise(ROUND)):
        elevation(a, b, 2 if j < 2 else 1)
    for a, b in pairwise(EAST[1:]):
        elevation(a, b, 4 if a == EAST[-2] else 1)
    elevation(WEST[0], WEST[1], 9)
    elevation(EAST[0], EAST[1], 9, 4.5)
    f, w = edge(*SEAM, 1)
    fins(*SEAM, 8.534, 24.025, 3)
    f.b(w / 2, -0.266, 8.076, w + 0.446, 0.77, 0.486, LIGHT)
    for s in [0, w]:
        f.b(s, -0.098, 0.1, 0.766, 1.023, 8.121, STONE)
        f.b(s, -0.517, 0.1, 0.769, 0.261, 0.387, RECESS)
        f.b(s, -0.672, 4.714, 0.323, 0.119, 1.132, DARK)
        f.b(s, -0.737, 4.866, 0.249, 0.028, 0.794, BULB)
    glass(f, w / 2, -0.338, 4.838, w - 0.681, 3.157, 5, 1)
    f.b(w / 2, -0.402, 4.178, w - 0.561, 0.182, 0.659, BLUE)
    f.sign("LONDON STOCK EXCHANGE", w / 2, -0.506, 4.399, w - 1.302, 0.186, LIGHT)
    for s in (1.214, w - 1.214):
        glass(f, s, -0.327, 0.147, 1.374, 3.996, 1, 2, True)
        f.b(s, -0.42, 1.259, 0.052, 0.078, 0.854, CREAM)
    for x in (w / 2 - 1.369, w / 2 + 1.369):
        f.b(x, -0.9, 0.115, 0.125, 0.127, 0.919, METAL)
        f.b(x, -0.91, 0.876, 0.135, 0.142, 0.063, DARK)


def canopy(f, w, d, n, omit_first=False):
    """Groin vaults in burnt orange with diagonal hips and disc lights."""
    f.b(w / 2, 0.725, 7.226, w, 0.814, 1.093, STONE)
    f.b(w / 2, 0.596, 8.187, w + 0.026, 1.063, 0.173, LIGHT)
    for j in range(n + 1):
        x = w * j / n
        if not (omit_first and j == 0):
            cast(f).lathe(
                x, 0.741, [(0.104, 0.572), (0.762, 0.57), (0.811, 0.543)], RECESS, 18
            )
            cast(f).lathe(x, 0.741, [(0.782, 0.551), (7.118, 0.462)], LIGHT, 18)
            f.b(x, 0.713, 7.02, 1.06, 1.131, 0.24, RECESS)
        f.b(x, (d + 0.701) * 0.5, 7.107, 0.317, d - 0.47, 0.251, PALE)
    for j in range(n):
        x = w * (j + 0.5) / n
        h = (d - 0.68) / 2
        r = w * 0.5 / n
        f.flat(x, h + 0.685, 8.273, 2 * r, d - 0.681, LEAD)
        f.flat(x, h + 0.685, 8.177, 2 * r, d - 0.681, DARK)

        def pt(k, a, b, x=x, r=r, h=h):
            u, v = [(a, b), (-b, a), (-a, -b), (b, -a)][k]
            return (
                x + r * u,
                0.685 + h * (1 + v),
                6.23 + 1.734 * (max(0.0, 1 - 0.79 * b * b) ** 0.5 - 0.458),
            )

        for k in range(4):
            for i in range(-8, 8):
                u, v = i / 8, (i + 1) / 8
                a, b = pt(k, abs(u), u), pt(k, 1, u)
                c, e = pt(k, 1, v), pt(k, abs(v), v)
                if i != -8:
                    mesh.tri(f.p(*a), f.p(*b), f.p(*c), BRONZE, f.k)
                if i != 7:
                    mesh.tri(f.p(*a), f.p(*c), f.p(*e), BRONZE, f.k)
                if i >= 0:
                    f.bar(a, e, 0.05, WOOD)
                f.bar(b, c, 0.137 if k == 3 else 0.073, WOOD)
        cast(f).lathe(x, 0.685 + h, [(7.012, 0.533), (7.156, 0.585)], LIGHT, 16)
        cast(f).lathe(x, 0.685 + h, [(6.998, 0.378), (7.021, 0.416)], BULB, 16)


def counter(f, w, title, paint, door, stock=0):
    """Individual doors, grilles and merchandise at the inside edge of the loggia."""
    f.b(w / 2, -0.11, 0.111, w - 0.03, 0.174, 0.153, RECESS)
    n = round(w / 1.463)
    glass(f, w / 2, -0.067, 0.28, w - 0.247, 3.481, n, len(title), True)
    for x in (0.109, w - 0.109):
        f.b(x, -0.124, 0.098, 0.221, 0.33, 3.759, paint)
        f.b(x, -0.143, 0.114, 0.243, 0.375, 0.503, RECESS)
    f.b(w / 2, -0.152, 3.389, w - 0.093, 0.312, 0.671, paint)
    f.b(w / 2, -0.211, 4.064, w - 0.035, 0.426, 0.08, METAL)
    f.b(w / 2, -0.271, 3.331, w - 0.107, 0.234, 0.072, BRONZE)
    if title:
        f.sign(
            title, w / 2, -0.321, 3.56, min(w - 0.713, 0.354 * len(title)), 0.294, LIGHT
        )
        for x in [w * 0.159, w * 0.841]:
            f.b(x, -0.337, 3.461, 0.121, 0.092, 0.429, BULB)
    if title == "PRET":
        for x in [w * 0.364, w * 0.636]:
            for j in range(5):
                u, v = tau * j / 5, tau * (j + 2) / 5
                f.bar(
                    (x + 0.185 * sin(u), -0.357, 3.713 + 0.185 * cos(u)),
                    (x + 0.185 * sin(v), -0.357, 3.713 + 0.185 * cos(v)),
                    0.048,
                    CREAM,
                )
    if door:
        for a in (-1, 1):
            x = door + a * 0.548
            f.b(x, -0.176, 0.17, 1.09, 0.074, 2.854, GLASS)
            f.b(door + a * 1.106, -0.179, 0.17, 0.089, 0.146, 3.159, DARK)
            f.b(door + a * 0.13, -0.237, 0.853, 0.042, 0.11, 0.892, BRONZE)
            f.b(x, -0.217, 1.548, 0.898, 0.043, 0.043, LIGHT)
            f.wall(x, -0.217, 1.791, 0.332, 0.42, PALE)
            for i in range(3):
                f.wall(x, -0.221, 1.929 + i * 0.065, 0.192, 0.016, IRON)
        f.b(door, -0.224, 0.17, 0.071, 0.076, 2.871, DARK)
        f.b(door, -0.184, 3.027, 2.251, 0.131, 0.174, METAL)
        f.flat(door, -0.646, 0.121, 2.261, 0.856, 104)
    if stock:
        for j in range(n):
            x = w * (j + 0.5) / n
            if abs(x - door) < 1.46:
                continue
            f.b(x, -0.119, 0.29, w / n - 0.062, 0.052, 0.342, paint)
            for i in range(2 if stock != 2 else 3):
                z = 0.64 + i * 0.511
                f.b(x, -0.123, z, w / n - 0.126, 0.084, 0.049, BRONZE)
                for a in range(5):
                    u = x + (a - 2) * 0.206
                    m = [RED, BRONZE, BLUE, STONE, WOOD, 181][(a * 7 + i + j) % 6]
                    h = 0.237 + 0.036 * ((i * j + a) % 4)
                    f.wall(u, -0.134, z + 0.052, 0.138, h, m)
                    f.wall(u, -0.143, z + 0.134, 0.112, 0.084, LIGHT)
                    if stock == 2:
                        f.wall(u, -0.149, z + 0.052 + h, 0.058, 0.091, BRONZE)
            f.b(x, -0.139, 2.89, 0.426, 0.112, 0.086, BULB)


def terrace(f, x, y, d):
    c = cast(f)
    for j in range(3):
        z = x + (j - 1) * 2.563
        c.lathe(
            z,
            y,
            [(0.104, 0.267), (0.174, 0.274), (0.215, 0.061), (0.827, 0.057)],
            IRON,
            8,
        )
        c.lathe(z, y, [(0.814, 0.432), (0.872, 0.436)], CREAM)
        for s in (-1, 1):
            g = f.at(z + s * 0.709, y + 0.019, s * pi / 2)
            g.b(0, 0, 0.524, 0.471, 0.446, 0.055, RED)
            for a in (-1, 1):
                for b in (-1, 1):
                    g.bar(
                        (a * 0.21, b * 0.223, 0.107),
                        (a * 0.178, b * 0.168, 0.533),
                        0.033,
                        IRON,
                    )
                g.b(a * 0.167, -0.181, 0.55, 0.023, 0.035, 0.451, RED)
            g.b(0, -0.181, 0.775, 0.443, 0.06, 0.242, RED)
    f.b(x, y - d, 0.111, 8.313, 0.568, 0.636, 166)
    f.b(x, y - d, 0.748, 8.345, 0.617, 0.052, BRONZE)
    f.b(x, y - d, 0.79, 8.124, 0.445, 0.029, WOOD)
    f.sign("THE HAPPENSTANCE", x, y - d - 0.302, 0.314, 3.114, 0.188, LIGHT)
    for j in range(25):
        u = x + (j - 12) * 0.315
        h = 0.99 + (j * 13 % 9) * 0.057
        c.limb((u, y - d, 0.812), (u + 0.051, y - d + 0.052, h), 0.112, 0.16, LEAF, 6)
        if j % 2:
            c.lathe(
                u,
                y - d,
                [(h - 0.176, 0.104), (h + 0.11, 0.16), (h + 0.217, 0.072)],
                181,
                7,
            )
            c.lathe(
                u - 0.088,
                y - d - 0.117,
                [(h + 0.022, 0.072), (h + 0.142, 0.056)],
                184,
                5,
            )


def clock():
    g = F.at(-30.54, -21.29, -0.309, 2)
    g.b(0, 0, 0.11, 0.781, 0.748, 6.966, STONE)
    for k in range(4):
        f = g.at(0, 0, k * pi / 2)
        f.b(0, -0.356, 5.246, 1.764, 0.534, 1.788, BRONZE)
        arc(f, 0, -0.633, 6.141, 0.78, DARK)
        arc(f, 0, -0.647, 6.141, 0.689, LIGHT)
        for j in range(12):
            a = tau * j / 12
            f.bar(
                (sin(a) * 0.547, -0.672, 6.141 + 0.547 * cos(a)),
                (sin(a) * 0.661, -0.672, 6.141 + 0.661 * cos(a)),
                0.048,
                BLACK,
            )
        f.bar((0, -0.683, 6.141), (-0.336, -0.683, 6.383), 0.061, DARK)
        f.bar((0, -0.697, 6.141), (0.488, -0.697, 6.437), 0.044, BLACK)


def square():
    # The middle four bays carry offices. The right end is an open two-storey roof.
    for j, n, d in [(0, 1, 5.79), (1, 4, 6.321), (2, 3, 6.184), (3, 3, 6.431)]:
        f, w = edge(SOUTH[j], SOUTH[j + 1], 2)
        canopy(f, w, d, n, j != 0)
    elevation(SOUTH[1], SOUTH[2], 5, 8.207, 24.034, 2)
    elevation(TEN[0], SOUTH[1], 1, 8.207, 24.036, 2)
    elevation(SOUTH[2], TEN[2], 1, 8.207, 24.036, 2)
    for a, b, n in [(DINER[0], DINER[1], 3), (DINER[2], DINER[3], 4)]:
        elevation(a, b, n, 4.53, 20.114, 2)
    for a, b, n in [(TEN[0], TEN[1], 2), (TEN[1], TEN[2], 2)]:
        f, w = edge(a, b, 2)
        glass(f, w / 2, -0.083, 4.417, w - 0.153, 3.421, 2 * n + 4, n)
        for j in range(6):
            f.b(w / 2, -0.171, 4.143 + j * 0.063, w - 0.1, 0.199, 0.031, BLUE)
    f, w = edge(TEN[0], TEN[1], 3)
    counter(f, w, "PRET", RED, 7.641, 1)
    g, d = edge(TEN[1], TEN[2], 3)
    counter(g, d, "SAINSBURYS LOCAL", 166, 8.074, 1)
    for q in [f.at(1.303, -1.3), g.at(2.042, -1.751)]:
        q.b(0, 0, 0.188, 0.612, 0.331, 0.865, DARK)
        q.b(0, -0.17, 0.317, 0.518, 0.026, 0.643, CREAM)
        for j in range(6):
            q.wall(0, -0.189, 0.432 + j * 0.064, 0.376, 0.017, IRON)
        for s in (-1, 1):
            q.b(s * 0.259, 0, 0.108, 0.04, 0.22, 0.152, WOOD)
    h, r = edge(DINER[0], DINER[1], 4)
    counter(h, r, "THE HAPPENSTANCE", BLUE, 2.731)
    terrace(h, r * 0.622, -1.369, 1.192)
    k, t = edge(DINER[2], DINER[3], 4)
    counter(k, t, "THE HAPPENSTANCE", DARK, 3.271)
    terrace(k, t * 0.635, -1.37, 1.164)
    e, w = edge(EAST[0], EAST[1], 5)
    for a, b, title, colour, goods in [
        (0, 6.728, "PONCHO 8", 184, 1),
        (6.728, 12.419, "THE WHISKY SHOP", IRON, 2),
        (12.419, 19.977, "PILPEL", 181, 1),
        (19.977, 27.761, "", BLUE, 0),
        (27.761, 35.846, "", DARK, 0),
        (35.846, w, "", DARK, 0),
    ]:
        counter(e.at(a, 0), b - a, title, colour, (b - a) * 0.64, goods)
        if title:
            q = e.at(a + 0.57, -0.191)
            q.b(0, -0.322, 3.225, 0.061, 0.984, 0.06, BLACK)
            q.b(0, -0.529, 2.645, 0.104, 0.549, 0.56, colour)
            for s in (-1, 1):
                r = q.at(0.059 * s, -0.529, s * pi / 2)
                r.sign(
                    "8" if goods == 1 and a == 0 else title.split()[-1][:2],
                    0,
                    -0.008,
                    2.837,
                    0.351,
                    0.155,
                    LIGHT,
                )
    clock()


BASE = Polygon(
    [
        (-25.81, -42.51),
        (-25.56, -45.66),
        (-23.48, -47.44),
        (-20.52, -47.22),
        (-18.81, -45.09),
        (-18.85, -42.14),
        (-21.23, -40.02),
    ]
)
CEN = (-22.244, -43.674)


def column():
    """Complete the packed six metre pedestal, retaining its geometry."""
    f = F.at(*CEN, 0, 9)
    c = cast(f)

    def ring(r, z):
        return [
            f.p(r * cos(i * pi / 4 + 0.439), r * sin(i * pi / 4 + 0.439), z)
            for i in range(8)
        ]

    # The visible steps are rings outside the old pedestal, not filled discs.
    for j in range(4):
        r = 6.733 - j * 0.46
        z = 0.111 + j * 0.146
        a, b, d = (
            ring(r, z),
            ring(r, z + 0.146),
            ring(r - 0.467 if j < 3 else 4.29, z + 0.146),
        )
        mesh.shell(a, b, STONE, f.k)
        mesh.shell(b, d, LIGHT, f.k)
    mesh.shell(ring(4.29, 0.69), ring(4.29, 0.11), RECESS, f.k)
    mesh.shell(ring(4.289, 0.11), ring(4.289, 6), CREAM, f.k)
    for j in range(8):
        g = f.at(0, 0, tau * j / 8 + 0.046)
        g.b(0, -4.005, 0.71, 1.416, 0.166, 4.771, LEAD)
        for k in range(35):
            g.b(0, -4.097, 0.799 + k * 0.132, 1.393, 0.13, 0.051, RECESS)
        for s in (-1, 1):
            g.b(s * 0.961, -4.118, 0.686, 0.49, 0.355, 4.867, STONE)
            for k in range(6):
                g.b(s * 0.961, -4.284, 0.833 + k * 0.749, 0.508, 0.083, 0.053, RUST)
    c.lathe(
        0,
        0,
        [(6.0, 4.309), (6.187, 4.441), (6.316, 4.257), (6.689, 3.819), (6.81, 3.953)],
        CREAM,
        8,
        0.439,
    )
    c.lathe(
        0,
        0,
        [(6.811, 2.17), (7.008, 2.154), (7.067, 1.475), (7.316, 1.436), (7.475, 1.242)],
        LIGHT,
        16,
    )
    rings = []
    for z, r in [(7.461, 1.157), (8.09, 1.144), (15.201, 0.914), (17.236, 0.895)]:
        rings.append(
            [
                f.p(
                    (r - 0.056 * (i % 2)) * cos(tau * i / 48),
                    (r - 0.056 * (i % 2)) * sin(tau * i / 48),
                    z,
                )
                for i in range(48)
            ]
        )
    mesh.loft(rings, STONE, f.k)
    c.lathe(
        0,
        0,
        [
            (17.222, 0.952),
            (17.429, 1.056),
            (17.691, 0.912),
            (18.921, 1.22),
            (19.036, 1.49),
            (19.249, 1.452),
        ],
        CREAM,
        24,
    )
    for i in range(12):
        g = f.at(0, 0, tau * i / 12)
        g.bar((0, -0.897, 17.513), (0, -1.195, 18.244), 0.188, PALE)
        g.bar((0, -1.195, 18.244), (0.206, -1.418, 18.787), 0.162, LIGHT)
        cast(g).lathe(
            0.189, -1.368, [(18.61, 0.17), (18.862, 0.207), (19.048, 0.126)], CREAM, 7
        )
    f.b(0, 0, 19.206, 2.873, 2.864, 0.363, STONE)
    c.lathe(
        0,
        0,
        [(19.559, 1.09), (19.74, 1.034), (19.876, 0.736), (20.073, 0.693)],
        LIGHT,
        24,
    )
    c.lathe(
        0,
        0,
        [
            (20.06, 0.673),
            (20.188, 0.701),
            (20.34, 0.46),
            (20.543, 0.527),
            (20.761, 0.773),
            (21.242, 0.943),
            (21.546, 0.821),
            (21.768, 0.674),
            (21.907, 0.779),
        ],
        GOLD,
        32,
    )
    for j in range(11):
        g = cast(f.at(0, 0, j * tau / 11))
        g.limb((0, -0.431, 21.772), (0.093, -0.547, 22.414), 0.188, 0.134, GOLD)
        g.limb(
            (0.093, -0.547, 22.414),
            (0.219, -0.286, 22.831 + 0.097 * (j % 3)),
            0.137,
            0.019,
            GOLD,
        )
    c.limb((0, 0, 21.865), (0.091, 0.072, 23.291), 0.49, 0.031, GOLD, 16)


def paving():
    f = F.at(0, 0, 0, 8)
    # Existing carriageways and pedestrian routes bound the new hardscape.
    kerb = [(-36.382, 56.219), (-14.19, 45.313), (28.323, 29.307), (38.229, 26.17)]
    site = Polygon(
        [
            (-32.381, -70.173),
            (20.819, -68.092),
            (21.493, -44.897),
            (41.273, -42.55),
            (44.816, -38.327),
            (40.137, 14.083),
            (38.229, 26.17),
            (28.323, 29.307),
            (-14.19, 45.313),
            (-36.382, 56.219),
            (-35.426, 46.532),
            (-35.473, 43.054),
            (-38.839, 36.321),
            (-41.216, 21.06),
            (-41.353, 6.145),
            (-42.71, -9.483),
            (-40.517, -37.11),
            (-34.283, -39.81),
            (-32.436, -61.82),
        ]
    )
    cut = Polygon([*WEST, *TEN, *DINER, *EAST, *SEAM, *ROUND[:-1]])
    space = site.difference(cut).difference(BASE.buffer(0.023))
    cap(f, space, 0.104, 105)
    cap(f, cut.intersection(LineString(WALK).buffer(1.518, join_style=2)), 0.084, 105)
    for a, b in pairwise(kerb):
        g, w = edge(a, b, 8)
        g.b(w / 2, -0.175, 0.047, w, 0.239, 0.069, 106)
        for j in range(int(w)):
            g.flat(j + 0.5, -0.173, 0.118, 0.024, 0.213, 104)
    square = space.intersection(
        Polygon([(-42, -29), (-32, -21), (19, -31), (21, -66), (-41, -70)])
    )
    cap(f, square, 0.108, 106)
    for j in range(24):
        a = 0.047 + tau * j / 24
        x, y = CEN
        u, v = cos(a), sin(a)
        rays = Polygon(
            [
                (x + r * u - q * v, y + r * v + q * u)
                for r, q in [(6.604, -0.201), (33, -0.243), (33, 0.243), (6.604, 0.201)]
            ]
        )
        cap(f, rays.intersection(square), 0.111, 105)
    for r in (7.552, 15.482):

        def band(w):
            return Polygon(
                [
                    (
                        CEN[0] + w * cos(0.047 + j * tau / 24),
                        CEN[1] + w * sin(0.047 + j * tau / 24),
                    )
                    for j in range(24)
                ]
            )

        cap(f, band(r + 0.376).difference(band(r)).intersection(square), 0.113, 105)
    for x, y in [(-13.9, -32.121), (-20.1, -29.837), (-27.1, -30.386), (2.9, -54.1)]:
        g = f.at(x, y, -0.313)
        g.b(0, 0, 0.376, 2.909, 0.667, 0.176, LIGHT)
        for s in (-1, 1):
            g.b(s * 0.887, 0, 0.103, 0.227, 0.512, 0.309, RECESS)
    for i in range(18):
        g = f.at(37.34 + i * 0.17, 17.701 - i * 2.332, 0.092)
        g.flat(0, 0, 0.108, 4.793, 0.044, 106)


def run():
    shell()
    king_edward()
    square()
    paving()
    column()
