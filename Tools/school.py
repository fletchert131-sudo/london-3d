"""Former City of London School, 60 Victoria Embankment.

In the local frame x runs right along the river elevation and y runs into
the building. The rear joint fits the retained Tudor Street office block.
Boundary points adapted from OpenStreetMap way 159590825, © contributors.
"""

from itertools import pairwise
from math import atan2, cos, pi, sin, tau

import grinling
import mesh
from bailey import arch, balustrade, edge, frame, grid, orb, volume
from bank_forms import Frame as Cast
from cubitt import VIEW
from fulham import Frame

ORIGIN = VIEW.p(-107.942, 141.057, 0)
F = Frame(*ORIGIN[:2], VIEW.a + atan2(0.53, 36.008), 60700)
ASH, WHITE, SHADE, LEAD, EDGE, GOLD, IRON, GLASS, OAK, BRONZE, MARBLE = (
    171,
    172,
    173,
    175,
    176,
    177,
    178,
    179,
    180,
    181,
    182,
)
WARM, DIM, BLUESTONE, WINDOW, LAMP, SLATE, STEEL = 164, 165, 190, 191, 193, 221, 228

# The seam is a single existing survey chord. All other walls end south of it.
JOINT = ((-16.98215461, 17.92577581), (8.51861604, 17.00779904))
HEIGHT = 27.11
BAY = 6.01
CENTRES = [BAY * j for j in range(-2, 3)]

CAMERAS = [
    F.view(
        "Former City of London School", (3.123, -43.35, 7.91), (0, 2.04, 17.634), 54
    ),
    F.view("The Embankment stairs", (0.21, -14.29, 2.138), (0, -0.414, 5.68), 52),
    F.view(
        "John Carpenter Street", (-27.946, -7.32, 2.06), (-13.72, 1.139, 10.615), 62
    ),
    F.view("The scholars", (-12.263, -12.629, 17.051), (-3.731, -0.258, 15.813), 48),
    F.view(
        "Between school and bridge",
        (34.039, -36.442, 10.112),
        (4.172, 3.511, 17.369),
        55,
    ),
    F.view("Roof lanterns", (-29.415, -28.73, 37.931), (0, 6.631, 29.861), 40),
    F.view("The school from the river", (-61, -102, 14), (0, 3.2, 15), 29),
]


class Cutter(Cast):
    """Stone relief casting with finite caps even for small carved curls."""

    def ball(self, x, y, z, w, d, h, m, n=10, rings=6):
        rows = []
        for j in range(rings + 1):
            b = 2.401 * (j / rings - 0.5)
            rows.append(
                [
                    self.p(
                        x + w * cos(b) * cos(i * tau / n),
                        y + d * cos(b) * sin(i * tau / n),
                        z + h * sin(b),
                    )
                    for i in range(n)
                ]
            )
        mesh.loft(rows, m, self.key)


def cast(f):
    return Cutter(f.x, f.y, f.a, key=f.k)


def roses(f, x, y, z, r):
    for j in range(6):
        a = tau * j / 6
        f.bar(
            (x + 0.224 * r * cos(a), y, z + 0.224 * r * sin(a)),
            (x + r * cos(a), y, z + r * sin(a)),
            r * 0.304,
            MARBLE,
        )
    orb(f, x, y - 0.027, z, r * 0.325, r * 0.318, r * 0.325, WHITE, 6)


def order(f, x, y, z, h, r, ornate=True):
    c = cast(f)
    f.b(x, y, z, r * 2.62, r * 2.62, r * 0.29, MARBLE)
    c.lathe(
        x,
        y,
        [
            (z + 0.28 * r, 1.221 * r),
            (z + 0.46 * r, 1.231 * r),
            (z + 0.566 * r, r),
            (z + 0.731 * r, r * 1.087),
            (z + 0.81 * r, r * 0.986),
            (z + 0.43 * h, 0.967 * r),
            (z + h - 1.341 * r, 0.838 * r),
            (z + h - 1.255 * r, 1.026 * r),
            (z + h - 1.154 * r, 0.864 * r),
            (z + h - 0.35 * r, 1.223 * r),
        ],
        WHITE if ornate else MARBLE,
        13 if ornate else 9,
    )
    f.b(x, y, z + h - 0.389 * r, 2.7 * r, 2.65 * r, 0.389 * r, WHITE)
    if ornate:
        for j in range(7):
            a = pi * (1 + j / 6)
            p, q = cos(a), sin(a)
            c.limb(
                (x + 0.927 * r * p, y + 0.927 * r * q, z + h - 1.207 * r),
                (x + 1.33 * r * p, y + 1.33 * r * q, z + h - 0.569 * r),
                0.103 * r,
                0.236 * r,
                ASH,
                5,
            )
        for s in (-1, 1):
            orb(
                f,
                x + s * r,
                y - r * 1.21,
                z + h - 0.502 * r,
                r * 0.344,
                r * 0.242,
                r * 0.329,
                MARBLE,
                7,
            )


def body():
    a, b = JOINT
    # The connecting offices retain the original level at their southern edge.
    F.plate((*a, 21.729), (*b, 21.729), (*b, HEIGHT), (*a, HEIGHT), SHADE)
    volume(
        F,
        [
            (-19.29, 0.376),
            (-2.01, 0.376),
            (-2.01, 1.469),
            (2.01, 1.469),
            (2.01, 0.376),
            (19.276, 0.376),
            (19.276, 16.482),
            b,
            a,
            (-18.165, 17.698),
            (-18.165, 2.24),
            (-19.29, 2.22),
        ],
        0,
        21.729,
        ASH,
        LEAD,
    )
    F.b(0, 0.957, 8.207, 4.132, 1.162, 13.519, ASH)
    for s in (-1, 1):
        x = s * 17.231
        F.b(x, 0.856, 0, 4.174, 2.019, 21.52, ASH)
        for y, z, w, d, h, m in [
            (0.26, 0.115, 4.367, 1.234, 0.253, MARBLE),
            (0.083, 2.443, 4.341, 0.947, 0.197, WHITE),
            (0.062, 2.624, 4.302, 1.125, 0.24, ASH),
            (0.097, 8.361, 4.491, 1.207, 0.252, WHITE),
            (0.088, 8.631, 4.373, 0.881, 0.637, ASH),
            (0.096, 9.246, 4.612, 1.301, 0.251, WHITE),
            (0.023, 15.533, 4.432, 1.116, 0.631, MARBLE),
            (0.064, 16.154, 4.686, 1.303, 0.215, WHITE),
        ]:
            F.b(x, y, z, w, d, h, m)
        for z, w, h in [
            (3.862, 0.634, 1.388),
            (11.911, 0.727, 1.534),
            (17.688, 0.818, 0.787),
        ]:
            grid(F, x, -0.217, z, w, h, WINDOW, 1, 3 if h > 1 else 1, 0.034)
            frame(F, x, -0.281, z, w + 0.062, h + 0.065, MARBLE, 0.104)
        for dx in [-1.675, 1.675]:
            for z, h in [(2.86, 5.526), (9.49, 6.611)]:
                F.b(x + dx, -0.267, z, 0.336, 0.292, h, WHITE)
                F.b(x + dx, -0.289, z + h - 0.629, 0.488, 0.377, 0.57, ASH)
                F.b(x + dx, -0.293, z + h - 0.247, 0.676, 0.471, 0.18, WHITE)
        grid(F, x, -0.238, 0.773, 0.61, 0.991, IRON, 3, 3, 0.041)
        F.b(x, -0.274, 18.839, 1.447, 0.305, 0.134, WHITE)
    for z, d, h, m in [
        (2.427, 0.79, 0.282, WHITE),
        (2.717, 0.653, 0.274, MARBLE),
        (8.296, 0.938, 0.22, WHITE),
        (8.502, 0.749, 0.823, ASH),
        (9.277, 1.104, 0.223, WHITE),
    ]:
        if z < 3:
            for s in (-1, 1):
                F.b(s * 8.631, 0.374 - d / 2, z, 13.214, d + 0.049, h, m)
        else:
            F.b(0, 0.374 - d / 2, z, 30.483, d + 0.049, h, m)


def balustraded_ledge(f, x):
    y = -0.666
    w = 4.441
    f.b(x, -0.114, 9.423, w + 0.159, 1.106, 0.152, MARBLE)
    for z in (9.597, 9.76, 10.374, 10.514):
        f.b(x, y, z, w, 0.069, 0.05, STEEL)
    for j in range(13):
        a = x + w * (j / 12 - 0.5)
        f.b(a, y, 9.608, 0.039, 0.035, 0.921, IRON)
        if j:
            q = a - w / 24
            for s in (-1, 1):
                f.bar((q, y, 9.756), (q + 0.155 * s, y, 10.073), 0.032, BRONZE)
                f.bar((q + 0.155 * s, y, 10.073), (q, y, 10.392), 0.033, BRONZE)
    for j in range(12):
        u = x + w * ((j + 0.5) / 12 - 0.5)
        for k in range(8):
            a, b = pi * k / 4, pi * (k + 1) / 4
            f.bar(
                (u + 0.113 * cos(a), y - 0.022, 10.068 + 0.166 * sin(a)),
                (u + 0.113 * cos(b), y - 0.022, 10.068 + 0.166 * sin(b)),
                0.021,
                IRON,
            )
        f.b(u, y - 0.025, 10.016, 0.087, 0.054, 0.1, STEEL)
    for s in (-1, 1):
        cast(f).lathe(
            x + s * w / 2,
            y,
            [(10.508, 0.043), (10.586, 0.072), (10.749, 0.019)],
            BRONZE,
            7,
        )
        f.b(x + s * w * 0.5, -0.185, 10.49, 0.044, 1.006, 0.048, IRON)


def triplet(f, x, z, h, seed, upper=False):
    y = 0.299
    pitch = 1.266
    for j in (-1, 0, 1):
        a = x + pitch * j
        m = [WINDOW, DIM, GLASS, WINDOW, WARM, WINDOW][(seed + 3 * j + upper) % 6]
        grid(f, a, y, z, 1.119, h, m, 1, 1, 0.061)
        if upper:
            grid(
                f,
                a,
                y - 0.011,
                z + h + 0.184,
                1.121,
                0.863,
                WINDOW if seed % 3 else DIM,
                1,
                1,
            )
        else:
            f.wall(a, y - 0.044, z + h * 0.616, 1.123, 0.071, BRONZE)

        for s in (-1, 1):
            f.b(a + 0.521 * s, y - 0.036, z, 0.057, 0.083, h, OAK)
    for a in (-1.898, -0.633, 0.633, 1.898):
        order(f, x + a, 0.047, z - 0.029, h + 0.102, 0.147, False)
        if upper:
            f.b(x + a, 0.118, z + h + 0.14, 0.149, 0.389, 1.015, WHITE)
            f.b(x + a, 0.054, z + h + 0.818, 0.265, 0.426, 0.205, MARBLE)
    f.b(x, 0.128, z - 0.193, 4.285, 0.761, 0.208, WHITE)
    f.b(x, 0.155, z + h + 0.056, 4.137, 0.548, 0.149, WHITE)
    if upper:
        f.b(x, 0.13, z + h + 1.042, 4.439, 0.672, 0.135, MARBLE)
        f.b(x, 0.175, z - 0.855, 1.047, 0.429, 0.532, ASH)
        f.b(x, 0.018, z - 0.801, 0.743, 0.174, 0.409, MARBLE)


def cellar(f, x):
    arch(f, x, -0.087, 0.73, 1.826, 1.062, 0.132, 0.411, MARBLE, 18, IRON)
    f.wall(x, 0.274, 0.154, 3.679, 0.612, IRON)
    for j in range(-5, 6):
        u = 0.318 * j
        f.b(
            x + u,
            0.152,
            0.156,
            0.035,
            0.062,
            0.569 + 1.073 * (1 - (u / 1.841) ** 2) ** 0.5,
            BRONZE,
        )
    for i in range(9):
        a = (i + 0.5) * pi / 9
        f.bar(
            (x + 1.853 * cos(a), -0.096, 0.73 + 1.076 * sin(a)),
            (x + 2.267 * cos(a), -0.085, 0.73 + 1.556 * sin(a)),
            0.027,
            SHADE,
        )
    f.b(x, -0.083, 1.725, 0.491, 0.315, 0.519, ASH)


class Carving(grinling.Clay):
    """A minimum section keeps the fingers resolvable in packed floats."""

    def tube(self, knots, *args, **kwargs):
        super().tube(
            [(q, max(a, 0.00895), max(b, 0.00895)) for q, a, b in knots],
            *args,
            **kwargs,
        )


def portrait(f, x, index):
    """Carve the full-height figures into the four piers and the west return."""
    f.b(x, -0.581, 16.397, 1.056, 0.215, 2.538, SHADE)
    for s in (-1, 1):
        f.b(x + s * 0.522, -0.719, 16.384, 0.107, 0.244, 2.635, WHITE)
    f.b(x, -0.682, 16.384, 1.113, 0.542, 0.117, WHITE)
    f.b(x, -0.737, 16.505, 0.704, 0.447, 0.111, MARBLE)
    f.b(x, -0.603, 18.889, 1.233, 0.402, 0.131, WHITE)
    # Relief coordinates in the carving routines run right, up and out.
    g = f.at(x, -0.846, pi / 2)
    a = cast(g)
    c = Carving(a, 0, 16.58 - grinling.BASE, grinling.FACE, 2.112, (-1) ** index)
    hand = [
        (-0.019, 0.616, 0.145),
        (-0.058, 0.731, 0.097),
        (0.031, 0.565, 0.14),
        (-0.043, 0.791, 0.127),
        (-0.026, 0.652, 0.092),
    ][index]
    other = [
        (-0.144, 0.439, 0.049),
        (-0.123, 0.419, 0.056),
        (-0.151, 0.518, 0.137),
        (-0.121, 0.469, 0.061),
        (-0.093, 0.414, 0.08),
    ][index]
    grinling.person(
        c,
        (0.013, 0.489, 0),
        (-0.009, 0.748, 0.007),
        (-0.022, 0.913, 0.057),
        ((index % 3 - 1) * 0.32, -0.128, 1),
        [((0.142, 0.562, 0.042), hand), ((-0.146, 0.588, 0.042), other)],
        [
            ((0.089, 0.299, 0.028), (0.106, 0.041, 0.04), (0.026, 0, 0.09)),
            ((-0.068, 0.277, -0.003), (-0.093, 0.039, 0.076), (-0.023, 0, 0.1)),
        ],
        style="beard" if index in (0, 1, 4) else "plain",
        armour=False,
    )
    c.tube(
        [
            ((0, 0.791, -0.009), 0.132, 0.047),
            ((0, 0.557, -0.058), 0.118, 0.063),
            ((0.006, 0.287, -0.076), 0.143, 0.072),
            ((0.011, 0.102, -0.081), 0.157, 0.039),
        ],
        n=19,
        folds=6,
        depth=0.27,
    )
    if index in (0, 2, 4):
        f.b(x - 0.191 * (-1) ** index, -1.081, 17.389, 0.285, 0.098, 0.379, ASH)
        f.b(x - 0.191 * (-1) ** index, -1.11, 17.683, 0.294, 0.091, 0.044, WHITE)


def vault(f, x, side=False):
    """Five large archivolts over the recessed tripartite windows."""
    z = 16.204
    r = 2.311
    for a, b, w, d, m in [
        (-0.628, 2.476, 0.095, 0.992, MARBLE),
        (-0.691, 2.568, 0.089, 0.206, WHITE),
        (-0.589, 2.655, 0.127, 0.951, ASH),
        (-0.674, 2.786, 0.103, 0.198, WHITE),
    ]:
        arch(f, x, a, z, r + b - 2.476, b, w, d, m, 24)
    # Back the carved spandrels continuously up to the frieze.
    for j in range(32):

        def point(i):
            a = pi * i / 32
            return x + 2.741 * cos(a), -0.506, z + 2.894 * sin(a)

        a, b = point(j), point(j + 1)
        f.plate(a, b, (b[0], -0.506, 19.558), (a[0], -0.506, 19.558), ASH)
    f.b(x, -0.654, 18.635, 0.287, 0.391, 0.584, MARBLE)
    orb(f, x, -0.829, 18.887, 0.131, 0.096, 0.148, WHITE, 8)
    f.b(x, -0.713, 19.114, 0.373, 0.221, 0.118, PALE)
    for t in (-1, 1):
        f.bar(
            (x, t * 0.023 - 0.824, 18.783), (x + t * 0.106, -0.808, 18.587), 0.051, ASH
        )
    grid(f, x, 0.263, 16.618, 1.31, 1.194, WINDOW, 1, 1)
    frame(f, x, 0.122, 16.607, 1.356, 1.217, MARBLE, 0.195)
    f.b(x, 0.013, 18.042, 2.033, 0.457, 0.132, WHITE)
    for s in (-1, 1):
        u = x + s * 1.438
        f.b(u, 0.063, 16.389, 0.778, 0.536, 0.177, ASH)
        # Paired seated reliefs and carved foliage fill the lunette.
        orb(f, u, -0.087, 16.963, 0.269, 0.209, 0.384, MARBLE)
        c = cast(f)
        orb(f, u + s * 0.169, -0.092, 17.518, 0.148, 0.126, 0.133, ASH)
        c.limb(
            (u + 0.045 * s, -0.175, 17.227),
            (u - 0.031 * s, -0.221, 16.763),
            0.208,
            0.227,
            WHITE,
        )
        c.limb(
            (u - 0.022 * s, -0.187, 16.791),
            (u - 0.306 * s, -0.256, 16.809),
            0.155,
            0.127,
            MARBLE,
        )
        c.limb(
            (u - 0.298 * s, -0.256, 16.841),
            (u - 0.392 * s, -0.289, 16.566),
            0.149,
            0.074,
            MARBLE,
        )
        c.limb(
            (u + 0.148 * s, -0.309, 17.176),
            (u + 0.153 * s, -0.373, 16.933),
            0.077,
            0.064,
            ASH,
        )
        c.limb(
            (u + 0.153 * s, -0.373, 16.933),
            (u - 0.166 * s, -0.406, 17.065),
            0.066,
            0.041,
            ASH,
        )
        f.b(u - 0.213 * s, -0.368, 16.989, 0.237, 0.144, 0.076, WHITE)
        for j in range(4):
            f.bar(
                (u + (0.185 - j * 0.067) * s, -0.307, 16.813),
                (u + (0.061 - j * 0.134) * s, -0.342, 16.58),
                0.045,
                ASH,
            )
        orb(f, u + s * 0.108, -0.117, 17.412, 0.139, 0.116, 0.176, WHITE)
        cast(f).limb(
            (u, -0.231, 16.746), (u - s * 0.438, -0.284, 16.571), 0.151, 0.088, WHITE
        )
        cast(f).limb(
            (u + s * 0.036, -0.269, 17.112),
            (u - s * 0.327, -0.274, 17.261),
            0.084,
            0.067,
            ASH,
        )
        for j in range(3):
            a = x + s * (1.282 + j * 0.447)
            roses(f, a, -0.569, 19.122 - j * 0.179, 0.181 + j * 0.024)
            for sign in (-1, 1):
                f.bar(
                    (a, -0.56, 18.994 - j * 0.174),
                    (a + sign * 0.128, -0.578, 18.854 - j * 0.214),
                    0.054,
                    MARBLE,
                )
        f.bar(
            (x + s * 2.382, -0.568, 17.671),
            (x + s * 2.382, -0.568, 19.224),
            0.069,
            WHITE,
        )
        f.bar(
            (x + s * 0.838, -0.561, 19.242),
            (x + s * 2.382, -0.561, 19.242),
            0.071,
            WHITE,
        )
        f.b(x + s * 2.356, -0.55, 18.871, 0.27, 0.12, 0.257, PALE)
        for j in range(9):
            a = 0.137 * j + 0.146
            q, r = cos(a) * s, sin(a)
            f.bar(
                (x + 2.311 * q, -0.613, z + 2.476 * r),
                (x + 2.311 * q, 0.303, z + 2.476 * r),
                0.031,
                SHADE,
            )
    if not side and x != 0:
        balustraded_ledge(f, x)


def orders(f, x):
    f.b(x, -0.049, 2.964, 1.253, 0.843, 5.46, ASH)
    f.b(x, -0.092, 9.49, 1.301, 0.946, 6.926, ASH)
    f.b(x, -0.157, 16.352, 0.845, 0.952, 3.181, ASH)
    for s in (-1, 1):
        u = x + 0.561 * s
        order(f, u, -0.539, 2.996, 5.308, 0.298)
        order(f, u, -0.61, 9.501, 6.139, 0.326)
    for z, w, d, h, m in [
        (2.846, 1.937, 1.531, 0.242, WHITE),
        (8.266, 2.062, 1.209, 0.244, WHITE),
        (8.491, 1.977, 1.211, 0.846, ASH),
        (9.282, 2.126, 1.374, 0.257, WHITE),
        (15.59, 2.097, 1.394, 0.225, WHITE),
        (15.759, 1.94, 1.156, 0.333, ASH),
        (16.075, 2.151, 1.428, 0.286, WHITE),
    ]:
        f.b(x, -0.293, z, w, d, h, m)
    for j in (-1, 0, 1):
        roses(f, x + 0.486 * j, -0.935, 8.891, 0.21)


def facade():
    f = F.at(0, 0, 0, 1)
    for j, x in enumerate(CENTRES):
        if j != 2:
            triplet(f, x, 3.747, 3.596, j)
            cellar(f, x)
            for i in range(-4, 5):
                roses(f, x + 0.432 * i, -0.403, 8.847, 0.174)
        triplet(f, x, 10.998, 3.263, j, True)
        vault(f, x)
    for j in range(6):
        x = BAY * (j - 2.5)
        orders(f, x)
        if 0 < j < 5:
            portrait(f.at(0, 0, 0, 1), x, j - 1)


def lantern(f, x, y):
    c = cast(f)
    f.b(x, y, 1.95, 0.986, 0.927, 1.131, ASH)
    for z, w, h in [
        (3.046, 1.016, 0.127),
        (3.172, 0.953, 0.104),
        (3.276, 0.869, 0.144),
    ]:
        f.b(x, y, z, w, w, h, STEEL)
    c.lathe(
        x,
        y,
        [
            (3.419, 0.424),
            (3.627, 0.423),
            (3.689, 0.456),
            (3.811, 0.378),
            (3.926, 0.244),
            (4.893, 0.153),
            (5.082, 0.189),
            (5.129, 0.133),
            (5.839, 0.111),
            (5.905, 0.192),
            (5.988, 0.204),
            (6.171, 0.348),
            (6.229, 0.316),
        ],
        IRON,
        16,
    )
    # Twin dolphins arch around the shaft above the cast metal plinth.
    for s in (-1, 1):
        orb(f, x + s * 0.286, y - 0.061, 3.932, 0.157, 0.191, 0.196, STEEL)
        c.limb(
            (x + s * 0.311, y - 0.079, 3.988),
            (x + s * 0.257, y - 0.084, 4.293),
            0.163,
            0.112,
            IRON,
        )
        c.limb(
            (x + s * 0.257, y - 0.084, 4.293),
            (x + s * 0.109, y - 0.109, 4.598),
            0.115,
            0.043,
            STEEL,
        )
        f.bar(
            (x + s * 0.119, y - 0.086, 4.565),
            (x + s * 0.197, y - 0.044, 4.693),
            0.079,
            STEEL,
        )
    for z, r in [(4.777, 0.229), (5.384, 0.177), (5.726, 0.157)]:
        c.lathe(x, y, [(z, r), (z + 0.052, r + 0.032), (z + 0.111, r)], BRONZE, 12)
    orb(f, x, y, 6.586, 0.439, 0.439, 0.497, LAMP, 18)
    c.lathe(
        x, y, [(6.991, 0.349), (7.119, 0.163), (7.147, 0.121), (7.272, 0.042)], IRON, 16
    )
    c.lathe(x, y, [(6.535, 0.452), (6.594, 0.467), (6.643, 0.45)], STEEL, 18)
    for i in range(6):
        u, v = cos(tau * i / 6), sin(tau * i / 6)
        for (z, r), (a, b) in pairwise(
            [
                (6.167, 0.32),
                (6.341, 0.417),
                (6.578, 0.459),
                (6.782, 0.419),
                (7.008, 0.288),
            ]
        ):
            f.bar((x + r * u, y + r * v, z), (x + b * u, y + b * v, a), 0.033, IRON)


def entrance():
    f = F.at(0, 0, 0, 3)
    # The fourteen risers and plinth sit entirely behind the Embankment footway.
    for j in range(14):
        y = -5.054 + 0.286 * j
        f.b(0, y, 0.095, 4.022, 0.289, (j + 1) * 0.163, ASH)
        f.b(0, y - 0.137, 0.071 + (j + 1) * 0.163, 4.042, 0.068, 0.043, WHITE)
    f.b(0, 0.177, 0.098, 4.125, 2.586, 2.283, MARBLE)
    for s in (-1, 1):
        x = 2.419 * s
        f.b(x, -3.084, 0, 0.884, 4.937, 2.265, ASH)
        f.b(x, -3.084, 2.254, 0.977, 5.062, 0.134, WHITE)
        f.b(x, -5.014, 0.074, 1.161, 1.124, 2.978, ASH)
        f.b(x, -5.014, 0.112, 1.325, 1.215, 0.29, SHADE)
        f.b(x, -5.014, 2.943, 1.195, 1.121, 0.179, WHITE)
        f.b(x, -5.602, 2.521, 0.751, 0.073, 0.269, IRON)
        f.sign("J.P.MORGAN", x, -5.644, 2.613, 0.644, 0.076, MARBLE)
        lantern(f, x, -5.009)
        for j in range(4):
            f.b(x, -4.188 + j * 0.983, 0.077, 0.986, 0.772, 2.56, MARBLE)
            for t in range(8):
                f.b(
                    x, -4.465 + j * 0.983 + t * 0.076, 2.593, 0.052, 0.035, 0.526, STEEL
                )
        f.b(x, -2.47, 3.086, 0.079, 3.97, 0.084, IRON)
    # The lintel is supported by full-depth jambs. The fanlight sits in deep shade.
    for s in (-1, 1):
        f.b(s * 1.785, 0.354, 2.25, 0.57, 2.236, 3.407, STONE)
        f.b(s * 1.719, -0.632, 2.347, 0.324, 0.389, 3.186, MARBLE)
        f.b(s * 1.781, -0.617, 5.253, 0.598, 0.508, 0.194, WHITE)
    arch(f, 0, -0.908, 5.548, 1.54, 1.61, 0.211, 2.169, ASH, 24, DIM)
    arch(f, 0, -0.973, 5.548, 1.776, 1.841, 0.142, 0.492, WHITE, 24)
    for i in range(17):
        a = i * pi / 16
        f.bar(
            (0, 1.197, 5.535),
            (1.542 * cos(a), 1.197, 5.535 + 1.598 * sin(a)),
            0.048,
            BRONZE,
        )
    arch(f, 0, 1.165, 5.536, 0.773, 0.801, 0.05, 0.047, BRONZE, 16)
    f.b(0, 1.247, 2.36, 3.133, 0.283, 3.191, OAK)
    for j in range(4):
        x = (j - 1.5) * 0.723
        grid(f, x, 1.088, 3.457, 0.521, 1.527, DIM, 1, 2, 0.044)
        for z, h in [(2.617, 0.57), (5.037, 0.254)]:
            f.b(x, 1.093, z, 0.578, 0.073, h, BRONZE)
            f.b(x, 1.036, z + 0.044, 0.481, 0.061, h - 0.098, OAK)
    for s in (-1, 1):
        f.b(s * 0.107, 1.031, 3.322, 0.047, 0.126, 0.743, 166)
        order(f, s * 2.504, -1.066, 2.414, 5.772, 0.334)
        f.b(s * 2.468, -0.884, 8.126, 1.073, 1.487, 0.976, ASH)
    for z, w, d, h, m in [
        (8.074, 6.129, 2.271, 0.228, WHITE),
        (8.294, 5.958, 2.17, 0.217, SHADE),
        (8.475, 6.078, 2.266, 0.684, MARBLE),
        (9.132, 6.341, 2.417, 0.144, WHITE),
        (9.26, 6.463, 2.494, 0.182, MARBLE),
    ]:
        f.b(0, -0.741, z, w, d, h, m)
    f.sign("CITY OF LONDON SCHOOL", 0, -1.887, 8.657, 5.012, 0.303, SHADE, 0.102)
    for s in (-1, 1):
        f.b(s * 2.243, -1.255, 10.506, 0.059, 1.236, 0.055, IRON)
        f.b(s * 2.243, -1.255, 9.662, 0.056, 1.236, 0.049, IRON)
        for j in range(9):
            f.b(s * 2.243, -1.832 + j * 0.137, 9.659, 0.029, 0.029, 0.866, IRON)
    balustraded_ledge(f.at(0, -1.179), 0)
    f.b(0, -0.951, 7.119, 0.487, 0.343, 0.673, MARBLE)
    f.b(0, 0.083, 7.569, 4.072, 2.119, 0.578, MARBLE)
    for j in range(11):
        u = (j - 5) * 0.127
        f.bar((u * 0.164, -1.027, 7.316), (u * 1.301, -1.021, 7.718), 0.029, SHADE)
    for j in range(4):
        for s in (-1, 1):
            q = s * (2.1 + j * 0.202)
            f.b(q, -0.063, 7.434, 0.112, 1.177, 0.34, WHITE)
    # Forecourt and the low parapet above the two pairs of cellar lights.
    f.flat(0, -2.987, 0.092, 39.286, 6.719, 105)
    for s in (-1, 1):
        q = 10.782 * s
        f.b(q, -3.173, 0.101, 15.709, 0.451, 0.682, ASH)
        f.b(q, -3.173, 0.782, 15.942, 0.569, 0.127, WHITE)
        for j in range(11):
            f.b(s * (3.26 + j * 1.493), -3.191, 0.129, 0.019, 0.448, 0.629, SHADE)
        for x in (3.206, 10.876, 18.596):
            f.b(x * s, -3.169, 0.111, 0.512, 0.672, 0.944, STONE)
            f.b(x * s, -3.169, 1.047, 0.617, 0.714, 0.081, WHITE)
        f.b(s * 18.604, -1.485, 0.106, 0.525, 3.412, 0.706, STONE)
        f.b(s * 18.604, -1.485, 0.807, 0.613, 3.478, 0.111, WHITE)
    # Tie the lower court to the north margin of the packed Cycleway 3.
    curb = [(-19.643, -9.237), (0.807, -9.064), (10.106, -8.901), (19.643, -7.261)]
    for a, b in pairwise(curb):
        f.plate(
            (*a, 0.292), (*b, 0.292), (b[0], -6.346, 0.092), (a[0], -6.346, 0.092), 105
        )
        g, w = edge(f, a, b)
        g.b(0, 0.083, 0.018, w, 0.149, 0.293, 106)
        for i in range(1, int(w)):
            g.flat(i - w / 2, 0.08, 0.313, 0.019, 0.142, 104)
        for s in (-1, 1):
            x = w * 0.277 * s
            g.flat(x, 0.077, 0.314, 0.451, 0.121, 104)
            for i in range(6):
                g.flat(x + (i - 2.5) * 0.065, 0.077, 0.317, 0.017, 0.117, 106)
    for i in range(24):
        f.flat(-18.345 + i * 1.605, -5.073, 0.097, 0.021, 2.302, 106)
    for x in (-8.153, 11.671):
        f.flat(x, -4.86, 0.102, 1.296, 0.903, 104)
        f.flat(x, -4.86, 0.106, 1.225, 0.857, 106)
        for j in range(6):
            f.flat(x + 0.203 * (j - 2.5), -4.86, 0.109, 0.016, 0.821, 104)
    # A modest stone tablet beside the western stair pier.
    f.b(-3.977, -3.488, 0.268, 0.725, 0.231, 0.592, WHITE)
    f.sign("CITY OF LONDON SCHOOL", -3.977, -3.617, 0.708, 0.583, 0.042, BRONZE)
    for i in range(6):
        f.wall(
            -3.977, -3.615, 0.378 + 0.049 * i, 0.494 if i % 2 else 0.397, 0.011, SHADE
        )
    for j in range(19):
        x = (j - 9) * 0.261
        f.b(x, -0.86, 8.027, 0.119, 0.477, 0.105, WHITE)
    for s in (-1, 1):
        for x in (1.237, 1.437, 1.645):
            f.b(s * x, 1.037, 2.392, 0.119, 0.122, 3.196, BRONZE)
        orb(f, s * 0.172, 0.979, 3.672, 0.072, 0.069, 0.074, 166)
        f.b(s * 2.08, -1.117, 6.943, 0.196, 0.361, 1.263, WHITE)


def sides():
    """The western return carries More. The east has shallower stone reveals."""
    for s in [-1, 1]:
        g = F.at(19.285 if s > 0 else -18.163, 8.561, s * pi / 2, 4)
        f = g.at(0, -0.286)
        for z, w, h in [
            (2.448, 0.469, 0.239),
            (3.195, 0.337, 0.173),
            (8.977, 0.523, 0.249),
            (9.391, 0.452, 0.154),
            (19.396, 0.614, 0.311),
            (20.191, 0.718, 0.278),
            (20.817, 0.842, 0.453),
            (21.462, 0.708, 0.279),
        ]:
            f.b(0, 0.291, z, 16.541, w, h, MARBLE)
        f.b(0, 0.163, 2.671, 16.615, 0.32, 16.698, ASH)
        for z in (2.819, 9.291):
            f.b(0, -0.121, z, 16.061, 0.423, 0.193, WHITE)
        f.b(-6.837 * s, -0.196, 2.684, 2.571, 0.743, 16.73, STONE)
        frame(f, -6.794 * s, -0.609, 10.861, 0.498, 1.426, WHITE, 0.106)
        grid(f, -6.794 * s, -0.584, 10.861, 0.453, 1.393, WINDOW, 1, 2)
        for j in range(2):
            x = s * (-1.917 + j * 6.643)
            if s == -1:
                triplet(f.at(0, -0.362), x, 3.813, 3.387, j)
                triplet(f.at(0, -0.362), x, 10.998, 3.263, j, True)
                vault(f.at(0, -0.358), x, True)
            else:
                for z, h in [(3.589, 3.82), (10.101, 4.873)]:
                    grid(f, x, -0.079, z, 5.054, h, WINDOW, 3, 1, 0.091)
                    for k in range(4):
                        f.b(
                            x + 1.684 * (k - 1.5),
                            -0.115,
                            z,
                            0.221,
                            0.212,
                            h + 0.739,
                            MARBLE,
                        )
                    f.b(x, -0.151, z + h, 5.298, 0.417, 0.251, WHITE)
                    if z > 9:
                        grid(f, x, -0.076, z + h + 0.252, 5.062, 0.916, GLASS, 3, 1)
                        arch(
                            f,
                            x,
                            -0.207,
                            16.174,
                            2.51,
                            2.521,
                            0.183,
                            0.201,
                            MARBLE,
                            pane=STONE,
                        )
                        frame(f, x, -0.264, 16.327, 1.039, 1.549, MARBLE, 0.167)
                        grid(f, x, -0.138, 16.33, 1.018, 1.526, WINDOW, 1, 2)
            grid(f, x, -0.051, 0.591, 1.497, 1.262, IRON, 4, 3)
        if s == -1:
            q = f.at(0, 0.057)
            orders(q, 1.399 * s)
            portrait(q, 1.399 * s, 4)
            for x in (5.112, -7.734):
                for z in (2.792, 9.286):
                    f.b(x, -0.361, z, 0.936, 1.054, 0.244, MARBLE)
                order(f, x, -0.551, 9.494, 6.121, 0.257)
                order(f, x, -0.539, 3.021, 5.677, 0.278)
        # Dark discharge pipes on the stone returns.
        for x in (s * 1.352, s * 7.743):
            cast(f).lathe(x, -0.426, [(0.219, 0.089), (20.963, 0.093)], STEEL, 9)
            for j in range(8):
                f.b(x, -0.279, 0.721 + j * 2.718, 0.243, 0.42, 0.103, BRONZE)
    # The school joins the modern rear. The upper blind bays are estimated.
    for x, y, w in [(-17.636, 17.512, 1.081), (13.936, 16.403, 10.572)]:
        f = F.at(x, y, pi, 4)
        for j in range(1 if x < 0 else 3):
            u = 0 if x < 0 else (j - 1) * 3.171
            for z, h in ((4.161, 3.862), (11, 4.724)):
                grid(f, u, -0.118, z, 0.732 if x < 0 else 1.603, h, WINDOW, 2, 3)
                frame(f, u, -0.224, z, 0.763 if x < 0 else 1.701, h, STONE)
        f.b(0, -0.156, 19.78, w, 0.559, 0.384, MARBLE)


def frieze():
    f = F.at(0, 0, 0, 1)
    for z, h, d, m in [
        (19.355, 0.163, 1.269, MARBLE),
        (19.52, 0.619, 1.01, ASH),
        (20.124, 0.154, 1.215, WHITE),
        (20.257, 0.494, 0.994, SHADE),
        (20.739, 0.233, 1.496, WHITE),
        (20.964, 0.281, 1.178, STONE),
    ]:
        f.b(0, 0.374 - d / 2, z, 39.094, d, h, m)
    for j in range(58):
        x = (j - 28.5) * 0.674
        f.b(x, -0.761, 20.281, 0.214, 0.36, 0.426, PALE)
        f.b(x, -0.876, 20.452, 0.289, 0.354, 0.216, WHITE)
    for j in range(41):
        f.b((j - 20) * 0.934, -0.319, 19.602, 0.044, 0.055, 0.472, PALE)
    balustrade(f, 0, -0.254, 21.212, 30.891)
    for s in [-1, 1]:
        x = s * 17.317
        f.b(x, -0.261, 21.208, 4.256, 0.548, 0.699, MARBLE)
        f.b(x, -0.371, 21.881, 4.54, 0.608, 0.119, WHITE)
        for j in range(3):
            f.b(x + (j - 1) * 1.862, -0.293, 21.899, 0.466, 0.543, 0.552, MARBLE)


STONE, PALE = 171, 182


def corner_tower(f):
    """Two stacked open lanterns, seen through paired stone columns."""
    c = cast(f)
    c.lathe(
        0,
        0,
        [
            (21.472, 1.949),
            (22.017, 1.957),
            (22.061, 1.743),
            (23.316, 1.689),
            (23.409, 1.843),
            (23.622, 1.839),
        ],
        ASH,
        8,
        pi / 8,
    )
    for j in range(8):
        g = f.at(0, 0, tau * j / 8)
        g.b(0, -1.611, 22.146, 1.031, 0.219, 0.953, WHITE)
        g.b(0, -1.698, 22.247, 0.829, 0.109, 0.684, MARBLE)
        order(g, 0, -1.564, 23.601, 2.946, 0.143, False)
        h = g.at(0, 0, pi / 8)
        if j % 2 == 0:
            h.b(0, -1.529, 22.934, 0.331, 0.428, 3.512, ASH)
    c.lathe(
        0,
        0,
        [
            (26.526, 1.792),
            (26.638, 1.851),
            (26.734, 1.901),
            (26.918, 1.923),
            (26.983, 1.676),
            (27.201, 1.671),
        ],
        WHITE,
        8,
        pi / 8,
    )
    for j in range(4):
        h = f.at(0, 0, pi / 2 * j + pi / 4)
        h.b(0, -1.44, 27.181, 0.413, 0.398, 0.383, MARBLE)
        orb(h, 0, -1.448, 27.573, 0.221, 0.22, 0.208, ASH)
        cast(h).lathe(
            0, -1.448, [(27.68, 0.157), (27.836, 0.169), (28.064, 0.034)], WHITE, 8
        )
    c.lathe(
        0,
        0,
        [(27.181, 1.064), (27.433, 0.999), (27.522, 0.711), (27.611, 0.828)],
        ASH,
        16,
    )
    for j in range(8):
        h = f.at(0, 0, tau * j / 8)
        h.b(0, -0.616, 27.563, 0.121, 0.259, 2.011, WHITE)
        arch(
            h.at(0, 0, pi / 8), 0, -0.684, 29.171, 0.171, 0.276, 0.094, 0.236, MARBLE, 8
        )
    c.lathe(
        0,
        0,
        [(29.447, 0.723), (29.617, 0.806), (29.737, 0.848), (29.824, 0.749)],
        WHITE,
        16,
    )
    c.lathe(
        0,
        0,
        [
            (29.812, 0.737),
            (30.024, 0.742),
            (30.564, 0.564),
            (30.894, 0.231),
            (31.011, 0.121),
            (31.091, 0.168),
            (31.149, 0.13),
        ],
        LEAD,
        16,
    )
    for j in range(8):
        h = f.at(0, 0, tau * j / 8)
        h.bar((0, -0.721, 29.906), (0, -0.57, 30.576), 0.055, EDGE)
        h.bar((0, -0.57, 30.576), (0, -0.128, 31.055), 0.049, EDGE)
    c.lathe(
        0,
        0,
        [(31.113, 0.097), (31.376, 0.124), (31.442, 0.058), (32.437, 0.017)],
        169,
        8,
    )
    orb(f, 0, 0, 31.776, 0.102, 0.102, 0.152, 169)


def fleche(f):
    c = cast(f)
    c.lathe(
        0,
        0,
        [
            (30.49, 1.442),
            (33.052, 1.45),
            (33.15, 1.589),
            (33.291, 1.612),
            (33.439, 1.467),
            (33.591, 1.526),
        ],
        SLATE,
        8,
        pi / 8,
    )
    for j in range(8):
        g = f.at(0, 0, tau * j / 8)
        g.b(0, -1.342, 31.139, 0.896, 0.087, 1.582, LEAD)
        g.b(0, -1.386, 31.273, 0.718, 0.034, 1.349, BRONZE)
        for s in (-1, 1):
            g.b(s * 0.482, -1.353, 31.052, 0.043, 0.077, 1.997, STEEL)
        g.b(0, -0.691, 33.476, 0.591, 0.271, 2.676, STEEL)
        order(g, 0, -1.19, 33.562, 2.759, 0.156, False)
        # Patinated dark metal sleeves leave the banded bases visible.
        cast(g).lathe(
            0,
            -1.19,
            [
                (33.553, 0.219),
                (33.743, 0.223),
                (33.814, 0.19),
                (36.072, 0.191),
                (36.209, 0.261),
                (36.328, 0.254),
            ],
            BRONZE,
            10,
        )
        arch(
            g.at(0, 0, pi / 8), 0, -1.24, 35.566, 0.322, 0.493, 0.164, 0.281, STEEL, 10
        )
    c.lathe(
        0,
        0,
        [
            (36.202, 1.261),
            (36.369, 1.508),
            (36.529, 1.516),
            (36.61, 1.311),
            (36.791, 1.207),
            (36.984, 1.188),
            (37.079, 1.318),
            (37.196, 1.306),
            (37.318, 1.04),
            (37.732, 0.864),
            (37.886, 0.839),
            (38.031, 1.093),
            (38.206, 1.093),
            (38.279, 0.868),
        ],
        BRONZE,
        16,
    )
    for j in range(8):
        h = f.at(0, 0, tau * j / 8)
        h.bar((0, -1.227, 36.747), (0, -0.834, 37.855), 0.094, EDGE)
        cast(h).lathe(
            0,
            -0.693,
            [(38.273, 0.136), (38.413, 0.104), (40.068, 0.09), (40.256, 0.162)],
            STEEL,
            8,
        )
        arch(
            h.at(0, 0, pi / 8), 0, -0.706, 39.734, 0.18, 0.341, 0.092, 0.111, BRONZE, 9
        )
    c.lathe(
        0,
        0,
        [
            (40.167, 0.732),
            (40.258, 0.921),
            (40.33, 0.967),
            (40.379, 0.87),
            (40.61, 0.833),
            (40.88, 0.691),
            (41.147, 0.386),
            (41.279, 0.214),
            (41.391, 0.232),
            (41.619, 0.146),
            (41.678, 0.172),
            (41.814, 0.071),
        ],
        LEAD,
        20,
    )
    c.lathe(
        0,
        0,
        [
            (41.579, 0.099),
            (41.983, 0.077),
            (42.131, 0.131),
            (42.286, 0.069),
            (43.097, 0.019),
        ],
        BRONZE,
        9,
    )
    orb(f, 0, 0, 42.321, 0.091, 0.091, 0.124, EDGE)


def dormer(f, arched=True):
    # Roof pitch behind the three lights, with chevron or segmental hood.
    for s in (-1, 1):
        x = s * 0.867
        mesh.tri(
            f.p(x, 0, 24.282), f.p(x, 0, 26.858), f.p(x, 2.579, 26.858), SLATE, f.k
        )
        f.b(x, 0.029, 24.297, 0.146, 0.241, 2.428, STEEL)
    f.b(0, 0.066, 24.271, 1.711, 0.167, 2.468, LEAD)
    f.b(0, -0.055, 24.274, 1.904, 0.391, 0.133, EDGE)
    grid(f, 0, -0.043, 24.587, 1.311, 1.923, WINDOW, 3, 5, 0.045)
    f.b(0, -0.031, 26.519, 1.712, 0.218, 0.146, STEEL)
    if arched:
        arch(f, 0, -0.249, 26.644, 1.015, 0.513, 0.174, 2.92, STEEL, 15, LEAD)
        arch(f, 0, -0.193, 26.64, 0.881, 0.373, 0.153, 0.197, LEAD, 15, BRONZE)
    else:
        a, b, c = (-1.124, -0.289, 26.634), (1.124, -0.289, 26.634), (0, -0.289, 27.297)
        mesh.tri(f.p(*a), f.p(*b), f.p(*c), LEAD, f.k)
        for p, q in [(a, c), (c, b)]:
            f.bar(p, q, 0.199, STEEL)
            f.plate(p, q, (q[0], 2.914, q[2]), (p[0], 2.914, p[2]), LEAD)


def roof():
    f = F.at(0, 0, 0, 5)

    # Match the slope changes at the eaves and the ridge measured behind them.
    def loop(x, a, b, z):
        return [(-x, a, z), (x, a, z), (x, b, z), (-x, b, z)]

    rings = [
        loop(19.26, 0.123, 16.42, 21.493),
        loop(19.236, 0.211, 16.36, 22.061),
        loop(18.056, 1.149, 15.625, 23.108),
        loop(10.166, 8.731, 9.462, 32.335),
    ]
    for a, b in pairwise(rings):
        mesh.shell([f.p(*p) for p in a], [f.p(*p) for p in b], LEAD, f.k)
    mesh.quad(*(f.p(*p) for p in rings[-1]), SLATE, f.k)
    for j in range(4):
        for a, b in pairwise(rings):
            f.bar(a[j], b[j], 0.161, SLATE)
    # Short, staggered course lines, following the actual roof rather than a flat mask.
    for j in range(1, 26):
        t = j / 26
        x = 18.056 - 7.89 * t
        y = 1.149 + 7.582 * t
        z = 23.108 + 9.227 * t
        f.bar((-x, y - 0.006, z), (x, y - 0.006, z), 0.03, SLATE)
    for s in (-1, 1):
        f.b(0, 9.096 + s * 0.298, 32.298, 20.766, 0.134, 0.282, EDGE)
        cast(f).lathe(
            s * 10.3,
            9.106,
            [(32.232, 0.129), (32.491, 0.213), (32.642, 0.092), (33.198, 0.019)],
            BRONZE,
            8,
        )
        for i in range(31):
            f.b(s * (1.47 + i * 0.279), 9.069, 32.359, 0.063, 0.083, 0.215, STEEL)
        for j in range(16):
            f.b(s * 19.075, 1.216 + j * 0.982, 21.834, 0.041, 0.045, 0.552, STEEL)
        for z in [22.151, 22.383]:
            f.b(s * 19.074, 8.482, z, 0.054, 15.201, 0.061, STEEL)
        dormer(f.at(s * 6.081, 2.013))
        corner_tower(F.at(s * 17.363, 1.341, 0, 6))
    dormer(f.at(0, 2.013), False)
    for s in (-1, 1):
        dormer(f.at(s * 16.953, 8.861, s * pi / 2), False)
    fleche(F.at(-0.215, 8.819, 0, 7))
    # The ventilating turret rises on the northern slope near John Carpenter Street.
    g = F.at(-10.616, 15.621, 0, 8)
    g.b(0, 0, 21.611, 2.243, 2.119, 8.836, ASH)
    for j in range(4):
        h = g.at(0, 0, j * pi / 2)
        arch(h, 0, -1.216, 31.331, 0.574, 0.609, 0.169, 0.16, WHITE, pane=STEEL)
        grid(h, 0, -1.155, 29.697, 1.128, 1.689, STEEL, 1, 11, 0.041)
        for s in [-1, 1]:
            h.b(s * 0.851, -0.937, 29.291, 0.387, 0.562, 2.594, MARBLE)
        h.b(0, -0.102, 31.831, 2.131, 1.966, 0.491, MARBLE)
        h.b(0, -1.126, 32.248, 2.431, 0.363, 0.224, WHITE)
    cast(g).lathe(
        0,
        0,
        [(32.441, 1.346), (32.537, 1.206), (32.964, 0.437), (33.099, 0.151)],
        MARBLE,
        8,
        pi / 8,
    )


def run():
    body()
    facade()
    entrance()
    sides()
    frieze()
    roof()
