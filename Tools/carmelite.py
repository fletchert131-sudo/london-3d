"""Carmelite House, 50 Victoria Embankment.

The retained Tallis Street and Carmelite Street elevations are distinct
from the new river elevation. Survey and interpretation in CityAtlas.md.
Replace only the original seven-edge shell, not every occurrence of its
material seed. In the core that seed is also used for foliage elsewhere.
"""

from itertools import pairwise
from math import atan2, cos, dist, pi, sin
from random import Random

import mesh
import shapely as sh
from fulham import Frame
from riverside import branch, spray

KEY = 49109
RED, DARK, BRICK, BRONZE = 196, 174, 199, 186
STONE, ASHLAR, SHADOW, PALE = 171, 172, 173, 203
SLATE, ALUMINIUM, GRAPHITE, LEAD = 175, 227, 228, 229
GLASS, OFFICE, DIM = 191, 235, 207
IRON, WOOD, LAMP = 204, 208, 214
PAVING, GRANITE, DRAIN = 105, 106, 110

# Exact shared party walls of the retained neighbouring blocks to the west.
A = (-1589.760009765625, 143.05999755859375)
B = (-1589.0, 182.3300018310547)
C = (-1610.56005859375, 182.25999450683594)
D = (-1610.3800048828125, 207.6699981689453)
E = (-1561.1700439453125, 207.11000061035156)
F = (-1560.0699462890625, 205.9499969482422)
G = (-1560.97998046875, 143.1699981689453)
SITE = sh.Polygon([A, B, C, D, E, F, G])
JOIN = (-1560.44749882, 179.904)


def face(a, b):
    return Frame(*a, atan2(b[1] - a[1], b[0] - a[0]), KEY), dist(a, b)


RIVER, W = face(A, G)
SIDE, L = face(G, F)
NORTH, N = face(E, D)
CAMERAS = [
    RIVER.view(
        "Carmelite House from the park", (3.082, -51.81, 5.845), (15.602, 0, 12.454), 43
    ),
    RIVER.view(
        "The Embankment elevation",
        (29.834, -26.465, 4.721),
        (14.888, 1.157, 12.071),
        54,
    ),
    RIVER.view(
        "50 Victoria Embankment", (11.635, -7.117, 1.863), (14.579, 0.231, 2.872), 58
    ),
    SIDE.view("Carmelite Street", (16.32, -10.041, 2.25), (4.331, 0.381, 5.316), 64),
    NORTH.view("Tallis Street", (4.337, -9.981, 2.055), (19.326, 0.213, 7.491), 62),
    NORTH.view(
        "The corner lantern", (-15.694, -14.451, 28.417), (2.151, 1.736, 24.463), 46
    ),
    RIVER.view("The terrace", (47.371, -17.52, 48.806), (12.958, 25.452, 24.11), 48),
]


def flat(poly, z, material):
    for p in sh.get_parts(poly):
        if p.area > 0.0001:
            mesh.cap(
                [
                    [(x, y, z) for x, y in list(r.coords)[:-1]]
                    for r in (p.exterior, *p.interiors)
                ],
                material,
                KEY,
            )


def sides(poly, z, t, material):
    for p in sh.get_parts(poly):
        for ring in (p.exterior, *p.interiors):
            xy = list(ring.coords)[:-1]
            mesh.shell([(*a, z) for a in xy], [(*a, t) for a in xy], material, KEY)


def ledge(f, x, z, w, h, d, m):
    # Closed ends and reveals, no hidden mesh behind the plane of the wall.
    f.wall(x, -d, z, w, h, m)
    for v in (z, z + h):
        f.flat(x, -d * 0.5, v, w, d, m)
    for u in (x - w * 0.5, x + w * 0.5):
        f.plate((u, 0, z), (u, -d, z), (u, -d, z + h), (u, 0, z + h), m)


def envelope():
    # Keep the L footprint down to the ground. The entrance is a genuine
    # recess below a deeper soffit, stepped back at the cantilevered corner.
    cut = RIVER.outline(
        [
            (-1, -1),
            (W + 1, -1),
            (W + 1, 1.171),
            (W - 5.479, 1.171),
            (W - 5.479, 0.251),
            (W * 0.5 + 4.072, 0.251),
            (W * 0.5 + 4.072, 1.688),
            (W * 0.5 - 4.072, 1.688),
            (W * 0.5 - 4.072, 0.251),
            (-1, 0.251),
        ]
    )
    flat(SITE, 0.119, PAVING)
    sides(SITE, 0, 0.119, SHADOW)
    sides(SITE.difference(cut), 0.119, 4.327, GRAPHITE)
    flat(SITE.intersection(cut), 4.327, WOOD)
    sides(SITE, 4.327, 20.911, RED)
    # Older rear ranges have a pitched roof behind their masonry parapet.
    # The river roof is flat and carries the terrace and glazed roof lights.
    river = sh.Polygon([A, B, JOIN, G])
    rear = sh.Polygon([B, C, D, E, F, JOIN])
    flat(rear, 20.911, SLATE)
    sides(river, 20.911, 24.65, RED)
    flat(river, 24.65, LEAD)


def brick_courses(f, x, z, w, h):
    # Slim reveals use the 460 x 50 mm Maxima format with recessed bed joints.
    count = round(h / 0.061)
    for j in range(count):
        if j % 3 == 1:
            f.wall(x, -0.021, z + j * h / count, w, 0.016, DARK)
        u = x - w * 0.5 + 0.117 + 0.232 * (j % 2)
        while u < x + w * 0.5 - 0.012:
            f.wall(u, -0.022, z + j * h / count, 0.011, h / count * 0.99, BRICK)
            u += 0.47


def glazing(f, x, z, w, h, bays, seed):
    # Tall panes, narrow returns and a recessed band at the head.
    bottom = z + 0.087
    height = h - 0.161
    f.wall(x, -0.016, z, w, h, GRAPHITE)
    for j in range(bays):
        u = x + w * ((j + 0.5) / bays - 0.5)
        mat = (OFFICE, GLASS, OFFICE, DIM, GLASS, OFFICE, GLASS)[(seed + j) % 7]
        f.wall(u, -0.039, bottom, w / bays - 0.061, height, mat)
        if (j + seed) % 5 == 3:
            f.wall(u, -0.056, z + h - 0.399, w / bays - 0.076, 0.317, LEAD)
        if j:
            f.b(
                u - 0.5 * w / bays, -0.092, z + 0.013, 0.058, 0.124, h - 0.031, GRAPHITE
            )
    for s in (-1, 1):
        f.b(x + s * (w * 0.5 - 0.052), -0.091, z, 0.099, 0.158, h, IRON)
        f.wall(x + s * (w * 0.5 - 0.072), -0.176, z + 0.014, 0.024, h - 0.03, ALUMINIUM)
    f.wall(x, -0.077, z + h - 0.151, w - 0.116, 0.056, IRON)


def curtain(f, start, end, count, front):
    # Strong red grid on the river, continuing around the corner. Every
    # opening has a separate head, sill, flashed nose and two jambs.
    width = (end - start) / count
    centre = (start + end) * 0.5
    pitch = 3.979
    pier = 0.409 if front else 0.364
    for j in range(count + 1):
        x = start + width * j
        left = x - pier / 2 if j else start
        right = x + pier / 2 if j != count else end
        ledge(f, (left + right) * 0.5, 4.36, right - left, 20.157, 0.284, RED)
        if front:
            brick_courses(
                f.at(0, -0.269),
                (left + right) * 0.5,
                4.376,
                right - left - 0.015,
                20.121,
            )
    for row in range(5):
        z = 4.342 + row * pitch
        ledge(f, centre, z, end - start, 0.537, 0.277, RED)
        ledge(f, centre, z + 0.537, end - start, 0.084, 0.331, DARK)
        if front:
            brick_courses(
                f.at(0, -0.262), centre, z + 0.037, end - start - 0.042, 0.474
            )
        for j in range(count):
            x = start + (j + 0.5) * width
            h = pitch - 0.714
            w = width - pier - 0.028
            glazing(f, x, z + 0.636, w, h, 3, 2 * row + j)
            f.b(x, -0.168, z + 0.616, w, 0.371, 0.039, LEAD)
            f.flat(x, -0.152, z + pitch - 0.078, w, 0.305, BRICK)
            f.wall(x, -0.098, z + pitch - 0.138, w - 0.074, 0.054, LEAD)
    ledge(f, centre, 24.188, end - start, 0.49, 0.312, RED)
    ledge(f, centre, 24.678, end - start, 0.091, 0.371, LEAD)
    ledge(f, centre, 24.769, end - start, 0.158, 0.244, BRICK)
    ledge(f, centre, 24.927, end - start, 0.061, 0.261, ALUMINIUM)


def pane(f, x, z, w, h):
    f.wall(x, -0.028, z, w, h, GRAPHITE)
    f.wall(x, -0.067, z + 0.133, w - 0.162, h - 0.239, GLASS)
    for j in (-1, 1):
        f.wall(
            x + j * (w * 0.5 - 0.092), -0.118, z + 0.087, 0.041, h - 0.174, ALUMINIUM
        )
    f.wall(x, -0.125, z + 1.029, w - 0.114, 0.029, LEAD)


def entrance():
    g = RIVER.at(W * 0.5, 0)
    # A sheltered central opening. The stone-faced portal and outer brick
    # piers sit forward of the glazing and of the dark transom.
    for s in (-1, 1):
        g.b(s * 3.772, 0.632, 0.119, 0.591, 1.851, 4.221, ASHLAR)
        for j in range(6):
            g.wall(s * 3.772, -0.296, 0.693 + 0.573 * j, 0.559, 0.016, SHADOW)
        g.b(s * 3.772, 0.639, 0.112, 0.649, 1.931, 0.214, SHADOW)
        g.b(s * 2.994, 0.699, 4.278, 0.148, 1.457, 0.031, LAMP)
    g.b(0, 0.581, 3.683, 8.133, 1.981, 0.623, ASHLAR)
    g.b(0, -0.493, 4.184, 8.614, 0.254, 0.149, GRAPHITE)
    g.b(0, -0.411, 3.638, 8.088, 0.104, 0.071, LEAD)
    g.sign("50", 0, -0.435, 3.759, 0.746, 0.381, BRONZE)
    h = g.at(0, 1.688)
    for i in range(6):
        x = (i - 2.5) * 1.151
        pane(h, x, 0.122, 1.149, 2.727)
        h.wall(x, -0.054, 2.973, 1.075, 0.589, GLASS)
    for s in (-1, 1):
        h.b(s * 0.149, -0.217, 1.044, 0.046, 0.051, 1.071, BRONZE)
        for z in (1.067, 2.09):
            h.b(s * 0.149, -0.161, z, 0.051, 0.117, 0.048, BRONZE)
    h.b(0, -0.144, 2.862, 6.953, 0.298, 0.119, LEAD)
    g.flat(0, 0.683, 0.129, 5.401, 1.511, DRAIN)
    for j in range(18):
        g.flat(0, 0.069 + j * 0.073, 0.137, 5.318, 0.021, LEAD)
    # Return glazing and the open southeast corner.
    for a, b, off, n in (
        (0.04, W * 0.5 - 4.08, 0.251, 5),
        (W * 0.5 + 4.085, W - 5.48, 0.251, 2),
        (W - 5.48, W, 1.171, 3),
    ):
        for j in range(n):
            x = a + (b - a) * (j + 0.5) / n
            pane(RIVER.at(0, off), x, 0.143, (b - a) / n, 4.143)
            RIVER.b(x, off - 0.114, 3.418, (b - a) / n - 0.028, 0.171, 0.137, GRAPHITE)
        RIVER.b((a + b) * 0.5, off - 0.153, 0.136, b - a, 0.214, 0.247, SHADOW)
    for x in (0.247, 5.148, W - 5.455):
        RIVER.b(x, 0.087, 0.124, 0.407, 0.592, 4.211, RED)
        RIVER.b(x, 0.087, 0.131, 0.448, 0.617, 0.234, SLATE)
    RIVER.b(W - 2.52, 0.623, 4.263, 4.923, 0.101, 0.061, LAMP)
    g.flat(0, -1.253, 0.097, 8.56, 2.468, PAVING)
    g.flat(0, -2.484, 0.108, 8.53, 0.098, DRAIN)
    # East flank glazing turns into a quieter service frontage.
    for i in range(18):
        x = 1.209 + (i + 0.5) * 1.953
        if i < 5:
            pane(SIDE, x, 0.137, 1.947, 4.06)
            SIDE.wall(x, -0.148, 3.436, 1.935, 0.126, IRON)
        elif i in (8, 9, 15):
            pane(SIDE, x, 0.145, 1.95, 3.188)
            SIDE.b(x - 0.586, -0.191, 1.173, 0.069, 0.094, 0.554, LEAD)
        else:
            SIDE.wall(x, -0.064, 0.204, 1.931, 4.014, BRICK)
            SIDE.wall(x, -0.083, 0.725, 1.473, 2.632, IRON)
            for t in range(17):
                SIDE.wall(x, -0.117, 0.801 + t * 0.151, 1.374, 0.041, LEAD)
        SIDE.b(x, -0.066, 4.19, 1.938, 0.209, 0.104, LEAD)


def modern():
    curtain(RIVER, 0, W, 8, True)
    curtain(SIDE, 0, 36.684, 10, False)
    # Wrap the two exterior arrises so the brick frame has thickness at
    # glancing angles from the river.
    RIVER.b(W + 0.127, -0.136, 4.337, 0.281, 0.293, 20.311, RED)
    entrance()


def rose(g, x, z, r, mat):
    # Shell motif in the capital band. Fan of fluted ribs in shallow relief.
    for j in range(7):
        a = (j + 0.5) * pi / 7
        g.bar((x, -0.317, z), (x + r * cos(a), -0.317, z + r * sin(a)), r * 0.207, mat)


def carving(f, x):
    # Continuous corbel, octagonal brick shaft, mouldings and stone finial.
    for z, w, h, d, m in (
        (0.141, 0.683, 0.458, 0.194, SLATE),
        (0.596, 0.588, 3.038, 0.174, RED),
        (3.631, 0.633, 0.378, 0.268, STONE),
        (4.019, 0.746, 0.156, 0.297, PALE),
        (4.179, 0.791, 0.248, 0.348, ASHLAR),
        (4.664, 0.542, 0.191, 0.384, STONE),
        (4.853, 0.618, 0.078, 0.419, PALE),
        (16.489, 0.673, 0.337, 0.405, STONE),
        (16.827, 0.753, 0.165, 0.464, PALE),
        (17.178, 0.353, 3.366, 0.259, RED),
        (20.539, 0.562, 0.294, 0.394, STONE),
        (20.835, 0.473, 0.121, 0.364, PALE),
    ):
        ledge(f, x, z, w, h, d, m)
    for j in range(6):
        ledge(f, x, 0.719 + j * 0.477, 0.576, 0.18, 0.189, BRICK)
    rose(f, x, 3.697, 0.241, ASHLAR)
    mesh.shaft(*f.p(x, -0.117, 4.928), 11.698, 0.244, RED, KEY, 8)
    for z in (5.031, 7.985, 8.224, 9.078, 11.842, 12.051, 12.946, 15.754, 16.041):
        mesh.shaft(*f.p(x, -0.117, z), 0.132, 0.291, ASHLAR, KEY, 8)
    for z, h, r in (
        (20.944, 0.182, 0.174),
        (21.124, 0.135, 0.127),
        (21.252, 0.126, 0.183),
        (21.372, 0.167, 0.106),
        (21.533, 0.089, 0.054),
    ):
        mesh.shaft(*f.p(x, -0.113, z), h, r, STONE, KEY, 8)


def oriel(f, x, w, z, h, divisions, seed):
    # Small leaded lights above a stone transom and a deep stone sill.
    f.wall(x, -0.024, z, w, h, GRAPHITE)
    for j in range(divisions):
        u = x + w * ((j + 0.5) / divisions - 0.5)
        p = w / divisions - 0.122
        mat = (GLASS, DIM, GLASS, OFFICE, GLASS)[(j + seed) % 5]
        f.wall(u, -0.053, z + 0.058, p, h - 0.116, mat)
        f.wall(u, -0.091, z + 0.082, 0.036, h - 0.118, IRON)
        f.wall(u, -0.093, z + 0.427 * h, p, 0.036, IRON)
        for v in (h * 0.784, h * 0.878):
            f.wall(u, -0.103, z + v, p, 0.024, IRON)
        if j:
            ledge(f, u - w / divisions * 0.5, z, 0.117, h, 0.171, PALE)
    for s in (-1, 1):
        ledge(f, x + s * (w * 0.5 + 0.063), z - 0.024, 0.144, h + 0.068, 0.158, STONE)
    ledge(f, x, z - 0.151, w + 0.409, 0.143, 0.295, ASHLAR)
    ledge(f, x, z + h * 0.672, w + 0.231, 0.118, 0.224, PALE)
    ledge(f, x, z + h, w + 0.324, 0.123, 0.231, STONE)
    f.wall(x, -0.265, z + h - 0.046, 0.212, 0.175, ASHLAR)


def splayed(f, x, w, z, h, seed):
    # Recessed oriel lights. Two central panes sit proud of the pair of
    # oblique returns and share their cornice, transom and projecting sill.
    ledge(f, x, z - 0.152, w + 0.369, 0.148, 0.467, ASHLAR)
    ledge(f, x, z + h, w + 0.31, 0.128, 0.348, STONE)
    f.wall(x, -0.024, z, w, h, GRAPHITE)
    pitch = w / 4
    y = [-0.031, -0.231, -0.231, -0.231, -0.031]
    for j in range(4):
        u = x - w / 2 + j * pitch
        g = f.at(u, y[j], atan2(y[j + 1] - y[j], pitch))
        width = dist((u, y[j]), (u + pitch, y[j + 1]))
        g.wall(
            width / 2,
            -0.036,
            z + 0.036,
            width - 0.093,
            h - 0.063,
            (DIM, GLASS, OFFICE, GLASS)[(j + seed) % 4],
        )
        g.wall(width / 2, -0.055, z + 0.03, 0.032, h - 0.065, IRON)
        for m in (0.427, 0.784, 0.878):
            g.wall(width / 2, -0.059, z + m * h, width - 0.079, 0.036, IRON)
        g.b(width / 2, -0.073, z + 0.671 * h, width + 0.037, 0.157, 0.121, PALE)
        if j:
            f.b(u, y[j] - 0.035, z, 0.136, 0.191, h, STONE)
    for s in (-1, 1):
        ledge(f, x + s * (w * 0.5 + 0.048), z, 0.146, h, 0.174, STONE)
    f.wall(x, -0.353, z + h - 0.042, 0.212, 0.156, ASHLAR)


def brickwork(f, w, n, entry):
    # Tallis Street and the return to Carmelite Street share the original
    # red brick and dressed stone facade. The attic has a simpler rhythm.
    pitch = w / n
    for z, h, d, m in (
        (0.107, 0.456, 0.105, SLATE),
        (0.563, 0.127, 0.15, SHADOW),
        (3.701, 0.33, 0.164, STONE),
        (4.052, 0.288, 0.18, ASHLAR),
        (4.339, 0.156, 0.233, STONE),
        (4.498, 0.153, 0.309, PALE),
        (4.652, 0.082, 0.175, BRICK),
        (5.119, 0.219, 0.219, STONE),
        (7.979, 0.16, 0.226, STONE),
        (8.138, 0.138, 0.196, PALE),
        (9.007, 0.205, 0.221, ASHLAR),
        (11.883, 0.196, 0.228, STONE),
        (12.079, 0.094, 0.192, PALE),
        (12.885, 0.206, 0.218, ASHLAR),
        (15.777, 0.166, 0.196, STONE),
        (16.042, 0.343, 0.171, PALE),
        (16.392, 0.278, 0.205, STONE),
        (16.68, 0.216, 0.316, ASHLAR),
        (16.898, 0.221, 0.38, PALE),
        (17.122, 0.106, 0.209, STONE),
        (17.726, 0.149, 0.186, PALE),
        (19.977, 0.123, 0.194, STONE),
        (20.652, 0.18, 0.265, ASHLAR),
        (20.831, 0.13, 0.238, STONE),
    ):
        ledge(f, w / 2, z, w, h, d, m)
    for i in range(n):
        x = (i + 0.5) * pitch
        if i == entry:
            # Panelled recess in the existing brickwork, without new branding.
            f.wall(x, -0.023, 0.117, pitch - 0.739, 3.483, IRON)
            for s in (-1, 1):
                pane(f, x + s * 0.629, 0.142, 1.243, 2.552)
                f.b(x + s * 0.119, -0.171, 0.873, 0.059, 0.078, 0.611, BRONZE)
                ledge(f, x + s * 1.422, 0.117, 0.221, 3.521, 0.274, ASHLAR)
            f.wall(x, -0.079, 2.773, 2.544, 0.686, GLASS)
            for j in range(5):
                f.wall(x + 0.403 * (j - 2), -0.133, 2.71, 0.041, 0.861, IRON)
            ledge(f, x, 3.498, 3.25, 0.129, 0.312, STONE)
        else:
            oriel(f, x, pitch * 0.677, 0.889, 2.635, 4, i)
            for j in range(8):
                f.wall(x + (j - 3.5) * pitch * 0.076, -0.279, 0.781, 0.025, 1.126, IRON)
        for j, z in enumerate((5.391, 9.284, 13.162)):
            width = pitch * 0.697
            if i in (1, n // 2, n - 2):
                splayed(f, x, width, z, 2.446, i + j)
            else:
                oriel(f, x, width, z, 2.446, 4, i + j)
            if j:
                ledge(f, x, z - 0.917, width + 0.164, 0.574, 0.118, DARK)
                for t in range(6):
                    u = x + width * (t - 2.5) / 6
                    f.b(u, -0.122, z - 0.879, width * 0.144, 0.108, 0.452, RED)
                    f.wall(u, -0.186, z - 0.819, width * 0.119, 0.35, BRICK)
                    f.bar(
                        (u - 0.159, -0.193, z - 0.667),
                        (u, -0.193, z - 0.481),
                        0.037,
                        RED,
                    )
                    f.bar(
                        (u, -0.193, z - 0.481),
                        (u + 0.159, -0.193, z - 0.667),
                        0.037,
                        RED,
                    )
        oriel(f, x, pitch * 0.572, 17.941, 1.846, 3, i + 2)
        for j in range(9):
            f.wall(x + (j - 4) * pitch * 0.091, -0.239, 16.46, 0.13, 0.157, ASHLAR)
    for j in range(1, n):
        carving(f, j * pitch)


def dormer(f, x):
    g = f.at(x, 0.689)
    # Slated sides and pitched caps cut into the rear slope.
    g.b(0, 0.964, 20.859, 1.473, 1.936, 1.922, SLATE)
    oriel(g, 0, 0.998, 21.228, 1.213, 2, 1)
    mesh.tri(
        g.p(-0.784, -0.187, 22.758),
        g.p(0.784, -0.187, 22.758),
        g.p(0, -0.187, 23.373),
        STONE,
        KEY,
    )
    for s in (-1, 1):
        g.plate(
            (0.828 * s, -0.261, 22.749),
            (0, -0.261, 23.441),
            (0, 2.15, 23.441),
            (0.828 * s, 2.15, 22.749),
            SLATE,
        )
        g.bar((0.848 * s, -0.254, 22.742), (0, -0.254, 23.452), 0.091, LEAD)


def tower():
    # The slight bevel at E–F locates the taller north-east corner. Eight
    # separately glazed sides, broached slate roof, lantern and staff.
    g = Frame(-1562.987, 204.257, pi / 8, KEY)

    def octagon(h, r):
        return [g.p(r * cos(j * pi / 4), r * sin(j * pi / 4), h) for j in range(8)]

    levels = [
        (20.697, 2.84),
        (21.104, 2.91),
        (21.223, 2.772),
        (23.598, 2.772),
        (23.814, 2.921),
        (23.991, 3.024),
        (24.185, 2.942),
        (24.324, 2.786),
        (25.144, 2.428),
        (27.276, 1.119),
        (27.581, 0.796),
        (27.688, 0.883),
        (27.807, 0.709),
        (28.799, 0.706),
        (28.952, 0.796),
        (29.226, 0.586),
        (29.483, 0.233),
        (29.622, 0.099),
    ]
    for j, ((z, a), (t, b)) in enumerate(pairwise(levels)):
        bottom = octagon(z, a)
        top = octagon(t, b)
        mesh.shell(
            bottom,
            top,
            [
                STONE,
                PALE,
                RED,
                STONE,
                PALE,
                ASHLAR,
                STONE,
                SLATE,
                SLATE,
                SLATE,
                LEAD,
                STONE,
                GLASS,
                LEAD,
                SLATE,
                SLATE,
                LEAD,
            ][j],
            KEY,
        )
        if j in (7, 8, 9, 12, 14, 15):
            for u, v in zip(bottom, top, strict=True):
                mesh.beam(
                    u, v, 0.08 if j != 12 else 0.112, LEAD if j != 12 else PALE, KEY
                )
    for j in range(8):
        h = g.at(0, 0, j * pi / 4 + pi / 8).at(0, -2.561)
        oriel(h, 0, 1.382, 21.542, 1.726, 2, j)
        ledge(h, 0.967, 21.221, 0.207, 2.339, 0.166, ASHLAR)
    mesh.shaft(*g.p(0, 0, 29.567), 2.554, 0.047, IRON, KEY, 8)
    mesh.shaft(*g.p(0, 0, 32.116), 0.119, 0.072, BRONZE, KEY, 8)


def old_ranges():
    brickwork(NORTH, N, 12, 4)
    brickwork(SIDE.at(36.739, 0), L - 36.739, 6, 2)
    g, w = face(F, E)
    for z, t, d in (
        (0.128, 0.541, 0.167),
        (3.583, 1.08, 0.19),
        (8.074, 0.24, 0.217),
        (11.918, 0.301, 0.209),
        (16.197, 0.857, 0.264),
        (20.673, 0.321, 0.226),
    ):
        ledge(g, w / 2, z, w, t, d, PALE)
    # A shallow hipped perimeter against the set-back flat roof.
    base = [B, C, D, E, F, JOIN]
    ridge = [
        (-1585.61, 185.748),
        (-1607.11, 185.675),
        (-1607.02, 204.239),
        (-1564.203, 203.731),
        (-1563.527, 203.102),
        (-1563.815, 183.321),
    ]
    mesh.shell([(*q, 20.911) for q in base], [(*q, 24.714) for q in ridge], SLATE, KEY)
    flat(sh.Polygon(ridge), 24.714, LEAD)
    for a, b in zip(base, ridge, strict=True):
        foot = tuple(0.958 * x + 0.042 * y for x, y in zip(a, b, strict=True))
        mesh.beam((*foot, 21.077), (*b, 24.742), 0.102, LEAD, KEY)
    for j in range(1, 12):
        dormer(NORTH, N * (j + 0.5) / 12)
    for j in range(5):
        dormer(SIDE, 36.739 + (L - 36.739) * (j + 0.5) / 6)
    tower()


def hedge(g, w, rng):
    # Evergreen shrubs and branching stems using the same leaf atlas as
    # the riverside gardens. The lower parapet remains visible between beds.
    g.b(0, 0, 24.683, w, 1.176, 0.442, GRAPHITE)
    g.b(0, 0, 25.121, w + 0.042, 1.228, 0.079, LEAD)
    g.flat(0, 0, 25.207, w - 0.118, 1.029, DARK)
    for i in range(int(w * 9)):
        p = g.p(
            rng.uniform(0.12 - w * 0.5, w * 0.5 - 0.12),
            rng.uniform(-0.389, 0.389),
            25.21,
        )
        h = rng.uniform(0.27, 0.641)
        for j in range(8):
            spray(
                p,
                i + j * 2.44,
                h * rng.uniform(0.52, 1.23),
                rng.uniform(0.52, 1.478),
                rng.random() * pi,
                KEY,
            )
    for j in range(int(w / 2.5)):
        x = w * ((j + 0.5) / int(w / 2.5) - 0.5)
        h = rng.uniform(1.557, 2.079)
        p = g.p(x, 0, 25.18)
        stem = g.p(x + 0.028, 0.034, 25.18 + h * 0.627)
        branch(p, stem, 0.041, 0.029, KEY)
        for n in range(8):
            angle = n * 2.373 + 0.842 * j
            radius = rng.uniform(0.334, 0.501)
            top = g.p(
                x + radius * cos(angle),
                radius * sin(angle),
                25.21 + h * (0.59 + n * 0.041),
            )
            branch(stem, top, 0.022, 0.012, KEY)
            for k in range(9):
                spray(
                    top,
                    angle + k * 2.472,
                    rng.uniform(0.227, 0.443),
                    rng.uniform(-0.14, 1.179),
                    rng.random() * pi,
                    KEY,
                )


def bench(g):
    for x in (-0.971, 0.971):
        g.b(x, 0, 24.703, 0.101, 0.531, 0.42, GRAPHITE)
    for j in range(6):
        g.b(0, (j - 2.5) * 0.118, 25.089, 2.468, 0.103, 0.079, WOOD)


def terrace():
    # A large elevated common terrace above the river offices, with glazed
    # balustrade, set-back winter garden, and low roof light over the atrium.
    f = RIVER
    rng = Random(24851)
    f.flat(14.43, 17.607, 24.683, 27.051, 34.491, PAVING)
    for y in (0.577, 11.511, 22.426, 34.731):
        f.flat(14.444, y, 24.691, 26.855, 0.136, GRANITE)
        f.flat(14.444, y + 0.143, 24.692, 26.855, 0.087, DRAIN)
    for x in (1.364, 26.943):
        f.flat(x, 17.525, 24.694, 0.148, 34.119, GRANITE)
    for g, w in ((f.at(0.217, 0.045), W - 0.274), (SIDE.at(0, 0.051), 36.687)):
        n = round(w / 1.311)
        for j in range(n):
            x = w * (j + 0.5) / n
            g.wall(x, 0, 24.982, w / n - 0.074, 0.891, 206)
            g.b(x - 0.5 * w / n, 0.044, 24.839, 0.037, 0.054, 1.066, ALUMINIUM)
        g.b(0.5 * w, 0, 25.871, w, 0.068, 0.062, ALUMINIUM)
    for x, y, w, ang in (
        (5.767, 1.662, 6.943, 0),
        (22.955, 1.662, 6.965, 0),
        (2.405, 8.238, 7.86, pi / 2),
        (26.196, 8.263, 7.691, pi / 2),
        (2.6, 21.332, 6.062, pi / 2),
        (26.141, 26.481, 8.17, pi / 2),
        (7.137, 17.649, 6.181, 0),
        (21.012, 17.629, 5.796, 0),
    ):
        hedge(f.at(x, y, ang), w, rng)
    for x, y, a in (
        (6.223, 3.079, pi),
        (22.971, 3.102, pi),
        (4.242, 8.537, pi / 2),
        (24.687, 8.537, -pi / 2),
        (7.134, 16.549, 0),
        (21.343, 16.513, 0),
        (24.781, 23.301, -pi / 2),
    ):
        bench(f.at(x, y, a))
    sky = f.at(9.207, 29.077)
    sky.b(0, 0, 24.658, 5.911, 11.672, 0.504, GRAPHITE)
    sky.b(0, 0, 25.159, 6.042, 11.767, 0.141, LEAD)
    for j in range(9):
        y = (j - 4) * 1.274
        for s in (-1, 1):
            sky.plate(
                (0, y - 0.611, 25.566),
                (s * 2.866, y - 0.611, 25.298),
                (s * 2.866, y + 0.611, 25.298),
                (0, y + 0.611, 25.566),
                GLASS,
            )
            sky.bar(
                (0, y - 0.632, 25.576), (s * 2.927, y - 0.632, 25.306), 0.078, ALUMINIUM
            )
    sky.b(0, 0, 25.53, 0.151, 11.572, 0.106, LEAD)
    sky.b(0, 0, 25.248, 5.755, 11.432, 0.076, GLASS)
    # The terrace path turns around the roof light and reaches the sixth
    # floor without a false glass storey above the full length of the front.
    f.b(19.241, 32.773, 24.672, 8.719, 8.356, 0.079, GRANITE)


def pavilion():
    g = Frame(-1574.936, 192.382, -0.011, KEY)
    g.b(0, 0, 24.621, 18.79, 17.982, 2.642, GRAPHITE)
    for j in range(4):
        f = g.at(0, 0, j * pi / 2)
        w, d = (18.79, 17.982) if not j % 2 else (17.982, 18.79)
        h = f.at(0, -0.5 * d)
        n = 13 if j % 2 == 0 else 12
        for i in range(n):
            x = w * ((i + 0.5) / n - 0.5)
            h.wall(
                x, -0.044, 24.783, w / n - 0.061, 2.277, GLASS if j or i % 3 else DIM
            )
            h.b(x - w / n * 0.5, -0.051, 24.725, 0.063, 0.141, 2.44, ALUMINIUM)
            if j == 0 and i in (6, 7):
                h.b(
                    x + (0.547 if i == 6 else -0.547),
                    -0.153,
                    25.563,
                    0.038,
                    0.046,
                    0.736,
                    LEAD,
                )
        h.b(0, -0.318, 27.094, w + 0.844, 0.815, 0.182, ALUMINIUM)
        h.b(0, -0.346, 27.061, w + 0.765, 0.437, 0.039, GRAPHITE)
    g.b(0, 0, 27.269, 20.258, 19.462, 0.194, LEAD)
    g.flat(0, 0, 27.471, 19.941, 19.184, SLATE)
    for i in range(14):
        g.b((i - 6.5) * 1.451, 0, 27.472, 0.042, 19.071, 0.039, LEAD)
    # The independent roof plant is lower than the lantern. Closely
    # louvred sides sit behind the slate slopes on Tallis Street.
    h = Frame(-1597.143, 193.564, -0.013, KEY)
    for x, w, t in ((-4.712, 7.974, 2.476), (4.187, 7.821, 2.887)):
        y = -0.762 if x > 0 else 0.361
        f = h.at(x, y)
        f.b(0, 0, 24.712, w, 14.775, t, GRAPHITE)
        f.b(0, 0, 24.709 + t, w + 0.158, 14.923, 0.116, LEAD)
        for j in range(4):
            g = f.at(0, 0, j * pi / 2)
            length, depth = (w, 14.775) if not j % 2 else (14.775, w)
            for n in range(13):
                g.wall(
                    0,
                    -depth * 0.5 - 0.034,
                    24.803 + n * (t - 0.208) / 13,
                    length - 0.032,
                    0.086,
                    LEAD,
                )
            for n in range(1, 9):
                g.b(
                    length * (n / 9 - 0.5),
                    -depth * 0.5 - 0.049,
                    24.739,
                    0.063,
                    0.086,
                    t - 0.029,
                    ALUMINIUM,
                )
        for i in range(5):
            f.b(0, 2.889 * (i - 2), 24.841 + t, w - 0.193, 0.041, 0.065, SLATE)


def run():
    envelope()
    modern()
    old_ranges()
    terrace()
    pavilion()
