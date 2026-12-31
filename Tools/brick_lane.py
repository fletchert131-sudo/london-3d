"""Brick Lane 155–161. Independent shop joinery against the existing mapped walls."""

from math import atan2, cos, pi, sin, tau
from random import Random

from bank_forms import Frame
from lettering import letters
from mesh import shell
from wren import ASH, GILT, IRON, OAK, SHADE, TRIM, block, panel

WHITE, BLACK, RED, BLUE, LIGHT, STEEL, HONEY = 132, 205, 219, 215, 137, 227, 217
CARBON, MILK, MINT = 228, 214, 216


# Each shop has its own building line. Looking west, left is south.
def frontage(x, y, u, v, key):
    return Frame((x + u) / 2, (y + v) / 2, atan2(u - x, y - v), key=key)


SHOP = frontage(891.14, 1601.79, 890.62, 1606.44, 55400)
YARD = frontage(890.62, 1606.44, 890.08, 1610.58, 55401)
CROSS = frontage(890.08, 1610.58, 889.44, 1616.73, 55402)
BAKE = frontage(889.44, 1616.73, 888.72, 1624.33, 55403)
GRILL = frontage(888.72, 1624.33, 887.82, 1632.60, 55404)


def label(f, text, x, y, z, w, h, m, serif=False):
    letters(f, text, x, y, z, w, h, m, weight=0.134, serif=serif)


def window(g, y, z, w, h):
    block(g, -0.049, y, z, w + 0.172, 0.11, h + 0.151, SHADE)
    panel(g, -0.172, y, z + 0.064, w, h, 201)
    for s in (-1, 1):
        block(g, -0.136, y + w * s / 2, z + 0.02, 0.084, 0.118, h + 0.087, WHITE)
    for k in (0, 0.512, 1):
        block(g, -0.149, y, z + 0.062 + k * h, w + 0.103, 0.133, 0.086, WHITE)
    for j in (-1, 1):
        block(g, -0.163, y + j * w / 6, z + 0.56 * h, 0.032, 0.075, h * 0.438, 203)
    block(g, -0.192, y, z + 0.799 * h, w, 0.064, 0.041, 203)
    block(g, -0.046, y, z - 0.133, w + 0.367, 0.368, 0.161, TRIM)
    for i in range(-4, 5):
        t = (w + 0.274) / 9
        a = y + (i - 0.473) * t
        b = y + (i + 0.473) * t
        g.face(
            (-0.189, a, z + h + 0.163),
            (-0.189, b, z + h + 0.163),
            (-0.189, y + (b - y) * 1.149, z + h + 0.444),
            (-0.189, y + (a - y) * 1.149, z + h + 0.444),
            199 if i % 3 else 196,
        )
    block(g, -0.126, y, z + h + 0.102, 0.201, 0.131, 0.417, 199)


def building(g, w, h, m, ys, z):
    block(g, 0.016, 0, 0.106, w, 0.117, h - 0.108, m)
    block(g, -0.019, 0, h - 0.163, w + 0.012, 0.237, 0.199, ASH)
    for y in ys:
        window(g, y, z, 1.073, 1.419 if h < 7 else 1.73)
        if h > 8.6:
            window(g, y, 7.671, 0.971, 1.266)
    for side in (-1, 1):
        y = side * (w / 2 - 0.103)
        g.lathe(-0.228, y, [(0.222, 0.071), (0.502, 0.071), (0.569, 0.053), (h - 0.211, 0.053)], IRON, 8)
        for k in range(4):
            a = 0.312 + k * 1.902
            g.lathe(-0.228, y, [(a, 0.073), (a + 0.059, 0.077)], CARBON, 8)
            block(g, 0.018, y, a, 0.149, 0.258, 0.049, IRON)
    for u in range(3):
        z0 = 4.31 + 0.097 * u
        g.rail((-0.182, -w / 2, z0 + 0.091), (-0.183, w * 0.091, z0 - 0.037), 0.021, IRON)
        g.rail((-0.183, w * 0.091, z0 - 0.037), (-0.176, w / 2, z0 + 0.068), 0.021, IRON)


def threshold(f, w, z, paint):
    # Six hundred millimetres of constructed reveal, with the street-front
    # floor lifted onto the pavement and a continuous weathering at the head.
    f.block(-0.341, 0, 0.108, 0.724, w, 0.151, 105)
    f.block(-0.692, 0, 0.226, 0.126, w, 0.041, 106)
    block(f, -0.084, 0, 0.226, w, 0.147, z - 0.226, paint)
    for s in (-1, 1):
        block(f, -0.081, s * (w * 0.5 - 0.157), 0.229, 0.312, 0.623, z - 0.193, paint)
        block(f, -0.449, s * (w * 0.5 - 0.151), 0.237, 0.332, 0.281, 0.228, CARBON)
        block(f, -0.421, s * (w * 0.5 - 0.152), z - 0.129, 0.372, 0.323, 0.161, paint)
    block(f, -0.059, 0, z - 0.061, w + 0.018, 0.753, 0.114, paint)
    f.block(-0.572, 0, z - 0.098, 0.056, w - 0.593, 0.063, LIGHT)


def lightbox(f, y, z, w, h, mat):
    block(f, 0.005, y, z, w, 0.731, h, IRON)
    block(f, -0.674, y, z + 0.037, w - 0.084, 0.131, h - 0.073, mat)
    for j in (-1, 1):
        block(f, -0.739, y + j * (w * 0.5 - 0.031), z, 0.058, 0.088, h, STEEL)
        block(f, -0.788, y, z + h * 0.5 + j * (h * 0.5 - 0.081), w - 0.149, 0.042, 0.034, 203)
        block(f, -0.743, y, z + h * 0.5 + j * (h * 0.5 - 0.008), w + 0.032, 0.138, 0.044, IRON)
    for k in range(5):
        block(f, -0.811, y + (k - 2) * w * 0.211, z + 0.048, 0.021, 0.024, 0.024, STEEL)


def projecting(f, y, z, w, h, mat, rows):
    for i in (0, 1):
        block(f, -0.101, y, z + 0.11 + i * (h - 0.209), 0.077, w + 0.516, 0.073, IRON)
        block(f, -0.109, y, z + 0.061 + i * (h - 0.213), 0.159, 0.101, 0.181, STEEL)
    t = f.child(-0.581 - w * 0.5, y)
    t.block(0, 0, z, w, 0.159, h, IRON)
    for s in (-1, 1):
        g = t.child(0, 0.077 * s, -s * pi / 2)
        block(g, 0.006, 0, z + 0.027, w - 0.043, 0.029, h - 0.054, mat)
        for text, z0, h0, m in rows:
            label(g, text, -0.038, 0, z + z0, w - 0.128, h0, m)


def door(g, y, w, m):
    # Transom and brass kick plates, warm panels visible inside the vestibule.
    panel(g, -0.25, y, 0.237, w, 2.305, 204)
    panel(g, -0.277, y, 0.733, w - 0.186, 1.714, 20)
    for s in (-1, 1):
        block(g, -0.236, y + s * w * 0.467, 0.245, 0.079, 0.426, 2.352, m)
        block(g, -0.642, y + s * w * 0.478, 0.251, 0.067, 0.041, 2.342, STEEL)
    block(g, -0.329, y, 0.245, w - 0.164, 0.086, 0.448, m)
    block(g, -0.409, y, 0.25, w - 0.151, 0.041, 0.141, STEEL)
    block(g, -0.316, y, 2.374, w - 0.147, 0.138, 0.099, m)
    block(g, -0.415, y + w * 0.322, 1.076, 0.032, 0.084, 0.579, STEEL)
    block(g, -0.299, y, 1.427, 0.389, 0.046, 0.248, IRON)
    label(g, "OPEN", -0.369, y, 1.501, 0.296, 0.094, LIGHT)
    for s in (-1, 1):
        g.rail((-0.351, y + 0.145 * s, 1.672), (-0.354, y, 1.773), 0.008, IRON)
    block(g, -0.061, y, 2.51, w, 0.604, 0.111, m)
    panel(g, -0.433, y, 2.642, w, 0.434, 192)
    block(g, -0.263, y, 0.236, w, 0.458, 0.039, STEEL)


def bread(f, x, y, z, r, m, icing=None):
    # A toroidal crumb with a smaller top coat for the glazed doughnuts.
    def circle(a, b):
        return f.p(
            x + r * (1 + 0.547 * cos(a)) * cos(b),
            y + r * (1 + 0.547 * cos(a)) * sin(b),
            z + r * 0.567 * sin(a),
        )

    loops = [[circle(i * tau / 6, j * tau / 10) for j in range(10)] for i in range(6)]
    for i in range(6):
        shell(loops[i - 1], loops[i], icing if icing and i in (1, 2) else m, f.key)


def counter(f, y, w, style):
    rng = Random(f.key)
    paint = (OAK, 203, IRON, 228)[style]
    block(f, -0.222, y, 0.218, w, 0.443, 0.705, paint)
    block(f, -0.239, y, 0.249, w, 0.449, 0.084, STEEL)
    block(f, -0.175, y, 0.913, w + 0.015, 0.536, 0.081, STEEL)
    panel(f, -0.241, y, 0.967, w, 1.681, 203 if style == 2 else MILK if style < 2 else 204)
    if style == 1:
        for i in range(21):
            panel(f, -0.685, y + (i - 10) * w / 22, 0.436, w * 0.029, 0.064, CARBON)
    for s in (-1, 1):
        block(f, -0.221, y + s * (w / 2 - 0.023), 0.937, 0.069, 0.422, 1.776, STEEL)
        block(f, -0.639, y + s * (w / 2 - 0.113), 1.006, 0.053, 0.036, 1.521, LIGHT)
    for i in range(4):
        z = 0.963 + i * 0.388
        block(f, -0.258, y, z, w, 0.368, 0.041, 228)
        block(f, -0.602, y, z, w, 0.054, 0.058, STEEL)
        block(f, -0.571, y, z - 0.019, w - 0.169, 0.027, 0.024, LIGHT)
        n = int(w / 0.207)
        for j in range(n):
            u = y + w * ((j + 0.5) / n - 0.5)
            if j % 4 == 3 and i > 0:
                continue
            if style == 3:
                f.lathe(
                    -0.452,
                    u,
                    [(z + 0.041, 0.062), (z + 0.237, 0.061), (z + 0.268, 0.032), (z + 0.324, 0.029)],
                    (183, 184, 224, 215)[j % 4],
                    7,
                )
                f.lathe(-0.451, u, [(z + 0.079, 0.064), (z + 0.169, 0.064)], (WHITE, 186, 187)[j % 3], 8)
            else:
                layers = 1 if style == 2 else rng.choice((1, 2, 2, 3))
                for k in range(layers):
                    icing = (184, 137, 180, 223, 203, 188)[(i + j) % 6] if style == 2 else None
                    r = rng.uniform(0.053, 0.061)
                    bread(
                        f,
                        -0.471 + rng.uniform(-0.039, 0.039),
                        u + rng.uniform(-0.012, 0.012),
                        z + 0.079 + 0.072 * k,
                        r,
                        (186, 187, GILT)[(i + j + k) % 3],
                        icing,
                    )
        for j in range(4):
            u = y + (j - 1.5) * w / 4
            panel(f, -0.669, u, z + 0.018, 0.151, 0.076, 222)
            for k in range(2):
                panel(f, -0.676, u, z + 0.042 + k * 0.024, 0.111 - k * 0.031, 0.009, IRON)
    block(f, -0.219, y, 2.591, w, 0.463, 0.079, paint)
    for j in range(1, 4):
        block(f, -0.589, y + w * (j / 4 - 0.5), 0.937, 0.034, 0.084, 1.704, STEEL)


def bake():
    f = BAKE
    building(f, 7.641, 9.852, 196, (-2.358, -0.106, 2.147), 5.391)
    threshold(f, 7.491, 3.329, 203)
    counter(f.child(0, 0, key=55405), -1.617, 3.372, 1)
    counter(f.child(0, 0, key=55406), 2.499, 1.713, 1)
    door(f, 0.867, 1.469, IRON)
    for y in (-3.382, -1.763, 0.071, 1.674, 3.333):
        block(f, -0.437, y, 0.255, 0.081, 0.263, 3.016, IRON)
    for y, w in ((-2.561, 1.499), (-0.849, 1.721), (0.882, 1.462), (2.491, 1.483)):
        panel(f, -0.307, y, 2.673, w, 0.509, 192)
        block(f, -0.547, y, 2.589, w + 0.083, 0.157, 0.106, IRON)
        block(f, -0.607, y, 3.209, w - 0.148, 0.068, 0.051, LIGHT)
    # Round extractor high in the fanlight and vertical fluorescent battens.
    f.disk(-0.629, -0.483, 2.936, 0.281, STEEL)
    f.disk(-0.685, -0.483, 2.936, 0.232, IRON)
    for j in range(-3, 4):
        q = 0.051 * j
        block(f, -0.689, -0.483, 2.941 + q, 0.438 - abs(q) * 0.781, 0.039, 0.023, 229)
    label(f, "HOT SALT BEEF", -0.718, -1.812, 1.648, 1.799, 0.154, LIGHT)
    lightbox(f, 0, 3.32, 7.237, 1.949, MILK)
    for s in (-1, 1):
        panel(f, -0.813, s * 3.488, 3.419, 0.021, 1.752, BLUE)
        panel(f, -0.814, 0, 4.291 + s * 0.873, 6.973, 0.02, BLUE)
    label(f, "BEIGEL BAKE", -0.833, 0, 4.566, 6.619, 0.553, RED, True)
    label(f, "BRICK LANE BAKERY", -0.837, 0, 4.023, 6.441, 0.392, BLUE, True)
    label(f, "OPEN 24 HOURS 7 DAYS", -0.836, 0, 3.554, 4.016, 0.258, RED)
    label(f, "NO. 159", -0.835, 2.788, 3.518, 0.811, 0.133, BLUE)
    projecting(
        f,
        -3.393,
        5.273,
        1.027,
        1.194,
        MILK,
        [("HOT", 0.831, 0.212, RED), ("BEIGELS", 0.509, 0.179, BLUE), ("ALL NIGHT", 0.19, 0.146, RED)],
    )


def yellow():
    f = SHOP
    building(f, 4.682, 6.794, 197, (-1.125, 1.064), 4.639)
    threshold(f, 4.611, 3.062, 180)
    counter(f.child(0, 0, key=55407), 0.599, 2.797, 0)
    door(f, -1.422, 1.147, OAK)
    block(f, -0.337, 0.588, 2.476, 2.846, 0.306, 0.429, IRON)
    label(f, "HOT", -0.691, 1.302, 2.57, 0.721, 0.236, HONEY)
    label(f, "SALT BEEF", -0.694, 0.204, 2.577, 1.357, 0.214, RED)
    lightbox(f, 0, 3.058, 4.624, 1.298, HONEY)
    label(f, "BRITAINS FIRST AND BEST", -0.832, 0, 4.011, 3.231, 0.146, IRON, True)
    label(f, "BEIGEL SHOP", -0.856, 0.014, 3.483, 4.093, 0.363, 184, True)
    label(f, "BEIGEL SHOP", -0.901, 0, 3.528, 4.093, 0.365, 226, True)
    label(f, "EST. 1855", -0.844, 0, 3.208, 1.037, 0.136, IRON, True)
    label(f, "155", -0.846, -1.923, 3.209, 0.287, 0.111, IRON)
    projecting(
        f,
        -1.921,
        4.113,
        0.904,
        1.183,
        226,
        [
            ("HOT", 0.829, 0.203, LIGHT),
            ("BEIGELS", 0.557, 0.159, LIGHT),
            ("BAKED", 0.338, 0.138, LIGHT),
            ("ON SITE", 0.127, 0.126, LIGHT),
        ],
    )


def shutter(f):
    # A corrugated shutter, with an original painted design spanning the flutes.
    for j in range(33):
        z = 0.234 + j * 0.079
        block(f, -0.153, 0, z, 3.472, 0.245, 0.063, 229)
        block(f, -0.208, 0, z + 0.061, 3.467, 0.159, 0.019, STEEL)
    rng = Random(19)
    for k in range(31):
        y = rng.uniform(-1.49, 1.49)
        z = rng.uniform(0.528, 2.58)
        r = rng.uniform(0.026, 0.163)
        m = rng.choice((188, 216, 223, 226, 203, 217))
        f.disk(-0.419 - k * 0.001, y, z, r, m, 12)
        block(f, -0.409 - k * 0.001, y, z - r - 0.113, 0.013, 0.026, 0.126, m)
    for i in range(5):
        for j in range(24):
            a = (j / 24) * pi * 1.463 + i * 0.761
            b = a + pi * 1.463 / 24

            def point(t, i=i):
                r = 1.371 - 0.436 * (t - i * 0.761)
                return -0.466 - 0.023 * i, 0.951 * r * cos(t), 1.532 + 0.752 * r * sin(t)

            f.rail(point(a), point(b), 0.143 - i * 0.017, (226, 215, 216, WHITE, 217)[i])
    for s in (-1, 1):
        block(f, -0.123, s * 1.789, 0.257, 0.127, 0.485, 2.503, IRON)
    f.block(-0.451, 0, 0.241, 0.139, 3.477, 0.079, IRON)


def crosstown():
    f = YARD
    building(f, 4.159, 9.848, 197, (-0.597, 1.033), 4.511)
    threshold(f, 4.098, 2.858, IRON)
    shutter(f)
    lightbox(f, 0, 2.852, 4.066, 0.786, CARBON)
    label(f, "NO. 157", -0.853, 0, 3.079, 1.597, 0.261, RED)
    for g, w in ((f, 4.091), (CROSS, 6.097)):
        block(g, 0.038, 0, 3.619, w, 0.764, 0.121, CARBON)
        block(g, 0.037, 0, 3.731, w, 0.438, 0.264, ASH)
        block(g, 0.028, 0, 3.985, w, 0.557, 0.087, TRIM)
    f = CROSS
    building(f, 6.166, 6.788, 197, (-0.971, -2.256), 4.417)
    threshold(f, 6.084, 2.858, IRON)
    counter(f.child(0, 0, key=55408), -0.203, 2.583, 2)
    door(f, 1.797, 1.247, CARBON)
    # Dark access door with bright street art at the north jamb.
    block(f, -0.122, -2.073, 0.242, 1.067, 0.284, 2.427, 228)
    panel(f, -0.412, -2.071, 0.386, 0.923, 2.192, MINT)
    for z, m, r in ((1.838, 223, 0.353), (1.838, 203, 0.256), (1.819, 185, 0.132)):
        f.disk(-0.478 - r * -0.1, -2.062, z, r, m)
    block(f, -0.424, -2.137, 0.612, 0.416, 0.046, 0.917, 223)
    for j in range(9):
        block(f, -0.381, 2.571, 0.505 + j * 0.21, 0.141, 0.208, 0.099, (216, 223, 203)[j % 3])
    lightbox(f, 0, 2.852, 6.091, 0.786, IRON)
    label(f, "CROSSTOWN", -0.841, 1.482, 3.094, 2.091, 0.263, LIGHT)
    label(f, "157 BRICK LANE", -0.838, -1.873, 3.291, 1.28, 0.096, WHITE)
    label(f, "DOUGHNUTS AND COFFEE", -0.838, -1.571, 3.083, 1.91, 0.103, WHITE)
    projecting(f, 2.63, 3.951, 1.31, 0.329, IRON, [("CROSSTOWN", 0.089, 0.133, LIGHT)])
    # Surviving relief above the two units of the former public house.
    g = f.child(-0.13, 1.891)
    block(g, 0.052, 0, 4.069, 2.029, 0.236, 2.198, 198)
    g.disk(-0.113, 0, 5.922, 0.911, ASH)
    for s in (-1, 1):
        block(g, -0.094, 0.977 * s, 4.091, 0.089, 0.209, 2.281, SHADE)
    for j in range(22):
        a = j * pi / 22
        b = (j + 1) * pi / 22
        g.rail(
            (-0.187, 0.932 * cos(a), 5.943 + 0.696 * sin(a)),
            (-0.187, 0.932 * cos(b), 5.943 + 0.696 * sin(b)),
            0.083,
            TRIM,
        )
    for k, (word, w) in enumerate(
        (
            ("THE", 0.657),
            ("JOLLY", 1.127),
            ("BUTCHERS", 1.666),
            ("TRUMAN", 1.638),
            ("HANBURY", 1.591),
            ("BUXTON", 1.454),
            ("AND CO LTD", 1.521),
        )
    ):
        z = 6.241 - k * 0.322
        label(g, word, -0.201, 0.016, z - 0.027, w, 0.217, SHADE, True)
        label(g, word, -0.239, 0, z, w, 0.217, GILT, True)


def kebab():
    f = GRILL
    building(f, 8.316, 6.798, 197, (-2.513, -0.813, 0.813, 2.513), 4.468)
    threshold(f, 8.151, 2.984, IRON)
    lightbox(f, 0, 2.979, 8.084, 0.991, 184)
    label(f, "BRICK LANE KEBAB", -0.841, 0.041, 3.258, 6.196, 0.42, LIGHT)
    for s in (-1, 1):
        f.disk(-0.846, 3.659 * s, 3.431, 0.256, 217)
        label(f, "161", -0.874, 3.661 * s, 3.358, 0.32, 0.147, IRON)
    for i in range(17):
        y = (i - 8) * 0.472
        m = 184 if i % 2 else 223
        f.face(
            (-0.334, y - 0.233, 2.99),
            (-1.364, y - 0.233, 2.634),
            (-1.364, y + 0.233, 2.634),
            (-0.334, y + 0.233, 2.99),
            m,
        )
        block(f, -1.314, y, 2.502, 0.471, 0.053, 0.137, m)
    for s in (-1, 1):
        f.rail((-0.349, 3.827 * s, 2.027), (-1.362, 3.827 * s, 2.629), 0.046, STEEL)
    door(f, 0.172, 1.384, CARBON)
    counter(f.child(0, 0, key=55409), -2.349, 2.664, 3)
    block(f, -0.124, 2.179, 0.236, 2.681, 0.391, 0.751, STEEL)
    block(f, -0.151, 2.177, 1.002, 2.681, 0.116, 1.529, 229)
    for j in range(3):
        y = 1.392 + j * 0.757
        for q in (-1, 1):
            block(f, -0.283, y + 0.263 * q, 1.19, 0.113, 0.039, 1.119, 219)
        f.lathe(-0.49, y, [(0.981, 0.032), (2.531, 0.033)], STEEL, 7)
        f.lathe(-0.497, y, [(1.178, 0.131), (1.59, 0.193), (2.071, 0.213), (2.194, 0.159)], 208, 10)
        for k in range(7):
            r = 0.15 + k * 0.011
            f.lathe(-0.497, y, [(1.291 + k * 0.119, r), (1.333 + k * 0.119, r)], 186, 9)


def pavement():
    # The western edge of the mapped 4.9 m carriageway. Keep the road
    # markings at their existing datum, with a raised granite kerb.
    for j, (a, b) in enumerate(
        (((896.817, 1599.945), (895.52, 1610.68)), ((895.52, 1610.68), (892.541, 1634.09)))
    ):
        x, y = a
        u, v = b
        w = ((x - u) ** 2 + (y - v) ** 2) ** 0.5
        f = Frame((x + u) / 2, (y + v) / 2, atan2(u - x, y - v), key=55410 + j)
        f.block(3.859, 0, 0.128, 2.773, w, 0.102, 105)
        n = round(w / 0.854)
        for i in range(n):
            t = w * ((i + 0.5) / n - 0.5)
            f.block(2.539, t, 0.133, 0.198, w / n - 0.008, 0.111, 106)
            f.block(2.467, t, 0.216, 0.046, w / n - 0.012, 0.017, ASH)
        for i in range(-3, 4):
            f.block(2.236, w * 0.293 + 0.061 * i, 0.152, 0.149, 0.032, 0.012, IRON)
    for g, y, d in (
        (SHOP, 1.994, 2.408),
        (YARD, 0.481, 2.333),
        (CROSS, -1.817, 2.192),
        (BAKE, -2.982, 2.071),
        (GRILL, -2.991, 1.947),
    ):
        g.lathe(
            -d,
            y,
            [
                (0.181, 0.123),
                (0.293, 0.11),
                (0.417, 0.077),
                (1.018, 0.063),
                (1.085, 0.083),
                (1.154, 0.069),
                (1.203, 0.024),
            ],
            IRON,
            11,
        )
        g.lathe(-d, y, [(1.004, 0.071), (1.055, 0.074)], 203, 10)
    g = SHOP.child(-2.434, 0.674, key=55412)
    g.lathe(
        0,
        0,
        [
            (0.196, 0.192),
            (0.33, 0.168),
            (0.387, 0.128),
            (1.029, 0.103),
            (1.18, 0.149),
            (1.274, 0.089),
            (1.431, 0.057),
            (5.516, 0.052),
        ],
        213,
        12,
    )
    for z, r in ((0.341, 0.166), (0.504, 0.141), (1.172, 0.153)):
        g.lathe(0, 0, [(z, r), (z + 0.043, r)], GILT, 12)
    for k in range(12):
        a = k * pi / 12
        b = (k + 1) * pi / 12
        g.rail(
            (-0.486 + 0.486 * cos(a), 0, 5.497 + 0.486 * sin(a)),
            (-0.486 + 0.486 * cos(b), 0, 5.497 + 0.486 * sin(b)),
            0.087,
            213,
        )
    g.lathe(-0.974, 0, [(5.303, 0.247), (5.394, 0.237), (5.498, 0.066)], IRON, 12)
    g.lathe(-0.974, 0, [(5.226, 0.071), (5.317, 0.194)], LIGHT, 12)
    # Bicycle on a Sheffield stand opposite the old pub.
    g = YARD.child(-2.203, -0.781, key=55413)
    for s in (-1, 1):
        g.lathe(0, s * 0.461, [(0.177, 0.045), (0.964, 0.041)], STEEL, 9)
    g.rail((0, -0.466, 0.95), (0, 0.466, 0.95), 0.079, STEEL)
    g = g.child(-0.161, 0)
    for s in (-1, 1):
        y = s * 0.539
        for j in range(22):
            a = j * tau / 22
            b = (j + 1) * tau / 22
            g.rail(
                (0, y + 0.343 * sin(a), 0.568 + 0.343 * cos(a)),
                (0, y + 0.343 * sin(b), 0.568 + 0.343 * cos(b)),
                0.039,
                IRON,
            )
            g.rail((0, y, 0.568), (0.016, y + 0.329 * sin(a), 0.568 + 0.329 * cos(a)), 0.013, STEEL)
    for a, b in (
        ((-0.539, 0.568), (-0.318, 1.049)),
        ((-0.318, 1.049), (0.263, 1.071)),
        ((-0.318, 1.049), (0.014, 0.58)),
        ((0.014, 0.58), (0.539, 0.568)),
        ((0.263, 1.071), (0.539, 0.568)),
        ((0.014, 0.58), (0.263, 1.071)),
    ):
        g.rail((0, *a), (0, *b), 0.046, 184)
    g.block(0, 0.26, 1.042, 0.151, 0.233, 0.076, BLACK)
    g.rail((0, -0.318, 1.049), (0, -0.387, 1.219), 0.033, STEEL)
    g.block(0, -0.389, 1.202, 0.429, 0.049, 0.037, IRON)


CAMERAS = [
    ("Brick Lane", BAKE.p(-7.381, 8.241, 1.781), BAKE.p(0, 2.959, 2.684), 54),
    ("The Beigel Shop", SHOP.p(-6.844, -5.332, 1.82), SHOP.p(0, -1.121, 2.497), 48),
    ("Crosstown", CROSS.p(-6.414, 1.911, 1.891), CROSS.p(0, 0, 3.074), 64),
]


def run():
    yellow()
    crosstown()
    bake()
    kebab()
    pavement()
