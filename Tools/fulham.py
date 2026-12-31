"""Craven Cottage, Stevenage Road. Stadium frames start at the centre spot."""

from math import acos, atan2, cos, pi, sin

from lettering import letters
from mesh import beam, box, cap, quad, shaft, tri
from shapely.geometry import Polygon

EXCLUDE = {
    4380344,
    124582872,
    124582878,
    124582880,
    124582884,
    124582886,
    124582889,
    1312001623,
    1312001629,
    *range(1312001632, 1312001638),
}
BLACK, STEEL, IRON, WHITE, ALLOY, GLASS, LIGHT, RED, STONE = 178, 228, 204, 222, 227, 191, 193, 196, 182


class Frame:
    """Stand coordinates run left to right as seen from the pitch, then away from it."""

    def __init__(self, x, y, a, k):
        self.x, self.y, self.a, self.k = x, y, a, k
        self.c, self.s = cos(a), sin(a)

    def p(self, u, v, z):
        return (self.x + self.c * u - self.s * v, self.y + self.s * u + self.c * v, z)

    def at(self, u, v, turn=0, index=0):
        x, y, _ = self.p(u, v, 0)
        return Frame(x, y, self.a + turn, self.k + index)

    def outline(self, pts):
        return Polygon([self.p(x, y, 0)[:2] for x, y in pts])

    def view(self, title, eye, target, fov):
        return (title, self.p(*eye), self.p(*target), fov)

    def b(self, u, v, z, w, d, h, m):
        box(*self.p(u, v, z), w, d, h, m, self.k, self.a)

    def plate(self, a, b, c, d, m, key=None):
        quad(self.p(*a), self.p(*b), self.p(*c), self.p(*d), m, self.k if key is None else key)

    def flat(self, x, y, z, w, d, m, key=None):
        a, b, u, v = x - w / 2, x + w / 2, y - d / 2, y + d / 2
        self.plate((a, u, z), (b, u, z), (b, v, z), (a, v, z), m, key)

    def wall(self, x, y, z, w, h, m):
        a, b = x - w / 2, x + w / 2
        self.plate((a, y, z), (b, y, z), (b, y, z + h), (a, y, z + h), m)

    def bar(self, a, b, t, m):
        beam(self.p(*a), self.p(*b), t, m, self.k)

    def sign(self, name, x, y, z, w, h, m, weight=0.115):
        # lettering.letters expects a depth and leftward pair of axes.
        class Board:
            key = self.k

            def p(_, v, u, h):
                return self.p(-u, v, h)

        letters(Board(), name, y, -x, z, w, h, m, weight=weight)


GROUND = Frame(-9519.67, -3900.57, 0.4135, 51000)
CLEARANCE = GROUND.outline(
    [
        (-53.4, 99.2),
        (62.2, 97.5),
        (61, 58.3),
        (61.2, -55.2),
        (67.2, -58.1),
        (70.6, -94.4),
        (45.6, -96.1),
        (-28.6, -92.7),
        (-64.4, -94.7),
        (-68.6, -60.7),
        (-74.8, -10),
        (-73.8, 26.6),
        (-68.8, 59.9),
    ]
)
CAMERAS = [
    GROUND.view("Craven Cottage", (109, -169, 131), (0, -2, 10), 48),
    GROUND.view("The Riverside Stand", (-213, -76, 8), (-66, 0, 13), 36),
    GROUND.view("The Johnny Haynes Stand", (-37, -32, 5), (45, 2, 8), 42),
    GROUND.view("Hammersmith End", (14, -44, 1.85), (-11, 44, 8), 49),
    GROUND.view("The Cottage", (35, -54, 6), (41, -65.95, 5.6), 45),
    GROUND.view("Stevenage Road", (77, -49, 1.8), (61, -19, 5), 53),
    GROUND.view("Fulham Pier", (-70, -24, 1.95), (-68, 1, 3), 65),
    GROUND.view("The turnstiles", (75, -82, 1.92), (63, -65, 3.3), 52),
]


def arc(f, x, y, z, r, w, start, end, n, m):
    for i in range(n):
        a = start + (end - start) * i / n
        b = start + (end - start) * (i + 1) / n
        if r - w < 0.002:
            tri(
                f.p(x, y, z),
                f.p(x + r * cos(a), y + r * sin(a), z),
                f.p(x + r * cos(b), y + r * sin(b), z),
                m,
                f.k,
            )
            continue
        f.plate(
            (x + (r - w) * cos(a), y + (r - w) * sin(a), z),
            (x + r * cos(a), y + r * sin(a), z),
            (x + r * cos(b), y + r * sin(b), z),
            (x + (r - w) * cos(b), y + (r - w) * sin(b), z),
            m,
        )


def pitch(f, w, d):
    # Playing field, touchline run-offs and sixteen mowing passes.
    f.flat(0, 0, 0.205, w + 6.4, d + 12.4, 194)
    for j in range(16):
        f.flat(0, (j - 7.5) * d / 16, 0.218, w, d / 16, 194, f.k + (j % 2))

    def line(x, y, dx, dy):
        f.flat(x, y, 0.244, dx, dy, 107)

    line(0, 0, w, 0.112)
    arc(f, 0, 0, 0.244, 9.15, 0.115, 0, 2 * pi, 72, 107)
    arc(f, 0, 0, 0.245, 0.146, 0.145, 0, 2 * pi, 18, 107)
    for s in (-1, 1):
        end = d / 2 * s
        line(s * w / 2, 0, 0.112, d)
        line(0, end, w, 0.112)
        for r in (-1, 1):
            x = r * w / 2
            a = atan2(-s, -r)
            arc(f, x, end, 0.244, 1, 0.12, a - pi / 4, a + pi / 4, 9, 107)
            shaft(*f.p(x, end, 0.21), 1.59, 0.029, WHITE, f.k, 6)
            f.plate(
                (x, end, 1.81),
                (x + 0.416, end + 0.071, 1.75),
                (x + 0.346, end + 0.12, 1.51),
                (x, end, 1.54),
                226,
            )
        for width in (5.5, 16.5):
            line(0, end - width * s, 2 * width + 7.32, 0.114)
            for r in (-1, 1):
                line(r * (width + 3.66), end - width * s * 0.5, 0.114, width)
        a = acos(5.5 / 9.15)
        arc(f, 0, end - 11 * s, 0.244, 9.15, 0.115, -s * pi / 2 - a, -s * pi / 2 + a, 26, 107)
        arc(f, 0, end - 11 * s, 0.244, 0.135, 0.134, 0, 2 * pi, 16, 107)
        # Projecting post, crossbar and drooping net. Narrow strips keep the mesh open.
        g = f.at(0, end, 0 if s > 0 else pi)
        g.bar((-3.73, 0, 2.71), (3.73, 0, 2.71), 0.12, WHITE)
        for r in (-1, 1):
            shaft(*g.p(r * 3.72, 0, 0.21), 2.54, 0.06, WHITE, f.k, 10)
            g.bar((r * 3.84, 2.16, 0.2), (r * 3.84, 2.22, 2.74), 0.064, STEEL)
            for i in range(17):
                z = 0.245 + 0.15 * i
                if r > 0:
                    g.wall(0, 2.28 - (z - 0.24) * 0.146, z, 7.42, 0.015, WHITE)
                u = r * 3.72
                g.plate(
                    (u, 0, z),
                    (u, 2.28 - (z - 0.24) * 0.146, z),
                    (u, 2.28 - (z - 0.24) * 0.146, z + 0.015),
                    (u, 0, z + 0.015),
                    WHITE,
                )
            for i in range(14):
                v = i * 0.147
                g.plate(
                    (r * 3.72, v, 0.235),
                    (r * 3.72, v + 0.016, 0.235),
                    (r * 3.72, v + 0.016, 2.65),
                    (r * 3.72, v, 2.65),
                    WHITE,
                )
        for i in range(49):
            u = (i - 24) * 0.155
            g.plate(
                (u, 2.28, 0.235), (u + 0.016, 2.28, 0.235), (u + 0.016, 1.93, 2.65), (u, 1.93, 2.65), WHITE
            )
            g.flat(u, 0.96, 2.65, 0.016, 1.93, WHITE)
        for j in range(13):
            g.flat(0, (j + 0.5) * 0.148, 2.65, 7.44, 0.014, WHITE)


def terraces(
    f,
    v,
    z,
    length,
    rows,
    depth,
    rise,
    sections,
    colour=BLACK,
    pattern=None,
    spacing=0.54,
    aisle=1.18,
    nosings=WHITE,
):
    """Raked terraces. Every row has its own riser, tread, open aisles and folded seat backs."""
    width = length / sections
    count = round((width - aisle) / spacing)
    pitch = (width - aisle) / count
    for j in range(rows):
        y = v + depth * j
        h = z + j * rise
        f.wall(0, y, h - rise, length, rise, IRON)
        f.flat(0, y + depth / 2, h, length, depth, STEEL)
        for i in range(sections):
            u = (i + 0.5 - sections * 0.5) * width
            f.flat(u, y + depth * 0.55, h + 0.245, width - aisle, depth * 0.47, colour)
            for col in range(count):
                mid = u + (col + 0.5 - count / 2) * pitch
                a = mid - pitch * 0.448
                b = mid + pitch * 0.448
                m = WHITE if pattern and pattern(mid, j) else colour
                f.plate(
                    (a, y + 0.365, h + 0.041),
                    (b, y + 0.365, h + 0.041),
                    (b - 0.021, y + 0.503, h + 0.583),
                    (a + 0.021, y + 0.503, h + 0.583),
                    m,
                )
            if i:
                x = u - width / 2
                f.flat(x, y + depth * 0.5, h + 0.019, aisle, depth + 0.02, 182)
                f.wall(x, y - 0.012, h - rise, aisle, rise + 0.02, 182)
                if nosings != WHITE:
                    f.wall(x, y - 0.021, h - 0.13, aisle, 0.151, nosings)
                f.flat(x, y + 0.061, h + 0.028, aisle, 0.116, nosings)
    top = z + (rows - 1) * rise
    for s in (-1, 1):
        x = s * length / 2
        tri(
            f.p(x, v, z - rise), f.p(x, v + depth * rows, z - rise), f.p(x, v + depth * rows, top), STEEL, f.k
        )
        f.bar((x, v, z + 0.85), (x, v + depth * rows, top + 0.97), 0.082, ALLOY)
        for i in range(0, rows, 3):
            h = z + i * rise
            f.bar((x, v + i * depth, h - 0.33), (x, v + i * depth, h + 1.08), 0.053, ALLOY)
    f.wall(0, v + rows * depth, 0.17, length, top - 0.15, IRON)


def screen(f, x, y, z, w, h):
    f.b(x, y, z, w, 0.51, h, IRON)
    f.wall(x, y - 0.26, z + 0.139, w - 0.31, h - 0.275, 185)
    f.sign("FULHAM", x, y - 0.31, z + 0.4 * h, w * 0.7, h * 0.25, WHITE)


def floodlight(f, u, v, h):
    shaft(*f.p(u, v, 0.11), h, 0.248, ALLOY, f.k, 12)
    shaft(*f.p(u, v, 0.11), h * 0.23, 0.364, ALLOY, f.k, 12)
    for j in range(4):
        z = h - 2.48 + j * 0.82
        f.b(u, v, z, 8.34, 0.19, 0.104, IRON)
        for i in range(10):
            x = u + (i - 4.5) * 0.814
            f.b(x, v - 0.27, z - 0.24, 0.61, 0.484, 0.61, IRON)
            f.wall(x, v - 0.519, z - 0.183, 0.527, 0.47, LIGHT)


def end_stand(side):
    f = GROUND.at(0, 0, 0 if side > 0 else pi, 10 + side)
    # Blocks of white seats are read from the pitch.
    word = "FULHAM" if side > 0 else "FFC"
    masks = {
        "F": (31, 16, 16, 30, 16, 16, 16),
        "U": (17, 17, 17, 17, 17, 17, 14),
        "L": (16, 16, 16, 16, 16, 16, 31),
        "H": (17, 17, 17, 31, 17, 17, 17),
        "A": (14, 17, 17, 31, 17, 17, 17),
        "M": (17, 27, 21, 21, 17, 17, 17),
        "C": (14, 17, 16, 16, 16, 17, 14),
    }

    def seat(x, j):
        a = round(x / 12 + (len(word) - 1) * 0.5)
        if not 0 <= a < len(word):
            return False
        t = int((x - (a - (len(word) - 1) * 0.5) * 12 + 4.25) / 1.7)
        return 0 <= t <= 4 and 12 <= j <= 25 and masks[word[a]][(25 - j) // 2] & (1 << (4 - t))

    terraces(f, 56.57, 0.72, 72.3, 33, 0.785, 0.346, 6, pattern=seat)
    if side > 0:
        # The older, darker rear extension is unique to the Hammersmith End.
        # Recess the lower wall behind service way 785812852. The upper
        # extension spans the lane and retains its original roof and fascia.
        f.b(0, 86.19, 0.13, 72.8, 9.16, 4.59, STEEL)
        f.b(0, 87.94, 4.71, 72.8, 12.66, 4.54, STEEL)
        for j in range(-7, 8):
            x = j * 4.76
            f.b(x, 90.83, 0.14, 0.21, 0.26, 4.58, IRON)
            f.b(x, 92.49, 4.54, 0.202, 3.48, 0.284, STEEL)
            f.b(x, 92.11, 4.47, 1.32, 0.178, 0.088, 128)
            if j % 3 == 0:
                f.wall(x + 2.39, 90.788, 0.17, 3.88, 3.16, 122)
                for i in range(1, 19):
                    f.wall(x + 2.39, 90.806, 0.17 + i * 0.169, 3.88, 0.03, IRON)
        f.plate((-37, 82.4, 15.28), (37, 82.4, 15.28), (37, 95.44, 10.22), (-37, 95.44, 10.22), 19)
        f.b(0, 94.29, 4.56, 73.86, 0.28, 5.84, ALLOY)
        for i in range(-15, 16):
            x = i * 2.38
            f.b(x, 94.55, 4.49, 0.142, 0.17, 6.0, STEEL)
            f.bar((x, 82.41, 15.34), (x, 95.42, 10.29), 0.084, IRON)
    else:
        f.b(2.71, 86.66, 0.19, 77.71, 11.68, 12.51, STEEL)
        for i in range(15):
            x = -33.71 + i * 5.18
            f.b(x, 92.51, 0.2, 0.24, 0.41, 13.82, ALLOY)
            f.wall(x + 2.56, 92.63, 0.36, 4.62, 3.55, BLACK)
            f.wall(x + 2.56, 92.57, 6.03, 4.93, 6.86, 227)
    a, b = (-46.21, 47.63) if side > 0 else (-35.93, 48.22)
    rear = 85.54 if side > 0 else 92.65
    for u in [a + 0.38, b - 0.38]:
        f.b(u, 80, 0.22, 0.49, 0.47, 15.74, ALLOY)
        f.bar((u, 80, 1.52), (u, 64, 15.2), 0.34, ALLOY)
        f.b(u, 61, 0.12, 0.38, 0.42, 16.42, ALLOY)
    for y, z in [(59.01, 16.64), (rear, 16.27)]:
        f.b((a + b) * 0.5, y, z - 1.62, b - a, 0.255, 1.68, WHITE)
    for j in range(16):
        x = a + (b - a) * j / 15
        f.bar((x, 59.12, 16.57), (x, rear, 16.19), 0.14, ALLOY)
        f.bar((x, 59.12, 14.9), (x, rear, 14.63), 0.15, ALLOY)
        for i in range(9):
            u = 59 + (rear - 59) * i / 9
            v = u + (rear - 59) / 9
            f.bar((x, u, 15.96 if i % 2 else 14.87), (x, v, 14.87 if i % 2 else 15.96), 0.081, ALLOY)
        f.b(x, 59.42, 14.17, 0.66, 0.44, 0.455, IRON)
        f.wall(x, 59.18, 14.21, 0.51, 0.362, LIGHT)
    for r, t, m in [(59, 63.18, 175), (63.18, rear, 222)]:
        f.plate(
            (a, r, 16.65),
            (b, r, 16.65),
            (b, t, 16.25 if t == rear else 16.65),
            (a, t, 16.25 if t == rear else 16.65),
            m,
        )
    for j in range(31):
        x = a + (b - a) * j / 30
        f.bar((x, 63.2, 16.702), (x, rear, 16.302), 0.095, 240)
    for s in (-1, 1):
        if side < 0 and s < 0:
            continue
        screen(f, s * 38.28, 60.94, 9.06, 6.17, 3.2)


def river(x):
    outline = [
        (-95, 64.4),
        (-60.7, 68.6),
        (-45, 71.9),
        (-27.9, 73.7),
        (-10, 74.8),
        (8.3, 74.5),
        (26.6, 73.8),
        (44.6, 71.9),
        (59.9, 68.8),
        (99, 53.4),
    ]
    for j, (u, d) in enumerate(outline[1:]):
        if x <= u:
            a, b = outline[j]
            return b + (x - a) * (d - b) / (u - a)
    return 53.4


def promenade(f):
    for j in range(64):
        u = -94 + 3 * j
        v = u + 3
        a, b = river(u), river(v)
        # The northern turning head lies beside the quay, outside its paving.
        inset = 52.28 if v > 82 else 48
        f.plate((u, inset, 0.231), (u, a, 0.231), (v, b, 0.231), (v, inset, 0.231), 106)
        f.plate((u, a, -6.34), (v, b, -6.34), (v, b, 0.23), (u, a, 0.23), 18)
        f.bar((u, a + 0.05, 0.08), (v, b + 0.05, 0.08), 0.31, 240)
        for q in range(4):
            t = u + q * 0.75
            f.b(t, river(t) + 0.1, -5.99, 0.32, 0.316, 5.94, 173)
            f.b(t, river(t) + 0.17, -1.54, 0.32, 0.35, 1.56, 240)
        for z in (0.33, 0.63, 0.94, 1.37):
            f.bar((u, a - 0.41, z), (v, b - 0.41, z), 0.064, STEEL)
        f.b(u, a - 0.41, 0.21, 0.099, 0.095, 1.2, STEEL)
        if j % 3 == 0:
            f.b(u, a - 0.46, 0.33, 0.063, 0.047, 0.17, LIGHT)
    for i in range(16):
        x = (i - 7.5) * 7.29
        d = river(x)
        for s in (-1, 1):
            f.bar((x + s * 0.34, d - 9.17, 0.23), (x + s * 2.82, d - 3.71, 7.88), 0.58, STEEL)
        f.b(x, d - 10.72, 0, 7.35, 1.72, 8.9, 175)
        f.wall(x, d - 9.84, 0.31, 6.86, 6.91, 245)
        f.wall(x, d - 9.73, 3.66, 6.93, 0.18, IRON)
        for j in range(6):
            u = x + (j - 2.5) * 1.13
            f.b(u, d - 9.69, 0.29, 0.082, 0.177, 6.91, STEEL)
        f.b(x, d - 6.37, 7.91, 7.36, 7.44, 0.43, STEEL)
        for j in range(13):
            u = x + (j - 6) * 0.551
            f.b(u, d - 6.35, 7.72, 0.27, 7.31, 0.211, 195)
            if j in [2, 9]:
                f.b(u, d - 5.31, 7.69, 0.112, 1.41, 0.045, LIGHT)
        f.b(x, d - 8.22, 4.06, 3.1, 3.19, 0.31, STEEL)
        f.b(x, d - 6.68, 4.31, 3.08, 0.11, 1.23, 188)
        side = f.at(x, d - 8.11, pi)
        side.b(0, 0, 2.71, 2.12, 0.14, 0.88, BLACK)
        side.sign("DOOR " + chr(65 + i), 0, -0.088, 3.02, 1.79, 0.23, WHITE)


def river_glass(f, x, y, w, height):
    n = max(4, round(w / 1.46))
    f.b(x, (y + 55) / 2, 8.02, w, y - 55, height * 3 + 0.42, GLASS)
    for i in range(3):
        z = 8.33 + height * i
        f.b(x, (y + 55) / 2, z - 0.26, w + 0.04, y - 54.44, 0.34, STEEL)
        for j in range(n):
            u = x + (j + 0.5 - n * 0.5) * w / n
            f.wall(
                u,
                y + 0.031,
                z + 0.08,
                w / n - 0.071,
                height - 0.23,
                (191, 207, 237, 191, 207)[(j + 2 * i) % 5],
            )
            f.b(u - w / n * 0.5, y + 0.126, z, 0.063, 0.213, height, STEEL)
        f.wall(x, y + 0.287, z + height * 0.76, w, 0.109, IRON)
        if i == 0 or height < 3:
            f.b(x, y + 0.51, z, w, 1.23, 0.166, STEEL)
            f.wall(x, y + 1.08, z + 0.14, w, 1.065, 188)
            f.b(x, y + 1.08, z + 1.19, w, 0.06, 0.077, ALLOY)
    z = 8.31 + height * 3
    f.b(x, (y + 54.6) / 2, z, w + 0.13, y - 54.03, 0.432, 240)
    f.b(x, y + 0.184, z + 0.41, w, 0.081, 1.15, 188)
    f.b(x, y + 0.184, z + 1.54, w, 0.095, 0.075, ALLOY)


def roof_edge(u):
    return 73.21 - 5.65 * (u / 60) ** 2


def river_roof(f):
    # Sixteen tapering trusses. The front light strip and opaque rear curve
    # meet at the edge of the solar array. Radial cuts follow the Thames.
    for j in range(16):
        x = (j - 7.5) * 7.48
        d = roof_edge(x)
        for v in (56.5, d - 5.27):
            f.bar((x, v, 19.65), (x, v + 1.62, 28.41), 0.69, STEEL)
        f.bar((x, 36.1, 29.29), (x, d, 29.91), 0.232, IRON)
        f.bar((x, 36.1, 29.25), (x, 56, 25.18), 0.301, STEEL)
        f.bar((x, 56, 25.18), (x, d, 29.88), 0.273, STEEL)
        for i in range(6):
            a = 36.14 + i * 3.29
            f.bar((x, a, 29.41), (x, a + 3.31, 28.62 - i * 0.67), 0.126, IRON)
        f.b(x, 46.22, 26.49, 0.821, 0.68, 0.34, BLACK)
        f.wall(x, 45.861, 26.47, 0.72, 0.28, LIGHT)
    for i in range(32):
        a, b = (i - 16) * 3.75, (i - 15) * 3.75
        u, v = roof_edge(a), roof_edge(b)
        f.plate((a, 36.08, 29.47), (b, 36.08, 29.47), (b, 49.21, 29.68), (a, 49.21, 29.68), 230)
        f.plate((a, 49.21, 29.68), (b, 49.21, 29.68), (b, v, 30.01), (a, u, 30.01), 241)
        f.plate((a, 49.21, 26.57), (b, 49.21, 26.57), (b, 56, 25.04), (a, 56, 25.04), STEEL)
        for j in range(6):
            p, q = j / 6, (j + 1) / 6
            h = 25.04 + 4.9 * p * p
            g = 25.04 + 4.9 * q * q
            f.plate(
                (a, 56 + (u - 56) * p, h),
                (b, 56 + (v - 56) * p, h),
                (b, 56 + (v - 56) * q, g),
                (a, 56 + (u - 56) * q, g),
                195,
            )
        f.bar((a, u, 29.94), (b, v, 29.94), 0.22, STEEL)
        f.bar((a, 36.08, 29.46), (a, 49.21, 29.69), 0.108, ALLOY)
        for j in range(9):
            if (8 <= i < 24 and 3 <= j <= 6) or (i < 8 and i == j) or (i >= 24 and i == 31 - j):
                continue
            p, q = j / 9 + 0.008, (j + 1) / 9 - 0.008
            f.plate(
                (a + 0.04, 49.24 + (u - 49.35) * p, 29.766 + 0.33 * p),
                (b - 0.04, 49.24 + (v - 49.35) * p, 29.766 + 0.33 * p),
                (b - 0.04, 49.24 + (v - 49.35) * q, 29.766 + 0.33 * q),
                (a + 0.04, 49.24 + (u - 49.35) * q, 29.766 + 0.33 * q),
                185,
            )
    for j in range(7):
        f.b(0, 36.08 + j * 2.18, 29.43 + j * 0.036, 120, 0.146, 0.124, 240)
    for s in (-1, 1):
        x = s * 60
        for v, z, t, h in [
            (36.08, 29.42, 49.21, 26.57),
            (49.21, 26.57, 56, 25.04),
            (56, 25.04, roof_edge(x), 29.9),
        ]:
            f.plate((x, v, z), (x, t, h), (x, t, 30.01), (x, v, 29.86), STEEL)
        f.bar((x, 36.08, 29.48), (x, roof_edge(x), 30), 0.17, IRON)
    for x in (-22.21, -14.81, -7.41, 0, 7.41, 14.81, 22.21):
        f.b(x, 61.3, 29.96, 6.47, 6.41, 0.38, STEEL)
        for i in range(2):
            shaft(*f.p(x - 1.47 + 2.94 * i, 61.3, 30.33), 0.53, 1.18, 175, f.k, 10)
            shaft(*f.p(x - 1.47 + 2.94 * i, 61.3, 30.86), 0.04, 0.97, BLACK, f.k, 10)


def riverside():
    f = GROUND.at(0, 0, pi / 2, 30)
    promenade(f)
    terraces(f, 36, 0.68, 112, 10, 0.756, 0.313, 8)
    terraces(f, 42.88, 5.52, 112, 25, 0.754, 0.486, 8)
    f.b(0, 42.77, 3.64, 112.52, 0.39, 1.74, BLACK)
    f.wall(0, 42.56, 3.98, 112, 0.81, 191)
    f.b(0, 42.9, 5.17, 112.43, 0.77, 0.39, IRON)
    for i in range(8):
        x = (i - 3.5) * 14
        f.b(x, 42.42, 4.29, 2.28, 0.15, 0.306, STEEL)
        f.b(x, 42.31, 4.46, 1.67, 0.09, 0.052, LIGHT)
    f.b(0, 60.83, 0.09, 113.42, 4.84, 20.21, STEEL)
    f.b(0, 61.81, 20.21, 111, 6.09, 3.21, GLASS)
    for i in range(8):
        x = (i - 3.5) * 14.17
        river_glass(f, x, river(x) - 1.91, 14.17, 3.99)
        f.wall(x, 58.34, 17.61, 13.86, 2.48, 237)
        f.b(x, 58.24, 17.52, 14.17, 0.44, 0.33, IRON)
    for s in (-1, 1):
        for j in range(2 if s > 0 else 3):
            a = s * (61.65 + j * 9.88)
            depth = river(a) - 2.12 - j * 1.51
            # Stepped pavilions finish ahead of the public path.
            f.b(a, 54.51, 0.1, 9.87, 10.93, 14.23 - j * 2.42, STEEL)
            river_glass(f, a, max(56.38, depth), 9.84, 2.96 - j * 0.781)
        side = f.at(s * 56.09, 0, s * pi / 2)
        f.b(s * 56.34, 51.16, 3.58, 0.64, 17.57, 16.12, STEEL)
        screen(f, s * 56.25, 48.03, 10.27, 6.74, 3.84)
        for i in range(4):
            side.wall(s * 54, -0.76, 2.43 + 3.46 * i, 7.94, 2.61, GLASS)
    for j in range(16):
        x = (j - 7.5) * 7.48
        f.b(x, 64.78, 19.9, 0.38, 3.88, 3.53, 173)
        f.b(x, 66.58, 23.31, 7.52, 0.382, 0.236, IRON)
        f.bar((x - 1.61, 65.34, 20.1), (x + 1, 66.12, 28.16), 0.39, STEEL)
    # The press position rises out of the centre of the upper tier.
    f.b(0, 58, 15.69, 12.1, 4.64, 3.51, IRON)
    f.wall(0, 55.64, 16.73, 11.63, 1.93, GLASS)
    f.b(0, 55.66, 18.83, 12.82, 1.02, 0.34, ALLOY)
    for j in range(-3, 4):
        f.b(1.51 * j, 55.49, 16.67, 0.106, 0.12, 2.21, ALLOY)
    river_roof(f)


def arch(f, x, y, z, w, h, m):
    # Splayed terracotta arch with a recessed underside and stone keystone.
    units = 23 if z > 5 else 21

    def edge(t, outer, depth):
        step = 0.205 if outer else 0
        return (x + (w / 2 + step) * cos(t), depth, z + (h + step) * sin(t))

    for j in range(units):
        a = j * pi / units
        b = (j + 1) * pi / units
        f.plate(edge(a, 0, y), edge(b, 0, y), (edge(b, 0, y)[0], y, z - 0.072),
                (edge(a, 0, y)[0], y, z - 0.072), m)
        key = j == units // 2
        lip = -0.345 if key else -0.282
        c, d = a + 0.002, b - 0.002
        f.plate(edge(c, 0, lip), edge(d, 0, lip), edge(d, 1, lip), edge(c, 1, lip),
                STONE if key else 174)
        f.plate(edge(c, 0, lip), edge(c, 0, y), edge(d, 0, y), edge(d, 0, lip), RED)
        f.plate(edge(c, 1, lip), edge(c, 1, 0), edge(d, 1, 0), edge(d, 1, lip), RED)


def finial(f, u, w, h):
    f.b(u, 0.18, 10.74, w, 0.621, 1.53, RED)
    for s in (-1, 1):
        prev = u + s * w / 2, 0, 12.18
        for j in range(1, 12):
            t = j / 11
            x = u + s * w * 0.5 * (1 - t)
            z = 12.18 + h * (1 - cos(t * pi / 2)) ** 1.6
            f.plate((prev[0], -0.08, 12), (x, -0.08, 12), (x, -0.08, z), (prev[0], -0.08, prev[2]), RED)
            f.bar(prev, (x, 0, z), 0.43, 173)
            prev = x, 0, z
    f.b(u, -0.22, 10.94, 0.181, 0.24, h + 1.24, 174)
    f.b(u, -0.09, 12.12 + h, 0.48, 0.513, 0.4, 175)
    shaft(*f.p(u, -0.07, 12.51 + h), 0.24, 0.229, STEEL, f.k, 10)


def stevenage():
    from matchday import cartouche, panelled_door, turnstiles

    f = GROUND.at(61.08, 0, pi / 2, 70)
    f.b(0, 1.07, 0.1, 116.84, 2.14, 11.23, RED)
    for z, t, d, m in [
        (0.13, 0.38, 0.21, 173),
        (3.39, 0.23, 0.29, 182),
        (7.85, 0.18, 0.26, 182),
        (10.46, 0.22, 0.32, 182),
        (11.19, 0.19, 0.23, 175),
    ]:
        f.b(0, -0.21, z, 116.88, d, t, m)
    step = 116.76 / 27
    for j in range(-13, 14):
        x = j * step
        for t in [x - step * 0.5] if j < 13 else [x - step * 0.5, x + step * 0.5]:
            f.b(t, -0.134, 0.14, 0.421, 0.472, 11.48, RED)
            for z in [3.38, 7.8, 10.42, 11.48]:
                f.b(t, -0.244, z, 0.641, 0.615, 0.279, 182 if z < 11 else 175)
        f.wall(x, -0.043, 8.48, 3.3, 1.11, 207)
        arch(f, x, -0.06, 9.32, 3.31, 0.502, 179)
        for i in range(-3, 4):
            f.b(x + i * 0.446, -0.179, 8.4, 0.082, 0.12, 1.45 - 0.035 * i * i, WHITE)
        f.b(x, -0.161, 8.29, 3.42, 0.391, 0.17, STONE)
        if j % 3 == 0 and j != 0:
            f.b(x, -0.15, 3.59, 0.124, 0.174, 4.26, STONE)
            cartouche(f.at(x, 0), j > 0)
        else:
            f.b(x, -0.068, 4.44, 3.25, 0.169, 2.94, 182)
            for i in range(3):
                f.wall(x + (i - 1) * 0.98, -0.164, 4.7, 0.782, 2.34, 191 if i == 1 else 207)
                u = x + (i - 1) * 0.98
                f.b(u, -0.213, 4.62, 0.048, 0.102, 2.48, WHITE)
                f.b(u, -0.229, 6.51, 0.806, 0.093, 0.059, WHITE)
                f.b(u, -0.236, 5.73, 0.806, 0.119, 0.084, WHITE)
            for i in range(4):
                f.b(x + (i - 1.5) * 0.98, -0.218, 4.64, 0.167, 0.357, 2.56, STONE)
            f.b(x, -0.21, 7.22, 3.36, 0.45, 0.079, 175)
            for z in (4.48, 7.06):
                f.b(x, -0.175, z, 3.21, 0.41, 0.165, STONE)
        doorway = j % 3 == 0 or abs(j) in [1, 7, 13]
        w = 2.81 if doorway else 2.43
        z = 2.42
        f.wall(
            x, -0.046, 0.204 if doorway else 1.46, w, 2.26 if doorway else 0.991, BLACK if doorway else 179
        )
        arch(f, x, -0.086, z, w, 0.62, 179)
        for i in range(-2, 3):
            f.b(
                x + i * w / 6,
                -0.16,
                z - 0.961 * (not doorway),
                0.064,
                0.114,
                0.55 - 0.066 * i * i + 0.96 * (not doorway),
                WHITE,
            )
        for s in (-1, 1):
            f.b(x + s * (w * 0.5 + 0.09), -0.143, 0.14, 0.19, 0.278, 2.31, RED)
        f.b(x, -0.161, 2.33, w + 0.092, 0.186, 0.148, WHITE)
        if doorway:
            panelled_door(f.at(x, 0), j)
        else:
            f.b(x, -0.15, 1.26, 2.78, 0.376, 0.19, STONE)
            f.wall(x + 0.914, -0.12, 0.209, 0.41, 0.913, IRON)
        if j % 5 == 4:
            shaft(*f.p(x - 1.84, -0.394, 0.25), 10.21, 0.088, STEEL, f.k, 8)
    for x, w, h in [(0, 12.64, 3.54), (-34.56, 8.39, 2.43), (34.56, 8.39, 2.43)]:
        finial(f, x, w, h)
    turnstiles(f)


def haynes():
    f = GROUND.at(0, 0, -pi / 2, 61)
    terraces(f, 38.6, 0.54, 114.5, 10, 0.681, 0.264, 9)
    terraces(f, 45.65, 3.94, 114.5, 18, 0.704, 0.322, 9)
    f.b(0, 45.46, 3.04, 114.7, 0.172, 0.889, 174)
    f.b(0, 45.46, 3.87, 114.7, 0.193, 0.113, WHITE)
    for i in range(10):
        x = (i - 4.5) * 12.68
        shaft(*f.p(x, 45.36, 0.157), 12.38, 0.177, 240, f.k, 9)
        for s in (-1, 1):
            f.bar((x, 45.36, 9.37), (x + 2.6 * s, 45.36, 11.07), 0.144, IRON)
        f.bar((x, 39.94, 10.98), (x, 59.88, 10.98), 0.158, STEEL)
        f.bar((x, 40, 11.12), (x, 51.27, 15.02), 0.169, ALLOY)
        f.bar((x, 51.27, 15.02), (x, 61.09, 11.26), 0.169, ALLOY)
        for j in range(10):
            a = 40 + j * 2
            f.bar((x, a, 11), (x, a + 2, 11 + (1 - abs(j - 4.5) / 5) * 3.5), 0.087, ALLOY)
    for a, b, z, h in [(39.94, 51.27, 11.21, 15.21), (51.27, 61.04, 15.21, 11.36)]:
        f.plate((-58.43, a, z), (58.43, a, z), (58.43, b, h), (-58.43, b, h), 241)
        for j in range(-38, 39):
            f.bar((j * 1.51, a, z + 0.056), (j * 1.51, b, h + 0.056), 0.097, ALLOY)
    for s in (-1, 1):
        x = 58.43 * s
        f.plate((x, 39.94, 10.04), (x, 39.94, 11.21), (x, 51.27, 15.21), (x, 51.27, 8.47), 241)
        f.plate((x, 51.27, 8.47), (x, 51.27, 15.21), (x, 61.04, 11.36), (x, 61.04, 0.19), 241)
        floodlight(f, x + s * 0.84, 55.82, 32.48)
    f.b(0, 39.96, 10.88, 116.89, 0.23, 0.399, WHITE)
    f.b(0, 51.26, 15.16, 116.91, 0.66, 0.285, STEEL)
    f.b(0, 41.27, 11.62, 13.82, 1.26, 1.76, WHITE)
    f.sign("FULHAM FOOTBALL CLUB", 0, 40.59, 11.991, 13.16, 0.982, BLACK, 0.143)
    for s in (-1, 1):
        tri(f.p(0, 40.7, 13.36), f.p(6.87 * s, 40.7, 13.36), f.p(0, 40.7, 17.46), IRON, f.k)
        f.plate((0, 40.7, 17.46), (6.87 * s, 40.7, 13.36), (6.87 * s, 46.25, 13.36), (0, 51, 15.21), 241)
        f.bar((0, 40.6, 17.46), (6.87 * s, 40.6, 13.36), 0.251, WHITE)
        for j in [1, 2]:
            f.bar(((j - 1) * 2.44 * s, 40.6, 13.37), (s * j * 2.44, 40.6, 17.48 - j * 1.45), 0.192, WHITE)
    f.b(0, 40.45, 13.36, 1.4, 0.128, 2.87, WHITE)
    for j, ch in enumerate("FFC"):
        f.sign(ch, 0, 40.36, 15.21 - j * 0.78, 0.686, 0.714, 226, 0.163)
    stevenage()


def cottage():
    # The balcony looks diagonally across the near corner of the pitch.
    f = GROUND.at(46.67, -70.58, pi + 0.918, 83)
    f.b(0, 0.92, 0.09, 15.4, 11.12, 6.51, 198)
    f.b(0, 6.11, 0.04, 15.73, 1.47, 7.31, RED)
    f.b(0, -5.82, 3.14, 15.93, 3.57, 0.362, STEEL)
    f.b(0, -6.04, 6.53, 15.92, 3.61, 0.18, 19)
    for s in (-1, 1):
        f.plate(
            (-8.12, 1, 10.47), (8.12, 1, 10.47), (8.12, 1 + s * 6.86, 6.51), (-8.12, 1 + s * 6.86, 6.51), 19
        )
        tri(f.p(7.87 * s, -5.83, 6.51), f.p(7.87 * s, 1, 10.47), f.p(7.87 * s, 7.83, 6.51), RED, f.k)
        f.b(s * 3.43, -2.27, 7.99, 1.21, 0.99, 2.71, RED)
        f.b(s * 3.43, -2.27, 10.48, 1.35, 1.09, 0.16, 174)
        for j in (-1, 0, 1):
            shaft(*f.p(s * 3.43 + j * 0.377, -2.27, 10.61), 0.461, 0.139, 180, f.k, 8)
        f.bar((0, -7.89, 8.79), (2.26 * s, -7.89, 6.66), 0.168, WHITE)
        f.bar((0, -7.91, 6.66), (1.19 * s, -7.91, 7.72), 0.078, WHITE)
        f.plate((0, -7.87, 8.79), (s * 2.26, -7.87, 6.66), (s * 2.26, -4.71, 7.22), (0, -4.71, 8.82), 19)
    f.b(0, -7.81, 6.64, 0.151, 0.128, 2.16, BLACK)
    f.b(0, -4.89, 0.13, 13.44, 0.754, 2.96, STEEL)
    f.b(0, -4.64, 3.5, 1.54, 0.18, 2.72, WHITE)
    f.wall(0, -4.74, 3.56, 1.13, 2.4, 245)
    for j in range(-3, 4):
        if j:
            f.wall(j * 2.09, -4.68, 4.34, 1.03, 1.85, 179)
            f.b(j * 2.09, -4.72, 4.28, 1.21, 0.31, 0.089, WHITE)
    for x in [-7.64, -4.9, -1.84, 1.84, 4.9, 7.64]:
        shaft(*f.p(x, -7.58, 3.42), 3.27, 0.059, BLACK, f.k, 8)
        for s in (-1, 1):
            f.bar((x, -7.58, 6.12), (x + s * 0.39, -7.58, 6.57), 0.048, BLACK)
    for i in range(23):
        x = (i - 11) * 0.666
        if abs(x) > 1:
            f.b(x, -6.59, 3.81, 0.578, 0.46, 0.109, 180)
            f.b(x, -6.38, 3.82, 0.58, 0.088, 0.459, 180)
        for j in range(8):
            a = j * pi / 4
            b = a + pi / 4
            f.bar(
                (x + 0.331 * cos(a), -7.61, 3.98 + 0.34 * sin(a)),
                (x + 0.331 * cos(b), -7.61, 3.98 + 0.34 * sin(b)),
                0.034,
                WHITE,
            )
    for z in [3.55, 4.38]:
        f.b(0, -7.61, z, 15.84, 0.053, 0.057, WHITE)
    rear = f.at(0, 6.89, pi)
    for j in range(-3, 4):
        rear.wall(j * 2.24, 0, 3.87, 1.24, 2.43, 179)
        rear.b(j * 2.24, -0.16, 3.8, 1.45, 0.24, 0.134, 182)


def perimeter(f, w, d, name, accent):
    # Plain club-coloured pitch boards and the two technical areas.
    for side in (-1, 1):
        for end in [True, False]:
            g = f.at(0, 0, (0 if side == 1 else pi) if end else pi * side / 2, index=87)
            run = w + 5.42 if end else d + 5.41
            v = d / 2 + 4.75 if end else w / 2 + 2.92
            n = 10 if end else 14
            for j in range(n):
                x = (j + 0.5 - n * 0.5) * run / n
                if side < 0 and not end and abs(x) < 16:
                    continue
                g.b(x, v, 0.224, run / n - 0.026, 0.149, 0.826, BLACK)
                g.wall(x, v - 0.081, 0.316, run / n - 0.159, 0.66, accent if j % 3 == 0 else IRON)
                if j % 3 == 1:
                    g.sign(name, x, v - 0.102, 0.448, run / n * 0.69, 0.37, WHITE)
                g.b(x, v, 0.991, run / n, 0.155, 0.034, ALLOY)
        g = f.at(0, 0, -pi / 2, index=91)
        v = w / 2 + 4.53
        g.b(side * 10, v, 0.218, 10.54, 0.631, 0.431, IRON)
        g.b(side * 10, v + 0.424, 1.89, 10.99, 1.44, 0.158, STEEL)
        for j in range(16):
            x = side * (4.99 + j * 0.671)
            g.b(x, v + 0.36, 0.601, 0.601, 0.187, 0.95, accent)
            g.b(x, v, 0.633, 0.64, 0.514, 0.111, accent)
            if j % 5 == 0:
                g.b(x, v + 0.61, 0.31, 0.138, 0.159, 1.61, ALLOY)
        g.flat(side * 10, v - 1.32, 0.268, 10.61, 0.094, 107)


def run():
    # Keep the grass foundation inside the two service roads at the ends.
    turf = [
        (-59, -91.5), (36.5, -91.5), (36.5, -85.37), (59, -85.37),
        (59, 87.12), (49, 90.0), (-47, 90.0), (-47, 81.2),
        (-52.28, 81.2), (-52.28, 91.5), (-59, 91.5),
    ]
    cap([[GROUND.p(x, y, 0.166) for x, y in turf]], 111, GROUND.k)
    pitch(GROUND, 65, 100)
    for s in (-1, 1):
        end_stand(s)
    riverside()
    haynes()
    cottage()
    perimeter(GROUND, 65, 100, "FULHAM", BLACK)
