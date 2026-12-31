"""Rebuilt Battersea A and B. The local y axis runs down the boiler house to the river."""

from math import atan2, cos, pi, sin
from random import Random

from mesh import beam, box, cap, quad, ring, shaft, shell, tri

EXCLUDE = {
    4965216,
    223254725,
    223255111,
    223255300,
    223255478,
    *range(452939926, 452939934),
    765731674,
}
ANGLE = -0.218
C, S = cos(ANGLE), sin(ANGLE)
BRICK, SOOT = 196, 174
STEEL, IRON, ZINC = 228, 178, 227
GLASS, ROOM, METAL, LAMP = 191, 207, 204, 193
IVORY = 222


def pos(x, y, z):
    return (-4170.28 + C * x - S * y, -3133.64 + S * x + C * y, z)


def view(title, eye, target, fov):
    return title, pos(*eye), pos(*target), fov


CAMERAS = [
    view("Battersea Power Station", (114, 254, 30), (-1, 44, 44), 37),
    view("Power Station Park", (-5, 155, 1.87), (0, 78, 39), 66),
    view("North entrance", (14, 108, 1.86), (-2, 80, 10), 53),
    view("Electric Boulevard", (-4, -103, 1.9), (2, -76, 12.2), 65),
    view("The wash towers", (57, 112, 52), (23, 72, 44), 42),
    view("Boiler House Square", (-99, 96, 148), (1, 4, 47), 53),
    view("The Coaling Jetty", (-75, 190, 2.16), (-10, 83, 38), 57),
]


def block(x, y, z, w, d, h, m, k):
    box(*pos(x, y, z), w, d, h, m, k, ANGLE)


class Face:
    """Work in metres right and out from each façade, as seen from the street."""

    def __init__(self, x, y, nx, ny, k):
        self.x, self.y, self.nx, self.ny, self.key = x, y, nx, ny, k
        self.theta = ANGLE + atan2(nx, -ny)

    def p(self, u, v, z):
        return pos(self.x - self.ny * u + self.nx * v, self.y + self.nx * u + self.ny * v, z)

    def slab(self, u, v, z, w, d, h, m):
        box(*self.p(u, v, z), w, d, h, m, self.key, self.theta)

    def panel(self, u, v, z, w, h, m):
        a, b = u - w / 2, u + w / 2
        quad(
            self.p(a, v, z),
            self.p(b, v, z),
            self.p(b, v, z + h),
            self.p(a, v, z + h),
            m,
            self.key,
        )

    def pane(self, u, z, w, h, cols=2, rows=4, m=ROOM, off=0):
        # Thin putty bars sit on the return, clear of the glass at oblique angles.
        self.panel(u, off + 0.018, z, w, h, IRON)
        self.panel(u, off + 0.036, z + 0.083, w - 0.16, h - 0.166, m)
        for i in range(1, cols):
            self.panel(
                u + w * (i / cols - 0.5),
                off + 0.066,
                z + 0.074,
                0.043,
                h - 0.148,
                STEEL,
            )
        for j in range(1, rows):
            self.panel(u, off + 0.078, z + h * j / rows, w - 0.14, 0.05, STEEL)

    def string(self, w):
        self.slab(0, 0.045, 3.30, w, 0.30, 1.31, 182)
        for i in range(round(w * 4)):
            self.panel((i + 0.5) / 4 - w / 2, 0.206, 3.32, 0.055, 1.25, 173)
        self.slab(0, 0.132, 4.59, w, 0.26, 0.081, SOOT)

    def crown(self, w, z):
        self.slab(0, 0.05, z - 1.15, w, 0.24, 1.15, SOOT)
        n = round(w / 0.58)
        for i in range(n):
            u = w * ((i + 0.5) / n - 0.5)
            self.slab(u, 0.19, z - 1.07, 0.274, 0.238, 1.1, BRICK)
        self.slab(0, 0.17, z, w + 0.04, 0.46, 0.122, 175)

    def doors(self, u, w, n):
        self.slab(u, 0.093, 0.12, w + 0.41, 0.31, 3.11, IRON)
        for j in range(n):
            a = u + w * ((j + 0.5) / n - 0.5)
            self.pane(a, 0.19, w / n - 0.04, 2.92, 1, 1, 245, 0.25)
            self.panel(a, 0.35, 2.46, w / n - 0.066, 0.07, METAL)
            self.slab(
                a + (-1 if j % 2 else 1) * (w / n * 0.5 - 0.19),
                0.399,
                0.84,
                0.049,
                0.095,
                0.88,
                227,
            )
            self.slab(a, 0.44, 3.07, 0.52, 0.15, 0.039, LAMP)
        self.slab(u, 0.27, 0.14, w + 0.34, 0.72, 0.045, 175)


def chimney(x, y, k, lift=False):
    a, b, _ = pos(x, y, 0)

    def band(z, r, n=52):
        return ring(a, b, z, r, n)

    def flutes(z, r, depth):
        # Narrow arrises and a shallow scalloped face rather than painted stripes.
        pts = []
        for i in range(52):
            for t, q in ((0, 0), (0.12, 0), (0.29, 0.7), (0.56, 1), (0.83, 0.7)):
                phi = (i + t) * 2 * pi / 52
                pts.append((a + (r - depth * q) * cos(phi), b + (r - depth * q) * sin(phi), z))
        return pts

    shaft(a, b, 49.43, 1.63, 4.79, SOOT, k, 52)
    for i in range(48):
        t = i * pi / 24
        box(a + 4.78 * cos(t), b + 4.78 * sin(t), 50.07, 0.52, 0.26, 0.69, IRON, k, t)
    shaft(a, b, 50.77, 0.22, 5.09, STEEL, k, 52)
    lower = flutes(51, 4.527, 0)
    shell(band(50.96, 4.55, 260), lower, IVORY, k)
    for z, r, depth in [
        (52.1, 4.51, 0),
        (52.26, 4.5, 0.085),
        (94.81, 3.63, 0.07),
        (94.96, 3.625, 0),
    ]:
        upper = flutes(z, r, depth)
        shell(lower, upper, IVORY, k)
        lower = upper
    profile = [
        (94.94, 3.625),
        (96.13, 3.605),
        (96.36, 3.79),
        (96.48, 3.79),
        (96.49, 3.58),
        (98.58, 3.55),
        (98.78, 3.76),
        (98.92, 3.76),
        (98.94, 3.53),
        (101, 3.49),
        (101, 3.22),
        (100.8, 3.17),
        (94.75, 3.17),
    ]
    for j, (z, r) in enumerate(profile[:-1]):
        zz, rr = profile[j + 1]
        shell(band(z, r), band(zz, rr), IVORY if j < 10 else STEEL, k)
    cap([band(94.75, 3.17)], IRON, k)
    if lift:
        shaft(a, b, 100.77, 0.28, 2.85, IRON, k, 32)
        shell(band(101.05, 2.65, 32), band(103.22, 2.65, 32), GLASS, k)
        for i in range(12):
            t = i * pi / 6
            shaft(a + 2.65 * cos(t), b + 2.65 * sin(t), 101, 2.25, 0.069, STEEL, k, 6)
        shaft(a, b, 103.22, 0.16, 2.78, STEEL, k, 32)
        shaft(a, b, 103.37, 0.056, 2.44, 188, k, 32)


def wash(x, y, s, k):
    # Each pair of square shoulders carries comb-like slots under the stepped attic.
    f = Face(x, y + 5.8 * s, 0, s, k)
    block(x, y, 0, 24, 11.6, 44.4, BRICK, k)
    f.string(23.98)
    f.slab(0, 0.224, 4.67, 11.1, 0.51, 43.08, BRICK)
    f.slab(0, 0.327, 4.98, 8.7, 0.53, 44.54, SOOT)
    for i in range(-3, 4):
        u = i * 1.22
        f.slab(u, 0.646, 4.71, 0.959, 0.244, 32.32, BRICK)
        f.slab(u, 0.71, 37, 0.552, 0.44, 12.13, BRICK)
        f.slab(u, 0.688, 44.68, 1.113, 0.284, 1.92, BRICK)
        f.slab(u, 0.60, 49.1, 0.57, 0.31, 0.32, SOOT)
    for side in (-1, 1):
        u = side * 5.42
        f.slab(u, 0.313, 4.4, 1.74, 0.65, 43.64, BRICK)
        f.slab(u, 0.422, 4.41, 0.84, 0.63, 44.59, BRICK)
        f.slab(side * 9.12, 0.217, 4.43, 5.61, 0.46, 32.46, BRICK)
        f.slab(side * 7.33, 0.182, 36.87, 2.1, 0.41, 6.91, BRICK)
        for j in range(4):
            f.slab(side * (8.57 + j * 1.04), 0.217, 36.85, 0.615, 0.50, 6.737, BRICK)
        flank = Face(x + 12 * side, y, side, 0, k)
        flank.slab(0, 0.121, 0.17, 11.57, 0.25, 36.74, BRICK)
        flank.string(11.56)
        for j in range(13):
            flank.slab((j - 6) * 0.91, 0.121, 36.84, 0.53, 0.46, 6.75, BRICK)
        if y > 0:
            f.doors(side * 7.96, 1.65, 1)
    f.doors(0, 5.36, 4)
    for z, w, d, h, m in [
        (43.56, 24.85, 12.5, 0.83, BRICK),
        (44.37, 24.9, 12.55, 0.113, SOOT),
        (44.44, 23.94, 11.98, 2.53, BRICK),
        (46.91, 24.08, 12.18, 0.19, SOOT),
        (47, 21.93, 11.34, 1.51, BRICK),
        (47.41, 13.7, 11.97, 1.53, BRICK),
        (48.89, 12.03, 11.66, 0.91, BRICK),
        (49.79, 10.63, 10.83, 0.314, SOOT),
    ]:
        block(x, y, z, w, d, h, m, k)
    chimney(x, y, k, x < 0 and y > 0)


def entrance(s):
    k = 50300 + (s + 1) // 2
    y = 78.76 if s > 0 else -73.25
    f = Face(0, y, 0, s, k)
    if s > 0:
        block(0, 75.68, 0, 25.12, 6.16, 42.58, BRICK, k)
        block(0, 75.68, 42.58, 25.12, 6.16, 0.151, 175, k)
    f.string(25)
    f.doors(0, 6.56, 4)
    for side in (-1, 1):
        f.doors(side * 8.39, 1.81, 1)
        # Tall blind arches separate the outer lights from the triplets.
        u = side * 5.35
        f.slab(u, 0.12, 4.59, 3.01, 0.28, 24.57, SOOT)
        f.slab(u, 0.179, 4.69, 2.44, 0.21, 24.49, BRICK)
        for j in range(16):

            def arch(i, r, u=u):
                return f.p(u + r * cos(i * pi / 16), 0.301, 29.12 + r * sin(i * pi / 16))

            quad(
                arch(j, 1.22),
                arch(j, 1.5),
                arch(j + 1, 1.5),
                arch(j + 1, 1.22),
                SOOT,
                k,
            )
    for i, u in enumerate([-8.39, -2.45, 0, 2.45, 8.39]):
        for z, h in (
            [
                (4.74, 2.48),
                (8.97, 3.16),
                (13.35, 3.1),
                (17.8, 4.85),
                (24.01, 3.19),
                (28.1, 4.42),
                (33.25, 2.76),
            ]
            if s > 0
            else [(5.96, 21.19), (29.31, 6.39)]
        ):
            wide = z == 24.01 and abs(u) < 4
            if wide and i != 2:
                continue
            w = 6.83 if wide else 1.88
            f.pane(u, z, w, h, 12 if wide else 4, round(h / 0.47), 179)
            for sign in (-1, 1):
                f.slab(u + sign * (w / 2 + 0.08), 0.101, z, 0.167, 0.267, h, BRICK)
            f.slab(u, 0.119, z - 0.152, w + 0.37, 0.367, 0.18, SOOT)
            f.slab(u, 0.097, z + h, w + 0.31, 0.28, 0.144, SOOT)
    f.slab(0, 0.092, 36.99, 25, 0.3, 5.34, SOOT)
    for j in range(32):
        u = (j - 15.5) * 0.778
        f.panel(u, 0.26, 37.18, 0.69, 4.77, 179)
        f.slab(u - 0.33, 0.38, 37, 0.406, 0.387, 5.43, BRICK)
    f.slab(0, 0.151, 42.31, 25.44, 0.93, 0.48, BRICK)
    f.slab(0, 0.162, 42.79, 25.52, 1.02, 0.119, 175)
    top, reach = (9.11, 6.55) if s > 0 else (5.6, 16.23)
    f.slab(0, reach * 0.5, top - 0.61, 25.26, reach, 0.6, STEEL)
    f.slab(0, reach, top - 0.1, 25.38, 0.21, 0.16, 227)
    f.slab(0, reach, top + 0.05, 25.32, 0.082, 0.92, 188)
    f.slab(0, reach, top + 0.95, 25.43, 0.094, 0.083, IRON)
    for i in range(-9, 10):
        f.slab(i * 1.39, reach + 0.054, top, 0.047, 0.14, 1, STEEL)
        f.slab(i * 1.39, reach * 0.5, top - 0.78, 0.13, reach, 0.21, IRON)
        if i % 2:
            f.slab(i * 1.39, reach * 0.65, top - 0.82, 0.085, 2.28, 0.052, LAMP)
    if s < 0:
        # The raised walk across the south forecourt continues over both entrances.
        for sign in (-1, 1):
            f.slab(sign * 18.05, 14.38, 4.98, 11.1, 3.76, 0.62, STEEL)
            f.slab(sign * 18.1, 16.2, 5.57, 11.03, 0.079, 1.03, 188)
            for u in [11.47, 22]:
                f.slab(sign * u, 14.4, 0.12, 0.67, 0.9, 4.96, 173)


def winter_garden(x, y, z, w, d, h, k):
    # A pair of storeys with tall and narrow opening lights, glass spandrels
    # and a continuous steel edge set back from the brick parapet.
    block(x, y, z, w, d, h, STEEL, k)
    for nx, ny in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        f = Face(x + nx * w / 2, y + ny * d / 2, nx, ny, k)
        length = d if nx else w
        n = round(length / 2.65)
        pitch = length / n
        for i in range(n):
            u = (i + 0.5) * pitch - length * 0.5
            f.key = k + (i * 13) % 24
            for r in range(2):
                a = z + h * r / 2
                f.panel(
                    u,
                    0.023,
                    a + 0.11,
                    pitch - 0.053,
                    h / 2 - 0.21,
                    (GLASS, ROOM, GLASS, 201, GLASS, 207, GLASS)[(i + 3 * r) % 7],
                )
                f.panel(u - pitch * 0.16, 0.097, a + 0.071, 0.057, h / 2 - 0.135, IRON)
                f.panel(u - pitch * 0.34, 0.115, a + h * 0.386, pitch * 0.32, 0.047, METAL)
                if i % 3 == r:
                    f.panel(u + 0.13 * pitch, 0.043, a + 0.12, 0.45 * pitch, h * 0.44, 229)
            f.slab(u - pitch / 2, 0.089, z, 0.074, 0.146, h, IRON)
        for j in range(3):
            f.slab(0, 0.095, z + j * h / 2 - 0.054, length + 0.08, 0.23, 0.156, IRON)
    block(x, y, z + h, w - 0.2, d - 0.2, 0.093, 19, k)


def bulb(x, y, z, r, h, k, m):
    x, y, _ = pos(x, y, z)
    low = ring(x, y, z, 0.55 * r, 6)
    mid = ring(x, y, z + 0.52 * h, r, 6)
    top = ring(x, y, z + 0.86 * h, 0.69 * r, 6)
    shell(low, mid, m, k)
    shell(mid, top, m, k)
    for i in range(6):
        tri(top[i - 1], top[i], (x, y, z + h), m, k)


def planter(x, y, z, k, tree=True):
    rng = Random(k + round(73 * x + 424 * y))
    block(x, y, z, 1.68, 1.76, 0.54, 181, k)
    bulb(x, y, z + 0.5, 0.94, 0.93, k, rng.choice((5, 49, 48)))
    if not tree:
        return
    h = rng.uniform(2.18, 3.74)
    beam(pos(x, y, z + 0.46), pos(x, y, z + h * 0.81), 0.106, 69, k)
    for j in range(3):
        t = 2.39 * j + k
        a, b = x + cos(t) * 0.54, y + sin(t) * 0.5
        base = z + h * (0.34 + j * 0.12)
        beam(pos(x, y, base - 0.3), pos(a, b, base + 0.68), 0.067, 69, k)
        bulb(a, b, base + 0.26, 0.78, h * 0.54, k, [48, 5, 49][j])
        for m in range(13):
            u = m * 2.4 + t
            p, q = a + 0.78 * cos(u), b + 0.78 * sin(u)
            tip = base + rng.uniform(0.85, 1.97)
            tri(
                pos(a, b, base + 0.73),
                pos(p - 0.56 * sin(u), q + 0.56 * cos(u), tip),
                pos(p + 0.56 * sin(u), q - 0.56 * cos(u), tip + 0.32),
                41,
                k + m,
            )


def lantern(x, y, z, w, d, k):
    block(x, y, z, w, d, 0.86, METAL, k)
    for s in (-1, 1):

        def roof(u, v, s=s):
            return pos(x + s * u * w * 0.5, y + v * d, z + 0.88 + 0.77 * (1 - u))

        quad(roof(0, -0.5), roof(1, -0.5), roof(1, 0.5), roof(0, 0.5), GLASS, k)
        for j in range(1, 6):
            beam(roof(j / 5, -0.5), roof(j / 5, 0.5), 0.074, STEEL, k)
        for j in range(round(d / 2) + 1):
            v = j / round(d / 2) - 0.5
            beam(roof(0, v), roof(1, v), 0.087, METAL, k)
        tri(
            roof(0, s * 0.5),
            roof(1, s * 0.5),
            roof(-1, s * 0.5)[:2] + (z + 0.88,),
            METAL,
            k,
        )
    block(x, y, z + 1.602, 0.19, d + 0.04, 0.126, ZINC, k)


def green_strip(x, y, z, w, d, n, k):
    block(x, y, z, w, d, 0.21, 194, k)
    for i in range(n):
        a = y + d * ((i + 0.5) / n - 0.5)
        block(
            x,
            a,
            z + 0.2,
            w * (0.61 + 0.063 * sin(i * 2.7)),
            d / n * (0.43 + 0.083 * cos(i * 1.96)),
            0.06,
            (173, 181, 195)[i % 3],
            k,
        )
        block(x, a - d / n * 0.29, z + 0.22, w * 0.77, 0.71, 0.28, STEEL, k)
        block(x, a - d / n * 0.29, z + 0.5, w * 0.75, 0.662, 0.05, 188, k)
        block(x, a + d / n * 0.24, z + 0.23, w, 0.12, 0.42, 182, k)
        for s in (-1, 1):
            block(x + s * w * 0.5, a, z + 0.13, 0.138, d / n, 0.35, 182, k)
    for s in (-1, 1):
        block(x + s * (w * 0.5 + 0.18), y, z + 0.11, 0.04, d, 0.87, 188, k)
        block(x + s * (w * 0.5 + 0.18), y, z + 0.97, 0.08, d, 0.071, STEEL, k)


def boiler_house():
    # The garden is open to the sky between two independent glazed terraces.
    block(1.61, -0.19, 0.02, 61.42, 146.12, 42.35, BRICK, 50310)
    block(1.61, -0.19, 42.37, 61.54, 146.2, 0.331, 182, 50310)
    for s in (-1, 1):
        k = 50315 + s
        x = -29.10 if s < 0 else 32.32
        f = Face(x, -0.19, s, 0, k)
        for i in range(17):
            u = (i - 8) * 8.34
            for q in (-1, 1):
                a = u + q * 1.72
                f.pane(a, 21.71, 2.66, 17.67, 3, 12, (201, 207, 191)[(i + q) % 3])
                for j in range(1, 5):
                    f.panel(a, 0.091, 21.71 + j * 3.53, 2.59, 0.43, STEEL)
                f.slab(a + q * 1.38, 0.149, 21.63, 0.35, 0.42, 17.84, BRICK)
                f.slab(a, 0.156, 39.52, 2.56, 0.356, 0.86, BRICK)
            f.slab(u, 0.21, 21.47, 0.86, 0.54, 18.22, BRICK)
            f.slab(u + 4.17, 0.18, 21.47, 1.81, 0.6, 20.36, BRICK)
            f.slab(u + 4.17, 0.35, 39.68, 0.47, 0.56, 2.61, BRICK)
        f.slab(0, 0.12, 41.94, 146.24, 0.69, 0.37, SOOT)
        # Recessed parapet walk under the outer penthouses.
        winter_garden(1.6 + s * 22.57, -0.45, 42.7, 12.06, 138.9, 7.97, 50340 + s)
        green_strip(1.6 + s * 22.57, -0.45, 50.83, 10.72, 136, 10, k)
        for i in range(19):
            y = (i - 9) * 6.76
            block(1.6 + s * 16.51, y, 42.71, 0.467, 0.78, 7.9, 182, k)
            planter(1.6 + s * (12 + 1.3 * sin(i * 3.31)), y, 42.73, k + i, i % 3 != 1)
            planter(1.6 + s * 12, y + 2.18, 42.73, k + i, False)
        winter_garden(1.6, s * 63.43, 42.71, 32.82, 11.14, 7.36, k)
        green_strip(1.6, s * 63.43, 50.23, 29.1, 8.41, 1, k)
        for j in range(3):
            block(1.6, s * (52.2 - j * 1.17), 42.7, 27, 0.83, 0.038, 173, k)
    for y, d in [(-33.1, 29.3), (18.11, 59.16)]:
        lantern(1.6, y, 42.72, 18.62, d, 50361)
    for i in range(8):
        planter(1.6 + (i - 3.5) * 3.88, -14.93, 42.706, 50362 + i, False)


def switch_house(s):
    k = 50370 + s
    west = s < 0
    x1, x2, y1, y2 = (-79.87, -54.14, -51.64, 61.66) if west else (58.92, 79.16, -61.5, 72.79)
    x, y = (x1 + x2) * 0.5, (y1 + y2) * 0.5
    w, d = x2 - x1, y2 - y1
    block(x, y, 0.013, w, d, 25.2, BRICK, k)
    block(x, y, 25.21, w - 0.24, d - 0.24, 0.33, STEEL, k)
    for nx, ny in [(s, 0), (0, 1), (0, -1)]:
        f = Face(x + nx * w / 2, y + ny * d / 2, nx, ny, k)
        length = d if nx else w
        f.string(length)
        f.crown(length, 25.14)
        n = 20 if west else 23
        windows = (
            [(i - (n - 1) * 0.5) * (length - 8.5) / n for i in range(n)]
            if nx
            else ([-9.72, -7.31, -4.91, 3.36, 8.01] if west else [-6.47, -1.16, 4.91])
        )
        for i, u in enumerate(windows):
            f.key = k + i
            f.pane(
                u,
                7.11,
                1.84,
                15.69,
                4 if nx else 1,
                28 if nx else 11,
                (GLASS, 179, ROOM, 179)[i % 4],
            )
            for j in range(1, 5):
                f.panel(u, 0.096, 6.91 + j * 3.13, 1.78, 0.35, STEEL)
            for sign in (-1, 1):
                f.slab(u + sign * 1.016, 0.094, 7.0, 0.23, 0.305, 15.95, BRICK)
            f.slab(u, 0.126, 6.89, 2.17, 0.32, 0.22, SOOT)
            f.slab(u, 0.097, 22.78, 2.18, 0.19, 0.18, SOOT)
            if nx:
                if i % 6 == 3:
                    f.doors(u, 3.71, 2)
                else:
                    f.pane(u, 0.27, 3.68, 2.81, 3, 1, 245 if i % 3 else GLASS)
                    f.slab(u, 0.19, 3.07, 3.96, 0.46, 0.15, IRON)
                f.panel(u, 0.034, 5.38, 1.88, 1.26, SOOT)
                f.panel(u, 0.048, 5.39, 1.7, 1.15, BRICK)
        if ny:
            f.doors(0, 5.22, 4)
        else:
            for j in range(n // 2):
                u = (j - (n // 2 - 1) * 0.5) * (length - 5) / (n // 2)
                beam(f.p(u, -3, 25.44), f.p(u, 0, 26.62), 0.62, STEEL, k)
    winter_garden(x + s * 1.23, y, 26.18, w - 1.47, d - 6.43, 8.38, 50410 + s)
    block(x, y, 25.42, w - 4.21, d - 11.41, 0.79, GLASS, k)
    green_strip(x - s * 2.25, y, 34.71, w - 9, d - 8.13, 11, k)
    for j in range(14):
        block(
            x + s * (w * 0.5 - 2.74),
            y + (j - 6.5) * (d - 10) / 14,
            34.69,
            1.23,
            3.74,
            0.53,
            175,
            k,
        )


def turbine_hall(s):
    west = s < 0
    k = 50440 + s
    x1, x2 = (-54.14, -29.1) if west else (32.32, 58.92)
    x, w = (x1 + x2) / 2, x2 - x1
    block(x, 0, 0.04, w, 145.88, 20.77, BRICK, k)
    # Switch House West is shorter. Its south stair projects into the return.
    if west:
        block(-59.91, -54.04, 0.014, 11.54, 4.89, 15.36, BRICK, k)
        Face(-59.91, -56.485, 0, -1, k).doors(0, 4.7, 2)
    for sy in (-1, 1):
        if not west and sy < 0:
            block(51.52, -70.72, 0.022, 30.47, 18.38, 20.87, BRICK, k)
            f = Face(51.52, -79.91, 0, -1, k)
            length = 30.45
        else:
            f = Face(x, sy * 72.94, 0, sy, k)
            length = w
        f.string(length)
        f.crown(length, 20.77)
        for j in range(8):
            u = (j - 3.5) * length / 8
            if (west and ((sy > 0 and j > 4) or (sy < 0 and j < 3))) or (
                not west and sy > 0 and (j == 0 or j == 7)
            ):
                continue
            for row in range(4):
                if west and sy > 0 and j == 2 and row < 3:
                    continue
                f.pane(u, 5.66 + row * 3.59, 1.56, 1.27 if row == 3 else 1.93, 3, 4, 179)
        f.doors(0, 4.8, 3)
        if west:
            flank = Face(-54.14, sy * (67.27 if sy > 0 else 64.68), -1, 0, k)
            for j in range(-1, 2):
                flank.pane(j * 2.54, 5.89, 1.79, 12.33, 3, 18, 179)
            flank.crown(11.2 if sy > 0 else 16.24, 20.77)
    block(x, 0, 20.81, w - 0.18, 145.5, 0.34, 194, k)
    # Narrow roof lights flank the public halls, under the raised garden paths.
    for sg in (-1, 1):
        lantern(x + sg * (w / 2 - 1.52), 0, 21.14, 1.88, 127.13, k)
    for j in range(11):
        y = (j - 5) * 12.18
        a = x + sin(j * 1.73) * 1.22
        block(a, y, 21.15, 8.21, 12, 0.085, 182, k)
        block(a, y, 21.24, 5.68, 9.75, 0.31, 194 if j % 3 else 188, k)
        for q in (-1, 1):
            planter(x + q * (w / 2 - 4.16), y, 21.15, 50457 + j + q)
            planter(x + q * (w / 2 - 4.02), y + 3.6, 21.15, 50457 + j + q, False)
    # East access tower interrupts the roof and stands proud of the northern end.
    if not west:
        block(60.32, 70.71, 0, 10.08, 6.09, 25.41, BRICK, k)
        f = Face(60.32, 73.755, 0, 1, k)
        f.string(10.09)
        for i in range(-2, 3):
            f.pane(i * 1.72, 4.72, 1.07, 13.32, 1, 11, 179)
        f.pane(0, 18.97, 6.5, 3.55, 3, 2, GLASS)
        f.doors(0, 4.58, 3)
        f.crown(10.08, 25.37)


def station():
    boiler_house()
    for s in (-1, 1):
        switch_house(s)
        turbine_hall(s)
        entrance(s)
        for i, x in enumerate([-24.5, 24.5]):
            wash(x, s * 78.42, s, 50305 + s * 2 + i)


def jetty():
    # East and west links land on the two mapped paths through Power Station Park.
    x, y = -34.46, 190.12
    k = 50495
    block(x, y, -0.73, 131.56, 14.1, 0.998, 18, k)
    block(x, y, 0.257, 131.67, 14.18, 0.114, 195, k)
    for j in range(61):
        v = y + (j - 30) * 0.23
        quad(
            pos(x - 65.81, v, 0.379),
            pos(x + 65.81, v, 0.379),
            pos(x + 65.81, v + 0.017, 0.379),
            pos(x - 65.81, v + 0.017, 0.379),
            180,
            k,
        )
    for s in (-1, 1):
        for i in range(6):
            block(x + s * 65.12, y + (i - 2.5) * 2.71, 0.37, 0.095, 0.095, 1.12, STEEL, k)
        for z in [0.46, 0.77, 1.12, 1.47]:
            block(x + s * 65.12, y, z, 0.068, 13.56, 0.068, STEEL, k)
    for i in range(49):
        u = x + (i - 24) * 2.71
        for v in [-6.64, -2.22, 2.22, 6.64]:
            block(u, y + v, -6.14, 0.61, 0.59, 5.49, 18, k)
        block(u, y, -1.04, 0.81, 14.07, 0.58, 173, k)
        for s in (-1, 1):
            block(u, y + s * 6.78, 0.37, 0.064, 0.082, 1.12, STEEL, k)
    for s in (-1, 1):
        block(x, y + s * 6.48, -2.68, 130.71, 0.411, 0.49, 18, k)

    def guard(x, y, w):
        for z, t in [(0.46, 0.081), (0.77, 0.036), (1.12, 0.036), (1.47, 0.073)]:
            block(x, y, z, w, 0.068, t, STEEL, k)

    guard(x, y + 6.78, 130.22)
    for a, b in [(-99.54, -96.52), (-92.11, 7.88), (12.25, 30.65)]:
        guard((a + b) / 2, y - 6.78, b - a)
    for x0 in [-94.34, 10.05]:
        block(x0, 173.92, -0.43, 4.46, 18.76, 0.68, STEEL, k)
        block(x0, 173.92, 0.23, 4.21, 18.76, 0.14, 17, k)
        for s in (-1, 1):
            u = x0 + s * 2.03
            for j in range(8):
                block(u, 164.68 + j * 2.66, 0.368, 0.103, 0.11, 1.18, STEEL, k)
            for z in [0.64, 0.91, 1.18, 1.53]:
                block(u, 173.91, z, 0.08, 18.78, 0.065, STEEL, k)
    for i in range(15):
        u = -88.41 + 6.91 * i
        v = 194.81 if i % 3 else 192.9
        planter(u, v, 0.379, 50507 + i, i % 2 == 0)
        planter(u + 3.74, v, 0.379, 50533 + i, False)
        for j in range(4):
            block(u + 1.91, v - 0.12 * j, 0.828, 2.15, 0.105, 0.083, 181, k)
            block(u + 1.91, v + 0.09, 0.96 + 0.13 * j, 2.15, 0.098, 0.085, 181, k)
        for s in (-1, 1):
            block(u + 1.92 + 0.83 * s, v - 0.18, 0.37, 0.096, 0.49, 0.49, STEEL, k)
        if i % 3 == 1:
            planter(u, 185.14, 0.375, 50551 + i, False)
        if i % 4 == 0:
            block(u, 184.39, 0.37, 0.159, 0.149, 4.39, STEEL, k)
            block(u, 184.8, 4.64, 0.28, 0.98, 0.14, STEEL, k)
            block(u, 185.12, 4.6, 0.22, 0.34, 0.066, LAMP, k)
    # Low timber cabin at the eastern end, OSM leisure=sauna.
    block(20.42, 190.68, 0.37, 9.12, 7.37, 3.41, 180, k)
    block(20.42, 190.68, 3.77, 9.44, 7.64, 0.246, STEEL, k)
    Face(15.86, 190.68, -1, 0, k).pane(0, 0.51, 5.75, 2.81, 5, 1, 245)
    for s in (-1, 1):
        f = Face(20.42, 190.68 + s * 3.685, 0, s, k)
        for j in range(-14, 15):
            f.slab(j * 0.31, 0.045, 0.39, 0.228, 0.138, 3.35, 180)
        f.pane(0, 1.13, 4.94, 1.97, 3, 1, 245, 0.13)


def plaza():
    # Pavement leaves the curved road and both access lanes open.
    for x, y, w, d in [
        (0, 96.45, 58, 24.54),
        (0, 81.58, 24.95, 5.76),
        (0, -92.76, 52.64, 16.86),
        (0, -78.76, 24.93, 11.04),
    ]:
        block(x, y, 0.118, w, d, 0.067, 105, 50576)
        for side in (-1, 1):
            block(x + side * w * 0.39, y, 0.185, 0.18, d, 0.009, 111, 50576)
    for s in (-1, 1):
        for y in [99.7, 105.2]:
            x = s * 21.72
            for j in range(6):
                block(x, y + 0.107 * j, 0.569, 3.71, 0.09, 0.088, 180, 50577)
            for a in [-1.5, 1.5]:
                block(x + a, y + 0.3, 0.163, 0.19, 0.54, 0.451, STEEL, 50577)
        for y in [96.53, 105.35]:
            planter(s * 25.91, y, 0.192, 50564 + round(y - 96), True)
    # Freestanding lamp standards set back from the mapped curved road.
    for s in (-1, 1):
        k = 50580 + s
        for x, y in [(17.73, 93.17), (44.08, 85.87)]:
            a, b, z = pos(s * x, y, 0.14)
            shaft(a, b, z, 2.87, 0.218, STEEL, k, 12)
            shaft(a, b, 2.96, 14.16, 0.143, METAL, k, 12)
            for j in range(5):
                for q in (-1, 1):
                    block(
                        s * x + q * 0.254,
                        y,
                        14.04 + j * 0.66,
                        0.324,
                        0.367,
                        0.28,
                        STEEL,
                        k,
                    )
                    block(
                        s * x + q * 0.254,
                        y - 0.19,
                        14.08 + j * 0.66,
                        0.265,
                        0.056,
                        0.191,
                        LAMP,
                        k,
                    )
        for j in range(3):
            planter(s * (28.91 + j * 4.18), 85.97, 0.15, 50583 + j, True)
        for i in range(5):
            block(s * (3.7 + i * 1.77), 94.52, 0.15, 0.186, 0.19, 0.94, STEEL, k)
            block(s * (3.7 + i * 1.77), 94.52, 0.98, 0.204, 0.202, 0.051, ZINC, k)


def run():
    station()
    jetty()
    plaza()
