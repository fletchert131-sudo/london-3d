"""Two riverside auditoria and the curved frontage at Piccadilly Circus."""

from math import atan2, pi, tau, hypot
from wren import TRIM, ASH, SHADE, BRONZE, IRON, LEAD
from bank_forms import Frame
from lettering import letters
from mesh import prism
from shapely.geometry import Point
from fleet import face
from bank_street import lamp

festival = Frame(-2219.68, -432.85, atan2(-62, -50), key=57220)
national = Frame(-2057.41, -262.86, atan2(-68, 31), key=57260)
circus = Frame(-3469.90, -6.08, 0, key=57300)


def terrace(g, w, h, d, depth, stone=TRIM):
    g.block(0, 0, h, depth, w, d, stone)
    g.block(-depth / 2, 0, h - 0.176, 0.142, w, 0.177, LEAD)
    for z in [0.32, 0.69, 1.07]:
        g.block(-depth / 2, 0, h + d + z, 0.079, w, 0.073, IRON)
    n = round(w / 1.42)
    for i in range(n + 1):
        g.block(-depth / 2, (i / n - 0.5) * w, h + d, 0.067, 0.073, 1.104, IRON)


def glazed(f, w, z, h, n):
    for j in range(n):
        g = f.child(0, ((j + 0.5) / n - 0.5) * w, key=f.key + j * 17)
        g.block(0.06, 0, z, 0.19, w / n, h, 120)
        for k in range(3):
            g.block(-0.079, (k - 1) * w / n / 3, z, 0.161, 0.096, h, LEAD)
        for k in range(1, 4):
            g.block(-0.071, 0, z + h * k * 0.25, 0.178, w / n, 0.096, IRON)
        g.block(-0.15, w / n * 0.5, z, 0.456, 0.278, h, TRIM)


def draw_hall(f, q):
    prism(q, 0, 6.48, SHADE, f.key, LEAD)
    f.block(36, 0, 6.48, 48, 69, 16, ASH)
    for j in range(7):
        f.block(38, 0, 22.45 + j * 0.512, 43 - j * 5.41, 57, 0.65, TRIM)
    for a in [f, f.child(66, 0, pi)]:
        glazed(a.child(-0.57, 0), 75, 0.45, 5.88, 23)
        for i in range(15):
            a.block(1.27, (i - 7) * 5.22, 6.39, 1.03, 0.72, 13.9, ASH)
        for z in [6.61, 11.79, 16.93]:
            glazed(a.child(2, 0), 73, z, 4.79, 22)
        terrace(a.child(4.78, 0), 80, 6.23, 0.77, 17)
        for z in [11.48, 16.68, 21.81]:
            a.block(5.5, 0, z, 14.8, 76, 0.45, TRIM)
        for s in [-1, 1]:
            a.block(6, s * 37, 7, 13, 2, 15, ASH)
        a.block(4.91, 0, 22.18, 18.65, 79, 0.461, TRIM)
        a.block(0.84, 0, 22.61, 8.32, 78, 0.096, LEAD)
    for s in (-1, 1):
        g = f.child(33, s * 37, -s * pi / 2)
        g.block(1.04, 0, 6.55, 3.42, 64, 15.68, TRIM)
        for i in range(30):
            g.block(-0.71, (i - 14.5) * 2.1, 6.55, 0.166, 0.111, 15.76, SHADE)
        for i in [-1, 1]:
            for j in [7.88, 11.86, 15.84]:
                glazed(g.child(-1, i * 21), 14, j, 3.67, 5)
    f.block(-3.62, 0, 6.98, 0.46, 31, 1.64, IRON)
    letters(f, "ROYAL FESTIVAL HALL", -3.894, 0, 7.36, 26, 0.895, 123)
    for i in range(6):
        u = f.child(-3.34, (i - 2.5) * 7.17)
        u.block(0, 0, 8.27, 0.083, 0.083, 6.39, TRIM)
        u.block(0, 1.38, 12.99, 0.063, 2.76, 1.57, [129, 133, 132][i % 3])


def draw_theatre(f, q):
    prism(q, 0, 6.5, SHADE, f.key, LEAD)
    for x, y, w, d, h in [(44, -3, 46, 39, 31.85), (89, 16, 39, 38, 36.29), (67, -32, 29, 24, 16.8)]:
        t = f.child(x, y)
        t.block(0, 0, 6, d, w, h - 6, ASH)
        for j in range(4):
            a = t.child(0, 0, j * pi / 2)
            span, r = (w, d / 2) if j % 2 == 0 else (d, w / 2)
            for k in range(int(span)):
                a.block(-r, (k + 0.5 - int(span) * 0.5), 8.2, 0.099, 0.058, h - 8.2, SHADE)
            for z in [h - 1.21, h - 6]:
                a.block(-r, 0, z, 0.185, span, 0.16, SHADE)
        t.block(0, 0, h, d + 1.47, w + 1.47, 0.72, TRIM)
        t.block(0, 0, h + 0.71, d - 5.1, w - 6.8, 0.67, LEAD)
    for i, (x, y, w, z, d) in enumerate(
        [(18, 0, 72, 6.57, 46), (22, -7, 68, 11.63, 38), (32, 3, 67, 16.51, 32), (45, -4, 53, 21.31, 47)]
    ):
        g = f.child(x, y)
        terrace(g, w, z, 0.92, d, ASH)
        t = g.child(-d / 2 + 4.07, 0)
        glazed(t, w - 4.34, z - 3.98, 3.92, 15)
        for j in range(-3, 4):
            t.block(-1, j * (w - 8) / 6, z - 4.35, 1.24, 1.67, 4.35, ASH)
        for s in [-1, 1]:
            a = g.child(0, s * w / 2, -s * pi / 2)
            terrace(a.child(1, 0), d, z, 0.83, 6, ASH)
            glazed(a.child(3.12, 0), d - 7.64, z - 3.91, 3.87, 10)
    for k in range(-3, 4):
        f.block(3, k * 9.47, 0.31, 4.6, 1.07, 6.43, TRIM)
    letters(f, "NATIONAL THEATRE", -5.12, 0, 6.64, 18, 0.72, 123)
    for j in range(34):
        f.block(-7.5 + 0.329 * j, -29, 0.19, 0.374, 7.11, 0.195 * (j + 1), ASH)
    for s in [-1, 1]:
        g = f.child(0, s * 27)
        g.block(-5.56, 0, 2.92, 0.36, 3.46, 8, 129)
        letters(g, "NT", -5.77, 0, 8.57, 2.94, 1.77, 132)


def lights(q):
    prism(q, 0, 21.13, ASH, 57333, LEAD)
    pts = [
        (-3502.08, 42.39),
        (-3481.34, 33.54),
        (-3478.07, 32.51),
        (-3474.48, 32.41),
        (-3471.4, 32.98),
        (-3468.78, 34.22),
        (-3466.47, 37.07),
        (-3464.7, 40.93),
        (-3459.44, 53.25),
    ]
    for j, (a, b) in enumerate(zip(pts, pts[1:])):
        w = hypot(a[0] - b[0], a[1] - b[1])
        t = Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(b[0] - a[0], a[1] - b[1]), key=59211)
        t.block(-0.08, 0, 5.95, 1.77, w + 0.46, 13.81, IRON)
        for z in [5.88, 19.64]:
            t.block(-0.61, 0, z, 1.83, w + 0.51, 0.292, LEAD)
        for k in range(2):
            y = w / 2 + 0.19
            z = 6.35 + k * 6.51
            g = t.child(-1.057, 0, 0, key=59211 + k)
            g.face((0, -y, z), (0, y, z), (0, y, z + 6.46), (0, -y, z + 6.46), 120)
        glazed(t.child(-0.41, 0), w, 0.22, 4.47, max(1, round(w / 4)))
        t.block(-0.47, 0, 4.72, 1.27, w, 1.24, IRON)
        if j == 0:
            letters(t, "LONDON", -1.151, 0, 14.48, 15.29, 3.16, 123)
            letters(t, "PICCADILLY", -1.151, 0, 5.03, 8.14, 0.54, 132)
        if j == 7:
            letters(t, "W1", -1.151, 0, 7.94, 6.67, 3.04, 123)
    f = circus
    face(Point(f.x, f.y).buffer(11.36), 0.236, 105)
    for i in range(9):
        f.lathe(
            0, 0, [(0.19 + i * 0.184, 6.4 - i * 0.352), (0.38 + i * 0.184, 6.4 - i * 0.352)], ASH, 8, pi / 8
        )
    f.lathe(
        0,
        0,
        [
            (1.78, 3.86),
            (2.21, 3.51),
            (2.39, 3.79),
            (2.6, 3.67),
            (2.81, 1.93),
            (4.23, 1.15),
            (4.46, 1.27),
            (4.58, 1.02),
            (5.45, 0.98),
            (5.88, 1.91),
            (6.32, 2.33),
            (6.48, 2.4),
            (6.63, 0.77),
            (7.64, 0.53),
            (8.45, 0.91),
            (8.92, 0.352),
            (9.05, 0.44),
        ],
        BRONZE,
        24,
    )
    for k in range(8):
        g = f.child(0, 0, k * tau / 8)
        g.ball(1.26, 0, 3.72, 0.53, 0.54, 0.69, BRONZE)
        for s in (-1, 1):
            g.limb((1.61, s * 0.34, 3.9), (2.73, s * 0.51, 2.62), 0.247, 0.063, BRONZE)
            g.rail((1.78, s * 0.19, 3.16), (3.61, s * 0.19, 2.78), 0.111, BRONZE)
        g.limb((0.87, 0, 4.53), (1.75, 0, 6.04), 0.35, 0.146, BRONZE)
    g = f.child(0, 0, 0.54, 9)
    for a, b, d, e in [
        ((0, 0, 0), (-0.21, 0, 0.71), 0.066, 0.167),
        ((-0.21, 0, 0.71), (0.19, 0, 1.35), 0.139, 0.22),
        ((0.19, 0, 1.35), (1.46, 0.04, 1.14), 0.203, 0.09),
        ((1.46, 0.04, 1.14), (2, 0.08, 1.21), 0.087, 0.039),
        ((0.19, 0, 1.35), (-0.39, 0, 2.02), 0.21, 0.285),
        ((-0.39, 0, 2.02), (-1.47, 0.18, 1.55), 0.134, 0.066),
        ((-0.39, 0, 2.02), (0.36, -0.43, 2.17), 0.134, 0.091),
        ((0.36, -0.43, 2.17), (-0.53, -0.23, 2.34), 0.093, 0.063),
    ]:
        g.limb(a, b, d, e, BRONZE, 10)
    g.ball(-0.556, 0, 2.36, 0.248, 0.231, 0.27, BRONZE)
    for s in [-1, 1]:
        for j in range(14):
            g.limb(
                (-0.18, s * 0.2, 2.07),
                (0.61 + j * 0.114, s * (1.29 + 0.019 * j), 3.77 - j * 0.113),
                0.174,
                0.023,
                BRONZE,
            )
        g.rail((-1.47, 0.18, 1.55), (-1.26, 0.18, 1.55 + s * 0.74), 0.051, BRONZE)
    g.rail((-1.26, 0.18, 0.81), (-1.26, 0.18, 2.29), 0.018, IRON)
    for j in (-1, 1):
        lamp(f, 7.13 * j, -5.61, True)
