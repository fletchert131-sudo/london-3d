"""Two sites in Brockwell Park. The long axes follow the mapped buildings."""

from math import atan2, cos, hypot, pi, sin

from bridges import taper, tube
from fulham import Frame
from mesh import prism, quad, tri

LIDO = Frame(-1523.41, -6330.3, -0.457, 52800)
HALL = Frame(-1491.93, -6772.88, 0.723, 52900)
EXCLUDE = {4643195, 229259441, 229259648, 5012632, 545290254}
SITE = [
    (-46.7, -35.8),
    (45.9, -35.8),
    (45.7, 15.6),
    (44.8, 24.2),
    (43.3, 28),
    (36.5, 33.5),
    (7, 34.7),
    (7, 35.7),
    (-7.7, 35.5),
    (-36.5, 34.1),
    (-42, 30.1),
    (-45, 24),
    (-45.4, 16.3),
]
CLEARANCE = LIDO.outline(SITE).union(HALL.outline([(-44, -11), (19, -13), (19, 12), (-44, 11)]))
CAMERAS = [
    LIDO.view("Brockwell Lido", (-41, 53, 62), (0, -3, 0), 53),
    LIDO.view("Lido clock", (-17, 14.9, 1.92), (0, -18, 1.9), 39),
    LIDO.view("Poolside café", (28, -15, 2.32), (0, 28, 1.94), 37),
    LIDO.view("The changing rooms", (30, 11.7, 1.8), (37, -6, 1.91), 47),
    HALL.view("Brockwell Hall", (22, 27, 3.1), (4, 3, 5.48), 43),
    HALL.view("Glassmakers Café", (-10, -23, 3.66), (1, -4, 5), 47),
    HALL.view("The stables", (-24.91, 4.31, 2.31), (-32, -1.45, 3.37), 59),
    HALL.view("The hall and yard", (-39, -39, 32), (-11, 1, 3), 49),
]
BRICK, STOCK, TRIM, SILL, INK, IRON, ZINC, LEAD, GLASS, GREEN, BLUE, LAMP = (
    196,
    197,
    222,
    171,
    178,
    204,
    227,
    175,
    191,
    183,
    185,
    193,
)


def window(f, x, y, z, w, h, cols=4, rows=3, trim=TRIM, colour=INK):
    f.b(x, y, z - 0.089, w + 0.211, 0.135, h + 0.18, trim)
    f.wall(x, y - 0.076, z, w, h, GLASS)
    for j in range(cols + 1):
        f.wall(x - w / 2 + j * w / cols, y - 0.092, z, 0.061 if j in (0, cols) else 0.032, h, colour)
    for j in range(rows + 1):
        f.wall(x, y - 0.099, z + j * h / rows - 0.022, w, 0.043, colour)
    f.b(x, y - 0.093, z - 0.11, w + 0.221, 0.171, 0.091, trim)


def pavilion(f, width, d, z):
    f.b(0, d * 0.5, 0.145, width, d, z - 0.145, BRICK)
    f.b(0, d * 0.5, 0.17, width + 0.05, d + 0.07, 0.321, TRIM)
    f.b(0, d * 0.5, z - 0.37, width + 0.121, d + 0.141, 0.13, TRIM)
    f.b(0, d * 0.5, z - 0.097, width + 0.144, d + 0.158, 0.179, TRIM)
    f.flat(0, d * 0.5, z + 0.096, width - 0.285, d - 0.24, 175)


def roof(f, w, d, z, rise):
    a = w * 0.5 + 0.174
    b = d * 0.5 + 0.168
    r = max(0.218, a - b * 0.852)
    f.b(0, 0, z - 0.16, w + 0.222, d + 0.229, 0.16, IRON)
    for s in (-1, 1):
        f.plate((-a, s * b, z), (a, s * b, z), (r, 0, z + rise), (-r, 0, z + rise), LEAD)
        tri(f.p(s * a, b, z), f.p(s * a, -b, z), f.p(s * r, 0, z + rise), LEAD, f.k)
        for t in (-1, 1):
            f.bar((s * a, t * b, z), (s * r, 0, z + rise), 0.111, IRON)
    f.bar((-r, 0, z + rise), (r, 0, z + rise), 0.123, IRON)


def ringed(f, x, y, z, r, t, material, start=0, finish=2 * pi, n=28):
    for j in range(n):
        a = start + (finish - start) * j / n
        b = a + (finish - start) / n
        f.plate(
            (x + r * cos(a), y, z + r * sin(a)),
            (x + r * cos(b), y, z + r * sin(b)),
            (x + (r - t) * cos(b), y, z + (r - t) * sin(b)),
            (x + (r - t) * cos(a), y, z + (r - t) * sin(a)),
            material,
        )


def sash(f, x, z, w, h, fan=False, door=False):
    f.b(x, -0.057, z - 0.096, w + 0.132, 0.112, h + 0.251, INK)
    f.wall(x, -0.128, z, w - 0.069, h, 207)
    for i in range(5):
        f.wall(x + w * (i * 0.25 - 0.5), -0.153, z, 0.046 if i % 2 else 0.081, h, GREEN)
    for j in range(7):
        f.wall(x, -0.161, z + h * j / 6 - 0.025, w, 0.069 if j % 3 == 0 else 0.034, GREEN)
    f.b(x, -0.103, z - 0.146, w + 0.234, 0.298, 0.149, SILL)
    if fan:
        for j in range(17):
            a, b = j * pi / 17, (j + 1) * pi / 17
            tri(
                f.p(x, -0.062, z + h),
                f.p(x + 0.543 * w * cos(a), -0.062, z + h + 0.543 * w * sin(a)),
                f.p(x + 0.543 * w * cos(b), -0.062, z + h + 0.543 * w * sin(b)),
                182,
                f.k,
            )
            if j % 2:
                f.bar(
                    (x, -0.114, z + h),
                    (x + 0.496 * w * cos(a), -0.114, z + h + 0.496 * w * sin(a)),
                    0.041,
                    SILL,
                )
        ringed(f, x, -0.122, z + h, 0.587 * w, 0.11, SILL, 0, pi)
        f.b(x, -0.173, z + h - 0.006, w + 0.31, 0.151, 0.109, SILL)
    else:
        ringed(f, x, -0.064, z + h - 1.037 * w, 1.196 * w, 0.173, 200, pi * 0.338, pi * 0.662, 12)
    if door:
        f.b(x, -0.173, z, w, 0.061, h * 0.208, GREEN)
        for dx in (-0.093, 0.093):
            f.b(x + dx, -0.217, z + 0.9, 0.046, 0.057, 0.212, 177)


def stair(f, n, w, h):
    for i in range(n):
        f.b(0, -0.34 * (i + 0.5), 0.135, w, 0.352, (h - 0.135) * (1 - i / n), 172)
    for s in (-1, 1):
        v = (w * 0.5 + 0.134) * s
        f.bar((v, 0, h), (v, -n * 0.34, 0.27), 0.254, SILL)
        f.bar((v, 0, h + 1.01), (v, -n * 0.34, 1.28), 0.054, GREEN)
        for j in range(4):
            t = j / 3
            f.b(v, -n * 0.34 * t, h + (0.27 - h) * t, 0.052, 0.056, 1.04, GREEN)


def stack(f, x, y, z, h, n):
    f.b(x, y, z, n * 0.413, 0.781, h, 200)
    f.b(x, y, z + h - 0.11, n * 0.413 + 0.114, 0.919, 0.146, 172)
    for j in range(n):
        u = x + (j - (n - 1) * 0.5) * 0.397
        tube(f, u, y, z + h, 0.15, 0.255, 182, 9)
        tube(f, u, y, z + h + 0.239, 0.176, 0.061, 171, 9)
        tube(f, u, y, z + h + 0.291, 0.119, 0.02, INK, 9)


def portico(f):
    f.b(0, -1.34, 0.133, 5.78, 2.76, 1.14, 171)
    stair(f.at(0, -2.72), 6, 5.54, 1.298)
    f.b(0, -0.115, 1.27, 2.33, 0.29, 3.938, 171)
    f.b(0, -0.314, 1.29, 1.89, 0.156, 3.39, 183)
    for s in (-1, 1):
        for j in range(3):
            f.b(0.453 * s, -0.398, 1.509 + j * 0.994, 0.65, 0.052, 0.76, 181)
            f.b(0.453 * s, -0.439, 1.555 + j * 0.994, 0.549, 0.047, 0.663, GREEN)
        tube(f, 0.121 * s, -0.462, 2.35, 0.068, 0.075, 177, 9)
        for i in range(8):
            f.b(s * 1.922, -0.092, 1.281 + i * 0.553, 1.52, 0.212, 0.535, 172)
    for x in (-2.19, -1.41, 1.41, 2.19):
        f.b(x, -2.22, 1.278, 0.682, 0.692, 0.156, 171)
        tube(f, x, -2.22, 1.42, 0.319, 0.135, SILL, 16)
        taper(f, x, -2.22, 1.536, 5.243, 0.272, 0.216, 171, 20)
        for i in range(16):
            a = i * pi / 8
            f.bar(
                (x + 0.273 * cos(a), -2.22 + 0.273 * sin(a), 1.569),
                (x + 0.216 * cos(a), -2.22 + 0.216 * sin(a), 5.191),
                0.033,
                182,
            )
        tube(f, x, -2.22, 5.213, 0.279, 0.139, SILL, 16)
        f.b(x, -2.22, 5.347, 0.642, 0.586, 0.17, 171)
        for s in (-1, 1):
            ringed(f, x + s * 0.234, -2.531, 5.349, 0.124, 0.056, 172, n=14)
    for z, w, d, t in [
        (5.442, 5.61, 2.78, 0.171),
        (5.599, 5.41, 2.69, 0.48),
        (6.053, 5.89, 2.874, 0.197),
        (6.246, 5.63, 2.836, 0.134),
    ]:
        f.b(0, -d * 0.5, z, w, d, t, SILL)
    for g, w in [
        (f.at(0, -2.662), 5.42),
        (f.at(-2.625, -1.36, -pi / 2), 2.642),
        (f.at(2.625, -1.36, pi / 2), 2.642),
    ]:
        g.b(0, 0, 7.097, w, 0.241, 0.111, SILL)
        n = round(w / 0.288)
        for j in range(n + 1):
            x = (j - n / 2) * w / n
            if j in (0, n):
                g.b(x, 0, 6.333, 0.273, 0.272, 0.867, SILL)
            else:
                taper(g, x, 0, 6.364, 6.64, 0.076, 0.115, 171, 7)
                taper(g, x, 0, 6.64, 6.947, 0.115, 0.056, 171, 7)
                tube(g, x, 0, 6.94, 0.077, 0.191, 171, 7)


def balcony(f, w):
    for s in (-1, 1):
        f.b(s * w / 2, -1.27, 1.29, 0.107, 0.117, 7.52, GREEN)
        f.b(s * w / 2, -1.27, 4.64, 0.214, 0.196, 0.24, 181)
        f.b(s * w / 2, -1.27, 8.52, 0.232, 0.19, 0.272, 181)
    f.b(0, -1.29, 4.783, w, 0.146, 0.121, GREEN)
    f.b(0, -1.29, 5.704, w, 0.103, 0.078, GREEN)
    for j in range(9):
        x = (j - 4) * w / 9
        f.b(x, -1.29, 4.805, 0.028, 0.036, 0.924, GREEN)
        for z in (4.927, 5.567):
            ringed(f, x, -1.339, z, 0.098, 0.021, GREEN, n=10)
    for z in (4.725, 8.638):
        for j in range(14):
            a, b = w * (j / 14 - 0.5), w * ((j + 1) / 14 - 0.5)
            h = z - 0.31 * (2 * a / w) ** 2
            k = z - 0.31 * (2 * b / w) ** 2
            f.bar((a, -1.264, h), (b, -1.264, k), 0.087, 181)
            if abs(a) > 0.26:
                f.bar((a, -1.265, h), (b, -1.265, z + 0.051), 0.029, GREEN)


def verandah(f):
    # Three-sided iron verandah and the swept lead canopy.
    outline = [(-2.58, 0.11), (-1.28, -1.29), (1.28, -1.29), (2.58, 0.11)]

    def expand(scale, z):
        return [f.p(x * scale, y * scale, z) for x, y in outline]

    def skin(scale, z, scale2, z2, m):
        p, q = expand(scale, z), expand(scale2, z2)
        for j in range(3):
            quad(p[j], p[j + 1], q[j + 1], q[j], m, f.k)

    prism(f.outline(outline), 1.22, 9.56, STOCK, f.k, LEAD)
    prism(f.outline([(x * 1.68, y * 1.68) for x, y in outline]), 4.743, 4.82, IRON, f.k, 175)
    for i in range(3):
        a, b = outline[i]
        x, y = outline[i + 1]
        g = f.at((a + x) / 2, (b + y) / 2, atan2(y - b, x - a))
        sash(g, 0, 1.894, 1.01, 2.187)
        sash(g, 0, 5.593, 1.09, 2.153)
        g = f.at((a + x) * 0.831, (b + y) * 0.831, atan2(y - b, x - a))
        balcony(g.at(0, 1.27), hypot(x - a, y - b) * 1.66)
    for i in range(6):
        a, b = i / 6, (i + 1) / 6
        skin(1.082 + 0.66 * a * a, 9.558 - 0.87 * a, 1.082 + 0.66 * b * b, 9.558 - 0.87 * b, 227)
    skin(1.742, 8.695, 1.742, 8.526, GREEN)


def mansion():
    f = HALL.at(7.45, 0, 0, 1)
    f.b(0, 0, 0.129, 16.31, 13.27, 1.131, 173)
    f.b(0, 0, 1.211, 16.07, 13.022, 9.879, STOCK)
    f.b(0, 0, 1.18, 16.3, 13.307, 0.292, SILL)
    f.b(0, 0, 10.557, 16.611, 13.551, 0.241, SILL)
    f.b(0, 0, 10.767, 16.23, 13.211, 0.492, 171)
    f.b(0, 0, 11.247, 16.42, 13.396, 0.131, 172)
    roof(f, 15.62, 12.527, 11.393, 1.539)
    for s in (-1, 1):
        stack(f, s * 5.97, -0.831, 11.08, 2.706, 5)
        stack(f, s * 5.97, 2.51, 11.08, 2.331, 4)
        for side in (f.at(0, 6.51, pi, 1), f.at(0, -6.51, 0, 2)):
            x = s * 5.37
            side.b(x, -0.181, 1.328, 4.77, 0.441, 9.311, STOCK)
            side.b(x, -0.22, 10.532, 4.923, 0.591, 0.277, 171)
            wing = side.at(x, -0.397)
            sash(wing, 0, 1.754, 1.84, 3.24, True)
            sash(wing, 0, 7.038, 1.465, 2.62)
    g = f.at(0, 6.51, pi, 3)
    portico(g)
    sash(g, 0, 6.382, 1.895, 2.91, True)
    g = f.at(0, -6.52, 0, 4)
    sash(g, 0, 1.551, 2.387, 3.69, True, True)
    sash(g, 0, 6.81, 1.835, 2.715, True)
    for i in range(8):
        tube(g, 0, 0, 0.123, 4.881 - 0.339 * i, 0.149 * (i + 1), 171, 44)
    g = f.at(8.027, 0, pi / 2, 5)
    for x in (-3.96, 0, 3.96):
        sash(g, x, 7.01, 1.479, 2.51)
        sash(g, x, 1.616, 1.786, 3.53, True)
    # Four-bay wing, including the cafe stair at the south-west end.
    g = HALL.at(-8.02, 0, 0, 6)
    g.b(0, 0, 0.126, 15.221, 9.89, 9.44, STOCK)
    roof(g, 15.36, 9.966, 9.586, 1.743)
    stack(g, -6.43, 1.131, 9.45, 2.722, 2)
    stack(g, 5.08, 0, 9.411, 3.181, 4)
    for side in (g.at(0, -4.936), g.at(0, 4.936, pi)):
        for j, x in enumerate((-5.56, -1.47, 2.08, 5.57)):
            if side.c > 0 and j == 3:
                continue
            door = side.c > 0 and not j
            sash(
                side,
                x,
                1.273 if door else 2.17,
                1.73 if not j else 1.286,
                3.32 if door else 2.47,
                False,
                door,
            )
            sash(side, x, 6.113, 1.72 if not j else 1.287, 2.041)
        for x in (-3.24, 7.49):
            side.b(x, -0.145, 1.237, 0.094, 0.082, 8.43, IRON)
    verandah(g.at(5.47, -4.945))
    g.b(-5.56, -6.18, 0.118, 3.26, 2.58, 1.18, 171)
    stair(g.at(-5.56, -7.46), 7, 2.77, 1.302)
    g.b(0, 0, 11.128, 1.528, 1.548, 0.366, GREEN)
    for x in (-0.611, 0.611):
        for y in (-0.622, 0.622):
            g.b(x, y, 11.465, 0.11, 0.099, 1.189, 181)
    g.b(0, 0, 12.633, 1.724, 1.714, 0.167, GREEN)
    for j in range(7):
        a, b = j * pi / 15, (j + 1) * pi / 15
        taper(g, 0, 0, 12.8 + 0.708 * sin(a), 12.8 + 0.708 * sin(b), 0.697 * cos(a), 0.697 * cos(b), 181, 18)
    tube(g, 0, 0, 13.455, 0.041, 0.491, 177, 9)


def stables():
    f = HALL.at(-31.44, -1.21, pi / 2, 15)
    f.b(0, 6.3, 0.12, 22.8, 6.07, 4.45, 200)
    roof(f.at(0, 5.07), 23.64, 8.93, 4.59, 1.63)
    f.b(0, 4.31, 0.13, 5.01, 9.18, 6.633, 200)
    roof(f.at(0, 4.29, pi / 2), 9.5, 5.21, 6.74, 1.02)
    for side in (f.at(0, -0.278), f.at(0, 8.916, pi)):
        side.wall(0, -0.017, 0.166, 3.111, 4.187, STOCK)
        ringed(side, 0, -0.086, 4.274, 1.847, 0.303, 196, 0, pi, 27)
        ringed(side, 0, -0.105, 4.821, 0.592, 0.126, 200)
        sash(side, 0, 1.217, 1.615, 2.063)
        for s in (-1, 1):
            side.b(1.669 * s, -0.071, 0.142, 0.312, 0.127, 4.177, 200)
            side.b(2.042 * s, -0.124, 4.211, 0.983, 0.151, 0.113, 171)
    for s in (-1, 1):
        g = f.at(5.56 * s, 0.62)
        g.b(0, 1.347, 4.242, 6.09, 2.823, 0.276, 171)
        g.b(0, 2.707, 0.131, 6.17, 0.195, 4.146, SILL)
        sash(g.at(0, 2.601), 0, 0.343, 1.339, 2.728, False, True)
        for x in (-2.832, -0.233, 0.233, 2.833):
            tube(g, x, 0, 0.316, 0.147, 3.842, 171, 8)
            g.b(x, 0, 0.13, 0.361, 0.348, 0.25, 173)
            g.b(x, 0, 4.077, 0.369, 0.393, 0.212, SILL)
        g = f.at(10.59 * s, 0)
        g.b(0, 3.953, 0.123, 3.922, 9.66, 4.153, 200)
        roof(g.at(0, 3.952, pi / 2), 9.688, 3.985, 4.34, 1.302)
        sash(g.at(0, -0.879), 0, 1.17, 1.433, 1.938)
        for x in (4.172, 7.711, 10.684):
            sash(f.at(s * x, 9.355, pi), 0, 1.279, 1.57, 2.137)
    # Yard walls connect the stable loggias to round brick returns.
    f = HALL.at(-23.58, 0, 0, 16)
    f.flat(0, 0, 0.17, 15.6, 15.02, 105)
    for s in (-1, 1):
        f.b(0, 7.23 * s, 0.111, 16.22, 0.368, 3.437, 200)
        f.b(0, 7.23 * s, 3.533, 16.33, 0.413, 0.191, 172)
        tube(f, 5.498, s * 5.09, 0.11, 3.126, 3.609, 200, 32)
        tube(f, 5.498, s * 5.09, 3.711, 3.329, 0.433, IRON, 32)
        taper(f, 5.498, s * 5.09, 4.133, 4.663, 3.242, 0.853, LEAD, 32)
        tube(f, 5.498, s * 5.09, 4.662, 0.799, 0.267, IRON, 16)
        taper(f, 5.498, s * 5.09, 4.921, 5.113, 1.123, 0.054, LEAD, 16)
    f = HALL.at(-39.67, -5.22, 0, 17)
    f.b(0, 0, 0.136, 7.921, 7.57, 3.435, STOCK)
    roof(f, 8.029, 7.62, 3.601, 1.41)


def bench(f):
    for i in range(5):
        f.b(0, (i - 2) * 0.104, 0.607, 1.893, 0.089, 0.043, 186)
    for i in range(4):
        f.b(0, 0.245 + i * 0.02, 0.728 + 0.109 * i, 1.894, 0.041, 0.088, 186)
    for s in (-1, 1):
        x = 0.722 * s
        f.b(x, 0, 0.564, 0.061, 0.534, 0.073, INK)
        f.b(x, -0.177, 0.141, 0.079, 0.079, 0.441, IRON)
        f.bar((x, 0.167, 0.143), (x, 0.308, 1.057), 0.076, IRON)


def terraces():
    f = HALL.at(0, 0, 0, 18)
    f.flat(-11, 0, 0.146, 63, 24.17, 105)
    for s in (-1, 1):
        f.flat(8, s * 12.01, 0.153, 16.67, 4.092, 105)
        for j in range(3):
            bench(f.at(18.23, s * (2 + j * 3.172), -pi / 2))
        for x in (-9.48, -6.07, -2.51):
            bench(f.at(x, s * 10.16, pi if s < 0 else 0))
    f.flat(7.64, -16.68, 0.155, 4.07, 7.02, 105)
    f.flat(7.42, 14.74, 0.155, 4.74, 5.39, 105)
    for u in (-1, 1):
        # Raised borders stop short of both approach paths.
        for x, w in ((-4.08, 11.18), (13.566, 5.99)):
            g = f.at(x, 12.55 * u)
            g.b(0, 0, 0.159, w, 1.828, 0.226, 172)
            g.b(0, 0, 0.376, w - 0.219, 1.61, 0.06, 47)
            for j in range(round(w / 0.43) - 1):
                a = 0.43 * (j + 1) - w * 0.5
                for k in (-1, 1):
                    y = 0.328 * k + 0.099 * cos(j)
                    z = 0.483 + 0.102 * sin(j * 4.272)
                    taper(g, a, y, 0.414, z + 0.304, 0.288, 0.093, 48 if j % 4 else 49, 7)
                    for n in range(4):
                        b = pi * n / 2 + 0.073 * j
                        x0, y0 = a + 0.126 * cos(b), y + 0.135 * sin(b)
                        g.bar((a, y, 0.48), (x0, y0, z + 0.39), 0.024, 48)
                        m = (43, 44, 46)[j % 3]
                        g.plate(
                            (x0 - 0.076, y0, z + 0.319),
                            (x0, y0 - 0.066, z + 0.402),
                            (x0 + 0.066, y0, z + 0.329),
                            (x0, y0 + 0.076, z + 0.377),
                            m,
                        )


def run():
    from brixton_beach import run as build_lido

    build_lido()
    mansion()
    stables()
    terraces()
