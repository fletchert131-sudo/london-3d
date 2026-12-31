"""Nine Elms, London. KieranTimberlake's glass cube and OLIN's pond landscape.

Only exterior architecture and public landscape are represented. The
folded metal-backed film, north terrace, spiral meadow and granite cascade
are interpretations of the completed building. See Embassy.md.
"""

from itertools import pairwise
from math import cos, dist, hypot, pi, sin, tau
from random import Random

import shapely as sh
from bridges import tube
from district import data
from frontyards import shrub
from fulham import Frame
from mesh import cap, tri
from riverside import crown
from stockedge import casting, elevation

EXCLUDE = {360989833}
POND = 639008410
KEYS = (54804, 54805, 54806, 54807, 54822, 54823, 54824)
# The east-west eaves track the long sides of the mapped footprint. The
# bare glass is narrower than the mapped skirt, where the sails project.
CUBE = Frame(-3312.86, -3043.29, -0.018, KEYS[0])
SITE = Frame(-3313.1, -3043.6, 0, KEYS[4])
CAMERAS = [
    SITE.view("Nine Elms Lane", (18.87, 85.13, 2.17), (1.4, 0, 26.22), 66),
    SITE.view("Embassy pond", (9.82, 62.75, 1.96), (0, 24, 16.81), 66),
    SITE.view("Glass and waterfall", (48.81, 56.23, 2.13), (41, 32, 4.019), 48),
    SITE.view("Embassy garden", (71.79, -31.57, 2.23), (23.71, -15.28, 17.47), 57),
    SITE.view("Meadow and oak seats", (-26.6, 54.34, 1.92), (18.93, 27.15, 11.47), 58),
    SITE.view("Pond walk", (24.27, 62.17, 1.81), (-15.73, 27, 8.29), 62),
    SITE.view(
        "Nine Elms approach", (-101.911, 34.922, 2.136), (-11.33, 3.11, 28.119), 54
    ),
    SITE.view("Embassy across the water", (-78.68, 42.69, 2.24), (-7, 0, 27.2), 57),
    SITE.view(
        "North corner terrace", (56.241, 63.13, 39.25), (19.274, 28.34, 43.393), 48
    ),
    SITE.view("The crystalline veil", (56.66, -38.27, 25.2), (30.1, -16.3, 31.14), 42),
    SITE.view("Embassy west", (-72.4, 8.23, 43.51), (-27.51, 2.72, 35.48), 56),
    SITE.view("American Embassy skyline", (-77.4, -88.35, 67.98), (0, 0, 33.41), 48),
    SITE.view("Photovoltaic roof", (20.84, 76.12, 103.21), (0, 0, 44.51), 53),
    SITE.view("Thames and Nine Elms", (96.51, 129.42, 62.95), (1, 2, 30.37), 43),
]
HEIGHT, BASE, HALF = 64.41, 9.07, 28.14
PITCH = (HEIGHT - BASE) / 11
CLEAR, BLUE, TINT, GLASS, SHADE = 191, 188, 150, 201, 207
SILVER, ALLOY, GRAPHITE, IRON, CHARCOAL = 206, 227, 229, 204, 228
IVORY, PALE, STONE, GREY, WOOD = 222, 203, 212, 221, 208
GLOW, WARM, BRONZE = 214, 193, 186
PAVING, GRANITE, PAINT, DRAIN, SEAM = 105, 106, 107, 110, 113
SOIL, LEAF, WHITE, PURPLE, GRASS, GREEN = 47, 41, 45, 46, 49, 48


def elevation_faces():
    for j, (x, y, angle) in enumerate(
        ((0, -HALF, 0), (HALF, 0, pi / 2), (0, HALF, pi), (-HALF, 0, -pi / 2))
    ):
        yield j, CUBE.at(x, y, angle, j)


def ribbon(f, a, b, w, material):
    """A slim tubular edge reduced to two crossing webs at this distance."""
    x, y, z = a
    u, v, k = b
    length = hypot(u - x, v - y)
    if length < 0.001:
        dx, dy = w * 0.5, 0
    else:
        dx, dy = (y - v) * w / (2 * length), (u - x) * w / (2 * length)
    f.plate(
        (x - dx, y - dy, z),
        (u - dx, v - dy, k),
        (u + dx, v + dy, k),
        (x + dx, y + dy, z),
        material,
    )
    if length > 0.07:
        f.plate(
            (x, y, z - w * 0.5),
            (u, v, k - w * 0.5),
            (u, v, k + w * 0.5),
            (x, y, z + w * 0.5),
            material,
        )


def panel(f, x, z0, z1, start, end):
    """One membrane between two aluminium ridges.

    Near the ridges the centre of the sail is pushed out and up by a
    forked strut. At the waist the fabric retreats towards the glass,
    revealing the reflected blue wall between consecutive columns.
    """
    if start:
        # A single point terminates the downward-facing half sail.
        steps = [
            (0, 0.064, 1.83, 1.87, 0),
            (0.44, 0.46, 1.968, 2.408, 0.259),
            (1, 2.077, 2.154, 3.963, 0.759),
        ]
    elif end:
        steps = [
            (0, 2.077, 2.154, 3.963, 0.759),
            (0.58, 0.465, 1.851, 2.484, 0.278),
            (1, 0.068, 1.691, 1.755, 0),
        ]
    else:
        steps = [
            (0, 2.077, 2.154, 3.963, 0.759),
            (0.14, 1.18, 1.978, 3.033, 0.499),
            (0.32, 0.653, 1.813, 2.454, 0.261),
            (0.5, 0.498, 1.757, 2.176, 0.159),
            (0.68, 0.658, 1.808, 2.407, 0.258),
            (0.86, 1.19, 1.971, 3.031, 0.504),
            (1, 2.077, 2.154, 3.963, 0.759),
        ]
    rows = []
    for t, w, d, tip, rise in steps:
        z = z0 + (z1 - z0) * t
        rows.append(((x - w, -d, z), (x, -tip, z + rise), (x + w, -d, z)))
    for j, (a, b) in enumerate(pairwise(rows)):
        # Material 190 is printed ETFE on these three elevations. The
        # rolled edges use the existing aluminium and silver finishes.
        lower = not start and (end or j < 3)
        material = 190
        for k in range(2):
            f.plate(a[k], a[k + 1], b[k + 1], b[k], material)
        # Narrow folded centre seam. The remaining cables are most
        # visible at the broad ends, where they stand against open sky.
        p, q = a[1], b[1]
        d = 0.0195
        f.plate(
            (x - d, p[1] - 0.009, p[2]),
            (x + d, p[1] - 0.009, p[2]),
            (x + d, q[1] - 0.009, q[2]),
            (x - d, q[1] - 0.009, q[2]),
            ALLOY if not lower else SILVER,
        )
    if not end:
        l, c, r = rows[-1]
        for u, anchor in ((l, x - 1.374), (r, x + 1.374)):
            ribbon(f, u, c, 0.097, ALLOY)
            ribbon(f, (anchor, -0.089, z1 - 0.481), u, 0.107, GRAPHITE)
            ribbon(f, (anchor, -0.125, z1 + 0.613), u, 0.065, ALLOY)
        # The top edge of the triangular fork has a cast metal collar.
        ribbon(f, (x, -0.142, z1 + 0.18), c, 0.103, ALLOY)


def veil(f):
    # Nineteen alternately phased strips. Seven pieces per strip include
    # both partial end panels, matching Birdair's 399 across three façades.
    dz = (HEIGHT - BASE) / 6
    for j in range(19):
        x = (j - 9) * HALF / 10
        phase = 0.229 if j % 2 else 0.727
        breaks = [
            BASE - 0.319,
            *[BASE + dz * (k + phase) for k in range(6)],
            HEIGHT + 0.163,
        ]
        for k, (a, b) in enumerate(pairwise(breaks)):
            panel(f, x, a, b, k == 0, k == 6)
        for z, fall in ((BASE - 0.319, 0.263), (HEIGHT + 0.163, -0.118)):
            f.bar((x, -0.032, z + fall), (x, -1.923, z), 0.113, ALLOY)
        if j % 4 == 1:
            f.b(x, -1.692, HEIGHT + 0.096, 0.518, 0.547, 0.187, IRON)
            for s in (-1, 1):
                f.b(x + s * 0.145, -1.732, HEIGHT + 0.278, 0.204, 0.316, 0.177, SILVER)
                f.wall(x + s * 0.145, -1.895, HEIGHT + 0.311, 0.148, 0.103, GLOW)


def outriggers(f):
    # The exposed returns are visible against the sky at both corners.
    # Each fork lands behind a sail, leaving clear negative space between.
    dz = (HEIGHT - BASE) / 6
    for sign in (-1, 1):
        x = sign * (HALF - 0.218)
        for i in range(6):
            z = BASE + dz * (i + 0.727)
            tip = (x - sign * 0.52, -2.153, z)
            f.bar((x, -0.11, z - 1.364), tip, 0.099, GRAPHITE)
            f.bar((x, -0.11, z + 1.296), tip, 0.086, ALLOY)
            ribbon(f, tip, (x - sign * 2.592, -3.959, z + 0.764), 0.069, SILVER)
            ribbon(f, (x, -0.146, z - 0.721), (x, -1.426, z - 0.722), 0.076, ALLOY)
            if i > 0:
                z2 = z - dz * 0.5
                f.bar((x, -0.146, z2), (x - sign * 1.991, -1.759, z2), 0.089, GRAPHITE)
                ribbon(
                    f,
                    (x, -0.106, z2 - 1.234),
                    (x - sign * 1.991, -1.759, z2),
                    0.071,
                    ALLOY,
                )


def glazing(f, side):
    # Exposed eastern corner of the north façade, two storeys high.
    n = 40
    width = HALF * 2 / n
    for level in range(11):
        z = BASE + level * PITCH
        cut = level in (6, 7)
        start, end = (
            (10, n) if side == 2 and cut else (0, 36) if side == 1 and cut else (0, n)
        )
        left = -HALF + start * width
        span = (end - start) * width
        u = left + span * 0.5
        f.wall(u, 0.0, z, span, PITCH, BLUE if side == 2 else CLEAR)
        f.b(u, -0.054, z + 0.029, span - 0.012, 0.145, 0.085, CHARCOAL)
        f.wall(u, -0.108, z + 0.893, span, 0.058, IRON)
        f.wall(u, -0.104, z + PITCH - 0.815, span, 0.061, IRON)
        for j in range(start, end):
            x = -HALF + (j + 0.5) * width
            # Subdued differences between units suggest the blue ceramic
            # frit without taking a ray for every dot.
            mat = (CLEAR, CLEAR, TINT, BLUE, CLEAR, BLUE, CLEAR, SHADE)[
                (j * 3 + level // 3) % 8
            ]
            if side != 2 and (j + 3 * level) % 4 != 0:
                mat = CLEAR if j % 3 else TINT
            f.wall(x, -0.027, z + 0.135, width - 0.032, PITCH - 0.175, mat)
            f.wall(
                x, -0.047, z + 0.147, width - 0.071, 0.731, BLUE if j % 4 else GRAPHITE
            )
            if (j + level * 7 + side) % 11 in (2, 5):
                f.wall(x, -0.05, z + PITCH - 0.557, width * 0.701, 0.043, GLOW)
            if (j + side) % 4 == 1 and level % 3 == 0:
                f.wall(x - 0.521, -0.061, z + 1.113, 0.139, 2.622, ALLOY)
    for j in range(n + 1):
        x = -HALF + width * j
        split = (side == 2 and j < 10) or (side == 1 and j > 36)
        spans = (
            ((BASE, BASE + 6 * PITCH), (BASE + 8 * PITCH, HEIGHT))
            if split
            else ((BASE, HEIGHT),)
        )
        for a, b in spans:
            # Two thin planes turn the corner on each of the lighter joints.
            f.wall(x, -0.139, a, 0.07, b - a, CHARCOAL)
            f.plate(
                (x, -0.136, a), (x, -0.025, a), (x, -0.025, b), (x, -0.136, b), IRON
            )
    f.b(0, -0.007, HEIGHT - 0.11, HALF * 2, 0.293, 0.169, ALLOY)
    f.b(0, 0.018, BASE - 0.147, HALF * 2, 0.24, 0.183, GRAPHITE)
    if side != 2:
        veil(f)
        outriggers(f)


def sky_terrace(f):
    # Return walls and soffit line the double-height exterior recess.
    z = BASE + PITCH * 6
    w = HALF / 2
    d = HALF / 5
    f.b(0, d / 2, z - 0.125, w, d, 0.211, ALLOY)
    f.b(0, d / 2, z + 2 * PITCH - 0.117, w, d, 0.184, PALE)
    f.wall(0, d, z, w, PITCH * 2, CHARCOAL)
    for j in range(10):
        x = (j - 4.5) * w / 10
        f.wall(x, d - 0.028, z + 0.22, w / 10 - 0.098, PITCH * 2 - 0.474, GLASS)
    f.b(w / 2 - 0.04, d / 2, z, 0.151, d, PITCH * 2, IRON)
    for i in range(2):
        casting(f).lathe(
            -w / 2 + 1.161 + i * 6.313,
            1.134,
            [(z, 0.289), (z + PITCH * 2, 0.344)],
            PALE,
            10,
        )
    f.b(0, 0.111, z + 0.163, w, 0.138, 0.661, GRAPHITE)
    for y in (0.056, d - 0.111):
        f.b(0, y, z + 1.252, w, 0.044, 0.047, SILVER)
    for i in range(12):
        f.wall((i - 5.5) * (w - 0.152) / 11, 0.062, z + 0.767, 0.033, 0.515, ALLOY)
    field = casting(f)
    for j in range(6):
        x = (j - 2.5) * 1.908
        f.b(x, 2.446, z, 0.918, 1.003, 0.527, STONE)
        shrub(
            field.child(0, 0, z=z + 0.439),
            x,
            2.446,
            1.348,
            1.031,
            1.19 + (j % 3) * 0.491,
            Random(j + 123),
            0,
        )


def roof(f):
    # Jason Hawkes' public aerial photograph shows a broad blue field
    # interrupted by pale raised forms. The latter only suggest the skyline.
    f.flat(0, 0, HEIGHT - 0.081, HALF * 2, HALF * 2, GRAPHITE)
    for i in range(4):
        g = f.at(0, 0, i * pi / 2)
        g.b(0, -HALF + 0.154, HEIGHT - 0.167, HALF * 2 - 0.359, 0.214, 0.194, ALLOY)
        g.b(0, -HALF + 1.218, HEIGHT - 0.072, HALF * 2 - 2.5, 0.132, 0.238, ALLOY)
        g.flat(0, -HALF + 0.632, HEIGHT - 0.021, HALF * 2 - 1.382, 0.811, GREY)
        for j in range(19):
            x = (j - 9) * HALF / 10
            ribbon(
                g,
                (x - 0.573, -HALF + 0.993, HEIGHT + 0.076),
                (x, -HALF - 0.115, HEIGHT + 0.293),
                0.074,
                ALLOY,
            )
            ribbon(
                g,
                (x + 0.573, -HALF + 0.993, HEIGHT + 0.076),
                (x, -HALF - 0.115, HEIGHT + 0.293),
                0.074,
                ALLOY,
            )
    for j in range(23):
        y = (j - 11) * 2.286
        for i in range(19):
            x = (i - 9) * 2.792
            a, b = x - 1.354, x + 1.354
            f.plate(
                (a, y - 1.076, HEIGHT - 0.051),
                (b, y - 1.076, HEIGHT - 0.051),
                (b, y + 1.076, HEIGHT + 0.247),
                (a, y + 1.076, HEIGHT + 0.247),
                CLEAR,
            )
            f.plate(
                (a, y - 1.076, HEIGHT - 0.045),
                (a + 0.047, y - 1.076, HEIGHT - 0.045),
                (a + 0.047, y + 1.076, HEIGHT + 0.252),
                (a, y + 1.076, HEIGHT + 0.252),
                ALLOY,
            )
        f.b(0, y + 1.106, HEIGHT - 0.061, 53.306, 0.089, 0.319, GRAPHITE)
    for x, y, w, d, h in (
        (-6.4, 8.3, 13.21, 3.82, 0.49),
        (2.94, 3.716, 11.453, 7.189, 0.616),
        (-4.476, -3.871, 6.81, 4.116, 0.489),
        (5.86, -4.841, 7.668, 3.701, 0.503),
        (-14.68, 8.383, 2.176, 3.247, 0.39),
    ):
        f.b(x, y, HEIGHT - 0.052, w, d, h, ALLOY)
        f.b(x, y, HEIGHT + h - 0.069, w + 0.161, d + 0.116, 0.044, PALE)
        for i in range(1, int(w)):
            f.flat(x - w * 0.5 + i, y, HEIGHT + h - 0.019, 0.051, d, ALLOY)
    f.flat(2.94, 3.716, HEIGHT + 0.604, 8.985, 5.015, BLUE)


def podium():
    # The continuous soffit is visible between the projecting perimeter
    # of the glass and the colonnade. Tapered columns catch its reflected light.
    CUBE.flat(0, 0, BASE - 0.104, HALF * 2, HALF * 2, PALE)
    CUBE.flat(0, 0, 0.118, 52.28, 52.28, PAVING)
    CUBE.b(0, 0, 0.031, 44.32, 44.32, BASE - 0.149, CHARCOAL)
    for side, f in elevation_faces():
        finish = STONE if side in (0, 3) else ALLOY
        for j in range(10):
            x = (j - 4.5) * 5.491
            g = casting(f)
            lean = (j - 4.5) * 0.077
            g.limb(
                (x, 3.404, 0.07),
                (x + lean, 2.748, BASE - 0.087),
                0.553,
                1.029,
                finish,
                12,
            )
            g.lathe(
                x, 3.403, [(0.099, 0.687), (0.335, 0.687), (0.421, 0.603)], GRAPHITE, 10
            )
            f.flat(x, 1.354, BASE - 0.139, 2.495, 0.142, GLOW)
        for j in range(32):
            width = 44.32 / 32
            x = (j - 15.5) * width
            f.wall(
                x,
                5.952,
                0.196,
                width - 0.069,
                8.534,
                GLASS if (j + side) % 7 in (1, 3) else TINT,
            )
            f.wall(x + width * 0.5, 5.916, 0.141, 0.078, 8.612, BRONZE)
            for z in (2.99, 6.641):
                f.wall(x, 5.914, z, width, 0.082, IRON)
        for y in (2.027, 4.751):
            f.flat(0, y, BASE - 0.13, 44.71, 0.083, ALLOY)
    # A light folded-glass canopy visible in the eastern façade photograph.
    canopy = CUBE.at(HALF, 5.551, pi / 2)
    for j in range(7):
        x = (j - 3) * 2.383
        canopy.plate(
            (x - 1.137, -6.311, 5.832),
            (x + 1.137, -6.311, 5.832),
            (x + 1.137, 5.924, 5.457),
            (x - 1.137, 5.924, 5.457),
            CLEAR,
        )
        canopy.bar((x - 1.195, -6.431, 5.768), (x - 1.195, 5.931, 5.389), 0.137, ALLOY)
    canopy.b(0, -6.335, 5.736, 16.921, 0.162, 0.145, SILVER)
    for x in (-6.282, 6.282):
        canopy.bar((x, -6.284, 5.781), (x, 1.968, 8.866), 0.053, ALLOY)
    # A terrace faced in granite rises to the north edge of the pond.
    g = CUBE.at(0, HALF, pi)
    g.b(0, 3.203, 0.051, 58.667, 6.37, 1.448, STONE)
    g.b(0, 3.203, 1.496, 58.702, 6.434, 0.097, PALE)
    for j in range(39):
        g.flat((j - 19) * 1.497, 3.205, 1.597, 0.016, 6.382, GRANITE)


def stars_and_stripes(f):
    """Folded exterior flag. The canton follows the same cloth as the stripes."""
    pole = casting(f)
    pole.lathe(
        0,
        0,
        [(0.034, 0.159), (1.15, 0.128), (19.626, 0.061), (19.751, 0.041)],
        ALLOY,
        8,
    )

    def pt(u, v, offset=0):
        fall = u * (1.024 + 0.412 * sin(u * 5.1))
        wave = (
            0.38 * sin(u * 7.93 + v * 0.725) + 0.143 * sin(u * 16.88 + v * 1.15)
        ) * u
        return (
            0.057 + 4.754 * u - 0.051 * sin(v * 1.625 + u) * u,
            wave + offset,
            19.423 - v * 2.527 - fall,
        )

    # Twenty folds leave the canton exactly eight across.
    for j in range(13):
        for i in range(20):
            mat = 185 if j < 7 and i < 8 else 223 if j % 2 == 0 else IVORY
            f.plate(
                pt(i / 20, j / 13),
                pt((i + 1) / 20, j / 13),
                pt((i + 1) / 20, (j + 1) / 13),
                pt(i / 20, (j + 1) / 13),
                mat,
            )
    for j in range(9):
        for i in range(6 - j % 2):
            x = (1 + j % 2 + 2 * i) * 0.4 / 12
            y = (1 + j) * 0.7 / 13
            for s in (-1, 1):
                f.plate(
                    pt(x - 0.011, y, s * 0.012),
                    pt(x, y - 0.022, s * 0.012),
                    pt(x + 0.011, y, s * 0.012),
                    pt(x, y + 0.022, s * 0.012),
                    IVORY,
                )


def strip(f, p, q, width, z, m):
    """Thin inlaid line along a public paving joint."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    scale = 0.5 * width / hypot(dx, dy)
    x, y = -dy * scale, dx * scale
    f.plate(
        (p[0] + x, p[1] + y, z),
        (q[0] + x, q[1] + y, z),
        (q[0] - x, q[1] - y, z),
        (p[0] - x, p[1] - y, z),
        m,
    )


def spray(f, x, y, z, r, rng):
    """Narrow foam broken into leaves of white water, no extra ray layers."""
    for i in range(5):
        a = 2.4 * i
        w = r * rng.uniform(0.48, 1.07)
        c, s = w * cos(a), w * sin(a)
        tri(
            f.p(x, y, z),
            f.p(x + c - s * 0.318, y + s + c * 0.318, z + 0.01),
            f.p(x + c + s * 0.317, y + s - c * 0.317, z + rng.uniform(0.03, 0.129)),
            27 if i % 3 else 28,
            f.k,
        )


def cascade(f, width):
    # One sloping sheet broken by thin vertical runs of foam. Existing
    # district water remains visible below and has the correct reflection.
    rng = Random(561)
    f.plate(
        (0.037, -0.139, 1.59),
        (width - 0.037, -0.139, 1.59),
        (width - 0.037, -0.881, -1.385),
        (0.037, -0.881, -1.385),
        28,
    )
    for j in range(52):
        x = (j + 0.361) * (width - 0.128) / 52 + 0.043
        span = rng.uniform(0.019, 0.074)
        a = x - rng.uniform(0.029, 0.07)
        b = x + rng.uniform(0.039, 0.074)
        f.plate(
            (x - span, -0.162, 1.59),
            (x + span, -0.162, 1.59),
            (b, -0.932, -1.385),
            (a, -0.932, -1.385),
            27 if j % 4 else 28,
        )
        if j % 2 == 0:
            spray(f, x, -0.982, -1.386, 0.451, rng)


def pond_edge():
    points = next(p[0] for i, p, *_ in data()["water"] if i == POND)
    assert len(points) == 18
    # The straight inner shore steps forward at the colonnade.
    deck = [points[1], points[2], points[3], points[4]]
    cap([[(*p, 1.563) for p in deck]], PALE, SITE.k)
    for i, (p, q) in enumerate(pairwise(points + [points[0]])):
        # The pond lies to the left. Viewed across it, right runs q -> p.
        f, w = elevation(q, p, KEYS[4])
        if i < 5:
            # The outer end of the eastern parapet abuts the existing
            # pavilion. Keep the same water face and narrow the back.
            inset = 0.087 if i == 4 else 0
            if i == 4:
                f = f.at(0.221, 0)
                w -= 0.221
            f.b(
                w * 0.5,
                0.147 - inset,
                -1.398,
                w - 0.008,
                0.421 - 2 * inset,
                2.918,
                STONE,
            )
            f.b(
                w * 0.5,
                0.136 - inset,
                1.517,
                w - 0.007,
                0.511 - 2 * inset,
                0.085,
                IVORY,
            )
            if i in (1, 3):
                cascade(f, w)
            if i == 4:
                f.sign(
                    "EMBASSY OF THE UNITED STATES OF AMERICA",
                    w / 2,
                    -0.077,
                    1.113,
                    w - 0.851,
                    0.347,
                    IRON,
                    0.103,
                )
            for j in range(1, round(w / 1.44)):
                u = j * w / round(w / 1.44)
                f.wall(u, -0.074, -1.347, 0.019, 2.828, GRAPHITE)
        else:
            # Low granite upstand following the mapped arc. Sedge shelves
            # rise out of the pond in loose, discontinuous groups.
            trim = 0.277 if i == 5 else 0
            f.b((w - trim) * 0.5, 0.032, -1.393, w - trim - 0.015, 0.174, 1.542, STONE)
            f.b((w - trim) * 0.5, 0.048, 0.149, w - trim - 0.012, 0.286, 0.067, PALE)
            if i in (6, 7, 8, 9, 12, 13, 15, 16):
                reedbed(f, w, i)


def reedbed(f, w, i):
    rng = Random(4412 + i)
    for j in range(round(w * 2.7)):
        u = rng.uniform(0.19, w - 0.19)
        if i in (12, 13) and 0.37 * w < u < 0.58 * w:
            continue
        depth = 0.608 + 0.163 * sin(j * 3.4) + rng.uniform(0.157, 1.244)
        h = rng.uniform(0.886, 1.942)
        for b in range(7):
            t = 2.4 * b
            dx = 0.119 * cos(t)
            dy = 0.159 * sin(t)
            a = (u + dx, -depth + dy, -1.392)
            l = (u + dx + 0.052, -depth + dy + 0.035, -1.393)
            tip = (
                u + dx * 3.133,
                -depth + dy * 2.316,
                -1.379 + h * rng.uniform(0.655, 1.127),
            )
            tri(f.p(*a), f.p(*l), f.p(*tip), (GREEN, GRASS, GRASS, 186)[b % 4], f.k)
            if b == 2 and j % 4 == 0:
                ribbon(
                    f,
                    (tip[0], tip[1], tip[2] - 0.151),
                    (tip[0] + 0.017, tip[1] + 0.058, tip[2] + 0.083),
                    0.038,
                    SOIL,
                )


def clump(f, x, y, z, h, rng, seed):
    # Narrow leaves, tawny seedheads and groups of white or purple flowers
    # pick out OLIN's irregular drifts without another masked canopy layer.
    phase = rng.random() * tau
    for j in range(7):
        t = phase + 2.4 * j
        c, s = cos(t), sin(t)
        w = 0.056 if j % 2 else 0.083
        a = f.p(x + 0.087 * c + w * s, y + 0.087 * s - w * c, z)
        b = f.p(x + 0.087 * c - w * s, y + 0.087 * s + w * c, z)
        d = 0.393 if j % 3 else 0.197
        u, v = x + d * c, y + d * s
        tip = z + h * rng.uniform(0.593, 1.144)
        tri(a, b, f.p(u, v, tip), GRASS if j % 3 else GREEN, f.k)
        if j == 3 and seed:
            if seed == BRONZE:
                tri(
                    f.p(u - 0.043, v, tip - 0.091),
                    f.p(u + 0.043, v + 0.025, tip - 0.096),
                    f.p(u + 0.081, v - 0.022, tip + 0.279),
                    seed,
                    f.k,
                )
            else:
                for k in range(3):
                    q = t + 2.094 * k
                    tx, ty = 0.096 * cos(q), 0.096 * sin(q)
                    tri(
                        f.p(u, v, tip - 0.022),
                        f.p(u + tx - 0.56 * ty, v + ty + 0.56 * tx, tip + 0.019),
                        f.p(u + tx + 0.56 * ty, v + ty - 0.56 * tx, tip + 0.036),
                        seed,
                        f.k,
                    )


def drift(f, x, y, a, b, h, seed):
    # The grass actually rises above the paving. Angular sampling and
    # the colour of the tips vary independently of the underlying contour.
    rng = Random(seed + 12862)
    outer, inner = [], []
    for k in range(18):
        t = k * tau / 18
        outer.append(f.p(x + a * cos(t), y + b * sin(t), 0.067))
        inner.append(
            f.p(x + 0.528 * a * cos(t), y + 0.528 * b * sin(t), 0.071 + h * 0.659)
        )
    centre = f.p(x, y, 0.072 + h)
    for i, pt in enumerate(outer):
        tri(outer[i - 1], pt, inner[i], GRASS, f.k)
        tri(inner[i], inner[i - 1], outer[i - 1], GRASS, f.k)
        tri(centre, inner[i - 1], inner[i], GRASS, f.k)
    for j in range(min(84, int(6.6 * a * b))):
        t = j * 2.399963 + seed
        r = rng.random() ** 0.5 * 0.939
        u, v = a * r * cos(t), b * r * sin(t)
        base = 0.042 + h * (1 - r * 0.646 if r < 0.528 else 1.386 * (1 - r))
        height = (
            0.401
            + 0.722 * (0.5 + 0.5 * sin(u * 0.91 + seed))
            + rng.uniform(0.068, 0.354)
        )
        tint = (BRONZE, WHITE, PURPLE, BRONZE, BRONZE, 0)[int((u + seed) * 2) % 6]
        clump(f, x + u, y + v, base, height, rng, tint)


def young_tree(f, x, y, h, seed):
    # Slender park trees. Individual leaders lift the foliage clear of
    # the eye line to the water rather than obscuring the whole pond.
    crown(*f.p(x, y, 0.032), h, (0.214 + 0.009 * (seed % 5)) * h, f.k, small=True)


def seat(f, start, length):
    # Curved oak bench with narrow separated boards and steel cradles.
    count = max(4, round(length / 1.894))
    for j in range(count):
        w = length / count
        x = start + (j + 0.5) * w
        offset = 0.089 * ((j + 0.5 - count * 0.5) * w / length) ** 2
        g = f.at(x, 2.112 + offset, 0.021 * (j + 0.5 - count * 0.5))
        for i in range(6):
            y = i * 0.082 - 0.205
            g.flat(0, y, 0.574, w - 0.035, 0.073, WOOD)
            g.wall(0, y - 0.037, 0.518, w - 0.035, 0.056, WOOD)
        for i in range(2):
            g.b(0, 0.247 + i * 0.026, 0.777 + 0.113 * i, w - 0.037, 0.043, 0.097, WOOD)
        for s in (-1, 1):
            u = w * 0.371 * s
            g.b(u, 0.019, 0.107, 0.061, 0.309, 0.413, IRON)
            g.b(u, 0, 0.491, 0.068, 0.501, 0.057, IRON)
            g.bar((u, 0.147, 0.493), (u, 0.265, 0.969), 0.048, IRON)


def lantern(f, x, y):
    tube(f, x, y, 0.071, 0.082, 4.44, CHARCOAL, 7)
    tube(f, x, y, 0.064, 0.113, 0.424, IRON, 7)
    f.b(x, y - 0.127, 4.479, 0.192, 0.437, 0.078, IRON)
    f.b(x, y - 0.224, 4.444, 0.155, 0.204, 0.036, GLOW)


def waterside():
    path = next(p for i, p, *_ in data()["roads"] if i == 865120824)
    for j, (a, b) in enumerate(pairwise(path)):
        f, w = elevation(a, b, KEYS[5])
        if w < 2:
            continue
        # Transverse paving joints follow the actual tangent of the walk.
        for n in range(1, round(w / 0.833)):
            f.flat(w * n / round(w / 0.833), 0, 0.119, 0.014, 2.308, SEAM)
        for y in (-0.577, 0.577):
            f.flat(w * 0.5, y, 0.118, w - 0.119, 0.016, GRANITE)
        if j in (6, 7, 9):
            f.flat(w / 2, 1.904, 0.106, w - 0.149, 1.512, PAVING)
            seat(f, 0.526, w - 1.162)
        if j in (5, 6, 7, 9, 10):
            # Outside the seating line the wildflower banks vary in height.
            y = 3.723
            drift(f, w * 0.5, y, w * 0.477, 1.174, 0.492, j)
        if j in (6, 9, 11):
            lantern(f, 0.585, 1.653)
    # Park specimens sit off the path in the wider pockets of the curve.
    for j, (x, y, h) in enumerate(
        (
            (-40.39, 50.8, 8.3),
            (-29.54, 58.06, 7.22),
            (-17.99, 63.66, 10.34),
            (-5.77, 66.198, 7.53),
            (13.73, 68.41, 9.62),
            (27.81, 66.48, 8.76),
            (37.51, 64.39, 6.83),
        )
    ):
        young_tree(SITE.at(0, 0, index=1), x, y, h, 663 + j)


def meadow():
    # The spiralling sequence of beds is taken directly from the mapped
    # garden polygons. Inset each planting group to protect the path edge.
    g = SITE.at(0, 0, index=1)
    beds = {
        865120843,
        865120844,
        865120845,
        865120846,
        865120847,
        865120848,
        865120857,
        865120859,
    }
    for uid, r, *_ in data()["parks"]:
        if uid not in beds:
            continue
        poly = sh.Polygon(r[0]).buffer(-0.783, join_style="mitre")
        for part in sh.get_parts(poly):
            if part.area < 1:
                continue
            p = list(part.exterior.coords)
            for a, b in pairwise(p):
                if dist(a, b) > 0.078:
                    strip(
                        g,
                        (a[0] - g.x, a[1] - g.y),
                        (b[0] - g.x, b[1] - g.y),
                        0.113,
                        0.083,
                        GRANITE,
                    )
        rng = Random(uid)
        x0, y0, x1, y1 = poly.bounds
        for j in range(min(2072, int((x1 - x0) * (y1 - y0) * 0.94))):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            if not poly.contains(sh.Point(x, y)):
                continue
            u, v = x - g.x, y - g.y
            if max(abs(u), abs(v)) < 30:
                continue
            tint = (BRONZE, PURPLE, 0, WHITE)[int((u + 0.66 * v) * 0.457) % 4]
            clump(g, u, v, 0.054, 0.797 + 0.431 * sin(0.74 * v + 0.137 * u), rng, tint)
    for i, (x, y, h) in enumerate(
        (
            (42.22, -25.37, 8.1),
            (51.83, -19.377, 7.1),
            (36.37, -32.374, 8.42),
            (48.319, 9.192, 6.6),
            (63.12, 35.41, 7.13),
            (36.08, -41.27, 6.61),
            (-40.36, 13.92, 9.98),
            (-47.22, 19.124, 8.04),
        )
    ):
        young_tree(g, x, y, h, 883 + i)
    for i, (x, y, a, b, angle) in enumerate(
        (
            (45.22, -24.421, 5.6, 1.84, 0.196),
            (56.873, -14.203, 4.467, 1.81, 1.206),
            (28.659, -39.322, 5.462, 1.3, -0.437),
            (7.421, -35.759, 6.1, 2.14, -0.979),
            (-39.711, 13.21, 5.71, 2.81, 0.376),
            (-40.63, -15.91, 5.61, 2.198, 1.296),
            (-53.46, 13.269, 7.128, 1.884, 0.56),
        )
    ):
        drift(g.at(x, y, angle), 0, 0, a, b, 0.503 + (i % 3) * 0.274, 984 + i)


def plaza():
    # Local stone paving bridges the gap from the portico to the public
    # landscape. Keep the original paths and landscaped strips above it.
    g = SITE.at(0, 0, index=1)
    g.flat(31.704, 1.287, 0.047, 13.308, 39.114, PAVING)
    g.flat(42.342, -3.662, 0.049, 13.771, 8.619, PAVING)
    g.flat(-34.422, 1.14, 0.048, 19.654, 9.451, PAVING)
    for j in range(11):
        g.flat(26.612 + j * 0.972, 1.287, 0.052, 0.017, 37.294, GRANITE)
    for j in range(24):
        g.flat(31.704, j * 1.542 - 15.926, 0.055, 11.722, 0.024, GRANITE)
    for side in (-1, 1):
        for i in range(2):
            x = side * (36.139 + i * 3.62)
            g.b(x, -6.734, 0.052, 3.383, 0.579, 0.373, STONE)
            for j in range(4):
                g.b(x, -6.92 + j * 0.128, 0.421, 3.359, 0.111, 0.064, WOOD)
    stars_and_stripes(g.at(-34.137, -26.534, 2.903))


def street():
    # The continuous granite kerb and centreline are already drawn by
    # Street.metal. Inlay joints and drains without repainting a lane.
    pts, width = next((p, w) for i, p, w, *_ in data()["roads"] if i == 165308049)
    assert abs(width - 4.12) < 0.02
    for j, (a, b) in enumerate(pairwise(pts)):
        f, w = elevation(b, a, KEYS[6])
        begin = 0.745 if j == 0 else w - 13.281
        for i in range(round(w - begin)):
            x = begin + i * 0.963
            f.flat(x, -width - 0.122, 0.141, 0.021, 0.193, SEAM)
        for x in (12.13, 39.66, 57.333) if j == 0 else (w - 8.23,):
            f.flat(x, -width + 0.249, 0.157, 0.504, 0.371, DRAIN)
            for i in range(8):
                f.flat(x + (i - 3.5) * 0.053, -width + 0.249, 0.161, 0.024, 0.302, SEAM)
        if j == 0:
            for x in (7.338, 31.967, 53.256):
                f.flat(x, -1.415, 0.155, 0.818, 0.686, GRANITE)
                f.flat(x, -1.415, 0.159, 0.741, 0.612, DRAIN)
                for k in range(5):
                    f.flat(x, -1.415 + (k - 2) * 0.102, 0.163, 0.639, 0.037, SEAM)


def run():
    row = next(row for row in data()["buildings"] if row[0] in EXCLUDE)
    assert row[5] == "Embassy of the United States"
    assert sh.Polygon(row[1][0]).covers(
        CUBE.outline([(-27, -26), (27, -26), (27, 26), (-27, 26)])
    )
    for side, f in elevation_faces():
        glazing(f, side)
    sky_terrace(CUBE.at(HALF * 0.75, HALF, pi, 2))
    roof(CUBE)
    podium()
    pond_edge()
    waterside()
    meadow()
    plaza()
    street()
