"""Wimbledon's two roofed show courts in open summer configuration.

The world frames follow the edges of the mapped doubles courts. The outer
walls of Centre Court are asymmetric around the lawn. See Tests/Wimbledon.md.
"""

from math import atan2, cos, hypot, pi, radians, sin, tau

from bank_forms import Frame
from lettering import letters
from mesh import shell
from shapely.geometry import Polygon

EXCLUDE = {
    119502509,
    10364073,
    1370859960,
    1370859959,
    118182256,
    118182264,
    1370859961,
    1370859962,
    1642397,
    1664157,
    1642443,
    2548271,
}
TWO = Frame(-8915.86, -8633.72, radians(26.4), key=51642)
THREE = Frame(-9030.1, -8592.45, radians(26.4), key=51643)
CENTRE = Frame(-8992.125, -8478.463, radians(27.1), key=51320)
ONE = Frame(-9044.306, -8305.285, radians(26.6), key=51520)
OUTLINE = [
    (-55.7, -21.6),
    (-47.8, -39),
    (-34.6, -39.8),
    (-18.1, -46.9),
    (16.9, -46.6),
    (35.4, -37.7),
    (51.6, -38.5),
    (65.3, -28.2),
    (65.5, 21.1),
    (71.4, 21.2),
    (71.1, 34.1),
    (65.6, 34.4),
    (65.5, 51.7),
    (52.4, 63.4),
    (-46.7, 62.6),
    (-55.7, 56.6),
    (-56.1, 42.7),
    (-48.8, 42.7),
    (-48.8, 36.3),
    (-54.8, 36.4),
]
ROUND = [(61.9 * cos(j * tau / 64), 61.9 * sin(j * tau / 64)) for j in range(64)]
CLEARANCE = Polygon([CENTRE.p(*p)[:2] for p in OUTLINE]).union(Polygon([ONE.p(*p)[:2] for p in ROUND]))


def modest_outline(i, large):
    radii = [(25.1, 0), (25.1, 10.3), (25.1, 19.1), (23.1, 24.2), (19.1, 28.1), (14.1, 30.25), (0, 30.25)]
    i %= 24
    x, y = radii[min(i % 12, 12 - i % 12)]
    return x * (-1 if 6 < i < 18 else 1) * (1 if large else 0.817) - (0 if large else 1), y * (
        -1 if i > 12 else 1
    ) * (1 if large else 0.856)


for small in [TWO, THREE]:
    CLEARANCE = CLEARANCE.union(Polygon([small.p(*modest_outline(i, small is TWO))[:2] for i in range(24)]))


# This paved patio is open to the sky, so the building layer alone
# cannot keep procedural trees from growing through the parasols.
PATIO = [(34.21, -90.47), (48.38, -90.47), (48.38, -61.12), (34.21, -61.12)]
CLEARANCE = CLEARANCE.union(Polygon([CENTRE.p(*p)[:2] for p in PATIO]))


GREEN, CHALK, NET, IVY, BENCH, IRON = 183, 107, 14, 141, 180, 124
CHAIR, LINING, RAIL, BRASS, LAMP, WHITE = 224, 181, 152, 119, 123, 172
GLASS, STEEL, GLAZE, BRICK, IVORY = 121, 232, 230, 139, 128
FLOOR = 0.298


def camera(f, title, eye, aim, lens):
    return title, f.p(*eye), f.p(*aim), lens


CAMERAS = [
    camera(CENTRE, "Wimbledon Centre Court", (-57, -88, 103), (0, 12, 7), 54),
    camera(CENTRE, "Centre Court baseline", (2.8, -16.2, 2.15), (0, 0.8, 4.03), 58),
    camera(CENTRE, "The Royal Box", (14.6, 9.9, 5.3), (0, -17.6, 4.5), 56),
    camera(CENTRE, "Umpire’s chair", (-3.56, 4.67, 1.97), (-8.4, -0.31, 1.8), 52),
    camera(CENTRE, "Centre Court clock", (5.3, 7.4, 2.23), (5.9, 19.4, 2.25), 56),
    camera(CENTRE, "Centre Court roof", (5.6, 4.9, 10.3), (-1, 32, 18), 59),
    camera(CENTRE, "The All England Club", (-24, -59, 2.14), (-9.5, -44, 6.8), 58),
    camera(ONE, "No. 1 Court", (23, -22, 13.6), (0, 3, 4.61), 57),
    camera(CENTRE, "The outside courts", (57, -112, 34), (-1, -54, 3), 57),
]


def edge(f, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    return f.child((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(dy, dx)), hypot(dx, dy)


def panel(f, x, y, z, w, h, m):
    a, b = x - w * 0.5, x + w * 0.5
    f.face((a, y, z), (b, y, z), (b, y, z + h), (a, y, z + h), m)


def slab(f, x, y, z, w, d, m):
    a, b = x - w * 0.5, x + w * 0.5
    u, v = y - d * 0.5, y + d * 0.5
    f.face((a, u, z), (b, u, z), (b, v, z), (a, v, z), m)


def face(f, word, x, y, z, w, h, m):
    letters(f.child(x, y, pi / 2), word, 0, 0, z, w, h, m)


def lawn(f):
    slab(f, 0, 0, 0.278, 25.14, 44.12, GREEN)
    # The painted widths are slightly heavier than regulation at map scale.
    for i in range(22):
        g = f.child(0, 0, key=51300 + i % 2)
        slab(g, i - 10.5, 0, FLOOR, 1, 41.58, 194)
    g = f.child(0, 0, key=51310)
    z = FLOOR + 0.023
    for s in (-1, 1):
        slab(g, s * 5.485, 0, z, 0.066, 23.77, CHALK)
        slab(g, s * 4.115, 0, z, 0.064, 23.77, CHALK)
        slab(g, 0, s * 11.885, z + 0.006, 11.04, 0.098, CHALK)
        slab(g, 0, s * 6.4, z + 0.006, 8.23, 0.065, CHALK)
        slab(g, 0, s * 11.786, z, 0.062, 0.17, CHALK)
    slab(g, 0, 0, z, 0.066, 12.8, CHALK)
    # Sagging open mesh with a bound top and a centre strap.
    q = f.child(0, 0, key=51311)

    def top(x):
        return FLOOR + 0.914 + 0.156 * (x / 6.399) ** 2

    for i in range(157):
        x = (i - 78) * 6.399 / 78
        panel(q, x, 0, FLOOR + 0.035, 0.011, top(x) - FLOOR - 0.044, NET)
    for j in range(-9, 9):
        a, b = j * 0.711, (j + 1) * 0.711
        for i in range(11):
            h = FLOOR + 0.068 + i * 0.073
            q.face((a, 0.007, h), (b, 0.007, h), (b, 0.007, h + 0.012), (a, 0.007, h + 0.012), NET)
        g.face((a, 0, top(a)), (b, 0, top(b)), (b, 0, top(b) - 0.066), (a, 0, top(a) - 0.066), CHALK)
    g.block(0, 0, FLOOR, 0.054, 0.033, 0.916, CHALK)
    for s in [-1, 1]:
        f.lathe(s * 6.399, 0, [(FLOOR, 0.064), (FLOOR + 1.09, 0.054)], BENCH, 10)
        f.lathe(s * 6.399, 0, [(FLOOR + 1.06, 0.067), (FLOOR + 1.12, 0.073)], BRASS, 10)
        f.block(s * 6.399, 0.082, 0.929, 0.095, 0.097, 0.155, BRASS)
    # The raised player's benches and the ladder sit clear of the sideline.
    u = f.child(-8.19, 0, pi / 2, z=FLOOR)
    for s in [-1, 1]:
        u.rail((s * 0.55, -0.39, 0), (s * 0.368, 0, 2.09), 0.069, GREEN)
        u.rail((s * 0.55, 0.74, 0), (s * 0.368, 0.33, 2.09), 0.069, GREEN)
        u.rail((s * 0.55, -0.38, 0.52), (s * 0.55, 0.64, 0.52), 0.058, BRASS)
        u.rail((s * 0.385, -0.41, 2.41), (s * 0.385, 0.37, 2.41), 0.046, BRASS)
        u.block(s * 0.386, -0.41, 2.01, 0.046, 0.046, 0.4, BRASS)
        u.block(s * 0.389, 0.34, 2.01, 0.046, 0.046, 0.4, BRASS)
        bench = u.child(s * 3.32, 0.32)
        bench.block(0, 0, 0.42, 2.48, 0.57, 0.107, GREEN)
        bench.block(0, 0.275, 0.5, 2.46, 0.084, 0.45, GREEN)
        for x in [-1.13, 0, 1.13]:
            bench.block(x, 0, 0.01, 0.092, 0.52, 0.438, GREEN)
        for j in range(-8, 9):
            bench.block(j * 0.132, 0.22, 0.51, 0.073, 0.066, 0.415, LINING)
        bench.block(0.84 * s, -0.01, 0.54, 0.55, 0.55, 0.109, WHITE)
        bench.block(-1.69 * s, 0, 0.02, 0.535, 0.62, 0.659, GREEN)
        bench.block(-1.69 * s, 0, 0.679, 0.565, 0.66, 0.078, IVORY)
        u.block(s * 1.36, 0, 0.02, 0.48, 0.66, 0.31, IRON)
        u.lathe(s * 1.36, 0, [(0.28, 0.206), (0.34, 0.21), (0.69, 0.154), (0.76, 0.21)], GREEN, 8)
    for i in range(7):
        h = 0.199 + i * 0.269
        u.block(0, -0.39 + h * 0.18, h, 1.1 - h * 0.165, 0.126, 0.065, LINING)
    u.block(0, 0.11, 2.07, 0.839, 0.75, 0.153, GREEN)
    u.block(0, 0.45, 2.16, 0.811, 0.128, 0.737, GREEN)
    u.block(0, -0.426, 2.345, 0.94, 0.37, 0.066, BENCH)
    u.block(0, -0.524, 2.396, 0.45, 0.116, 0.298, GREEN)
    panel(u, 0, -0.594, 2.421, 0.374, 0.215, GLASS)
    for s in [-1, 1]:
        for i in range(3):
            x = s * (1.92 + i * 0.123)
            u.lathe(x, -0.28, [(0.023, 0.048), (0.192, 0.046), (0.223, 0.022), (0.253, 0.021)], STEEL, 7)
            u.lathe(x, -0.28, [(0.126, 0.052), (0.184, 0.052)], 46, 7)
        u.block(2.87 * s, -0.139, 0.559, 0.453, 0.386, 0.127, 46)
        u.block(2.87 * s, -0.142, 0.691, 0.46, 0.392, 0.093, WHITE)
        for k in [-1, 1]:
            u.block(2.87 * s + k * 0.147, -0.347, 0.55, 0.037, 0.023, 0.224, LINING)
        for j in range(2):
            u.lathe(1.39 * s, 0.078 + j * 0.17, [(0.68, 0.067), (0.764, 0.081), (0.844, 0.036)], 156, 6)
    u.rail((0.33, -0.456, 2.39), (0.126, -0.39, 2.713), 0.023, IRON)
    u.block(0.111, -0.404, 2.687, 0.09, 0.08, 0.06, IRON)
    panel(u, 0, -0.51, 1.15, 0.81, 0.92, GREEN)
    face(u, "W", 0, -0.521, 1.338, 0.49, 0.52, IVORY)


def clock(f):
    # Enamel surround and a roman-free instrument dial.
    g = f.child(0, 0, pi / 2)
    for i, (r, mat) in enumerate([(0.629, BRASS), (0.56, GREEN), (0.51, IVORY)]):
        g.disk(-0.042 * i, 0, 0, r, mat, 36)
    for i in range(60):
        a = i * tau / 60
        w = 0.031 if i % 5 == 0 else 0.008
        v = 0.382 if i % 5 == 0 else 0.444

        def mark(t, u, a=a):
            return t * sin(a) + u * cos(a), -0.104, t * cos(a) - u * sin(a)

        f.face(mark(v, w), mark(v, -w), mark(0.49, -w), mark(0.49, w), IRON)
    for t, a in [(0.39, 1.047), (0.27, -0.953)]:
        f.rail((0, -0.137, 0), (sin(a) * t, -0.137, cos(a) * t), 0.034, IRON)
    g.disk(-0.169, 0, 0, 0.048, BRASS, 12)
    for i in range(-2, 3):
        f.rail((i * 0.048, 0, 0.719), (i * 0.095, 0, 0.906 - 0.03 * abs(i)), 0.034, 177)
    f.block(0, 0, 0.689, 0.242, 0.065, 0.045, 177)
    face(f, "ROLEX", 0, -0.123, 0.127, 0.244, 0.059, IRON)


def board(f, main):
    f.block(0, 0.13, 0.77, 7.83, 0.47, 2.64, GREEN)
    for x, w in [(-2.71, 2.16), (0, 3.01), (2.69, 2.19)]:
        panel(f, x, -0.124, 0.89, w, 1.89, IRON)
        panel(f, x, -0.157, 2.863, w, 0.426, LINING)
    face(f, "PREVIOUS SETS", -2.71, -0.175, 2.97, 1.76, 0.16, IVORY)
    face(f, "CENTRE COURT" if main else "NO. 1 COURT", 0, -0.175, 2.93, 2.35, 0.23, IVORY)
    face(f, "SETS   GAMES   POINTS", 2.69, -0.175, 2.98, 1.97, 0.141, IVORY)
    scores = (
        [
            (2.08, "C. ALCARAZ", "6   6", "3    7    "),
            (1.18, "N. DJOKOVIC", "2   2", "0    6    "),
        ]
        if main
        else [
            (2.08, "WIMBLEDON", "0   0", "0  0  0"),
            (1.18, "SINGLES", "0   0", "0  0  0"),
        ]
    )
    for z, letters_, prev, points in scores:
        for text, x, w in [(letters_, 0, 2.26), (prev, -2.71, 1.56), (points, 2.69, 1.94)]:
            face(f, text, x, -0.182, z, w, 0.361, 177)
    for x in (-3.58, -1.82, 1.62, 3.62):
        f.block(x, 0.183, 0.19, 0.115, 0.117, 0.71, LINING)
    f.block(0, 0.21, 3.44, 8.04, 0.86, 0.133, LINING)


def rooms(f, main):
    # Royal Box or the corresponding hospitality seats in No. 1.
    g = f.child(0, -20.6, pi)
    g.block(0, 1.82, 0.159, 12.75, 4.99, 2.61, GREEN)
    for x in [-4.71, -2.2, 0, 2.2, 4.71]:
        panel(g, x, -0.699, 0.5, 1.83, 1.89, GLASS)
        for i in range(4):
            panel(g, x + 0.41 * (i - 1.5), -0.72, 0.53, 0.061, 1.78, LINING)
    g.block(0, -0.61, 2.72, 13.03, 0.425, 0.67, GREEN)
    g.block(0, -0.61, 3.37, 13.06, 0.473, 0.116, BENCH)
    if main:
        g.block(0, -0.848, 2.79, 12.8, 0.069, 0.46, 46)
        face(g, "THE CHAMPIONSHIPS", 0, -0.902, 2.889, 4.28, 0.242, IVORY)
    for j in range(5):
        z = 2.83 + 0.314 * j
        g.block(0, 0.07 + j * 0.788, 2.64, 12.78, 0.796, z - 2.61, GREEN)
        for k in range(16):
            q = g.child((k - 7.5) * 0.764, 0.02 + j * 0.788)
            q.block(0, 0.14, z + 0.07, 0.592, 0.493, 0.356, LINING)
            q.block(0, 0.337, z + 0.399, 0.6, 0.109, 0.519, CHAIR)
            q.block(0.288, 0.056, z + 0.393, 0.08, 0.49, 0.16, GREEN)
    for s in [-1, 1]:
        g.rail((s * 6.35, -0.71, 3.45), (s * 6.35, 4.24, 5.431), 0.149, BENCH)
        g.block(s * 6.35, 1.76, 2.73, 0.129, 4.95, 1.02, GREEN)
    u = f.child(0, 20.37)
    u.block(0, 1.42, 0.15, 15.95, 2.81, 3.53, GREEN)
    for x in [-6.28, -3.92, 3.92, 6.28]:
        panel(u, x, -0.016, 0.91, 2.11, 1.67, GLASS)
        panel(u, x, -0.046, 2.13, 2.16, 0.079, LINING)
    clock(u.child(0, -0.026, z=2.35))
    face(u, "ROLEX", 0, -0.012, 1.15, 1.61, 0.306, 177)
    for side in [1, -1]:
        g = f.child(8.49 * side, 16.92 * side, -pi * 0.222 + (pi if side < 0 else 0))
        board(g, main)


def point(i, t):
    # Four straight entrance terraces joined by splayed corners.
    base = [
        (11.57, 0),
        (11.57, 7.44),
        (11.57, 14.65),
        (10.51, 18.37),
        (7.12, 20.81),
        (3.64, 20.87),
        (0, 20.87),
    ]
    top = [
        (40.81, 0),
        (40.41, 12.71),
        (38.97, 23.61),
        (32.07, 33.44),
        (21.53, 41.57),
        (10.9, 43.62),
        (0, 43.87),
    ]
    i %= 24
    q = i % 12
    k = min(q, 12 - q)
    return tuple(
        sign * ((1 - t) * a + t * b)
        for a, b, sign in zip(base[k], top[k], [-1 if 6 < i < 18 else 1, -1 if i > 12 else 1])
    )


def bowl(f, main):
    n = 41 if main else 37
    for i in range(24):
        p, q = point(i, 0), point(i + 1, 0)
        g, w = edge(f, q, p)
        g.block(0, 0.16, 0.14, w + 0.06, 0.32, 0.996, GREEN)
        g.block(0, 0.02, 1.124, w + 0.033, 0.17, 0.067, LINING)
        for j in range(n):
            p, q = point(i, j / n), point(i + 1, j / n)
            a, b = point(i, (j + 1) / n), point(i + 1, (j + 1) / n)

            def height(r, n=n):
                return 1.094 + 12.79 * (0.77 * r / n + 0.23 * (r / n) ** 2)

            z, h = height(j), height(j + 1)
            f.face((*p, z), (*q, z), (*b, z), (*a, z), LINING)
            f.face((*a, z), (*b, z), (*b, h), (*a, h), GREEN)
            if (i in [17, 18] and j < 8) or (i in [5, 6] and j < 6):
                continue
            if j in [11, 12, 26]:
                f.face((*p, z + 0.015), (*q, z + 0.015), (*b, z + 0.015), (*a, z + 0.015), 152)
                if j == 12:
                    f.rail((*p, z + 0.649), (*q, z + 0.649), 0.069, RAIL)
                    f.rail((*p, z), (*p, z + 0.649), 0.067, RAIL)
                continue
            aisle = (i % 2 == 1) or (j > 20 and i % 3 == 0)
            x, y = q[0] - p[0], q[1] - p[1]
            length = hypot(x, y)
            margin = 0.84 if aisle else 0.09
            if aisle:
                u, v = margin / length, margin / hypot(a[0] - b[0], a[1] - b[1])
                r = (p[0] + u * x, p[1] + u * y)
                s = (a[0] + v * (b[0] - a[0]), a[1] + v * (b[1] - a[1]))
                f.face(
                    (*p, z + 0.018),
                    (*r, z + 0.018),
                    (*s, z + 0.018),
                    (*a, z + 0.018),
                    172 if not main else 173,
                )
                f.face((*a, z + 0.018), (*s, z + 0.018), (*s, h + 0.013), (*a, h + 0.013), 173)
            # Dark access bays interrupt the seating at the circulation rows.
            if j in [13, 14, 15, 16] and i % 2:
                margin += 1.5
                if j == 13:
                    t, w = edge(f, q, p)
                    t.block(w / 2 - 1.57, 0.65, z, 1.72, 1.43, 1.79, GREEN)
                    panel(t, w / 2 - 1.57, -0.094, z, 1.41, 1.63, IRON)
                    t.block(w / 2 - 1.57, -0.032, z + 1.57, 1.02, 0.172, 0.074, IVORY)
                    t.block(w / 2 - 1.57, -0.108, z + 1.68, 1.91, 0.19, 0.526, GREEN)
                    face(t, str(201 + i // 2), w / 2 - 1.57, -0.224, z + 1.791, 0.72, 0.257, IVORY)
                if j == 14:
                    for o in [-1, 1]:
                        g, w = edge(f, q, p)
                        x = w * 0.5 - 1.57 + 0.9 * o
                        g.rail((x, -0.74, z + 0.75), (x, 1.142, z + 1.47), 0.063, STEEL)
                        g.rail((x, -0.74, z - 0.16), (x, -0.74, z + 0.75), 0.063, STEEL)
            count = max(1, round((length - margin - 0.07) / (0.493 if main else 0.519)))

            def seat(k, t, u, p=p, q=q, a=a, b=b):
                return tuple(
                    p[d] * (1 - t) * (1 - k) + q[d] * (1 - t) * k + a[d] * t * (1 - k) + b[d] * t * k
                    for d in range(2)
                ) + (u,)

            for k in range(count):
                pitch = (length - margin - 0.07) / count
                l = (margin + (k + 0.052) * pitch) / length
                r = (margin + (k + 0.948) * pitch) / length
                m = CHAIR if (j * 31 + k + i) % 29 else GREEN
                f.face(
                    seat(l, 0.79, z + 0.273),
                    seat(r, 0.79, z + 0.273),
                    seat(r, 0.927, z + 0.761),
                    seat(l, 0.927, z + 0.761),
                    m,
                )
                if j < 29:
                    f.face(
                        seat(l, 0.13, z + 0.315),
                        seat(r, 0.13, z + 0.315),
                        seat(r, 0.79, z + 0.307),
                        seat(l, 0.79, z + 0.307),
                        m,
                    )
        g, w = edge(f, b, a)
        g.block(0, 0.49, h - 0.06, w + 0.34, 0.92, 3.1, GREEN)
        panel(g, 0, -0.087, h + 0.41, w - 0.79, 1.44, GLASS)
        g.block(0, 0, h + 2.24, w, 0.21, 0.155, IVORY)


def envelope(f, main):
    """Miter the fixed roof to the mapped multi-sided footprint."""
    shape = OUTLINE if main else ROUND
    for j, b in enumerate(shape):
        a = shape[j - 1]
        g, w = edge(f, a, b)
        if main:
            for z, h, m in [(0.14, 12.33, IVY), (12.47, 2.71, GLASS), (15.18, 0.89, LINING)]:
                panel(g, 0, 0, z, w, h, m)
            g.block(0, 0, 12.22, w + 0.13, 0.59, 0.33, WHITE)
            g.block(0, 0, 15.01, w + 0.1, 0.32, 0.16, GREEN)
            n = max(1, round(w / 3.61))
            pitch = w / n
            for k in range(n):
                u = g.child((k + 0.5) * pitch - w * 0.5, 0, key=51331 + (k + j) % 93)
                u.block(-pitch * 0.49, -0.103, 12.43, 0.094, 0.146, 2.59, LINING)
                for z, h in [(0.29, 3.21), (5.01, 1.33), (8.93, 1.49)]:
                    if z < 4 or (j + k) % 6:
                        panel(u, 0, -0.119, z, pitch * 0.807, h, 237 if z < 4 else GLASS)
                        panel(u, 0, -0.145, z, 0.087, h, RAIL)
                        u.block(0, -0.126, z - 0.09, pitch * 0.87, 0.302, 0.12, WHITE)
                        panel(u, 0, -0.173, z + 0.72 * h, pitch * 0.813, 0.087, STEEL)
                # Ragged trailing growth over specific façades and down the piers.
                for i in range(8):
                    x = -pitch * 0.479 + 0.093 * sin(i * 7.42 + k)
                    z = 0.4 + 1.39 * i + 0.246 * sin(k * i)
                    for side in [-1, 1]:
                        u.face(
                            (x, -0.26, z),
                            (x + side * 0.29, -0.218, z + 0.51),
                            (x + side * 0.24, -0.174, z + 1.19),
                            (x, -0.264, z + 1.93),
                            49 if (i + k + side) % 3 else 48,
                        )
            if j in (2, 3, 4, 5, 6, 9, 13, 14, 18):
                g.face(
                    (-w * 0.45, 0, 4.63),
                    (w * 0.45, 0, 4.63),
                    (w * 0.45, -2.31, 3.837),
                    (-w * 0.45, -2.31, 3.837),
                    WHITE,
                )
                g.block(0, -2.3, 3.653, w * 0.9, 0.145, 0.211, IVORY)
                if j in [2, 3, 4, 5]:
                    for s in [-1, 1]:
                        h = g.child(s * (w * 0.39), -1.95)
                        h.lathe(0, 0, [(0.15, 0.33), (0.52, 0.51), (0.6, 0.51)], GREEN, 8)
                        h.lathe(0, 0, [(0.59, 0.32), (0.73, 0.57), (0.93, 0.21)], IVY, 7)
                        for i in range(12):
                            a = i * tau / 12
                            h.lathe(
                                0.45 * sin(a),
                                0.45 * cos(a),
                                [(0.748, 0.096), (0.921 + 0.08 * sin(3 * a), 0.052)],
                                46 if i % 2 else 45,
                                5,
                            )
                    for k in range(1, round(w / 2)):
                        h = g.child(k * 2 - w * 0.5, -0.05)
                        h.rail((0, 0, 3.18), (0, -2.2, 3.78), 0.057, GREEN)
                        h.block(0, -1.73, 3.799, 0.99, 0.127, 0.137, LAMP)
                        h.block(0, -0.191, 1.06, 0.068, 0.116, 0.61, BRASS)
                for k in range(round(w / 2)):
                    g.block(2 * k - w * 0.448, -2.33, 3.71, 0.089, 0.137, 0.116, BRASS)
                g.block(0, -0.15, 4.67, w * 0.82, 0.17, 0.77, GREEN)
                face(
                    g,
                    "CENTRE COURT" if j in (3, 13, 18) else "WIMBLEDON",
                    0,
                    -0.264,
                    4.84,
                    min(w * 0.79, 7.54),
                    0.434,
                    IVORY,
                )
            for x in [-w * 0.46, w * 0.46]:
                g.block(x, -0.432, 0.136, 0.89, 0.856, 0.54, BENCH)
                g.lathe(x, -0.43, [(0.65, 0.389), (1.4, 0.536), (1.84, 0.239)], 141, 7)
        else:
            # Concentric promenades, column Y-heads and open bays.
            panel(g, 0, 3.29, 0.14, w + 0.42, 15.31, GLASS)
            for z in [1.11, 5.81, 10.54]:
                g.block(0, 1.65, z - 0.49, w + 0.07, 3.69, 0.47, WHITE)
                g.block(0, -0.072, z + 0.842, w + 0.12, 0.145, 0.127, LINING)
                g.block(0, -0.07, z + 0.478, w + 0.13, 0.093, 0.069, STEEL)
                for i in range(-1, 2):
                    g.block(i * w / 3, -0.065, z, 0.093, 0.107, 0.917, LINING)
                g.block(0, 3.02, z + 3.4, w + 0.19, 0.39, 0.71, GREEN)
            if j % 2 == 0:
                g.block(0, 0.41, 0.17, 0.522, 0.525, 13.17, STEEL)
                for s in [-1, 1]:
                    g.rail((0, 0.41, 10.69), (s * w * 0.542, 0.27, 14.81), 0.315, STEEL)
            if j % 4 == 0:
                g.block(0, -0.14, 4.02, w + 0.13, 0.29, 0.846, GREEN)
                face(g, "NO. 1 COURT", 0, -0.32, 4.266, 4.26, 0.327, IVORY)
            g.block(0, 1.65, 14.51, w + 0.11, 3.69, 1.24, LINING)
            g.block(0, 0.01, 15.61, w + 0.182, 0.41, 0.338, WHITE)
    roof(f, shape, main)


def rolled(f, a, b, w, m):
    x, y = b[0] - a[0], b[1] - a[1]
    d = hypot(x, y)
    rx, ry = -y / d * w * 0.5, x / d * w * 0.5

    def corners(p):
        return [
            f.p(p[0] + rx * i, p[1] + ry * i, p[2] + w * 0.5 * j)
            for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]
        ]

    shell(corners(a), corners(b), m, f.key)


def roof(f, shape, main):
    # Each wall segment is divided before it is projected onto the opening,
    # preserving the corners and the extra northern hospitality wing.
    def ring(p, a, b, z):
        x, y = p
        v = ((x / a) ** 5 if x > 0 else (-x / a) ** 5) + abs(y / b) ** 5
        d = v ** (-0.2)
        return x * d, y * d, z

    paint = LINING if main else 169
    for j, b in enumerate(shape):
        a = shape[j - 1]
        n = max(1, round(hypot(a[0] - b[0], a[1] - b[1]) / 4.12))

        def line(k, j=j, a=a, b=b, n=n):
            x = a[0] + (b[0] - a[0]) * k / n
            y = a[1] + (b[1] - a[1]) * k / n
            p = x, y
            return [
                (x, y, 16.03),
                ring(p, 43.12, 40.47, 18.48),
                ring(p, 31.87, 32.24, 17.94),
                ring(p, 28.53, 29.14, 15.91),
                ring(p, 28.53, 29.14, 15.17),
                ring(p, 39.3, 43.14, 16.07),
                (x, y, 15.67),
            ]

        for k in range(n):
            left, right = line(k), line(k + 1)
            for i in range(6):
                f.face(
                    left[i],
                    right[i],
                    right[i + 1],
                    left[i + 1],
                    paint if i < 3 else LINING if i == 3 else 152,
                )

            # Fold the standing seams across the hip of the fixed roof. The
            # original grey tiles made this olive sheet metal look like masonry.
            def fold(i, v, left=left, right=right):
                return tuple((1 - v) * l + v * r for l, r in zip(left[i], right[i]))

            for r in range(5 if main else 3):
                for i in range(2):
                    f.rail(
                        fold(i, r / (5 if main else 3)),
                        fold(i + 1, r / (5 if main else 3)),
                        0.091 if r == 0 else 0.048,
                        GREEN if main else LINING,
                    )
            rolled(f, left[0], right[0], 0.206, LINING)
            rolled(f, left[1], right[1], 0.154, GREEN)
            # Raised inspection covers on the long side pitches and lead
            # flashings at the accessible edge of the tracks.
            if main and j in (0, 8, 14) and k % 3 == 1:
                u, v = fold(0, 0.5), fold(1, 0.5)
                x, y, z = [a0 * 0.63 + b0 * 0.37 for a0, b0 in zip(u, v)]
                angle = atan2(v[1] - u[1], v[0] - u[0])
                deck = f.child(x, y, angle)
                deck.block(0, 0, z - 0.22, 1.38, 0.826, 0.478, GREEN)
                deck.block(0, 0, z + 0.242, 1.44, 0.872, 0.097, 175)
                for t in (-1, 1):
                    deck.block(t * 0.324, 0, z + 0.336, 0.512, 0.673, 0.036, 179)
            rolled(f, left[3], right[3], 0.169, RAIL)
            rolled(f, left[4], right[4], 0.204, STEEL)
            if (k + j) % 3 == 0:
                rolled(f, (left[3][0], left[3][1], 16.16), (right[3][0], right[3][1], 16.16), 0.081, STEEL)
            if (k + j) % 2 == 0:
                f.rail(left[4], left[5], 0.204, LINING)
                p = tuple(0.54 * l + 0.46 * r for l, r in zip(left[4], right[4]))
                g, w = edge(f, left[4], right[4])
                g.block(0, 0.27, p[2] - 0.124, min(w * 0.78, 2.36), 0.73, 0.354, IRON)
                for s in [-1, 0, 1]:
                    g.block(s * 0.521, 0.14, p[2] - 0.167, 0.37, 0.32, 0.26, LAMP)
    # Rolling end carriages, folded membrane valleys and arched upper chords.
    span = 77 if main else 75
    total = 10 if main else 11
    spacing = 1.59 if main else 1.46
    for s in [-1, 1]:
        x = s * span * 0.5
        f.block(x, 6.12, 17.59, 1.17, 75.11, 1.19, LINING)
        f.block(x, 6.12, 18.77, 0.318, 75.11, 0.32, STEEL)
        f.block(x + s * 0.614, 6.12, 18.694, 0.168, 75.17, 0.258, GREEN)
        for i in range(28):
            f.block(x, -30.21 + i * 2.062, 18.741, 0.984, 0.156, 0.128, 175)
        for y in [-24, -8, 8, 24, 40]:
            f.block(x, y, 16.14, 0.84, 0.99, 1.59, STEEL)

    def chord(i, j, upper):
        t = i / 24
        return (
            (t - 0.5) * span,
            26.27 + j * spacing,
            19.63 + (2.36 + 4.13 * (1 - (2 * t - 1) ** 2) if upper else 0.35 * sin(t * pi)),
        )

    for j in range(total):
        for side in [-1, 1]:
            g = f.child(side * span / 2, 26.27 + j * spacing)
            g.block(0, 0, 19.07, 1.25, 1.31, 0.754, STEEL)
            g.block(0, 0, 19.66, 0.41, 0.67, 2.49, WHITE)
        for i in range(24):
            a, b = chord(i, j, False), chord(i + 1, j, False)
            c, d = chord(i, j, True), chord(i + 1, j, True)
            rolled(f, a, b, 0.234, WHITE)
            rolled(f, c, d, 0.235, WHITE)
            f.rail(a if i % 2 else c, d if i % 2 else b, 0.177, WHITE)
            if j < total - 1:
                u, v = chord(i, j + 1, True), chord(i + 1, j + 1, True)
                l = (c[0], c[1] + spacing * 0.5, c[2] - 1.14)
                r = (d[0], d[1] + spacing * 0.5, d[2] - 1.14)
                f.face(c, d, r, l, 222)
                f.face(l, r, v, u, STEEL)
                if i % 3 == 0:
                    f.rail(a, u, 0.138, STEEL)
    for j in [0, total - 1]:
        for i in range(24):
            c, d = chord(i, j, True), chord(i + 1, j, True)
            a, b = chord(i, j, False), chord(i + 1, j, False)
            f.face(
                (c[0], c[1] + 0.16, c[2]),
                (d[0], d[1] + 0.16, d[2]),
                (b[0], b[1] + 0.16, b[2]),
                (a[0], a[1] + 0.16, a[2]),
                222,
            )


def open_court(f, large):
    lawn(f)
    n = 15 if large else 10
    for i in range(24):
        a, b = [modest_outline(j, large) for j in (i, i + 1)]
        p, q = point(i, 0), point(i + 1, 0)

        def pt(t, u, z, p=p, q=q, a=a, b=b):
            return tuple(
                (1 - t) * (p[d] * (1 - u) + q[d] * u) + t * (a[d] * (1 - u) + b[d] * u) for d in range(2)
            ) + (z,)

        H = 1.2 + 0.35 * n
        f.face((*a, 0.13), (*b, 0.13), (*b, H), (*a, H), LINING)
        f.face((*p, 0.14), (*q, 0.14), (*q, 1.24), (*p, 1.24), GREEN)
        rolled(f, (*a, H), (*b, H), 0.171, WHITE)
        for j in range(n):
            t, u = j / n, (j + 1) / n
            z = 1.23 + 0.35 * j
            f.face(pt(t, 0, z), pt(t, 1, z), pt(u, 1, z), pt(u, 0, z), 173)
            f.face(pt(u, 0, z), pt(u, 1, z), pt(u, 1, z + 0.35), pt(u, 0, z + 0.35), GREEN)
            r = pt(u, 0.08, z + 0.24)
            s = pt(u, 0.98, z + 0.24)
            count = max(1, int(hypot(s[0] - r[0], s[1] - r[1]) / 0.532))
            for k in range(count):
                l = 0.08 + 0.892 * (k + 0.05) / count
                h = 0.08 + 0.892 * (k + 0.95) / count
                f.face(
                    pt(t + 0.55 / n, l, z + 0.22),
                    pt(t + 0.55 / n, h, z + 0.22),
                    pt(u, h, z + 0.697),
                    pt(u, l, z + 0.697),
                    CHAIR,
                )
    g = f.child(0, 20.67)
    g.block(0, 0.47, 0.21, 6.21, 0.87, 2.2, GREEN)
    panel(g, 0, -0.03, 0.9, 5.41, 1.21, IRON)
    face(g, "NO. 2 COURT" if large else "NO. 3 COURT", 0, -0.07, 1.29, 4.27, 0.379, 177)


def run():
    open_court(TWO, True)
    open_court(THREE, False)
    for f, main in [(CENTRE, True), (ONE, False)]:
        lawn(f)
        rooms(f, main)
        bowl(f, main)
        envelope(f, main)
    western_terraces()
    green_roofs()
    grounds()


# District roof edges expressed in Centre Court's local grid. Existing wall
# courses and foundations are retained beneath these three roof assemblies.
WEST = [
    (-99.49, 62.91),
    (-100.07, 10.91),
    (-105.68, 7.26),
    (-106.02, -45.47),
    (-69.72, -45.96),
    (-69.58, -42.22),
    (-74.82, -39.76),
    (-63.74, -33.23),
    (-63.08, 42.75),
    (-63.65, 52.54),
    (-91.28, 66.51),
]
MEDIA = [
    (-105.73, 120.94),
    (-105.22, 71.9),
    (-65.3, 70.54),
    (-65.76, 114.68),
    (-64.33, 114.59),
    (-63.59, 115.05),
    (-62.7, 117),
    (-62.14, 119.49),
    (-62.34, 122.55),
    (-63.58, 125.24),
    (-64.77, 126.78),
    (-67.82, 129.58),
    (-69.89, 130.71),
    (-72.09, 131.32),
    (-76.2, 131.18),
    (-79.29, 129.65),
    (-80.79, 127.8),
    (-89.99, 127.77),
    (-89.87, 120.58),
]
MUSEUM = [
    (75.83, 104.24),
    (75.02, 100.96),
    (75.3, 60.36),
    (75.56, 57.73),
    (76.31, 55.42),
    (78.25, 52.16),
    (79.69, 50.88),
    (83.13, 49.53),
    (87.44, 49.49),
    (90.01, 50.12),
    (91.43, 51),
    (97.84, 50.87),
    (98.11, 70.79),
    (96.88, 70.81),
    (97.16, 96.25),
    (98.25, 96.23),
    (98.32, 109.45),
    (85.39, 109.88),
    (81.39, 109.6),
    (78.75, 108.12),
]


def roof_plate(f, outline, lo, hi, lid, wall, kerb=True):
    from mesh import cap

    bottom, top = [[f.p(x, y, h) for x, y in outline] for h in (lo, hi)]
    shell(bottom, top, wall, f.key)
    cap([top], lid, f.key)
    for i, b in enumerate(outline):
        a = outline[i - 1]
        g, w = edge(f, a, b)
        if kerb:
            g.block(0, 0.031, hi - 0.04, w + 0.03, 0.206, 0.197, RAIL)


def glazing(f, a, b, z, h):
    g, w = edge(f, a, b)
    panel(g, 0, -0.061, z, w, h, GLASS)
    n = max(1, round(w / 1.627))
    for i in range(n):
        g.block((i / n - 0.5) * w, -0.087, z, 0.071, 0.16, h, LINING)
    for t in (0, h * 0.78, h):
        g.block(0, -0.096, z + t, w, 0.196, 0.08, RAIL)


def walkway(f, a, b, z):
    g, w = edge(f, a, b)
    for i in range(round(w / 2.32) + 1):
        x = w * (i / round(w / 2.32) - 0.5)
        g.block(x, 0, z, 0.064, 0.063, 1.141, STEEL)
    for h in [0.14, 0.638, 1.112]:
        g.block(0, 0, z + h, w, 0.064, 0.055, STEEL)


def rooflight(f, x, y, z, w, d):
    f.block(x, y, z, w + 0.287, d + 0.299, 0.288, RAIL)
    for s in [-1, 1]:
        y1, y2 = y - d / 2, y + d / 2
        a, b = (x + s * w / 2, z + 0.298), (x, z + 0.758)
        f.face((a[0], y1, a[1]), (a[0], y2, a[1]), (b[0], y2, b[1]), (b[0], y1, b[1]), 191)
        n = round(d / 1.21)
        for i in range(n + 1):
            v = y1 + d * i / n
            f.rail((a[0], v, a[1]), (b[0], v, b[1]), 0.079, STEEL)
    f.block(x, y, z + 0.739, 0.112, d, 0.081, STEEL)


def condenser(f, x, y, z):
    f.block(x, y, z, 1.996, 2.056, 0.694, 175)
    for s in [-1, 1]:
        f.block(x + s * 0.807, y, z - 0.07, 0.154, 2.293, 0.158, IRON)
    g = f.child(x, y, z=z)
    g.lathe(0, 0, [(0.686, 0.814), (0.856, 0.774)], 130, 12)
    g.lathe(0, 0, [(0.844, 0.188), (0.93, 0.178)], STEEL, 8)
    for i in range(5):
        g.block(0, 0, 0.87, 1.505, 0.059, 0.052, 175, i * pi / 5)


def western_terraces():
    f = CENTRE.child(0, 0, key=51670)
    roof_plate(f, WEST, 6.78, 6.991, 194, GREEN)
    # The upper floor is E-shaped. The two open sides face Centre Court,
    # with an awning between the glazed dining room and the southern lawn.
    run = [
        *WEST[:6],
        (-93.67, -41.12),
        (-93.67, -12.32),
        (-63.56, -31.21),
        (-63.26, 6.95),
        (-88.54, 6.95),
        (-88.54, 32.88),
        (-63.28, 47.21),
        *WEST[9:],
    ]
    # Keep the south-west terrace on the warm side of the first cross wing.
    roof_plate(f, run, 6.965, 10.796, RAIL, LINING, False)
    for i, b in enumerate(run):
        a = run[i - 1]
        if hypot(a[0] - b[0], a[1] - b[1]) < 4:
            continue
        glazing(f, a, b, 7.312, 2.974)
        g, w = edge(f, a, b)
        g.block(0, 0, 10.433, w, 0.61, 0.207, GREEN)
        if i in (3, 4, 8, 9, 11, 12):
            for j in range(round(w / 4)):
                x = w * ((j + 0.5) / round(w / 4) - 0.5)
                g.block(x, -0.16, 7.08, 0.177, 0.272, 3.519, BENCH)
    g = CENTRE.child(0, 0, key=51671)
    roof_plate(g, run, 10.728, 11.266, LINING, RAIL)
    # Narrow standing seams trimmed to each broken return.
    from shapely import get_parts
    from shapely.geometry import LineString

    plan = Polygon(run).buffer(-0.189)
    for i in range(66):
        x = -105.7 + i * 0.652
        for segment in get_parts(plan.intersection(LineString([(x, -46), (x, 68)]))):
            if segment.length > 0.12:
                g.block(x, segment.centroid.y, 11.25, 0.036, segment.length, 0.077, RAIL)
    # Sunken service strip and screened fan bank.
    f.block(-96.815, 16.66, 11.26, 4.163, 72.934, 0.122, 130)
    for x in [-98.894, -94.722]:
        f.block(x, 16.66, 11.3, 0.137, 73.008, 0.569, RAIL)
    for i in range(24):
        condenser(f, -96.81, -17.209 + 2.933 * i, 11.386)
    rooflight(f, -86.162, 45.29, 11.255, 3.831, 7.181)
    rooflight(f, -101.245, -31.44, 11.255, 2.541, 12.1)
    # White fabric canopy to the south. Each bay has a curved soffit
    # and is held clear of the lawn by a separate pair of edge posts.
    for i in range(8):
        a = -92.88 + i * 2.82
        for j in range(8):
            u, v = j * pi / 8, (j + 1) * pi / 8
            y = -37.822
            p, q = y + 3.1 * cos(u), y + 3.1 * cos(v)
            h, k = 9.39 + 1.263 * sin(u), 9.39 + 1.263 * sin(v)
            f.face((a, p, h), (a + 2.82, p, h), (a + 2.82, q, k), (a, q, k), 222)
            f.rail((a, p, h), (a, q, k), 0.058, WHITE)
        f.block(a, -34.726, 6.982, 0.088, 0.088, 2.465, STEEL)
    for a, b in [
        ((-69.72, -42.22), (-74.82, -39.76)),
        ((-74.82, -39.76), (-63.74, -33.23)),
        ((-63.74, -33.23), (-63.56, -31.21)),
        ((-63.42, 6.94), (-63.3, 47.19)),
    ]:
        walkway(f, a, b, 6.979)
    for y in [11.392, 30.051]:
        f.block(-85.46, y, 6.985, 4.116, 1.33, 0.521, BENCH)
        f.block(-85.46, y, 7.487, 4.056, 1.29, 0.582, IVY)
    for i in range(5):
        x = -88.13 + i * 3.813
        f.lathe(x, -37.51, [(6.976, 0.184), (7.723, 0.072), (7.731, 0.806), (7.802, 0.811)], BENCH, 10)
        for s in [-1, 1]:
            f.block(x, -37.51 + s * 0.94, 7.166, 1.124, 0.341, 0.242, WHITE)
    for a, b in [(WEST[3], WEST[4]), (WEST[7], WEST[8])]:
        h, w = edge(f, a, b)
        h.block(0, -0.133, 5.937, w, 0.499, 0.82, IVY)
        glazing(f, a, b, 2.766, 3.18)


def green_roofs():
    # Sedum beds, paved maintenance walks and the rounded press terrace.
    for i, (plan, z) in enumerate([(MEDIA, 12.92), (MUSEUM, 9.86)]):
        f = CENTRE.child(0, 0, key=51672 + i)
        roof_plate(f, plan, z - 0.047, z + 0.343, LINING, RAIL)
        polygon = Polygon(plan)
        for setback, rise, mat in [(1.36, 0.38, 173), (2.183, 0.431, 194)]:
            pts = list(polygon.buffer(-setback, join_style=2).exterior.coords)[:-1]
            roof_plate(f, pts, z + rise - 0.044, z + rise, mat, RAIL, False)
        for j, b in enumerate(plan):
            a = plan[j - 1]
            g, w = edge(f, a, b)
            glazing(f, a, b, z - 3.69, 3.12)
            g.block(0, -0.092, z - 0.507, w, 0.879, 0.389, GREEN)
            if w > 7:
                for k in range(round(w / 2.11)):
                    g.block(
                        w * ((k + 0.5) / round(w / 2.11) - 0.5), -0.355, z - 3.78, 0.162, 0.56, 3.383, 213
                    )
    f = CENTRE.child(0, 0, key=51672)
    f.block(-85.616, 96.2, 13.357, 20.29, 38.732, 0.207, 175)
    f.block(-85.644, 96.2, 13.548, 18.527, 36.806, 0.234, 194)
    for x in [-95.63, -75.588]:
        walkway(f, (x, 76.838), (x, 115.462), 13.538)
    for x in [-90.295, -82.147]:
        rooflight(f, x, 96.067, 13.766, 2.285, 22.35)
    for j in range(7):
        condenser(f, -101.073, 77.193 + 3.911 * j, 13.38)
    g = CENTRE.child(0, 0, key=51673)
    g.block(86.98, 79.62, 10.29, 3.455, 50.668, 0.093, 173)
    rooflight(g, 86.98, 88.148, 10.36, 2.521, 6.568)
    for y in [61.574, 70.13, 98.628]:
        g.block(86.988, y, 10.332, 2.181, 2.135, 0.345, 175)


def west_links(f):
    # The two timber-sided walkways cross above the passage. Both spring
    # from the dining terrace level. Leave the pavement underneath open.
    for y, end in ((-25.33, -53.41), (-5.34, -55.21)):
        g = f.child((end - 63.75) / 2, y)
        width = end + 63.75
        g.block(0, 0, 6.566, width, 2.804, 0.417, GREEN)
        g.block(0, 0, 6.957, width, 2.647, 0.08, BENCH)
        for sign in (-1, 1):
            v = 1.357 * sign
            g.block(0, v, 6.373, width, 0.179, 0.347, BENCH)
            g.block(0, v, 8.082, width, 0.119, 0.097, BENCH)
            n = round(width / 1.29)
            for i in range(n + 1):
                g.block(width * (i / n - 0.5), v, 6.69, 0.076, 0.073, 1.453, GREEN)
            for j in range(4):
                g.block(0, v, 7.038 + 0.255 * j, width, 0.049, 0.052, STEEL)
            g.block(sign * 0.421 * width, 0, 6.339, 0.133, 2.026, 0.137, LAMP)


def bed(f, x, y, w, d=0.78, z=0.106, flowers=True):
    f.block(x, y, z, w, d, 0.458, BENCH)
    f.block(x, y, z + 0.414, w + 0.07, d + 0.063, 0.099, GREEN)
    n = max(1, round(w / 0.643))
    for j in range(n):
        u = x - w * 0.5 + (j + 0.5) * w / n
        v = y + 0.057 * sin(j * 3.11 + x)
        h = z + 0.89 + 0.106 * sin(j * 2.793 + y)
        f.lathe(u, v, [(z + 0.48, 0.237), (h - 0.16, 0.442), (h, 0.263)], IVY if j % 3 else 194, 6)
        if flowers:
            for k in range(3):
                a = k * tau / 3 + j
                f.lathe(
                    u + 0.22 * cos(a),
                    v + 0.22 * sin(a),
                    [(h - 0.1, 0.062), (h + 0.052 + 0.063 * cos(j + k), 0.122)],
                    (45, 46, IVORY)[(k + j // 3) % 3],
                    5,
                )


def tea(f, x, y, radius, rotation=0):
    # Umbrella seam battens meet at the cap. A pedestal table and four
    # slatted chairs sit below, with two taller parasols in the courtyard.
    g = f.child(x, y, rotation)
    if radius:
        g.lathe(0, 0, [(0.098, 0.213), (0.18, 0.237), (0.216, 0.066), (3.78, 0.043)], BENCH, 8)
        g.lathe(0, 0, [(2.44, radius), (2.563, radius), (3.604, 0.482), (3.683, 0.136)], 222, 12)
        for i in range(12):
            a = i * tau / 12
            g.rail((0, 0, 3.706), (radius * cos(a), radius * sin(a), 2.56), 0.043, WHITE)
    g.lathe(0, 0, [(0.142, 0.278), (0.27, 0.083), (0.822, 0.063)], GREEN, 7)
    g.lathe(0, 0, [(0.817, 0.593), (0.885, 0.591)], 182, 12)
    for j in range(4):
        a = j * pi / 2
        h = g.child(0.91 * cos(a), 0.91 * sin(a), a)
        for k in (-1, 1):
            h.block(k * 0.19, 0, 0.146, 0.046, 0.407, 0.414, GREEN)
        h.block(0, 0, 0.542, 0.42, 0.431, 0.064, BENCH)
        h.block(0.197, 0, 0.581, 0.054, 0.422, 0.416, BENCH)


def pavilion(f):
    # The courtyard facing the east side of Court 7. The tapered service
    # range and its northern return are the retained district shell.
    plan = [
        (51.1, -63.82),
        (51.04, -130.74),
        (52.56, -130.74),
        (75.52, -74.27),
        (75.53, -69.16),
        (78.42, -69.16),
        (78.44, -55.56),
        (59.82, -55.52),
        (59.8, -63.85),
    ]
    roof_plate(f, plan, 4.758, 4.986, LINING, BENCH)
    for i, j in ((0, 1), (6, 7), (7, 8)):
        a, b = plan[i], plan[j]
        glazing(f, a, b, 0.39, 3.189)
        g, width = edge(f, a, b)
        g.block(0, -0.16, 3.654, width, 0.49, 0.677, BENCH)
        g.block(0, -0.131, 4.356, width, 0.519, 0.344, GREEN)
    # The timber arcade wraps three sides of the open garden, with a
    # glazed lean-to fixed to the longer, windowed block.
    f.block(42.631, -76.12, 0.091, 21.09, 38.331, 0.059, 111)
    f.block(33.86, -76.078, 3.703, 3.56, 38.106, 0.372, BENCH)
    f.block(33.86, -76.078, 4.04, 3.364, 37.914, 0.126, LINING)
    for side in [-1, 1]:
        y = -76.078 + side * 17.441
        f.block(43.413, y, 3.709, 15.749, 3.224, 0.373, BENCH)
        f.block(43.433, y, 4.044, 15.647, 3.026, 0.114, LINING)
        for i in range(4):
            f.block(35.393 + 4.111 * i, y, 0.138, 0.187, 0.194, 3.584, BENCH)
        for i in range(16):
            f.block(35.926 + i * 0.99, y, 4.106, 0.047, 3.061, 0.089, GREEN)
        bed(f, 41.367, y - side * 2.122, 8.54, z=0.158)
    for i in range(11):
        y = -94.63 + 3.707 * i
        f.block(32.476, y, 0.109, 0.234, 0.251, 3.637, BENCH)
        f.block(32.476, y, 0.127, 0.337, 0.354, 0.41, 173)
        f.block(34.174, y, 3.514, 2.687, 0.106, 0.206, GREEN)
        f.block(33.141, y, 3.497, 0.714, 0.14, 0.057, LAMP)
    for i in range(23):
        y = -91.51 + i * 1.392
        f.face(
            (47.77, y, 3.201), (51.18, y, 3.964), (51.18, y + 1.392, 3.964), (47.77, y + 1.392, 3.201), 191
        )
        f.rail((47.77, y, 3.21), (51.18, y, 3.974), 0.097, BENCH)
    f.block(47.796, -75.515, 3.069, 0.144, 32.173, 0.213, BENCH)
    for i in range(7):
        f.block(47.796, -90.824 + i * 5.122, 0.118, 0.113, 0.123, 3.05, GREEN)
    for i in (-1, 1):
        y = -76.14 + i * 7.33
        tea(f, 41.617, y, 5.147, i * 0.172)
        for j in range(6):
            a = tau * j / 6
            tea(f, 41.617 + 3.12 * cos(a), y + 3.12 * sin(a), 0, a)
    for i in range(3):
        bed(f, 38.232 + i * 3.262, -76.11, 3.017, z=0.158)
    # Fans and service screens sit over the solid part, clear of the patio.
    for k in range(4):
        condenser(f, 58.7, -99.14 + k * 2.8, 5.021)
    for x in (57.32, 60.08):
        f.block(x, -94.93, 4.97, 0.156, 11.39, 0.923, GREEN)
    rooflight(f, 65.1, -68.82, 4.982, 2.316, 11.107)
    for i in range(4):
        bed(f, 65.133 + 3.21 * i, -56.991, 2.943, z=4.978)


# Mapped lawn centres in Centre Court’s frame. The underlying stripe, mesh
# and court surround stay in district.sporting, including their slight skew.
OUTSIDE = [
    (4, -52.926, -78.895, -0.688),
    (5, -28.937, -78.972, 0.053),
    (6, -5.869, -79.189, -0.219),
    (7, 18.716, -79.166, -0.606),
    (8, -53.181, -117.774, -0.426),
    (9, -29.093, -117.918, -0.952),
    (10, -6.075, -118.041, -0.35),
    (11, 18.399, -118.045, -0.511),
    (14, -42.298, 90.564, -0.09),
    (15, -12.91, 90.494, -0.056),
    (16, 16.878, 88.392, -0.578),
    (17, 46.76, 88.282, -0.427),
]


def bleachers(g, rows):
    for y in (-11.83, 11.83):
        g.block(rows * 0.369 + 8.33, y, 0.093, rows * 0.739, 0.126, 0.587, GREEN)
    for i in range(rows):
        x, z = 8.647 + i * 0.739, 0.158 + i * 0.327
        # Open central aisle, two flights of folding seats.
        for sign in (-1, 1):
            y = 6.196 * sign
            g.block(x, y, z - 0.057, 0.741, 10.966, 0.163, 173)
            g.block(x + 0.327, y, z, 0.082, 11.037, 0.474, GREEN)
            for j in range(20):
                v = (j - 9.5) * 0.532 + y
                a, b = v - 0.239, v + 0.239
                g.face(
                    (x - 0.198, a, z + 0.438),
                    (x - 0.198, b, z + 0.438),
                    (x + 0.213, b, z + 0.449),
                    (x + 0.213, a, z + 0.449),
                    GREEN,
                )
                g.face(
                    (x + 0.213, a, z + 0.415),
                    (x + 0.213, b, z + 0.415),
                    (x + 0.32, b, z + 0.829),
                    (x + 0.32, a, z + 0.829),
                    GREEN,
                )
            g.block(x + 0.224, y, z + 0.381, 0.143, 10.69, 0.094, LINING)
        for sign in (-1, 1):
            g.block(x + sign * 0.184, 0, z - 0.082, 0.367, 1.374, 0.17 + sign * 0.082, WHITE)
    x = 8.321 + rows * 0.739
    z = 0.197 + rows * 0.327
    g.block(x, 0, 0.091, 0.136, 23.708, z - 0.091, LINING)
    for j in range(13):
        g.block(x, (j - 6) * 1.961, z - 0.06, 0.073, 0.074, 0.97, GREEN)
    for rise in (0.374, 0.881):
        g.block(x, 0, z + rise, 0.058, 23.61, 0.059, GREEN)


def outer_courts(f):
    for number, x, y, skew in OUTSIDE:
        g = f.child(x, y, radians(skew), key=51680 + number)
        for sign in (-1, 1):
            h = g.child(0, 0, 0 if sign == 1 else pi)
            # Slotted channel at the foot of each surround and a slender
            # wire above it. Neither projects over the painted lawn.
            slab(h, 8.243, 0, 0.152, 0.164, 34.162, 113)
            h.block(8.091, 0, 1.168, 0.033, 34.126, 0.033, LINING)
            for j in range(10):
                h.block(8.089, (j - 4.5) * 3.762, 0.952, 0.045, 0.042, 0.234, GREEN)
            h.block(0, 17.123, 1.527, 16.307, 0.143, 1.079, GREEN)
            for j in range(5):
                h.block(j * 4.005 - 8.01, 17.211, 0.099, 0.079, 0.086, 2.564, LINING)
            h.block(0, 17.133, 2.603, 16.282, 0.163, 0.055, LINING)
            h.block(0, 17.297, 1.161, 2.531, 0.144, 0.926, GREEN)
            face(h.child(0, 0, pi), "COURT " + str(number), 0, -17.384, 1.446, 1.912, 0.312, IVORY)
            # Folded covers, player benches and their raised feet.
            h.limb((-7.747, 5.153, 0.416), (-7.747, 15.728, 0.416), 0.241, 0.22, 182, 8)
            for j in (-1, 1):
                h.block(7.486, 2.714 + 0.857 * j, 0.177, 0.399, 0.109, 0.443, WHITE)
            h.block(7.48, 2.714, 0.604, 0.464, 2.143, 0.083, GREEN)
            h.block(7.677, 2.714, 0.619, 0.078, 2.159, 0.439, GREEN)
        # One score panel oriented towards the playing surface.
        g.block(-5.634, 16.912, 0.617, 3.398, 0.219, 1.603, GREEN)
        panel(g, -5.635, 16.779, 0.711, 3.138, 1.019, IRON)
        face(g, "COURT " + str(number), -5.634, 16.76, 1.847, 1.333, 0.204, IVORY)
        for j in (0, 1):
            panel(g, -5.714, 16.753, 0.802 + j * 0.477, 2.823, 0.384, 178)
            for k in range(3):
                panel(g, -4.529 - 0.332 * k, 16.728, 0.833 + j * 0.477, 0.013, 0.313, GREEN)
        if number >= 14:
            for angle in (0, pi):
                bleachers(g.child(0, 0, angle), 4)
        elif number < 8:
            bleachers(g, 2)
        if number in (4, 5, 6, 7, 14, 15, 16, 17):
            for sign in (-1, 1):
                bed(g, 5.581 * sign, 17.565 if number <= 7 else -17.565, 3.632, 0.631)


def east_gate(f):
    # Low, light service lodge and green perimeter screenings on Church
    # Road. Break at each access and leave the bus stop completely clear.
    g = f.child(84.484, -36.785, radians(-13.71))
    g.block(0, 0, 3.934, 6.846, 16.678, 0.247, GREEN)
    for side in (-1, 1):
        u = 3.423 * side
        g.face((u, -8.342, 4.17), (u, 8.342, 4.17), (0, 8.342, 4.596), (0, -8.342, 4.596), 175)
        for j in range(17):
            y = j * 1.027 - 8.216
            g.rail((u, y, 4.176), (0, y, 4.603), 0.071, STEEL)
        glazing(g, (3.291 * side, -8.152 * side), (3.291 * side, 8.152 * side), 0.882, 2.327)
        g.block(3.246 * side, 0, 0.079, 0.397, 16.332, 0.841, WHITE)
    g.block(0, 0, 4.57, 0.226, 16.709, 0.113, WHITE)
    for a, b in [
        ((80.66, -74.13), (85.69, -54.02)),
        ((87.73, -46.88), (92.27, -28.77)),
        ((92.27, -28.77), (97.339, 7.174)),
        ((98.145, 23.296), (98.548, 38.291)),
        ((99.819, 47.861), (101.283, 103.32)),
    ]:
        edge_frame, length = edge(f, a, b)
        count = round(length / 2.119)
        edge_frame.block(0, 0, 0.071, length, 0.273, 0.416, 173)
        edge_frame.block(0, 0, 0.468, length, 0.083, 1.181, GREEN)
        edge_frame.block(0, 0, 1.619, length, 0.11, 0.079, LINING)
        for i in range(count + 1):
            t = (i / count - 0.5) * length
            edge_frame.block(t, 0, 0.139, 0.111, 0.134, 1.617, GREEN)
            edge_frame.block(t, 0, 1.729, 0.162, 0.162, 0.068, BRASS)
        if length > 15:
            for i in range(1, count, 2):
                t = (i / count - 0.5) * length
                bed(edge_frame, t, 0.665, 3.435, flowers=False)


def media_front(f):
    # Projecting metal fins, shadow gap between the upper floors and open
    # planted ledge opposite Court 14. Keep the Media Centre's curved nose.
    for i in range(2, 15):
        a, b = MEDIA[i : i + 2]
        g, w = edge(f, a, b)
        glazing(f, a, b, 5.666, 3.298)
        n = max(1, round(w / 0.582))
        for z, height in ((4.107, 1.56), (8.759, 0.914), (12.642, 0.918)):
            g.block(0, -0.164, z, w + 0.028, 0.358, height - 0.104, GREEN)
            for j in range(n):
                g.block(w * ((j + 0.5) / n - 0.5), -0.373, z, 0.093, 0.334, height, LINING)
        if w > 18:
            for j in range(8):
                bed(g, (j - 3.5) * 5.135, -0.275, 3.973, 0.54, 9.243, False)


def grounds():
    from mesh import cap

    f = CENTRE.child(0, 0, key=51676)
    # Link the lawns with paved aprons below all mapped paths and service
    # lanes. The intervals at the gates follow the bends of Church Road.
    apron = [
        (-107.62, -48.176),
        (-65.778, -51.691),
        (-66.451, -137.884),
        (49.964, -137.762),
        (81.03, -74.734),
        (92.717, -28.91),
        (98.775, 17.21),
        (101.684, 104.881),
        (80.527, 115.531),
        (33.612, 116.337),
        (-58.732, 126.292),
        (-79.2, 125.82),
        (-79.263, 70.884),
        (-106.184, 66.882),
    ]
    cap([[f.p(x, y, 0.084) for x, y in apron]], 105, f.key)
    # Narrow bands of darker setts mark the standings along the outer courts.
    for x, y, w, d in (
        (-17.1, -57.66, 93.04, 4.043),
        (-13.304, 69.672, 86.761, 1.873),
        (33.744, 68.429, 58.782, 1.593),
        (-59.468, 4.182, 6.688, 81.369),
    ):
        slab(f, x, y, 0.097, w, d, 111)
    for x in (-53, -29, -6, 18.7):
        for side in (-1, 1):
            u = x + side * 3.811
            slab(f, u, -57.66, 0.118, 0.059, 4.013, 106)
            slab(f, u, -55.632, 0.119, 7.463, 0.073, 106)
            slab(f, u, -59.654, 0.121, 0.481, 0.218, 113)
    west_links(f)
    pavilion(f)
    outer_courts(f)
    media_front(f)
    east_gate(f)
