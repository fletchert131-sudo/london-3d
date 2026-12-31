"""Ranger's House, west front on Chesterfield Walk. See Tests/Ranger.md."""

from math import atan2, cos, dist, pi, sin, tau

from fulham import Frame
from mesh import cap, quad, ring, shell, tri

EXCLUDE = {53099372}
# Free of nearby scenery and solid building IDs in this model.
KEYS = (
    56702,
    56711,
    56718,
    56720,
    56749,
    56750,
    56756,
    56757,
    56761,
    56767,
    56773,
    56775,
    56777,
    56779,
    56780,
    56787,
    56793,
    56797,
)
HOUSE = Frame(5748.895, -4064.945, -0.9929741951075974, KEYS[0])
CAMERAS = [
    HOUSE.view("Ranger’s House", (-9.5, -30.7, 4.9), (0, -1.5, 5.6), 45),
    HOUSE.view(
        "The Chesterfield entrance", (-4.96, -9.65, 2.13), (-0.5, -0.08, 4.5), 51
    ),
    HOUSE.view("Ranger’s House south wing", (34.8, -4.2, 3.55), (13.6, 5.3, 6.38), 51),
    HOUSE.view("Ranger’s House garden front", (-1.37, 36.2, 7.5), (1, 13, 5.9), 48),
]
RED, STOCK, STONE, RUBBED, BROWN = 196, 197, 198, 199, 200
GLASS, BLACK, CREAM, SLATE, IRON, LIT = 201, 202, 203, 204, 205, 207
WHITE, SOOT, PORTLAND, BRICK, LEAD = 222, 173, 172, 174, 228
GOLD, BLUE, LIGHT = 217, 215, 171


def turned(f, x, y, profile, m, n=8):
    rings = [ring(*f.p(x, y, z), r, n) for z, r in profile]
    for a, b in zip(rings, rings[1:]):
        shell(a, b, m, f.k)
    cap([rings[-1]], m, f.k)


def disc(f, x, y, z, r, m, n=24):
    for i in range(n):
        a, b = tau * i / n, tau * (i + 1) / n
        tri(
            f.p(x, y, z),
            f.p(x + r * cos(a), y, z + r * sin(a)),
            f.p(x + r * cos(b), y, z + r * sin(b)),
            m,
            f.k,
        )


def arc(f, x, y, z, r, t, m, start=0, end=pi, n=18):
    def pt(a, d):
        return (x + d * cos(a), y, z + d * sin(a))

    for i in range(n):
        a, b = [start + (end - start) * j / n for j in (i, i + 1)]
        f.plate(pt(a, r), pt(a, r + t), pt(b, r + t), pt(b, r), m)


def frame(f, x, y, turn=0, i=0):
    return Frame(*f.p(x, y, 0)[:2], f.a + turn, KEYS[i % len(KEYS)])


def wall(f, l, r, z, h, m, y=0):
    if r - l > 0.001 and h - z > 0.001:
        f.wall((l + r) / 2, y, z, r - l, h - z, m)


def gauged(f, x, z, w, m, curve=0.088):
    # The two radii spread the joints above a shallow segmental head.
    n = 17 if w > 1 else 11

    def p(i, up):
        t = i / n * 2 - 1
        return (
            x + t * (w * 0.5 + 0.123 * up),
            -0.015,
            z + curve * (1 - t * t) + 0.237 * up,
        )

    for i in range(n):
        a, b = p(i, 0), p(i + 1, 0)
        f.plate(
            a, b, p(i + 1, 1), p(i, 1), m if i % 4 else (RED if m == RUBBED else BROWN)
        )
        f.plate(a, b, (b[0], 0.146, b[2]), (a[0], 0.146, a[2]), BROWN)
        if curve:
            f.plate(
                (a[0], 0.148, z - 0.015),
                (b[0], 0.148, z - 0.015),
                (b[0], 0.148, b[2]),
                (a[0], 0.148, a[2]),
                BLACK,
            )


def opening(f, x, z, w, h, m, rows=6, cols=3, blind=0, arch=True):
    # Room, glass, lower and upper sashes sit on four different planes.
    a, b = x - w / 2, x + w / 2
    top = z + h
    for u in (a, b):
        f.plate((u, 0, z), (u, 0.186, z), (u, 0.186, top), (u, 0, top), m)
    f.flat(x, 0.09, top, w, 0.18, BROWN if m != PORTLAND else STONE)
    f.b(x, 0.015, z - 0.089, w + 0.124, 0.325, 0.089, LIGHT)
    f.b(x, -0.064, z - 0.114, w + 0.075, 0.128, 0.026, SOOT)
    if arch:
        gauged(f, x, top, w, RUBBED if m == RED else STOCK)
    if rows == 0:
        f.wall(x, 0.16, z, w, h, BROWN)
        return
    trim = WHITE if rows > 3 else CREAM
    f.wall(x, 0.175, z, w, h, BLACK)
    f.wall(
        x,
        0.16,
        z + 0.034,
        w - 0.065,
        h - 0.067,
        LIT if rows <= 3 or f.k % 5 == 0 else GLASS,
    )
    if blind:
        f.wall(x, 0.151, z + 0.031, w - 0.072, h * blind - 0.037, CREAM)
        f.wall(x, 0.148, z + h * blind - 0.031, w - 0.076, 0.029, LIGHT)
    for s in (-1, 1):
        f.b(x + s * (w - 0.062) / 2, 0.115, z, 0.062, 0.075, h, trim)
        f.wall(x + s * (w - 0.144) / 2, 0.117, z + 0.036, 0.026, h - 0.066, trim)
    for j in range(rows + 1):
        t = 0.052 if j in (0, rows, rows / 2) else 0.029
        zz = z + 0.034 + j * (h - 0.068) / rows
        f.b(x, 0.104 if j <= rows / 2 else 0.119, zz - t / 2, w - 0.122, 0.035, t, trim)
    for j in range(1, cols):
        u = a + 0.058 + j * (w - 0.116) / cols
        f.b(
            u,
            0.118,
            z + 0.037,
            0.031 if cols < 5 else 0.017,
            0.029,
            h - 0.074,
            trim if cols < 5 else LEAD,
        )
    if rows == 3:
        f.b(x, 0.081, z, 0.048, 0.037, h, CREAM)


def bay(f, w, z, top, windows, m=RED):
    # Omit masonry across each aperture, including the cellar.
    low = z
    for sill, h, width, rows, cols, blind in windows:
        wall(f, -w / 2, w / 2, low, sill, m)
        for s in (-1, 1):
            f.wall(s * (w + width) / 4, 0, sill, (w - width) / 2, h, m)
        opening(f, 0, sill, width, h, m, rows, cols, blind)
        low = sill + h
        if m == RED and rows >= 5:
            for s in (-1, 1):
                f.wall(s * (width / 2 + 0.127), -0.009, sill, 0.254, h + 0.082, RUBBED)
            if sill > 1.7:
                f.wall(0, -0.007, sill - 0.655, width, 0.536, RUBBED)
    wall(f, -w / 2, w / 2, low, top, m)


def main_wall(f, centres, l, r, rear=False):
    prev = l
    for j, x in enumerate(centres):
        g = frame(f, x, 0, i=j + (7 if rear else 1))
        door = rear and x == 0
        wall(f, prev, x - 1, -0.08, 10.3, RED)
        openings = [
            (
                1.56 if door else 2.29,
                3.45 if door else 2.72,
                1.246,
                6,
                3,
                0.16 if j % 3 else 0,
            ),
            (6.96, 2.25, 1.183, 5, 3, 0.19 if j % 2 else 0),
        ]
        if not rear:
            openings.insert(0, (0.138, 0.942, 1.194, 3, 6, 0))
        bay(g, 2, -0.08, 10.3, openings)
        prev = x + 1
    wall(f, prev, r, -0.08, 10.3, RED)
    for z, d, h, m in (
        (1.34, 0.147, 0.171, LIGHT),
        (5.67, 0.097, 0.231, PORTLAND),
        (9.804, 0.105, 0.097, BRICK),
        (9.918, 0.136, 0.129, RED),
    ):
        f.b((l + r) / 2, 0.012, z, r - l, d, h, m)


def fan(f, z, r, y):
    for i in range(20):
        a, b = pi * i / 20, pi * (i + 1) / 20
        tri(
            f.p(0, y, z),
            f.p(r * cos(a), y, z + r * sin(a)),
            f.p(r * cos(b), y, z + r * sin(b)),
            GLASS,
            f.k,
        )
    for a in (0.2 * pi, 0.4 * pi, 0.6 * pi, 0.8 * pi):
        f.bar(
            (0.31 * r * cos(a), y - 0.04, z + 0.31 * r * sin(a)),
            (r * cos(a), y - 0.04, z + r * sin(a)),
            0.033,
            WHITE,
        )
    arc(f, 0, y - 0.066, z, 0.29 * r, 0.033, WHITE)
    f.b(0, y - 0.03, z - 0.04, 2 * r, 0.108, 0.075, WHITE)
    for q, d, w, m in (
        (0, 0.085, 0.063, CREAM),
        (0.063, 0.061, 0.116, LIGHT),
        (0.179, 0.112, 0.041, PORTLAND),
    ):
        arc(f, 0, y - d, z, r + q, w, m)
    f.plate(
        (-0.081, y - 0.14, z + r - 0.015),
        (0.081, y - 0.14, z + r - 0.015),
        (0.144, y - 0.14, z + r + 0.346),
        (-0.144, y - 0.14, z + r + 0.346),
        LIGHT,
    )


def entrance(f):
    # Recessed central bay. The side pilasters frame the smaller paired lights.
    f.wall(0, 0.203, -0.08, 5.36, 10.38, RED)
    f.wall(0, 0.178, 1.368, 5.36, 4.342, PORTLAND)
    for i in (-1, 1):
        x = 1.79 * i
        g = frame(f, x, 0, i=12 + i)
        for z, w, h, b in ((2.287, 0.668, 1.862, 4), (6.923, 0.693, 2.038, 5)):
            opening(g, 0, z, w, h, PORTLAND, b, 2, 0.23, False)
            for s in (-1, 1):
                g.b(
                    s * (w / 2 + 0.081),
                    0.027,
                    z - 0.072,
                    0.161,
                    0.235,
                    h + 0.224,
                    PORTLAND,
                )
                g.b(
                    s * (w / 2 + 0.023),
                    -0.086,
                    z - 0.061,
                    0.031,
                    0.046,
                    h + 0.116,
                    LIGHT,
                )
            for j in range(3):
                g.b(
                    0,
                    -0.014 - j * 0.032,
                    z + h + 0.046 * j,
                    w + 0.31 + j * 0.059,
                    0.143,
                    0.047,
                    PORTLAND,
                )
        for z, h in [(1.52, 0.604), (4.43, 0.636), (5.962, 0.822), (9.29, 0.343)]:
            g.b(0, 0.077, z, 1.193, 0.177, h, PORTLAND)
            for u in (-0.574, 0.574):
                g.b(u, -0.012, z, 0.064, 0.056, h, LIGHT)
            for t in [z, z + h - 0.055]:
                g.b(0, -0.027, t, 1.151, 0.061, 0.055, LIGHT)
        for x in (1.32 * i, 2.431 * i):
            f.b(x, -0.081, 2.138, 0.311, 0.254, 3.044, LIGHT)
            for z, w, h in (
                (2.09, 0.454, 0.096),
                (2.198, 0.374, 0.059),
                (5.09, 0.389, 0.109),
            ):
                f.b(x, -0.103, z, w, 0.286, h, PORTLAND)
        # Ionic order with tapered shafts and rolled capitals.
        u = 1.076 * i
        f.b(u, -0.467, 1.46, 0.453, 0.489, 0.717, STONE)
        f.b(u, -0.467, 2.138, 0.646, 0.623, 0.093, LIGHT)
        turned(
            f,
            u,
            -0.467,
            [
                (2.221, 0.262),
                (2.283, 0.262),
                (2.309, 0.215),
                (2.37, 0.246),
                (2.408, 0.204),
                (2.453, 0.188),
                (4.905, 0.149),
                (4.935, 0.195),
                (4.971, 0.159),
                (5.013, 0.225),
                (5.135, 0.24),
            ],
            PORTLAND,
            16,
        )
        for s in (-1, 1):
            for v, rad, m in (
                (-0.693, 0.097, LIGHT),
                (-0.703, 0.071, SOOT),
                (-0.719, 0.054, PORTLAND),
                (-0.73, 0.022, SOOT),
            ):
                disc(f, u + s * 0.185, v, 5.083, rad, m, 14)
        for z in (1.47, 3.993, 6.844, 8.872):
            f.b(i * 0.76, -0.021, z, 0.282, 0.267, 0.109, LIGHT)
        f.b(0.758 * i, 0.014, 1.448, 0.21, 0.206, 2.584, LIGHT)
        f.b(0.75 * i, 0.016, 6.822, 0.199, 0.201, 2.132, PORTLAND)
        for j in range(5):
            f.b(i * 0.771, -0.079, 1.55 + 0.48 * j, 0.199, 0.052, 0.433, PORTLAND)
    fan(f, 4.035, 0.643, 0.069)
    fan(f, 8.927, 0.648, 0.063)
    opening(f, 0, 6.907, 1.288, 2.014, PORTLAND, 4, 3, 0.226, False)
    f.b(0, 0.096, 1.452, 1.259, 0.182, 2.54, BLACK)
    for i in (-1, 1):
        for j, (z, h) in enumerate(
            ((1.576, 0.312), (1.973, 0.911), (2.983, 0.658), (3.714, 0.193))
        ):
            x = 0.29 * i
            f.b(x, -0.007, z, 0.483, 0.047, h, LEAD)
            f.b(x, -0.031, z + 0.029, 0.424, 0.034, h - 0.058, BLACK)
    disc(f, 0, -0.06, 2.89, 0.061, GOLD)
    arc(f, 0, -0.096, 2.813, 0.062, 0.017, GOLD, 0, tau)
    f.b(0, -0.044, 2.456, 0.247, 0.058, 0.044, GOLD)
    # The carved mask and festoons are low relief.
    disc(f, 0, -0.109, 4.838, 0.152, STONE)
    for s in (-1, 1):
        disc(f, s * 0.051, -0.12, 4.866, 0.024, SOOT)
        for i in range(6):
            a = 0.21 + i * 0.206
            disc(
                f,
                s * 0.924 * cos(a),
                -0.126,
                4.2 + 0.833 * sin(a),
                0.068 + 0.013 * (i % 3),
                STONE,
            )
    f.b(0, -0.133, 4.762, 0.045, 0.07, 0.109, PORTLAND)
    for span, y in ((5.386, -0.128), (2.739, -0.619)):
        for z, h, d, m in (
            (5.157, 0.079, 0.448, PORTLAND),
            (5.239, 0.202, 0.394, LIGHT),
            (5.449, 0.068, 0.44, SOOT),
            (5.521, 0.117, 0.593, PORTLAND),
            (5.645, 0.074, 0.64, STONE),
        ):
            f.b(0, y, z, span + d * 0.32, d, h, m)
        for j in range(round(span / 0.091)):
            f.b(
                -span / 2 + 0.045 + j * 0.091,
                y - 0.226,
                5.449,
                0.048,
                0.063,
                0.073,
                CREAM,
            )
    tri(
        f.p(-1.43, -0.768, 5.716),
        f.p(1.43, -0.768, 5.716),
        f.p(0, -0.768, 6.241),
        PORTLAND,
        f.k,
    )
    for s in (-1, 1):
        f.plate(
            (0, -0.96, 6.29),
            (1.482 * s, -0.96, 5.735),
            (1.482 * s, 0.127, 5.735),
            (0, 0.127, 6.29),
            SOOT,
        )
        for z, t, m in ((5.719, 0.13, LIGHT), (5.807, 0.066, CREAM)):
            f.bar((1.46 * s, -0.93, z), (0, -0.93, z + 0.542), t, m)
    # Keep the foot of the flight inside the existing paved landing.
    f.b(0, -0.276, -0.024, 2.616, 0.817, 1.472, STONE)
    for j in range(7):
        y = -1.779 + j * 0.168
        f.b(0, y, 0.055, 1.996, 0.166, 0.197 * (j + 1), SOOT)
        f.b(0, y - 0.012, 0.055 + 0.197 * (j + 1), 2.044, 0.181, 0.039, LIGHT)
    for i in (-1, 1):
        x = i * 1.211
        f.b(x, -1.666, 0.026, 0.364, 0.381, 1.337, STONE)
        f.b(x, -1.666, 1.363, 0.435, 0.436, 0.086, LIGHT)
        for u in (x - 0.151, x + 0.151):
            f.plate(
                (u, -1.67, 0.201),
                (u, -0.632, 1.13),
                (u, -0.632, 2.145),
                (u, -1.67, 1.37),
                STONE,
            )
        f.plate(
            (x - 0.185, -1.67, 1.381),
            (x + 0.185, -1.67, 1.381),
            (x + 0.185, -0.641, 2.18),
            (x - 0.185, -0.641, 2.18),
            LIGHT,
        )


def parapet(f, span, n):
    for z, d, h, m in (
        (10.11, 0.312, 0.097, LIGHT),
        (10.207, 0.372, 0.105, SOOT),
        (10.315, 0.543, 0.138, PORTLAND),
        (10.454, 0.405, 0.264, LIGHT),
        (10.72, 0.432, 0.074, STONE),
        (11.417, 0.412, 0.116, LIGHT),
        (11.533, 0.457, 0.052, SOOT),
    ):
        f.b(0, 0.064, z, span, d, h, m)
    for j in range(round(span / 0.122)):
        f.b(-span / 2 + 0.061 + j * 0.122, -0.14, 10.191, 0.067, 0.094, 0.117, PORTLAND)
    step = (span - 0.584) / n
    for j in range(n + 1):
        x = -step * n / 2 + j * step
        f.b(x, 0.047, 10.617, 0.593, 0.453, 0.796, PORTLAND)
        if j == n:
            break
        for i in range(8):
            u = x + 0.297 + (i + 0.5) * (step - 0.594) / 8
            turned(
                f,
                u,
                0.031,
                [
                    (10.781, 0.092),
                    (10.875, 0.092),
                    (10.912, 0.058),
                    (11.012, 0.115),
                    (11.211, 0.049),
                    (11.299, 0.063),
                    (11.332, 0.091),
                    (11.433, 0.095),
                ],
                LIGHT,
                6,
            )


def roof(f):
    # The low hipped roofs sit behind a pierced parapet on all four sides.
    for x, y, a, span, count in [
        (0, 0.02, 0, 18.52, 6),
        (0, 13.044, pi, 18.51, 6),
        (-9.13, 6.53, -pi / 2, 12.689, 4),
        (9.13, 6.53, pi / 2, 12.683, 4),
    ]:
        parapet(f.at(x, y, a), span, count)
    f.flat(0, 6.53, 10.353, 18.27, 13.094, SLATE)
    for y in (3.367, 9.703):

        def level(dx, dy, z, y=y):
            return [
                f.p(dx * s, dy * t + y, z)
                for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ]

        shell(level(8.849, 3.09, 10.36), level(6.349, 0.103, 11.514), SLATE, f.k)
        f.b(0, y, 11.496, 12.738, 0.239, 0.083, LEAD)
        for s in (-1, 1):
            for j in range(-10, 11):
                x = 0.601 * j
                f.bar(
                    (x, y + s * 3.087, 10.379), (x, y + s * 0.106, 11.528), 0.026, LEAD
                )
            for j in (-1, 1):
                f.bar(
                    (j * 8.85, y + s * 3.095, 10.371),
                    (j * 6.35, y + s * 0.093, 11.541),
                    0.065,
                    SOOT,
                )
    for s in (-1, 1):
        for y in (3.16, 9.921):
            x = 4.31 * s
            for z, h, w, d, m in (
                (10.395, 2.198, 0.718, 1.784, BRICK),
                (11.863, 0.123, 0.797, 1.882, LIGHT),
                (12.451, 0.123, 0.853, 1.942, RED),
                (12.591, 0.118, 0.948, 2.073, STONE),
                (12.703, 0.097, 0.826, 1.951, BRICK),
            ):
                f.b(x, y, z, w, d, h, m)
            for j in range(4):
                v = y + (j - 1.5) * 0.413
                turned(
                    f,
                    x,
                    v,
                    [
                        (12.796, 0.178),
                        (13.538, 0.137),
                        (13.554, 0.156),
                        (13.609, 0.155),
                    ],
                    RED,
                    12,
                )
                turned(f, x, v, [(13.601, 0.115), (13.616, 0.115)], BLACK, 12)
    for s in (-1, 1):
        f.b(4.253 * s, 6.555, 10.323, 0.691, 0.702, 2.178, RED)
        f.b(4.253 * s, 6.555, 12.50, 0.846, 0.855, 0.131, STONE)
        turned(
            f,
            4.253 * s,
            6.555,
            [(12.628, 0.183), (13.214, 0.145), (13.316, 0.166)],
            RED,
            12,
        )


def side_stack(g):
    def square(w, d, z):
        return [
            g.p(s * w / 2, t * d / 2, z)
            for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]

    for z, h, w, d, m in (
        (0.019, 5.85, 1.909, 1.282, BROWN),
        (5.649, 0.241, 1.953, 1.306, STONE),
        (5.891, 0.274, 1.9, 1.266, STOCK),
        (6.821, 2.85, 1.157, 1.032, BROWN),
        (9.678, 0.157, 1.269, 1.147, STOCK),
        (12.079, 0.096, 0.966, 0.961, BROWN),
        (12.183, 0.161, 0.863, 0.862, STOCK),
        (12.337, 0.118, 0.998, 0.994, SOOT),
    ):
        g.b(0, 0, z, w, d, h, m)
    for z, w, d, zt, wt, dt in (
        (6.152, 1.885, 1.263, 6.861, 1.15, 1.02),
        (9.827, 1.263, 1.135, 10.12, 0.897, 0.878),
        (10.115, 0.897, 0.878, 12.114, 0.749, 0.748),
    ):
        shell(square(w, d, z), square(wt, dt, zt), BROWN, g.k)
    for s in (-1, 1):
        g.b(0.469 * s, -0.554, 6.837, 0.191, 0.13, 2.825, STOCK)
    disc(g, 0, -0.66, 0.613, 0.594, BLACK)
    g.wall(0, -0.661, 0.061, 1.181, 0.563, BLACK)
    arc(g, 0, -0.675, 0.613, 0.596, 0.175, STOCK)
    opening(g.at(0, -0.864), 0, 0.127, 0.945, 0.671, SOOT, 3, 4, 0, False)
    g.b(0, 0, 12.448, 0.626, 0.627, 0.032, BLACK)


def rail(g, w, z, h=1.12):
    for t in (0.135, h - 0.127):
        g.b(0, 0, z + t, w, 0.055, 0.048, IRON)
    n = round(w / 0.152)
    for j in range(n + 1):
        x = w * (j / n - 0.5)
        t = 0.054 if j % 9 == 0 else 0.025
        g.b(x, 0, z, t, t, h, IRON)
        if j % 9 == 0:
            turned(
                g,
                x,
                0,
                [
                    (z + h - 0.015, 0.041),
                    (z + h + 0.055, 0.048),
                    (z + h + 0.113, 0.008),
                ],
                GOLD,
                6,
            )


def gallery_rail(g, w):
    g.b(0, 0, 8.208, w, 0.035, 0.035, IRON)
    n = round(w / 0.844)
    for i in range(n):
        x = -w / 2 + (i + 0.5) * w / n
        for s in (-1, 1):
            for t in (-1, 1):
                g.bar((x + s * 0.194, 0, 7.789), (x, 0, 7.789 + t * 0.203), 0.023, IRON)
            g.bar((x, 0, 7.789 + s * 0.203), (x, 0, 7.789 + s * 0.426), 0.021, IRON)
        g.b(x - w / n / 2, 0, 7.358, 0.021, 0.021, 0.861, IRON)
        g.b(x, 0, 7.779, w / n, 0.024, 0.02, IRON)


def bow(g, rear=False, north=False):
    # Three frames tangent to each bow, curved stock brick between the lights.
    # The north gallery has paired blind returns and no row of basement lights.
    half = 0.703
    R = 3.003
    angle = 0.708
    end = 1.188

    def p(a, r, z):
        return g.p(r * sin(a), -r * cos(a), z)

    def sweep(a, b, r, z, h, m, n):
        path = [a + (b - a) * j / n for j in range(n + 1)]
        for u, v in zip(path, path[1:]):
            quad(p(u, r, z), p(v, r, z), p(v, r, h), p(u, r, h), m, g.k)

    edge = 0.239
    for a, b in [
        (-end, -angle - edge),
        (-angle + edge, -edge),
        (edge, angle - edge),
        (angle + edge, end),
    ]:
        sweep(a, b, R, -0.06, 7.39 if rear else 8.032, STOCK, 6)
    for i in (-1, 0, 1):
        a = i * angle
        v = R * cos(edge)
        h = R * sin(edge)
        side = frame(g, v * sin(a), -v * cos(a), a, 5 + i + 4 * rear + 9 * north)
        openings = [
            (
                2.087,
                2.914,
                half * 1.84,
                4,
                3,
                0.25 if not north else (0.97 if i else 0.18),
            )
        ]
        if not north:
            openings.insert(0, (0.153, 0.892, 1.202, 3, 6, 0))
        bay(side, 2 * h, -0.063, 7.39 if rear else 8.033, openings, STOCK)
    bands = [(1.391, 0.058, 0.03, BROWN), (5.669, 0.231, 0.044, PORTLAND)]
    if not rear:
        bands.extend(
            [
                (7.363, 0.211, 0.061, LIGHT),
                (7.549, 0.118, 0.143, SOOT),
                (7.669, 0.344, 0.128, STONE),
                (8.01, 0.095, 0.16, LIGHT),
            ]
        )
    else:
        bands.append((7.326, 0.099, 0.079, STONE))
    for z, h, d, m in bands:
        for i in range(32):
            a, b = [-end + 2 * end * j / 32 for j in (i, i + 1)]
            quad(
                p(a, R + d, z),
                p(b, R + d, z),
                p(b, R + d, z + h),
                p(a, R + d, z + h),
                m,
                g.k,
            )
            for zt in (z, z + h):
                quad(
                    p(a, R + d, zt),
                    p(b, R + d, zt),
                    p(b, R - 0.14, zt),
                    p(a, R - 0.14, zt),
                    m,
                    g.k,
                )
    z = 7.361 if rear else 8.036
    cap([[p(-end + 2 * end * j / 32, R + 0.033, z) for j in range(33)]], SLATE, g.k)
    if rear:
        for j in range(9):
            a = (j - 4) * 0.256
            gallery_rail(g.at(2.899 * sin(a), -2.899 * cos(a), a), 0.741)


def wing(f, north):
    x = -12.856 if north else 12.852
    left, right = (-17, -9.13) if north else (9.13, 16.582)
    y = -3.64 if north else -3.5
    back = 4.702 if north else 16.646
    center = (left + right) / 2
    # Shell behind the front bow. Only the strips either side meet its springing.
    f.b(center, (y + back) / 2, -0.08, right - left, back - y, 7.426, STOCK)
    bow(f.at(x, y + 1.122), north=north)
    f.b(center, y + 1.893, 7.342, right - left, 3.786, 0.685, STOCK)
    for z, h, d, m in [
        (5.668, 0.229, 0.047, LIGHT),
        (7.361, 0.199, 0.054, STONE),
        (7.55, 0.105, 0.139, SOOT),
        (7.665, 0.341, 0.124, STONE),
        (8.011, 0.093, 0.152, LIGHT),
    ]:
        f.b(center, y + 0.368, z, right - left + 2 * d, 0.736 + 2 * d, h, m)
        for u in (left, right):
            f.b(u, y + 1.901, z + 0.002, 0.11 + d, 3.789, h - 0.004, m)
    # Infilled gallery light and cellar visible either side of the stairs.
    g = f.at(right if north else left, y / 2, pi / 2 if north else -pi / 2)
    g = g.at(0, -0.239)
    bay(
        g,
        -y,
        -0.066,
        7.36,
        [(0.132, 0.942, 1.194, 3, 6, 0), (2.103, 2.846, 1.35, 0, 0, 0)],
        BROWN,
    )
    for u in (-1, 1):
        g.b(-u * y / 2, 0.105, -0.052, 0.055, 0.251, 7.393, BROWN)
    g.b(0, 0.123, 5.673, -y, 0.34, 0.223, PORTLAND)
    g.b(0, 0.123, 7.336, -y, 0.352, 0.11, STONE)
    f.flat(center, (y + back) / 2, 7.355, right - left, back - y, SLATE)
    if north:
        f.b(-18.02, 3.526, -0.04, 2.055, 2.349, 7.393, BROWN)
        f.b(-14.29, 3.522, 7.259, 9.578, 2.45, 0.196, STONE)
        f.b(-10.336, 7.443, -0.035, 2.45, 5.572, 7.497, STOCK)
        f.b(-11.413, 9.814, -0.07, 4.636, 5.971, 10.361, BROWN)
        main_wall(f.at(0, 13.065, pi), [11.082], 9.136, 13.72, True)
        f.b(-11.397, 9.928, 10.284, 4.722, 6.35, 0.151, BRICK)
        f.flat(-11.397, 9.928, 10.447, 4.58, 6.067, SLATE)
        side_stack(f.at(-16.472, 1.172, -pi / 2))
        for i in range(3):
            for j in range(2):
                g = frame(f, -16.831 + i * 1.873, 4.957, pi, 5 + i + j)
                opening(
                    g,
                    0,
                    2.098 + j * 3.866,
                    0.921,
                    1.923 - j * 0.801,
                    BROWN,
                    4 - j,
                    3,
                    0,
                    False,
                )
        f.b(-15.006, 4.719, -0.03, 6.65, 0.096, 7.126, BROWN)
    else:
        bow(f.at(12.722, 15.523, pi), True)
        f.b(16.828, 6.686, -0.06, 0.574, 15.115, 7.395, BROWN)
        f.b(16.81, 6.689, 5.673, 0.681, 15.22, 0.22, LIGHT)
        f.b(16.809, 6.688, 7.328, 0.694, 15.219, 0.095, STONE)
        side_stack(f.at(16.812, 0.386, pi / 2))
        side_stack(f.at(16.783, 12.906, pi / 2))
        # Canted projection in the centre of the garden side.
        pts = [(16.5, 1.37), (19.207, 4.431), (19.18, 9.067), (16.44, 11.04)]
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            w = dist(a, b)
            g = frame(
                f,
                (a[0] + b[0]) / 2,
                (a[1] + b[1]) / 2,
                atan2(b[1] - a[1], b[0] - a[0]),
                i + 3,
            )
            bay(
                g,
                w,
                -0.086,
                7.357,
                [(0.135, 0.982, 1.34, 3, 6, 0), (2.242, 2.674, 1.325, 4, 3, 0.25)],
                STOCK,
            )
            for z, h, m in [
                (1.367, 0.075, BROWN),
                (5.677, 0.224, LIGHT),
                (7.319, 0.086, SOOT),
            ]:
                g.b(0, 0, z, w, 0.127, h, m)
            gallery_rail(g.at(0, 0.042), w)
        cap([[f.p(*p, 7.35) for p in pts]], SLATE, f.k)
        side_stair(f)
        f.b(9.116, 14.893, 0.017, 0.293, 3.433, 7.298, BROWN)
        g = f.at(8.967, 14.806, -pi / 2)
        bay(g, 3.436, -0.08, 7.37, [(1.984, 2.978, 1.334, 4, 3, 0.12)], STOCK)


def boundary(f):
    # A clear opening straddles the axis of the mapped path.
    for s in (-1, 1):
        g = f.at(9.239 * s, -11.97)
        g.b(0, 0, 0.019, 14.178, 0.326, 0.274, STONE)
        rail(g, 14.173, 0.28, 2.162)
        x = s * 16.704
        for z, h, w, m in (
            (0.026, 0.437, 0.789, LIGHT),
            (0.46, 2.859, 0.631, STONE),
            (3.311, 0.098, 0.748, LIGHT),
            (3.419, 0.161, 0.822, SOOT),
        ):
            f.b(x, -11.969, z, w, w, h, m)
        turned(
            f,
            x,
            -11.97,
            [
                (3.562, 0.344),
                (3.68, 0.284),
                (3.757, 0.147),
                (3.914, 0.263),
                (4.146, 0.208),
                (4.227, 0.126),
                (4.412, 0.034),
            ],
            LIGHT,
            10,
        )
        f.b(s * 17.623, -11.971, 0.047, 1.304, 0.421, 1.963, BROWN)
        f.b(s * 17.625, -11.972, 2.01, 1.317, 0.445, 0.101, STOCK)
        x = s * 1.872
        for u in (-0.251, 0.251):
            f.b(x + u, -11.97, 0.017, 0.064, 0.079, 3.274, IRON)
        for i in range(7):
            z = 0.298 + 0.434 * i
            arc(f, x, -11.98, z, 0.181, 0.022, IRON, 0, tau, 14)
            disc(f, x, -12.002, z, 0.044, GOLD, 10)
            f.b(x, -11.971, z + 0.173, 0.041, 0.036, 0.086, IRON)
        for i in range(4):
            z = 3.21 + 0.221 * i
            arc(f, x, -11.994, z, 0.285 - i * 0.053, 0.024, IRON, 0, tau, 14)
            disc(f, x, -12.01, z + 0.118, 0.051, GOLD, 9)
        for j in range(3):
            f.bar(
                (x, -11.97, 3.941),
                (x + 0.089 * (j - 1), -11.97, 4.226 - 0.077 * abs(j - 1)),
                0.033,
                GOLD,
            )
        # Open leaves return towards the house.
        rail(f.at(s * 1.651, -11.113, pi / 2), 1.639, 0.079, 2.747)
        for j in range(4):
            t = 0.193 + j * 0.343
            arc(f, s * t, -11.968, 3.247, 0.197, 0.024, IRON, 0, tau, 16)
            disc(f, s * t, -11.995, 3.247, 0.041, GOLD)
        arc(f, s * 0.679, -11.988, 3.671, 0.563, 0.037, IRON, 0, tau, 32)
        arc(f, s * 0.272, -11.976, 3.98, 0.274, 0.027, IRON, 0, tau, 21)
        for j in range(4):
            f.bar(
                (0, -11.967, 3.427 + j * 0.236),
                (s * 0.513, -11.967, 3.27 + j * 0.236),
                0.028,
                IRON,
            )
    f.b(0, -11.966, 3.021, 4.289, 0.083, 0.058, IRON)
    f.b(0, -11.969, 3.382, 0.044, 0.062, 1.127, IRON)
    for z in (3.568, 3.947, 4.192, 4.496):
        disc(f, 0, -12.003, z, 0.066, GOLD)
    # A low wall runs north from the raised garden terrace.
    f.b(-12.917, 14.391, 0.018, 6.521, 0.372, 2.012, BROWN)
    f.b(-12.921, 14.391, 2.031, 6.608, 0.398, 0.113, STONE)
    for x in (-16.122, -9.74):
        f.b(x, 14.392, 0.031, 0.482, 0.472, 2.348, STOCK)
        f.b(x, 14.392, 2.379, 0.55, 0.541, 0.108, LIGHT)


def garden(f):
    f.b(-0.401, 13.663, 0.023, 17.91, 1.28, 1.361, BRICK)
    f.b(-0.401, 13.685, 1.383, 18.022, 1.319, 0.183, LIGHT)
    for x in (-5.086, 4.136):
        g = f.at(x, 14.279, pi)
        rail(g, 6.297, 1.555, 0.99)
    for i in (-1, 1):
        g = f.at(i * 1.35, 13.069, pi)
        disc(g, 0, -0.068, 3.239, 0.319, PORTLAND)
        disc(g, 0, -0.076, 3.239, 0.282, BLUE)
        for j, w in enumerate((0.107, 0.294, 0.355, 0.299, 0.184)):
            g.wall(0, -0.084, 3.365 - j * 0.063, w, 0.023, CREAM)
    for x in (-4.663, 8.613):
        drain(f.at(x, 13.076, pi))
    for i in range(6):
        x = -0.477
        f.b(x, 15.287 - 0.172 * i, 0.032, 2.73, 0.17, 0.213 * (i + 1), SOOT)
        f.b(x, 15.29 - 0.172 * i, 0.033 + 0.213 * (i + 1), 2.763, 0.174, 0.039, LIGHT)


def drain(g):
    turned(g, 0, -0.103, [(0.104, 0.067), (9.999, 0.067)], IRON, 8)
    for j in range(7):
        g.b(0, -0.084, 0.608 + j * 1.428, 0.185, 0.199, 0.066, LEAD)
    g.b(0, -0.134, 9.664, 0.245, 0.261, 0.326, LEAD)


def planter(f):
    # Cast lead tubs by the steps, with quatrefoils and mixed summer planting.
    f.b(0, 0, 0.044, 1.594, 0.511, 0.638, LEAD)
    f.b(0, 0, 0.685, 1.659, 0.56, 0.046, SOOT)
    f.flat(0, 0, 0.733, 1.513, 0.468, 47)
    for x in (-0.39, 0.39):
        for j in range(4):
            a = j * pi / 2
            arc(
                f,
                x + 0.112 * cos(a),
                -0.264,
                0.368 + 0.112 * sin(a),
                0.116,
                0.022,
                SOOT,
                a - 0.5 * pi,
                a + 0.5 * pi,
                10,
            )
        for s in (-1, 1):
            f.b(x + s * 0.326, -0.259, 0.111, 0.018, 0.022, 0.491, SOOT)
    for j in range(46):
        x = 0.718 * sin(j * 4.83)
        y = 0.194 * cos(j * 7.81)
        h = 0.81 + 0.153 * (0.5 + 0.5 * sin(j * 6.67))
        for i in range(6):
            a = 2.4 * i + j
            r = 0.124 + 0.049 * cos(j + i)
            end = (x + r * cos(a), y + r * sin(a), h - 0.043 + 0.042 * cos(j * i))
            u = x + 0.063 * cos(a)
            v = y + 0.063 * sin(a)
            f.plate(
                (x, y, 0.733),
                (u - 0.048 * sin(a), v + 0.048 * cos(a), h),
                end,
                (u + 0.048 * sin(a), v - 0.048 * cos(a), h - 0.015),
                48 if (i + j) % 3 else 49,
            )
        if j % 4:
            for i in range(5):
                a = i * tau / 5
                f.plate(
                    (x, y, h - 0.027),
                    (x + 0.039 * cos(a - 0.743), y + 0.039 * sin(a - 0.743), h + 0.027),
                    (x + 0.053 * cos(a), y + 0.053 * sin(a), h + 0.054),
                    (x + 0.039 * cos(a + 0.743), y + 0.039 * sin(a + 0.743), h + 0.027),
                    (43, 45, 46, 43, 46)[j % 5],
                )


def roof_detail(f):
    # Seamed lead and narrow perimeter gutters over the one-storey galleries.
    for x, y, w, d, z in (
        (12.843, 8.263, 7.28, 16.213, 7.363),
        (-13.083, 2.313, 7.545, 4.34, 7.368),
        (-11.4, 9.926, 4.433, 5.869, 10.451),
        (12.852, -1.566, 7.344, 3.412, 8.036),
        (-12.861, -1.69, 7.121, 3.562, 8.039),
    ):
        f.flat(x, y, z, w, d, SLATE)
        for s in (-1, 1):
            f.b(x + s * w * 0.489, y, z - 0.014, 0.089, d, 0.099, LEAD)
            f.b(x, y + s * d * 0.489, z - 0.011, w, 0.097, 0.105, SOOT)
        n = round(w / 0.566)
        for i in range(1, n):
            f.b(x + w * (i / n - 0.5), y, z - 0.01, 0.031, d - 0.076, 0.051, LEAD)
    # Lock the diamond guard to the outboard edge and the rear bow.
    gallery_rail(f.at(16.069, 15.432, pi / 2), 2.101)
    for x, y in ((9.333, 16.482), (16.044, 16.482)):
        gallery_rail(f.at(x, y), 0.906)
    for side in (-1, 1):
        g = f.at(9.14 * side, 6.56, pi / 2 * side)
        g.b(0, 0.119, 7.258, 13.137, 0.239, 2.999, RED)
        g.b(0, -0.027, 9.902, 13.099, 0.113, 0.094, BRICK)
        for y in (3.137, 9.932):
            h = f.at(9.17 * side, y, pi / 2 * side)
            h.b(0, -0.054, 8.414, 0.48, 0.139, 0.619, LEAD)
            for j in range(6):
                h.b(0, -0.14, 8.439 + 0.104 * j, 0.478, 0.092, 0.036, SOOT)
    # Tall north return has no rear bow. Close its end and the garden bay cheek.
    f.b(-13.655, 12.921, -0.03, 0.127, 0.269, 10.321, BROWN)
    f.b(-9.116, 12.923, -0.032, 0.063, 0.275, 10.355, RED)
    f.b(-14.984, 4.683, -0.036, 6.44, 0.062, 7.233, BROWN)
    f.b(-17.051, -1.321, 5.677, 0.144, 4.64, 0.223, LIGHT)
    f.b(-17.035, -1.314, 1.403, 0.105, 4.63, 0.048, BROWN)
    f.b(16.612, -1.782, 5.676, 0.132, 3.649, 0.221, LIGHT)
    f.b(16.631, -1.862, 1.397, 0.102, 3.416, 0.058, BROWN)
    for x in (-15.57, -12.693):
        g = f.at(x, 4.89, pi)
        turned(g, 0, -0.119, [(0.03, 0.057), (7.21, 0.055)], IRON, 8)
        g.b(0, -0.107, 6.94, 0.221, 0.283, 0.239, LEAD)
    f.b(8.95, 13.123, -0.076, 0.293, 0.262, 7.401, STOCK)
    f.b(8.967, 16.531, -0.072, 0.298, 0.242, 7.408, STOCK)


def side_stair(f):
    # Seen from the south, the bottom of the stack is an arched cellar
    # light. The stair is offset into the inside corner beside the bay.
    edge = 20.69
    back = edge - 7 * 0.302
    rise = 0.177
    top = 0.026 + 7 * rise
    for i in range(7):
        x = edge - (i + 0.5) * 0.302
        h = rise * (i + 1)
        f.b(x, 2.417, 0.026, 0.301, 1.414, h, SOOT)
        f.b(x + 0.138, 2.417, h + 0.005, 0.048, 1.407, 0.029, LEAD)
    # The landing reaches behind the return. The back wall and a small
    # notice are visible in the exterior photograph. No invented door.
    f.b((back + 17.108) / 2, 2.417, 0.018, back - 17.108, 1.428, top - 0.018, SOOT)
    f.b(17.391, 2.413, top, 0.463, 1.89, 0.978, BROWN)
    f.b(17.407, 2.413, top + 0.977, 0.529, 1.921, 0.065, SLATE)
    for v in (1.579, 3.255):
        f.b((17.109 + edge) / 2, v, 0.043, edge - 17.109, 0.298, 1.265, BROWN)
        f.b((17.171 + back) / 2, v, 1.301, back - 17.171, 0.297, 0.942, BROWN)
        f.b((17.151 + back) / 2, v, 2.241, back - 17.151, 0.341, 0.073, SLATE)
        f.bar((edge, v, 1.343), (back, v, 2.274), 0.113, SLATE)
        for d in (-0.148, 0.148):
            f.plate(
                (edge, v + d, 1.296),
                (back, v + d, 1.296),
                (back, v + d, 2.244),
                (edge, v + d, 1.314),
                BROWN,
            )
    g = f.at(17.642, 2.416, pi / 2)
    g.b(0, 0, 1.662, 0.247, 0.036, 0.38, CREAM)
    for j in range(5):
        g.wall(0, -0.019, 1.924 - j * 0.037, 0.191 if j < 3 else 0.138, 0.012, SLATE)


def run():
    f = HOUSE
    f.b(0, 6.527, -0.083, 18.234, 12.456, 10.416, RED)
    main_wall(f, [-7.047, -4.481], -9.13, -2.678)
    main_wall(f, [4.481, 7.047], 2.678, 9.13)
    for s in (-1, 1):
        f.b(s * 2.729, 0.179, -0.069, 0.103, 0.35, 10.344, RED)
        drain(f.at(s * 2.856, 0))
    entrance(f.at(0, 0.072))
    main_wall(f.at(0, 13.063, pi), [-6.673, -2.471, 0, 2.471, 6.673], -9.13, 9.13, True)
    roof(f)
    wing(f, True)
    wing(f, False)
    garden(f)
    boundary(f)
    roof_detail(f)
    planter(f.at(2.593, -0.514))
