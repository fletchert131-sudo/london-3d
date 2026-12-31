"""County of London Sessions Court, Newington Causeway.

The site frame follows the western corner of OSM footprint 1322567. Positive x leads
towards Harper Road. Façade frames run left to right from the pavement.
Dimensions are local approximations to the registered surface survey.
See Tests/CityAtlas.md for references and limits.
"""

from itertools import pairwise
from math import atan2, cos, dist, pi, sin, tau
from random import Random

import mesh
import shapely as sh
from fulham import Frame
from riverside import spray

F = Frame(-924.37, -1305.48, 0.7472236994837413, 60640)

STONE, PORTLAND, SOOT, BRICK = 171, 172, 173, 174
TRIM, PALE, WHITE, GREY = 203, 209, 222, 212
IRON, BLACK, COPPER, LEAD = 204, 205, 186, 229
GLASS, SHADE, OFFICE, SLATE = 207, 191, 235, 175
GLOW, WARM, GILT, OAK, RED = 214, 193, 217, 208, 196
FLAGS, KERB, GRID, SETTS, WHITE_LINE = 105, 106, 110, 111, 107

CAMERAS = [
    F.view("Inner London Crown Court", (58.27, 2.02, 3.51), (59.72, -32.32, 8.34), 46),
    F.view("Sessions House", (49.28, -14.25, 2.02), (59.71, -33.91, 6.63), 59),
    F.view("The carved entrance", (63.84, -24.71, 1.83), (59.96, -30.52, 3.71), 69),
    F.view("Harper Road", (111.01, -16.79, 2.39), (99.63, -38, 7.16), 63),
    F.view(
        "Newington Gardens skyline", (73.67, -139.72, 49.06), (59.93, -55.37, 10.48), 47
    ),
    F.view("The courtroom roofs", (22.79, -104.89, 46.17), (57.69, -57.14, 10.33), 53),
    F.view("Avonmouth Street", (-7.16, -44.87, 2.25), (6.06, -21.07, 5.19), 60),
    F.view("Newington Causeway", (8.41, 16.24, 4.78), (19.72, -4.54, 6.34), 53),
    F.view("Harper Road panels", (106.575, -64.2, 2.45), (94.32, -67.133, 3.277), 57),
    F.view("The west wing", (38.89, -11.12, 2.09), (28.07, -18.4, 4.28), 64),
    F.view(
        "The stone pavilions", (43.442, 10.677, 18.663), (61.119, -36.914, 8.416), 39
    ),
    F.view(
        "The courtrooms from the gardens",
        (53.591, -108.234, 3.319),
        (57.428, -92.381, 6.791),
        57,
    ),
    F.view("Courthouse from Harper Road", (130.63, 18.25, 44.58), (67, -57, 6.13), 51),
]

# One polygon in the extract includes the later courtrooms, connector,
# low western store and rear wings. Preserve both mapped light wells.
MAIN = [
    (0, 0),
    (0, -51.69),
    (23.33, -51.75),
    (22.78, -69.13),
    (32.46, -70.01),
    (32.46, -95),
    (82.57, -95.11),
    (82.56, -74.01),
    (100.38, -74.05),
    (100.39, -22.88),
    (88, -22.85),
    (88, -32.94),
    (29.35, -32.81),
    (29.35, -0.07),
]
COURTS = [
    [(73.75, -37.76), (89.9, -37.91), (89.86, -44.9), (73.7, -44.75)],
    [(82.94, -51.59), (89.92, -51.65), (89.87, -59.43), (82.89, -59.37)],
]
SITE = sh.Polygon(MAIN, COURTS)


def link(a, b, k):
    return F.at(
        (a[0] + b[0]) * 0.5,
        (a[1] + b[1]) * 0.5,
        atan2(b[1] - a[1], b[0] - a[0]),
        index=k,
    ), dist(a, b)


def components(p):
    return (part for part in sh.get_parts(p) if part.area > 0.004)


def surface(p, z, m, k):
    for part in components(p):
        rings = [
            [F.p(*q, z) for q in list(r.coords)[:-1]]
            for r in (part.exterior, *part.interiors)
        ]
        mesh.cap(rings, m, F.k + k)


def block(p, z, top, m, roof, k):
    for part in components(p):
        for r in (part.exterior, *part.interiors):
            xy = list(r.coords)[:-1]
            mesh.shell([F.p(*q, z) for q in xy], [F.p(*q, top) for q in xy], m, F.k + k)
    surface(p, top, roof, k)


def low(f, x, z, w, h, d, m=PORTLAND):
    # Strips always meet the reveal plane. Omit their hidden back face.
    l, r = x - w / 2, x + w / 2
    f.wall(x, -d, z, w, h, m)
    f.flat(x, -d / 2, z, w, d, SOOT if h > 0.13 else m)
    f.flat(x, -d / 2, z + h, w, d, m)
    for u in (l, r):
        f.plate((u, 0, z), (u, -d, z), (u, -d, z + h), (u, 0, z + h), m)


def fan(f, x, y, z, r, mat, n=20):
    pts = [
        f.p(x + r * cos(t * pi / n), y, z + r * sin(t * pi / n)) for t in range(n + 1)
    ]
    for a, b in pairwise(pts):
        mesh.tri(f.p(x, y, z), a, b, mat, f.k)


def arch(f, x, z, r, R, d, mat, n=21, sweep=pi, keys=False):
    # Radial stones have a real reveal. Set the key proud of its neighbours.
    for j in range(n):
        k = 1 if keys and j == n // 2 else 0
        start = (pi - sweep) * 0.5
        a = start + j * sweep / n
        b = a + sweep / n
        if keys:
            a += 0.0031
            b -= 0.0031
        t = d + 0.094 * k
        edge = R + 0.166 * k

        def section(theta, y, rr, z=z):
            return (x + rr * cos(theta), y, z + rr * sin(theta))

        c = section(a, -t, r)
        e = section(a, -t, edge)
        q = section(b, -t, r)
        s = section(b, -t, edge)
        f.plate(c, e, s, q, mat if not k else WHITE)
        f.plate(c, q, section(b, 0, r), section(a, 0, r), STONE)
        f.plate(e, s, section(b, 0, edge), section(a, 0, edge), mat)
        if k:
            f.plate(c, e, section(a, 0, edge), section(a, 0, r), mat)
            f.plate(q, s, section(b, 0, edge), section(b, 0, r), mat)


def sash(f, x, z, w, h, bays, rows, arched, seed):
    # Recessed masonry surrounds with paired meeting rails. The ashlar
    # projects further than the opening frame throughout.
    m = (SHADE, GLASS, GLASS, OFFICE, SHADE, GLASS, GLASS)[seed % 7]
    f.wall(x, -0.019, z - 0.04, w + 0.12, h + 0.06, BLACK)
    f.wall(x, -0.043, z, w, h, m)
    for side in (-1, 1):
        f.wall(x + side * (w * 0.5 - 0.037), -0.089, z, 0.086, h, IRON)
        low(f, x + side * (w * 0.5 + 0.087), z - 0.03, 0.184, h + 0.069, 0.181, TRIM)
        f.wall(x + side * (w / 2 + 0.087), -0.195, z, 0.053, h, PORTLAND)
    for j in range(1, bays):
        u = x + w * (j / bays - 0.5)
        f.wall(u, -0.083, z, 0.025 if j % 2 else 0.054, h, IRON)
    for j in range(rows + 1):
        f.wall(
            x,
            -0.097,
            z + h * j / rows - 0.016,
            w,
            0.067 if j == rows // 2 else 0.032,
            IRON,
        )
    low(f, x, z - 0.171, w + 0.561, 0.156, 0.312)
    if arched:
        fan(f, x, -0.058, z + h, w * 0.5, m)
        arch(f, x, z + h, w / 2, w * 0.5 + 0.186, 0.179, TRIM)
        for a in range(1, 6):
            t = pi * a / 6
            f.bar(
                (x, -0.102, z + h),
                (x + w * 0.5 * cos(t), -0.102, z + h + w * 0.5 * sin(t)),
                0.029,
                IRON,
            )
        arch(f.at(0, -0.093), x, z + h, w * 0.19, w * 0.19 + 0.039, 0.036, IRON, 12)
    else:
        low(f, x, z + h, w + 0.344, 0.132, 0.17, TRIM)


def bracket(f, x, z, d=0.494):
    low(f, x, z, 0.254, 0.162, d - 0.143, TRIM)
    low(f, x, z + 0.162, 0.292, 0.193, d - 0.066, PORTLAND)
    low(f, x, z + 0.355, 0.342, 0.093, d, WHITE)


def pediment(f, x, z, w):
    low(f, x, z, w, 0.109, 0.446, TRIM)
    low(f, x, z + 0.109, w + 0.192, 0.105, 0.508, PORTLAND)
    for s in (-1, 1):
        bracket(f, x + s * (w * 0.5 - 0.39), z - 0.45)
    radius = w * 0.749
    sweep = 1.41
    base = z + 0.21 - radius * cos(sweep * 0.5)
    for j in range(18):
        a = pi * 0.5 - sweep * 0.5 + j * sweep / 18
        b = a + sweep / 18
        mesh.tri(
            f.p(x, -0.273, z + 0.177),
            f.p(x + radius * cos(a), -0.273, base + radius * sin(a)),
            f.p(x + radius * cos(b), -0.273, base + radius * sin(b)),
            STONE,
            f.k,
        )
    arch(f, x, base, radius - 0.031, radius + 0.077, 0.448, TRIM, 18, sweep)
    arch(f, x, base, radius + 0.077, radius + 0.161, 0.561, PORTLAND, 18, sweep + 0.043)


def stone_band(f, w, attic=True):
    for z, t, d, m in (
        (0.102, 0.427, 0.184, SOOT),
        (0.534, 0.143, 0.208, STONE),
        (4.213, 0.173, 0.222, STONE),
        (4.386, 0.317, 0.286, TRIM),
        (4.703, 0.149, 0.409, PORTLAND),
        (4.852, 0.071, 0.249, GREY),
    ):
        low(f, 0, z, w, t, d, m)
    if not attic:
        return
    for z, t, d, m in (
        (9.826, 0.109, 0.204, TRIM),
        (9.935, 0.153, 0.346, PORTLAND),
        (10.088, 0.082, 0.217, STONE),
        (12.729, 0.241, 0.138, TRIM),
        (12.97, 0.081, 0.329, STONE),
        (13.051, 0.294, 0.466, PALE),
        (13.345, 0.162, 0.557, PORTLAND),
        (13.507, 0.186, 0.25, SOOT),
    ):
        low(f, 0, z, w, t, d, m)
    n = round(w / 0.504)
    for j in range(n):
        f.wall(w * ((j + 0.5) / n - 0.5), -0.236, 12.802, 0.142, 0.158, PORTLAND)
    for s in (-1, 1):
        for j in range(16):
            width = 0.502 if j % 2 else 0.774
            low(
                f,
                s * (w * 0.5 - width * 0.5),
                4.971 + j * 0.482,
                width,
                0.457,
                0.164,
                PORTLAND,
            )


def rusticated(f, w):
    for j in range(8):
        z = 0.7 + j * 0.437
        # Deep horizontal rebates leave the ashlar joints visible at street level.
        f.wall(0, -0.016, z, w, 0.026, SOOT)
        count = round(w / 1.186)
        for i in range(count):
            u = w * ((i + 0.32 + 0.5 * (j % 2)) / count - 0.5)
            f.wall(u, -0.017, z + 0.028, 0.018, 0.409, GREY)


def bay(f, x, j, special=False, ground=True):
    if ground:
        sash(f, x, 1.108, 1.767, 2.371, 4, 5, False, 3 * j)
        low(f, x, 3.636, 2.251, 0.176, 0.24, PORTLAND)
        low(f, x, 3.579, 0.316, 0.453, 0.307, TRIM)
        for i in range(6):
            f.wall(x + (i - 2.5) * 0.282, -0.149, 1.038, 0.031, 2.471, IRON)
    sash(f, x, 5.455, 1.822, 2.363, 4, 6, True, j + 1)
    if special:
        pediment(f, x, 8.959, 3.074)
    else:
        for s in (-1, 1):
            bracket(f, x + 1.018 * s, 8.756, 0.381)
        low(f, x, 9.212, 2.676, 0.185, 0.408, TRIM)
        low(f, x, 9.397, 2.863, 0.095, 0.446, PORTLAND)
    sash(f, x, 10.778, 1.411, 1.386, 3, 3, False, j + 3)


def wall_lamp(f, x, z):
    f.b(x, -0.344, z, 0.186, 0.511, 0.122, BLACK)
    for h, w, t in (
        (0, 0.229, 0.104),
        (0.104, 0.29, 0.061),
        (0.637, 0.33, 0.081),
        (0.718, 0.221, 0.087),
    ):
        f.b(x, -0.526, z + h, w, w, t, IRON)
    f.b(x, -0.525, z + 0.165, 0.248, 0.24, 0.47, WARM)
    for s in (-1, 1):
        f.b(x + 0.112 * s, -0.635, z + 0.155, 0.023, 0.024, 0.497, IRON)
    mesh.shaft(*f.p(x, -0.526, z + 0.804), 0.126, 0.044, IRON, f.k, 6)


def crest(f, y, z):
    # Small relief of a quartered shield, wreath and crown below the main pediment.
    g = f.at(0, y)
    panel = [
        (-0.51, 0.89),
        (0.51, 0.89),
        (0.471, 0.268),
        (0.332, 0.106),
        (0, -0.117),
        (-0.332, 0.106),
        (-0.471, 0.268),
    ]
    for a, b in pairwise(panel + panel[:1]):
        mesh.tri(
            g.p(0, -0.188, z + 0.49),
            g.p(a[0], -0.096, z + a[1]),
            g.p(b[0], -0.096, z + b[1]),
            GREY,
            g.k,
        )
        g.bar((a[0], -0.116, z + a[1]), (b[0], -0.116, z + b[1]), 0.054, PORTLAND)
    g.wall(0, -0.196, z + 0.377, 0.87, 0.088, TRIM)
    g.wall(0, -0.197, z, 0.081, 0.801, PORTLAND)
    for s in (-1, 1):
        for i in range(8):
            t = (i - 3.75) * 0.26
            x = s * (0.536 + 0.331 * cos(t))
            g.b(x, -0.064, z + 0.481 + 0.628 * sin(t), 0.166, 0.191, 0.122, TRIM)
            g.bar(
                (x, -0.168, z + 0.482 + 0.628 * sin(t)),
                (x + 0.168 * s, -0.168, z + 0.624 + 0.628 * sin(t)),
                0.058,
                PORTLAND,
            )
    g.b(0, -0.082, z + 0.93, 0.717, 0.152, 0.127, TRIM)
    for j in range(-2, 3):
        g.b(
            0.151 * j,
            -0.084,
            z + 1.027,
            0.084,
            0.149,
            0.105 + 0.081 * (1 - j % 2),
            PORTLAND,
        )


def door(f):
    # Pivoting timber leaves in an arched stone surround at the head
    # of the steps. Door, fanlight and deeper vestibule have separate planes.
    for i in range(4):
        t = 0.138 + i * 0.118
        f.b(0, -1.934 + 0.393 * i, 0.08, 6.44 - 0.69 * i, 0.412, t + 0.039, GREY)
        f.flat(0, -2.122 + 0.393 * i, t + 0.121, 6.44 - 0.69 * i, 0.044, WHITE)
    for s in (-1, 1):
        f.b(2.91 * s, -1.181, 0.124, 0.48, 1.947, 0.766, STONE)
        f.b(2.91 * s, -1.181, 0.892, 0.573, 2.039, 0.103, PORTLAND)
        f.bar((1.711 * s, -2.047, 1.143), (1.711 * s, -0.412, 1.597), 0.051, IRON)
        for y, h in ((-2.047, 0.954), (-0.602, 1.017)):
            f.b(s * 1.711, y, 0.166 if y < -1 else 0.5, 0.041, 0.045, h + 0.028, IRON)
    f.b(0, -0.284, 0.08, 4.37, 0.56, 0.532, GREY)
    f.wall(0, -0.021, 0.61, 3.268, 2.492, BLACK)
    fan(f, 0, -0.041, 3.017, 1.563, SHADE)
    for j in range(1, 10):
        t = j * pi / 10
        f.bar(
            (0, -0.111, 3.017),
            (1.54 * cos(t), -0.111, 3.017 + 1.54 * sin(t)),
            0.049,
            IRON,
        )
    for r in (0.651, 1.094):
        arch(f.at(0, -0.079), 0, 3.017, r, r + 0.053, 0.058, IRON, 19)
    for s in (-1, 1):
        g = f.at(s * 0.741, -0.134)
        g.b(0, 0, 0.609, 1.416, 0.135, 2.344, COPPER)
        for j in range(2):
            x = (j - 0.5) * 0.623
            g.wall(x, -0.081, 0.794, 0.524, 0.546, OAK)
            g.wall(x, -0.079, 1.479, 0.537, 1.28, GLASS)
            g.wall(x, -0.088, 2.122, 0.523, 0.062, IRON)
            for t in (-1, 1):
                g.wall(x + t * 0.248, -0.106, 0.789, 0.043, 1.97, IRON)
        g.b(-s * 0.477, -0.118, 1.142, 0.046, 0.078, 0.613, GILT)
        low(f, s * 1.749, 0.575, 0.471, 2.443, 0.513)
        for j in range(5):
            low(f, s * 1.749, 0.649 + j * 0.461, 0.514, 0.42, 0.552, TRIM)
        low(f, s * 1.786, 2.902, 0.691, 0.187, 0.632, WHITE)
        low(f, s * 2.49, 0.573, 0.433, 3.642, 0.42, STONE)
        low(f, s * 2.49, 0.667, 0.571, 0.296, 0.611)
        for j in range(7):
            low(f, s * 2.49, 1.015 + j * 0.447, 0.463, 0.414, 0.527, PORTLAND)
        low(f, s * 2.49, 4.133, 0.676, 0.214, 0.683)
        wall_lamp(f, 3.37 * s, 2.237)
        g = f.at(s * 4.136, -0.064)
        g.b(0, 0, 1.438, 1.235, 0.142, 0.717, COPPER)
        g.sign("INNER LONDON", 0, -0.084, 1.828, 0.983, 0.112, GILT)
        g.sign("CROWN COURT", 0, -0.085, 1.593, 0.982, 0.127, GILT)
    arch(f, 0, 3.017, 1.518, 1.657, 0.616, PORTLAND, 27)
    arch(f, 0, 3.017, 1.663, 2.107, 0.528, TRIM, 17, keys=True)
    f.b(0, -0.17, 4.896, 6.42, 0.603, 0.287, TRIM)
    low(f, 0, 5.031, 6.65, 0.241, 0.681, TRIM)
    low(f, 0, 5.271, 6.936, 0.128, 0.832, PORTLAND)
    mesh.tri(
        f.p(-3.46, -0.369, 5.391),
        f.p(3.46, -0.369, 5.391),
        f.p(0, -0.369, 6.948),
        STONE,
        f.k,
    )
    for side in (-1, 1):
        f.plate(
            (0, -0.366, 6.948),
            (3.46 * side, -0.366, 5.391),
            (3.46 * side, 0.12, 5.391),
            (0, 0.12, 6.948),
            STONE,
        )
        for h, w, d in (
            (0.0, 0.12, 0.566),
            (0.143, 0.123, 0.613),
            (0.264, 0.081, 0.715),
        ):
            f.bar((side * 3.623, -d, 5.323 + h), (0, -d, 6.951 + h), w, PORTLAND)
    crest(f, -0.394, 5.59)


def hip(g, w, d, z, t, shorten):
    # Lead rolls, ridge cappings, alternate slate courses and mitred hips.
    a = w * 0.5
    b = d * 0.5
    r = a - shorten
    for s in (-1, 1):
        end = (s * r, 0, t)
        mesh.tri(g.p(s * a, -b, z), g.p(s * a, b, z), g.p(*end), SLATE, g.k)
        g.plate((-a, b * s, z), (a, b * s, z), (r, 0, t), (-r, 0, t), SLATE)
        for side in (-1, 1):
            g.bar((s * a, side * b, z), end, 0.121, LEAD)
        for j in range(1, 13):
            u = j / 13
            h = z + (t - z) * u + 0.012
            p = a - shorten * u
            q = b * (1 - u)
            g.bar((-p, s * q, h), (p, s * q, h), 0.031, LEAD)
            g.bar((s * p, -q, h), (s * p, q, h), 0.031, LEAD)
        for i in (-2, -1, 0, 1, 2):
            x = r * i * 0.448
            g.bar((x, s * b, z), (x, 0, t), 0.063, LEAD)
    g.b(0, 0, t - 0.08, r * 2 + 0.203, 0.224, 0.202, LEAD)


def flue(g, x, y, z, h, n=3):
    w = n * 0.47 + 0.061
    g.b(x, y, z, w, 0.899, h, TRIM)
    for w2, d, z2, t in (
        (0.31, 1.26, h - 0.383, 0.123),
        (0.11, 1.144, h - 0.25, 0.251),
        (0.426, 1.33, h, 0.171),
    ):
        g.b(x, y, z + z2, w + w2, d, t, STONE)
    for j in range(n):
        u = x + 0.47 * (j - 0.5 * (n - 1))
        for a, b, r, m in (
            (0.17, 0.63, 0.171, BRICK),
            (0.656, 0.096, 0.197, RED),
            (0.804, 0.011, 0.132, BLACK),
        ):
            mesh.shaft(*g.p(u, y, z + h + a), b, r, m, g.k, 9)


def facade(f, w, n, ornate=False):
    stone_band(f, w)
    rusticated(f, w)
    for j in range(n):
        x = w * ((j + 0.5) / n - 0.5)
        bay(f, x, j, ornate and j == n // 2)
    for s in (-1, 1):
        x = s * (w * 0.5 - 0.756)
        f.b(x, -0.272, 0.657, 0.082, 0.116, 12.44, LEAD)
        for i in range(7):
            f.b(x, -0.24, 1.39 + 1.737 * i, 0.139, 0.251, 0.065, IRON)


def loggia(f, w):
    # The main public entrance sits in the much lower infilled link.
    rusticated(f, w)
    for s in (-1, 1):
        side = w * 0.5 - 3.031
        stone_band(f.at(s * (3.031 + side * 0.5), 0), side, False)
        for j, u in enumerate((5.981, 9.472)):
            x = s * u
            sash(f, x, 1.044, 1.714, 1.757, 4, 4, True, j)
            arch(f, x, 2.801, 1.034, 1.28, 0.311, PORTLAND, 11, keys=True)
            for k in range(5):
                f.wall(x + (k - 2) * 0.293, -0.146, 1, 0.038, 1.837, IRON)
        f.b(s * 7.322, -0.114, 4.937, 7.081, 0.403, 0.186, PORTLAND)
        f.b(s * 7.322, -0.114, 5.728, 7.081, 0.319, 0.104, PORTLAND)
        for j in range(18):
            x = s * (3.98 + j * 0.391)
            f.b(x, -0.117, 5.114, 0.122, 0.176, 0.621, TRIM)
            f.b(x, -0.117, 5.211, 0.194, 0.21, 0.131, PORTLAND)
            f.b(x, -0.117, 5.583, 0.183, 0.224, 0.127, PORTLAND)
        for j in range(3):
            x = s * (3.728 + j * 3.681)
            f.b(x, -0.071, 4.896, 0.46, 0.63, 0.94, TRIM)
            f.b(x, -0.071, 5.832, 0.531, 0.74, 0.119, PORTLAND)
    door(f)


def riley():
    # The daylight wells and splayed connection to the 1950s wing are
    # retained. The surveyed terminal pavilions project beyond the GIS line.
    rect = sh.box
    p = sh.union_all(
        [
            rect(36.15, -46.69, 73.68, -35.10),
            rect(36.15, -35.10, 48.63, -29.62),
            rect(71.21, -37.71, 90.17, -29.62),
            rect(88.02, -29.62, 100.38, -22.88),
            rect(90.09, -62, 100.38, -29.62),
        ]
    )
    block(p, 0, 13.591, STONE, LEAD, 0)
    block(rect(48.63, -35.10, 71.21, -31.08), 0.019, 4.93, STONE, LEAD, 1)
    g = F.at(59.92, -35.10, pi)
    stone_band(g, 22.58)
    for j in range(-2, 3):
        bay(g, 4.368 * j, j + 4, j == 0, False)
    loggia(F.at(59.92, -31.08, pi, 1), 22.58)
    for x, u in ((42.39, 12.48), (77.535, 12.65)):
        facade(F.at(x, -29.62, pi), u, 3, True)
    facade(F.at(36.15, -38.155, -pi / 2), 17.07, 4)
    for x, t in ((71.21, -pi / 2), (48.63, pi / 2)):
        g = F.at(x, -32.36, t)
        stone_band(g, 5.476)
        bay(g, 0, 1, False, False)
    g = F.at(85.94, -29.62, pi)
    stone_band(g, 4.121)
    rusticated(g, 4.121)
    sash(g, 0, 5.811, 1.633, 2.636, 4, 5, False, 2)
    sash(g, 0, 10.778, 1.411, 1.386, 3, 3, False, 5)
    facade(F.at(94.2, -22.88, pi, 2), 12.36, 3, True)
    facade(F.at(88.02, -26.25, -pi / 2, 2), 6.74, 1)
    g = F.at(100.38, -42.44, pi / 2, 2)
    stone_band(g, 39.12)
    rusticated(g, 39.12)
    for i in range(-4, 5):
        bay(g, 4.29 * i, i + 4, i == 0)
    for s in (-1, 1):
        for dist_x in (6.54, 12.692, 18.721):
            g.b(s * dist_x, -0.216, 0.972, 0.108, 0.152, 12.041, LEAD)
            for j in range(7):
                g.b(s * dist_x, -0.231, 1.471 + 1.717 * j, 0.164, 0.207, 0.082, IRON)
    # Glazed secondary elevations, overlooking the wells and courtroom block.
    for a, b, n in (
        ((36.15, -46.69), (73.68, -46.69), 10),
        ((73.68, -37.71), (90.09, -37.71), 5),
        ((90.09, -37.71), (90.09, -62), 7),
    ):
        g, w = link(a, b, 2)
        low(g, 0, 13.134, w, 0.363, 0.394)
        for j in range(n):
            x = w * ((j + 0.5) / n - 0.5)
            sash(g, x, 10.765, 1.375, 1.456, 3, 3, False, 2 * j)
            sash(g, x, 7.608, 1.375, 1.713, 3, 3, False, 2 * j + 1)
    hip(F.at(42.39, -38.149, pi / 2), 17.724, 13.041, 13.574, 17.31, 4.893)
    hip(F.at(59.92, -40.961), 27.947, 12.147, 13.611, 19.706, 5.229)
    hip(F.at(81.27, -33.68), 20.67, 8.571, 13.601, 17.056, 3.611)
    hip(F.at(95.236, -42.421, pi / 2, 2), 31.03, 10.856, 13.607, 19.615, 5.376)
    hip(F.at(94.2, -27.238, 0, 2), 12.946, 9.24, 13.59, 17.37, 4.155)
    hip(F.at(95.203, -56.368, pi / 2, 2), 11.804, 10.854, 13.591, 17.15, 4.116)
    for x, y, z, t in (
        (46.032, -34.773, 13.281, 4.1),
        (73.48, -33.218, 13.1, 4),
        (51.249, -44.568, 13.277, 5.44),
        (68.582, -44.59, 13.277, 5.44),
        (92.533, -28.693, 13.31, 4.51),
        (95.84, -54.966, 13.587, 4.911),
    ):
        flue(F, x, y, z, t)


def lantern(f):
    # A shallow lead dome over a square drum, and a separate daylight
    # lantern. Diocletian windows let light into each of the original courts.
    f.b(0, 0, 7.371, 15.803, 15.803, 2.494, STONE)
    f.b(0, 0, 9.71, 16.172, 16.172, 0.27, PORTLAND)
    f.b(0, 0, 9.98, 14.29, 14.29, 2.97, TRIM)
    f.b(0, 0, 12.681, 14.791, 14.791, 0.35, STONE)
    for i in range(4):
        g = f.at(0, 0, i * pi * 0.5).at(0, -7.145)
        low(g, 0, 10.013, 14.43, 0.122, 0.194, STONE)
        for x in (-5.041, 0, 5.041):
            fan(g, x, -0.06, 10.42, 1.823, GLASS)
            arch(g, x, 10.42, 1.815, 2.061, 0.282, PORTLAND, 17)
            for s in (-1, 1):
                low(g, x + s * 0.608, 10.41, 0.109, 1.721, 0.183, IRON)
            low(g, x, 10.239, 4.318, 0.183, 0.391, STONE)
    n = 28

    def ring(h, r):
        return [f.p(r * cos(j * tau / n), r * sin(j * tau / n), h) for j in range(n)]

    levels = [
        (13.029, 6.942),
        (13.891, 6.533),
        (14.571, 5.427),
        (15.181, 3.772),
        (15.426, 1.391),
    ]
    for (z, a), (t, b) in pairwise(levels):
        mesh.shell(ring(z, a), ring(t, b), SLATE, f.k)
        for j in range(n):
            u = cos(j * tau / n)
            v = sin(j * tau / n)
            f.bar((u * a, v * a, z), (u * b, v * b, t), 0.074, LEAD)
    for z, r, h, m in (
        (15.38, 1.52, 0.232, LEAD),
        (15.611, 1.256, 0.477, SHADE),
        (16.088, 1.45, 0.184, LEAD),
    ):
        mesh.shaft(*f.p(0, 0, z), h, r, m, f.k, 12)
    for j in range(12):
        f.b(
            1.227 * cos(j * tau / 12),
            1.227 * sin(j * tau / 12),
            15.584,
            0.122,
            0.122,
            0.539,
            IRON,
        )


def screen(g, x, w, z, h, n, j):
    # Deep metal framing, intermediate lights and alternating opaque reveals.
    g.wall(x, -0.018, z, w, h, BLACK)
    for i in range(n):
        u = x + w * ((i + 0.5) / n - 0.5)
        g.wall(
            u,
            -0.04,
            z + 0.054,
            w / n - 0.097,
            h - 0.108,
            (GLASS, SHADE, OFFICE, SHADE, GLASS)[(j + i) % 5],
        )
        g.wall(u, -0.059, z + h * 0.741, w / n - 0.052, 0.067, IRON)
        if i:
            g.wall(u - 0.5 * w / n, -0.08, z, 0.049, h, LEAD)
    low(g, x, z - 0.14, w + 0.221, 0.136, 0.217, SOOT)
    low(g, x, z + h, w + 0.183, 0.16, 0.204, TRIM)
    for s in (-1, 1):
        low(g, x + s * (w * 0.5 + 0.061), z, 0.127, h, 0.161, TRIM)


def lobby(g, w):
    g.wall(0, -0.019, 0.12, w, 3.002, IRON)
    for j in range(4):
        x = w * ((j + 0.5) * 0.25 - 0.5)
        g.wall(x, -0.061, 0.32, w * 0.25 - 0.146, 2.114, GLASS)
        g.wall(x, -0.071, 2.531, w * 0.25 - 0.126, 0.486, SHADE)
        g.wall(x, -0.093, 0.836, w * 0.25 - 0.125, 0.043, LEAD)
    for s in (-1, 1):
        g.b(s * 0.219, -0.154, 0.934, 0.043, 0.117, 0.783, COPPER)
        low(g, s * (w * 0.5 + 0.088), 0.126, 0.23, 3.038, 0.312, TRIM)
        wall_lamp(g, s * (w * 0.5 + 0.403), 2.143)
    low(g, 0, 3.12, w + 1.386, 0.249, 1.711, TRIM)
    low(g, 0, 3.364, w + 1.424, 0.107, 1.772, LEAD)
    g.b(0, -0.751, 0.064, w + 0.554, 1.785, 0.09, KERB)


def panel(g, s):
    # A small standing relief in three planes on either side of the door.
    # The relief is an abstraction and does not attempt to copy the sculpture.
    g.b(0, -0.083, 0.817, 1.762, 0.217, 3.361, STONE)
    g.wall(0, -0.198, 1.02, 1.424, 2.924, GREY)
    g.b(0.067 * s, -0.243, 3.327, 0.335, 0.19, 0.438, PORTLAND)
    g.b(-0.037 * s, -0.247, 2.482, 0.672, 0.203, 0.782, TRIM)
    for a in (-1, 1):
        g.bar((0.153 * a, -0.296, 2.666), (0.339 * a, -0.296, 1.296), 0.27, TRIM)
        g.bar(
            (0.292 * a, -0.303, 3.166),
            (0.537 * a, -0.303, 2.67 + 0.181 * a * s),
            0.153,
            PORTLAND,
        )
        g.bar(
            (0.537 * a, -0.303, 2.67 + 0.181 * a * s),
            (0.084 * a, -0.384, 2.433),
            0.14,
            PORTLAND,
        )
    for j in range(5):
        g.b(-0.32 + 0.16 * j, -0.374, 1.58, 0.076, 0.051, 0.953, PORTLAND)
    g.b(0, -0.269, 1.144, 1.131, 0.311, 0.167, PORTLAND)


def later():
    # The 1954-58 courtrooms and infill step down towards Newington Gardens.
    # Cut the real courts out of the lower structure, including the walkway
    # connecting them on the Harper Road side.
    lower = SITE.intersection(sh.box(32.46, -92.86, 90.08, -37.71)).difference(
        sh.box(82.56, -74.1, 90.09, -62.002)
    )
    block(
        sh.remove_repeated_points(lower, tolerance=0.001), 0.056, 7.476, BRICK, SOOT, 3
    )
    block(sh.box(29.35, -45.81, 36.149, -32.94), 0, 10.911, TRIM, SOOT, 3)
    block(sh.box(32.48, -46.69, 36.15, -45.811), 0.05, 8.071, BRICK, LEAD, 3)
    # This short link closes the path from Newington Causeway. The doors
    # sit in the plane of the wall, preserving the full approach width.
    g = F.at(32.749, -32.94, pi, 3)
    for z, h, d in (
        (3.201, 0.213, 0.287),
        (6.729, 0.177, 0.229),
        (10.631, 0.318, 0.211),
    ):
        low(g, 0, z, 6.794, h, d, PORTLAND)
    for j in range(2):
        screen(g, 0, 5.627, 4.223 + 3.584 * j, 1.888, 6, j)
    g.wall(-1.742, -0.048, 0.103, 2.767, 2.912, BLACK)
    for s in (-1, 1):
        x = -1.742 + 0.671 * s
        g.wall(x, -0.069, 0.376, 1.234, 1.924, GLASS)
        g.wall(x, -0.076, 2.412, 1.231, 0.49, SHADE)
        g.wall(x - 0.396 * s, -0.096, 0.893, 0.053, 0.622, LEAD)
    screen(g, 1.662, 2.162, 1.158, 1.498, 3, 1)
    for poly in COURTS:
        surface(sh.Polygon(poly), 0.116, SETTS, 3)
    for x in (42.073, 74.744):
        lantern(F.at(x, -58.79, 0, 3))
    g = F.at(58.391, -56.748, 0, 3)
    g.b(0, 0, 7.448, 16.662, 18.69, 1.782, STONE)
    g.b(0, 1.651, 9.219, 11.926, 9.637, 0.591, LEAD)
    for i in range(8):
        g.b((i - 3.5) * 1.462, 1.651, 9.812, 1.33, 9.126, 0.076, SHADE)
    for x in (48.152, 71.692):
        g = F.at(x, -80.33, 0, 4)
        g.b(0, 0, 7.47, 14.987, 16.618, 2.47, TRIM)
        g.b(0, 0, 9.924, 12.913, 14.344, 1.848, BRICK)
        g.b(0, 0, 11.739, 13.48, 14.824, 0.249, PORTLAND)
        g.flat(0, 0, 11.998, 12.982, 14.353, LEAD)
        for j in range(4):
            f = g.at(0, 0, j * pi / 2)
            screen(
                f.at(0, -(6.4565 if j % 2 else 7.172)), 0, 10.19, 10.259, 1.193, 9, j
            )
            f.b(
                0,
                -(7.49 if j % 2 else 8.302),
                9.701,
                16.663 if j % 2 else 14.98,
                0.288,
                0.256,
                STONE,
            )
        for j in range(10):
            g.b((j - 4.5) * 1.325, 0, 12.001, 0.066, 14.366, 0.062, SOOT)
    g = F.at(59.846, -80.01, 0, 4)
    g.b(0, 0, 7.459, 5.251, 23.81, 2.651, BRICK)
    g.b(0, 0, 10.107, 5.749, 24.16, 0.293, TRIM)
    for j in range(11):
        g.b(0, (j - 5) * 2.147, 10.387, 4.951, 1.899, 0.077, LEAD)
    # The principal street side of the later extension, with a separate porch.
    block(sh.box(82.572, -72.316, 94.377, -62.003), 0.064, 6.758, BRICK, LEAD, 4)
    g = F.at(94.377, -67.161, pi / 2, 4)
    for z, t, d, m in (
        (0.09, 0.51, 0.118, SOOT),
        (4.45, 0.189, 0.194, STONE),
        (6.53, 0.357, 0.361, TRIM),
    ):
        low(g, 0, z, 10.316, t, d, m)
    lobby(g, 3.753)
    for s in (-1, 1):
        panel(g.at(3.649 * s, 0), s)
        low(g, 4.911 * s, 0.521, 0.281, 5.989, 0.188, PORTLAND)
    screen(g, 0, 9.443, 4.833, 1.38, 10, 6)
    for a, b, n in (
        ((32.46, -92.86), (82.57, -92.86), 12),
        ((32.46, -46.703), (32.46, -92.86), 11),
        ((82.56, -72.319), (82.569, -92.86), 5),
        ((82.56, -72.316), (94.377, -72.316), 4),
    ):
        g, w = link(a, b, 4)
        if a[0] > 82 and n == 5:
            g = g.at(0, 0, pi)
        e = 6.758 if n == 4 else 7.476
        for z, t, d, m in (
            (0.173, 0.478, 0.164, SOOT),
            (3.947, 0.21, 0.224, TRIM),
            (e - 0.292, 0.158, 0.227, STONE),
            (e - 0.131, 0.194, 0.258, PORTLAND),
        ):
            low(g, 0, z, w, t, d, m)
        for j in range(n):
            x = w * ((j + 0.5) / n - 0.5)
            screen(g, x, w / n - 0.892, e - 2.711, 1.798, 3, j)
            if n == 12 and j == 5:
                lobby(g.at(x, 0), 2.94)
            else:
                screen(g, x, w / n - 1.124, 2.326, 1.129, 3, j + 2)
            if j:
                low(g, x - w / n * 0.5, 0.766, 0.297, e - 1.064, 0.211, TRIM)


def annexe():
    # Low west store, connector and taller two-storey annex. Deep brick piers
    # cast alternating reveals into a continuous band of framed glazing.
    block(sh.box(4.71, -36.12, 29.35, -0.073), 0, 10.636, BRICK, SOOT, 5)
    block(sh.box(0.032, -51.678, 23.28, -36.125), 0, 3.231, BRICK, LEAD, 5)
    side = sh.Polygon(
        [(0.067, -36.119), (0.07, -1.34), (4.699, -1.34), (4.699, -36.119)]
    )
    block(side, 0, 3.68, BRICK, SOOT, 5)
    west = SITE.intersection(sh.box(23.305, -69.008, 32.46, -36.127))
    block(west, 0.063, 5.223, BRICK, LEAD, 5)
    for a, b, n in (
        ((29.35, -0.073), (4.71, -0.073), 6),
        ((4.71, -0.073), (4.71, -36.12), 9),
        ((29.35, -36.12), (29.35, -0.073), 9),
        ((4.71, -36.12), (29.35, -36.12), 6),
    ):
        g, w = link(a, b, 5)
        for z, h, d, m in (
            (0.113, 0.398, 0.173, SOOT),
            (4.049, 0.421, 0.317, GREY),
            (5.427, 0.29, 0.21, TRIM),
            (9.082, 0.242, 0.189, GREY),
            (10.397, 0.371, 0.279, PORTLAND),
            (10.769, 0.085, 0.33, LEAD),
        ):
            low(g, 0, z, w, h, d, m)
        for i in range(n):
            x = w * ((i + 0.5) / n - 0.5)
            screen(g, x, w / n - 0.786, 6.182, 2.428, 3, i + 4)
            if i > 0:
                low(g, x - w / n * 0.5, 0.59, 0.363, 9.702, 0.353, BRICK)
                low(g, x - w / n * 0.5, 5.811, 0.212, 3.228, 0.431, STONE)
            if a[0] == 4.71:
                continue
            if i == 2 and a[1] < -30:
                lobby(g.at(x, 0), 2.951)
            else:
                screen(g, x, w / n - 1.131, 1.489, 2.22, 3, i + 1)
                low(g, x, 1.07, w / n - 1.071, 0.229, 0.29, RED)
    g = F.at(20.791, -17.795, 0, 5)
    g.b(0, 0, 10.631, 13.104, 31.682, 2.789, SOOT)
    g.b(0, 0, 13.417, 13.512, 31.972, 0.216, GREY)
    g.flat(0, 0, 13.642, 13.01, 31.437, LEAD)
    for j in range(4):
        h = g.at(0, 0, j * pi * 0.5).at(0, -(6.552 if j % 2 else 15.841))
        w = 31.24 if j % 2 else 12.83
        for i in range(12):
            h.wall(0, -0.036, 10.992 + i * 0.182, w, 0.076, LEAD)
        for i in range(1, round(w / 2)):
            h.b(w * (i / round(w / 2) - 0.5), -0.041, 10.841, 0.114, 0.131, 2.521, GREY)
    for i in range(13):
        g.b(0, 2.456 * (i - 6), 13.649, 12.962, 0.046, 0.049, SOOT)
    for a, b, n, z in (
        ((0.067, -1.34), (0.067, -36.119), 8, 3.68),
        ((0.032, -36.125), (0.032, -51.678), 4, 3.231),
        ((0.032, -51.678), (23.28, -51.678), 6, 3.231),
    ):
        g, w = link(a, b, 5)
        low(g, 0, z - 0.136, w, 0.279, 0.232, TRIM)
        for j in range(n):
            x = w * ((j + 0.5) / n - 0.5)
            if j == 3 and n == 8:
                lobby(g.at(x, 0), 2.815)
            else:
                screen(g, x, w / n - 1.511, 1.943, 0.839, 3, j)
                for i in range(5):
                    g.wall(x + 0.398 * (i - 2), -0.114, 1.934, 0.029, 0.883, IRON)


# Measured pavement edges stop at the current packed carriageways.
EDGE = [
    (-4.41, -51.624),
    (-4.182, 4.266),
    (-4.263, 4.941),
    (-5.274, 8.817),
    (62.191, 21.983),
    (94.27, 26.329),
    (107.11, 26.799),
    (107.792, 18.771),
    (108.946, 8.218),
    (114.956, -55.831),
    (114.168, -82.157),
]
APRON = [
    (93.29, -82.157),
    (93.29, -72.316),
    (94.377, -72.316),
    (94.377, -62.003),
    (100.38, -62.003),
    (100.38, -22.881),
    (88.021, -22.881),
    (88.021, -29.621),
    (71.21, -29.621),
    (71.21, -31.079),
    (48.63, -31.079),
    (48.63, -29.621),
    (36.15, -29.621),
    (36.15, -32.816),
    (29.35, -32.816),
    (29.35, -0.072),
    (4.71, -0.072),
    (4.71, -1.34),
    (0.067, -1.34),
    (0.067, -36.12),
    (0.032, -36.12),
    (0.032, -51.624),
]
# Include the mapped street service and footways, none packed in the baseline.
LANES = [
    [(56.113, 23.119), (57.85, 12.3), (58.29, -20.67)],
    [(58.24, -16.78), (108.18, -15.26), (114, -15.23)],
    [(96.49, -77.95), (107.19, -78.16), (116, -78.33)],
]
WALKS = [
    [(34.17, 11.98), (34.49, -32.81)],
    [(-4.08, 4.8), (57.29, 15.81), (103.67, 20.79)],
    [
        (103.98, 18.57),
        (108.97, -13.54),
        (109.55, -17.26),
        (113.68, -76.09),
        (113.77, -81.41),
    ],
]


def edge(a, b):
    g, w = link(a, b, 6)
    n = max(1, round(w / 0.992))
    for j in range(n):
        u = w * ((j + 0.5) / n - 0.5)
        g.b(u, -0.103, 0.034, w / n - 0.018, 0.206, 0.108, KERB)
        if j % 13 == 6:
            g.flat(u, -0.431, 0.115, 0.623, 0.342, GRID)
            for r in range(-3, 4):
                g.flat(u + r * 0.079, -0.431, 0.126, 0.023, 0.298, KERB)


def pavement():
    apron = sh.Polygon(EDGE + APRON)
    drives = sh.union_all(
        [sh.LineString(pts).buffer(2.104, cap_style="square") for pts in LANES]
    )
    walks = sh.union_all(
        [sh.LineString(pts).buffer(1.19, cap_style="square") for pts in WALKS]
    )
    # The main parking forecourt is laid to a different module from the path.
    car = sh.union_all(
        [
            sh.box(37.411, -24.643, 53.61, 8.087),
            sh.box(64.821, -24.643, 85.441, 10.424),
            sh.box(91.077, -21.711, 100.575, 11.729),
        ]
    )
    forecourt = car.union(drives).intersection(apron)
    path = walks.intersection(apron).difference(forecourt)
    surface(apron, 0.083, FLAGS, 6)
    surface(forecourt, 0.092, SETTS, 6)
    surface(path, 0.101, FLAGS, 6)
    for p in (forecourt, path):
        surface(p.difference(p.buffer(-0.134, join_style="mitre")), 0.108, KERB, 6)
    for a, b in pairwise(EDGE):
        # Leave carriage access flush at each mapped driveway.
        line = sh.LineString((a, b)).difference(drives)
        for part in sh.get_parts(line):
            if part.length > 0.233:
                edge(part.coords[0], part.coords[-1])
    # Paved margins and grating channels align the public approach.
    g = F.at(59.92, -31.08, pi, 6)
    g.flat(0, -5.091, 0.114, 8.305, 10.18, FLAGS)
    for s in (-1, 1):
        g.flat(4.26 * s, -5.091, 0.119, 0.187, 10.18, KERB)
        g.flat(3.66 * s, -5.091, 0.121, 0.108, 10.18, GRID)
        for j in range(8):
            g.flat(3.66 * s, -0.34 - 1.23 * j, 0.132, 0.11, 0.038, KERB)
    for j in range(8):
        g.flat(0, -2.612 - 0.992 * j, 0.123, 7.27, 0.049, KERB)
    for a, b, x0, y0 in (
        (5, 2.503, 38.781, -21.843),
        (6, 2.503, 66.644, -21.843),
        (5, 2.543, 38.781, 4.871),
        (6, 2.543, 66.638, 6.618),
    ):
        for j in range(a + 1):
            F.flat(x0 + b * j, y0, 0.117, 0.071, 4.873, WHITE_LINE)
            F.flat(x0 + b * j, y0 - 2.378, 0.118, 0.619, 0.112, WHITE_LINE)
        F.flat(x0 + b * a * 0.5, y0 + 2.422, 0.117, b * a, 0.101, WHITE_LINE)
    for x, y in (
        (53.93, -17.37),
        (63.27, -12.92),
        (63.06, -6.61),
        (62.86, -0.8),
        (62.62, 6.33),
        (32.82, 9.12),
        (66.55, 19.6),
        (75.75, 19.01),
        (84.92, 19.83),
        (92.7, 20.64),
        (104.83, 4.29),
        (109.55, -27.96),
        (106.69, -47.27),
        (110.14, -61.22),
        (110.2, -72.04),
    ):
        g = F.at(x, y, 0.097, 6)
        g.flat(0, 0, 0.116, 1.446, 1.446, KERB)
        g.flat(0, 0, 0.127, 1.273, 1.273, GRID)
        for i in range(8):
            angle = pi * i / 4
            g.bar(
                (0.284 * cos(angle), 0.284 * sin(angle), 0.146),
                (0.602 * cos(angle), 0.602 * sin(angle), 0.146),
                0.031,
                GRID,
            )
    for x, y in (
        (42.51, -26.161),
        (79.101, -26.161),
        (94.294, -21.126),
        (101.49, -48.49),
        (37.079, -7.445),
        (65.241, -4.819),
        (-1.393, -28.411),
        (23.617, 6.113),
    ):
        F.flat(x, y, 0.114, 0.887, 0.778, KERB)
        F.flat(x, y, 0.126, 0.764, 0.686, GRID)
        for i in range(8):
            F.flat(x + (i - 3.5) * 0.081, y, 0.136, 0.027, 0.594, KERB)


def fence(a, b):
    g, w = link(a, b, 7)
    n = round(w / 3.26)
    for j in range(n + 1):
        x = w * (j / n - 0.5)
        g.b(x, 0, 0.072, 0.566, 0.59, 1.271, BRICK)
        g.b(x, 0, 1.321, 0.621, 0.638, 0.109, TRIM)
        g.b(x, 0, 1.43, 0.457, 0.483, 0.116, STONE)
        if j == n:
            continue
        u = w / n
        g.b(x + u * 0.5, 0, 0.074, u - 0.56, 0.371, 0.429, BRICK)
        g.b(x + u * 0.5, 0, 0.503, u - 0.553, 0.451, 0.088, TRIM)
        for z in (0.697, 1.155):
            g.b(x + 0.5 * u, 0, z, u - 0.558, 0.064, 0.038, IRON)
        for i in range(14):
            s = x + 0.28 + (i + 0.5) * (u - 0.56) / 14
            g.b(s, 0, 0.587, 0.028, 0.029, 0.691, IRON)


def lamp(x, y):
    g = F.at(x, y, 0, 7)
    for z, h, r, m in (
        (0.084, 0.218, 0.262, IRON),
        (0.301, 0.899, 0.159, BLACK),
        (1.193, 0.163, 0.184, IRON),
        (1.356, 2.9, 0.077, IRON),
        (3.994, 0.087, 0.123, BLACK),
        (4.25, 0.133, 0.206, IRON),
        (4.383, 0.077, 0.293, BLACK),
        (4.458, 0.551, 0.247, GLOW),
        (5, 0.105, 0.349, IRON),
        (5.105, 0.114, 0.269, IRON),
        (5.219, 0.113, 0.165, BLACK),
        (5.331, 0.153, 0.061, GILT),
    ):
        mesh.shaft(*g.p(0, 0, z), h, r, m, g.k, 8)
    for j in range(6):
        a = j * pi / 3
        g.bar(
            (0.219 * cos(a), 0.219 * sin(a), 4.422),
            (0.303 * cos(a), 0.303 * sin(a), 5.044),
            0.033,
            IRON,
        )


def threshold():
    for x in (
        37.521,
        40.607,
        43.692,
        46.778,
        49.862,
        52.948,
        56.034,
        57.971,
        61.869,
        63.806,
        66.892,
        69.977,
        73.061,
        76.148,
        79.234,
        82.321,
    ):
        g = F.at(x, -26.47, 0, 7)
        for z, h, r, m in (
            (0.076, 0.138, 0.148, IRON),
            (0.207, 0.641, 0.084, BLACK),
            (0.82, 0.041, 0.099, GILT),
            (0.861, 0.133, 0.091, IRON),
            (0.994, 0.038, 0.074, IRON),
        ):
            mesh.shaft(*g.p(0, 0, z), h, r, m, g.k, 8)
    for a, b in (
        ((37.46, 9.19), (53.03, 11.71)),
        ((62.293, 12.191), (84.43, 14.397)),
        ((87.229, 14.655), (100.929, 15.931)),
        ((101.232, -73.411), (106.033, -73.411)),
        ((106.032, -72.995), (106.032, -70.811)),
        ((106.032, -65.027), (106.032, -62.49)),
    ):
        fence(a, b)
    for x, y in (
        (53.56, -24.76),
        (66.28, -24.76),
        (37.778, 8.262),
        (100.324, 14.683),
        (104.644, -59.044),
        (104.731, -21.333),
    ):
        lamp(x, y)
    # Harper Road approach and short run along Newington Gardens.
    g = F.at(94.377, -67.161, pi / 2, 7)
    g.flat(0, -8.673, 0.112, 4.944, 17.345, FLAGS)
    for s in (-1, 1):
        g.flat(2.472 * s, -8.673, 0.134, 0.172, 17.345, KERB)
    F.flat(56.442, -94.782, 0.087, 46.331, 3.86, FLAGS)
    F.flat(56.442, -96.744, 0.096, 46.331, 0.172, KERB)


def garden():
    # The former justices' forecourt is recessed. Set its two narrow beds
    # behind retaining walls, clear of the public sidewalk and mapped trees.
    rng = Random(6540598)
    for s in (-1, 1):
        y = -67.161 + s * 4.095
        g = F.at(100.193, y, 0, 8)
        g.b(0, 0, 0.066, 6.816, 1.858, 0.363, BRICK)
        g.b(0, 0, 0.429, 6.942, 1.987, 0.114, TRIM)
        g.flat(0, 0, 0.551, 6.543, 1.621, SOOT)
        for i in range(115):
            stem = g.p(rng.uniform(-3.21, 3.21), rng.uniform(-0.801, 0.801), 0.554)
            for n in range(5):
                spray(
                    stem,
                    n * 2.37 + i,
                    rng.uniform(0.43, 0.822),
                    rng.uniform(0.621, 1.48),
                    rng.uniform(0, pi),
                    g.k + n % 2,
                )
        g.b(3.714, 0, 0.07, 0.481, 2.835, 2.227, BRICK)
        g.b(3.714, 0, 2.294, 0.543, 2.915, 0.128, TRIM)
        for side in (-1, 1):
            g.b(3.714, 1.39 * side, 0.077, 0.574, 0.521, 2.461, BRICK)
            g.b(3.714, 1.39 * side, 2.537, 0.694, 0.628, 0.171, PORTLAND)
        g.b(3.714, -s * 1.391, 2.708, 0.392, 0.392, 0.472, WARM)
        g.b(3.714, -s * 1.391, 3.18, 0.456, 0.462, 0.116, IRON)
    g = F.at(97.379, -62.006, 0, 2)
    stone_band(g, 6.006)
    rusticated(g, 6.006)
    bay(g, 0, 2, False, True)


def run():
    riley()
    later()
    annexe()
    pavement()
    threshold()
    garden()
