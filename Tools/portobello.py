"""The Electric Cinema and Saturday market on Portobello Road."""

from math import atan2, cos, pi, sin
from random import Random

from bank_forms import Frame
from lettering import letters
from mesh import tri
from wren import ASH, BRONZE, EDGE, GILT, IRON, LEAD, OAK, SHADE, TRIM, block, panel

# East edges of ways 357556094 and 357556136. The existing district
# volumes carry the rear elevations. Local +y points south down the road.
F = Frame(-8357.605, 624.95, atan2(-5.49, -15.2), key=55500)
D = Frame(-8361.43, 635.57, atan2(-2.16, -6.04), key=55501)
ROAD = Frame(-8350.884, 624.81, atan2(-28.79, -88.79), key=55502)
WHITE, INK, RED, CREAM, SKY, GLASS, LAMP, METAL = 132, 205, 219, 222, 87, 201, 137, 227


def word(g, text, x, y, z, w, h, m):
    letters(g, text, x, y, z, w, h, m, weight=0.127)


def sash(g, y, z, w, h, iron=False):
    block(g, 0.06, y, z, w + 0.251, 0.236, h + 0.173, SHADE)
    panel(g, -0.195, y, z + 0.06, w, h, 235)
    for s in (-1, 1):
        block(g, -0.136, y + s * w * 0.515, z, 0.098, 0.174, h + 0.146, TRIM)

        block(g, -0.174, y + s * 0.19 * w, z + 0.549 * h, 0.033, 0.064, 0.459 * h, WHITE)
        block(g, -0.107, y + 0.536 * w * s, z + h + 0.073, 0.156, 0.251, 0.222, ASH)
    for t in (0.037, 0.517, 0.999):
        block(g, -0.181, y, z + h * t, w + 0.113, 0.164, 0.076, WHITE)
    block(g, -0.203, y, z + h * 0.753, w, 0.046, 0.037, WHITE)
    block(g, -0.111, y, z - 0.109, w + 0.435, 0.327, 0.178, TRIM)
    block(g, -0.093, y, z + h + 0.152, w + 0.422, 0.283, 0.164, TRIM)
    block(g, -0.141, y, z + h + 0.304, w + 0.551, 0.261, 0.081, ASH)
    if iron:
        block(g, -0.302, y, z + 0.016, w + 0.329, 0.341, 0.084, IRON)
        block(g, -0.344, y, z + 0.683, w + 0.287, 0.191, 0.067, IRON)
        for k in range(-6, 7):
            v = y + k * (w + 0.214) / 12
            for j in range(5):
                a = j * 0.2
                b = a + 0.2
                g.rail(
                    (-0.518 - 0.131 * sin(a * pi), v, z + 0.054 + 0.623 * a),
                    (-0.518 - 0.131 * sin(b * pi), v, z + 0.054 + 0.623 * b),
                    0.024,
                    IRON,
                )


def porch(g, y, w):
    block(g, 0.018, y, 0.169, w, 0.357, 2.991, IRON)
    t = g.child(-0.383, y)
    panel(t, -0.021, 0, 0.638, w - 0.144, 1.912, 245)
    for s in (-1, 1):
        for v in (0.031, 0.447):
            block(t, 0.037, s * v * w, 0.251, 0.067, 0.172, 2.643, BRONZE)
        block(t, -0.031, s * 0.267 * w, 0.246, 0.457 * w, 0.149, 0.416, OAK)
        block(t, -0.131, s * 0.134, 1.011, 0.046, 0.126, 0.631, GILT)
        for z in (1.04, 1.621):
            block(t, -0.073, s * 0.134, z, 0.058, 0.187, 0.042, GILT)
    for z in (0.219, 0.562, 2.467, 2.91):
        block(t, -0.104, 0, z, w, 0.078, 0.091, BRONZE)
    panel(t, -0.044, 0, 2.579, w - 0.211, 0.239, 191)
    block(t, 0.028, 0, 0.164, w + 0.065, 0.312, 0.093, 106)


def pilaster(t):
    block(t, 0.014, 0, 0.217, 0.842, 0.35, 5.227, ASH)
    for j in range(-4, 5):
        block(t, -0.284, 0.084 * j, 0.667, 0.048, 0.114, 4.466, TRIM)
    for z, w, d, h in (
        (0.181, 0.989, 0.552, 0.364),
        (0.53, 0.886, 0.431, 0.176),
        (5.081, 0.904, 0.373, 0.113),
        (5.177, 1.014, 0.477, 0.218),
        (5.378, 1.091, 0.513, 0.101),
    ):
        block(t, 0.011, 0, z, w, d, h, TRIM)
    for s in (-1, 1):
        for i, (r, m) in enumerate(((0.171, TRIM), (0.124, SHADE), (0.091, TRIM), (0.04, ASH))):
            t.disk(-0.51 - i * 0.021, s * 0.421, 5.279, r, m, 14)
    for j in range(-4, 5):
        block(t, -0.469, 0.07 * j, 5.219, 0.041, 0.069, 0.128, WHITE)


def garland(g):
    for side in (-1, 1):
        t = g.child(0, 1.251 * side)
        for j in range(24):
            a = (j - 11.5) / 11.5
            y = a * 0.973
            z = 4.286 + 0.681 * a * a
            for q in (-1, 1):
                t.limb(
                    (-0.321, y - 0.059, z - 0.041),
                    (-0.381, y + 0.119 * q, z + 0.151 + 0.074 * q * a),
                    0.116,
                    0.039,
                    ASH if j % 3 else TRIM,
                    6,
                )
        for s in (-1, 1):
            t.disk(-0.391, s * 0.969, 4.916, 0.181, TRIM, 14)
            t.disk(-0.417, s * 0.969, 4.916, 0.079, SHADE, 10)
            for j in range(6):
                t.lathe(
                    -0.337,
                    s * 0.963,
                    [(4.268 + j * 0.092, 0.069), (4.321 + j * 0.092, 0.107), (4.378 + j * 0.092, 0.074)],
                    TRIM,
                    6,
                )


def electric():
    f = F
    # The portico occupies the south part of the plot. A ribbed cupola
    # stands above the entrance, with a segmental gable to the north.
    block(f, 0.128, 0, 0.157, 16.142, 0.246, 5.546, ASH)
    block(f, 0.017, 0, 0.169, 16.154, 0.202, 0.396, SHADE)
    block(f, 1.674, 0, 5.544, 16.137, 1.84, 2.522, SKY)
    for y in (-7.534, -4.579, 0.989, 3.831, 7.564):
        pilaster(f.child(0, y))
    for y in (-6.011, 2.419):
        f.arch(-0.272, y, 4.016, 0.875, 0.192, 0.222, TRIM, 17)
        for s in (-1, 1):
            block(f, -0.109, y + s * 0.974, 0.6, 0.174, 0.202, 3.427, TRIM)
        poster = f.child(-0.192, y)
        block(poster, -0.019, 0, 1.106, 1.467, 0.144, 2.524, BRONZE)
        panel(poster, -0.198, 0, 1.163, 1.347, 2.383, 185 if y < 0 else 223)
        poster.disk(-0.213, 0, 2.596, 0.446, 187 if y < 0 else 216, 28)
        for j in range(9):
            poster.rail((-0.233, -0.56, 1.765 + 0.041 * j), (-0.233, 0.56, 2.479 + 0.041 * j), 0.019, 203)
        word(poster, "ELECTRIC", -0.241, 0, 3.227, 1.169, 0.162, LAMP)
        word(poster, "CINEMA", -0.242, 0, 1.476, 0.921, 0.133, LAMP)
    garland(f.child(0, -1.818))
    for z, w, d, h, m in (
        (5.463, 16.231, 0.316, 0.168, TRIM),
        (5.609, 16.287, 0.392, 0.102, SHADE),
        (5.701, 16.334, 0.47, 0.143, TRIM),
        (7.847, 16.216, 0.317, 0.171, ASH),
    ):
        block(f, 0.062, 0, z, w, d, h, m)
    for j in range(-2, 3):
        panel(f, -0.189, -1.794 + j * 0.671, 5.897, 0.623, 1.472, GLASS)
        block(f, -0.176, -1.794 + j * 0.671, 6.968, 0.62, 0.117, 0.046, 229)
        for s in (-1, 1):
            block(f, -0.174, -1.794 + j * 0.671 + s * 0.301, 5.868, 0.042, 0.101, 1.516, 229)
    block(f, -0.084, -1.794, 5.818, 3.638, 0.292, 0.115, ASH)
    sash(f, 5.718, 5.989, 1.779, 1.361)
    g = f.child(0, -1.824)

    def crown(t, x):
        return x, 5.834 * t, 7.987 + 2.302 * (1 - t * t)

    for j in range(-18, 18):
        a, b = j / 18, (j + 1) / 18
        for x in (-0.166, 1.669):
            tri(g.p(x, 0, 7.969), g.p(*crown(a, x)), g.p(*crown(b, x)), SKY, g.key)
        g.face(crown(a, -0.166), crown(b, -0.166), crown(b, 1.669), crown(a, 1.669), LEAD)
        for x, d, w, m in (
            (-0.171, 0.009, 0.303, TRIM),
            (-0.322, -0.183, 0.079, ASH),
            (-0.219, 0.213, 0.128, EDGE),
        ):
            u, v, z = crown(a, x)
            p, q, h = crown(b - 0.00019, x)
            g.rail((u, v, z + d), (p, q, h + d), w, m)
    t = f.child(1.561, 5.899)
    t.block(0, 0, 6.684, 3.434, 3.538, 1.862, SKY)
    t.block(0, 0, 8.416, 3.648, 3.621, 0.171, TRIM)
    t.lathe(
        0,
        0,
        [(8.518, 1.749), (8.799, 1.711), (9.213, 1.587), (9.69, 1.29), (10.096, 0.772), (10.271, 0.281)],
        122,
        24,
    )
    for j in range(12):
        a = j * pi / 6
        for k in range(6):
            b = k * pi / 12
            c = (k + 0.989) * pi / 12

            def p(r, a=a):
                return 1.737 * cos(a) * cos(r), 1.737 * sin(a) * cos(r), 8.557 + 1.754 * sin(r)

            t.rail(p(b), p(c), 0.055, EDGE)
    t.lathe(0, 0, [(10.188, 0.261), (10.428, 0.114), (11.108, 0.073)], IRON, 10)
    t.lathe(0, 0, [(11.059, 0.089), (11.198, 0.188), (11.376, 0.183), (11.484, 0.081)], LAMP, 12)
    for y in (-3.496, -1.813, -0.13, 4.966, 6.542):
        porch(f, y, 1.611 if y < 0 else 1.487)
    # Projecting cinema marquee with separate rows of bulbs.
    f.block(-1.188, 5.664, 2.949, 2.548, 4.731, 0.241, INK)
    f.block(-1.191, 5.664, 3.173, 2.427, 4.638, 0.922, CREAM)
    f.block(-1.196, 5.664, 4.047, 2.609, 4.788, 0.152, IRON)
    for j in range(25):
        for x in (-2.278, -1.391, -0.571):
            f.lathe(x, 3.502 + j * 0.181, [(2.912, 0.045), (2.979, 0.048)], LAMP, 7)
    for j in range(4):
        block(f, -2.353, 5.664, 3.205 + j * 0.247, 4.642, 0.081, 0.023, 228)
    word(f, "ELECTRIC CINEMA", -2.469, 5.664, 3.749, 3.781, 0.16, IRON)
    word(f, "PORTOBELLO ROAD", -2.468, 5.664, 3.489, 3.104, 0.158, IRON)
    word(f, "191", -2.467, 5.664, 3.267, 0.731, 0.116, IRON)
    # The blade is read in both directions along the street.
    t = f.child(-1.554, 5.643)
    t.block(0, 0, 4.099, 1.341, 0.409, 4.913, 185)
    for s in (-1, 1):
        g = t.child(0, s * 0.211, -s * pi / 2)
        for j, ch in enumerate("ELECTRIC"):
            word(g, ch, -0.021, 0, 8.375 - j * 0.577, 0.461, 0.401, 219)
        for k in range(29):
            for v in (-1, 1):
                g.disk(-0.038, 0.556 * v, 4.251 + k * 0.163, 0.029, LAMP, 7)
    for z in (4.649, 7.472, 8.217):
        block(f, -0.049, 5.644, z, 0.173, 1.024, 0.112, IRON)
    for x in (-0.935, -1.406):
        for y in (4.088, 7.226):
            f.lathe(
                x,
                y,
                [
                    (0.129, 0.15),
                    (0.204, 0.197),
                    (0.266, 0.061),
                    (0.972, 0.034),
                    (1.037, 0.083),
                    (1.129, 0.041),
                ],
                GILT,
                10,
            )
    f.block(-1.035, 5.647, 0.149, 2.199, 2.982, 0.047, 223)


def diner():
    g = D
    block(g, 0.008, 0, 4.023, 6.427, 0.153, 2.789, 197)
    for y in (-1.887, 0, 1.887):
        sash(g, y, 4.413, 1.156, 1.712, True)
    block(g, 0.053, 0, 0.129, 6.403, 0.473, 3.961, 183)
    block(g, -0.369, 0, 3.25, 6.273, 0.153, 0.729, IRON)
    word(g, "ELECTRIC DINER", -0.56, 0, 3.439, 4.628, 0.331, LAMP)
    for j in (-1, 0, 1):
        t = g.child(-0.402, j * 1.939)
        if j == 0:
            porch(t, 0, 1.773)
        else:
            panel(t, -0.118, 0, 0.631, 1.841, 1.872, 245)
            block(t, -0.054, 0, 1.674, 1.872, 0.151, 0.051, BRONZE)
            block(t, -0.051, 0, 0.559, 1.928, 0.291, 0.123, BRONZE)
            for k in range(-3, 4):
                block(t, -0.11, k * 0.297, 0.601, 0.042, 0.071, 1.917, BRONZE)
    for j in range(20):
        y = (j - 10) * 0.316
        g.face(
            (-0.43, y, 3.218),
            (-1.931, y, 2.572),
            (-1.931, y + 0.316, 2.572),
            (-0.43, y + 0.316, 3.218),
            223 if j % 2 else 184,
        )
    block(g, -1.882, 0, 2.389, 6.33, 0.078, 0.197, 184)
    word(g, "DINER", -1.987, 0, 2.431, 1.199, 0.121, WHITE)
    for s in (-1, 1):
        g.rail((-0.394, 3.12 * s, 1.95), (-1.913, 3.12 * s, 2.57), 0.063, IRON)
        t = g.child(-1.611, 1.878 * s)
        t.lathe(
            0,
            0,
            [(0.156, 0.291), (0.213, 0.277), (0.26, 0.048), (0.883, 0.038), (0.897, 0.388), (0.96, 0.403)],
            228,
            14,
        )
        for a in (-1, 1):
            t.lathe(
                0,
                0.664 * a,
                [(0.17, 0.149), (0.221, 0.136), (0.689, 0.044), (0.714, 0.171), (0.789, 0.178)],
                OAK,
                9,
            )
        t.lathe(0, 0, [(0.96, 0.063), (1.128, 0.057), (1.179, 0.019)], 184, 9)


def canopy(f, m):
    # Weathered striped canvas on folding cross-braced trestles.
    for s in (-1, 1):
        for k in (-1, 1):
            f.rail((s * 0.832, k * 1.735, 0.141), (s * 0.832, k * 1.735, 2.232), 0.039, METAL)
            f.rail((s * 0.833, k * 1.735, 2.181), (0, k * 1.735, 2.643), 0.049, METAL)
            f.rail((s * 0.814, k * 1.699, 0.161), (-s * 0.712, k * 1.699, 0.861), 0.071, OAK)
        f.rail((s * 0.831, -1.819, 2.161), (s * 0.831, 1.819, 2.161), 0.043, IRON)
        for i in range(15):
            y = (i - 7) * 0.25
            mat = m if i % 2 == 0 else CREAM
            f.face(
                (0, y - 0.125, 2.677),
                (0, y + 0.125, 2.677),
                (s * 0.996, y + 0.125, 2.17),
                (s * 0.996, y - 0.125, 2.17),
                mat,
            )
            f.face(
                (s * 0.996, y - 0.125, 2.17),
                (s * 0.996, y + 0.125, 2.17),
                (s * 0.996, y + 0.125, 2.048),
                (s * 0.996, y - 0.125, 2.048),
                mat,
            )
            for j in range(5):
                a = j * pi / 5
                b = (j + 1) * pi / 5
                tri(
                    f.p(s * 0.996, y, 2.059),
                    f.p(s * 0.996, y + 0.125 * cos(a), 2.05 - 0.057 * sin(a)),
                    f.p(s * 0.996, y + 0.125 * cos(b), 2.05 - 0.057 * sin(b)),
                    mat,
                    f.key,
                )
    f.block(0, 0, 0.837, 1.586, 3.59, 0.081, OAK)
    f.block(0, 0, 0.903, 1.628, 3.651, 0.026, CREAM)
    for s in (-1, 1):
        f.block(0.811 * s, 0, 0.31, 0.032, 3.611, 0.601, m)
        for j in range(14):
            f.lathe(s * 0.79, 0.243 * (j - 6.5), [(1.962, 0.019), (2.009, 0.047), (2.057, 0.032)], LAMP, 6)
    f.rail((0, -1.866, 2.617), (0, 1.866, 2.617), 0.069, IRON)


def books(g):
    rng = Random(1864)
    palette = (180, 184, 185, 183, 188, 187, 223, 228, 210)
    for side in (-1, 1):
        for j in range(-6, 7):
            y = j * 0.256
            z = 0.934
            for k in range(rng.randrange(3, 10)):
                a = 0.403 * side + rng.uniform(-0.038, 0.038)
                h = rng.uniform(0.028, 0.066)
                w = rng.uniform(0.163, 0.231)
                m = rng.choice(palette)
                g.block(a, y, z, 0.291, w, h, m)
                g.block(a - 0.147 * side, y, z + 0.006, 0.014, w * 0.911, h - 0.013, 203)
                for s in (-1, 1):
                    g.block(a + 0.145 * side, y + s * 0.375 * w, z + 0.007, 0.013, 0.014, h - 0.011, GILT)
                z += h + 0.003
        g.block(0, 0.481 * side, 0.94, 0.193, 0.141, 0.568, OAK)
    g.block(0, 0, 1.422, 0.124, 1.714, 0.395, 183)
    for s in (-1, 1):
        f = g.child(-0.08 * s, 0, 0 if s > 0 else pi)
        word(f, "OLD BOOKS", -0.023, 0, 1.531, 1.513, 0.173, LAMP)


def brass(g):
    for i in (-1, 0, 1):
        for k in range(-4, 5):
            t = g.child(0.474 * i, 0.362 * k, z=0.926)
            if (i + k) % 3 == 0:
                t.lathe(
                    0,
                    0,
                    [
                        (0, 0.104),
                        (0.036, 0.127),
                        (0.067, 0.064),
                        (0.364, 0.028),
                        (0.397, 0.092),
                        (0.424, 0.067),
                    ],
                    GILT,
                    9,
                )
                t.lathe(0, 0, [(0.398, 0.043), (0.607, 0.043)], 222, 8)
            elif (i + k) % 3 == 1:
                t.lathe(
                    0,
                    0,
                    [
                        (0, 0.073),
                        (0.051, 0.121),
                        (0.211, 0.134),
                        (0.296, 0.053),
                        (0.391, 0.054),
                        (0.406, 0.079),
                    ],
                    188 if k % 2 else 203,
                    11,
                )
                t.lathe(0, 0, [(0.133, 0.137), (0.157, 0.139)], GILT, 10)
            else:
                t.block(0, 0, 0, 0.174, 0.296, 0.316, 180)
                for s in (-1, 1):
                    p = t.child(s * 0.093, 0, pi if s > 0 else 0)
                    p.disk(-0.005, 0, 0.183, 0.127, GILT)
                    p.disk(-0.016, 0, 0.183, 0.103, CREAM)
                    p.rail((-0.026, 0, 0.181), (-0.026, -0.052, 0.228), 0.013, IRON)
                    p.rail((-0.029, 0, 0.181), (-0.029, 0.073, 0.193), 0.013, IRON)


def fruit(g):
    rng = Random(342)
    for i in (-1, 0, 1):
        for j in range(-2, 3):
            t = g.child(i * 0.505, j * 0.703, z=0.931)
            t.block(0, 0, 0, 0.477, 0.663, 0.053, 208)
            for k in (-1, 1):
                t.block(0.231 * k, 0, 0.038, 0.029, 0.681, 0.114, 186)
                t.block(0, 0.319 * k, 0.041, 0.464, 0.026, 0.121, 186)
            for row in range(4):
                for col in range(5):
                    x = (row - 1.5) * 0.103 + rng.uniform(-0.012, 0.012)
                    y = (col - 2) * 0.113 + rng.uniform(-0.011, 0.011)
                    t.lathe(
                        x,
                        y,
                        [(0.072, 0.019), (0.103, 0.05), (0.158, 0.048), (0.193, 0.016)],
                        (184, 217, 141, 226, 187)[(i + j + 1) % 5],
                        7,
                    )


def market():
    # Stalls flank the carriageway, leaving the entrance and access to the
    # diner unobstructed. Keep a clear line through the two striped rows.
    for i, (s, y, m, stock) in enumerate(
        (
            (1, 7.782, 185, books),
            (1, 11.779, 223, fruit),
            (1, 15.698, 183, brass),
            (1, -9.866, 183, fruit),
            (1, -13.751, 185, books),
            (-1, 12.423, 185, fruit),
            (-1, 8.351, 223, brass),
            (-1, -10.613, 184, books),
            (-1, -14.581, 183, fruit),
        )
    ):
        t = ROAD.child(-s * 2.361, y, key=55503 + i)
        canopy(t, m)
        stock(t)
    for s in (-1, 1):
        for j in range(-23, 24):
            ROAD.block(2.516 * s, 0.798 * j, 0.113, 0.201, 0.789, 0.097, 106)
        for j in (-6.729, 4.974, 16.984):
            ROAD.lathe(
                s * 3.46,
                j,
                [(0.111, 0.114), (0.247, 0.107), (0.994, 0.061), (1.097, 0.079), (1.166, 0.032)],
                IRON,
                10,
            )
        t = ROAD.child(s * 3.814, -6.279 if s > 0 else 6.109)
        t.lathe(
            0,
            0,
            [(0.108, 0.183), (0.341, 0.174), (0.413, 0.093), (1.121, 0.085), (1.256, 0.077), (4.739, 0.041)],
            IRON,
            10,
        )
        t.lathe(0, 0, [(4.69, 0.089), (4.81, 0.159), (4.919, 0.118)], IRON, 8)
        t.lathe(0, 0, [(4.916, 0.127), (5.514, 0.217)], 123, 8)
        t.lathe(0, 0, [(5.481, 0.23), (5.59, 0.26), (5.809, 0.059), (5.958, 0.022)], IRON, 8)
        for j in range(8):
            a = j * pi / 4
            t.rail(
                (0.129 * cos(a), 0.129 * sin(a), 4.892), (0.219 * cos(a), 0.219 * sin(a), 5.568), 0.021, IRON
            )


CAMERAS = [
    ("Electric Cinema", F.p(-12.279, 1.728, 2.093), F.p(0, 0.263, 4.923), 53),
    ("Portobello Market", ROAD.p(0.219, 18.627, 1.918), ROAD.p(1.474, 3.781, 2.007), 52),
    ("Portobello Road", ROAD.p(0.137, -6.467, 1.889), F.p(0.148, -1.041, 3.672), 65),
]


def run():
    electric()
    diner()
    market()
