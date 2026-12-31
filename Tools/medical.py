"""Brondesbury Medical Centre, 279 Kilburn High Road, in 2024.

The angled service passage is built through the original mapped footprint.
Dimensions above the footprint and detail behind the canopy are estimates.
"""

from math import pi

from district import data
from mesh import cap, shell
from stockedge import casting, disc, elevation, fence, pane

EXCLUDE = {143413417}
F, W = elevation((-8022.40, 3730.02), (-8033.90, 3747.75), 62484)
CAMERAS = [
    F.view("Brondesbury Medical Centre", (10.68, -15.56, 3.65), (10.55, 0, 7.23), 59),
    F.view("Kilburn entrance", (-5.166, -9.731, 1.84), (3.382, 0.041, 4.705), 54),
    F.view("Brondesbury terrace", (24.11, -12.512, 12.55), (11.28, 1.312, 10.11), 53),
    F.view("Kilburn consulting rooms", (21.083, -7.362, 1.82), (13.358, 0, 3.476), 51),
]
BRICK, PLASTER, WINDOW, PAINT, IRON, BLACK, SILVER, PRIVACY = (
    196,
    198,
    201,
    203,
    204,
    205,
    206,
    207,
)
WHITE, STEEL, ROOF, BLUE, LAMP, ALLOY = 222, 228, 221, 215, 214, 227


def volume(points, z, h, material):
    low = [F.p(x, y, z) for x, y in points]
    high = [F.p(x, y, h) for x, y in points]
    shell(low, high, material, F.k)
    cap([high], ROOF, F.k)
    if z > 0.25:
        cap([low], material, F.k)


def bay(f, w):
    # Four tall, deep paired lights around steel spandrels. The tilted vents
    # below are the hoppers visible in the 2024 view looking up the street.
    f.wall(0, -0.01, 1.012, w + 0.153, 6.642, BLACK)
    for side in (-1, 1):
        x = side * w * 0.25
        for j, (z, h) in enumerate(
            ((1.102, 1.551), (2.713, 0.943), (4.576, 0.985), (5.633, 1.908))
        ):
            m = PRIVACY if j != 3 else WINDOW
            f.wall(x, -0.024, z, w * 0.5 - 0.036, h, m)
            if j == 0:
                for t in (1.461, 1.498, 1.537):
                    f.wall(x, -0.031, t, w * 0.5 - 0.106, 0.016, PAINT)
        # Top-hung low vents in each bay, with slender opening stays.
        a = x - w * 0.25 + 0.066
        b = x + w * 0.25 - 0.066
        depth = 0.36 if side > 0 or f.k % 2 else 0.161
        f.plate(
            (a, -depth, 2.747),
            (b, -depth, 2.747),
            (b, -0.092, 3.622),
            (a, -0.092, 3.622),
            WINDOW,
        )
        f.b(x, -depth, 2.738, b - a + 0.031, 0.051, 0.042, STEEL)
        for u in (a, b):
            f.bar((u, -depth, 2.748), (u, -0.092, 3.619), 0.035, STEEL)
            f.bar((u, -depth, 2.78), (u, -0.063, 3.019), 0.019, SILVER)
    f.b(0, -0.043, 3.68, w, 0.058, 0.854, STEEL)
    for x in (-w * 0.5, 0, w * 0.5):
        f.b(x, -0.068, 1.044, 0.081, 0.083, 6.54, STEEL)
    for z in (1.058, 2.659, 3.643, 4.507, 5.564, 7.531):
        f.b(0, -0.084, z, w + 0.069, 0.071, 0.071, IRON)
    for x in (-w * 0.5 - 0.082, w * 0.5 + 0.082):
        f.b(x, -0.104, 1.011, 0.098, 0.216, 6.624, BRICK)
    f.b(0, -0.092, 0.987, w + 0.216, 0.244, 0.077, ROOF)


def entrance():
    # Entry doors are on the right wall of the open passage. Below the
    # canopy the left part of the original way must stay completely open.
    f = F.at(5.845, 4.459, -pi / 2, index=3)
    green = 210
    f.wall(0, -0.026, 0.171, 2.532, 3.231, BLACK)
    for side in (-1, 1):
        x = side * 0.568
        f.wall(x, -0.047, 0.197, 1.094, 3.06, PRIVACY)
        for z in (0.979, 1.414):
            for i in range(7):
                f.wall(x + 0.131 * (i - 3), -0.069, z, 0.073, 0.047, WHITE)
        f.b(x, -0.083, 0.194, 1.134, 0.035, 0.118, green)
        f.b(x * 0.341, -0.116, 0.815, 0.046, 0.053, 0.592, SILVER)
    for x in (-1.166, 0, 1.166):
        f.b(x, -0.079, 0.18, 0.091, 0.078, 3.214, green)
    for z in (0.182, 2.394, 3.303):
        f.b(0, -0.113, z, 2.448, 0.095, 0.086, green)
    f.b(1.492, -0.069, 1.056, 0.303, 0.082, 0.478, IRON)
    f.wall(1.492, -0.118, 1.352, 0.231, 0.136, BLACK)
    disc(f, 1.492, -0.124, 1.192, 0.061, ALLOY, 12)
    f.b(-1.948, -0.074, 1.454, 0.913, 0.094, 0.646, BLUE)
    f.sign("279", -1.948, -0.132, 1.674, 0.578, 0.254, WHITE)
    f.wall(3.023, -0.027, 0.642, 2.25, 2.686, PRIVACY)
    for x in (1.918, 3.026, 4.138):
        f.b(x, -0.087, 0.639, 0.069, 0.13, 2.698, green)
    for z in (0.636, 2.173, 2.607, 3.288):
        f.b(3.023, -0.095, z, 2.287, 0.128, 0.074, green)
    f.b(3.023, -0.099, 0.558, 2.426, 0.241, 0.086, STEEL)
    f.wall(3.023, -0.038, 0.752, 2.136, 1.397, PAINT)
    for i in range(9):
        f.wall(3.023, -0.045, 0.805 + i * 0.151, 2.121, 0.018, PLASTER)
    # A slim pale visor, with recessed light strips and folded edging.
    g = F.at(2.971, 0, index=4)
    g.b(0, -0.591, 3.836, 5.977, 1.242, 0.158, ALLOY)
    g.b(0, -1.19, 3.793, 6.014, 0.079, 0.268, WHITE)
    for u in (-2.945, 2.945):
        g.b(u, -0.569, 3.789, 0.107, 1.211, 0.263, SILVER)
    for x in (-1.852, 0.028, 1.919):
        g.flat(x, -0.732, 3.828, 0.61, 0.134, BLACK)
        g.flat(x, -0.732, 3.821, 0.539, 0.091, LAMP)
    # Pale soffit under the wing, plus two inset supports clear of the drives.
    for x, y in [(-0.123, 4.676), (-0.783, 9.497)]:
        casting(F).lathe(
            x,
            y,
            [
                (0.039, 0.191),
                (0.257, 0.191),
                (0.278, 0.138),
                (3.416, 0.138),
                (3.441, 0.209),
                (3.627, 0.209),
            ],
            IRON,
            10,
        )
    F.plate(
        (0.289, 0.049, 3.596),
        (5.808, 0.049, 3.596),
        (5.808, 10.455, 3.596),
        (-1.174, 10.104, 3.596),
        PAINT,
    )
    for y in (1.016, 2.563, 4.132, 5.727, 7.318, 8.994):
        casting(g).lathe(1.578, y, [(3.581, 0.094), (3.624, 0.099)], STEEL, 12)
        g.flat(1.578, y, 3.573, 0.119, 0.119, LAMP)


def side_sign(f, x, z):
    for j, (text, width, centre) in enumerate(
        (
            ("BRONDESBURY", 3.56, x),
            ("MEDICAL", 2.285, x + 0.043),
            ("CENTRE", 1.931, x + 0.105),
        )
    ):
        f.sign(text, centre, -0.028, z - j * 0.545, width, 0.347, WHITE, 0.112)


def terrace():
    f = F.at(3.849, 1.052, index=0)
    f.b(8.101, 4.39, 10.251, 16.202, 8.78, 3.675, PLASTER)
    for x in (0.129, 4.391, 7.121, 9.223, 11.684, 16.054):
        f.b(x, -0.022, 10.297, 0.025, 0.051, 3.399, PAINT)
    for j, (x, w) in enumerate(
        (
            (1.381, 1.46),
            (4.003, 1.641),
            (6.783, 0.948),
            (9.42, 0.948),
            (12.201, 1.641),
            (14.824, 1.46),
        )
    ):
        g = f.at(x, 0, index=j % 5)
        pane(g, 0, 10.49, w, 2.352, STEEL, 0 if w < 1 else 0.53)
        g.b(0, -0.27, 10.351, w + 0.193, 0.542, 0.107, IRON)
        fence(g.at(0, -0.507), -w * 0.5 - 0.065, w * 0.5 + 0.065, 0.996, 10.44)
        for side in (-1, 1):
            fence(
                g.at(side * (w * 0.5 + 0.061), -0.485, pi / 2), 0, 0.452, 0.984, 10.443
            )
    f.b(8.101, -0.033, 13.721, 16.222, 0.149, 0.171, ROOF)
    # Cantilevered eaves with narrow reflected ribs on the soffit.
    f.b(7.918, 3.885, 13.913, 17.751, 10.317, 0.192, ROOF)
    f.b(7.918, -1.261, 13.901, 17.794, 0.111, 0.243, WHITE)
    for u in (-0.952, 16.781):
        f.b(u, 3.901, 13.901, 0.129, 10.346, 0.232, ALLOY)
    for i in range(75):
        f.b(-0.904 + 0.238 * i, -0.612, 13.863, 0.042, 1.23, 0.054, IRON)
    fence(F.at(17.231, 0.27), 0, 3.628, 0.965, 10.382)
    fence(F.at(20.715, 0.359, pi / 2), 0, 4.191, 0.956, 10.387)


def penthouse():
    f = F.at(14.722, 6.226, index=2)
    f.b(2.821, 3.463, 10.254, 5.642, 6.926, 6.768, BRICK)
    f.b(2.804, 3.111, 16.928, 6.262, 7.605, 0.231, ROOF)
    f.b(2.804, -0.702, 16.936, 6.298, 0.133, 0.271, WHITE)
    f.b(5.894, 3.087, 16.937, 0.121, 7.588, 0.259, WHITE)
    for i in range(22):
        f.b(-0.26 + i * 0.288, -0.331, 16.883, 0.056, 0.687, 0.054, STEEL)
    for g, n in [(f, 4), (f.at(5.642, 0, pi / 2), 5)]:
        for j in range(n):
            u = 0.838 + 1.303 * j
            pane(g.at(0, 0, index=j % 3), u, 14.629, 1.19, 1.352, STEEL, 0, True)
            g.wall(u, -0.043, 16.263, 1.26, 0.468, WINDOW)
        g.b((n * 1.303 + 0.367) / 2, -0.032, 16.186, n * 1.303, 0.138, 0.088, STEEL)
    f.b(3.201, 4.271, 17.148, 2.311, 2.581, 0.523, ALLOY)
    for k in range(5):
        f.wall(3.201, 2.969, 17.221 + 0.086 * k, 1.986, 0.047, STEEL)
    f.b(3.201, 4.271, 17.665, 2.464, 2.726, 0.114, ROOF)


def run():
    ring = next(r[1][0] for r in data()["buildings"] if r[0] == 143413417)
    assert len(ring) == 8 and all(
        max(abs(a - b) for a, b in zip(F.p(x, 0, 0), p)) < 0.003
        for x, p in zip((0, W), ring[-2:])
    )
    # Rear corners step back around the neighbouring courtyard. Follow the
    # party line on the right. A separate upper wing bridges the passage.
    base = [
        (5.845, 0.017),
        (21.031, 0.017),
        (20.838, 14.131),
        (15.151, 14.167),
        (15.473, 12.025),
        (5.845, 10.523),
    ]
    volume(base, 0.039, 10.293, BRICK)
    bridge = [
        (0.219, 0.016),
        (5.875, 0.016),
        (5.875, 10.53),
        (3.269, 10.184),
        (2.859, 12.158),
        (-1.467, 11.823),
    ]
    volume(bridge, 3.605, 10.294, BRICK)
    for j in range(4):
        bay(F.at(7.984 + 3.615 * j, 0.016, index=j + 1), 2.684)
    for i in range(2):
        pane(F.at(0, 0.01, index=2), 1.607 + i * 2.767, 4.478, 2.135, 1.932, STEEL, 0.5)
    # A sign on each brick return. The photographed 2024 front is bare.
    left, _ = elevation(F.p(-1.467, 11.823, 0)[:2], F.p(0.219, 0.016, 0)[:2], F.k + 1)
    side_sign(left, 9.659, 9.403)
    right, _ = elevation(F.p(21.031, 0.017, 0)[:2], F.p(20.838, 14.131, 0)[:2], F.k + 2)
    side_sign(right, 2.24, 9.418)
    for g in (left, right):
        g.b(6, 0.008, 10.29, 11.93, 0.074, 0.081, ROOF)
    F.b(10.625, 0.061, 10.28, 20.876, 0.157, 0.108, ROOF)
    rear, _ = elevation(F.p(15.473, 12.025, 0)[:2], F.p(5.845, 10.523, 0)[:2], F.k + 2)
    for j in range(5):
        for z in (1.314, 4.87, 8.081):
            pane(rear.at(0, 0, index=j % 3), 0.935 + 1.958 * j, z, 1.277, 1.57, STEEL)
    for j in range(3):
        pane(
            F.at(20.804, 14.151, pi, index=3),
            1.122 + j * 1.717,
            5.214,
            1.215,
            1.767,
            IRON,
            0.5,
        )
    entrance()
    terrace()
    penthouse()
