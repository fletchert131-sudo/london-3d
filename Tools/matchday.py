"""The walk along the Johnny Haynes Stand, from the Putney turnstiles north."""

from bisect import bisect_right
from itertools import accumulate
from math import atan2, ceil, cos, dist, pi, sin

from district import data, join, normal
from fulham import BLACK, GROUND, IRON, STEEL, WHITE, Frame
from fulhamstreets import HALF, PAINT, STONE, YELLOW, drain
from mesh import cap, pieces, plan, quad, shaft, tri
from shapely.geometry import LineString, Polygon


class Road:
    """Metres along way 15221138. Positive offsets are on the stadium side."""

    def __init__(self):
        self.axis = next(p for uid, p, *_ in data()["roads"] if uid == 15221138)
        self.at = list(accumulate(map(dist, self.axis, self.axis[1:]), initial=0.0))
        assert len(self.at) == 6 and abs(self.at[1] - 47.44) < 0.01
        normals = list(map(normal, self.axis, self.axis[1:]))
        self.cross = [normals[0], *map(join, normals, normals[1:]), normals[-1]]
        self.angle = [atan2(-a, b) for a, b in normals]

    def index(self, s):
        return min(len(self.angle) - 1, bisect_right(self.at, s) - 1)

    def point(self, s, v, z):
        i = self.index(s)
        t = (s - self.at[i]) / (self.at[i + 1] - self.at[i])
        a, b = self.axis[i : i + 2]
        n, m = self.cross[i : i + 2]
        return (
            (a[0] + v * n[0]) * (1 - t) + (b[0] + v * m[0]) * t,
            (a[1] + v * n[1]) * (1 - t) + (b[1] + v * m[1]) * t,
            z,
        )

    def frame(self, s, v=0):
        a = self.angle[self.index(s)]
        return Frame(*self.point(s, v, 0)[:2], a, 61000 + round(360 * (a % pi) / pi))

    def span(self, a, b):
        points = [a, *(s for s in self.at if a < s < b), b]
        return ((points[i - 1], points[i]) for i in range(1, len(points)))

    def band(self, a, b, v, w, z, m, low=None):
        for x, y in self.span(a, b):
            key = self.frame(x).k
            left = self.point(x, v, z)
            right = self.point(y, v, z)
            quad(left, right, self.point(y, w, z), self.point(x, w, z), m, key)
            if low:
                quad(left, right, self.point(y, v, low), self.point(x, v, low), m, key)


def paint(ends):
    # Reuse the exact vertices of the yellow returns. The opposite sides
    # of the Finlay junction have different tangents on Stevenage Road.
    r = Road()
    for a, b in ((15, 26.4), (54.3, 105.1), (192.5, 202)):
        for v in (0.164, 0.333):
            d = HALF - v
            r.band(a, b, d - 0.044, d + 0.044, 0.155, YELLOW)
        for s in (a, b):
            r.frame(s).flat(0, HALF - 0.25, 0.157, 0.071, 0.373, YELLOW)
    for i, s in enumerate((33.2, 62.8, 122.5, 150.6)):
        f = r.frame(s)
        for j, v in enumerate((0.164, 0.333)):
            d = v - HALF
            lo, hi = ends[2 * i + j]
            quad(
                lo,
                hi,
                r.point(s, d + 0.044, 0.155),
                r.point(s, d - 0.044, 0.155),
                YELLOW,
                f.k,
            )
        f.flat(0, 0.25 - HALF, 0.157, 0.071, 0.373, YELLOW)
    for side, bays in (
        (1, [(26.7, 54), (105.4, 192.2)]),
        (-1, [(11, 32.9), (63.1, 122.2), (150.9, 201.8)]),
    ):
        for a, b in bays:
            for s in (a, b):
                r.frame(s).flat(0, side * (HALF - 0.962), 0.155, 0.081, 1.788, PAINT)
            d = side * (HALF - 1.854)
            n = round((b - a) / 1.22)
            for i in range(n):
                s = a + (i + 0.5) * (b - a) / n
                r.band(s - 0.294, s + 0.294, d - 0.04, d + 0.04, 0.155, PAINT)
    for s, side in (
        (37, 1),
        (83, 1),
        (133, 1),
        (184, 1),
        (29, -1),
        (69, -1),
        (103, -1),
        (163, -1),
    ):
        drain(r.frame(s), 0, side)


def kerbs(r):
    # Leave both the Cottage service spur and the end gates open. Slopes
    # reduce the upstand to one centimetre at pavement crossings.
    for side, runs in (
        (1, [(26, 56), (68, 194)]),
        (-1, [(10, 43.03), (53.47, 131.45), (141.27, 202)]),
    ):
        for a, b in runs:
            n = ceil((b - a) / 0.924)
            step = (b - a) / n
            v = side * (HALF + 0.025)
            for j in range(n):
                x = a + step * j
                h = 0.157 + 0.049 * min(1, min(j, n - 1 - j) / 3)
                r.band(x, x + step - 0.012, v, v + side * 0.193, h, STONE, 0.127)
            r.band(a, b, side * (HALF + 0.225), side * (HALF + 0.418), 0.149, STONE)


def apron(r):
    # Broad paved apron aligned to the stand. Clip the footway to the
    # diagonal delivery route instead of carrying it over the drive.
    drive = next(p for uid, p, *_ in data()["roads"] if uid == 969575645)
    access = LineString(drive).buffer(2.04, cap_style=2, join_style=2)

    def inside(p):
        y = -(p[0] - GROUND.x) * GROUND.s + (p[1] - GROUND.y) * GROUND.c
        return GROUND.p(61.064, y, 0)[:2]

    for s, t in r.span(25.8, 194.2):
        p = r.point(s, HALF + 0.224, 0)[:2]
        q = r.point(t, HALF + 0.224, 0)[:2]
        forecourt = Polygon([p, q, inside(q), inside(p)])
        for slab in pieces(forecourt.difference(access)):
            cap(plan(slab, 0.135), 105, r.frame(s).k)
    # The boundary wall has a different angle to the kerb opposite. Carry
    # the slabs up to it at both ends instead of assuming a fixed width.
    for s, t in r.span(70.5, 113.1):
        p, q = r.point(s, -HALF - 0.23, 0.136), r.point(t, -HALF - 0.23, 0.136)

        def wall(u):
            y = -(u[0] - GROUND.x) * GROUND.s + (u[1] - GROUND.y) * GROUND.c
            return GROUND.p(75.08 + (3.73 - y) * 4.11 / 41.9, y, u[2])

        quad(p, q, wall(q), wall(p), 105, r.frame(s).k)


def lamp(f, twin):
    for z, h, radius in (
        (0.121, 0.204, 0.143),
        (0.312, 1.09, 0.105),
        (1.389, 0.125, 0.113),
        (1.493, 4.63, 0.066),
    ):
        shaft(*f.p(0, 0, z), h, radius, 124, f.k, 10)
    for s in (-1, 1) if twin else (-1,):
        p = (0, 0, 6.08)
        for j in range(1, 8):
            a = j * pi / 14
            q = (0, s * 1.117 * (1 - cos(a)), 6.08 + 1.101 * sin(a))
            f.bar(p, q, 0.057, 124)
            p = q
        g = f.at(0, 1.423 * s)
        g.b(0, 0, 7.097, 0.341, 0.728, 0.119, 118)
        g.b(0, 0, 7.214, 0.232, 0.437, 0.046, 124)
        g.b(0, 0, 7.053, 0.283, 0.626, 0.049, 123)
    parking_plate(f)


def parking_plate(f):
    for z in (2.33, 2.85):
        f.b(0, -0.059, z, 0.201, 0.141, 0.041, STEEL)
    f.b(0, -0.136, 2.154, 0.439, 0.042, 0.856, WHITE)
    f.wall(0, -0.163, 2.743, 0.405, 0.237, 185)
    f.sign("P", -0.099, -0.174, 2.789, 0.109, 0.153, WHITE)
    for j in range(6):
        f.wall(0, -0.165, 2.312 + 0.073 * j, 0.317 - 0.041 * (j % 3), 0.013, BLACK)
    f.wall(0, -0.168, 2.185, 0.381, 0.069, BLACK)


def fittings():
    r = Road()
    gate(GROUND.at(61.44, 84.903, pi / 2), 3.538)
    gate(GROUND.at(66.37, -84.117, pi / 2 + 0.185), 1.823)
    kerbs(r)
    apron(r)
    for s in (49.7, 87.5, 117.4, 148, 181.8):
        lamp(r.frame(s, HALF + 0.576), s < 120)
    for s in (65.4, 99.5, 151.6, 186.8):
        g = r.frame(s, -HALF - 0.549).at(0, 0, pi)
        shaft(*g.p(0, 0, 0.09), 2.929, 0.046, 124, g.k, 8)
        parking_plate(g)
    # Sheffield stands beside the forecourt, clear of the diagonal delivery route.
    for s in (72.1, 73.28, 74.46, 75.64):
        g = r.frame(s, HALF + 2.23)
        for k in (-1, 1):
            g.b(0, k * 0.421, 0.129, 0.048, 0.048, 0.785, IRON)
            g.b(0, k * 0.421, 0.138, 0.112, 0.112, 0.042, STEEL)
            g.bar((0, k * 0.421, 0.913), (0, k * 0.371, 0.978), 0.045, IRON)
        g.b(0, 0, 0.957, 0.047, 0.771, 0.046, IRON)


def cartouche(f, dated):
    # The plasterwork swells out at the sides as a pair of scrolls. Raised
    # letters cast a shadow over the oval rather than sitting on the brick.
    for z in (4.863, 6.567):
        f.b(0, -0.214, z, 0.39, 0.37, 0.099, 182)
    for side in (-1, 1):
        f.b(0, -0.195, 5.689 + 0.766 * side, 0.24, 0.197, 0.144, 182)
        t = (0.02 * side, -0.325, 6.52)
        for x, z in (
            (0.313, 6.479),
            (0.448, 6.36),
            (0.571, 5.986),
            (0.719, 5.792),
            (0.688, 5.719),
            (0.604, 5.806),
            (0.499, 5.269),
            (0.391, 5.098),
            (0.24, 5.021),
        ):
            p = (x * side, -0.325, z)
            f.bar(t, p, 0.097, 182)
            t = p

    def point(t, d, y):
        return (cos(t) * d * 0.532, y, 5.762 + sin(t) * d * 0.727)

    for n in range(32):
        a, b = n * pi / 16, (n + 1) * pi / 16
        f.plate(
            point(a, 1, -0.358),
            point(b, 1, -0.358),
            point(b, 1, 0),
            point(a, 1, 0),
            182,
        )
        f.plate(
            point(a, 1, -0.358),
            point(b, 1, -0.358),
            point(b, 0.892, -0.361),
            point(a, 0.892, -0.361),
            182,
        )
        f.plate(
            point(a, 0.898, -0.327),
            point(b, 0.898, -0.327),
            point(b, 0.89, -0.358),
            point(a, 0.89, -0.358),
            175,
        )
        tri(
            f.p(*point(a, 0.899, -0.331)),
            f.p(*point(b, 0.899, -0.331)),
            f.p(0, -0.331, 5.762),
            182,
            f.k,
        )
    text = (
        (("EST", 5.867, 0.525, 0.182), ("1880", 5.47, 0.689, 0.305))
        if dated
        else (("F", 5.641, 0.412, 0.577), ("FC", 5.352, 0.702, 0.521))
    )
    for word, z, w, h in text:
        f.sign(word, 0.018, -0.344, z - 0.024, w, h, 175, 0.133)
        f.sign(word, 0, -0.373, z, w, h, 182, 0.135)


def panelled_door(f, j):
    # Four leaves behind a single arched fanlight, dark vertical boarding,
    # ledges, brass pulls, a flush threshold and a stone springing course.
    f.b(0, -0.203, 0.127, 2.833, 0.441, 0.063, 173)
    for i in range(4):
        x = (i - 1.5) * 0.69
        f.b(x, -0.185, 0.183, 0.675, 0.318, 2.155, 205)
        for k in range(5):
            f.wall(x + (k - 2) * 0.129, -0.359, 0.231, 0.118, 2.061, BLACK)
        for z in (0.293, 1.07, 2.181):
            f.b(x, -0.378, z, 0.657, 0.046, 0.085, STEEL)
        for side in (-1, 1):
            f.b(x + side * 0.312, -0.386, 0.208, 0.051, 0.043, 2.095, BLACK)
        if i in (1, 2):
            f.b(x * 0.34, -0.408, 1.102, 0.043, 0.075, 0.186, 208)
    for side in (-1, 1):
        f.b(side * 1.484, -0.161, 2.287, 0.192, 0.305, 0.147, 182)

    labels = {0: "MAIN ENTRANCE", 12: "TICKET OFFICE", 13: "TICKET ENQUIRIES"}
    if j in labels:
        name = labels[j]
        f.b(0, -0.206, 3.731, 3.392, 0.241, 0.606, WHITE)
        f.sign(name, 0, -0.347, 3.899, min(len(name) * 0.231, 3.123), 0.273, BLACK)
        f.b(0, -0.253, 4.355, 3.394, 0.505, 0.089, STEEL)
        f.b(0, -0.422, 4.302, 2.936, 0.125, 0.061, 128)
        if j == 13:
            for a in (-1, 1):
                f.b(0.694 * a, -0.431, 1.291, 0.956, 0.061, 0.691, 182)
                f.wall(0.694 * a, -0.468, 1.318, 0.892, 0.638, 207)
                for k in range(-2, 3):
                    f.b(0.694 * a + 0.176 * k, -0.489, 1.318, 0.019, 0.047, 0.638, IRON)
                f.b(0.694 * a, -0.402, 1.227, 1.056, 0.371, 0.068, 182)
    else:
        num = {
            -13: 18,
            -12: 19,
            -9: 20,
            -7: 21,
            -6: 22,
            -3: 23,
            -1: 24,
            1: 25,
            3: 26,
            6: 27,
            7: 28,
            9: 29,
        }[j]
        f.b(0, -0.252, 3.658, 0.579, 0.127, 0.707, BLACK)
        f.sign(str(num), 0, -0.329, 4.193, 0.247, 0.122, WHITE)
        f.wall(0, -0.328, 3.821, 0.555, 0.332, WHITE)
        f.sign("JOHNNY", 0, -0.345, 4.061, 0.421, 0.069, BLACK)
        f.sign("HAYNES", 0, -0.346, 3.967, 0.404, 0.067, BLACK)
        f.sign("STAND", 0, -0.347, 3.867, 0.337, 0.064, BLACK)
        f.sign("HOME", 0, -0.34, 3.708, 0.311, 0.072, WHITE)


def turnstiles(f):
    # The angle of the Putney group differs from the stand. One narrow
    # entrance abuts the Cottage forecourt. The other bays have paired doors.
    for side, n in ((-1, 9), (1, 8)):
        putney = side < 0
        g = f.at(side * 70.81, -2.96 if putney else -0.17, 0.185 if putney else -0.011)
        g.b(0, 0.765, 0.092, 24.56, 1.51, 3.724, 196)
        for y, z, w, d, h, m in (
            (0.193, 3.729, 24.779, 0.661, 0.162, 174),
            (0.243, 3.882, 24.934, 1.077, 0.157, 175),
            (0.267, 4.031, 24.991, 1.158, 0.059, 173),
        ):
            g.b(0, y, z, w, d, h, m)
        g.b(0, 0.246, 4.04, 7.553, 0.629, 0.921, 196)
        g.b(0, -0.165, 4.101, 7.311, 0.223, 0.771, WHITE)
        title = "PUTNEY END" if putney else "HOME SUPPORTERS ONLY"
        g.sign(title, 0, -0.294, 4.287, 4.03 if putney else 6.713, 0.411, BLACK, 0.141)
        g.b(0, 0.191, 4.947, 7.832, 0.734, 0.169, 175)
        for x in (-3.782, 0, 3.782):
            g.b(x, 0.098, 4.901, 0.462, 0.668, 0.315, 173)
            g.b(x, 0.104, 5.183, 0.575, 0.827, 0.121, 175)
        for z, radius in ((5.28, 0.188), (5.42, 0.122), (5.55, 0.211)):
            shaft(*g.p(0, 0.113, z), 0.161, radius, 173, g.k, 12)
        width = 24.53 / n
        for i in range(n + 1):
            x = (i - n * 0.5) * width
            g.b(x, -0.094, 0.114, 0.334, 0.316, 3.748, 196)
            g.b(x, -0.086, 3.781, 0.436, 0.508, 0.161, 174)
        for i in range(n):
            t = g.at((i + 0.5 - n * 0.5) * width, 0)
            single = putney and i == 8
            w = 0.896 if single else 1.511
            t.wall(0, -0.058, 0.128, w, 2.503, BLACK)
            for sign in (-1, 1):
                t.b(sign * (w / 2 + 0.052), -0.133, 0.145, 0.159, 0.282, 2.52, WHITE)
            if not single:
                t.b(0, -0.119, 0.143, 0.113, 0.194, 2.504, WHITE)
            t.b(0, -0.195, 2.621, w + 0.478, 0.247, 0.501, WHITE)
            t.b(0, -0.193, 3.114, w + 0.519, 0.281, 0.058, 173)
            for j in range(1 if single else 2):
                a = 0 if single else (j - 0.5) * 0.793
                num = str((1 if putney else 32) + i * 2 + j)
                t.sign(
                    num,
                    a,
                    -0.337,
                    2.744,
                    0.176 if len(num) == 1 else 0.32,
                    0.219,
                    BLACK,
                    0.166,
                )
                u = a - 0.313 if single else a
                t.b(u, -0.083, 3.189, 0.375, 0.192, 0.489, BLACK)
                t.wall(u, -0.19, 3.263, 0.354, 0.299, WHITE)
                t.sign(num, u, -0.205, 3.587, 0.149, 0.065, WHITE)
                for v in range(3):
                    t.wall(
                        u, -0.209, 3.302 + v * 0.089, 0.268 - v * 0.033, 0.027, STEEL
                    )
                for k in range(5):
                    t.wall(a + (k - 2) * 0.114, -0.101, 0.156, 0.101, 2.478, 205)
                for z in (0.294, 1.331, 2.402):
                    t.b(a, -0.117, z, 0.593, 0.055, 0.064, STEEL)
        if putney:
            g.b(11.507, -0.23, 3.233, 1.012, 0.169, 0.447, WHITE)
            g.sign("STEVENAGE", 11.507, -0.327, 3.471, 0.935, 0.108, BLACK)
            g.sign("ROAD", 11.319, -0.327, 3.291, 0.471, 0.104, BLACK)
            g.sign("SW6", 11.779, -0.327, 3.291, 0.306, 0.104, 184)


def gate(f, width):
    # Steel mesh service returns stop before the two vehicle openings.
    for side in (-1, 1):
        f.b(side * width / 2, 0, 0.127, 0.15, 0.146, 3.55, BLACK)
    for z in (0.209, 1.169, 2.273, 3.394):
        f.b(0, 0, z, width, 0.064, 0.061, BLACK)
    n = round(width / 0.094)
    for i in range(n):
        x = (i + 0.5 - n / 2) * width / n
        f.b(x, 0, 0.171, 0.019, 0.036, 3.257, STEEL)
    for i in range(23):
        f.b(0, 0.017, 0.249 + i * 0.135, width, 0.017, 0.016, STEEL)
    f.b(0.164, -0.082, 1.204, 0.485, 0.079, 0.824, WHITE)
    for i in range(6):
        f.wall(0.163, -0.132, 1.28 + 0.087 * i, 0.319, 0.019, BLACK)
    f.wall(0.163, -0.139, 1.871, 0.418, 0.119, 184)
