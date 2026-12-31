"""259–265 Kilburn High Road, from the September 2024 Buckley Road views."""

from math import pi

from mesh import tri
from shrubs import shrub
from stockedge import casting, disc, elevation, fence, pane

EXCLUDE = {309215642, 309215643, 309215644, 309215645}
F, _ = elevation((-7999.18, 3692.85), (-8002.51, 3697.36), 65400)
CAMERAS = [
    F.view("Buckley Road corner", (-17.1, -14.5, 1.86), (1.84, 1.98, 4.96), 35),
    F.view("James Crook", (-9.9, -3.34, 1.86), (-0.4, 3.35, 3.64), 51),
    F.view("Round the Clock", (7.41, -14.252, 1.84), (12.41, -1.21, 4.75), 49),
    F.view("Kilburn shop windows", (20.58, -6.93, 1.78), (14.22, -1.12, 2.43), 51),
    F.view("Buckley roofscape", (-12, -8, 22.4), (7, 5, 6), 47),
]
STOCK, DARK, SLATE, METAL, COPING = 197, 200, 19, 221, 212
BLACK, IRON, WHITE, PAINT, GLASS, LAMP = 205, 204, 222, 203, 201, 214
WINE, NAVY, BLUE, RED, GOLD, BRASS = 223, 185, 215, 226, 217, 186


def hip(f, w, d, z, rise=1.32, front=-0.24):
    a, b, c, e = [(x, y, z) for x, y in [(0, front), (w, front), (w, d), (0, d)]]
    u, v = (w * 0.49, d * 0.365, z + rise), (w * 0.49, d * 0.64, z + rise)
    for p, q, r in ((a, b, u), (c, e, v)):
        tri(f.p(*p), f.p(*q), f.p(*r), SLATE, f.k)
        for t in (p, q):
            f.bar(t, r, 0.059, METAL)
    f.plate(b, c, v, u, SLATE)
    f.plate(e, a, u, v, SLATE)
    f.bar(u, v, 0.094, METAL)
    f.b(w / 2, (front + d) / 2, z - 0.166, w, d - front, 0.166, PAINT)
    f.b(w / 2, front, z - 0.074, w, 0.105, 0.098, BLACK)


def stack(f, x, y, z, h):
    f.b(x, y, z, 0.449, 1.63, h, STOCK)
    f.b(x, y, z + h - 0.083, 0.549, 1.719, 0.131, DARK)
    for j in (-1, 1):
        casting(f).lathe(
            x,
            y + j * 0.482,
            [
                (z + h + 0.027, 0.139),
                (z + h + 0.361, 0.105),
                (z + h + 0.378, 0.141),
                (z + h + 0.426, 0.141),
            ],
            PAINT if j == 1 else 199,
            9,
        )


def sash(f, x, z, h, first, blind=False, guard=False):
    if not blind:
        pane(f, x, z, 1.026, h, WHITE, 0)
        f.b(x, -0.074, z + h * 0.49, 1.014, 0.084, 0.066, WHITE)
        for s in (-1, 1):
            f.wall(x + s * 0.158, -0.081, z + 0.048, 0.024, h - 0.096, WHITE)
        for level in (0.25, 0.75):
            f.wall(x, -0.085, z + level * h, 0.97, 0.025, WHITE)
    else:
        f.b(x, -0.061, z - 0.074, 1.29, 0.163, 0.078, PAINT)
    for s in (-1, 1):
        f.b(x + 0.581 * s, -0.054, z - 0.043, 0.137, 0.171, h + 0.117, PAINT)
    f.b(x, -0.089, z + h, 1.327, 0.197, 0.115, PAINT)
    if first:
        f.b(x, -0.121, z + h + 0.102, 1.413, 0.254, 0.083, WHITE)
        f.b(x, -0.16, z + h + 0.178, 1.52, 0.342, 0.062, PAINT)
    if guard:
        f.b(x, -0.175, z - 0.106, 1.627, 0.45, 0.096, WHITE)
        fence(f.at(0, -0.373), x - 0.73, x + 0.73, 0.656, z - 0.017)
        for s in (-1, 1):
            fence(f.at(x + s * 0.73, -0.342, pi / 2), 0, 0.342, 0.656, z - 0.017)


def terrace(f, w, finish, number):
    # The retail bays project 1.65 m in front of the old domestic wall.
    f.b(w / 2, 3.923, 2.718, w, 7.846, 6.08, finish)
    f.b(w / 2, -0.806, 2.707, w, 1.679, 0.789, PAINT)
    f.b(w / 2, -0.77, 3.462, w - 0.038, 1.795, 0.099, COPING)
    f.b(w / 2, 3.919, 0.047, w - 0.019, 7.816, 2.689, STOCK)
    for j in (0, 1):
        x = w * (0.244 + 0.507 * j)
        for k, (z, h) in enumerate(((3.742, 1.796), (6.627, 1.553))):
            sash(f.at(0, 0, index=1 + j + 2 * k), x, z, h, k == 0)
    f.b(w - 0.102, -0.053, 3.577, 0.081, 0.118, 5.096, IRON)
    hip(f, w, 7.888, 8.856)
    stack(f, w - 0.332, 3.192, 8.807, 1.991 if number != 263 else 2.337)


def shop(f, w, num):
    # A short fitted interior and open door. Shelf labels and fittings are illustrative.
    edge = {261: NAVY, 263: RED, 265: BLACK}[num]
    f.b(w * 0.5, 0.778, 0.09, w - 0.033, 1.731, 0.069, 212)
    for x in (0.096, w - 0.096):
        f.b(x, 0.824, 0.125, 0.186, 1.65, 2.607, PAINT)
    f.wall(w / 2, 1.64, 0.154, w - 0.32, 2.578, BLACK)
    for x in (0.22, 1.381, w - 0.23):
        f.b(x, -0.026, 0.154, 0.117, 0.174, 2.591, edge)
    f.b(0.801, 0.485, 0.163, 1.041, 0.11, 2.471, IRON)
    f.wall(0.805, 0.42, 0.452, 0.924, 1.837, GLASS)
    f.b(1.163, 0.331, 0.768, 0.039, 0.194, 0.472, 227)
    f.sign(str(num), 0.81, 0.409, 2.103, 0.393, 0.123, WHITE)
    span = w - 1.681
    mid = 1.381 + span * 0.5
    f.b(mid, 0.077, 0.146, span, 0.23, 0.35, edge)
    f.b(mid, 0.504, 2.581, span - 0.068, 0.155, 0.108, LAMP)
    if num == 263:
        for j in range(3):
            x = 1.436 + (j + 0.5) * span / 3
            f.wall(x, 0.19, 0.421, span / 3 - 0.016, 2.207, GLASS)
            f.b(x - span / 6, 0.147, 0.448, 0.066, 0.141, 2.197, RED)
            f.wall(x, 0.167, 0.722, 0.731, 1.263, WHITE)
            f.wall(x, 0.154, 1.736, 0.732, 0.221, BLUE)
            for k in range(4):
                f.wall(x, 0.15, 0.923 + 0.128 * k, 0.469 + 0.04 * (k % 2), 0.051, IRON)
        f.b(mid, -0.255, 2.47, span + 0.32, 0.63, 0.21, RED)
    else:
        n = 9 if num == 261 else 7
        for k in range(4):
            z = 0.52 + 0.478 * k
            f.b(mid, 0.53, z, span, 0.741, 0.061, 227)
            for j in range(n):
                x = 1.386 + (j + 0.5) * span / n
                m = (217, 224, 188, 226, 222, 199)[(3 * j + j // 2 + k) % 6]
                h = 0.247 + 0.044 * ((k + j) % 3)
                if num == 261:
                    f.b(x, 0.428, z + 0.028, 0.181, 0.166, h, m)
                    f.wall(x, 0.336, z + 0.093, 0.164, 0.084, PAINT)
                else:
                    f.wall(x, 0.35, z + 0.044, 0.42, 0.358, m)
                    f.wall(x, 0.333, z + 0.079, 0.19, 0.273, BLACK)
                    f.wall(x, 0.322, z + 0.107, 0.127, 0.221, 201)
        f.b(mid, 0.055, 0.483, 0.064, 0.096, 2.164, edge)
    f.b(w / 2, -0.104, 2.686, w - 0.09, 0.318, 0.889, WHITE if num == 263 else edge)
    if num == 261:
        for x in (0.571, w - 0.571):
            disc(f, x, -0.276, 3.119, 0.321, PAINT, 16)
            f.sign("24", x, -0.291, 3.018, 0.418, 0.211, NAVY)
        f.sign("ROUND", w / 2, -0.284, 3.163, 1.96, 0.291, WHITE, 0.168)
        f.sign("THE CLOCK", w / 2, -0.284, 2.805, 2.632, 0.263, WHITE, 0.162)
        f.b(w * 0.5, -0.31, 2.535, w - 0.297, 0.629, 0.147, NAVY)
        f.b(w * 0.5, -0.629, 2.541, w - 0.345, 0.053, 0.042, BRASS)
    elif num == 263:
        f.sign("IFTIN EXPRESS", w / 2, -0.275, 3.036, 3.776, 0.296, BLUE, 0.167)
        f.wall(w / 2, -0.279, 2.802, 3.705, 0.078, RED)
    else:
        f.sign("FONE VAPE", w / 2, -0.286, 3.153, 3.242, 0.304, WHITE, 0.169)
        f.sign("MOBILE PHONE REPAIRS", w / 2, -0.286, 2.902, 3.254, 0.124, WHITE)
        f.wall(w / 2, -0.281, 2.766, 2.473, 0.032, GOLD)
        f.b(0.279, -0.53, 3.436, 0.111, 1.184, 0.791, BLACK)
        for s in (-1, 1):
            g = f.at(0.279, -0.54, s * pi / 2)
            g.sign("FONE", 0, -0.075, 3.879, 0.86, 0.226, WHITE)
            g.sign("VAPE", 0, -0.075, 3.547, 0.797, 0.201, GOLD)


def masonry(f, a, b, tall=1.036):
    f.b((a + b) / 2, 0, 0.047, b - a, 0.274, tall, STOCK)
    f.b((a + b) / 2, 0.002, tall + 0.044, b - a + 0.011, 0.314, 0.096, DARK)
    f.b((a + b) / 2, 0, tall + 0.138, b - a + 0.013, 0.324, 0.037, COPING)


def pier(f, x):
    f.b(x, 0, 0.044, 0.441, 0.419, 1.326, STOCK)
    f.b(x, 0, 1.368, 0.484, 0.465, 0.119, DARK)
    f.b(x, 0, 1.481, 0.497, 0.484, 0.047, COPING)


def court(f):
    # Through gate opposite the display and a second one at the side door.
    front = f.at(0, -3.8)
    side = f.at(-4, 0, -pi / 2)
    masonry(front, -4, 1.867)
    masonry(front, 3.786, 5.23)
    for x in (-4, 1.876, 3.784, 5.213):
        pier(front, x)
    fence(front.at(0, 0.021), 2.07, 3.58, 1.313, 0.176)
    masonry(f.at(5.21, -3.707, pi / 2), 0, 1.886)
    masonry(side, -4.01, 3.79)
    masonry(side, -8.48, -5.996)
    for x in (-8.472, -5.958, -4.055):
        pier(side, x)
    fence(side.at(0, -0.022), -5.76, -4.256, 1.406, 0.142)
    # Close-boarded fence and higher wall to the rear.
    side.b(-11.348, 0, 0.049, 5.71, 0.147, 1.879, 208)
    for j in range(34):
        side.wall(-8.57 - j * 0.166, -0.086, 0.089, 0.016, 1.824, 200)
    masonry(side, -18.597, -14.187, 1.948)
    f.flat(0.803, -1.847, 0.167, 9.531, 3.715, 105)
    for x, y, w, d in (
        (-1.967, 4.029, 3.991, 8.058),
        (-2.476, 11.09, 2.972, 6.064),
        (-1.071, 16.318, 5.782, 4.392),
    ):
        f.flat(x, y, 0.153, w, d, 111)
    for x in (-2.42, -1.59, 4.367, 4.856):
        shrub(f, x, -3.07, 0.174, 0.78, 0.817, 1.306 + 0.09 * x)


def hood(f, x, y, z, w, d):
    # Dark glazed lantern roofs over the independent entrances.
    q = f.at(x, y)
    q.b(0, 0, z - 0.076, w, d, 0.084, IRON)
    a, b, c, e = [
        (u * w / 2, v * d / 2, z) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))
    ]
    for left, right in ((a, b), (b, c), (c, e), (e, a)):
        tri(q.p(*left), q.p(*right), q.p(0, 0, z + 0.323), METAL, q.k)
        q.bar(left, (0, 0, z + 0.323), 0.042, IRON)


def entrance(g):
    # Buckley Road vestibule and high wrought-iron sign frame.
    g.wall(6.374, -0.08, 0.147, 2.369, 2.461, GLASS)
    g.b(6.374, -0.576, 0.244, 2.132, 1.107, 2.497, GLASS)
    for x in (5.337, 5.909, 6.838, 7.41):
        g.b(x, -1.145, 0.195, 0.087, 0.124, 2.581, IRON)
    for x in (5.34, 7.407):
        for y in (-0.116, -0.558):
            g.b(x, y, 0.212, 0.123, 0.072, 2.514, IRON)
    for z in (0.193, 2.196, 2.618):
        g.b(6.374, -1.161, z, 2.173, 0.111, 0.086, IRON)
    g.b(6.687, -1.235, 1.046, 0.051, 0.083, 0.372, BRASS)
    hood(g, 6.374, -0.622, 2.761, 2.392, 1.357)
    for x in (4.945, 7.783):
        g.b(x, -1.509, 0.134, 0.063, 0.064, 3.593, IRON)
    for z in (2.816, 3.173, 3.474):
        g.b(6.367, -1.521, z, 2.877, 0.041, 0.033, BRASS)
    for i in range(12):

        def pt(k):
            return (4.947 + k * 0.236, -1.534, 3.528 + 0.385 * (1 - ((k - 6) / 6) ** 2))

        g.bar(pt(i), pt(i + 1), 0.039, BRASS)
    for line, z, width in [
        ("JAMES CROOK", 3.521, 2.152),
        ("FUNERAL", 3.233, 1.661),
        ("DIRECTORS", 2.88, 2.122),
    ]:
        g.sign(line, 6.368, -1.568, z, width, 0.185, 187)
    # Side door, lattice porch and short flight of steps.
    g.wall(2.659, -0.065, 0.32, 1.214, 2.08, IRON)
    g.wall(2.659, -0.078, 0.804, 0.876, 1.403, GLASS)
    g.b(3.036, -0.126, 1.268, 0.081, 0.11, 0.08, BRASS)
    for j in range(3):
        g.b(2.667, -0.573, 0.135 + 0.123 * j, 1.558, 1.806 - 0.3 * j, 0.13, COPING)
    hood(g, 2.668, -0.532, 2.484, 1.935, 1.24)
    for x in (1.963, 3.369):
        for s in (-1, 1):
            g.b(x + 0.087 * s, -1.014, 0.218, 0.046, 0.046, 2.233, WHITE)
            for j in range(5):
                g.bar(
                    (x + 0.087 * s, -1.015, 0.43 + j * 0.388),
                    (x - 0.087 * s, -1.015, 0.815 + j * 0.388),
                    0.023,
                    WHITE,
                )


def crook(f):
    f.b(2.784, 4.023, 0.043, 5.566, 8.046, 8.889, STOCK)
    f.b(2.292, 11.085, 0.033, 6.642, 6.081, 8.745, STOCK)
    f.b(3.701, 16.406, 0.04, 3.828, 4.589, 3.452, STOCK)
    f.b(3.704, 16.409, 3.481, 3.858, 4.623, 0.116, METAL)
    g = f.at(0, 8.056, -pi / 2, index=2)
    for face, w in ((f, 5.558), (g, 8.047)):
        face.b(w / 2, -0.015, 0.053, w, 0.091, 3.432, PAINT)
        face.b(w / 2, -0.077, 3.446, w, 0.187, 0.167, WHITE)
        for j in range(9):
            face.wall(w / 2, -0.067, 0.35 + j * 0.358, w, 0.02, COPING)
    for j, x in enumerate((1.324, 4.167)):
        sash(f.at(0, 0, index=3 + j), x, 3.757, 1.928, True, guard=True)
        sash(f.at(0, 0, index=5 + j), x, 6.574, 1.759, False)
    for j, x in enumerate((2.912, 6.443)):
        sash(g.at(0, 0, index=1 + j), x, 3.752, 1.935, True, guard=True)
        sash(g.at(0, 0, index=3 + j), x, 6.609, 1.783, False, blind=bool(j))
    # Two plum boards, one across the display and one between the side windows.
    pane(f.at(0, -0.063), 2.443, 0.462, 3.407, 2.178, IRON, 0.451, True)
    f.b(2.377, -0.145, 2.621, 4.269, 0.214, 0.811, WINE)
    f.sign("JAMES CROOK", 2.377, -0.268, 2.989, 3.406, 0.295, WHITE, 0.093)
    f.sign("FUNERAL DIRECTORS", 2.377, -0.268, 2.73, 2.373, 0.132, WHITE)
    f.b(4.946, -0.161, 2.647, 0.81, 0.196, 0.774, WHITE)
    f.sign("259", 4.946, -0.272, 2.916, 0.527, 0.174, IRON)
    for x in (0.712, 2.425, 4.054):
        f.bar((x, -0.124, 3.521), (x, -0.632, 3.643), 0.043, IRON)
        f.b(x, -0.628, 3.583, 0.293, 0.151, 0.133, IRON)
        f.flat(x, -0.628, 3.572, 0.247, 0.123, LAMP)
    g.b(4.696, -0.098, 5.134, 1.478, 0.155, 1.619, WINE)
    for j, line in enumerate(("JAMES CROOK", "FUNERAL", "DIRECTORS", "MEMORIALS")):
        g.sign(
            line,
            4.696,
            -0.195,
            6.417 - 0.266 * j,
            1.263 if j == 0 else 1.118,
            0.137,
            WHITE,
        )
    g.wall(4.696, -0.199, 5.153, 1.444, 0.342, WHITE)
    entrance(g)
    hip(f.at(-0.242, 0), 5.809, 8.067, 8.999)
    hip(f.at(-1.227, 8.111), 6.813, 6.084, 8.826, 1.222, -0.085)
    stack(f, 5.046, 3.335, 8.926, 2.231)
    stack(f, 1.428, 7.635, 8.974, 1.774)
    casting(f).lathe(
        1.438,
        7.772,
        [(10.746, 0.131), (11.888, 0.082), (11.89, 0.111), (11.963, 0.112)],
        199,
        10,
    )
    # The attic's white two-light dormer faces Buckley Road.
    g.b(4.879, 0.708, 9.16, 1.386, 1.231, 0.999, METAL)
    pane(g.at(0, 0.083), 4.879, 9.195, 1.201, 0.886, WHITE)
    g.b(4.879, 0.756, 10.136, 1.495, 1.437, 0.061, METAL)
    h = f.at(-1.03, 14.126, -pi / 2, index=7)
    for x in (2.176, 4.093):
        pane(h, x, 6.635, 0.834, 1.292, WHITE, 0.5, True)
    pane(h, 0.711, 4.011, 0.811, 1.362, WHITE, 0.5, True)
    # The rear wing has a projecting bank of four windows and a hanging rear bay.
    h.b(3.502, -0.349, 0.116, 2.762, 0.755, 5.798, STOCK)
    for i in range(4):
        pane(
            h.at(0, -0.731, index=i),
            2.515 + 0.649 * i,
            3.965,
            0.64,
            1.621,
            WHITE,
            0.5,
            True,
        )
        pane(
            h.at(0, -0.738, index=i),
            2.515 + 0.649 * i,
            1.359,
            0.64,
            1.051,
            WHITE,
            0.5,
            True,
        )
    h.b(3.516, -0.369, 5.821, 3.013, 0.956, 0.124, METAL)
    h.b(3.259, -0.37, 3.461, 5.506, 0.843, 0.135, WHITE)
    h.b(0.216, -0.121, 5.988, 0.395, 0.326, 3.384, DARK)
    rear = f.at(5.581, 14.126, pi, index=12)
    rear.b(4.693, -0.411, 5.953, 2.436, 0.848, 2.457, PAINT)
    for x in (3.945, 4.691, 5.437):
        pane(rear.at(0, -0.839), x, 6.405, 0.718, 1.722, IRON, 0, True)
    rear.b(4.693, -0.459, 8.396, 2.58, 1.076, 0.107, METAL)
    for x in (3.901, 5.547):
        rear.bar((x, 0, 5.116), (x, -0.729, 5.976), 0.127, IRON)
    g.b(0.118, -0.076, 0.046, 0.113, 0.127, 8.837, IRON)
    court(f)


def run():
    crook(F)
    # Recess the shared wall a few centimetres behind each frontage to
    # close the narrow discrepancies between independently traced plots.
    for x, front, back in (
        (5.603, 0.047, 18.661),
        (10.547, -1.566, 12.102),
        (15.418, -1.572, 12.108),
    ):
        F.b(x, (front + back) / 2, 0.061, 0.134, back - front, 3.341, STOCK)
        F.b(x, 3.89, 3.388, 0.136, 7.632, 1.601, STOCK)
        F.b(x, 3.885, 4.949, 0.141, 7.61, 3.829, DARK)
    for i, (num, a, b, end) in enumerate(
        (
            (261, 5.64, 10.499, 18.697),
            (263, 10.592, 15.369, 12.123),
            (265, 15.469, 20.776, 12.997),
        )
    ):
        f = F.at(a, 0, index=14 + 5 * i)
        w = b - a
        terrace(f, w, STOCK if i == 0 else PAINT, num)
        shop(f.at(0, -1.644), w, num)
        # Low rear extensions stay within the staggered backs of the mapped ways.
        d = end - 7.831
        f.b(w / 2, 7.831 + d / 2, 0.044, w - 0.03, d, 5.869 if i == 0 else 4.976, STOCK)
        h = 5.913 if i == 0 else 5.02
        f.b(w / 2, 7.831 + d / 2, h - 0.019, w - 0.014, d + 0.02, 0.098, METAL)
        rear = f.at(w, end, pi)
        for x in (w * 0.27, w * 0.74):
            pane(rear, x, 1.02, 1.086, 1.558, PAINT, 0.5, True)
            pane(rear, x, 3.406, 1.086, 1.365, PAINT)
            pane(f.at(w, 7.846, pi), x, 6.676, 1.018, 1.281, PAINT, 0.5)
