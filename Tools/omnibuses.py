"""Static London double-deckers. Nearside doors, curved front screens and two furnished decks."""

from math import pi, tau, cos, sin
from mesh import cap, shell
from bank_forms import (
    RED,
    TRIM,
    ENAMEL,
    RUBBER,
    BUS_GLASS,
    BLACK,
    LANTERN,
    HUB,
    SEAT,
    DISPLAY,
    LETTER,
    RUBY,
    AMBER,
    GOLD,
    IVORY,
    SLATE,
)
from lettering import letters


def wheel(f, x, s, front):
    # Axis is across the bus. Both contact patches are on the road plane.
    def rim(y, r):
        return [f.p(x + r * cos(tau * j / 24), s * y, 0.490 + r * sin(tau * j / 24)) for j in range(24)]

    for a, b, m in [
        ((0.90, 0.416), (1.02, 0.49), RUBBER),
        ((1.02, 0.49), (1.218, 0.49), RUBBER),
        ((1.218, 0.49), (1.26, 0.437), RUBBER),
        ((1.26, 0.437), (1.26, 0.303), RUBBER),
        ((1.26, 0.303), (1.28, 0.28), TRIM),
        ((1.28, 0.28), (1.269, 0.245), HUB),
    ]:
        shell(rim(*a), rim(*b), m, f.key)
    face = f.child(x, 1.268 * s, -s * pi / 2)
    face.disk(0, 0, 0.490, 0.251, HUB)
    face.disk(-0.021, 0, 0.490, 0.144, TRIM if front else BLACK)
    for i in range(10):
        a = tau * i / 10
        face.disk(-0.016, 0.202 * cos(a), 0.490 + 0.202 * sin(a), 0.032, RUBBER, 8)
        face.disk(-0.03, 0.115 * cos(a), 0.490 + 0.115 * sin(a), 0.019, ENAMEL, 7)


def london_bus(f, route, destination):
    # Local -x is forward, -y is the left kerb. The waist and roof have rounded corners.
    def loop(z, a, b, r):
        points = []
        for j, (x, y) in enumerate([(a - r, b - r), (-a + r, b - r), (-a + r, -b + r), (a - r, -b + r)]):
            for i in range(7):
                t = pi / 2 * (j + i / 6)
                points.append(f.p(x + r * cos(t), y + r * sin(t), z))
        return points

    lower = loop(0.347, 5.38, 1.218, 0.284)
    cap([lower], BLACK, f.key)
    for z, a, b, r, m in [
        (0.46, 5.48, 1.248, 0.342, RED),
        (0.861, 5.515, 1.25, 0.394, RED),
        (0.975, 5.532, 1.256, 0.402, BLACK),
        (2.07, 5.532, 1.256, 0.402, BUS_GLASS),
        (2.172, 5.54, 1.258, 0.397, BLACK),
        (2.26, 5.488, 1.239, 0.386, RED),
        (2.674, 5.475, 1.227, 0.39, RED),
        (2.791, 5.464, 1.24, 0.395, BLACK),
        (3.929, 5.408, 1.239, 0.42, BUS_GLASS),
        (4.038, 5.37, 1.235, 0.414, BLACK),
        (4.167, 5.303, 1.212, 0.391, RED),
        (4.239, 5.181, 1.159, 0.394, ENAMEL),
        (4.278, 5.079, 1.039, 0.37, ENAMEL),
    ]:
        upper = loop(z, a, b, r)
        shell(lower, upper, m, f.key)
        lower = upper
    cap([lower], ENAMEL, f.key)
    # Louvred cooling pack, hatch, rain gutters and the two ceiling strips.
    f.block(2.99, 0, 4.278, 3.05, 1.88, 0.148, ENAMEL)
    for i in range(16):
        f.block(2.02 + 0.139 * i, 0, 4.425, 0.073, 1.45, 0.022, RUBBER)
    f.block(-1.767, 0, 4.28, 1.046, 0.931, 0.067, TRIM)
    f.block(-1.767, 0, 4.347, 0.91, 0.78, 0.021, SLATE)
    for z in (0.48, 2.346, 4.014):
        f.block(0, 0, z, 10.47, 2.382, 0.101, BLACK)
    for s in (-1, 1):
        f.block(0, s * 1.227, 2.236, 10.174, 0.045, 0.046, TRIM)
        for z in [2.01, 3.91]:
            f.block(0, s * 0.664, z, 10.07, 0.069, 0.036, LANTERN)
        for j in range(8):
            x = -4.946 + j * 1.412
            f.block(x, s * 1.241, 2.794, 0.073, 0.047, 1.218, BLACK)
            f.block(x, s * 1.264, 0.913, 0.075, 0.032, 1.223, BLACK)
            f.block(x, s * 1.236, 3.719, 1.411, 0.03, 0.046, BLACK)
            f.block(x, s * 1.262, 1.815, 1.411, 0.029, 0.039, BLACK)
        for dx in (-3.054, 3.087):
            wheel(f, dx, s, dx < 0)
            for i in range(14):

                def arch(j):
                    a = pi * j / 14
                    return (dx + 0.568 * cos(a), s * 1.293, 0.469 + 0.568 * sin(a))

                f.rail(arch(i), arch(i + 1), 0.081, RUBBER)
        for x in (-4.87, -1.72, 1.96, 4.946):
            f.block(x, s * 1.26, 0.617, 0.207, 0.029, 0.074, AMBER)
        for level in [0, 1]:
            base = 0.605 + level * 1.848
            for i in range(11):
                x = -4.45 + i * 0.881
                if not level and (i < 3 or (i in (5, 6) and s == -1)):
                    continue
                f.block(x, 0.785 * s, base + 0.346, 0.473, 0.758, 0.092, SEAT)
                f.block(x + 0.24, 0.785 * s, base + 0.44, 0.09, 0.74, 0.621, SEAT)
                f.block(x + 0.24, 0.785 * s, base + 1.047, 0.113, 0.65, 0.079, GOLD)
                if i % 3 == 1:
                    f.lathe(x + 0.18, 0.434 * s, [(base, 0.022), (base + 1.47, 0.022)], GOLD, 6)
        for x in (-5.178, 5.16):
            f.block(x, s * 1.18, 0.886, 0.071, 0.08, 3.041, BLACK)
        f.block(-5.527, 0.717 * s, 0.653, 0.088, 0.268, 0.131, IVORY)
        f.block(-5.559, 0.717 * s, 0.658, 0.056, 0.202, 0.098, LANTERN)
        f.block(-5.539, 0.948 * s, 0.708, 0.082, 0.129, 0.137, AMBER)
        f.block(5.506, s * 0.961, 0.637, 0.066, 0.21, 0.479, BLACK)
        f.block(5.541, s * 0.967, 0.708, 0.048, 0.163, 0.184, RUBY)
        f.rail((-5.368, 1.064 * s, 2.327), (-5.796, 1.442 * s, 2.476), 0.052, BLACK)
        f.block(-5.798, 1.438 * s, 2.054, 0.149, 0.195, 0.428, BLACK)
        f.block(-5.716, 1.438 * s, 2.089, 0.012, 0.159, 0.345, BUS_GLASS)
        f.rail((-5.554, 0.78 * s, 0.968), (-5.576, 0.37 * s, 1.706), 0.028, BLACK)
    # Wheel arches, driver partition, split windscreens and the nearside doors.
    f.block(-5.547, 0.16, 0.922, 0.042, 0.067, 1.197, BLACK)
    f.block(-5.501, 0, 0.617, 0.055, 0.656, 0.202, IVORY)
    f.block(5.518, 0, 0.577, 0.055, 0.596, 0.199, GOLD)
    f.block(-4.907, 0.674, 1.17, 0.302, 0.516, 0.814, SEAT)
    for x in (-4.398, 0.064):
        f.block(x, -1.271, 0.38, 1.307, 0.026, 1.818, BLACK)
        for k in (-1, 1):
            f.block(x + 0.314 * k, -1.29, 0.451, 0.547, 0.023, 1.613, BUS_GLASS)
            f.block(x + 0.314 * k, -1.303, 1.244, 0.558, 0.029, 0.039, TRIM)
        f.block(x, -1.306, 0.353, 1.301, 0.052, 0.067, GOLD)
    # Recessed grille, windscreen gaskets, mirror caps and side ventilators.
    f.block(-5.515, 0, 0.485, 0.04, 1.02, 0.143, RUBBER)
    for z in [0.519, 0.564, 0.609]:
        f.block(-5.54, 0, z, 0.023, 0.985, 0.009, HUB)
    for s in (-1, 1):
        f.block(-5.873, 1.43 * s, 2.289, 0.05, 0.156, 0.181, RED)
        f.block(-5.541, s * 0.831, 1.001, 0.033, 0.064, 1.08, RUBBER)
        f.rail((-5.484, 0.822 * s, 2.751), (-5.426, 0.833 * s, 3.929), 0.058, RUBBER)
        for j in range(8):
            f.block(4.856, 1.262 * s, 0.44 + 0.055 * j, 0.508, 0.026, 0.026, BLACK)
    # Readable destination blinds on the front, rear and nearside.
    f.block(-5.54, 0, 2.081, 0.092, 2.208, 0.532, DISPLAY)
    letters(f, route, -5.595, 0.789, 2.162, 0.515, 0.352, LETTER, weight=0.115)
    letters(f, destination, -5.595, -0.326, 2.247, 1.397, 0.143, LETTER, weight=0.117)
    g = f.child(5.503, 0, pi)
    g.block(0, 0, 2.134, 0.064, 0.892, 0.523, DISPLAY)
    letters(g, route, -0.041, 0, 2.214, 0.674, 0.348, LETTER, weight=0.124)
    g = f.child(-2.44, -1.282, pi / 2)
    g.block(0, 0, 2.247, 0.045, 1.873, 0.362, DISPLAY)
    letters(g, route + " " + destination, -0.028, 0, 2.332, 1.735, 0.157, LETTER, weight=0.112)
