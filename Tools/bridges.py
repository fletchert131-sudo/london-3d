"""Thames crossings upstream of Westminster. The district owns every mapped deck."""

from math import atan2, cos, hypot, pi, sin

from fulham import Frame
from mesh import ring, shaft, shell, tri

EXCLUDE = set()
GOLD, CREAM, IRON, GREEN, RED, BLUE, STONE, PALE, INK, LIGHT = (
    177,
    222,
    204,
    183,
    184,
    185,
    173,
    240,
    178,
    193,
)
ROSE, ICE, ALLOY, STEEL, WHITE = 238, 227, 227, 228, 222

# Longitudinal axes fitted to the approach roads. Each origin is a deck centre.
ALBERT = Frame(-5708.3, -3074.03, 1.8712, 52400).at(-7.45, 0)
CHELSEA = Frame(-4531.27, -2837.12, 1.68815, 52430).at(7.77, 1.34)
HAMMERSMITH = Frame(-10115.66, -2396.47, 0.9951, 52460).at(-1.51, -0.46)
PUTNEY = Frame(-8919.70, -4791.83, 0.95685, 52490)
VAUXHALL = Frame(-2951.31, -2488.50, 2.5127, 52520).at(0, -1.71)
BATTERSEA = Frame(-6106.72, -3211.98, 2.0847, 52550).at(0, 0.61)
LAMBETH = Frame(-2673.58, -1712.44, 2.9751, 52580).at(0, 0.32)
WEST_LONDON = Frame(-6567.95, -4101.93, 2.6109, 52610).at(0, 0.31)
FULHAM = Frame(-8684.07, -4892.71, 1.2534, 52640).at(0, -0.42)
VICTORIA = Frame(-4363.18, -2831.68, 1.5638, 52670)
WANDSWORTH = Frame(-7175.49, -4999.59, 2.1096, 52700).at(0, -0.34)

CAMERAS = [
    ALBERT.view("Albert Bridge", (-83, -181, 10), (1, 0, 7), 41),
    ALBERT.view("Albert Bridge lanterns", (-98, -1.72, 1.92), (-56, 0.09, 9), 54),
    CHELSEA.view("Chelsea Bridge", (-91, 94, 4), (-17, 0, 5.5), 44),
    HAMMERSMITH.view("Hammersmith Bridge", (101, -66, 7), (42, 0, 7.11), 51),
    BATTERSEA.view("Battersea Bridge", (93, 74, 1.88), (14, 0, 1), 43),
    PUTNEY.view("Putney Bridge", (-96, 71, 3), (-14, 0, 0), 43),
    WANDSWORTH.view("Wandsworth Bridge", (-74, -117, 7), (0, 0, 0), 43),
    FULHAM.view("Fulham Railway Bridge", (62, 72, 7), (-4, 0, 0.07), 46),
    WEST_LONDON.view("Battersea Railway Bridge", (-77, -82, 4), (4, 0, 0), 43),
    VICTORIA.view("Grosvenor Bridge", (83, -105, 15), (2, 0, 0), 43),
    VAUXHALL.view("Vauxhall Bridge", (84, 105, 4.7), (-7, 0, 0), 44),
    LAMBETH.view("Lambeth Bridge", (-71, -104, 6.1), (5, 0, 0.1), 43),
]


def tube(f, x, y, z, r, h, m, n=10):
    shaft(*f.p(x, y, z), h, r, m, f.k, n)


def taper(f, x, y, z, top, r, rt, m, n=10):
    shell(ring(*f.p(x, y, z), r, n), ring(*f.p(x, y, top), rt, n), m, f.k)


def stroke(f, x1, y, z1, x2, z2, t, m):
    # Thin tracery, posts and cable links are planar at this distance.
    dx, dz = x2 - x1, z2 - z1
    norm = 0.5 * t / max(0.0001, (dx * dx + dz * dz) ** 0.5)
    a, b = -dz * norm, dx * norm
    f.plate((x1 + a, y, z1 + b), (x1 - a, y, z1 - b), (x2 - a, y, z2 - b), (x2 + a, y, z2 + b), m)


def edge(f, start, stop, w, m, rail=None, lattice=False):
    n = round((stop - start) / 2.1)
    pitch = (stop - start) / n
    for s in (-1, 1):
        x, d = (start + stop) * 0.5, stop - start
        y = s * w
        f.b(x, y, -1.16, d, 0.42, 1.29, m)
        f.b(x, y + s * 0.19, -1.17, d, 0.16, 0.15, rail or m)
        f.b(x, y, 0.12, d, 0.324, 0.265, rail or m)
        f.b(x, y, 1.18, d, 0.185, 0.129, rail or m)
        f.wall(x, y, 0.49, d, 0.083, m)
        for j in range(n):
            u = start + pitch * j
            f.wall(u, y, 0.19, 0.118, 1.02, m)
            if lattice:
                for sign in (-1, 1):
                    stroke(f, u, y, 0.737 - sign * 0.436, u + pitch, 0.737 + sign * 0.436, 0.078, m)
            else:
                for t in range(1, 6):
                    f.wall(u + pitch * t / 6, y, 0.359, 0.063, 0.833, m)
            if j % 6 == 0:
                f.b(u, y, 0.066, 0.19, 0.223, 1.3, rail or m)


def lamp(f, x, y, kind):
    if kind == "twin":
        f.b(x, y, 0.112, 0.339, 0.33, 6.34, CREAM)
        f.b(x, y, 5.36, 0.682, 0.553, 0.91, BLUE)
        for s in (-1, 1):
            f.bar((x, y, 5.54), (x, y + s * 1.53, 6.14), 0.104, ALLOY)
            f.b(x, y + s * 1.53, 5.52, 0.318, 0.413, 0.444, LIGHT)
            f.b(x, y + s * 1.53, 5.93, 0.379, 0.49, 0.107, IRON)
            f.b(x, y + s * 0.264, 6.31, 0.071, 0.063, 0.727, GOLD)
        f.b(x, y, 6.36, 0.371, 0.114, 0.474, GOLD)
        return
    if kind == "simple":
        f.b(x, y, 0.12, 0.135, 0.122, 5.93, STEEL)
        f.b(x, y * 0.96, 6.04, 0.173, 1.26, 0.132, IRON)
        f.b(x, y * 0.919, 5.944, 0.246, 0.31, 0.11, LIGHT)
        return
    tube(f, x, y, 0.131, 0.174, 1.29, INK, 8)
    tube(f, x, y, 1.37, 0.082, 2.99, IRON, 8)
    f.b(x, y, 3.99, 0.436, 0.456, 0.49, LIGHT)
    f.b(x, y, 4.48, 0.56, 0.552, 0.096, INK)
    taper(f, x, y, 4.57, 4.84, 0.38, 0.044, INK, 6)
    if kind == "cluster":
        f.b(x, y, 3.16, 1.538, 0.123, 0.148, IRON)
        for s in (-1, 1):
            f.b(x + 0.726 * s, y, 3.18, 0.334, 0.341, 0.452, LIGHT)
            f.b(x + 0.726 * s, y, 3.61, 0.43, 0.435, 0.092, INK)
            taper(f, x + 0.726 * s, y, 3.7, 3.91, 0.284, 0.037, IRON, 6)


def chain(f, a, b, y, z0, z1, dip, links, m, width, lights=False, hang=True):
    def h(j):
        t = j / links
        return z0 * (1 - t) + z1 * t - 4 * dip * t * (1 - t)

    for j in range(links):
        x = a + (b - a) * j / links
        u = a + (b - a) * (j + 1) / links
        f.bar((x, y, h(j)), (u, y, h(j + 1)), width, m)
        if j and hang:
            stroke(f, x, y, 1.03, x, h(j), 0.108, PALE if m == RED else m)
            f.b(x, y, h(j) - 0.183, 0.33, 0.326, 0.425, PALE if m == RED else m)
        if lights:
            for t in (0.25, 0.75):
                f.b(x + (u - x) * t, y, h(j) + (h(j + 1) - h(j)) * t + 0.081, 0.089, 0.16, 0.136, LIGHT)


def albert():
    f = ALBERT
    edge(f, -110, 110, 6.27, ROSE, CREAM, True)
    for s in (-1, 1):
        y = s * 6.29
        chain(f, -61.05, 61.05, y, 16.74, 16.74, 12.73, 34, CREAM, 0.163, True)
        for j in (-1, 1):
            x = j * 61.05
            chain(f, x, j * 109.3, y, 16.74, 1.38, 3.37, 15, CREAM, 0.156, True)
            # Four wrought-iron stays on either side of each column.
            for direction in (-1, 1):
                for r in (16.4, 26.1, 36.1, 45.91):
                    f.bar((x, y, 15.3), (x + direction * r, y, 0.37), 0.119, PALE)
            y0 = s * 8.72
            tube(f, x, y0, -6.7, 2.35, 5.91, 18, 18)
            tube(f, x, y0, -1.02, 2.49, 0.89, 173, 18)
            tube(f, x, y0, -0.197, 2.19, 1.29, ICE, 8)
            taper(f, x, y0, 1.07, 2.04, 2.16, 1.39, CREAM, 8)
            taper(f, x, y0, 2.04, 14.51, 1.217, 0.664, ICE, 16)
            for t in range(8):
                a = t * pi / 4
                b, c = cos(a), sin(a)
                f.bar(
                    (x + 1.219 * b, y0 + 1.219 * c, 1.76), (x + 0.72 * b, y0 + 0.72 * c, 14.77), 0.242, CREAM
                )
                f.bar(
                    (x + 0.856 * b, y0 + 0.856 * c, 16.73),
                    (x + 0.856 * b, y0 + 0.856 * c, 18.43),
                    0.121,
                    CREAM,
                )
            for z, r, h, m in [
                (2, 1.46, 0.28, CREAM),
                (5.72, 1.235, 0.226, CREAM),
                (9.91, 1.123, 0.225, CREAM),
                (14.24, 1.19, 0.193, GOLD),
                (14.46, 1.373, 0.458, CREAM),
                (15.67, 1.156, 0.681, ICE),
                (16.32, 1.17, 0.316, CREAM),
                (16.61, 0.677, 1.79, LIGHT),
                (18.43, 1.06, 0.18, CREAM),
            ]:
                tube(f, x, y0, z, r, h, m, 8)
            taper(f, x, y0, 14.85, 15.78, 1.321, 1.153, ICE, 8)
            taper(f, x, y0, 18.56, 19.61, 1.12, 0.19, PALE, 8)
            tube(f, x, y0, 19.48, 0.095, 2.11, GOLD, 8)
            f.bar((x, y0, 16.09), (x, y, 16.75), 0.41, CREAM)
            f.bar((x, y0, 0.07), (x, y, 0.07), 0.858, CREAM)
            # Paired octagonal toll booths and the tie-down outside each footway.
            p = j * 108.58
            tube(f, p, s * 8.244, -0.42, 1.521, 0.75, 18, 8)
            tube(f, p, s * 8.244, 0.31, 1.461, 1.12, CREAM, 8)
            tube(f, p, s * 8.244, 1.421, 1.446, 1.51, 179, 8)
            for t in range(8):
                a = t * pi / 4
                f.b(p + 1.394 * cos(a), s * 8.244 + 1.394 * sin(a), 0.293, 0.15, 0.16, 2.89, CREAM)
            tube(f, p, s * 8.244, 2.93, 1.67, 0.26, CREAM, 8)
            taper(f, p, s * 8.244, 3.19, 3.68, 1.811, 0.081, 175, 8)
        # Central concrete columns added in the early 1970s.
        tube(f, 0, s * 9.034, -6.26, 2.17, 4.82, 18, 18)
        tube(f, 0, s * 9.034, -1.48, 2.58, 1.09, PALE, 18)
        f.b(0, s * 6.72, -1.17, 2.16, 5.13, 0.789, 173)
        for i in range(-5, 6):
            if i not in (-3, 3):
                lamp(f, i * 18.11, y, "single")
        for j in range(103):
            x0 = (j - 51) * 2.113
            for q in range(8):
                a = q * pi / 4
                b = a + pi / 4
                stroke(
                    f,
                    x0 + 0.336 * cos(a),
                    s * 6.374,
                    0.78 + 0.336 * sin(a),
                    x0 + 0.336 * cos(b),
                    0.78 + 0.336 * sin(b),
                    0.059,
                    CREAM,
                )
    for x in (-61.05, 61.05):
        f.b(x, 0, 15.39, 0.659, 17.44, 0.491, CREAM)
        f.b(x, 0, 15.81, 0.71, 17.44, 0.096, LIGHT)
        for i in range(-14, 14):
            a, b = i * 0.542, (i + 1) * 0.542
            z, t = 15.04 - 0.056 * a * a, 15.04 - 0.056 * b * b
            f.bar((x, a, z), (x, b, t), 0.254, CREAM)
            f.bar((x, a, z), (x, b, 15.48), 0.096, PALE)
            f.b(x, a, 15.87, 0.078, 0.083, 0.37 + abs(i) * 0.026, CREAM)
        f.b(x, 0, 15.83, 0.168, 0.162, 1.35, GOLD)


def chelsea():
    f = CHELSEA
    edge(f, -121.67, 106.42, 12.58, BLUE, PALE)
    for s in (-1, 1):
        y = s * 9.04
        chain(f, -53.65, 53.65, y, 14.49, 14.49, 11.29, 24, RED, 0.316, True)
        for sign in (-1, 1):
            x = sign * 53.65
            chain(f, x, sign * 103.44, y, 14.49, 2.11, 2.98, 12, RED, 0.315, True)
            f.b(x, y, -1.28, 2.16, 1.61, 15.11, CREAM)
            f.b(x, y, 13.77, 1.57, 1.49, 0.91, WHITE)
            f.b(x, y, 14.61, 0.65, 1.13, 0.32, RED)
            for d in (-1, 1):
                f.b(x + d * 0.95, y, 1.36, 0.21, 1.81, 11.99, PALE)
            f.b(x, y, 0.17, 2.89, 2.04, 0.754, 173)
            for j in range(7):
                f.b(x, y + s * 0.94, 1.51 + j * 1.67, 1.76, 0.086, 0.055, PALE)
            f.b(sign * 100.5, y, 0.171, 9.72, 1.43, 0.997, 175)
            tri(f.p(sign * 96, y, 1.166), f.p(sign * 104, y, 1.166), f.p(sign * 104, y, 2.76), 175, f.k)
        for i in (-1, 1):
            lamp(f, 101.16 * i, s * 11.56, "twin")
        for i in range(-3, 4):
            lamp(f, 26.68 * i, s * 8.31, "simple")
    for x in (-53.65, 53.65):
        f.b(x, 0, -6.67, 5.99, 25.75, 4.08, 18)
        f.b(x, 0, -2.64, 6.13, 25.95, 0.42, 173)
        for s in (-1, 1):
            f.b(x, s * 9.04, -2.27, 3.28, 4.77, 1.61, PALE)
            for j in (-1, 1):
                f.bar((x, s * 9.04, -2.21), (x + j * 2.36, s * 9.04, -0.57), 0.626, PALE)


def hammersmith():
    f = HAMMERSMITH
    edge(f, -112.42, 112.42, 7.61, GREEN, 181, True)
    for s in (-1, 1):
        y = 5.27 * s
        for h, dip in [(17.42, 14.47), (13.78, 11.72)]:
            chain(f, -64.41, 64.41, y, h, h, dip, 26, GREEN, 0.23, hang=h < 15)
        for sign in (-1, 1):
            x = 64.41 * sign
            for h, dip in [(17.42, 3.17), (13.78, 2.81)]:
                chain(f, x, sign * 106.27, y, h, 3.99, dip, 11, GREEN, 0.285, hang=h < 15)
            f.b(x, y, -6.55, 7.46, 5.18, 4.44, 18)
            f.b(x, y, -2.26, 7.83, 5.51, 1.45, 173)
            f.b(x, y, -0.906, 5.44, 3.49, 12.87, GREEN)
            for a in (-1, 1):
                for b in (-1, 1):
                    f.b(x + 2.51 * a, y + 1.59 * b, 0.232, 0.48, 0.51, 12.65, 181)
                    f.b(x + 2.51 * a, y + 1.59 * b, 11.72, 0.611, 0.677, 1.23, GREEN)
                    f.b(x + 2.51 * a, y + 1.59 * b, 12.96, 0.534, 0.53, 0.257, GOLD)
            for z, h, w, d, m in [
                (1.31, 0.49, 5.78, 3.88, 181),
                (10.93, 0.51, 5.89, 3.93, 181),
                (11.47, 0.119, 6.08, 4.11, GOLD),
                (11.59, 0.51, 6.18, 4.16, GREEN),
                (12.08, 4.51, 5.36, 3.71, GREEN),
                (16.58, 0.41, 5.88, 3.92, 181),
                (16.93, 1.38, 4.78, 3.33, GREEN),
                (18.29, 0.16, 4.99, 3.52, GOLD),
            ]:
                f.b(x, y, z, w, d, h, m)
            for j in range(6):
                t = j / 6
                f.b(x, y, 18.412 + t * 3.11, 4.96 * (1 - 0.87 * t), 3.46 * (1 - 0.87 * t), 0.551, 181)
            tube(f, x, y, 21.44, 0.196, 1.23, GOLD, 8)
            for a in (-1, 1):
                g = f.at(x + a * 2.727, y, a * pi / 2)
                g.b(0, 0.1, 13.66, 1.41, 0.39, 2.39, 181)
                g.wall(0, -0.131, 14.42, 0.641, 0.747, GOLD)
                for j in (-1, 1):
                    g.b(j * 0.593, -0.19, 13.52, 0.111, 0.13, 2.33, GOLD)
            f.b(sign * 108.19, y, 0.113, 6.88, 2.87, 5.31, GREEN)
            f.b(sign * 108.19, y, 5.39, 7.04, 3.14, 0.24, GOLD)
            f.b(sign * 108.19, y, 5.59, 6.82, 3.08, 0.63, 181)
        f.b(0, s * 3.86, 0.12, 222.97, 0.112, 0.16, PALE)
        for i in range(-5, 6):
            if abs(i) != 3:
                lamp(f, i * 18.3, s * 7.39, "single")
    for sign in (-1, 1):
        x = sign * 64.41
        f.b(x, 0, -5.62, 6.83, 12.51, 4.64, 18)
        f.b(x, 0, 11.12, 3.47, 10.53, 1.31, GREEN)
        f.b(x, 0, 12.39, 4.01, 10.84, 0.186, GOLD)
        for j in range(14):
            a = (j - 7) * 0.547
            b = a + 0.547
            z, h = 11.41 - 0.219 * a * a, 11.41 - 0.219 * b * b
            for q in (-1, 1):
                u = x + q * 1.77
                f.bar((u, a, z), (u, b, h), 0.296, GREEN)
                f.bar((u, a, z - 0.116), (u, b, h - 0.116), 0.057, GOLD)
                if abs(a) > 1.29:
                    f.bar((u, a, z), (u, b, 11.31), 0.163, GREEN)


def abutment(f, x, w, m):
    f.b(x, 0, -6.3, 4.77, w * 2, 5.27, 18)
    f.b(x, 0, -2.08, 5.11, w * 2 + 0.16, 1.02, m)
    for s in (-1, 1):
        y = w * s
        tube(f, x, y, -6.28, 2.4, 4.76, 18, 12)
        tube(f, x, y, -2.21, 2.56, 0.465, m, 12)
        tube(f, x, y, -1.8, 2.31, 0.78, m, 12)
        tube(f, x, y, -1.07, 2.417, 0.216, m, 12)


def arches(f, w, extent, spans, colour, outline):
    stone = f is PUTNEY
    trains = f in (VICTORIA, WEST_LONDON)
    edge(f, -extent, extent, w, colour, colour if stone else outline, trains or f is LAMBETH)
    for i, x in enumerate(spans[1:-1]):
        abutment(f, x, w, 173 if trains else 171)
        if trains:
            continue
        for s in (-1, 1):
            y = s * w
            f.b(x, y, -0.86, 3.52, 2.72, 1.23, 171)
            f.b(x, y, 0.32, 2.72, 1.87, 0.876, colour)
            f.b(x, y, 1.19, 2.84, 2.01, 0.176, 171)
            if f is VAUXHALL:
                # The tall stone plinths carry bronze figures on the real bridge.
                f.b(x, y + s * 1.426, -2.58, 1.37, 1.32, 3.37, 173)
                f.b(x, y + s * 1.426, 0.74, 1.49, 1.44, 0.31, 171)
                f.b(x, y + s * 1.424, 1.03, 1.19, 1.13, 0.263, 181)
            if f is LAMBETH:
                f.b(x, y, 1.33, 1.14, 1.28, 1.18, 171)
                taper(f, x, y, 2.51, 5.86, 0.818, 0.393, 171, 8)
                tube(f, x, y, 5.81, 0.514, 0.143, RED, 8)
                tube(f, x, y, 5.94, 0.313, 0.654, LIGHT, 8)
                taper(f, x, y, 6.59, 6.91, 0.447, 0.067, INK, 8)
            else:
                lamp(f, x, y, "simple" if f is VAUXHALL else "cluster")
    for i, a in enumerate(spans[:-1]):
        b = spans[i + 1]
        n = 22

        def height(t):
            return -1.28 - 3.43 * (2 * t - 1) ** 2

        for j in range(n):
            x = a + (b - a) * j / n
            u = a + (b - a) * (j + 1) / n
            z, h = height(j / n), height((j + 1) / n)
            for s in (-1, 1):
                y = s * (w + 0.117)
                f.bar((x, y, z), (u, y, h), 0.581, colour)
                stroke(f, x, y + s * 0.31, z - 0.22, u, h - 0.22, 0.086, outline)
                if stone:
                    f.plate((x, y, z), (u, y, h), (u, y, -1.014), (x, y, -1.014), 171)
                    stroke(f, x, y + s * 0.338, z, u, h, 0.5, 172 if j % 2 else 182)
                elif z < -1.63:
                    stroke(f, x, y, z, x, -1.06, 0.168, colour if trains else 222)
                    stroke(f, x, y, z, u, -1.1, 0.125, colour)
                    if f is BATTERSEA:
                        stroke(f, x, y + s * 0.038, z + 0.23, x, z + 0.46, 0.292, GOLD)
            if stone:
                f.plate((x, -w, z), (x, w, z), (u, w, h), (u, -w, h), 173)
            else:
                count = 9 if f is VICTORIA else 3
                for k in range(count):
                    v = w * (2 * (k + 1) / (count + 1) - 1)
                    f.bar((x, v, z), (u, v, h), 0.507, colour)
        if not trains:
            for s in (-1, 1):
                lamp(f, (a + b) / 2, s * w, "single" if stone or f is BATTERSEA else "simple")


def rail():
    f = FULHAM
    edge(f, -134.8, 134.8, 7.3, 181, IRON, True)
    for x in (-86, -38, 10, 58):
        abutment(f, x, 6.91, 173)
    for y in (-4.12, 4.16):
        f.b(-0.24, y, 0.046, 267, 0.441, 0.482, 181)
        f.b(-0.24, y, 2.477, 267, 0.474, 0.321, 181)
        for j in range(111):
            x = -133.74 + j * 267 / 111
            u = x + 267 / 111
            f.b(x, y, 0.39, 0.181, 0.352, 2.21, 181)
            stroke(f, x, y, 0.387, u, 2.55, 0.218, 181)
            stroke(f, x, y, 2.55, u, 0.387, 0.218, 181)
            if j % 8 == 0:
                f.bar((x, y, 2.39), (x, y * 1.54, 0.11), 0.192, 181)


def wandsworth():
    f = WANDSWORTH
    edge(f, -128, 128, 9.56, STEEL, ALLOY)
    for x in (-49.2, 41.65):
        abutment(f, x, 9.49, 173)
    for s in (-1, 1):
        y = s * 9.56
        for j in range(-5, 6):
            lamp(f, 22.11 * j, y, "simple")
        for i in range(83):
            x = -103 + i * 2.43
            u = x + 2.43

            def level(t):
                return -1.82 - 2.72 * max(0, 1 - min(abs(t - 41.65), abs(t + 49.2)) / 30) ** 2

            z, h = level(x), level(u)
            f.plate((x, y, z), (u, y, h), (u, y, -1.09), (x, y, -1.09), STEEL)
            f.bar((x, y, z), (u, y, h), 0.231, ALLOY)
            f.b(x, y + s * 0.175, z, 0.132, 0.153, 0.052 - z, ALLOY)


def track(f, *points):
    # The rail centrelines follow each mapped way, including the curved Brighton approach.
    for j, (x, y) in enumerate(points[:-1]):
        a, b = points[j + 1]
        width = hypot(a - x, b - y)
        g = f.at((x + a) / 2, (y + b) / 2, atan2(b - y, a - x))
        g.flat(0, 0, 0.134, width, 3.19, 175)
        for i in range(int(width / 0.79)):
            g.flat(-width / 2 + (i + 0.5) * 0.79, 0, 0.151, 0.224, 2.52, INK)
        for s in (-1, 1):
            g.b(0, s * 0.718, 0.153, width, 0.102, 0.093, STEEL)


def tracks():
    for y0, y1 in ((1.54, 2.27), (-2.62, -1.76)):
        track(WEST_LONDON, (-123.2, y0), (120.36, y1))
    track(FULHAM, (-129, 1.7), (117.9, 2.66), (129, 3.22))
    track(FULHAM, (-129, -2.3), (120.48, -0.77), (129, -0.18))
    for y0, y1 in (
        (3.17, 3.05),
        (18.1, 17.4),
        (-16.75, -16.26),
        (-7.6, -7.37),
        (-2.74, -3.51),
        (12.12, 11.72),
        (-12.28, -12.14),
    ):
        track(VICTORIA, (-126.1, y0), (126.3, y1))
    track(VICTORIA, (-126.1, 8), (5.46, 8.84), (126.3, 7.53))
    track(VICTORIA, (-126.24, 22.45), (-26.2, 22.37), (19.51, 22.78), (59.19, 22.69), (126.36, 21.88))


def run():
    albert()
    chelsea()
    hammersmith()
    arches(PUTNEY, 11.5, 115.6, (-107.5, -69.9, -24.9, 24.9, 69.9, 108.2), 171, 172)
    arches(VAUXHALL, 12.1, 131, (-108, -70.35, -21.2, 28.9, 77.5, 119), RED, GOLD)
    arches(BATTERSEA, 6.19, 119.4, (-111, -71.23, -24.3, 29.8, 76.4, 115.6), IRON, GOLD)
    arches(LAMBETH, 9.62, 119, (-119, -77.5, -27.3, 27.5, 77.7, 119), RED, IRON)
    arches(WEST_LONDON, 5.13, 122.8, (-116, -72, -27.6, 18, 67, 115), IRON, 181)
    arches(VICTORIA, 25.26, 126, (-103, -45.4, 11.9, 69.25, 124), CREAM, STEEL)
    rail()
    wandsworth()
    tracks()
