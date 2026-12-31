"""Derry & Toms, 99–121 Kensington High Street.

The High Street runs along y=0. Positive x leads to Derry Street.
The planted roof wraps around the former Rainbow Room's glazed lantern.
"""

from itertools import pairwise
from math import atan2, cos, dist, pi, sin, tau

from fulham import Frame
from mesh import loft, prism, shaft, tri
from stockedge import casting, disc
from riverside import branch, crown, spray

EXCLUDE = {34119034}
WEST = Frame(-7479.19, -968.59, 0.594, 60670)
CAMERAS = [
    WEST.view("Derry and Toms", (78.8, 44.18, 36.5), (14.64, -10.82, 15.52), 48),
    WEST.view(
        "The fluted pilasters", (-14.138, 18.162, 2.19), (8.173, -0.248, 11.345), 62
    ),
    WEST.view("Japan House London", (53.132, 7.752, 2.216), (40.887, -0.31, 3.543), 55),
    WEST.view(
        "High Street canopies", (-23.412, 5.28, 1.997), (-6.615, -0.149, 3.791), 52
    ),
    WEST.view("Derry Street", (53.65, -42.919, 2.44), (47.354, -22.92, 9.201), 58),
    WEST.view(
        "Kensington Roof Gardens",
        (54.763, -101.921, 87.334),
        (9.881, -41.943, 26.163),
        47,
    ),
    WEST.view(
        "Spanish Garden", (31.662, -31.924, 27.424), (32.027, -7.725, 28.506), 54
    ),
    WEST.view(
        "The Rainbow Room lantern",
        (-13.812, 2.586, 38.472),
        (11.182, -19.232, 27.68),
        52,
    ),
    WEST.view(
        "Woodland Garden", (-2.844, -65.153, 28.873), (23.2, -66.145, 27.824), 52
    ),
]
STUDY = [
    WEST.view(
        "Bronze casements", (23.917, 11.011, 16.054), (16.782, -0.076, 14.326), 53
    ),
    WEST.view("Zodiac screens", (9.45, 9.122, 22.368), (10.514, -0.36, 22.591), 51),
    WEST.view(
        "Under the Derry Street canopy",
        (49.183, -39.273, 2.011),
        (46.76, -47.677, 3.274),
        59,
    ),
    WEST.view("Tudor Walk", (-9.611, -5.164, 27.501), (-10.224, -30.375, 27.086), 53),
]
S, P, BR, IRON, SHADE, GLASS, STONE = 171, 172, 181, 204, 205, 191, 114
Z = 25.163
BORDER = [
    (-28.371, -0.32),
    (49.329, -0.32),
    (45.1, -50.63),
    (40.833, -79.12),
    (-19.207, -78.478),
    (-19.266, -85.391),
    (-31.58, -85.062),
    (-30.785, -62.762),
    (-30.66, -51.317),
    (-29.984, -42.134),
]


def part(i):
    return WEST.at(0, 0, 0, i)


def run_of(f, a, b):
    return f.at(
        (a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, atan2(b[1] - a[1], b[0] - a[0])
    ), dist(a, b)


def bow(f, x, y, z, r, w, m, n=12):
    for j in range(n):
        a, b = tau * j / n, tau * (j + 1) / n
        f.plate(
            (x + r * cos(a), y, z + r * sin(a)),
            (x + r * cos(b), y, z + r * sin(b)),
            (x + (r - w) * cos(b), y, z + (r - w) * sin(b)),
            (x + (r - w) * cos(a), y, z + (r - w) * sin(a)),
            m,
        )


def stonework():
    g = part(0)
    prism(g.outline(BORDER), 0.087, Z, S, g.k, 105)
    # Brick service elevation with stone bands below the roof garden.
    for j, (a, b) in enumerate(pairwise(BORDER[2:] + BORDER[:1]), 2):
        if j == 2:
            continue
        f, w = run_of(g, b, a)
        f.wall(0, -0.014, 0.108, w, 25.029, 197)
        for z in (4.17, 8.271, 20.86, 24.72):
            f.b(0, -0.05, z, w, 0.092, 0.186, 114)
        n = round(w / 3.197)
        for i in range(n):
            h = f.at(w * ((i + 0.5) / n - 0.5), 0)
            for k in range(6):
                z = 1.301 + k * 3.98
                if k < 3 and j >= 5:
                    continue
                if k < 2 and i % 7 == 2:
                    h.wall(0, -0.038, z - 0.59, 2.321, 3.584, 173)
                    continue
                h.wall(0, -0.047, z, 1.74, 2.581, SHADE)
                for side in (-1, 1):
                    h.wall(
                        0.404 * side,
                        -0.061,
                        z + 0.091,
                        0.726,
                        2.403,
                        192 if (i + k) % 6 in (1, 2) else 191,
                    )
                h.wall(0, -0.079, z + 1.84, 1.729, 0.099, IRON)
                h.wall(0, -0.052, z + 2.59, 2.037, 0.162, STONE)
                h.b(0, -0.076, z - 0.115, 1.918, 0.143, 0.151, S)
    # Piers on the upper rear edge. The ridge steps down at the rear wing.
    for a, b in pairwise(BORDER + [BORDER[0]]):
        f, w = run_of(g, b, a)
        f.b(0, 0.371, Z - 0.037, w, 0.31, 2.446, 197)
        f.b(0, 0.371, Z + 2.382, w + 0.081, 0.414, 0.122, 114)
        for i in range(round(w / 4)):
            f.b(
                w * ((i + 0.5) / round(w / 4) - 0.5), 0.544, Z, 0.317, 0.224, 2.402, 196
            )


def relief(f, x, z, w, m):
    # A fan over a chevron, on a dark inset bronze plate.
    h = f.at(x, -0.128)
    h.wall(0, 0, z, w, 0.837, BR)
    for sign in (-1, 1):
        for i in range(4):
            u = sign * w * (0.107 + 0.097 * i)
            tri(
                h.p(0.028 * sign, -0.013, z + 0.082),
                h.p(u, -0.013, z + 0.76),
                h.p(u + 0.057 * sign, -0.013, z + 0.766),
                m,
                h.k,
            )
        h.wall(sign * w * 0.439, -0.025, z + 0.061, 0.037, 0.71, 204)
    disc(h, 0, -0.023, z + 0.142, 0.079, 186, 8)


def sash(f, w, z, h, row, rich):
    f.wall(0, -0.028, z, w, h, SHADE)
    # Four bronze casements, each with a narrow opening light.
    for j in range(4):
        u = w * ((j + 0.5) / 4 - 0.5)
        tone = [191, 192, 191, 191, 188, 191, 191][(row * 7 + j + int(f.x) + row) % 7]
        f.wall(u, -0.047, z + 0.062, w * 0.242, h - 0.109, tone)
        f.wall(u, -0.067, z + 0.083, 0.029, h - 0.169, 204)
        f.b(u - w * 0.124, -0.098, z, 0.081, 0.146, h, BR)
        if rich:
            for p in range(4):
                f.wall(u, -0.084, z + h * (0.167 + p * 0.216), w * 0.239, 0.031, 204)
    f.b(w * 0.497, -0.094, z, 0.087, 0.147, h, BR)
    f.b(0, -0.119, z + 0.668 * h, w, 0.111, 0.078, BR)
    f.b(0, -0.109, z, w + 0.096, 0.117, 0.081, BR)


def cameo(f, x, z):
    h = f.at(x, -0.407)
    h.wall(0, 0, z, 1.599, 1.409, S)
    for sign in (-1, 1):
        disc(h, sign * 0.288, -0.048, z + 0.956, 0.144, 114, 10)
        h.b(0.316 * sign, -0.029, z + 0.429, 0.294, 0.102, 0.46, 114)
        h.bar(
            (sign * 0.412, -0.082, z + 0.762),
            (sign * 0.689, -0.082, z + 1.09),
            0.088,
            P,
        )
        h.bar(
            (sign * 0.258, -0.094, z + 0.764),
            (sign * 0.066, -0.094, z + 0.489),
            0.092,
            114,
        )
        h.bar(
            (sign * 0.34, -0.08, z + 0.491),
            (sign * 0.557, -0.08, z + 0.118),
            0.137,
            114,
        )
    h.b(0, -0.028, z + 0.04, 1.481, 0.126, 0.115, P)


def staircase(f, w):
    f.b(0, -0.238, 4.134, w, 0.438, 20.71, S)
    for j in (-1, 0, 1):
        x = 0.689 * j
        for z, h in [(5.253, 1.291), (8.783, 9.721), (19.12, 1.204)]:
            f.wall(x, -0.483, z, 0.614, h, 205)
            n = round(h / 0.384)
            for i in range(n):
                t = z + (i + 0.5) * h / n
                bow(f, x, -0.514, t, 0.183, 0.033, 190, 8)
                f.wall(x, -0.532, t, 0.593, 0.027, 181)
            f.wall(x, -0.526, z, 0.034, h, 181)
    for z in (7.12, 18.677):
        f.wall(0, -0.489, z, 2.015, 0.331, 114)
        for j in range(8):
            disc(f, (j - 3.5) * 0.241, -0.509, z + 0.179, 0.093, P, 8)
    f.sign("DT", 0, -0.519, 7.58, 0.833, 0.662, 114, 0.14)
    for s in (-1, 1):
        f.b(s * 1.141, -0.51, 5.117, 0.181, 0.111, 15.371, P)
        for j in range(5):
            f.wall(s * (1.395 + j * 0.128), -0.465, 5.139, 0.035, 15.328, 114)


def upper(f, w, i, stair, front):
    a = w * 0.624
    if stair:
        staircase(f, w)
    else:
        sash(f.at(0, -0.011), a * 0.596, 5.084, 2.059, 1, True)
        for z in (5.013, 7.139):
            f.b(0, -0.091, z, a * 0.642, 0.191, 0.143, BR)
        # Splayed stone balconies, reeded fronts and returned ends.
        for s in (-1, 1):
            f.plate(
                (s * a * 0.496, -0.132, 7.989),
                (s * a * 0.367, -0.613, 7.603),
                (s * a * 0.367, -0.613, 8.586),
                (s * a * 0.496, -0.132, 8.586),
                S,
            )
        f.b(0, -0.373, 7.647, a * 0.746, 0.49, 0.943, S)
        f.b(0, -0.399, 8.472, a * 0.793, 0.543, 0.126, P)
        for j in range(19):
            f.wall(a * (j - 9) * 0.036, -0.624, 7.704, 0.048, 0.687, 114)
        for k in range(3):
            z = 8.598 + 4.121 * k
            sash(f, a, z, 3.306, k, front or i < 5)
            if k < 2:
                for j in range(4):
                    relief(f, (j - 1.5) * a * 0.25, z + 3.291, a * 0.244, 190)
        for s in (-1, 1):
            f.b(s * a * 0.501, -0.083, 8.437, 0.134, 0.238, 11.855, BR)
            f.b(s * (a * 0.5 + 0.133), -0.142, 8.429, 0.19, 0.352, 11.848, S)
    # The frieze encloses a separate storey with metalwork over the windows.
    y = -0.517 if stair else -0.292
    h = f.at(0, y)
    h.wall(0, 0, 21.727, w * 0.557, 1.846, SHADE)
    for j in range(8):
        x = w * ((j + 0.5) / 8 - 0.5) * 0.551
        h.wall(x, -0.029, 21.767, w * 0.061, 1.748, 191)
        h.b(x - w * 0.034, -0.067, 21.662, 0.057, 0.075, 1.952, BR)
        bow(h, x, -0.115, 22.986, w * 0.029, 0.037, 190, 8)
        bow(h, x, -0.108, 22.383, w * 0.026, 0.028, 190, 8)
        h.wall(x, -0.116, 21.842, 0.033, 1.492, 181)
    h.b(0, -0.097, 21.869, w * 0.551, 0.131, 0.077, BR)
    h.b(0, -0.107, 23.427, w * 0.553, 0.118, 0.086, BR)
    if i:
        cameo(f, -w * 0.499, 21.876)
        # Fluted pilasters gather across the three taller floors.
        f.b(-w * 0.5, -0.082, 4.89, w * 0.289, 0.346, 15.653, S)
        for j in range(13):
            x = -w * 0.499 + w * (j - 6) * 0.0191
            f.wall(x, -0.264, 5.027, w * 0.008, 15.186, 114)
            f.wall(x + 0.035, -0.27, 5.021, 0.024, 15.197, P)
        f.b(-w * 0.5, -0.151, 20.209, w * 0.31, 0.281, 0.197, P)


def banner(f, text, w, z, m):
    if "&" not in text:
        f.sign(text, 0, -0.648, z, w, 0.422, m)
        return
    # Engraved ampersand between the two capitals.
    for sign, ch in [(-1, text[0]), (1, text[2])]:
        f.sign(ch, w * 0.323 * sign, -0.649, z, w * 0.292, 0.537, m, 0.157)
    bow(f, -0.016, -0.657, z + 0.151, 0.131, 0.049, m)
    bow(f, -0.031, -0.656, z + 0.402, 0.101, 0.039, m)
    f.bar((-0.128, -0.665, z + 0.359), (0.144, -0.665, z + 0.034), 0.047, m)


def display(h, w, i, j):
    # Back wall and return cheeks remain behind the open display plane.
    h.wall(0, -0.248, 0.57, w, 2.917, 192 if (i + j) % 2 else 191)
    h.flat(0, -0.381, 0.611, w, 0.485, 173)
    h.flat(0, -0.403, 3.423, w, 0.532, 193)
    for d in (-1, 1):
        h.b(d * w * 0.493, -0.394, 0.522, 0.088, 0.517, 2.967, 181)
    for k in range(2):
        x = (k - 0.5) * w * 0.441
        y = -0.342 - 0.083 * k
        z = 0.641 + 0.213 * ((i + j + k) % 3)
        h.b(x, y, 0.632, w * 0.342, 0.323, z - 0.501, 182 if k else 173)
        if i < 3:
            casting(h).lathe(
                x,
                y,
                [
                    (z + 0.118, 0.126),
                    (z + 0.283, 0.182),
                    (z + 0.436, 0.11),
                    (z + 0.54, 0.112),
                ],
                186 if k else 171,
                9,
            )
        else:
            for r in range(3):
                h.b(
                    x,
                    y,
                    z + 0.137 + r * 0.093,
                    w * 0.256,
                    0.171,
                    0.081,
                    [184, 183, 190, 225, 182][(j + k + r) % 5],
                )
        h.wall(x, -0.262, 2.013, 0.286, 0.921, 198 if (i + j + k) % 2 else 183)
        h.wall(x, -0.663, 0.838, 0.129, 0.106, 222)
    h.b(0, -0.637, 3.038, w, 0.124, 0.051, 204)
    h.b(0, -0.611, 0.332, w, 0.126, 0.26, 228)


def shop(f, w, i, entry, front):
    f.b(0, -0.113, 0.174, w, 0.231, 4.213, 205)
    for s in (-1, 1):
        f.b(s * w * 0.479, -0.352, 0.218, w * 0.039, 0.632, 4.063, 181)
        f.b(s * w * 0.475, -0.698, 0.189, 0.072, 0.125, 4.204, 190)
    f.b(0, -0.357, 3.531, w, 0.441, 0.844, 171 if i != 5 else 205)
    name = (
        {1: "JAPAN HOUSE", 3: "H&M", 5: "H&M", 7: "H&M", 9: "M&S"}.get(i)
        if front
        else {6: "EQUINOX", 7: "THE ROOF GARDENS"}.get(i)
    )
    if name:
        banner(
            f,
            name,
            3.997 if len(name) > 4 else 1.581,
            3.657,
            184 if i in (3, 5, 7) and front else 205,
        )
    d = 0.311 * w
    for j in (-1, 0, 1):
        h = f.at(d * j, 0)
        if entry and j == 0:
            for s in (-1, 1):
                h.wall(s * d * 0.24, -0.284, 0.297, d * 0.462, 2.902, 191)
                h.b(s * d * 0.485, -0.358, 0.251, 0.095, 0.186, 3.288, 204)
                h.b(s * d * 0.112, -0.364, 1.091, 0.048, 0.071, 0.786, 186)
                h.wall(s * d * 0.233, -0.306, 1.38, d * 0.44, 0.051, 222)
            h.b(0, -0.41, 0.226, d, 0.729, 0.082, 114)
            h.b(0, -0.342, 3.162, d, 0.244, 0.104, BR)
            h.b(0, -0.322, 0.273, 0.06, 0.093, 2.942, IRON)
        else:
            display(h, d * 0.988, i, j)
    f.b(0, -0.315, 4.334, w, 0.857, 0.192, BR)
    f.b(0, -0.409, 4.543, w, 0.771, 0.113, STONE)
    if entry and (not front or i in (2, 8)):
        reach = 1.671 if front else 1.713
        c = f.at(0, -reach * 0.5)
        c.b(0, 0, 3.971, w * 0.93, reach, 0.275, BR)
        c.b(0, -reach * 0.5, 4.046, w * 0.951, 0.082, 0.09, 186)
        for s in (-1, 1):
            c.b(s * w * 0.438, 0, 3.922, 0.127, reach, 0.348, 190)
        for j in range(6):
            c.flat((j - 2.5) * w * 0.135, -0.171, 3.948, w * 0.116, reach * 0.543, 193)
        for j in range(15):
            c.wall((j - 7) * w * 0.053, -reach * 0.517, 4.162, 0.176, 0.029, 190)


def streets():
    for front, a, b, n, start in [
        (True, BORDER[1], BORDER[0], 11, 0),
        (False, BORDER[2], BORDER[1], 7, 0),
        (False, BORDER[3], BORDER[2], 4, 7),
    ]:
        g = part(1 if front else 2)
        f, w = run_of(g, a, b)
        d = w / n
        f.b(0, -0.108, 20.319, w, 0.34, 1.402, S)
        f.b(0, -0.097, 23.573, w, 0.371, 1.427, S)
        for z, t, r, m in [
            (4.727, 0.113, 0.654, 114),
            (20.289, 0.214, 0.651, P),
            (21.261, 0.362, 0.715, 172),
            (23.681, 0.089, 0.619, 114),
            (24.17, 0.171, 0.673, 114),
            (24.522, 0.168, 0.711, S),
            (24.801, 0.306, 0.927, P),
        ]:
            f.b(0, -0.148, z, w + 0.149, r, t, m)
        for j in range(round(w / 0.471)):
            f.b(
                w * ((j + 0.5) / round(w / 0.471) - 0.5),
                -0.339,
                24.306,
                0.192,
                0.211,
                0.296,
                114,
            )
        for j in range(n):
            i = j if front else start + n - j - 1
            h = f.at(d * (j + 0.5) - w * 0.5, 0)
            stair = i in (2, 8) if front else i == 6
            upper(h, d, j, stair, front)
            shop(h, d, i, stair or i in ((1, 5, 9) if front else (7,)), front)
        for side in (-1, 1):
            f.b(side * (w * 0.5 - 0.326), -0.081, 4.723, 0.636, 0.288, 15.615, S)
    # Six flagpoles on the high, set-back roofline of the central section.
    for j in range(6):
        x = 27.367 - j * 6.717
        shaft(*g.p(x, -1.367, Z), 8.531, 0.054, 228, g.k, 7)
        shaft(*g.p(x, -1.367, 33.643), 0.161, 0.081, 186, g.k, 8)


def pavilion():
    g = part(3)
    # The oval lantern runs between the English and Spanish gardens.
    f = g.at(10.14, -20.61)
    f.b(0, 0.367, Z, 19.92, 30.307, 2.211, 173)
    f.b(0, 0.37, 27.274, 20.079, 30.511, 0.219, 114)

    def ring(r, z):
        return [
            f.p(7.427 * r * cos(tau * i / 40), 13.887 * r * sin(tau * i / 40), z)
            for i in range(40)
        ]

    heights = [
        (1, 27.461),
        (0.964, 27.997),
        (0.846, 28.913),
        (0.63, 29.762),
        (0.352, 30.362),
        (0.049, 30.671),
    ]
    rings = [ring(*v) for v in heights]
    loft(rings, 191, g.k)
    for k, _ in enumerate(rings):
        for j in range(40):
            u = j - 1
            a = tau * j / 40
            b = tau * u / 40
            r, z = heights[k]
            f.plate(
                (7.427 * r * cos(a), 13.887 * r * sin(a), z + 0.019),
                (7.427 * r * cos(b), 13.887 * r * sin(b), z + 0.019),
                (
                    7.427 * (r - 0.018) * cos(b),
                    13.887 * (r - 0.018) * sin(b),
                    z + 0.083,
                ),
                (
                    7.427 * (r - 0.018) * cos(a),
                    13.887 * (r - 0.018) * sin(a),
                    z + 0.083,
                ),
                190,
            )
            if k:
                v, t = heights[k - 1]
                f.bar(
                    (7.427 * r * cos(a), 13.887 * r * sin(a), z + 0.037),
                    (7.427 * v * cos(a), 13.887 * v * sin(a), t + 0.034),
                    0.087,
                    228,
                )
    g.b(10.14, -20.61, 30.571, 0.874, 1.537, 0.19, 114)
    g.b(10, -4.079, Z, 20.137, 5.201, 2.584, 171)
    for j in range(11):
        g.wall(1.252 + j * 1.745, -1.467, 25.48, 1.31, 1.771, 191)
    # Pavilion and stepped upper deck use the mapped building parts.
    for x, y, w, d, h in [
        (9.98, -46.33, 49.071, 7.921, 33.394),
        (11.78, -53.12, 45.545, 6.545, 33.563),
        (15.86, -58.314, 36.951, 4.231, 33.31),
        (26.062, -51.911, 9.513, 6.27, 35.723),
    ]:
        u = g.at(x, y)
        u.b(0, 0, Z, w, d, h - Z, 173)
        u.b(0, 0, h - 0.182, w + 0.32, d + 0.299, 0.232, 190)
        for side in (-1, 1):
            f = u.at(0, d * 0.5 * side, pi if side > 0 else 0)
            for z in [25.431, 29.228]:
                if x == 26.062:
                    continue
                f.b(0, -0.148, z + 3.117, w, 0.421, 0.311, S)
                n = round(w / 1.889)
                for j in range(n):
                    t = w * ((j + 0.5) / n - 0.5)
                    f.wall(
                        t, -0.057, z, w / n - 0.046, 3.097, 192 if j % 5 == 0 else 191
                    )
                    f.b(t - w / (2 * n), -0.071, z, 0.111, 0.197, 3.108, 181)
                    f.wall(t, -0.094, z + 2.489, w / n, 0.066, IRON)
    for j in range(6):
        g.b(23.2 + j * 1.01, -51.941, 35.687, 0.58, 4.98, 0.348, 228)
    # Narrow brick courts on the Tudor Walk.
    for j in range(3):
        y = -11.728 - j * 9.8
        for s in (-1, 1):
            t = g.at(-9.505 + s * 5.981, y)
            t.b(0, 0, Z, 8.686, 0.623, 2.739, 196)
            t.b(0, 0, Z + 2.673, 8.947, 0.755, 0.172, 182)
            t.b(-4.347 * s, 0, Z, 0.646, 0.765, 3.067, 197)
            t.b(-4.347 * s, 0, Z + 3.042, 0.747, 0.859, 0.202, 182)
            for v in (-1, 1):
                t.b(1.556 * v, 3.65, Z, 2.987, 3.834, 0.163, 194)
                for k in range(4):
                    shrub(t, 1.56 * v - 0.992 + k * 0.661, 3.379, 0.462, 0.672, k)
        g.b(-9.505, y, 27.827, 3.721, 0.677, 0.357, 196)
        for sign in (-1, 1):
            g.bar((-9.505 + sign * 1.58, y, 27.281), (-9.505, y, 27.984), 0.318, 196)


def shrub(f, x, y, r, h, k):
    # Rippled outlines in the woodland beds and low sprays around the palms.
    bed = 0.457 if f.k == 60674 else 0.09
    base = f.p(x, y, Z + bed)
    theta = x * 0.64 - y * 1.78
    seed = 48 * ((913 + k + round(abs(theta) * 11)) % 1313)
    leader = h * 0.41
    top = f.p(x + 0.049, y + 0.013, Z + bed + leader)
    branch(base, top, 0.037, 0.018, f.k)
    for j in range(7):
        t = theta + j * 2.39996
        dx = r * cos(t)
        dy = r * sin(t)
        end = f.p(x + dx * 0.52, y + dy * 0.52, Z + bed + h * (0.424 + 0.053 * j))
        branch(top, end, 0.018, 0.008, f.k, 3)
        heading = f.a + t
        for i in range(4):
            spray(
                end,
                heading + (i - 1.39) * 0.756,
                r * (0.559 + 0.047 * i),
                0.119 + 0.322 * i,
                0.86 * sin(j * 1.19 + k + i),
                seed + (j * 4 + i) % 47,
            )
        if j % 2 == 0:
            spray(base, heading, r * 0.947, 0.368, 0.433 * sin(j * 0.665), seed + j)


def palm(f, x, y, k):
    t = f.at(x, y, k)
    h = Z + 4.16 + 0.231 * (k % 3)
    profile = [(Z, 0.194), (Z + 0.647, 0.165), (h - 1.016, 0.112)]
    for j in range(7):
        z = h - 0.918 + j * 0.135
        profile.extend([(z, 0.131 + j * 0.011), (z + 0.094, 0.171 + j * 0.014)])
    casting(t).lathe(0, 0, profile, 69, 10)
    for j in range(23):
        a = t.at(0, 0, j * 2.39996)
        tilt = (j + 0.4) / 23
        reach = 1.221 + sin(tilt * 2.965) * 0.811 + 0.219 * sin(j * 1.61)
        z = h - 0.359 + tilt * 1.918
        hub = (reach * 0.465, 0, z)
        a.bar((0, 0, h - 0.22), hub, 0.041, 69)
        # Fold each fan at its primary veins. Longer outer strips droop
        # independently and the newer fans stand high above the crown.
        for i in range(-8, 9):
            angle = i * 0.094
            vein = reach * (0.52 + 0.023 * cos(3 * i)) * (1.0 - 0.21 * abs(angle))
            dx, dy = cos(angle) * vein, sin(angle) * vein
            u, v = hub[0] + dx, dy
            end = z + 0.484 * tilt - (0.178 + 0.546 * abs(angle)) * (1.278 - tilt)
            bend = (hub[0] + 0.641 * dx, 0.641 * dy, end + 0.283 - 0.134 * tilt)
            m = 141 if (i + 2 * j) % 4 else 194
            for side in [-1, 1]:
                w = 0.032 * side * vein
                lip = (
                    bend[0] - 0.77 * w * sin(angle),
                    bend[1] + w * cos(angle),
                    bend[2] - 0.017,
                )
                point = (
                    u - w * 0.298 * sin(angle),
                    v + w * 0.298 * cos(angle),
                    end - 0.192 + 0.052 * cos(i),
                )
                a.plate(hub, lip, point, bend, m)


def spanish():
    f = part(4).at(32.548, -20.899)
    # Fountain, four palms and coloured raised beds.
    for j in range(8):
        t = f.at(0, 0, j * pi / 4)
        t.b(0, -1.429, Z, 1.234, 0.213, 0.622, 172)
        for i in range(6):
            t.wall(
                (i - 2.5) * 0.191,
                -1.543,
                Z + 0.097,
                0.177,
                0.413,
                188 if (i + j) % 2 else 216,
            )
        t.b(0, -1.43, Z + 0.599, 1.311, 0.277, 0.091, 114)
    shaft(*f.p(0, 0, Z + 0.021), 0.503, 1.426, 216, f.k, 8)
    casting(f).lathe(
        0,
        0,
        [
            (Z + 0.521, 0.269),
            (Z + 0.916, 0.134),
            (Z + 1.121, 0.477),
            (Z + 1.193, 0.441),
        ],
        182,
        10,
    )
    for j in range(4):
        s, u = (-1 if j % 2 else 1), (-1 if j < 2 else 1)
        x, y = s * 5.427, u * 5.881
        f.b(x, y, Z, 7.693, 8.605, 0.418, 114)
        f.b(x, y, Z + 0.389, 7.463, 8.425, 0.117, 194)
        for n in range(34):
            a = x + 2.943 * sin(n * 2.411)
            b = y + 3.262 * cos(n * 2.071)
            shrub(f, a, b, 0.693 + 0.112 * (n % 5), 0.67 + 0.221 * (n % 4), n)
            if n % 5 == 0:
                tip = (a + 0.078, b, Z + 1.598)
                t = f.at(a, b, 0.51 * n)
                t.bar((0, 0, Z + 0.749), (0.078, 0, Z + 1.598), 0.016, 141)
                for k in range(8):
                    c = t.at(0.078, 0, tau * k / 8)
                    c.plate(
                        (0.0, 0.0, tip[2]),
                        (0.067, -0.024, tip[2] + 0.064),
                        (0.108, 0.018, tip[2] + 0.103),
                        (0.055, 0.033, tip[2] + 0.043),
                        189 if k % 3 else 172,
                    )
        palm(f, 3.472 * s, 4.413 * u, j)
    # Tile roof, lantern tower, arcaded edge and small pools.
    h = f.at(-0.061, 15.326)
    h.b(0, 0, Z, 9.155, 4.619, 5.493, 199)
    h.b(0, -2.321, Z, 3.006, 0.162, 3.593, 180)
    for i in range(13):
        h.wall((i - 6) * 0.209, -2.414, Z + 0.221, 0.041, 3.274, 204)
    for s in (-1, 1):
        h.plate(
            (-5.057, 2.879 * s, 30.621),
            (5.057, 2.879 * s, 30.621),
            (4.654, 0, 32.071),
            (-4.654, 0, 32.071),
            196,
        )
        h.b(2.871 * s, -2.382, 27.72, 1.427, 0.19, 1.516, 191)
        h.b(2.871 * s, -2.713, 27.572, 1.877, 0.784, 0.137, 182)
        for j in range(12):
            h.b(2.871 * s + 0.147 * (j - 5.5), -3.071, 27.599, 0.047, 0.06, 0.913, 204)
        h.b(2.871 * s, -3.071, 28.481, 1.864, 0.113, 0.084, 204)
    h.b(5.578, 0, Z, 2.089, 2.521, 7.906, 199)
    h.b(5.578, 0, 32.982, 2.341, 2.716, 0.236, 196)
    h.b(5.578, 0, 33.199, 1.683, 2.059, 1.141, 171)
    h.b(5.578, 0, 34.237, 2.117, 2.355, 0.213, 196)
    for j in range(5):
        h.wall(5.04 + j * 0.27, -1.047, 33.406, 0.151, 0.719, 181)
    for j in range(10):
        u = f.at(-10.898, -10.85 + j * 2.511)
        shaft(*u.p(0, 0, Z), 2.931, 0.19, 172, f.k, 9)
        for i in range(23):
            a = i * 0.489
            u.bar(
                (0.192 * cos(a), 0.192 * sin(a), Z + 0.121 * i),
                (0.192 * cos(a + 0.489), 0.192 * sin(a + 0.489), Z + 0.121 * (i + 1)),
                0.054,
                182,
            )
        u.b(0, 0, Z + 2.604, 0.53, 0.504, 0.337, 182)
        if j < 9:
            u.b(0, 1.251, Z + 2.952, 0.311, 2.598, 0.224, 173)
    f.b(11.298, 0.272, Z, 0.772, 20.422, 0.208, 216)
    for i in range(5):
        shaft(*f.p(11.297, -8.544 + 4.419 * i, Z + 0.162), 0.113, 0.727, 188, f.k, 10)


def woodland():
    g = part(5)
    for i in range(42):
        x = -20.351 + i * 1.327
        y = -69.176 + 2.32 * sin(0.139 * x)
        v = -69.176 + 2.32 * sin(0.139 * (x + 1.327))
        f, w = run_of(g, (x, y), (x + 1.327, v))
        f.flat(0, 0, Z + 0.067, w + 0.412, 2.471, 216)
        for s in (-1, 1):
            for j in range(3):
                shrub(
                    f,
                    0.307 * j - 0.255,
                    s * (1.59 + j * 0.791),
                    0.446 + 0.17 * j,
                    0.624 + 0.222 * ((i + j) % 4),
                    i + j,
                )
    for x in (-6.681, 26.91):
        f = g.at(x, -69.176 + 2.32 * sin(0.139 * x), -0.22)
        for j in range(19):
            f.b(
                0,
                (j - 9) * 0.252,
                Z + 0.239 - 0.0028 * (j - 9) ** 2,
                2.264,
                0.234,
                0.195,
                195,
            )
        for s in (-1, 1):
            for j in (-2, -1, 0, 1, 2):
                f.b(s * 1.073, j, Z + 0.224, 0.075, 0.075, 0.948, 181)
            f.b(s * 1.073, 0, Z + 1.167, 0.083, 4.267, 0.084, 181)
    for j in range(24):
        x, y = (
            (-24.297 + 2.029 * sin(j), -7.282 - j * 5.902)
            if j < 12
            else (-21.712 + 5.154 * (j - 12), -74.386 - 0.883 * sin(j))
        )
        crown(
            *g.p(x, y, Z),
            3.987 + 0.411 * (j % 4),
            1.83 + 0.27 * cos(j * 1.31),
            g.k,
            small=True,
        )


def run():
    stonework()
    streets()
    pavilion()
    spanish()
    woodland()
