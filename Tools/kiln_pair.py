"""267 and 271–273 Kilburn High Road, either side of Foresters' Hall.

Street face after Geograph 8204612. Section and recesses of West Bank
Court after Brent 15/3695, PDF p7. The rear elevations, plant, shop
interior and dimensions between known levels are interpretations.
"""

from math import pi

from district import data
from mesh import cap, shell, tri
from stockedge import casting, disc, elevation, pane

MEZZA, WEST_BANK = 579391170, 579391849
EXCLUDE = {MEZZA, WEST_BANK}
# The frontage is the last edge before the closing leg on each mapped way.
LEFT, _ = elevation((-8011.54, 3709.6), (-8015.02, 3714.3), 61528)
RIGHT, _ = elevation((-8018.23, 3722.07), (-8022.4, 3730.02), 61661)
CAMERAS = [
    LEFT.view("Kilburn High Road 267", (0.61, -10.15, 1.93), (3, 0, 4.86), 55),
    LEFT.view("Go Mezza", (5.95, -4.86, 1.78), (2.85, 0, 2.64), 53),
    RIGHT.view("West Bank Court", (1.48, -14.9, 1.92), (4.08, 0.72, 7.14), 56),
    RIGHT.view("Kilburn balconies", (-6.42, -8.8, 7.1), (4, 0, 8.49), 46),
    RIGHT.view("Kiln roofline", (-13.45, -15.44, 21.71), (0, 3.1, 8.3), 51),
]
STOCK, RED, SLATE, ZINC, COPING = 197, 196, 19, 221, 212
BLUE, NAVY, IRON, STEEL, BLACK = 215, 185, 204, 228, 205
PAINT, WHITE, LIGHT, GOLD, BRASS = 203, 222, 214, 217, 186
GLASS, BLIND, WOOD, SILVER = 201, 207, 208, 227


def volume(f, outline, z, top, material, roof=SLATE):
    low = [f.p(x, y, z) for x, y in outline]
    high = [f.p(x, y, top) for x, y in outline]
    shell(low, high, material, f.k)
    cap([high], roof, f.k)
    if z > 0.2:
        cap([low], material, f.k)


def surround(f, x, y, z, w, h, paint, t=0.056):
    for s in (-1, 1):
        f.b(x + s * (w - t) / 2, y, z, t, 0.072, h, paint)
    for base in (z, z + h - t):
        f.wall(x, y - 0.038, base, w - t, t, paint)


def badge(f, x, y, z, r):
    for i, (scale, mat) in enumerate(((1, WHITE), (0.77, GOLD), (0.52, NAVY))):
        disc(f, x, y - 0.008 * i, z, r * scale, mat)
    f.sign("GO", x, y - 0.029, z - 0.08 * r, r * 0.63, r * 0.29, LIGHT, 0.18)
    f.wall(x, y - 0.027, z - 0.24 * r, 0.44 * r, 0.047 * r, PAINT)


def counter(f):
    # Open shop window. The counter and tilework sit well behind the shutter guides.
    f.b(2.94, 1.41, 0.119, 5.61, 2.94, 0.078, COPING)
    f.b(2.91, 1.43, 2.856, 5.58, 2.89, 0.088, PAINT)
    f.wall(2.93, 2.874, 0.188, 5.62, 2.68, GOLD)
    for j in range(8):
        f.wall(2.9, 2.866, 0.422 + j * 0.294, 5.51, 0.013, BRASS)
    for j in range(12):
        f.wall(0.376 + j * 0.46, 2.86, 0.201, 0.012, 2.639, BRASS)
    for x in (0.159, 5.665):
        f.b(x, 1.39, 0.179, 0.158, 3.047, 2.722, NAVY)
    f.b(3.52, 1.596, 0.189, 3.802, 0.763, 0.914, WOOD)
    f.b(3.52, 1.591, 1.091, 3.918, 0.855, 0.078, PAINT)
    for j in range(18):
        f.b(1.691 + j * 0.213, 1.204, 0.225, 0.029, 0.034, 0.834, BRASS)
    f.b(2.169, 1.624, 1.152, 0.084, 0.084, 0.248, STEEL)
    f.b(2.169, 1.621, 1.333, 0.51, 0.081, 0.331, BLACK)
    for x in (2.92, 3.82, 4.72):
        f.b(x, 2.737, 1.84, 0.861, 0.13, 0.642, BLACK)
        for j in range(4):
            f.wall(x, 2.663, 1.928 + 0.116 * j, 0.57 - j * 0.042, 0.037, PAINT)
        f.wall(x, 2.66, 2.358, 0.682, 0.061, GOLD)
    for x in (0.91, 2.93, 4.87):
        f.b(x, 0.701, 2.764, 1.429, 0.162, 0.102, LIGHT)
    for x in (0.202, 1.331, 5.606):
        f.b(x, -0.019, 0.176, 0.126, 0.232, 2.768, STEEL)
    f.wall(0.78, 0.016, 0.235, 1.099, 2.129, GOLD)
    f.sign("267", 0.773, -0.007, 2.046, 0.342, 0.133, NAVY)
    f.b(1.153, -0.043, 1.112, 0.07, 0.136, 0.301, BLACK)
    for x in (1.479, 5.467):
        f.b(x, -0.143, 0.174, 0.091, 0.236, 2.75, BLACK)
    # Folded blind, black fascia and both faces of the projecting roundel.
    f.b(2.9, -0.135, 2.884, 5.674, 0.373, 0.793, BLACK)
    f.b(2.9, -0.282, 2.802, 5.612, 0.273, 0.111, SILVER)
    f.b(2.9, -0.389, 2.753, 5.541, 0.087, 0.066, LIGHT)
    f.sign("GO MEZZA", 2.841, -0.334, 3.087, 2.394, 0.404, GOLD, 0.153)
    badge(f, 0.844, -0.342, 3.291, 0.26)
    f.b(2.933, -0.087, 3.662, 1.551, 0.208, 2.099, BLACK)
    for j in range(15):
        f.b(2.221 + j * 0.102, -0.204, 3.668, 0.046, 0.118, 2.088, STEEL)
    badge(f, 2.935, -0.288, 4.42, 0.641)
    f.b(5.22, -0.33, 4.19, 0.071, 0.737, 0.079, BLACK)
    for side in (-1, 1):
        badge(f.at(5.22, -0.744, side * pi / 2), 0, -0.052, 4.197, 0.461)


def sash(f, x, z, h, first):
    w = 1.044
    f.wall(x, -0.013, z - 0.06, w + 0.163, h + 0.155, NAVY)
    f.wall(x, -0.022, z, w, h, GLASS)
    surround(f, x, -0.071, z, w, h, WHITE)
    f.b(x, -0.091, z + h * 0.49, w, 0.054, 0.064, WHITE)
    for s in (-1, 1):
        f.wall(x + s * 0.159, -0.057, z + 0.04, 0.023, h - 0.08, PAINT)
        if first:
            f.b(x + s * 0.606, -0.066, z - 0.091, 0.12, 0.148, h + 0.235, BLUE)
    f.b(x, -0.101, z - 0.084, 1.332, 0.222, 0.091, NAVY)
    f.b(x, -0.094, z + h + 0.092, 1.372 if first else 1.089, 0.211, 0.139, BLUE)
    if first:
        f.b(x, -0.16, z + h + 0.223, 1.543, 0.329, 0.079, NAVY)


def mezza(f):
    # L-shaped plot. The original Foresters' Hall cornice oversails the SE party wall.
    front = [(0.047, 0), (5.748, 0), (5.824, 6.706), (0.083, 6.706)]
    rear = [(2.702, 6.68), (5.829, 6.68), (5.852, 11.288), (2.739, 11.288)]
    volume(f, rear, 0.056, 7.708, STOCK)
    volume(f, [(0.047, 2.899), (5.781, 2.899), *front[2:]], 0.044, 3.526, STOCK)
    volume(f, front, 3.496, 8.808, BLUE)
    for j, x in enumerate((1.446, 4.409)):
        sash(f.at(0, 0, index=1 + j), x, 3.674, 1.781, True)
        sash(f.at(0, 0, index=3 + j), x, 6.762, 1.491, False)
    for x in (0.258, 2.904, 5.548):
        for z in (4.098, 5.313, 6.194, 7.214):
            f.b(x, -0.071, z, 0.339, 0.19, 0.145, PAINT)
            f.b(x, -0.098, z + 0.143, 0.397, 0.212, 0.05, NAVY)
    for x in (0.099, 5.683):
        f.b(x, -0.05, 3.682, 0.066, 0.114, 5.082, STEEL)
    f.b(2.91, -0.085, 8.682, 5.669, 0.304, 0.156, STEEL)
    # Hipped slated slopes with a short ridge and neighbouring party stacks.
    a, b, c, d = [
        (x, y, 8.82)
        for x, y in ((0.053, -0.258), (5.714, -0.258), (5.819, 6.739), (0.084, 6.739))
    ]
    u, v = (2.212, 3.148, 10.12), (3.712, 3.148, 10.12)
    f.plate(a, b, v, u, SLATE)
    f.plate(c, d, u, v, SLATE)
    for l, r, end in ((b, c, v), (d, a, u)):
        tri(f.p(*l), f.p(*r), f.p(*end), SLATE, f.k)
        for p in (l, r):
            f.bar(p, end, 0.062, ZINC)
    f.bar(u, v, 0.11, ZINC)
    for i, x in enumerate((0.419, 5.441)):
        f.b(x, 3.106, 8.801, 0.563, 1.419, 2.089, RED if i else STOCK)
        f.b(x, 3.106, 10.87, 0.674, 1.522, 0.13, STEEL)
        for j in (-1, 0, 1):
            casting(f).lathe(
                x,
                3.106 + 0.451 * j,
                [(10.982, 0.168), (11.345, 0.123), (11.38, 0.15), (11.418, 0.15)],
                199 if i else PAINT,
                10,
            )
    g = f.at(5.85, 11.288, pi, 5)
    for x in (0.824, 2.239):
        for z in (1.179, 3.927, 6.003):
            pane(g, x, z, 0.902, 1.298, PAINT, 0, True)
    counter(f)


def pharmacy(f):
    # The residential entrance and the pharmacy have independent frames.
    x = 1.391
    f.wall(x, -0.012, 0.158, 1.116, 2.163, BLACK)
    f.wall(x, -0.026, 0.189, 1.008, 2.05, STEEL)
    surround(f, x, -0.061, 0.16, 1.148, 2.179, BLACK, 0.073)
    for u in (-0.194, 0.194):
        surround(f, x + u, -0.05, 1.165, 0.308, 0.944, BRASS, 0.021)
    surround(f, x, -0.049, 0.347, 0.739, 0.607, BRASS, 0.021)
    f.b(x, -0.071, 1.036, 0.25, 0.099, 0.052, BRASS)
    f.b(0.597, -0.031, 1.351, 0.267, 0.101, 0.331, IRON)
    for j in range(3):
        f.wall(0.596, -0.091, 1.398 + 0.104 * j, 0.184, 0.034, SILVER)
    f.b(x, -0.066, 2.515, 1.161, 0.163, 0.818, STEEL)
    for title, z, w, h in (
        ("WEST BANK", 3.057, 0.909, 0.141),
        ("COURT", 2.844, 0.541, 0.132),
        ("271", 2.653, 0.241, 0.104),
    ):
        f.sign(title, x, -0.161, z, w, h, BRASS)
    f.b(5.15, -0.042, 3.429, 4.826, 0.154, 0.739, WHITE)
    for j, mat in enumerate((GOLD, 225, BLUE)):
        f.plate(
            (3.069 + j * 0.122, -0.13, 3.69),
            (3.157 + j * 0.122, -0.13, 3.69),
            (3.215 + j * 0.122, -0.13, 3.93),
            (3.127 + j * 0.122, -0.13, 3.93),
            mat,
        )
    f.sign("DAY LEWIS PHARMACY", 5.421, -0.131, 3.704, 3.549, 0.211, BLUE, 0.12)
    f.b(5.15, -0.086, 2.848, 4.809, 0.217, 0.301, STEEL)
    for j in range(4):
        f.wall(5.147, -0.205, 2.876 + j * 0.074, 4.75, 0.019, BLACK)
    # Blue cash terminal from the dated photograph. Open glazed shop to its right.
    f.wall(3.283, -0.044, 0.154, 1.091, 2.722, BLUE)
    f.wall(3.283, -0.061, 2.352, 1.06, 0.483, WHITE)
    f.b(3.522, -0.093, 1.017, 0.391, 0.141, 0.653, SILVER)
    f.wall(3.522, -0.176, 1.324, 0.282, 0.213, STEEL)
    f.b(3.505, -0.159, 1.155, 0.209, 0.076, 0.047, BLACK)
    f.wall(3.033, -0.061, 1.471, 0.271, 0.299, GOLD)
    f.wall(5.69, -0.021, 0.164, 3.649, 2.676, 191)
    for u in (2.788, 3.837, 4.509, 5.641, 6.691, 7.498):
        f.b(u, -0.08, 0.151, 0.087, 0.189, 2.701, STEEL)
    for z in (0.18, 2.42):
        f.b(5.673, -0.1, z, 3.651, 0.193, 0.092, STEEL)
    for j in range(23):
        f.wall(3.96 + j * 0.156, -0.037, 1.352, 0.037, 0.043, WHITE)
    for x in (5.502, 5.783):
        f.b(x, -0.127, 1.011, 0.037, 0.067, 0.291, SILVER)
    for j, x in enumerate((4.158, 7.09)):
        f.wall(x, -0.042, 0.828, 0.474, 0.781, PAINT)
        f.wall(x, -0.058, 1.419, 0.437, 0.136, (BLUE, 224)[j])
        for i in range(4):
            f.wall(x, -0.06, 0.957 + i * 0.102, 0.314, 0.029, STEEL)


def guard(f, w, y, z):
    # Thin uprights have four sides, with their ends enclosed by the two rails.
    for base in (z + 0.129, z + 1.079):
        f.b(0, y, base, w + 0.031, 0.042, 0.047, STEEL)
    count = round(w / 0.126)
    for i in range(count + 1):
        x = (i / count - 0.5) * w
        r = 0.018 if i % 7 == 0 or i == count else 0.011
        post = [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]
        shell(
            [f.p(a, b, z + 0.146) for a, b in post],
            [f.p(a, b, z + 1.094) for a, b in post],
            STEEL,
            f.k,
        )
        if i % 7 == 0:
            f.b(x, y, z - 0.011, 0.041, 0.041, 0.156, STEEL)


def balcony(f, width, z):
    f.b(0, -0.519, z - 0.164, width, 1.102, 0.177, IRON)
    f.b(0, -1.057, z - 0.081, width + 0.022, 0.063, 0.071, BLACK)
    for s in (-1, 1):
        f.b(s * (width / 2 - 0.19), -0.483, z - 0.241, 0.111, 1.001, 0.08, STEEL)
        guard(f.at(s * (width / 2 - 0.021), -0.53, pi / 2), 0.942, 0, z)
    guard(f, width - 0.061, -1.031, z)


def lights(f, z, w, middle=False):
    h = 1.565 if middle else 2.119
    z += 0.541 if middle else 0
    f.wall(0, -0.011, z - 0.063, w + 0.169, h + 0.143, BLACK)
    f.wall(0, -0.023, z, w, h, GLASS if f.k % 3 else BLIND)
    surround(f, 0, -0.071, z, w, h, STEEL, 0.075)
    f.b(0, -0.078, z + 0.046, 0.068, 0.101, h - 0.092, STEEL)
    f.b(0, -0.037, z - 0.058, w + 0.185, 0.26, 0.062, IRON)
    if middle:
        f.wall(0, -0.118, z + 0.352, w, 0.071, STEEL)
    else:
        for s in (-1, 1):
            f.b(s * 0.098, -0.104, z + 0.921, 0.035, 0.089, 0.149, SILVER)


def court(f):
    # Keep the shop's right return behind the polygon of the vehicle opening,
    # and follow the splayed theatre wall before turning back to the rear lane.
    left = [(-2.986, 14.797), (-1.707, 8.596), (-1.195, 8.367), (-0.301, 1.20)]
    right = [(8.589, 0.751), (5.646, 12.056), (4.657, 16.714)]
    ground = [(0.029, 0), (7.605, 0), (7.605, 0.506), *right, *left]
    volume(f, ground, 0.046, 3.579, STOCK, COPING)
    # The terrace wall obscures the sills of the first storey only.
    volume(
        f,
        [(0.036, -0.009), (7.598, -0.009), (7.598, 0.208), (0.036, 0.208)],
        3.566,
        4.543,
        STOCK,
        ZINC,
    )
    f.b(3.808, 0.097, 4.538, 7.603, 0.286, 0.069, IRON)
    upper = [
        (-0.099, 0.764),
        (8.581, 0.764),
        (5.691, 11.951),
        (5.238, 14.281),
        (-2.546, 12.499),
        *left[1:],
    ]
    volume(f, upper, 3.568, 12.503, STOCK)
    volume(f, upper, 12.495, 12.607, ZINC)
    pharmacy(f)
    # Pair of outer bays around a narrower centre light. The eastern rail
    # finishes just short of the medical centre vehicle access.
    for i, z in enumerate((3.606, 6.37, 9.148)):
        for j, x in enumerate((1.699, 4.191, 6.561)):
            g = f.at(x, 0.764, index=1 + (3 * i + j) % 8)
            lights(g, z + 0.049, 1.285 if j == 1 else 1.657, j == 1)
            if i and j != 1:
                balcony(g.at(-0.211 if j == 2 else 0, 0), 2.565 if j == 2 else 2.733, z)
    for x in (3.202, 7.973):
        f.b(x, 0.696, 3.588, 0.077, 0.146, 8.53, IRON)
        for z in (4.819, 7.533, 10.518, 11.998):
            f.b(x, 0.677, z, 0.112, 0.18, 0.074, STEEL)
    # The smaller top floor sits behind a continuous terrace.
    pent = [(-0.295, 2.561), (7.801, 2.561), (5.509, 11.339), (-1.54, 9.684)]
    volume(f, pent, 12.574, 14.984, 229)
    volume(f, pent, 14.963, 15.099, ZINC)
    for j, x in enumerate((1.298, 3.811, 6.309)):
        lights(f.at(x, 2.561, index=4 + j), 12.698, 1.441)
    guard(f.at(3.833, 0.848), 7.779, 0, 12.605)
    for x in (-0.055, 7.724):
        guard(f.at(x, 1.716, pi / 2), 1.716, 0, 12.605)
    f.b(2.903, 6.697, 15.063, 2.287, 2.519, 0.525, STOCK)
    f.b(2.903, 6.697, 15.574, 2.42, 2.622, 0.084, ZINC)
    for j in range(6):
        f.wall(2.923, 5.427, 15.191 + 0.052 * j, 1.341, 0.022, STEEL)
    rear, width = elevation(f.p(*upper[3], 0)[:2], f.p(*upper[4], 0)[:2], f.k + 7)
    for i, z in enumerate((3.741, 6.522, 9.294)):
        for j in range(3):
            pane(
                rear.at(0, 0, index=j % 2),
                width * (j + 0.5) / 3,
                z,
                1.359,
                1.946,
                STEEL,
            )
        if i:
            balcony(rear.at(width / 2, 0), 2.514, z - 0.068)


def run():
    # A changed extract needs a fresh check against both vehicle entrances.
    rings = {r[0]: r[1][0] for r in data()["buildings"] if r[0] in EXCLUDE}
    for uid, f, size, build in (
        (MEZZA, LEFT, 5.848, mezza),
        (WEST_BANK, RIGHT, 8.977, court),
    ):
        for p, x in zip(rings[uid][-2:], (0, size)):
            if max(abs(a - b) for a, b in zip(f.p(x, 0, 0), p)) > 0.003:
                raise ValueError(f"Recheck the mapped frontage of {uid}")
        build(f)
