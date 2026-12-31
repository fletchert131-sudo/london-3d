"""Sir Colin Campbell, 264–266 Kilburn High Road. Post-May 2023 frontage.
Window layout and parapet after Ewan Munro, 2009. Rooms use the CAMRA
survey and bar photograph. The rear extension and roof pitches are estimates.
"""

from math import cos, pi, sin, tau

from district import data
from lettering import letters
from stockedge import casting, disc, elevation, pane

EXCLUDE = {579402933}
F, WIDTH = elevation((-7995.05, 3725.5), (-7990.0, 3717.82), 65388)
CAMERAS = [
    F.view("Sir Colin Campbell", (11.9, -14.765, 2.44), (4.632, 0, 5.162), 48),
    F.view("Kilburn public bar", (8.196, -6.112, 1.97), (4.60, 0.432, 2.137), 46),
    F.view("Saloon door", (8.781, -3.135, 1.78), (7.324, 0.412, 1.79), 59),
    F.view("Kilburn pub sign", (-3.43, -5.692, 4.827), (4.54, -1.01, 5.23), 42),
    F.view("Pub roof and yards", (18.174, -9.886, 21.93), (4.676, 5, 7.724), 51),
]
GLASS, SHADE, CREAM, IRON, BLACK, SILVER, OAK, PLASTER = (
    201,
    202,
    203,
    204,
    205,
    206,
    208,
    203,
)
LAMP, BLUE, GOLD, LEAD, WHITE, CLARET, GREEN = 214, 215, 217, 221, 222, 189, 224
LIGHT, RED, SLATE, TILE, STOCK, BRASS, MARINE, WOOD = (
    137,
    196,
    19,
    199,
    197,
    186,
    185,
    180,
)
L, R = 0.077, 9.151
W = R - L
X = (L + R) * 0.5


def sash(f, z, h):
    # Set glazing behind a deep roughcast reveal. The lower sash overlaps
    # the meeting rail. A narrower glazing bar divides each six-light sash.
    w = 0.882
    f.wall(0, 0.132, z - 0.013, w + 0.031, h + 0.026, SHADE)
    f.wall(0, 0.117, z + 0.032, w - 0.044, h - 0.066, GLASS)
    if f.k % 4 in (0, 1):
        # A few half-drawn shades, tucked behind the sash divisions.
        h0 = 0.19 if f.k % 4 == 1 else 0.086
        f.wall(0, 0.096, z + h * (1 - h0) - 0.022, w - 0.088, h * h0, 182)
    for s in (-1, 1):
        f.b(s * (w / 2 - 0.021), 0.081, z, 0.042, 0.094, h, WHITE)
    for i in (0, 1):
        bottom = z + i * h * 0.5
        for p in (-1, 1):
            f.wall(
                p * 0.131,
                0.069 + i * 0.013,
                bottom + 0.025,
                0.018,
                h * 0.5 - 0.05,
                WHITE,
            )
        for j in (1, 2):
            f.wall(
                0,
                0.064 + i * 0.013,
                bottom + j * h / 6 - 0.012,
                w - 0.072,
                0.023,
                CREAM,
            )
    for i in (0, 1, 2):
        f.b(0, 0.061, z + h * i * 0.5 - 0.026, w - 0.067, 0.061, 0.054, WHITE)
    f.b(0, 0.045, z - 0.082, w + 0.095, 0.25, 0.082, CREAM)


def upper(f):
    f.b(X, 5.602, 3.942, W, 10.846, 5.984, PLASTER)
    # Render wraps the returns for the first 45 cm, then exposed stock.
    for side in (-1, 1):
        f.b(X + side * (W * 0.5 - 0.006), 5.732, 4.033, 0.023, 10.501, 5.896, STOCK)
    # Vertical drop by the last sash down to the canopy, with iron clips.
    f.b(8.963, -0.065, 4.114, 0.062, 0.076, 5.46, IRON)
    for z in (4.607, 6.488, 7.876, 9.387):
        f.b(8.963, -0.031, z, 0.12, 0.169, 0.038, IRON)
    centres = [1.04, 3.592, 5.952, 8.201]
    for i, (z, h) in enumerate(((4.17, 2.08), (7.22, 1.76))):
        a = L
        for j, x in enumerate(centres):
            b = x - 0.441
            f.b((a + b) / 2, 0.1, z, b - a, 0.168, h, PLASTER)
            sash(f.at(x, 0, index=1 + j + 4 * i), z, h)
            a = x + 0.441
        f.b((a + R) / 2, 0.1, z, R - a, 0.168, h, PLASTER)
    for u, v in [(3.954, 4.17), (6.25, 7.22), (8.98, 9.936)]:
        f.b(X, 0.101, u, W, 0.172, v - u, PLASTER)
    for z, d, h, m in [
        (4.022, 0.245, 0.109, WHITE),
        (7.033, 0.204, 0.163, CREAM),
        (9.572, 0.214, 0.083, CREAM),
        (9.648, 0.288, 0.092, WHITE),
        (9.731, 0.365, 0.105, CREAM),
        (9.827, 0.278, 0.293, PLASTER),
    ]:
        f.b(X, 0.063, z, W, d, h, m)
    f.b(X, 0.065, 10.111, W, 0.317, 0.043, LEAD)
    # Continuous rear wall and a shallow roof hidden behind the parapet.
    for x in (0.184, 9.046):
        f.b(x, 5.55, 9.873, 0.21, 10.85, 0.359, STOCK)
        f.b(x, 5.544, 10.215, 0.216, 10.866, 0.067, LEAD)
    f.b(X, 10.91, 9.891, W, 0.213, 0.284, STOCK)
    for a, b, z, t in [
        (0.141, 3.26, 9.98, 10.648),
        (3.26, 6.12, 10.648, 9.988),
        (6.12, 8.63, 9.988, 10.486),
        (8.63, 10.9, 10.486, 9.98),
    ]:
        f.plate((0.159, a, z), (9.07, a, z), (9.07, b, t), (0.159, b, t), SLATE)
        for x in (0.158, 9.07):
            f.plate((x, a, 9.892), (x, b, 9.892), (x, b, t), (x, a, z), STOCK)
    for y, h in ((3.26, 10.65), (8.63, 10.49)):
        f.bar((0.15, y, h), (9.073, y, h), 0.093, LEAD)
    for i, x in enumerate((1.018, 5.804)):
        f.b(x, 2.81, 9.884, 0.961, 0.739, 1.231, 200)
        f.b(x, 2.81, 11.045, 1.009, 0.798, 0.145, STOCK)
        f.b(x, 2.81, 11.187, 0.991, 0.721, 0.067, LEAD)
        for j, t in enumerate((0.385, 0.701)):
            z = 11.236 + t
            casting(f).lathe(
                x + (j - 0.5) * 0.449,
                2.81,
                [
                    (11.212, 0.155),
                    (z - 0.125, 0.113),
                    (z - 0.11, 0.135),
                    (z - 0.06, 0.137),
                    (z - 0.051, 0.119),
                    (z, 0.119),
                ],
                TILE if i == j else CREAM,
                10,
            )
            if j == 1:
                casting(f).lathe(
                    x + 0.2245,
                    2.81,
                    [(z - 0.025, 0.144), (z + 0.018, 0.139), (z + 0.085, 0.041)],
                    LEAD,
                    10,
                )
    # Satellite aerial on short post, offset from the chimneys.
    f.b(4.16, 1.414, 9.942, 0.076, 0.076, 0.88, IRON)
    q = f.at(4.16, 1.412, -0.923)
    disc(q, 0, 0, 10.823, 0.382, IRON, 16)
    q.bar((0, 0, 10.519), (0, -0.341, 10.773), 0.036, BLACK)
    # Double-storey stock-brick return and stepped single-storey back.
    g = f.at(X, 11.057, pi)
    for j, x in enumerate((-3.189, -1.131, 1.128, 3.172)):
        for z in (4.373, 7.276):
            pane(g.at(0, 0, index=1 + j), x, z, 0.981, 1.475, CREAM)
    f.b(X, 12.136, 0.04, W, 2.272, 4.258, STOCK)
    f.b(4.151, 16.825, 0.037, 9.998, 7.074, 3.686, 200)
    f.b(X, 12.148, 4.263, W, 2.278, 0.123, LEAD)
    f.b(4.151, 16.829, 3.677, 9.997, 7.073, 0.131, LEAD)
    f.b(2.783, 16.614, 3.789, 2.283, 1.173, 0.21, IRON)
    for i in range(4):
        f.flat(2.783 + (i - 1.5) * 0.54, 16.614, 4.004, 0.503, 1.097, GLASS)
    g = f.at(4.15, 20.376, pi)
    for x in (-3.371, -1.607, 1.457):
        pane(g, x, 1.214, 1.384, 1.527, IRON)
    g.b(3.502, -0.045, 0.082, 1.246, 0.1, 2.435, GREEN)
    g.wall(3.502, -0.104, 1.365, 0.821, 0.871, 179)


def tiles(f, a, b, z, rows, mat, level):
    w = b - a
    cols = max(1, round(w / 0.194))
    for j in range(rows):
        off = 0.5 if j % 2 and cols > 1 else 0.0
        for i in range(cols + int(off > 0)):
            lo = a + w * max(i - off, 0) / cols
            hi = a + w * min(i + 1 - off, cols) / cols
            f.wall((lo + hi) / 2, level, z + j * 0.106, hi - lo - 0.009, 0.099, mat)


def lantern(f):
    f.b(0, -0.16, 2.046, 0.109, 0.163, 0.291, BRASS)
    f.bar((0, -0.219, 2.142), (0, -0.398, 2.319), 0.038, BRASS)
    f.b(0, -0.394, 2.224, 0.153, 0.142, 0.28, LAMP)
    for i in (-1, 1):
        for j in (-1, 1):
            f.bar(
                (i * 0.056, -0.394 + j * 0.055, 2.198),
                (i * 0.111, -0.394 + j * 0.104, 2.549),
                0.016,
                BRASS,
            )
    casting(f).lathe(
        0,
        -0.394,
        [(2.117, 0.018), (2.163, 0.055), (2.204, 0.101), (2.232, 0.091)],
        BRASS,
        4,
        pi / 4,
    )
    casting(f).lathe(
        0,
        -0.394,
        [(2.488, 0.151), (2.524, 0.162), (2.598, 0.04), (2.662, 0.024)],
        BRASS,
        4,
        pi / 4,
    )


def window(f, a, b, small):
    x = (a + b) / 2
    w = b - a
    f.b(x, 0.083, 0.061, w, 0.238, 1.108, WOOD)
    tiles(f, a, b, 0.173, 9, RED, -0.048)
    f.wall(x, -0.059, 0.382, w - 0.151, 0.518, WOOD)
    f.wall(x, -0.069, 0.422, w - 0.246, 0.441, TILE)
    f.b(x, 0.069, 1.084, w, 0.309, 0.093, CLARET)
    f.b(x, 0.071, 1.153, w - 0.018, 0.279, 0.053, WOOD)
    for s in (-1, 1):
        f.b(x + s * (w / 2 - 0.04), 0.092, 1.192, 0.087, 0.206, 1.709, CLARET)
    f.b(x, 0.087, 2.872, w, 0.211, 0.328, CLARET)
    for i in range(5):
        f.wall(x, -0.027, 2.918 + i * 0.046, w - 0.073, 0.013, WOOD)
    # Clear lower glazing with a leaded upper strip. The actual room
    # is visible behind the lower window rather than an opaque light map.
    f.wall(x, 0.07, 2.645, w - 0.161, 0.212, 179)
    f.b(x, 0.048, 2.618, w - 0.148, 0.094, 0.041, CLARET)
    if small:
        disc(f, x, 0.05, 2.164, 0.224, CREAM, 24)
        disc(f, x, 0.037, 2.164, 0.206, PLASTER, 24)
        f.sign("COLIN", x, 0.021, 2.158, 0.307, 0.058, IRON)
        f.sign("CAMPBELL", x, 0.021, 2.088, 0.321, 0.045, IRON)
    else:
        for u in (-0.184, 0.184):
            casting(f).lathe(
                x + u, 0.167, [(1.192, 0.064), (1.285, 0.055), (1.336, 0.041)], WHITE, 7
            )
            f.bar((x + u, 0.167, 1.331), (x + u * 0.905, 0.162, 1.536), 0.013, GREEN)
            disc(f, x + u * 0.905, 0.162, 1.531, 0.055, GOLD, 8)


def door(f, x, s):
    g = f.at(x, 0.169)
    g.b(0, -0.023, 0.059, 0.94, 0.285, 0.131, LEAD)
    for k in (-1, 1):
        g.b(k * 0.451, -0.033, 0.152, 0.079, 0.141, 2.736, BLUE)
    g.b(0, -0.051, 2.756, 0.912, 0.115, 0.417, BLUE)
    # Left door closed. Right door turned into the saloon beside the baffle.
    h = g.at(s * 0.411, 0, -1.138 if s == 1 else 0).at(-s * 0.411, 0)
    h.b(0, 0, 0.174, 0.817, 0.102, 0.861, BLUE)
    h.wall(0, -0.059, 0.29, 0.612, 0.398, MARINE)
    h.b(0, -0.068, 0.801, 0.345, 0.052, 0.068, BRASS)
    for u in (-0.364, 0.364):
        h.b(u, 0, 1.019, 0.089, 0.109, 1.728, BLUE)
    h.b(0, 0, 2.514, 0.814, 0.11, 0.246, BLUE)
    h.wall(0, -0.016, 1.037, 0.641, 1.474, 179)
    h.b(s * 0.328, -0.113, 1.146, 0.046, 0.146, 0.169, BRASS)
    if s == 1:
        b = g.at(-0.403, 0.14, -pi / 2)
        b.b(-0.579, 0, 0.158, 1.159, 0.078, 1.048, CREAM)
        for k in range(4):
            b.b(-0.045 - k * 0.354, 0, 1.19, 0.053, 0.069, 1.194, WHITE)
        for z in (1.197, 1.773, 2.382):
            b.b(-0.578, 0, z, 1.147, 0.103, 0.043, WHITE)


def sign(f):
    # Slender wrought bracket and two-sided blue board, retaining the
    # circular hanger and warm red and gold details of the photographed sign.
    g = f.at(4.616, -0.772, pi / 2)
    g.b(0, 0, 5.542, 1.708, 0.052, 0.073, IRON)
    g.b(0, 0, 4.222, 0.948, 0.11, 1.269, IRON)
    g.b(0.713, 0, 5.372, 0.145, 0.127, 0.318, IRON)
    g.b(0, 0, 5.518, 0.117, 0.512, 0.043, IRON)
    for u in (-0.396, 0.396):
        g.b(u, 0, 5.471, 0.037, 0.037, 0.09, IRON)
    for s in (-1, 1):
        for i in range(16):
            t = i * tau / 16
            v = (i + 1) * tau / 16
            g.bar(
                (0.363 * cos(t), s * 0.021, 5.976 + 0.361 * sin(t)),
                (0.363 * cos(v), s * 0.021, 5.976 + 0.361 * sin(v)),
                0.048,
                BRASS,
            )
        g.b(0, s * 0.239, 5.478, 0.974, 0.049, 0.047, IRON)
        for u in (-0.38, 0, 0.38):
            g.b(u, s * 0.239, 5.418, 0.102, 0.079, 0.065, LAMP)
        b = g.at(0, -0.065 * s, 0 if s > 0 else pi)
        b.wall(0, 0, 4.246, 0.877, 1.227, MARINE)
        disc(b, 0, -0.012, 4.994, 0.331, BRASS, 24)
        disc(b, 0, -0.019, 4.994, 0.303, CLARET, 24)
        b.sign("SCC", 0, -0.03, 4.907, 0.418, 0.161, WHITE)
        b.sign("SIR COLIN CAMPBELL", 0, -0.021, 4.306, 0.779, 0.061, CREAM)


def pub(f):
    # Shopfront piers are wine-coloured glazed tiles, with alternating
    # half joints and a black foot. The centre pier separates the two bars.
    for a, b in [
        (L, 0.273),
        (1.198, 1.409),
        (2.261, 2.492),
        (4.159, 5.018),
        (5.911, 6.124),
        (7.781, 7.983),
        (8.932, R),
    ]:
        x = (a + b) / 2
        f.b(x, 0.083, 0.053, b - a, 0.339, 3.225, SHADE)
        tiles(f, a, b, 0.258, 28, 180, -0.092)
        f.b(x, 0.067, 0.067, b - a, 0.372, 0.187, BLACK)
        f.b(x, 0.087, 3.18, b - a, 0.364, 0.095, WOOD)
    for a, b, small in [
        (1.409, 2.261, True),
        (2.492, 4.159, False),
        (5.018, 5.911, True),
        (6.124, 7.781, False),
    ]:
        window(f, a, b, small)
    for x in (2.385, 6.022):
        lantern(f.at(x, 0))
    door(f, 0.735, -1)
    door(f, 8.457, 1)
    f.b(X, 0.077, 3.143, W, 0.331, 0.165, MARINE)
    f.b(X, 0.071, 3.277, W, 0.437, 0.712, BLUE)
    f.b(X, -0.102, 3.246, W - 0.116, 0.184, 0.063, MARINE)
    f.b(X, -0.119, 3.936, W - 0.115, 0.272, 0.066, MARINE)

    # Serifed name on a warm return, recessed slightly behind the face.
    class Face:
        key = f.k

        def p(self, v, u, z):
            return f.p(-u, v, z)

    for u, v, z, m in [(X + 0.013, -0.163, 3.403, WOOD), (X, -0.179, 3.419, GOLD)]:
        letters(
            Face(),
            "SIR COLIN CAMPBELL",
            v,
            -u,
            z,
            6.364,
            0.397,
            m,
            weight=0.134,
            serif=True,
        )
    # Retracted paired awnings with rim and centre break.
    for x, title in [(2.44, "LIVE IRISH MUSIC"), (6.781, "CRAFT BEER")]:
        f.b(x, -0.228, 3.962, 4.312, 0.188, 0.11, IRON)
        f.wall(x, -0.331, 3.927, 4.296, 0.131, MARINE)
        f.sign(title, x, -0.343, 3.955, 1.394, 0.071, WHITE)
    for x in (1.318, 4.58, 7.827):
        f.b(x, -0.225, 4.012, 0.217, 0.164, 0.138, BLACK)
        f.flat(x, -0.225, 4.155, 0.179, 0.139, LAMP)
    sign(f)


def picnic(g):
    # A single tucked-in table leaves the crossing approach open.
    for i in range(5):
        g.b(0, (i - 2) * 0.105, 0.863, 1.379, 0.095, 0.048, OAK)
    for s in (-1, 1):
        for i in (0, 1):
            g.b(0, s * (0.438 + 0.112 * i), 0.557, 1.376, 0.099, 0.051, OAK)
        g.b(0.514 * s, 0, 0.493, 0.062, 1.174, 0.068, OAK)
        g.b(0.514 * s, 0, 0.798, 0.078, 0.521, 0.071, OAK)
        for j in (-1, 1):
            g.bar(
                (s * 0.514, 0.483 * j, 0.113), (s * 0.514, 0.122 * j, 0.811), 0.073, OAK
            )
        g.bar((s * 0.513, 0, 0.517), (0, 0, 0.814), 0.049, OAK)


def interior(f):
    # Island counter with hand pumps, a raised foot rail and a run of
    # individually lit bottle shelves behind each serving face.
    f.b(X, 5.523, 0.048, W, 11.006, 0.121, WOOD)
    f.b(X, 5.533, 3.741, W, 11.026, 0.209, CREAM)
    f.b(0.168, 5.564, 0.131, 0.181, 10.952, 3.647, WOOD)
    f.b(9.065, 5.564, 0.139, 0.172, 10.952, 3.653, WOOD)
    f.b(X, 10.958, 0.154, W, 0.163, 3.718, GREEN)
    f.b(X, 1.361, 0.167, 0.138, 2.431, 3.601, WOOD)
    f.b(X, 2.029, 3.162, W - 0.026, 3.57, 0.628, CREAM)
    f.b(X, 4.47, 0.157, 3.224, 2.618, 1.003, WOOD)
    f.b(X, 4.431, 1.153, 3.462, 2.871, 0.121, 180)
    f.b(X, 4.415, 1.26, 3.508, 2.935, 0.052, BRASS)
    f.b(X, 2.973, 0.421, 3.394, 0.051, 0.043, BRASS)
    # Small fireplace in the public bar, visible at a slight angle.
    g = f.at(0.275, 5.444, pi / 2)
    g.b(0, 0, 0.171, 1.458, 0.296, 1.232, BLACK)
    g.wall(0, -0.157, 0.23, 0.864, 0.845, SHADE)
    g.b(0, -0.061, 1.4, 1.614, 0.411, 0.101, IRON)
    for i in range(6):
        g.wall((i - 2.5) * 0.129, -0.173, 0.239, 0.036, 0.217, IRON)
    for s in (-1, 1):
        x = X + s * 0.917
        f.b(x, 2.968, 0.193, 0.098, 0.091, 0.237, BRASS)
        for j in (-1, 0, 1):
            p = x + j * 0.394
            f.wall(p, 3.15, 0.295, 0.299, 0.677, OAK)
            casting(f).lathe(
                p,
                3.181,
                [(1.297, 0.081), (1.389, 0.04), (1.568, 0.024), (1.679, 0.052)],
                BRASS,
                7,
            )
            disc(f, p, 3.139, 1.653, 0.117, (LAMP, CREAM, CLARET)[j + 1], 10)
        g = f.at(X + s * 1.349, 5.427)
        g.b(0, 0, 1.153, 2.506, 0.176, 2.373, WOOD)
        g.wall(0, -0.101, 1.324, 2.225, 1.929, GREEN)
        for i in range(4):
            z = 1.368 + 0.458 * i
            g.b(0, -0.18, z, 2.316, 0.237, 0.057, OAK)
            for j in range(9):
                x = (j - 4) * 0.24
                z1 = z + 0.218 + 0.028 * ((i * 5 + j) % 4)
                b = (188, 183, BRASS, CLARET)[(j + 3 * i) % 4]
                g.b(x, -0.169, z + 0.051, 0.114, 0.11, z1 - z - 0.052, b)
                g.b(x, -0.167, z1 - 0.006, 0.047, 0.054, 0.084, b)
                g.wall(
                    x, -0.233, z + 0.119, 0.092, 0.072, (WHITE, GOLD, PLASTER)[j % 3]
                )
        g.wall(0, -0.216, 3.274, 2.304, 0.066, LIGHT)
        f.b(X + s * 3.968, 4.478, 0.347, 0.641, 4.202, 0.319, CLARET)
        for y in (2.234, 4.105, 7.49):
            h = f.at(X + s * 3.023, y)
            h.b(0, 0, 0.149, 0.096, 0.096, 0.701, IRON)
            h.b(0, 0, 0.83, 0.704, 0.726, 0.081, OAK)
            h.b(0, 0, 2.638, 0.026, 0.026, 0.992, IRON)
            casting(h).lathe(
                0,
                0,
                [(2.445, 0.26), (2.509, 0.23), (2.642, 0.081), (2.711, 0.062)],
                LAMP,
                10,
            )
        for i in range(4):
            x = X + s * (0.561 + i * 0.829)
            f.wall(x, 10.862, 1.091, 0.661, 1.645, 179)
            f.wall(x, 10.858, 2.696, 0.684, 0.025, LAMP)
    picnic(f.at(2.253, -0.739))


def run():
    ring = next(rec[1][0] for rec in data()["buildings"] if rec[0] == 579402933)
    assert abs(WIDTH - 9.19157) < 0.001
    assert ring[:2] == [[-7995.05, 3725.5], [-7990.0, 3717.82]]
    upper(F)
    interior(F)
    pub(F)
