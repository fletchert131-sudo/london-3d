"""Gaumont State and the Foresters' Hall entrance to Kiln Theatre, Kilburn High Road."""

from math import atan2, cos, pi, sin

from bank_forms import Frame
from lettering import letters
from mesh import prism, tri
from shapely.geometry import Polygon
from shapely.ops import unary_union
from wren import ASH, BRONZE, EDGE, IRON, LEAD, SHADE, TRIM, around, block, panel

EXCLUDE = {106358858, 143413447, 77665068}
STATE = Frame(-7852.17, 3502.70, atan2(-16.30, -19.90), key=54300)
KILN = Frame(-8017.26, 3717.595, atan2(-4.48, -6.59), key=54303)
FAIENCE, STOCK, BLACK, RED, STEEL, LAMP = 172, 197, 205, 219, 227, 137

# The two public faces of the State turn through nearly a right angle.
# The narrow Willesden Lane arm connects behind the neighbouring shops.
SCREEN = [
    (44.38, -57.26),
    (56.28, -58.15),
    (56.81, -55.56),
    (59.37, -55.8),
    (65.92, -30.76),
    (74.38, 23.50),
    (69.67, 24.51),
    (71.33, 36.07),
    (56.03, 39.49),
    (43.89, 39.55),
    (37.83, 40.54),
    (37.33, 32.96),
    (33.94, 33.47),
    (28.66, -13.91),
    (37.20, -15.57),
    (37.34, -24.23),
    (35.44, -24.01),
    (36.17, -30.31),
    (41.89, -31.01),
    (41.93, -27.24),
    (46.02, -27.36),
    (45.59, -44.87),
    (56.81, -44.63),
    (56.84, -47.96),
    (55.28, -48.26),
    (55.47, -52.15),
    (44.68, -52.24),
]
FOYER = [
    (3.71, -12.93),
    (19.84, -13.32),
    (20.16, -11.02),
    (22.92, -11.14),
    (24.04, -3.64),
    (30.02, -3.71),
    (31.53, 10.90),
    (24.5, 11),
    (24.53, 12.34),
    (3.71, 12.77),
]
THEATRE = [
    (54.62, -4.89),
    (28.39, -6.05),
    (27.84, -1.15),
    (13.44, -2.79),
    (6.31, -3.42),
    (6.31, 4.21),
    (11.53, 4.39),
    (11.46, 6.08),
    (20.25, 6.46),
    (18.55, 34.46),
    (20.73, 34.74),
    (20.36, 38.79),
    (27.12, 39.32),
    (27.33, 36.72),
    (42.25, 37.30),
    (45.18, 12.71),
    (51.85, 15.26),
]


def plan(f, pts):
    return Polygon([f.p(x, y)[:2] for x, y in pts])


CLEARANCE = unary_union(
    [
        plan(STATE, SCREEN),
        plan(STATE, FOYER),
        plan(KILN, THEATRE),
        plan(STATE, [(-3, -12.81), (-3, 12.81), (4, 12.81), (4, -12.81)]),
        plan(KILN, [(-2, -3.72), (-2, 3.72), (7, 3.72), (7, -3.72)]),
    ]
)


def glazing(g, y, z, w, h, cols, rows, glass=201, casing=IRON):
    panel(g, -0.021, y, z, w, h, glass)
    for j in range(cols + 1):
        block(g, 0.009, y - w / 2 + j * w / cols, z, 0.074 if j in (0, cols) else 0.039, 0.088, h, casing)
    for k in range(rows + 1):
        block(g, -0.056, y, z + k * h / rows, w + 0.054, 0.049, 0.076 if k in (0, rows) else 0.041, casing)


def doors(g, y, w, casing, glass=20):
    glazing(g, y, 0.192, w, 2.717, 2, 1, glass, casing)
    for s in (-1, 1):
        p = y + s * 0.142
        block(g, -0.076, p, 1.073, 0.041, 0.119, 0.66, STEEL)
        for z in (1.095, 1.704):
            block(g, -0.027, p, z, 0.05, 0.133, 0.045, STEEL)
        block(g, -0.012, y + s * w / 4, 0.201, w * 0.489, 0.106, 0.199, casing)
        block(g, -0.035, y + s * w / 4, 1.102, w * 0.492, 0.079, 0.072, casing)
    block(g, -0.019, y, 0.139, w + 0.094, 0.193, 0.059, STEEL)


def sign(g, name, x, z, w, h, serif=False):
    letters(g, name, x, 0, z - 0.034, w, h, 228, weight=0.158, serif=serif)
    letters(g, name, x - 0.075, 0, z, w, h, RED, weight=0.131, serif=serif)


def spire(f, r, z, rise, h):
    f.block(0, 0, z, 2 * r + 0.211, 2 * r + 0.211, 0.174, BLACK)
    f.block(0, 0, z + 0.163, 2 * r + 0.067, 2 * r + 0.067, 0.129, BRONZE)
    for g in around(f, 4):
        tri(g.p(-r, -r, z + 0.291), g.p(-r, r, z + 0.291), g.p(0, 0, z + rise), BRONZE, g.key)
        for j in range(-3, 3):
            g.rail((-r, j * r / 3.0, z + 0.29), (-0.022 * r, j * r / 136, z + rise - 0.012), 0.042, 228)
    f.lathe(
        0,
        0,
        [
            (z + rise - 0.119, 0.183),
            (z + rise + 0.115, 0.184),
            (z + rise + 0.236, 0.099),
            (z + rise + h, 0.065),
        ],
        216,
        12,
    )


def tower(f):
    # Stepped cream faience, dark tube supports and red neon are visible
    # from the road in both directions. The two lower stages have triplets.
    for z, half, h in ((12.09, 4.782, 15.73), (27.81, 3.849, 4.621), (32.42, 3.198, 2.15)):
        f.block(0, 0, z, 2 * half, 2 * half, h, FAIENCE)
        for g in around(f, 4, half):
            for s in (-1, 1):
                block(g, 0.067, s * (half - 0.321), z, 0.626, 0.198, h - 0.201, ASH)
                for d in (-0.11, 0.11):
                    block(g, 0.023, s * (half - 0.321 + d), z, 0.067, 0.181, h - 0.23, FAIENCE)
            if z > 32:
                for j in range(-2, 3):
                    glazing(g, j * 1.167, z + 0.534, 0.709, 0.861, 1, 1, 191)
                    block(g, 0.022, j * 1.167, z + 0.421, 0.89, 0.23, 0.119, TRIM)
            else:
                sep, w, lo, a = (2.082, 1.314, 13.91, 12.981) if z < 20 else (1.774, 1.229, 29.107, 2.546)
                for j in (-1, 0, 1):
                    t = g.child(0, j * sep)
                    glazing(t, 0, lo, w, a, 3, 11 if z < 20 else 2, 191)
                    for s in (-1, 1):
                        block(t, 0.041, s * (w / 2 + 0.117), lo - 0.13, 0.291, 0.24, a + 0.342, TRIM)
                    block(t, 0.022, 0, lo - 0.232, w + 0.453, 0.249, 0.219, ASH)
                    block(t, 0.022, 0, lo + a + 0.054, w + 0.438, 0.232, 0.133, SHADE)
                if z < 20:
                    for s in (-1, 1):
                        block(g, 0.041, s * 4.197, 12.04, 0.96, 0.32, 7.856, ASH)
                        for k in range(3):
                            block(g, -0.198, s * (4.2 + 0.23 * (k - 1)), 12.03, 0.116, 0.179, 7.923, TRIM)
                    block(g, 1.032, 0, 27.729, 9.947, 1.229, 1.568, FAIENCE)
                    block(g, 0.149, 0, 29.253, 10.04, 0.41, 0.154, TRIM)
                    for j in range(-4, 5):
                        block(g, -0.178, j * 0.943, 27.857, 0.039, 0.125, 1.424, 229)
                    for k in (27.966, 28.495, 29.009):
                        block(g, -0.252, 0, k, 7.59, 0.098, 0.041, STEEL)
                    sign(g, "STATE", -0.362, 27.947, 6.928, 1.169, True)
            block(g, 0.042, 0, z + h - 0.341, half * 2 + 0.344, 0.227, 0.199, ASH)
            block(g, 0.054, 0, z + h - 0.151, half * 2 + 0.691, 0.389, 0.196, TRIM)
    spire(f, 3.241, 34.568, 1.314, 1.113)


def state_front(f):
    prism(plan(f, FOYER), 0.073, 14.79, STOCK, f.key, top=LEAD)
    f.block(1.969, 0, 4.31, 3.911, 25.624, 8.006, FAIENCE)
    f.block(6.519, 0, 12.29, 12.63, 24.71, 5.008, FAIENCE)
    f.block(6.591, 0, 17.257, 12.131, 23.788, 0.074, 229)
    for side in (-1, 1):
        f.block(6.311, side * 12.201, 17.221, 12.31, 0.397, 0.339, ASH)
        for j in range(3):
            f.block(6.11, side * (5.413 + 1.471 * j), 17.318, 11.163, 0.078, 0.100, EDGE)
        for j in range(4):
            f.block(16.031 + j * 1.087, 7.34 * side, 14.765, 0.891, 3.271, 0.484, 229)
            f.block(16.031 + j * 1.087, 7.34 * side, 15.211, 0.981, 3.437, 0.091, STEEL)
    # Blank advertising panel, mounting eyes, and scalloped railing.
    block(f, 0.055, 0, 6.311, 20.052, 0.138, 5.003, 203)
    for z in (6.203, 11.308, 12.23):
        block(f, 0.018, 0, z, 20.364, 0.221, 0.107, ASH)
    for side in (-1, 1):
        for z in (6.482, 8.996, 11.112):
            block(f, -0.041, 4.965 * side, z, 0.291, 0.239, 0.181, BRONZE)
        for y in (2.233, 4.612, 7.591, 8.708, 9.825):
            glazing(f, y * side, 4.702, 0.911, 1.344, 1, 1)
    glazing(f, 0, 4.699, 0.979, 1.37, 1, 1)
    for i in range(-7, 8):
        y = i * 1.36
        for s in (-1, 1):
            f.rail((-0.302, y + s * 0.218, 12.274), (-0.302, y + s * 0.396, 11.764), 0.078, EDGE)
            block(f, 0.018, y + s * 0.501, 11.628, 0.183, 0.283, 0.23, TRIM)
        block(f, -0.229, y, 12.239, 0.467, 0.18, 0.133, TRIM)
        block(f, -0.199, y + 0.677, 11.707, 0.57, 0.147, 0.083, EDGE)
    for s in (-1, 1):
        p = f.child(1.129, 11.536 * s)
        p.block(0, 0, 0.117, 2.646, 2.652, 18.402, FAIENCE)
        spire(p, 1.349, 18.488, 0.573, 1.022)
        for d in (-1, 1):
            block(p, -1.28, d * 0.994, 0.253, 0.171, 0.122, 18.194, TRIM)
            block(p, -1.29, d * 1.201, 0.258, 0.122, 0.086, 18.188, ASH)
        for i in range(5):
            block(p, -1.308, (i - 2) * 0.283, 16.134, 0.093, 0.108, 1.968 - abs(i - 2) * 0.288, TRIM)
        for j in range(4):
            y = s * (5.322 + 1.29 * j)
            block(f, 0.251, y, 12.286, 0.523, 0.569, 5.447, BLACK)
            block(f, -0.209, y, 12.332, 0.322, 0.197, 5.644, 228)
            for k in range(9):
                block(f, -0.355, y, 12.421 + k * 0.608, 0.328, 0.063, 0.028, BLACK)
        block(f, 0.211, 10.117 * s, 0.184, 0.317, 0.372, 12.23, TRIM)
        f.block(2.873, 11.649 * s, 0.086, 2.333, 2.363, 4.334, ASH)
    tower(f.child(4.591, 0, key=54301))
    # Deep entrance recess, glazed door sets, illuminated coffered soffit.
    for i in range(-4, 5):
        t = f.child(3.673, i * 2.217)
        doors(t, 0, 2.194, BRONZE, 191)
        glazing(t, 0, 2.971, 2.151, 1.151, 2, 1, 191, BRONZE)
    f.block(1.313, 0, 0.093, 5.241, 20.069, 0.089, 105)
    f.block(0.963, 0, 4.131, 5.724, 24.542, 0.244, EDGE)
    f.block(-1.817, 0, 4.182, 0.337, 24.579, 1.344, 228)
    for z in (4.157, 5.493):
        f.block(-1.819, 0, z, 0.551, 24.694, 0.126, STEEL)
    for i in range(-10, 11):
        block(f, -1.941, 1.159 * i, 4.245, 1.119, 0.071, 1.243, 229)
    for i in range(-5, 6):
        for x in (-1.22, 0.763, 2.711):
            f.block(x, i * 1.801, 4.068, 1.383, 1.238, 0.089, 203)
            f.lathe(x, i * 1.801, [(4.019, 0.104), (4.072, 0.157)], LAMP, 8)
    for s in (-1, 1):
        f.block(0.976, 12.178 * s, 4.168, 5.914, 0.274, 1.321, 228)
        f.block(0.463, 12.189 * s, 5.412, 5.073, 0.289, 0.112, STEEL)


def auditorium(f):
    prism(plan(f, SCREEN), 0.086, 11.934, STOCK, f.key, top=LEAD)
    # The long walls splay apart behind the foyer. Vault a shallow barrel
    # across the auditorium and leave the fly tower and escape stairs square.
    a = f.child(49.524, -18.02, -0.134)
    a.block(0, 13.154, 11.912, 33.482, 41.212, 6.69, STOCK)
    a.block(0, 13.154, 18.467, 33.791, 41.421, 0.29, SHADE)
    for j in range(-10, 10):
        x, y = j * 1.68, (j + 1) * 1.68
        z = 18.743 + 3.712 * (1 - (j / 10) ** 2)
        t = 18.743 + 3.712 * (1 - ((j + 1) / 10) ** 2)
        a.face((x, -7.51, z), (x, 33.818, z), (y, 33.818, t), (y, -7.51, t), 229)
        a.rail((x, -7.511, z), (x, 33.819, z), 0.076, EDGE)
        for u in (-7.51, 33.818):
            a.face((x, u, 18.627), (x, u, z), (y, u, t), (y, u, 18.627), STOCK)
    a.block(0, 42.211, 11.887, 29.711, 16.932, 11.689, STOCK)
    a.block(0, 42.212, 23.533, 30.113, 17.262, 0.382, LEAD)
    for i in range(-2, 3):
        a.block(i * 4.609, 42.223, 23.891, 2.347, 2.644, 0.78, 229)
        a.block(i * 4.609, 42.223, 24.648, 2.566, 2.89, 0.26, EDGE)
    for s in (-1, 1):
        g = a.child(s * 16.745, 13.15, pi if s > 0 else 0)
        for i in range(-4, 5):
            block(g, 0.065, i * 4.898, 11.957, 0.493, 0.43, 6.536, 197)
            if i != 4:
                glazing(g, 2.392 + i * 4.898, 15.731, 1.351, 1.396, 3, 2)
    for i, pt in enumerate(SCREEN):
        x, y = SCREEN[i - 1]
        u, v = pt
        w = ((u - x) ** 2 + (v - y) ** 2) ** 0.5
        if w < 5 or i in (1, 13, 14, 15):
            continue
        g = f.child((x + u) * 0.5, (y + v) * 0.5, atan2(u - x, y - v))
        block(g, 0.052, 0, 11.812, w, 0.272, 0.286, ASH)
        n = int(w // 4.1)
        for j in range(n):
            k = (j + 0.5 - n / 2) * w / n
            if j % 3 == 1 or n == 1:
                doors(g, k, 1.808, IRON, 210)
                block(g, 0.023, k, 3.05, 2.208, 0.62, 0.209, EDGE)
            for z in (4.542, 8.241):
                glazing(g, k, z, 1.118, 1.611, 2, 3)
                block(g, 0.041, k, z - 0.131, 1.392, 0.216, 0.146, ASH)
    g = f.child(50.33, -57.711, pi / 2 - 0.075)
    block(g, 0.103, 0, 0.124, 11.949, 0.369, 12.361, FAIENCE)
    for j in range(-2, 3):
        t = g.child(-0.269, j * 2.251)
        doors(t, 0, 1.934, BRONZE, 191)
        glazing(t, 0, 3.791, 1.528, 7.811, 3, 7, 191)
        for s in (-1, 1):
            block(t, 0.035, s * 0.861, 3.582, 0.177, 0.248, 8.219, TRIM)
    block(g, -0.221, 0, 3.084, 11.634, 1.13, 0.436, EDGE)
    block(g, -0.227, 0, 12.086, 12.147, 0.486, 0.329, TRIM)


def hall(f):
    # Recessed centre beneath a segmental pediment. The original Foresters'
    # Hall inscription and the replacement red letters sit on separate courses.
    f.block(3.391, 0, 3.248, 6.712, 7.716, 4.701, ASH)
    f.block(3.416, 0, 7.881, 6.672, 7.617, 0.231, LEAD)
    for s in (-1, 1):
        f.block(3.251, 3.713 * s, 0.112, 6.509, 0.338, 3.193, ASH)
        for z in range(8):
            block(f, 0.081, s * 3.715, 0.182 + 0.425 * z, 0.341, 0.141, 0.392, TRIM)
    for i in (-1, 0, 1):
        w = 2.257 if i == 0 else 1.029
        g = f.child(0, 2.269 * i)
        glazing(g, 0, 4.539, w, 2.433, 1, 1, 191)
        block(g, 0.048, 0, 6.349, w, 0.179, 0.086, 228)
        if i == 0:
            block(g, 0.025, 0, 6.389, 0.083, 0.146, 0.59, IRON)
        for s in (-1, 1):
            block(g, 0.065, s * (w / 2 + 0.093), 4.434, 0.145, 0.219, 2.686, SHADE)
            block(g, 0.026, s * (w / 2 + 0.173), 4.426, 0.071, 0.214, 2.692, TRIM)
    for s in (-1, 1):
        for y in (1.47, 3.193):
            block(f, 0.071, y * s, 4.406, 0.452, 0.286, 2.734, TRIM)
            block(f, 0.024, y * s, 7.074, 0.528, 0.342, 0.172, ASH)
            block(f, 0.05, y * s, 7.247, 0.472, 0.331, 0.453, TRIM)
            f.disk(-0.309, y * s, 7.473, 0.161, 203)
            block(f, 0.031, y * s, 7.671, 0.547, 0.388, 0.213, ASH)
        block(f, 0.041, 3.627 * s, 4.402, 0.435, 0.19, 3.477, ASH)
        for j in range(10):
            block(f, 0.039, 3.657 * s, 4.451 + j * 0.329, 0.424, 0.235, 0.311, TRIM)
    for z, w, d, h, m in (
        (3.217, 7.688, 0.236, 0.184, TRIM),
        (4.149, 7.681, 0.237, 0.113, ASH),
        (4.254, 7.788, 0.32, 0.129, TRIM),
        (7.004, 6.487, 0.231, 0.106, ASH),
        (7.682, 7.591, 0.294, 0.128, TRIM),
        (7.909, 7.981, 0.446, 0.165, TRIM),
        (8.068, 8.07, 0.515, 0.117, EDGE),
    ):
        block(f, 0.05, 0, z, w, d, h, m)
    for j in range(-22, 23):
        block(f, -0.162, j * 0.166, 7.801, 0.084, 0.206, 0.109, ASH)
    f.block(0.327, 0, 8.106, 0.642, 6.911, 0.585, ASH)
    f.block(0.237, 0, 8.211, 0.616, 3.324, 1.422, TRIM)
    for s in (-1, 1):
        t = f.child(0, s * 1.341)
        block(t, 0.098, 0, 8.211, 0.34, 0.347, 1.214, ASH)
        t.disk(-0.294, 0, 8.997, 0.097, SHADE)
        block(t, 0.032, 0, 9.286, 0.476, 0.404, 0.132, TRIM)
        f.lathe(0.262, s * 3.181, [(8.643, 0.204), (8.827, 0.171), (9.018, 0.043)], ASH, 9)
        f.block(0.211, s * 2.437, 8.643, 0.603, 2.243, 0.083, TRIM)
        f.block(0.221, s * 1.34, 9.457, 0.691, 0.713, 0.154, TRIM)
        for j in range(8):
            a = j * pi / 16
            b = (j + 1) * pi / 16
            t.rail(
                (-0.081, s * (0.254 + 0.426 * (1 - cos(a))), 9.137 - 0.43 * sin(a)),
                (-0.081, s * (0.254 + 0.426 * (1 - cos(b))), 9.137 - 0.43 * sin(b)),
                0.132,
                TRIM,
            )

    def arch(t, r, x):
        return x, r * sin(t), 8.967 + r * cos(t)

    for j in range(-14, 14):
        a, b = j * 0.067, (j + 1) * 0.067
        for x in (-0.066, 0.548):
            tri(f.p(x, 0, 8.982), f.p(*arch(a, 1.188, x)), f.p(*arch(b, 1.188, x)), TRIM, f.key)
        f.face(
            arch(a, 1.188, -0.066), arch(b, 1.188, -0.066), arch(b, 1.188, 0.549), arch(a, 1.188, 0.549), LEAD
        )
        f.rail(arch(a, 1.18, -0.161), arch(b, 1.18, -0.161), 0.111, ASH)
        f.rail(arch(a, 1.159, -0.224), arch(b, 1.159, -0.224), 0.047, TRIM)
    for j, ch in enumerate("FORESTERS"):
        a = (4 - j) * 0.163
        y = 0.837 * sin(a)
        z = 8.93 + 0.828 * cos(a)
        letters(f, ch, -0.159, y, z, 0.103, 0.151, SHADE, serif=True)
    letters(f, "HALL", -0.155, 0, 9.107, 0.715, 0.193, SHADE, serif=True)
    block(f, -0.032, 0, 8.548, 1.789, 0.091, 0.274, ASH)
    for s in (-1, 1):
        block(f, -0.108, s * 0.732, 8.464, 0.213, 0.17, 0.226, TRIM)
    sign(f, "KILN THEATRE", -0.169, 3.657, 2.681, 0.296)


def cafe(f):
    # Timber counter, open vestibule and suspended bulbs seen through the
    # dark aluminium shopfront. The tall right hand bay leads to the foyer.
    f.block(3.151, 0, 0.106, 6.472, 7.219, 0.098, 105)
    f.block(3.298, 0, 3.148, 6.289, 7.292, 0.161, 203)
    f.block(3.314, -1.481, 0.204, 6.382, 0.116, 2.991, 196)
    f.block(3.249, -3.491, 0.181, 6.421, 0.123, 2.962, 196)
    block(f, 6.298, 0, 0.219, 6.927, 0.131, 3.01, 180)
    letters(f, "KILN", 6.111, -2.501, 1.184, 1.23, 0.492, RED, weight=0.127)
    for i in range(9):
        block(f, -0.011, 0, 2.597 + 0.069 * i, 7.058, 0.148, 0.051, 228)
    block(f, 0.057, 0, 2.427, 7.091, 0.229, 0.167, IRON)
    for i, y in enumerate((-3.49, -1.457, -0.846, 0.262, 1.25, 2.261, 3.384)):
        block(f, 0.012, y, 0.178, 0.102, 0.132, 3.079, 228)
        if i in (3, 4, 5):
            block(f, 0.014, y, 0.191, 0.098, 0.146, 0.262, BRONZE)
    block(f, 0.096, -1.11, 0.183, 0.646, 0.196, 2.27, 228)
    block(f, -0.12, -1.117, 1.413, 0.453, 0.06, 0.409, IRON)
    letters(f, "KILN", -0.204, -1.121, 1.562, 0.319, 0.129, LAMP)
    # Open sliding panels and glazed door leaves against the reveals.
    for s in (-1, 1):
        t = f.child(0.077, -2.482 + 0.923 * s, -s * pi / 2)
        glazing(t, -s * 0.472, 0.272, 0.921, 2.003, 1, 1, 191, 228)
    f.block(3.48, 1.134, 0.201, 0.941, 3.632, 0.892, 180)
    for j in range(41):
        block(f, 3.016, 1.127 + (j - 20) * 0.087, 0.212, 0.059, 0.061, 0.837, 208)
    f.block(3.501, 1.112, 1.063, 1.085, 3.729, 0.073, STEEL)
    for j in range(4):
        y = 0.394 + j * 0.743
        f.lathe(3.23, y, [(1.136, 0.264), (1.173, 0.244), (1.269, 0.199)], 186, 10)
        f.lathe(3.23, y, [(1.269, 0.069), (1.332, 0.061)], 203, 8)
    for j in range(4):
        f.block(5.614, 1.221, 1.052 + 0.413 * j, 0.562, 3.943, 0.069, 228)
        for i in range(17):
            y = 2.893 - i * 0.209
            z = 1.099 + j * 0.413
            f.lathe(
                5.489,
                y,
                [(z, 0.052), (z + 0.179, 0.054), (z + 0.221, 0.026), (z + 0.286, 0.025)],
                (183, 208, 204, 224)[(i + j * j) % 4],
                5,
            )
    for s in (-1, 1):
        for j in range(6):
            x = 0.426 + j * 1.096
            f.lathe(
                x,
                -2.481 + 0.773 * s,
                [(2.968, 0.042), (3.013, 0.079), (3.107, 0.062), (3.133, 0.019)],
                LAMP,
                8,
            )
            f.block(x, -2.481 + 0.773 * s, 3.119, 0.094, 0.106, 0.098, 228)
    for i in range(4):
        y = 2.922 - i * 0.952
        f.block(2.399, y, 2.494, 0.026, 0.023, 0.709, IRON)
        f.lathe(2.399, y, [(2.328, 0.169), (2.48, 0.069), (2.521, 0.029)], BRONZE, 9)
        f.lathe(2.399, y, [(2.306, 0.092), (2.357, 0.093)], LAMP, 8)
    for i in range(3):
        y = 2.879 - i * 1.497
        f.lathe(0.633, y, [(0.217, 0.285), (0.248, 0.228), (0.282, 0.059), (0.813, 0.051)], IRON, 10)
        f.lathe(0.633, y, [(0.806, 0.433), (0.866, 0.422)], 208, 16)
        f.block(0.599, y, 0.865, 0.193, 0.143, 0.031, 203)
    for i in range(3):
        y = 0.822 * i + 0.177
        f.lathe(-1.669, y, [(0.261, 0.204), (0.307, 0.171), (0.989, 0.03)], IRON, 8)
        f.lathe(-1.669, y, [(0.976, 0.359), (1.021, 0.361)], 208, 12)
    for y in (2.859, -0.757):
        for s in (-1, 1):
            f.rail((-1.228 + s * 0.253, y, 0.19), (-1.228 - s * 0.217, y, 1.062), 0.05, IRON)
        block(f, -1.021, y, 0.292, 0.531, 0.328, 0.747, 228)
        letters(f, "KILN", -1.389, y, 0.733, 0.426, 0.131, LAMP)
        letters(f, "CAFE", -1.392, y, 0.517, 0.347, 0.104, RED)


def cinema(f):
    prism(plan(f, THEATRE), 0.062, 7.181, 196, f.key, top=229)
    g = f.child(31.731, 21.301, 0.067)
    g.block(0, 0, 7.106, 22.191, 28.65, 4.721, 196)
    g.block(0, 0, 11.741, 22.693, 28.911, 0.391, LEAD)
    for s in (-1, 1):
        side = g.child(s * 11.091, 0, pi if s > 0 else 0)
        for j in range(-5, 6):
            glazing(side, j * 2.529, 8.194, 1.429, 2.303, 2, 2, 201)
            block(side, 0.031, j * 2.529, 8.029, 1.65, 0.26, 0.17, TRIM)
    for j in range(-8, 9):
        g.block(1.129 * j, 0, 12.119, 0.052, 28.804, 0.067, EDGE)
    t = f.child(40.51, 4.341, 0.083)
    t.block(0, 0, 7.063, 22.741, 16.831, 6.961, STOCK)
    t.block(0, 0, 13.992, 22.955, 17.133, 0.282, LEAD)
    for i in (-1, 0, 1):
        t.block(5.132 * i, 0, 14.252, 2.989, 4.421, 1.476, 227)
        for j in range(8):
            t.block(5.132 * i, 0.47 * (j - 3.5), 15.721, 2.703, 0.219, 0.127, EDGE)
    # Buckley Road doors and canopy follow the skewed end of the cinema.
    g = f.child(23.74, 39.055, -pi / 2 + 0.078)
    block(g, 0.074, 0, 0.166, 6.651, 0.093, 6.996, 227)
    for j in range(22):
        block(g, 0.016, 0, 0.237 + j * 0.311, 6.613, 0.079, 0.024, 203)
    doors(g.child(-0.089, 0), 0, 2.597, 228)
    for s in (-1, 1):
        glazing(g.child(-0.084, 0), s * 2.141, 0.223, 1.578, 2.673, 2, 1, 191)
        g.lathe(-2.028, 2.777 * s, [(0.154, 0.147), (3.114, 0.139)], STEEL, 12)
        g.block(-0.961, s * 3.036, 0.18, 1.412, 0.634, 0.566, 215)
        for j in range(4):
            g.lathe(-1.462 + j * 0.329, s * 3.041, [(0.672, 0.12), (0.862, 0.261), (1.141, 0.118)], 210, 7)
    g.block(-1.244, 0, 3.071, 2.922, 6.811, 0.262, 203)
    for j, ch in enumerate("KLN"):
        a = (1.11, -0.161, -1.121)[j]
        letters(g, ch, -0.199, a, 3.829, 0.818, 1.019, RED, weight=0.13)
    for j, ch in enumerate("CINEMA"):
        letters(g, ch, -0.202, 0.469, 4.703 - 0.176 * j, 0.142, 0.146, RED, weight=0.141)
    glazing(g.child(-0.093, 0), 0, 5.103, 5.971, 1.694, 6, 1, 191)
    for s in (-1, 1):
        block(g, 0.016, s * 3.093, 3.272, 0.271, 0.237, 3.649, 228)


CAMERAS = [
    ("Gaumont State", STATE.p(-15.3, -10.45, 2.74), STATE.p(0.14, 0, 11.82), 79),
    ("State tower", STATE.p(-11, 23, 32), STATE.p(4, 0, 26), 48),
    ("State entrance", STATE.p(-11, -7, 1.82), STATE.p(1.213, 0, 3.96), 47),
    ("Kilburn High Road", STATE.p(-33, -45, 38), STATE.p(15, 0, 14), 48),
    ("Kiln Theatre", KILN.p(-14.54, 1.17, 1.916), KILN.p(0.012, 0, 4.97), 43),
    ("Kiln cafe", KILN.p(-5.66, -1.811, 1.811), KILN.p(0.217, -0.143, 2.036), 47),
    ("Kiln Cinema", KILN.p(24.82, 48.425, 1.933), KILN.p(24.129, 38.927, 3.433), 51),
]


def run():
    state_front(STATE)
    auditorium(STATE.child(0, 0, key=54302))
    hall(KILN)
    cafe(KILN)
    cinema(KILN.child(0, 0, key=54304))
