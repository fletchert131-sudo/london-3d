"""The two sides of the Sir Colin Campbell on the even side of Kilburn High Road.
Frontages follow the September sale plan. Recesses, rooms and rear volumes estimated."""

from math import atan2, cos, dist, pi, sin

from district import data
from kiln_pair import surround, volume
from stockedge import casting, elevation, pane

BLACK, IRON, STEEL, SLATE = 205, 204, 228, 19
WHITE, PAINT, GLASS, LIGHT, GOLD, NAVY = 222, 203, 201, 214, 217, 185
STOCK, BROWN, BRICK, TILE, LEAD, TIMBER = 197, 200, 196, 199, 221, 208
PALE, BLUE, COPING, ALLOY, RECESS = 198, 215, 212, 227, 202
SALON, BURGER, ATHENA = 579402932, 579402650, 579402573
EXCLUDE = {SALON, BURGER, ATHENA}
S, W = elevation((-7998.31, 3729.62), (-7995.05, 3725.5), 65430)
M, V = elevation((-7990.0, 3717.82), (-7986.88, 3713.08), 65438)
A, U = elevation((-7986.88, 3713.08), (-7983.69, 3708.24), 65446)
CAMERAS = [
    S.view("Sleek", (0.94, -8.931, 1.83), (3.07, 0, 3.854), 55),
    M.view("Kilburn High Road 262", (-1.42, -8.956, 2.11), (2.91, 0.48, 4.125), 58),
    A.view("Athena Grill House", (6.821, -9.495, 1.99), (2.174, 0, 3.79), 56),
    M.view("Above the canopies", (-4.23, -13.23, 10.71), (5.1, 0, 8.15), 45),
    A.view("The evening counter", (1.7, -5.471, 1.87), (2.8, 0.25, 2.198), 52),
    S.view("The salon chairs", (4.511, -4.352, 1.75), (2.993, 0.4, 1.584), 46),
]


def volume_at(f, x0, x1, end, shift, lift, top, mat, start=0):
    volume(
        f,
        [
            (x0 + shift * start, start),
            (x1 + shift * start, start),
            (x1 + shift * end, end),
            (x0 + shift * end, end),
        ],
        lift,
        top,
        mat,
    )


def courses(f, w, z):
    for i, (height, deep, mat) in enumerate(
        [
            (0.061, 0.083, COPING),
            (0.117, 0.151, PAINT),
            (0.068, 0.222, WHITE),
            (0.204, 0.106, PAINT),
            (0.068, 0.173, COPING),
        ]
    ):
        f.b(w / 2, -deep * 0.47, z, w - 0.13, deep, height, mat)
        z += height


def roof(f, w, dx, top):
    f.b(w / 2, 0.82, top - 0.02, w - 0.444, 0.306, 0.167, LEAD)
    f.b(w / 2 + dx * 10.369, 10.369, top - 0.037, w - 0.637, 0.315, 0.153, LEAD)
    for x in (0.589, w - 0.678):
        f.b(x + dx * 6, 5.367, top - 0.037, 0.309, 9.36, 0.179, LEAD)
    f.b(w * 0.52 + dx * 6, 6.781, top - 0.036, 2.166, 3.146, 0.322, IRON)
    f.b(w * 0.52 + dx * 6, 6.781, top + 0.281, 2.221, 3.202, 0.056, STEEL)
    for j in range(3):
        f.flat(w * 0.52 + dx * 6, 5.759 + j * 1.022, top + 0.348, 2.027, 0.916, GLASS)
    x = w - 0.754 + dx * 2.42
    f.b(x, 2.411, top - 0.125, 0.558, 1.327, 0.871, BROWN)
    f.b(x, 2.411, top + 0.741, 0.626, 1.403, 0.133, STOCK)
    for i in (0, 1):
        y = 2.138 + 0.581 * i
        t = top + 1.504 - i * 0.164
        casting(f).lathe(
            x,
            y,
            [
                (top + 0.872, 0.152),
                (top + 0.966, 0.126),
                (t - 0.089, 0.109),
                (t - 0.086, 0.137),
                (t, 0.137),
            ],
            TILE if i else STOCK,
            10,
        )
        f.flat(x, y, t + 0.002, 0.161, 0.161, BLACK)


def room(f, w, depth, dx, shop):
    # Actual reveals and glass. Ground floor is kept open to the sill.
    for x in (0.072, w - 0.077):
        volume_at(f, x - 0.022, x + 0.022, depth, dx, 0.088, 3.36, PAINT)
    f.b(w / 2 + depth * dx, depth + 0.063, 0.064, w - 0.501, 0.211, 3.317, IRON)
    volume_at(f, 0.107, w - 0.105, depth, dx, 0.088, 0.209, TILE if shop else COPING)
    volume_at(f, 0.096, w - 0.095, depth, dx, 3.022, 3.156, PAINT)
    for x in [w * 0.224, w * 0.591, w * 0.859]:
        f.flat(x, 1.74, 3.011, 0.191, 2.074, LIGHT)
    f.wall(
        w / 2 + depth * dx,
        depth - 0.056,
        0.211,
        w - 0.211,
        2.772,
        PAINT if not shop else TIMBER,
    )
    for x in [0.249, w - 0.262]:
        f.b(x, 0.011, 0.117, 0.277, 0.312, 3.273, IRON if shop else PAINT)
        f.b(x, -0.025, 0.112, 0.329, 0.363, 0.274, BLACK)
    f.b(w / 2, -0.076, 3.145, w - 0.172, 0.281, 0.892, IRON)
    f.b(w / 2, -0.128, 3.054, w - 0.151, 0.298, 0.094, STEEL)
    f.b(w / 2, -0.138, 4.028, w - 0.181, 0.318, 0.076, BLACK)
    if not shop:
        return
    # Transoms retain the reflections. Lower frames are open to show real counters.
    # Glazed counter on the right and vestibule set well behind the awning.
    for x in (0.491, 2.129, 3.408, w - 0.521):
        f.b(x, -0.036, 0.178, 0.071, 0.128, 2.86, STEEL)
    f.b(w / 2, -0.04, 0.153, w - 0.844, 0.152, 0.119, IRON)
    for x, e in ((1.293, 1.545), ((3.408 + w - 0.521) / 2, w - 0.521 - 3.452)):
        f.wall(x, -0.041, 2.461, e, 0.512, 191)
        f.wall(x, -0.064, 2.442, e, 0.046, STEEL)
    f.b(2.757, 0.214, 0.126, 1.363, 0.739, 0.094, COPING)
    f.b(3.403, 0.312, 0.214, 0.108, 0.699, 2.81, IRON)
    f.b(2.131, 0.312, 0.214, 0.108, 0.699, 2.81, IRON)
    door = f.at(2.167, 0.643, -0.26)
    door.wall(0.58, 0, 2.249, 1.153, 0.381, 191)
    surround(door, 0.58, -0.017, 0.248, 1.168, 2.387, STEEL)
    door.b(0.96, -0.086, 0.852, 0.036, 0.071, 0.556, ALLOY)
    if shop == 3:
        f.b(2.008, 1.977, 0.177, 0.105, 3.954, 2.937, IRON)
        f.b(w - 0.199, 2.369, 0.233, 0.087, 3.165, 2.851, PAINT)
        for i in range(2):
            y = 1.654 + i * 1.323
            g = f.at(w - 0.25, y, -pi / 2)
            surround(g, 0, -0.016, 1.129, 1.113, 1.508, IRON)
            g.wall(0, 0.003, 1.146, 1.08, 1.465, 191)
            casting(g).lathe(
                0,
                -1.146,
                [(0.208, 0.299), (0.286, 0.299), (0.309, 0.082), (0.605, 0.074)],
                ALLOY,
                10,
            )
            g.b(0, -1.146, 0.589, 0.623, 0.619, 0.136, IRON)
            g.b(0, -1.437, 0.724, 0.604, 0.111, 0.519, 130)
            for v in (-1, 1):
                g.b(v * 0.304, -1.098, 0.763, 0.059, 0.534, 0.083, ALLOY)
        for i in range(5):
            x = 3.263 + 0.443 * cos(i * 2 * pi / 5)
            y = 2.133 + 0.443 * sin(i * 2 * pi / 5)
            f.b(x, y, 2.387, 0.034, 0.034, 0.654, IRON)
            casting(f).lathe(
                x, y, [(2.242, 0.042), (2.286, 0.066), (2.394, 0.067)], 193, 8
            )
        return
    for x in (1.07, 1.834, 3.863, 4.656):
        casting(f).lathe(
            x,
            2.013,
            [(2.574, 0.172), (2.675, 0.166), (2.733, 0.047), (2.961, 0.019)],
            IRON,
            8,
        )
        f.flat(x, 2.014, 2.57, 0.185, 0.182, LIGHT)
    f.b(w * 0.53, 3.441, 0.198, w - 0.896, 0.622, 0.901, TIMBER)
    f.b(w * 0.53, 3.441, 1.091, w - 0.842, 0.685, 0.094, WHITE)
    for i in range(3):
        g = f.at(0.894 + i * 1.481, 3.937)
        g.b(0, 0, 1.773, 1.287, 0.058, 0.792, NAVY if shop == 2 else BLACK)
        for j in range(5):
            g.wall(
                -0.068,
                -0.036,
                1.892 + 0.116 * j,
                0.682 + 0.095 * ((j + i) % 4),
                0.016,
                LIGHT if j != 4 else GOLD,
            )
    if shop == 1:
        f.b(4.258, 0.281, 1.176, 1.817, 0.414, 0.071, TIMBER)
        for x in (3.762, 4.333, 4.894):
            f.b(x, 0.832, 0.872, 0.428, 0.391, 0.063, TIMBER)
            for d in (-1, 1):
                for j in (-1, 1):
                    f.bar(
                        (x + d * 0.194, 0.832 + j * 0.168, 0.209),
                        (x + d * 0.138, 0.832 + j * 0.134, 0.875),
                        0.029,
                        ALLOY,
                    )
            f.b(x, 0.643, 0.471, 0.323, 0.033, 0.042, ALLOY)
    else:
        for x in (1.296, 4.339):
            f.b(x, 0.664, 0.864, 1.206, 0.651, 0.075, TIMBER)
            for i in range(3):
                f.b(
                    x + i * 0.151 - 0.149,
                    0.644,
                    0.939,
                    0.058,
                    0.063,
                    0.146,
                    WHITE if i != 1 else BRICK,
                )
            f.b(x, 0.664, 0.209, 0.094, 0.093, 0.668, IRON)
            f.b(x, 0.664, 0.211, 0.474, 0.381, 0.062, IRON)


def salon():
    f, w = S, W
    dx = 0.089
    volume_at(f, 0.084, w - 0.073, 13.11, dx, 0.062, 10.115, PAINT, 4.307)
    volume_at(f, 0.073, w - 0.071, 4.331, dx, 3.041, 10.115, PAINT)
    room(f, w, 4.299, dx, 0)
    for k in (0, 1):
        f.b(w / 2, -0.043, 4.101 + k * 3.009, w - 0.157, 0.108, 0.156, WHITE)
        for j, x in enumerate((1.286, 3.873)):
            g = f.at(x, 0, index=1 + 2 * k + j)
            h = 1.724 if k else 1.991
            z = 4.267 + 3.021 * k
            pane(g, 0, z, 1.118, h, PAINT, 0.498)
            g.wall(0, -0.104, z + 0.512 * h, 1.115, 0.082, WHITE)
            g.b(0, -0.041, z + h, 1.244, 0.136, 0.105, COPING)
    f.b(0.348, -0.074, 4.233, 0.072, 0.101, 5.328, IRON)
    for z in (5.11, 6.699, 8.091):
        f.b(0.348, -0.101, z, 0.133, 0.112, 0.093, IRON)
    courses(f, w, 9.591)
    roof(f, w, dx, 10.115)
    # Separate stair door, black sign, cut-out frames and mirrored workstations.
    f.wall(w / 2, -0.298, 2.812, w - 0.199, 1.226, 130)
    f.sign("SLEEK", w / 2, -0.311, 3.369, 2.223, 0.452, WHITE, 0.089)
    f.sign("HAIRDRESSERS", w / 2, -0.317, 3.071, 1.347, 0.134, WHITE, 0.088)
    f.sign("268", w - 0.351, -0.319, 3.874, 0.283, 0.081, WHITE)
    f.b(0.918, 0.031, 0.154, 1.013, 0.24, 2.687, BLACK)
    f.wall(0.918, -0.102, 2.44, 0.873, 0.29, GLASS)
    for z in (0.321, 1.235):
        for x in (0.728, 1.128):
            f.wall(x, -0.103, z, 0.361, 0.714, IRON)
            f.wall(x, -0.111, z + 0.042, 0.281, 0.631, BLACK)
    f.b(0.614, -0.118, 1.13, 0.096, 0.068, 0.129, ALLOY)
    for i in (1.543, 3.769, 4.811):
        f.b(i, -0.075, 0.206, 0.091, 0.146, 2.591, IRON)
    f.wall(2.653, -0.077, 2.413, 2.149, 0.367, 191)
    f.wall(4.294, -0.073, 2.429, 0.979, 0.342, 191)
    for z in (0.223, 2.622):
        f.b(3.171, -0.072, z, 3.351, 0.151, 0.103, BLACK)
    f.b(4.691, -0.167, 1.022, 0.044, 0.058, 0.46, STEEL)
    f.wall(4.288, -0.131, 1.427, 0.605, 0.756, WHITE)
    for i in range(4):
        f.wall(4.285, -0.144, 1.532 + 0.143 * i, 0.414, 0.052, NAVY)
    for j in range(3):
        x = 1.302 + j * 1.306
        surround(f, x, 4.116, 1.239, 1.03, 1.454, BLACK)
        f.wall(x, 4.139, 1.246, 0.981, 1.433, 191)
        f.b(x, 3.993, 0.993, 1.161, 0.319, 0.113, IRON)
        for i in range(3):
            f.b(
                x - 0.355 + 0.112 * i,
                3.941,
                1.111,
                0.079,
                0.081,
                0.197,
                (STOCK, BRICK, BLACK)[i],
            )
        casting(f).lathe(
            x,
            2.93,
            [(0.206, 0.313), (0.239, 0.31), (0.304, 0.061), (0.613, 0.058)],
            ALLOY,
            10,
        )
        f.b(x, 2.930, 0.599, 0.676, 0.608, 0.151, BLACK)
        f.b(x, 2.672, 0.746, 0.648, 0.122, 0.535, IRON)
        for side in (-1, 1):
            f.b(x + side * 0.336, 2.947, 0.841, 0.064, 0.511, 0.083, STEEL)


BARBER = 579402393
EXCLUDE.add(BARBER)
B, T = elevation((-7983.69, 3708.24), (-7980.81, 3703.87), 65453)
CAMERAS.extend(
    [
        B.view("Meda Barbers", (4.911, -7.233, 1.79), (2.814, 0, 2.673), 51),
        B.view("The mansards", (1.88, -14.797, 13.533), (-3.25, 0.551, 9.498), 41),
        M.view(
            "Kilburn east pavement", (13.489, -4.012, 2.038), (2.732, -0.311, 3.213), 59
        ),
    ]
)


def sash(f, x, z, w, h):
    pane(f, x, z, w, h, PAINT, 0)
    f.b(x, -0.068, z + h * 0.537, w - 0.073, 0.077, 0.076, WHITE)
    f.b(x, -0.064, z + h + 0.042, w + 0.18, 0.117, 0.343, BRICK)
    f.plate(
        (x - 0.121, -0.133, z + h + 0.035),
        (x + 0.121, -0.133, z + h + 0.035),
        (x + 0.186, -0.133, z + h + 0.405),
        (x - 0.186, -0.133, z + h + 0.405),
        COPING,
    )
    f.b(x, -0.079, z - 0.123, w + 0.178, 0.202, 0.053, COPING)


def bay(f):
    p = [(0.417, 0.429), (0.973, -0.243), (2.651, -0.243), (3.207, 0.429)]
    for z, end, m in [
        (4.083, 6.416, 198),
        (6.416, 7.095, BROWN),
        (7.095, 9.198, 198),
        (9.198, 9.669, STOCK),
    ]:
        from mesh import cap, shell

        bottom = [f.p(x, y, z) for x, y in p]
        top = [f.p(x, y, end) for x, y in p]
        shell(bottom, top, m, f.k)
        if z == 4.083:
            cap([bottom], m, f.k)
        if end == 9.669:
            cap([top], COPING, f.k)
    for i, (x, y) in enumerate(zip(p, p[1:])):
        g = f.at(*x, atan2(y[1] - x[1], y[0] - x[0]), index=i + 1)
        w = dist(x, y)
        for j, z in enumerate((4.396, 7.228)):
            a = w * 0.5
            h = 1.879 - 0.149 * j
            pane(g, a, z, w - 0.284, h, WHITE, 0)
            g.wall(a, -0.094, z + h * 0.495, w - 0.321, 0.079, WHITE)
            if not i == 1 or not j:
                for side in (-1, 1):
                    g.wall(
                        a + side * (w - 0.289) / 6,
                        -0.096,
                        z + 0.045,
                        0.026,
                        h - 0.09,
                        WHITE,
                    )
                for v in (0.252, 0.742):
                    g.wall(a, -0.093, z + h * v, w - 0.308, 0.028, WHITE)
        for k in range(12):
            g.wall(0.072, -0.002, 4.204 + k * 0.417, 0.13, 0.016, COPING)
        for z in (4.173, 6.36, 7.093, 9.193, 9.665):
            g.b(a, -0.027, z, w, 0.113, 0.067, COPING)
    f.b(1.819, -0.22, 6.697, 1.603, 0.134, 0.17, BROWN)


def mansard(f, w, style):
    x0 = 0.118
    x1 = w - 0.124
    volume_at(f, x0, x1, 10.808, 0.003, 3.125, 9.778, BROWN, 0.396)
    volume_at(f, x0, x1, 20.216, 0.003, 0.057, 3.318, BROWN, 4.248)
    f.b(w / 2 + 0.032, 6.041, 9.763, w - 0.242, 7.172, 2.024, BROWN)
    # Sloping slate, lead party upstands, lintels, modillions and cappings.
    xz = [(0.317, 9.665), (1.119, 11.907), (9.815, 11.907), (10.786, 9.665)]
    for i, ((a, z), (b, h)) in enumerate(zip(xz, xz[1:])):
        f.plate(
            (x0, a, z), (x1, a, z), (x1, b, h), (x0, b, h), SLATE if i != 1 else LEAD
        )
        for x in (0.163, w - 0.159):
            f.bar((x, a, z + 0.044), (x, b, h + 0.044), 0.125, STOCK)
    for x in (x0, x1):
        p = [f.p(x, y, z) for y, z in xz]
        for i in (1, 2):
            from mesh import tri

            tri(p[0], p[i], p[i + 1], BROWN, f.k)
    for j in range(11):
        t = 0.043 + 0.087 * j
        f.bar(
            (0.157, 0.309 + 0.802 * t, 9.665 + 2.242 * t),
            (w - 0.144, 0.309 + 0.802 * t, 9.665 + 2.242 * t),
            0.015,
            LEAD,
        )
    for j, z in enumerate((4.317, 7.206)):
        if style == 1:
            sash(f.at(0, 0.396, index=5 + j), 4.417, z, 1.018, 1.836 - 0.211 * j)
        else:
            for k, xc in enumerate((w * 0.276, w * 0.72)):
                sash(
                    f.at(0, 0.396, index=1 + j * 2 + k),
                    xc,
                    z,
                    1.363 - 0.117 * (style == 3),
                    1.842 - 0.191 * j,
                )
    if style == 1:
        bay(f)
    f.b(w / 2, 0.321, 9.361, w - 0.139, 0.267, 0.126, STOCK)
    for j in range(15):
        f.b(0.254 + j * (w - 0.508) / 14, 0.205, 9.476, 0.152, 0.213, 0.156, PALE)
    f.b(w / 2, 0.228, 9.626, w - 0.107, 0.395, 0.139, STOCK)
    f.b(w / 2, 0.209, 9.756, w - 0.109, 0.412, 0.061, LEAD)
    for k, (xc, width) in enumerate(
        (
            (w * 0.287, 1.952 if style == 1 else 1.267),
            (w * 0.721, 1.903 if style == 2 else 1.334),
        )
    ):
        g = f.at(xc, 0.548, index=k + 4)
        g.b(0, 0.284, 9.828, width + 0.211, 0.589, 1.942, IRON if style != 1 else LEAD)
        pane(g, 0, 10.049, width, 1.556, WHITE, 0.5 if width > 1.5 else 0, True)
        g.b(0, 0.274, 11.764, width + 0.322, 0.786, 0.099, SLATE)
        g.b(0, -0.076, 9.991, width + 0.186, 0.191, 0.065, LEAD)
    f.b(0.512, 3.907, 11.886, 0.607, 1.517, 0.811, BROWN)
    f.b(0.512, 3.907, 12.682, 0.684, 1.563, 0.164, COPING)
    for i in range(3):
        casting(f).lathe(
            0.512,
            3.427 + 0.47 * i,
            [(12.837, 0.171), (12.953, 0.158), (13.322, 0.108), (13.371, 0.131)],
            BRICK,
            9,
        )
    for z in (0.847, 4.071, 7.077):
        for x in (0.973, w - 1.161):
            pane(
                f.at(w, 10.828, pi),
                x,
                z + (0.671 if z < 1 else 0.141),
                1.026,
                1.671,
                COPING,
                0.5,
                True,
            )
    for x in (0.871, w * 0.52, w - 0.87):
        pane(f.at(w, 20.219, pi), x, 1.097, 1.11, 1.526, IRON, 0.5)
    f.b(0.151, 0.216, 3.985, 0.077, 0.121, 5.663, IRON)
    for z in (4.261, 6.437, 8.784):
        f.b(0.151, 0.177, z, 0.109, 0.149, 0.056, STEEL)
    for x in (0.108, w - 0.089):
        f.b(x, 2.113, 0.038, 0.055, 4.358, 3.333, BROWN)
    f.b(w / 2, 0.192, 3.317, w - 0.208, 0.538, 0.738, IRON)


def signs(f, w, k):
    colour = (BLACK, BLUE, BLACK)[k - 1]
    f.b(w / 2, -0.224, 3.063, w - 0.217, 0.124, 0.989, colour)
    for z in (3.092, 4.001):
        f.wall(w / 2, -0.299, z, w - 0.276, 0.027, WHITE if k == 2 else STEEL)
    if k == 1:
        f.sign("MEATY BUNS", w / 2, -0.298, 3.435, 4.473, 0.433, 108, 0.202)
        f.sign("BURGERS  STEAKS  SHAKES", w / 2, -0.301, 3.203, 3.678, 0.127, 108)
        f.plate(
            (0.162, -0.23, 3.057),
            (w - 0.162, -0.23, 3.057),
            (w - 0.162, -1.146, 2.622),
            (0.162, -1.146, 2.622),
            108,
        )
        f.wall(w / 2, -1.146, 2.423, w - 0.324, 0.199, 108)
        f.sign("MEATY BUNS", w / 2, -1.156, 2.472, 1.391, 0.092, BLACK)
        for x in (0.226, w - 0.226):
            f.bar((x, -0.228, 2.521), (x, -1.142, 2.607), 0.045, IRON)
    if k == 2:
        f.sign("ATHENA", w / 2, -0.302, 3.494, 2.491, 0.41, WHITE)
        f.sign("GRILL HOUSE", w / 2, -0.302, 3.211, 2.251, 0.169, WHITE)
        for x in (0.876, w - 0.876):
            for z in (3.247, 3.294, 3.739):
                f.wall(x, -0.308, z, 0.8, 0.031, PAINT)
            for i in range(5):
                f.wall(x - 0.314 + 0.157 * i, -0.311, 3.331, 0.045, 0.404, PAINT)
            for side in (-1, 1):
                f.bar(
                    (x, -0.314, 3.913), (x + side * 0.413, -0.314, 3.763), 0.046, PAINT
                )
        for i in range(4):
            f.b(
                w / 2,
                -0.201,
                2.752 + 0.074 * i,
                w - 0.312,
                0.26,
                0.056,
                WHITE if i % 2 else IRON,
            )
    if k == 3:
        f.sign("MEDA", 3.213, -0.304, 3.438, 1.709, 0.377, ALLOY, 0.149)
        f.sign("BARBERS", 3.213, -0.305, 3.201, 1.38, 0.148, WHITE)
        f.wall(1.053, -0.304, 3.126, 1.87, 0.829, IRON)
        f.sign("BAR", 1.044, -0.318, 3.703, 0.612, 0.149, WHITE)
        f.sign("GUCCI", 1.047, -0.318, 3.407, 1.317, 0.254, WHITE)
        f.sign("TAALAYA", 1.045, -0.318, 3.211, 1.303, 0.111, WHITE)
        for j in range(19):
            f.b(1.149, -0.166, 0.276 + 0.141 * j, 1.574, 0.097, 0.132, IRON)
        f.b(2.146, -0.119, 0.117, 0.254, 0.257, 2.945, BLACK)
        f.b(3.542, -0.344, 2.719, 2.53, 0.638, 0.27, BLACK)
        f.sign("MEDA BARBERS", 3.486, -0.673, 2.787, 1.818, 0.108, WHITE)
        g = f.at(4.385, 1.956)
        for z in (0.827, 1.08, 1.387):
            g.b(0, 0, z, 1.072, 0.168, 0.033, IRON)
            for i in range(5):
                g.b(
                    -0.392 + 0.18 * i,
                    0,
                    z + 0.04,
                    0.1,
                    0.124,
                    0.163,
                    (NAVY, BRICK, WHITE)[i % 3],
                )


def run():
    records = {u: p[0] for u, p, *_ in data()["buildings"] if u in EXCLUDE}
    assert set(records) == EXCLUDE
    for u, f, w in [(SALON, S, W), (BURGER, M, V), (ATHENA, A, U), (BARBER, B, T)]:
        assert (
            dist(f.p(0, 0, 0)[:2], records[u][0]) < 0.002
            and dist(f.p(w, 0, 0)[:2], records[u][1]) < 0.002
        )
    salon()
    for i, (f, w) in enumerate(((M, V), (A, U), (B, T)), 1):
        mansard(f, w, i)
        room(f, w, 4.234, 0.003, i)
        signs(f, w, i)
