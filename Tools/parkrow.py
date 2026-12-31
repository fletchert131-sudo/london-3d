"""1–11 Park Row, Greenwich. Drawn to the mapped party walls and street edge.

The JLL photograph and plan of the stepped rear return fix the transition
at 9/10. The suite of pale cast lintels, panel doors, lead canopies and
boundary details continues south after the Savills view. See ParkRow.md.
"""

import itertools
from math import atan2, dist, pi
from random import Random

from district import data
from frontyards import shrub
from kiln_pair import volume
from mesh import tri
from stockedge import casting, disc, elevation, fence

# Numbers 10 and 11 run in the opposite order in the source index.
WAYS = (*range(1092086757, 1092086766), 1092086756, 1092086755)
EXCLUDE = set(WAYS)
KEYS = (*range(54460, 54466), *range(49764, 49769))
SEVEN, _ = elevation((5695.31, -3092.03), (5697.39, -3096.68), KEYS[6])
CAMERAS = [
    SEVEN.view("Park Row sash windows", (5.8, -10.4, 2.1), (-2.6, 0, 4.36), 52),
    SEVEN.view("Greenwich railings", (-6.65, -4.35, 1.79), (-0.88, -0.5, 1.92), 51),
    SEVEN.view("Park Row threshold", (-7.71, -8.68, 2.14), (-8.16, 0, 4.64), 61),
    SEVEN.view("Park Row gardens", (22.7, -5.46, 1.94), (12, -0.6, 2.4), 52),
    SEVEN.view("Park Vista approach", (40, -8.21, 2.37), (16.9, 0, 3.72), 54),
    SEVEN.view("Newton balconies", (-17.65, -10.81, 5.43), (-13.4, 0, 6.22), 55),
    SEVEN.view("Park Row chimney line", (28, -19, 15.7), (-1, 2.2, 5.32), 49),
]
STOCK, RED, CLAY, BROWN = 197, 196, 199, 200
SASH, IVORY, STONE, STOOL = 222, 203, 198, 212
GLASS, LIGHT, SHADE, IRON, DARK, BRASS = 201, 214, 207, 204, 205, 186
PAVING, GRANITE, GRILLE, SETT, CHANNEL = 105, 106, 110, 111, 113
SLATE, ZINC = 19, 221
DEPTHS = (1.81, 1.84, 1.88, 1.91, 1.94, 1.98, 2.01, 2.05, 2.08, 2.13, 2.15)
COATS = (205, 224, 215, 208, 222, 205, 185, 205, 205, 205, 208)


def head(f, x, z, w, paint, ornate):
    # Cast lintel. The curved shoulders and raised scrolls catch raking light.
    f.b(x, -0.082, z, w + 0.27, 0.206, 0.22, paint)
    f.b(x, -0.109, z + 0.213, w + 0.307, 0.234, 0.039, SASH)
    f.b(x, -0.087, z - 0.052, w + 0.026, 0.12, 0.052, STONE)
    for s in (-1, 1):
        u = x + s * (w * 0.5 + 0.057)
        f.b(u, -0.084, z - 0.227, 0.152, 0.2, 0.236, paint)
        f.plate(
            (u, -0.182, z - 0.225),
            (u - s * 0.114, -0.182, z - 0.133),
            (u - s * 0.151, -0.182, z),
            (u, -0.182, z),
            paint,
        )
        disc(f, u, -0.188, z - 0.083, 0.049, STONE, 8)
        if ornate:
            # A pair of carved leaves set diagonally in the panel.
            for j in range(2):
                q = x + s * (0.133 + j * 0.193)
                f.plate(
                    (q - 0.091 * s, -0.191, z + 0.112),
                    (q, -0.201, z + 0.041),
                    (q + 0.089 * s, -0.191, z + 0.098),
                    (q, -0.207, z + 0.159),
                    SASH,
                )
            # Volutes turn inward over the shoulder. The outer arch throws
            # a distinct shadow down both jambs at low sun angles.
            if w > 1 or f.k in KEYS[6:9]:
                path = [
                    (0, 0.197),
                    (0.209, 0.127),
                    (0.354, 0.193),
                    (0.48, 0.16),
                    (0.518, 0.088),
                    (0.451, 0.034),
                    (0.386, 0.058),
                    (0.396, 0.113),
                ]
                for (u1, h1), (u2, h2) in itertools.pairwise(path):
                    l1 = x + s * u1 * w
                    l2 = x + s * u2 * w
                    f.plate(
                        (l1, -0.216, z + h1),
                        (l2, -0.216, z + h2),
                        (l2, -0.22, z + h2 + 0.019),
                        (l1, -0.22, z + h1 + 0.019),
                        SASH,
                    )
    disc(f, x, -0.195, z + 0.103, 0.077, STONE, 10)
    disc(f, x, -0.205, z + 0.103, 0.048, SASH, 8)


def sash(f, x, z, w, h, mode, paint=SASH):
    # The two sash planes sit either side of the meeting rail. Narrow
    # louvres in the bottom sash leave the reflected sky visible above.
    f.wall(x, -0.017, z - 0.05, w + 0.096, h + 0.096, DARK)
    f.wall(x, -0.028, z, w, h, LIGHT if mode == "lit" else GLASS)
    if mode == "shade":
        for s in (-1, 1):
            f.wall(x + s * w * 0.354, -0.034, z, w * 0.273, h, SHADE)
        f.wall(x, -0.035, z + 0.868 * h, w, 0.131 * h, SHADE)
    if mode in ("shutters", "full"):
        n = 9 if mode == "shutters" else 18
        for j in range(n):
            zz = z + (j + 0.49) * h / 18
            f.plate(
                (x - w * 0.49, -0.044, zz),
                (x + w * 0.49, -0.044, zz),
                (x + w * 0.49, -0.035, zz + h * 0.039),
                (x - w * 0.49, -0.035, zz + h * 0.039),
                IVORY,
            )
        for s in (-1, 1):
            f.wall(x + s * w * 0.252, -0.054, z, 0.033, h * n / 18, SASH)
    for s in (-1, 1):
        f.b(x + s * (w - 0.044) / 2, -0.068, z, 0.054, 0.073, h, paint)
        f.wall(x, -0.087, z + (h - 0.055) * (s + 1) * 0.5, w, 0.055, paint)
    f.wall(x, -0.058, z, 0.023, h, paint)
    f.b(x, -0.077, z + 0.486 * h, w, 0.087, 0.056, paint)


def bay(f, n, paint, mode):
    # Width 2.6 m. The projecting front and TWO oblique lights are glazed.
    edges = [(-1.30, 0.01), (-0.853, -0.788), (0.853, -0.788), (1.30, 0.01)]

    def profile(extra):
        return [(x * (1 + extra), y * (1 + extra)) for x, y in edges]

    volume(f, edges, -0.015, 1.033, BROWN if n in (3, 9) else STOCK)
    volume(f, profile(0.082), 1.032, 1.151, paint, SASH)
    volume(f, edges, 1.15, 3.24, paint, paint)
    volume(f, profile(0.045), 3.239, 3.315, RED, RED)
    volume(f, profile(0.075), 3.314, 3.385, DARK)
    lower = [(*q, 3.39) for q in profile(0.105)]
    upper = [(*q, 3.701) for q in profile(-0.49)]
    for j, (a, b) in enumerate(itertools.pairwise(edges)):
        face = f.at(*a, atan2(b[1] - a[1], b[0] - a[0]))
        width = dist(a, b)
        sash(face, width / 2, 1.18, width - 0.396, 1.745, mode)
        face.b(width / 2, -0.069, 1.135, width, 0.114, 0.061, SASH)
        if j == 1:
            head(face, width / 2, 2.94, width - 0.354, paint, True)
        else:
            face.b(width / 2, -0.048, 2.956, width - 0.021, 0.137, 0.236, paint)
            disc(face, width / 2, -0.12, 3.081, 0.067, SASH, 9)
        f.plate(lower[j], lower[j + 1], upper[j + 1], upper[j], SLATE)
    for a, b in zip(lower, upper):
        f.bar(a, b, 0.036, ZINC)
    f.flat(0, -0.201, 3.701, 0.876, 0.403, SLATE)
    for x, y in edges[1:3]:
        f.b(x, y, 1.16, 0.224, 0.182, 1.706, paint)
        f.b(x, y, 2.815, 0.272, 0.221, 0.086, SASH)
        f.b(x, y, 2.9, 0.301, 0.235, 0.284, paint)
        disc(f, x, y - 0.122, 3.057, 0.072, STONE, 10)


def porch(f, n, coat, paint):
    # Real opening through the street wall. All door furniture lies
    # behind the masonry and can be seen on the approach from the park.
    for s in (-1, 1):
        f.b(s * 0.556, 0.349, 0.412, 0.106, 0.773, 2.58, paint)
        f.b(s * 0.467, 0.691, 0.448, 0.054, 0.093, 2.423, IVORY)
    f.b(0, 0.332, 2.923, 1.042, 0.735, 0.107, paint)
    f.b(0, 0.281, 0.357, 1.033, 0.981, 0.107, STONE)
    f.b(0, 0.748, 0.459, 0.935, 0.079, 2.418, coat)
    f.wall(0, 0.703, 2.506, 0.873, 0.355, GLASS)
    f.b(0, 0.682, 2.463, 0.951, 0.077, 0.057, IVORY)
    for s in (-1, 1):
        for z, h in ((0.656, 0.548), (1.429, 0.878)):
            f.wall(s * 0.211, 0.702, z, 0.355, h, DARK if coat != SASH else STONE)
            f.b(s * 0.211, 0.689, z + 0.033, 0.293, 0.025, h - 0.066, coat)
    f.b(0, 0.642, 1.292, 0.297, 0.083, 0.061, BRASS)
    disc(f, 0.324, 0.639, 1.565, 0.047, BRASS, 10)
    f.sign(str(n), 0, 0.65, 2.189, 0.119, 0.149, DARK if coat == SASH else IVORY, 0.15)
    head(f, 0, 2.965, 1.03, paint, True)
    for j in range(2):
        f.b(0, -0.282 - 0.286 * j, 0.095, 1.174, 0.283, 0.275 - j * 0.124, STOOL)


def traditional(f, w, outline, n):
    paint = STONE if n in (2, 4, 7) else IVORY
    mode = (
        "lit",
        "shutters",
        "shade",
        "clear",
        "full",
        "shade",
        "clear",
        "shutters",
        "shade",
    )[n - 1]
    door = w - 0.827
    # The floor plan shows a single storey kitchen return behind the two
    # upper bedrooms. Keep it separate from the higher main roof.
    mass = outline[:]
    if n == 9:
        x, y = outline[-2]
        volume(f, [(x, y), (outline[2][0], y), *outline[2:4]], -0.04, 3.32, STOCK)
        mass = [*outline[:2], (outline[2][0], y), outline[-1]]
    depth = mass[-1][1]
    cut = [
        mass[0],
        (door - 0.551, 0),
        (door - 0.551, 0.825),
        (door + 0.551, 0.825),
        (door + 0.551, 0),
        *mass[1:],
    ]
    brick = STOCK if n not in (3, 8) else BROWN
    volume(f, cut, -0.03, 3.014, brick, brick)
    volume(f, mass, 3.013, 9.444, brick)
    porch(f.at(door, 0), n, COATS[n - 1], paint)
    bay(f.at(1.844, 0), n, paint, mode)
    for level, (z, h) in enumerate(((4.052, 1.824), (7.211, 1.572))):
        for j, x in enumerate((1.379, 3.768)):
            m = mode if n == 9 or level == 0 else ("clear", "shade", "lit")[(j + n) % 3]
            sash(f, x, z, 0.878, h, m)
            f.b(x, -0.079, z - 0.133, 1.129, 0.292, 0.128, paint)
            head(f, x, z + h + 0.036, 0.896, paint, True)
    f.b(w / 2, -0.126, 9.252, w - 0.045, 0.329, 0.171, IVORY)
    f.b(w / 2, -0.284, 9.386, w - 0.019, 0.156, 0.119, IRON)
    if n % 2 == 0 or n == 1:
        f.b(0.078, -0.119, 0.088, 0.081, 0.101, 9.327, DARK)
        for j in range(4):
            f.b(0.078, -0.131, 0.656 + 2.131 * j, 0.139, 0.134, 0.043, IRON)
    # Low slate planes with a shared ridge over the rooms and a shallower
    # rear plane where the original survey includes a kitchen return.
    left, right = 0.069, w - 0.069
    crest = 10.57
    a, b = (left, 4.09, crest), (right, 4.09, crest)
    for y in (-0.217, depth):
        f.plate((left, y, 9.45), (right, y, 9.45), b, a, SLATE)
    for x, p in ((left, a), (right, b)):
        tri(f.p(x, 0, 9.449), f.p(x, depth, 9.449), f.p(*p), 19, f.k)
    f.b(w / 2, 4.09, 10.526, w - 0.135, 0.168, 0.092, ZINC)
    if n % 2:
        f.b(0.311, 4.01, 10.07, 0.399, 1.45, 1.032, BROWN)
        f.b(0.311, 4.01, 11.093, 0.478, 1.54, 0.099, STONE)
        for j in range(4):
            casting(f).lathe(
                0.311,
                3.49 + j * 0.347,
                [(11.19, 0.129), (11.53, 0.106), (11.584, 0.128)],
                CLAY,
                7,
            )
            f.flat(0.311, 3.49 + j * 0.347, 11.588, 0.125, 0.125, DARK)
    for j in range(3):
        for x in (1.31, 3.83):
            if n != 9 or j >= 1 or x < 2.46:
                sash(f.at(x, depth, pi), 0, 1 + j * 3.031, 0.897, 1.563, "clear")
    if n == 9:
        sash(f.at(3.91, outline[2][1], pi), 0, 1, 1.43, 1.325, "shade")


def picture(f, x, z, w, h, split):
    f.wall(x, -0.012, z - 0.045, w + 0.123, h + 0.081, IRON)
    f.wall(x, -0.028, z, w, h, GLASS)
    for s in (-1, 1):
        f.b(x + s * (w + 0.041) / 2, -0.057, z - 0.042, 0.044, 0.076, h + 0.084, DARK)
        f.b(x, -0.05, z - 0.042 + (s + 1) * 0.5 * (h + 0.046), w, 0.083, 0.042, DARK)
    if split:
        f.b(x + split * w, -0.071, z, 0.068, 0.081, h, IRON)


def newton(f, w, outline, n):
    flip = n == 11
    volume(f, outline, -0.03, 8.122, STOCK)
    for j in (0, 1):
        picture(f, w / 2, 3.61 + 2.54 * j, 2.986, 1.385, -0.096 if flip else 0.096)
    x = w * 0.5 - (-0.734 if flip else 0.734)
    door = w * 0.5 + (-0.727 if flip else 0.727)
    picture(f, x, 1.483, 1.373, 0.984, 0)
    f.b(door, -0.081, 0.562, 1.004, 0.213, 2.019, IRON)
    f.wall(door, -0.197, 0.618, 0.908, 1.842, COATS[n - 1])
    f.b(door - 0.287, -0.226, 0.793, 0.044, 0.061, 1.452, 221)
    for s in (-1, 1):
        f.b(door + s * 0.691, -0.084, 2.021, 0.091, 0.197, 0.156, IRON)
    f.b(door + (-0.707 if flip else 0.707), -0.127, 1.096, 0.339, 0.313, 0.376, IRON)
    f.sign(str(n), door + 0.197, -0.215, 2.163, 0.189, 0.145, IVORY, 0.14)
    # Brick parapet drops between the returns. Glass doors and coping are
    # behind the balcony railing, rather than pasted onto a fourth brick wall.
    for x in (0.323, w - 0.323):
        f.b(x, 1.383, 8.088, 0.514, 2.751, 0.343, STOCK)
        f.b(x, 1.383, 8.428, 0.528, 2.762, 0.047, ZINC)
    f.b(w / 2, 0.147, 8.108, w - 1.1, 0.297, 0.064, ZINC)
    fence(f.at(0, 0.136), 0.093, w - 0.093, 0.944, 8.166)
    step = 2.615
    f.b(w / 2, step + 2.989, 8.116, w - 0.171, 5.98, 2.661, STOCK)
    f.b(w / 2, step + 2.989, 10.774, w - 0.139, 6.067, 0.109, ZINC)
    picture(f.at(0, step), w / 2, 8.261, w - 0.55, 2.261, 0.037)
    depth = outline[2][1]
    for j in range(3):
        picture(f.at(w / 2, depth, pi), 0, 0.813 + j * 2.565, 2.974, 1.803, -0.12)
    picture(f.at(w / 2, step + 5.982, pi), 0, 8.67, 2.551, 1.739, 0.089)
    if flip:
        for i in range(3):
            picture(f.at(-0.005, 3.05, -pi / 2), 0, 1.58 + i * 2.556, 0.913, 0.771, 0)
    # Broad deck boards with shallow riser lights and a potted standard.
    d = DEPTHS[n - 1]
    f.flat(w / 2, -d / 2, 0.111, w - 0.044, d, PAVING)
    for j in range(4):
        y = -0.246 - 0.448 * j
        top = 0.601 - 0.122 * j
        f.b(door, y, 0.097, 1.189, 0.446, top - 0.097, IVORY)
        f.flat(door, y, top + 0.004, 1.214, 0.446, STOOL)
        for s in (-1, 1):
            f.wall(door + s * 0.394, y - 0.231, top - 0.076, 0.118, 0.032, LIGHT)
        for i in range(8):
            f.flat(door + (i - 3.5) * 0.139, y, top + 0.008, 0.009, 0.443, GRANITE)
    for s in (-1, 1):
        t = door + s * 0.849
        if 0 < t < w:
            f.b(t, -0.346, 0.11, 0.408, 0.448, 0.351, DARK)
            casting(f).lathe(
                t, -0.346, [(0.454, 0.207), (0.553, 0.186), (1.112, 0.054)], 210, 9
            )
    plant = casting(f).child(x, -0.512)
    plant.lathe(0, 0, [(0.109, 0.18), (0.473, 0.237), (0.529, 0.239)], CLAY, 9)
    plant.limb((0, 0, 0.498), (0, 0, 1.267), 0.028, 0.016, 69, 5)
    shrub(plant.child(0, 0, z=1.032), 0, 0, 0.746, 0.753, 0.751, Random(n), 0)
    if flip:
        f.flat(w - 1.101, -1.349, 0.126, 1.811, 1.196, 47)
        for i in range(3):
            shrub(
                casting(f),
                w - 0.487 - 0.58 * i,
                -1.309,
                0.654,
                0.701,
                0.665,
                Random(11 + i),
                45,
            )
    else:
        # The diagonal cap of the party wall steps up towards the old row.
        for i in range(5):
            f.b(
                w - 0.14,
                -d + 0.227 + i * 0.41,
                0.081,
                0.228,
                0.407,
                0.711 + 0.16 * i,
                STOCK,
            )


def spears(f, w, z, ornate=False):
    # Thin iron bars need both planes when seen steeply along the pavement.
    fence(f, 0, w, 0.711, z)
    count = max(1, round(w / 0.144))
    for i in range(count + 1):
        x = w * i / count
        tri(
            f.p(x - 0.031, 0, z + 0.695),
            f.p(x + 0.031, 0, z + 0.695),
            f.p(x, 0, z + 0.831),
            IRON,
            f.k,
        )
        if ornate:
            f.wall(x, 0, z + 0.681, 0.078, 0.027, IRON)
            tri(
                f.p(x, -0.026, z + 0.681),
                f.p(x, 0.026, z + 0.681),
                f.p(x, 0, z + 0.823),
                IRON,
                f.k,
            )


def court(f, w, n):
    rng = Random(5734 + n)
    d = DEPTHS[n - 1]
    door = w - 0.827
    f.flat(w / 2, -d * 0.5, 0.106, w - 0.041, d, 40)
    f.flat(door, -d * 0.5, 0.108, 1.235, d, PAVING if n != 5 else GRANITE)
    if n in (2, 5, 7):
        # Recessed diamond tiles, retained on the walk and not across the public footway.
        for i in range(7):
            for j in range(7):
                x = door + (i - 3) * 0.165
                y = -d + 0.093 + j * 0.165
                f.plate(
                    (x - 0.079, y, 0.113),
                    (x, y - 0.079, 0.113),
                    (x + 0.079, y, 0.113),
                    (x, y + 0.079, 0.113),
                    107,
                )
    y = -d + 0.139
    width = w - 1.608
    height = {9: 0.413, 8: 0.589, 5: 0.756, 6: 0.312}.get(n, 0.537)
    f.b(0.063 + width / 2, y, 0.015, width, 0.197, height, STOCK)
    f.b(
        0.063 + width / 2,
        y,
        height + 0.015,
        width + 0.057,
        0.249,
        0.074,
        STOOL if n != 5 else IVORY,
    )
    if n not in (3, 6, 9):
        spears(f.at(0.116, y), width - 0.101, height + 0.091, n in (5, 7))
    f.b(0.108, -d / 2, 0.014, 0.145, d - 0.214, 0.444, BROWN)
    if n not in (3, 9):
        spears(f.at(0.102, y + 0.067, pi / 2), d - 0.328, 0.454)
    if n == 1:
        f.b(w - 0.079, -d / 2, 0.01, 0.12, d - 0.18, 0.769, STOCK)
    if n in (2, 4, 5, 7):
        # Hinges sit outboard of the tiled way. Keep the opening clear.
        for x in (door - 0.634, door + 0.634):
            f.b(x, y, 0.107, 0.061, 0.069, 0.996, IRON)
            disc(f, x, y - 0.041, 1.103, 0.044, IRON, 8)
    if n in (8, 5):
        # Bare gravel is intentional at 8. The dark planter sits beside the door.
        for x in [3.311] if n == 8 else [1.053, 2.665]:
            pot = casting(f).child(x, -1.066)
            pot.lathe(
                0,
                0,
                [(0.11, 0.127), (0.366, 0.258), (0.401, 0.269)],
                215 if n == 8 else CLAY,
                9,
            )
            shrub(pot.child(0, 0, z=0.321), 0, 0, 0.494, 0.525, 0.479, rng, 45)
    else:
        f.flat(1.846, -0.936 - (d - 1.338) * 0.5, 0.114, 3.022, d - 1.068, 47)
        for i in range(4):
            height = (
                [0.329, 0.873, 0.749, 0.259]
                if n == 9
                else [0.667, 0.529, 0.572, 0.814]
                if n == 7
                else [rng.uniform(0.39, 0.937) for _ in range(4)]
            )[i]
            shrub(
                casting(f).child(0, 0, z=0.074),
                0.665 + i * 0.744,
                -(d + 0.611) / 2,
                0.922,
                d - 1.155,
                height,
                rng,
                (0, 45, 46, 0)[i],
            )
        if n == 6:
            for s in (-1, 1):
                box = f.at(1.874 + 0.532 * s, -0.993)
                box.b(0, 0, 1.127, 0.506, 0.203, 0.158, IRON)
                shrub(
                    casting(box).child(0, 0, z=1.21),
                    0,
                    0,
                    0.568,
                    0.278,
                    0.299,
                    rng,
                    45,
                )
    # Bridge the survey rounding to the mapped footpath without moving its edge.
    f.flat(w / 2, -d - 0.048, 0.099, w - 0.039, 0.308, PAVING)


def pavement(f):
    # Existing asphalt, both mapped paths and the junction are retained.
    # The park side has a continuous yellow edge and a pair near the corner.
    f.flat(30.92, -3.154, 0.158, 51.941, 0.076, 108)
    f.flat(51.761, -2.994, 0.158, 10.253, 0.072, 108)
    for j in range(44):
        f.flat(3.48 + j * 1.215, 1.404, 0.156, 0.553, 0.065, 107)
    for u in (3.27, 56.214):
        for j in range(3):
            f.flat(u, 1.579 + j * 0.61, 0.157, 0.065, 0.308, 107)
    # Flush ironwork in the carriageway. Small recessed slots interrupt the
    # aggregate channel just inside the mapped granite band.
    for side in (-1, 1):
        f.flat(30.19, side * 3.251, 0.151, 52.91, 0.142, CHANNEL)
        for i in range(59):
            f.flat(3.819 + i * 0.899, side * 3.447, 0.14, 0.017, 0.204, CHANNEL)
        for u in (8.73, 27.49, 52.37) if side > 0 else (12.94, 41.29):
            x = f.at(u, side * 3.058)
            x.flat(0, 0, 0.163, 0.572, 0.421, GRILLE)
            for j in range(9):
                x.flat((j - 4) * 0.054, 0, 0.167, 0.03, 0.327, CHANNEL)
    for u, v in ((8.43, -1.147), (35.8, 0.852), (50.21, -0.442)):
        x = f.at(u, v, 0.066)
        x.flat(0, 0, 0.153, 0.876, 0.735, GRANITE)
        x.flat(0, 0, 0.157, 0.762, 0.644, GRILLE)
        for j in range(7):
            x.flat(0, (j - 3) * 0.084, 0.161, 0.679, 0.019, CHANNEL)
        x.flat(0, 0, 0.165, 0.025, 0.598, GRANITE)
    # Distinct joints in the worn stone footway, running to the kerb.
    for i in range(55):
        f.flat(2.826 + i * 0.987, 4.158, 0.125, 0.012, 1.134, CHANNEL)
    for u in (6.033, 20.493, 44.813):
        f.flat(u, 4.312, 0.129, 0.728, 0.525, GRANITE)
        f.flat(u, 4.312, 0.133, 0.651, 0.454, GRILLE)
        f.flat(u, 4.312, 0.137, 0.016, 0.418, CHANNEL)


def boundary(f):
    from wardian import tree

    # Museum wall, terminating before the entrance onto way 247205751.
    a, b = 5.71, 56.64
    for j in range(8):
        w = (b - a) / 8
        x = a + (j + 0.5) * w
        h = 2.427 + (j // 3) * 0.174
        f.b(x, -6.328, 0.018, w - 0.012, 0.322, h, IVORY)
        f.b(x, -6.288, 0.029, w - 0.023, 0.457, 0.328, IRON)
        f.b(x, -6.328, h + 0.017, w - 0.008, 0.431, 0.091, STONE)
        for u in [x - w / 2, x + w / 2] if j == 7 else [x - w / 2]:
            f.b(u, -6.326, 0.013, 0.443, 0.483, h + 0.217, IVORY)
            f.b(u, -6.326, h + 0.213, 0.566, 0.612, 0.117, STOOL)
    for j in range(5):
        casting(f).lathe(
            43.37 + j * 2.819,
            -3.972,
            [
                (0.115, 0.143),
                (0.282, 0.118),
                (1.037, 0.092),
                (1.111, 0.149),
                (1.163, 0.127),
            ],
            IRON,
            8,
        )
    for j, (x, h) in enumerate(
        ((10.21, 12.4), (19.64, 14.7), (30.85, 13.2), (41.52, 14.4), (52.02, 12.9))
    ):
        stem = casting(f).child(x, -7.989)
        stem.lathe(
            0,
            0,
            [(-0.037, 0.423), (1.24, 0.308), (4.4, 0.241), (h * 0.597, 0.165)],
            69,
            8,
        )
        # The plane trees fork above the wall. The leaders disappear into
        # the masked crown instead of ending in mid-air below the sprays.
        for arm in range(3):
            limb = stem.child(0, 0, j * 0.971 + arm * 2.1)
            limb.limb(
                (0, 0, 3.262 + arm * 0.443), (1.034, 0, h * 0.427), 0.134, 0.109, 69, 6
            )
            limb.limb(
                (1.034, 0, h * 0.427), (1.686, 0.331, h * 0.611), 0.111, 0.059, 69, 5
            )
            limb.limb(
                (1.034, 0, h * 0.427), (2.186, -0.393, h * 0.507), 0.071, 0.037, 69, 4
            )
        tree(stem, 0, 0, 0.007, h, Random(9973 + j))
    # Slim, tapered lanterns with a clear central glazed chamber.
    for x, y in ((16.9, 3.963), (33.77, -3.933)):
        lamp = casting(f).child(x, y)
        lamp.lathe(
            0,
            0,
            [
                (0.118, 0.123),
                (0.733, 0.099),
                (0.842, 0.069),
                (4.118, 0.047),
                (4.227, 0.125),
                (4.308, 0.156),
            ],
            IRON,
            8,
        )
        lamp.lathe(0, 0, [(4.31, 0.159), (4.724, 0.279)], LIGHT, 6)
        lamp.lathe(
            0,
            0,
            [(4.727, 0.316), (4.789, 0.311), (4.947, 0.065), (5.046, 0.029)],
            IRON,
            6,
        )
        for j in range(6):
            lamp.child(0, 0, j * pi / 3).rail(
                (0.159, 0, 4.302), (0.278, 0, 4.739), 0.021, IRON
            )


def run():
    db = data()
    plots = {i: p[0] for i, p, *_ in db["buildings"] if i in EXCLUDE}
    for n, (way, key) in enumerate(zip(WAYS, KEYS), 1):
        ring = plots[way]
        f, w = elevation(*ring[:2], key)
        assert 4.48 < w < 5.12
        outline = []
        for x, y in ring:
            u = (x - f.x) * f.c + (y - f.y) * f.s
            v = (y - f.y) * f.c - (x - f.x) * f.s
            outline.append((u + (0.017 if u < w / 2 else -0.017), v))
        if n < 10:
            traditional(f, w, outline, n)
            court(f, w, n)
            if n == 1:
                # Park Vista sees an uninterrupted cream gable over the garden wall.
                depth = outline[-1][1]
                f.plate(
                    (w - 0.007, 0, 0.014),
                    (w - 0.007, depth, 0.014),
                    (w - 0.007, depth, 9.452),
                    (w - 0.007, 0, 9.452),
                    STONE,
                )
                tri(
                    f.p(w - 0.007, 0, 9.452),
                    f.p(w - 0.007, depth, 9.452),
                    f.p(w - 0.007, 4.09, 10.569),
                    STONE,
                    key,
                )
        else:
            newton(f, w, outline, n)
    road = next(row for row in db["roads"] if row[0] == 32008782)
    assert road[2:5] == [3.33, "residential", "Park Row"]
    f, length = elevation(road[1][-1], road[1][-2], KEYS[4])
    assert 81 < length < 82
    pavement(f)
    boundary(f)
