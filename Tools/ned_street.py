"""Poultry kerb and entrances to the two courts. Street furniture is illustrative."""

from math import pi, cos, sin
from shapely import LineString, Polygon, Point, unary_union
from bank_forms import (
    BRONZE,
    BLACK,
    TRIM,
    GOLD,
    IVORY,
    RUBBER,
    AMBER,
    RUBY,
    ENAMEL,
    LETTER,
    BUS_GLASS,
    IRONWORK,
    YELLOW,
    WHITE,
    GRANITE,
    court,
)
from lettering import letters
from mesh import loft
from ned import hall, ASH, CREAM, IRON, BRASS, BASE
from poultry_street import enamel


def loc(x, y):
    a, b, _ = hall.p(x, y)
    a -= court.x
    b -= court.y
    return (a * court.c + b * court.s, b * court.c - a * court.s)


def road(*pts):
    return [loc(*q) for q in pts]


east = road((-7.681, -31.977), (-0.234, -29.577), (3.165, -29.337), (14.98, -28.956))
west = road((-6.391, 34.835), (-0.057, 34.817), (9.405, 33.808), (18.3, 32.225), (23.075, 31.523))
patch = unary_union(
    [
        Polygon(road((-12.5, -37.8), (-12.5, -19.315), (14.98, -20.526), (14.98, -34.71))),
        Polygon(road((-8.113, 29.58), (-7.52, 42.202), (23.1, 35.724), (23.1, 23.424), (-0.86, 23.644))),
    ]
)
hatch = Polygon(
    road((-10.456, -29.823), (-10.284, -26.087), (-4.337, -26.004), (-4.196, -30.759), (-7.822, -31.774))
)


def wheel(f, x, y):
    for offset, r, m in [
        (0, 0.353, RUBBER),
        (0.069, 0.254, BLACK),
        (0.087, 0.214, TRIM),
        (0.105, 0.159, IRON),
        (0.121, 0.109, TRIM),
    ]:
        s = 1 if y > 0 else -1
        f.limb((x, y - s * 0.088, 0.354), (x, y + s * (0.071 + offset * 0.47), 0.354), r, r, m, 26)
        if m == TRIM:
            for j in range(8):
                a = j * pi / 4
                f.ball(
                    x + 0.14 * cos(a), y + 0.114 * s, 0.354 + 0.14 * sin(a), 0.019, 0.012, 0.019, TRIM, 6, 3
                )


def taxi(f):
    # Rounded sill and body rings. The upper rings lean back into a tall passenger cabin.
    def ring(x0, x1, w, z, r):
        return [
            f.p(x + r * cos((k + j / 6) * pi / 2), y + r * sin((k + j / 6) * pi / 2), z)
            for k, (x, y) in enumerate([(x1 - r, w - r), (x0 + r, w - r), (x0 + r, -w + r), (x1 - r, -w + r)])
            for j in range(7)
        ]

    def form(profile, m):
        loft([ring(*row) for row in profile], m, f.key)

    form(
        [
            (-2.265, 2.296, 0.821, 0.256, 0.276),
            (-2.34, 2.302, 0.893, 0.398, 0.264),
            (-2.293, 2.274, 0.923, 0.693, 0.312),
            (-2.264, 2.224, 0.891, 0.896, 0.29),
            (-2.158, 1.229, 0.846, 1.019, 0.207),
        ],
        BLACK,
    )
    form([(-2.151, 1.225, 0.848, 1.012, 0.21), (-1.857, 0.869, 0.781, 1.716, 0.185)], BUS_GLASS)
    form(
        [
            (-1.904, 0.914, 0.813, 1.699, 0.211),
            (-1.841, 0.827, 0.797, 1.779, 0.194),
            (-1.584, 0.585, 0.692, 1.858, 0.24),
        ],
        BLACK,
    )
    form(
        [
            (0.887, 2.103, 0.632, 0.811, 0.132),
            (1.181, 2.09, 0.584, 0.981, 0.129),
            (1.218, 2.053, 0.489, 1.047, 0.126),
        ],
        BLACK,
    )
    f.block(2.263, 0, 0.449, 0.129, 0.821, 0.532, TRIM)
    f.block(2.326, 0, 0.487, 0.049, 0.756, 0.468, IRON)
    for i in range(-8, 9):
        f.block(2.358, i * 0.042, 0.497, 0.022, 0.018, 0.459, TRIM)
    for sign in [-1, 1]:
        f.block(2.341 * sign, 0, 0.311, 0.151, 1.456, 0.139, BLACK)
        f.block(2.427 * sign, 0, 0.326, 0.031, 0.493, 0.112, ENAMEL if sign == 1 else GOLD)
        f.block(0.046, 0.951 * sign, 0.247, 2.306, 0.145, 0.071, RUBBER)
        f.block(-0.407, 0.899 * sign, 0.993, 3.228, 0.036, 0.032, TRIM)
        f.block(-0.374, 0.887 * sign, 0.621, 2.994, 0.061, 0.049, TRIM)
        for x in [-1.443, 1.537]:
            wheel(f, x, 0.867 * sign)
            for i in range(22):

                def pt(j):
                    return (x + 0.413 * cos(pi * j / 22), sign * 0.934, 0.341 + 0.411 * sin(pi * j / 22))

                f.rail(pt(i), pt(i + 1), 0.082, BLACK)
        for x, u, w in [
            (-1.994, -1.786, 0.133),
            (-1.286, -1.262, 0.066),
            (-0.127, -0.097, 0.105),
            (0.943, 0.692, 0.071),
        ]:
            f.rail((x, 0.856 * sign, 0.998), (u, 0.799 * sign, 1.729), w, BLACK)
        f.rail((1.197, 0.67 * sign, 1.013), (0.833, 0.691 * sign, 1.736), 0.083, BLACK)
        for x in [-1.161, -0.032, 0.781]:
            f.block(x, 0.917 * sign, 0.831, 0.162, 0.038, 0.039, TRIM)
            f.block(x - 0.115, 0.928 * sign, 0.466, 0.012, 0.021, 0.459, RUBBER)
        f.limb((2.147, 0.614 * sign, 0.731), (2.301, 0.614 * sign, 0.731), 0.146, 0.137, TRIM, 18)
        f.limb((2.297, 0.614 * sign, 0.731), (2.316, 0.614 * sign, 0.731), 0.111, 0.109, IVORY, 16)
        f.block(-2.285, 0.627 * sign, 0.652, 0.074, 0.193, 0.211, RUBY)
        f.block(-2.283, 0.627 * sign, 0.871, 0.069, 0.19, 0.066, AMBER)
        f.rail((1.026, 0.849 * sign, 1.059), (1.065, 1.019 * sign, 1.177), 0.027, BLACK)
        f.ball(1.053, 1.042 * sign, 1.197, 0.061, 0.121, 0.067, BLACK, 10, 6)
    # Wiper blades and bonnet seam, slightly proud of the windscreen.
    for side in [-1, 1]:
        f.rail((1.248, side * 0.072, 1.027), (1.221, side * 0.484, 1.128), 0.021, RUBBER)
        f.rail((1.2, side * 0.161, 1.186), (1.241, side * 0.596, 1.081), 0.023, IRON)
    f.rail((1.21, 0, 1.054), (2.051, 0, 1.054), 0.017, TRIM)
    f.block(0.411, 0, 1.819, 0.283, 0.522, 0.181, BLACK)
    f.block(0.557, 0, 1.852, 0.026, 0.457, 0.111, AMBER)
    letters(f.child(0, 0, pi), "TAXI", -0.576, 0, 1.869, 0.374, 0.081, LETTER, weight=0.164)


def railings(f, length):
    n = round(length / 0.142)
    for i in range(n + 1):
        u = (i / n - 0.5) * length
        r = 0.039 if i % 10 == 0 or i == n else 0.014
        f.block(0, u, 0.176, 0.02 + r, 0.016 + r, 1.036, IRON)
        if r > 0.03:
            f.ball(0, u, 1.222, 0.047, 0.047, 0.056, BRASS, 8, 4)
    for z in [0.294, 1.055, 1.172]:
        f.block(0, 0, z, 0.062, length, 0.047, IRON)


def gate(f):
    # Paired gates close the service entrance without blocking the public pavement.
    for s in [-1, 1]:
        f.block(0.014, 2.236 * s, 0.097, 0.411, 0.397, 3.625, BASE)
        f.block(0, 2.236 * s, 3.638, 0.531, 0.526, 0.116, CREAM)
        f.ball(0, 2.236 * s, 3.947, 0.175, 0.175, 0.212, ASH)
        for j in range(14):
            u = (0.51 + j) * 0.153
            h = 3.078 + 0.406 * cos(u * 2.69)
            f.block(0, s * u, 0.169, 0.047, 0.039, h, IRON)
            f.lathe(0, s * u, [(h + 0.165, 0.025), (h + 0.201, 0.06), (h + 0.342, 0.006)], BRASS, 6)
            if j < 13:
                f.rail(
                    (0, s * u, h - 0.068),
                    (0, s * (u + 0.153), 3.01 + 0.406 * cos((u + 0.153) * 2.69)),
                    0.063,
                    IRON,
                )
        for z in [0.257, 0.771, 2.341]:
            f.block(0, s * 1.053, z, 0.082, 2.106, 0.072, IRON)
        f.disk(-0.058, s * 1.032, 1.577, 0.414, BRONZE, 20)
        f.disk(-0.069, s * 1.032, 1.577, 0.318, IRON, 20)
        # A brass sunburst echoes the fanlights over the main entrance.
        for j in range(12):
            a = j * pi / 6
            f.rail(
                (-0.096, s * 1.032 + 0.105 * cos(a), 1.577 + 0.105 * sin(a)),
                (-0.096, s * 1.032 + 0.321 * cos(a), 1.577 + 0.321 * sin(a)),
                0.028,
                BRASS,
            )
        f.disk(-0.114, s * 1.032, 1.577, 0.128, BRASS, 16)
        f.ball(-0.114, s * 1.032, 1.577, 0.067, 0.088, 0.088, BRONZE, 10, 5)


def details(asphalt, paved, surface, linework, lamp, bollard):
    f = hall.child(0, 0, key=1906)
    # Keep the hatched box inside the rounded junction.
    field = hatch.intersection(asphalt.buffer(-0.418))
    surface(field.boundary.buffer(0.059), 0.117, YELLOW)
    for s in (-1, 1):
        for j in range(-4, 5):
            line = LineString(road((-15, -28 + j * 2.041 - 8 * s), (1, -28 + j * 2.041 + 8 * s)))
            surface(line.buffer(0.051).intersection(field), 0.116, YELLOW)
    for y in (-29.5, 34.414):
        for i in range(7):
            x = -1.814 if y < 0 else -0.416
            line = LineString(road((x, y - 1.62 + 0.5 * i), (x, y - 1.323 + 0.5 * i)))
            surface(line.buffer(0.065).intersection(asphalt.buffer(-0.4)), 0.11, WHITE)
    for x, y in [
        (-2.933, -21.863),
        (-2.461, -24.934),
        (-2.819, -6.389),
        (-2.736, 6.937),
        (-1.809, 28.457),
        (-0.77, 30.256),
        (1.091, 31.433),
    ]:
        if paved.buffer(-0.217).contains(Point(loc(x, y))):
            bollard(f, x, y)
    for x, y in [(-2.68, -23.389), (-1.988, 27.316), (5.575, 30.237)]:
        if paved.buffer(-0.404).contains(Point(loc(x, y))):
            lamp(f, x, y)
    railings(f.child(-2.856, -18.186, -0.037), 5.639)
    railings(f.child(-2.574, 13.274, 0.049), 4.361)
    railings(f.child(-2.861, -9.527, -0.004), 3.671)
    for i in [-1, 1]:
        # Bronze pavement vents and paired inspection panels between the bays.
        for j in [2, 3, 4, 5, 6]:
            g = f.child(-0.579, i * j * 3.504)
            g.block(0, 0, 0.18, 0.521, 1.814, 0.017, IRONWORK)
            for k in range(-11, 12):
                g.block(0, 0.072 * k, 0.195, 0.431, 0.032, 0.009, IRON)
        for j in [-1, 1]:
            f.block(-1.69, i * 7.883 + j * 0.422, 0.181, 0.57, 0.811, 0.016, GRANITE)
            f.block(-1.69, i * 7.883 + j * 0.422, 0.196, 0.499, 0.726, 0.008, IRONWORK)
            for k in (-1, 1):
                f.block(-1.69 + 0.167 * k, i * 7.883 + j * 0.422, 0.204, 0.072, 0.128, 0.008, IRON)
    enamel(f.child(-0.067, -25.764), "POULTRY", 1.583)
    gate(f.child(3.865, -29.377, -0.031))
    taxi(f.child(-4.943, -9.882, -pi / 2, 0.095, key=1907))
