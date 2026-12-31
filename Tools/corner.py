"""The Grange Cinema and the painted end wall opposite it on Messina Avenue."""

from math import cos, pi, sin
from random import Random

from district import data
from mesh import tri
from stockedge import body, casting, disc, elevation, pane
from stockwell import bow
from wardian import tree

GRANGE, END = 95213606, 239099490
EXCLUDE = {GRANGE, END}
CAMERAS = [
    ("The Grange", (-7900.12, 3583.71, 2.14), (-7896.21, 3604.54, 9.12), 59),
    (
        "Messina Avenue junction",
        (-7863.12, 3620.18, 2.06),
        (-7890.28, 3604.85, 4.821),
        54,
    ),
    ("Grange Cinema roof", (-7931.97, 3587.81, 25.6), (-7900.62, 3617.06, 9.71), 49),
]

WHITE, CREAM, GLASS, LIT, BLACK, LEAD, IRON = 222, 203, 201, 207, 205, 221, 204
WINE, RED, PLUM, WOOD, COPPER, SLATE = 223, 196, 200, 208, 216, 19


def cupola(f):
    # A ribbed dark metal dome on the canted entrance. Its lantern is open on all sides.
    g = casting(f)

    def surface(t):
        return 5.14 * cos(t), 10.67 + 4.51 * sin(t)

    ts = [i * 1.403 / 16 for i in range(17)]
    g.lathe(
        0,
        0,
        [(10.49, 5.08), (10.579, 5.181), (10.64, 5.189)]
        + [(z, r) for r, z in map(surface, ts)],
        LEAD,
        64,
    )
    for j in range(8):
        h = g.child(0, 0, pi / 8 + j * pi / 4)
        r, z = surface(0)
        for t in ts[1:]:
            a, b = surface(t)
            h.limb((r, 0, z), (a, 0, b), 0.076, 0.077, 204, 6)
            r, z = a, b
        h.lathe(
            0.82,
            0,
            [
                (15.63, 0.137),
                (15.78, 0.139),
                (15.83, 0.091),
                (17.03, 0.075),
                (17.12, 0.11),
                (17.18, 0.12),
            ],
            CREAM,
            10,
        )
    g.lathe(
        0,
        0,
        [(15.02, 0.99), (15.50, 0.98), (15.58, 1.096), (15.67, 1.097)],
        IRON,
        8,
        pi / 8,
    )
    g.lathe(
        0,
        0,
        [
            (17.15, 1.06),
            (17.42, 1.068),
            (17.5, 1.16),
            (17.63, 1.16),
            (17.69, 0.894),
            (17.82, 0.89),
            (18.11, 0.841),
            (18.37, 0.687),
            (18.53, 0.45),
            (18.6, 0.13),
            (18.78, 0.111),
            (18.84, 0.147),
            (18.96, 0.099),
            (19.39, 0.048),
            (20.15, 0.022),
        ],
        COPPER,
        16,
    )


def belt(g, w):
    for h, d, z, m in [
        (0.463, 0.069, 0.05, WINE),
        (0.133, 0.227, 4.291, CREAM),
        (0.181, 0.343, 4.424, WHITE),
        (0.076, 0.388, 4.605, IRON),
        (0.225, 0.219, 8.76, CREAM),
        (0.131, 0.299, 9.01, WHITE),
        (0.17, 0.404, 9.141, CREAM),
        (0.109, 0.469, 9.327, WHITE),
        (0.117, 0.236, 10.508, WHITE),
    ]:
        g.b(w / 2, -0.46 * d, z, w + 0.03, d, h, m)


def pier(g, x, w):
    # Rustication and moulded capitals.
    for z, h, n in [(0.43, 3.81, 9), (4.676, 4.302, 10), (9.465, 1.055, 2)]:
        g.b(x, -0.1, z, w - 0.058, 0.236, h, CREAM)
        for i in range(n):
            g.b(x, -0.196, z + i * h / n, w, 0.167, h / n - 0.024, WHITE)
        g.b(x, -0.172, z + h - 0.18, w + 0.12, 0.413, 0.097, CREAM)
        g.b(x, -0.172, z + h - 0.083, w + 0.194, 0.47, 0.078, WHITE)


def tracery(g, x, z, r, depth):
    for j in range(16):
        a, b = j * pi / 16, (j + 1) * pi / 16

        def p(t, u):
            return (x + u * cos(t), depth, z + u * sin(t))

        g.plate(p(a, r), p(b, r), p(b, r + 0.085), p(a, r + 0.085), WHITE)
        if j in (5, 10):
            g.bar(p(a, r * 0.44), p(a, r), 0.061, WHITE)


def portal(g, w, i):
    x = w * 0.5
    belt(g, w)
    for s in (-1, 1):
        pier(g, x + s * (x - 0.139), 0.46)
        g.b(x + s * 1.231, -0.121, 4.751, 0.217, 0.226, 3.593, WHITE)
        g.b(x + s * 1.231, -0.13, 8.351, 0.327, 0.31, 0.124, WHITE)
    g.wall(x, -0.013, 0.438, w - 0.69, 2.358, BLACK)
    g.wall(x, -0.031, 0.466, 1.98, 2.019, WOOD if i != 2 else LIT)
    for j in range(5):
        g.b(x + (j - 2) * 0.477, -0.038, 0.495, 0.053, 0.097, 1.983, WOOD)
    for j in range(3):
        g.b(x, -0.084, 0.548 + 0.891 * j, 2.042, 0.036, 0.063, WOOD)
    for s in (-1, 1):
        casting(g).lathe(
            x + s * (x - 0.653),
            -0.13,
            [
                (0.447, 0.232),
                (0.511, 0.238),
                (0.591, 0.181),
                (2.452, 0.16),
                (2.49, 0.216),
                (2.59, 0.22),
            ],
            WINE,
            16,
        )
    for j in range(2):
        g.b(x, -0.295, 0.095 + j * 0.174, 2.032, 1.16 - 0.523 * j, 0.174, 212)
    g.b(x, -0.107, 2.554, w - 0.527, 0.26, 1.731, CREAM)
    g.b(x, -0.271, 4.138, w - 0.697, 0.117, 0.054, 215)
    if i == 2:
        g.sign("HELP CENTRE", x, -0.247, 2.89, 2.438, 0.254, 215, 0.167)
        g.sign("UCKG", x, -0.25, 3.274, 0.651, 0.168, IRON, 0.15)
        pts = [
            (0, 0),
            (-0.381, 0.286),
            (-0.378, 0.429),
            (-0.272, 0.511),
            (-0.131, 0.511),
            (0, 0.427),
            (0.128, 0.511),
            (0.273, 0.511),
            (0.378, 0.432),
            (0.381, 0.279),
        ]
        for j, (a, b) in enumerate(pts):
            u, v = pts[j - 1]
            tri(
                g.p(x + a, -0.251, 3.534 + b),
                g.p(x + u, -0.251, 3.534 + v),
                g.p(x, -0.251, 3.802),
                WINE,
                g.k,
            )
        for s in (-1, 1):
            g.bar((x, -0.278, 3.721), (x + s * 0.23, -0.278, 3.916), 0.064, WHITE)
    g.wall(x, -0.016, 4.973, 1.836, 1.882, BLACK)
    g.wall(x, -0.029, 5.047, 1.518, 1.766, GLASS)
    bow(g, x, -0.041, 6.798, 0.914, GLASS, 0.116)
    tracery(g, x, 6.798, 0.451, -0.094)
    tracery(g, x, 6.798, 0.713, -0.092)
    for s in (-1, 1):
        for u in (0.431, 0.766):
            g.b(x + s * u, -0.071, 5.038, 0.077, 0.107, 1.811, WHITE)
    g.b(x, -0.113, 6.754, 1.67, 0.076, 0.104, WHITE)
    g.b(x, -0.077, 4.933, 1.961, 0.285, 0.13, WHITE)
    g.b(x, -0.125, 7.766, 0.268, 0.267, 0.396, CREAM)
    g.b(x, -0.127, 8.098, 0.39, 0.328, 0.121, WHITE)
    g.wall(x, -0.036, 9.649, w - 0.91, 0.661, CREAM)


def canopy(g, x):
    for i in range(18):
        a, b = i * pi / 18, (i + 1) * pi / 18

        def p(t, y):
            return x + 2.39 * cos(t), y, 3.002 + 0.983 * sin(t)

        g.plate(p(a, 0), p(a, -2.211), p(b, -2.211), p(b, 0), 206)
        g.bar(p(a, -2.21), p(b, -2.21), 0.11, IRON)
    for j in range(6):
        u = x + (j - 2.5) * 0.717
        g.wall(u, -0.036, 0.13, 0.706, 2.786, GLASS)
        for k in range(6):
            g.wall(u, -0.061, 0.17 + 0.527 * k, 0.747, 0.066, WOOD)
        g.b(u - 0.349, -0.053, 0.13, 0.091, 0.104, 2.862, WOOD)
        g.b(u + 0.212, -0.133, 1.21, 0.043, 0.072, 0.353, 217)
    bow(g, x, -0.03, 2.943, 2.16, GLASS, 0.089, 0.402)


def highroad(g, w):
    belt(g, w)
    for j in range(9):
        pier(g, 0.362 + (w - 0.724) * j / 8, 0.618)
    step = (w - 0.724) / 8
    for j in range(8):
        x = 0.362 + (j + 0.5) * step
        f = g.at(x, 0, index=j + 1)
        if j == 6:
            canopy(g, x)
        else:
            for k in range(8):
                u = (k - 3.5) * 0.586
                f.wall(u, -0.021, 0.986, 0.533, 1.652, GLASS)
                f.b(u - 0.262, -0.038, 0.964, 0.047, 0.112, 1.691, WHITE)
            f.b(0, -0.031, 0.866, 4.833, 0.239, 0.124, WHITE)
        if j in (0, 6):
            f.wall(0, -0.016, 5.207, 3.864, 2.123, CREAM)
            bow(f, 0, -0.018, 7.33, 1.932, CREAM, 0.132, 0.521)
            f.b(0, -0.085, 8.236, 0.331, 0.215, 0.322, WHITE)
            f.sign("THE GRANGE", 0, -0.065, 7.511, 1.96, 0.221, 212, 0.14)
        else:
            f.wall(0, -0.021, 5.013, 4.611, 3.153, GLASS)
            for k in range(6):
                u = (k - 2.5) * 0.92
                f.b(
                    u,
                    -0.084,
                    4.995,
                    0.123,
                    0.14,
                    3.228 if k in (0, 1, 4, 5) else 1.781,
                    WHITE,
                )
            tracery(f, 0, 6.742, 1.303, -0.112)
            tracery(f, 0, 6.742, 0.552, -0.112)
            for z in (5.012, 6.718, 8.146):
                f.b(0, -0.113, z, 4.679, 0.11, 0.096, WHITE)
            for k in range(1, 24):
                f.wall((k - 12) * 0.19, -0.029, 5.061, 0.019, 3.045, IRON)
            for k in range(1, 12):
                f.wall(0, -0.032, 5.054 + k * 0.251, 4.61, 0.019, IRON)
        if j in (0, 3, 6):
            for k in range(3):
                f.b(0, 0.032, 10.53 + 0.221 * k, 5.018 - k * 1.123, 0.396, 0.222, WHITE)
            if j == 3:
                f.sign("THE GRANGE", 0, -0.061, 9.682, 3.89, 0.376, 212)
    # Mansard curtain along the main elevation, broken by the dome.
    g.plate(
        (0.03, 0.14, 10.492),
        (41.63, 0.14, 10.492),
        (40.82, 1.78, 13.706),
        (1.583, 1.78, 13.706),
        SLATE,
    )
    g.b(21.213, 1.79, 13.621, 39.578, 0.24, 0.179, 199)


def return_wall(f, w):
    # Leave the paired service doors clear down to the threshold.
    centres = (1.932, 11.36, 21.122)
    left = 0
    for x in centres:
        right = x - 0.969
        f.b((left + right) / 2, -0.042, 0.05, right - left, 0.113, 0.611, 212)
        for sign in (-1, 1):
            f.b(x + sign * 0.969, -0.066, 0.097, 0.074, 0.131, 2.936, BLACK)
            f.b(x + sign * 0.145, -0.112, 1.037, 0.036, 0.078, 0.288, 212)
        left = x + 0.969
    f.b((left + w) / 2, -0.042, 0.05, w - left, 0.113, 0.611, 212)
    for z, h, d, m in (
        (4.22, 0.177, 0.186, 196),
        (4.413, 0.11, 0.218, 199),
        (8.893, 0.606, 0.21, 196),
        (9.514, 0.134, 0.321, 199),
        (10.381, 0.17, 0.184, 196),
    ):
        f.b(w / 2, -d * 0.417, z, w, d, h, m)
    for x in (0.352, 7.988, 16.998, w - 0.377):
        f.b(x, -0.093, 4.541, 0.679, 0.207, 4.42, RED)
        for j in range(9):
            f.b(x, -0.152, 4.571 + 0.474 * j, 0.744, 0.175, 0.118, 199)
        f.b(x, -0.137, 8.776, 0.89, 0.294, 0.145, 199)
    for i, x in enumerate(
        (1.932, 4.136, 6.363, 9.409, 11.36, 13.611, 15.554, 18.941, 21.122, 23.17)
    ):
        g = f.at(x, 0, index=i + 2)
        pane(g, 0, 7.172, 1.103, 1.035, CREAM)
        g.b(0, -0.061, 8.263, 1.45, 0.175, 0.242, 212)
        if x in centres:
            g.wall(0, -0.02, 0.081, 1.912, 2.932, IRON)
            g.b(0, -0.11, 3.033, 2.213, 0.317, 0.136, 212)
            g.b(0, -0.051, 0.192, 0.077, 0.111, 2.752, BLACK)
        else:
            pane(g, 0, 2.481, 0.864, 0.856, IRON)
            g.b(0, -0.048, 3.385, 1.157, 0.159, 0.114, 212)
    f.b(w * 0.5, 0.267, 10.506, 9.031, 0.915, 1.67, RED)
    for i in range(3):
        g = f.at(w * 0.5 + 2.34 * (i - 1), -0.205, index=i + 20)
        pane(g, 0, 10.596, 1.886, 1.413, IRON)
    for i in range(4):
        f.b(w * 0.5 + 2.34 * (i - 1.5), -0.24, 9.691, 0.364, 0.362, 2.519, 199)
    f.b(w * 0.5, -0.104, 12.153, 9.231, 0.66, 0.207, 199)
    for s in (-1, 1):
        f.bar(
            (w * 0.5 + s * 4.525, -0.257, 12.339), (w * 0.5, -0.257, 13.752), 0.28, 199
        )
    tri(
        f.p(w * 0.5 - 4.52, -0.204, 12.221),
        f.p(w * 0.5 + 4.52, -0.204, 12.221),
        f.p(w * 0.5, -0.204, 13.727),
        196,
        f.k,
    )


def street_tree(f, x, y, h, rng):
    g = casting(f)
    # Lift the crowns clear of the walking route. A split pit grate surrounds each trunk.
    g.limb((x, y, 0.072), (x, y, 2.61), 0.138, 0.091, 69, 10)
    tree(g, x, y, 2.605, h, rng)
    for s in (-1, 1):
        for j in range(7):
            f.b(x + 0.062 * (j - 3), y + s * 0.274, 0.082, 0.031, 0.314, 0.031, IRON)


def cinema(r):
    body(r, -0.11, 10.551, PLUM, 57130)
    g, w = elevation(r[0], r[1], 57131)
    # The higher roof behind the screens has parapets on all sides.
    g.b(24.89, 21.841, 10.48, 47.394, 27.052, 2.776, PLUM)
    g.b(24.89, 21.841, 13.256, 47.446, 27.076, 0.17, LEAD)
    g.b(24.867, 22.057, 13.424, 45.518, 25.137, 0.537, SLATE)
    g.b(21.032, 5.348, 10.492, 39.166, 7.105, 3.124, LEAD)
    g.wall(w / 2, -0.005, 0, w, 10.55, WHITE)
    highroad(g, w)
    cupola(g.at(45.494, 5.246))
    for i in (1, 2, 3):
        t, d = elevation(r[i], r[i + 1], 57160 + i)
        t.wall(d / 2, -0.004, 0, d, 10.55, WHITE)
        portal(t, d, i)
    t, d = elevation(r[5], r[6], 57164)
    return_wall(t, d)
    for i in (6, 7):
        t, d = elevation(r[i], r[(i + 1) % 8], 57190 + i)
        t.b(d / 2, -0.029, 0.04, d, 0.118, 0.674, 212)
        t.b(d / 2, -0.054, 8.927, d, 0.213, 0.276, RED)
        t.b(d / 2, -0.078, 10.417, d, 0.22, 0.214, 199)
        count = 12 if i == 6 else 9
        for j in range(count):
            u = (j + 0.5) * d / count
            q = t.at(u, 0, index=30 + j)
            if i == 7 and j == 0:
                q.wall(0, -0.009, 0, d / count, 10.55, WHITE)
            if i == 7 or 2 <= j <= 9:
                for z in (4.572, 7.286):
                    pane(q, 0, z, 1.46, 1.332, CREAM)
            if j % 4 == 1:
                q.wall(0, -0.014, 0.121, 2.04, 2.709, IRON)
                q.b(0, -0.106, 2.853, 2.265, 0.314, 0.183, 212)
            else:
                pane(q, 0, 1.959, 1.194, 0.945, IRON)
    # Cast-iron barrier either side of the main entrance tree, behind the kerb.
    for start, stop in ((27.7, 32.34), (33.61, 36.842)):
        for z in (0.174, 0.984):
            g.b((start + stop) * 0.5, -4.983, z, stop - start, 0.044, 0.062, IRON)
        count = round((stop - start) / 0.135)
        for j in range(count + 1):
            x = start + (stop - start) * j / count
            if j % 10 and j != count:
                g.b(x, -4.982, 0.186, 0.031, 0.037, 0.906, IRON)
            else:
                casting(g).lathe(
                    x,
                    -4.982,
                    [
                        (0.057, 0.085),
                        (0.229, 0.085),
                        (0.267, 0.051),
                        (0.948, 0.052),
                        (1.021, 0.069),
                        (1.159, 0.062),
                        (1.217, 0.017),
                    ],
                    BLACK,
                    8,
                )
    rng = Random(1379255)
    for f, x, y, h in (
        (g, 10, -5.46, 7.45),
        (g, 33, -4.97, 6.66),
        (elevation(r[5], r[6], 57161)[0], 6.365, -1.865, 5.47),
        (elevation(r[5], r[6], 57161)[0], 16.718, -1.894, 5.07),
    ):
        street_tree(f, x, y, h, rng)


# Faces along the parade opposite the dome. Number, way, historic fascia, paint and lettering.
PARADE = [
    (219, 123704048, "KIAZ", WHITE, 226),
    (221, 123704057, "KILBURN MALL", BLACK, WHITE),
    (223, 123704067, "KHYBER", 204, 217),
    (225, 123704054, "KILBURN", BLACK, WHITE),
]
EXCLUDE.update(u for _, u, *_ in PARADE)


def shop(g, w, n, name, paint, ink):
    x = w * 0.5
    h = 2.638
    side = 226 if n == 232 else paint
    g.wall(x, -0.016, 0.089, w - 0.023, h, 202)
    g.b(x, -0.123, h, w - 0.031, 0.29, 0.939, paint)
    g.b(x, -0.14, h + 0.944, w - 0.039, 0.302, 0.102, IRON)
    g.b(x, -0.144, h - 0.095, w - 0.034, 0.313, 0.094, side)
    if n == 225:
        g.sign("KILBURN", 1.33, -0.284, h + 0.561, 1.532, 0.199, WHITE)
        g.sign("MEAT", 1.33, -0.282, h + 0.298, 0.971, 0.194, WHITE)
        g.sign("VILLAGE", 1.33, -0.283, h + 0.063, 1.647, 0.183, WHITE)
        disc(g, x, -0.289, h + 0.48, 0.436, 226)
        disc(g, x, -0.298, h + 0.48, 0.317, WINE)
        g.b(x, -0.301, h - 0.035, w - 0.47, 0.291, 0.147, WHITE)
        g.b(x, -0.379, h - 0.135, w - 0.496, 0.118, 0.089, 226)
    elif n == 232:
        g.b(0.609, -0.29, 2.823, 0.546, 0.079, 0.563, 226)
        g.sign("TE", 0.609, -0.338, 2.963, 0.341, 0.227, WHITE, 0.18)
        g.sign(name, x + 0.301, -0.286, h + 0.313, w - 0.98, 0.307, ink, 0.123)
    else:
        g.sign(
            name, x, -0.283, h + 0.333, min(3.936, len(name) * 0.384), 0.333, ink, 0.156
        )
    door = w * {232: 0.284, 219: 0.612, 221: 0.553, 223: 0.228, 225: 0.604}[n]
    a, b = door - 0.534, door + 0.534
    for j, (u, v) in enumerate(((0.147, a), (a, b), (b, w - 0.147))):
        m = g.at((u + v) / 2, 0, index=j + 1)
        t = v - u
        y = -0.04 if j == 1 else -0.163
        m.wall(
            0,
            y,
            0.18 if j == 1 else 0.49,
            t - 0.035,
            2.31 if j == 1 else 1.991,
            LIT if j == 1 else 201,
        )
        if j == 1:
            m.b(0, -0.134, 0.096, t, 0.417, 0.069, 212)
            m.b(0, -0.089, 2.157, t, 0.156, 0.093, paint)
            m.b(0.291, -0.131, 0.92, 0.058, 0.056, 0.479, 217)
        else:
            m.b(0, -0.113, 0.077, t, 0.248, 0.407, side)
            m.b(0, -0.135, 0.46, t, 0.262, 0.079, 206)
            if n in (219, 223, 232, 225):
                levels = 2 if n == 232 else 3
                for k in range(levels):
                    r = 0.599 + k * 0.284
                    m.b(0, -0.171, r, t - 0.053, 0.026, 0.045, 206)
                    count = max(1, round(t / 0.184))
                    for l in range(count):
                        u = (t - 0.129) * ((l + 0.5) / count - 0.5)
                        m.wall(
                            u,
                            -0.171,
                            r + 0.059,
                            0.11,
                            0.085 + 0.043 * ((k + l) % 3),
                            [203, 223, 213, 208, 215][(l + 3 * k + n) % 5],
                        )
            if n == 221:
                m.wall(0, -0.174, 0.862, t - 0.14, 1.159, 206)
            if n == 232:
                for k in range(3):
                    m.wall(
                        0,
                        -0.185,
                        1.264 + 0.227 * k,
                        t - 0.081,
                        0.141,
                        (226, WHITE, 224)[k],
                    )
        for s in (-1, 1):
            m.b(
                s * (t * 0.5 - 0.026),
                -0.107,
                0.123,
                0.045,
                0.229,
                2.455,
                206 if n == 232 else paint,
            )
    for s in (-1, 1):
        g.b(x + s * (x - 0.099), -0.137, 0.068, 0.174, 0.286, 3.398, side)


def terrace(g, w, n):
    for j in range(3):
        f = g.at(w * (j + 0.5) / 3, 0, index=j + 10)
        for z, h in ((4.302, 1.951), (7.677, 1.742)):
            pane(f, 0, z, 1.201, h, WHITE, 0, True)
            f.b(0, -0.073, z + h + 0.063, 1.401, 0.169, 0.149, CREAM)
            if z < 6 and n != 232:
                for s in (-1, 1):
                    f.bar(
                        (s * 0.761, -0.178, z + h + 0.169),
                        (0, -0.178, z + h + 0.531),
                        0.136,
                        CREAM,
                    )
                    f.b(s * 0.61, -0.106, z, 0.095, 0.244, h + 0.111, CREAM)
            f.b(0, -0.099, z - 0.16, 1.426, 0.271, 0.083, 212)
    g.b(w / 2, -0.082, 6.963, w - 0.012, 0.223, 0.142, CREAM)
    g.b(w / 2, -0.06, 10.189, w - 0.037, 0.244, 0.198, 212)
    g.b(w / 2, -0.106, 10.402, w - 0.029, 0.318, 0.139, CREAM)
    for k in range(10):
        g.b(w * (k + 0.5) / 10, -0.114, 10.078, 0.148, 0.205, 0.117, CREAM)


def parade(r, n, name, paint, ink, key):
    end = n == 232
    # Shared party walls. Allow for the narrow footway in front of number 232.
    r = list(r)

    def move(i, j, d):
        r[i] = tuple(a + (b - a) * d for a, b in zip(r[i], r[j]))

    if end:
        move(0, 4, 0.181)
        move(1, 2, 0.009)
        move(1, 0, 0.014)
        move(2, 3, 0.008)
        move(2, 1, 0.004)
    elif n == 225:
        move(0, 1, 0.014)
        move(3, 2, 0.014)
    elif n == 219:
        move(1, 0, 0.014)
        move(2, 3, 0.014)

    body(r, -0.113, 12.997 if end else 10.488, 197, key)
    a = 0 if end else 2
    g, w = elevation(r[a], r[a + 1], key)
    shop(g, w, n, name, paint, ink)
    terrace(g, w, n)
    if not end:
        g.b(w / 2, 4.7, 10.43, w - 0.146, 7.4, 1.019, SLATE)
        g.b(w - 0.54, 7.92, 10.436, 0.719, 1.198, 2.054, 200)
        g.b(w - 0.54, 7.92, 12.491, 0.829, 1.282, 0.109, 212)
        for j in (-1, 1):
            casting(g).lathe(
                w - 0.54,
                7.92 + j * 0.304,
                [(12.59, 0.149), (13.067, 0.111), (13.091, 0.139), (13.156, 0.14)],
                199,
                10,
            )
        f, v = elevation(r[0], r[1], key + 20)
        for j in (1, 3):
            for z in (1.23, 4.742, 7.78):
                pane(f, v * j / 4, z, 1.19, 1.313, CREAM)
        return
    for j in (1, 3):
        pane(g, w * j / 4, 10.887, 1.077, 1.432, CREAM)
    g.b(w / 2, -0.06, 12.843, w, 0.236, 0.194, 212)
    f, v = elevation(r[4], r[0], key + 18)
    f.b(v / 2, -0.081, 0.154, v - 0.011, 0.192, 3.476, 226)
    f.b(v / 2, -0.191, 0.077, v, 0.213, 0.325, 212)
    f.wall(v / 2, -0.187, 0.599, 1.623, 1.843, 217)
    f.b(v / 2, -0.143, 2.642, v, 0.286, 0.932, BLACK)
    f.sign("TE", v / 2, -0.298, 2.936, 0.558, 0.39, WHITE, 0.193)
    t, w = elevation(r[3], r[4], key + 25)
    t.wall(w / 2, -0.006, 0, w, 12.997, CREAM)
    t.b(w / 2, -0.087, 0.047, w, 0.194, 0.331, IRON)
    t.b(w / 2, -0.059, 12.862, w, 0.196, 0.169, 212)
    for j, x in enumerate((2.067, 4.418, 8.772, 11.783, 15.568, 18.288)):
        q = t.at(x, 0, index=j + 1)
        for k in range(3):
            if (j, k) in ((2, 0), (3, 2), (1, 1), (0, 2)):
                continue
            pane(
                q,
                0,
                4.239 + 3.195 * k,
                1.101 if j >= 2 else 0.87,
                1.588,
                WHITE,
                0,
                True,
            )
    # The Messina street plate sits above the side entrance.
    t.b(16.841, -0.072, 3.574, 2.723, 0.152, 0.394, WHITE)
    t.sign("MESSINA AVENUE", 16.841, -0.159, 3.688, 2.461, 0.153, BLACK, 0.129)
    t.wall(16.844, -0.019, 0.131, 1.362, 2.708, 202)
    for j in range(5):
        t.wall(16.845, -0.038, 0.314 + 0.497 * j, 1.167, 0.407, IRON)
    for s in (-1, 1):
        t.b(16.843 + s * 0.683, -0.126, 0.147, 0.161, 0.267, 2.693, WHITE)
    t.b(16.844, -0.163, 2.843, 1.839, 0.427, 0.209, WHITE)
    for x in (1.248, 13.134, 19.843):
        t.b(x, -0.082, 0.149, 0.094, 0.12, 12.817, IRON)
    f, v = elevation(r[2], r[3], key + 45)
    for j in (1, 3):
        for z in (1.22, 4.221, 7.47, 10.741):
            pane(f, v * j / 4, z, 1.092, 1.344, CREAM)
    street_tree(t, 5.29, -1.709, 4.821, Random(232))


def run():
    rings = {rec[0]: rec[1][0] for rec in data()["buildings"] if rec[0] in EXCLUDE}
    cinema(rings[GRANGE])
    parade(rings[END], 232, "TRANSFEREAST", BLACK, WHITE, 57200)
    for j, (n, uid, sign, base, ink) in enumerate(PARADE):
        parade(rings[uid], n, sign, base, ink, 57260 + j * 25)
