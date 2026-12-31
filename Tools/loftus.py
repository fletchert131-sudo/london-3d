"""Queens Park Rangers, around the surveyed pitch on South Africa Road."""

from math import atan2, cos, hypot, pi, sin

from fulham import (
    ALLOY,
    BLACK,
    GLASS,
    IRON,
    LIGHT,
    STEEL,
    WHITE,
    Frame,
    pitch,
    terraces,
)
from mesh import prism, shaft, tri

GROUND = Frame(-10246.85, -75.06, -0.05762, 54700)
EXCLUDE = {17940814, 17940839, 256706773, 256706774, 256706775, 256706776}
CLEARANCE = GROUND.outline(
    [(-69.3, -50.2), (-2.9, -50.9), (76.7, -50.8), (74.3, -4.2), (73.9, 46.3), (27.1, 76), (-82.1, 55.3)]
)
CAMERAS = [
    GROUND.view("Loftus Road", (118, -127, 135), (0, 3, 9), 44),
    GROUND.view("Stanley Bowles Stand", (-34, 31, 2.08), (2, -35, 8), 43),
    GROUND.view("School End", (32, -23, 2.18), (-54, -1, 9), 39),
    GROUND.view("The Loft", (-16, 27, 1.91), (52, 0, 7.3), 41),
    GROUND.view("South Africa Road Stand", (27, -31, 4), (0, 39, 8), 46),
    GROUND.view("Loftus Road entrance", (31, 87, 1.91), (2, 65, 7), 44),
    GROUND.view("School End turnstiles", (-59.6, 71.83, 1.89), (-59.7, 56.5, 3.5), 62),
]
BLUE, SLATE, MESH, BRICK, STONE, DULL, BUFF = 185, 175, 229, 196, 173, 190, 182


def lettering(u, row):
    masks = {
        "Q": (14, 17, 17, 17, 21, 18, 13),
        "P": (30, 17, 17, 30, 16, 16, 16),
        "R": (30, 17, 17, 30, 20, 18, 17),
    }
    slot = round(u / 16.14)
    line = row - 3
    if slot not in (-1, 0, 1) or not 0 <= line < 14:
        return False
    x = (u - slot * 16.14 + 5.79) / 2.318
    return 0 <= x < 5 and masks["QPR"[slot + 1]][6 - line // 2] & (1 << (4 - int(x)))


def panels(f, v, top, w, n, m, base=0.137):
    f.b(0, v, base, w, 0.383, top - base, m)
    for j in range(n + 1):
        x = (j / n - 0.5) * w
        f.b(x, v + 0.185, base, 0.097, 0.132, top - base, STEEL if j % 4 == 0 else m)


def boards(f, v, w, n, label):
    f.b(0, v, 0.203, w, 0.19, 0.936, BLACK)
    f.b(0, v, 1.124, w, 0.212, 0.098, WHITE)
    for j in range(n):
        u = (j + 0.5 - n * 0.5) * w / n
        f.wall(u, v - 0.104, 0.263, w / n - 0.055, 0.796, BLUE if j % 2 else MESH)
        if j % 3 == 1:
            f.sign(label, u, v - 0.121, 0.463, w / n * 0.75, 0.399, WHITE)


def railing(f, x, v, z, w):
    for t in (0, 0.45, 0.914):
        f.b(x, v, z + t, w, 0.062, 0.069, ALLOY)
    n = max(1, round(w / 1.931))
    for j in range(n + 1):
        f.b(x + (j / n - 0.5) * w, v, z, 0.069, 0.063, 0.923, IRON)


def portals(f, v, z, w, n):
    for i in range(1, n):
        x = (i / n - 0.5) * w
        f.b(x, v, z, 1.873, 0.81, 1.841, STONE)
        f.wall(x, v - 0.422, z, 1.603, 1.702, BLACK)
        f.b(x, v - 0.203, z + 1.772, 0.468, 0.52, 0.108, LIGHT)
        for s in (-1, 1):
            f.b(x + s * 0.87, v - 0.121, z - 0.32, 0.059, 0.059, 1.32, WHITE)
            f.bar((x + s * 0.87, v - 0.138, z + 0.91), (x + s * 0.87, v - 1.46, z + 0.129), 0.061, WHITE)


def deck(f, v, z, w, n, label):
    f.b(0, v + 2.07, z - 0.41, w, 4.36, 0.452, 173)
    f.b(0, v, z - 0.78, w, 0.373, 1.11, WHITE)
    f.b(0, v, z - 0.85, w, 0.421, 0.109, BLUE)
    for j in range(n):
        x = (j + 0.5 - n * 0.5) * w / n
        f.wall(x, v - 0.209, z - 0.712, w / n - 0.074, 0.962, BLUE if j % 2 else WHITE)
        f.sign(label, x, v - 0.234, z - 0.451, w / n * 0.741, 0.421, WHITE if j % 2 else BLUE)
        f.b(x, v + 0.325, z - 1.039, 1.582, 0.246, 0.179, LIGHT)
    railing(f, 0, v, z + 0.36, w)


def roof(f, w, a, b, h, end=False, skin=SLATE):
    # Shallow folded metal sheet with a lattice girder every bay under the overhang.
    half = 0.5 * w
    rise = 0.77 if end else 1.04
    n = round(w / 5.32)

    def z(v):
        return h + rise * (v - a) / (b - a)

    for j in range(n):
        x = (j / n - 0.5) * w
        u = x + w / n
        f.plate((x, a, h), (u, a, h), (u, b, h + rise), (x, b, h + rise), skin)
        f.bar((x, a, h + 0.052), (x, b, h + rise + 0.052), 0.104, MESH)
        f.bar((x, a, h - 0.202), (x, b, h + rise - 0.202), 0.147, IRON)
        f.bar((x, a, h - 1.382), (x, b, h + rise - 1.773), 0.143, STEEL)
        for t in range(8):
            v = a + t * (b - a) / 8
            d = v + (b - a) / 8
            f.bar((x, v, z(v) - 0.24), (x, (v + d) * 0.5, z((v + d) * 0.5) - 1.36 - 0.049 * t), 0.091, ALLOY)
            f.bar((x, (v + d) * 0.5, z((v + d) * 0.5) - 1.36 - 0.049 * t), (x, d, z(d) - 0.24), 0.091, ALLOY)
        f.b(x, b - 0.47, 0.218, 0.196, 0.276, h + rise - 0.265, IRON)
        f.b((x + u) * 0.5, a + 0.414, h - 1.876, 1.294, 0.372, 0.156, LIGHT)
    f.b(0, a, h - 1.92, w, 0.463, 2.31, BLUE)
    f.b(0, a, h + 0.373, w, 0.562, 0.163, MESH)
    f.b(0, b, h + rise - 0.212, w, 0.417, 0.329, IRON)
    for x in (-half, half):
        f.plate((x, a, h - 1.85), (x, b, z(b) - 1.83), (x, b, z(b)), (x, a, h), BLUE)
    for j in range(1, 6):
        v = a + j * (b - a) / 6
        f.b(0, v, z(v) - 0.223, w, 0.154, 0.17, STEEL)


def flood(f, x, y):
    shaft(*f.p(x, y, 0.16), 34.43, 0.226, ALLOY, f.k, 12)
    shaft(*f.p(x, y, 15.22), 2.58, 0.34, STEEL, f.k, 12)
    for i in range(3):
        f.b(x, y, 32.912 + i * 0.796, 4.68, 0.226, 0.121, IRON)
        for j in range(6):
            u = x + (j - 2.5) * 0.787
            f.b(u, y - 0.292, 32.754 + i * 0.796, 0.673, 0.37, 0.551, BLACK)
            f.wall(u, y - 0.489, 32.79 + i * 0.796, 0.568, 0.478, LIGHT)
    for s in (-1, 1):
        f.bar((x, y, 31.18), (x + 1.94 * s, y, 33.17), 0.111, IRON)
        f.b(x + 2.047 * s, y, 32.861, 0.101, 0.177, 1.788, IRON)


def end(east):
    f = GROUND.at(0, 0, -pi * 0.5 if east else pi * 0.5, 11 if east else 12)
    rear = 69.52 if east else 71.01
    w = 68.14
    terraces(f, 55.43, 0.679, w, 14, 0.674, 0.316, 7, BLUE, lambda u, j: j >= 8, nosings=WHITE)
    terraces(f, 57.89, 7.001, w, 16, 0.703, 0.417, 7, BLUE, nosings=WHITE)
    deck(f, 57.74, 6.863, w, 7, "WE ARE QPR" if east else "QUEENS PARK RANGERS")
    portals(f, 63.48, 9.979, w, 7)
    boards(f, 54.563, w, 9, "QPR")
    panels(f, rear, 16.889, w, 64, BLUE)
    f.wall(0, rear - 0.221, 12.748, w, 3.478, IRON)
    roof(f, w, 51.663, rear, 16.08, True, 189)
    for s in (-1, 1):
        flood(f, 33.88 * s, rear - 0.711)
        f.b(31.98 * s, 58.97, 0.269, 0.181, 0.229, 13.982, WHITE)
    if not east:
        f.b(0, 55.55, 16.162, 9.92, 0.946, 5.331, STEEL)
        f.wall(0, 55.047, 16.53, 9.414, 4.657, BLACK)
        f.sign("QPR", 0, 55.01, 18.25, 5.71, 1.211, WHITE)
        for s in (-1, 1):
            f.bar((s * 4.08, 56, 21.16), (s * 4.08, 59.54, 16.66), 0.196, STEEL)
            f.b(s * 4.08, 56, 16.201, 0.156, 0.276, 5.209, IRON)
    else:
        f.sign("QPR", 0, 51.39, 14.891, 2.411, 0.786, WHITE)
    for i, (u, w0) in enumerate([(-7.5, 8.31), (18.36, 15.16)] if east else [(-1.4, 19.01), (18.7, 15.16)]):
        g = f.at(u, rear + 1.827 + (not east) * 2, pi, 22 + i)
        g.b(0, 1.964, 0.148, w0, 4.1, 10.92, BLUE)
        g.b(0, 1.88, 11.063, w0 + 0.219, 4.3, 0.168, STEEL)
        for z in (3.467, 7.625):
            g.wall(0, -0.101, z, w0 - 0.255, 1.324, GLASS)
            for j in range(9):
                g.b((j / 9 - 0.5) * w0, -0.125, z, 0.055, 0.067, 1.321, ALLOY)
        for u0 in (-2, 0, 2):
            gate(g, u0, 0)


def bowles():
    f = GROUND.at(0, 0, pi, 20)
    terraces(f, 35.024, 0.642, 109.49, 22, 0.683, 0.439, 7, BLUE, lettering, spacing=0.51)
    boards(f, 34.18, 106.5, 13, "QPR")
    portals(f, 42.478, 5.345, 109.49, 7)
    panels(f, 50.284, 17.041, 138.32, 117, BLUE, 3.379)
    panels(f, 50.11, 3.428, 138.3, 38, BRICK)
    roof(f, 138.51, 33.73, 50.333, 16.09)
    f.sign("THE STANLEY", -11.56, 33.469, 14.84, 18.15, 0.982, WHITE)
    f.sign("BOWLES STAND", 11.79, 33.469, 14.84, 19.21, 0.982, WHITE)
    for j in range(28):
        a, b = j * pi / 14, (j + 1) * pi / 14
        f.bar(
            (0.83 * cos(a), 33.435, 15.273 + 0.83 * sin(a)),
            (0.83 * cos(b), 33.435, 15.273 + 0.83 * sin(b)),
            0.078,
            WHITE,
        )
    f.sign("QPR", 0, 33.415, 15.046, 1.218, 0.451, WHITE)
    for s in (-1, 1):
        shaft(*f.p(s * 15.64, 35.59, 0.21), 14.89, 0.138, WHITE, f.k, 10)
        f.b(s * 62.58, 41.954, 0.217, 16.02, 16.32, 15.893, BLUE)
        g = f.at(s * 62.58, 33.784)
        for z in (5.54, 9.09, 12.647):
            glazing(g, 0, -0.03, z, 13.72, 1.541, 10)
            g.b(0, -0.11, z - 0.129, 14.2, 0.394, 0.136, ALLOY)
            g.b(0, -0.08, z + 1.53, 14.12, 0.311, 0.119, STEEL)
        g.b(0, -0.148, 2.164, 9.62, 0.116, 2.07, STEEL)
        g.sign("QUEENS PARK RANGERS", 0, -0.218, 2.92, 8.788, 0.483, WHITE)
    for x in (-64, -8, 54):
        g = f.at(x, 50.426, pi)
        for j in (-1, 0, 1):
            gate(g, j * 1.812, 0)


def paddock():
    f = GROUND.at(0, 0, 0, 30)
    terraces(f, 36.982, 0.668, 106.55, 10, 0.673, 0.29, 8, BLUE, nosings=WHITE)
    terraces(f, 41.36, 7.949, 106.51, 16, 0.779, 0.413, 8, BLUE, nosings=WHITE)
    deck(f, 41.093, 7.628, 106.72, 8, "QUEENS PARK RANGERS")
    portals(f, 46.589, 10.394, 106.51, 8)
    boards(f, 34.762, 106.52, 13, "QPR")
    f.b(0, 44.682, 3.151, 106.61, 2.078, 4.178, STEEL)
    f.wall(0, 43.615, 3.847, 106.52, 2.344, GLASS)
    for j in range(52):
        f.b((j - 25.5) * 2.045, 43.593, 3.866, 0.122, 0.129, 2.54, WHITE)
    f.b(0, 54.708, 0.121, 109.63, 1.533, 17.154, IRON)
    roof(f, 109.81, 35.487, 55.176, 16.786, False, 227)
    for x in (-35.48, 0, 35.48):
        shaft(*f.p(x, 40.991, 3.26), 12.496, 0.143, WHITE, f.k, 10)
    for x in (-10.69, 10.69):
        f.b(x, 36.124, 0.247, 12.13, 1.141, 0.43, IRON)
        for j in range(17):
            u = x + (j - 8) * 0.688
            f.b(u, 36.469, 0.643, 0.563, 0.219, 0.884, BLUE)
            f.b(u, 36.135, 0.708, 0.552, 0.533, 0.128, BLUE)
        f.b(x, 36.229, 1.637, 12.49, 1.39, 0.111, 230)
        for s in (-1, 1):
            f.b(x + s * 6.136, 36.404, 0.371, 0.064, 0.063, 1.347, ALLOY)
        f.flat(x, 35.068, 0.263, 12.172, 0.086, 107)
    for s in (-1, 1):
        g = f.at(s * 54.908, 34.127, -s * pi * 0.5, 1)
        for j in range(16):
            z = 0.781 + j * 0.368
            v = j * 0.556
            for k in range(7):
                a, b = k * pi / 14, (k + 1) * pi / 14

                def p(t, r, h, sign=s):
                    return (-r * sin(t) * sign, r * cos(t), h)

                g.plate(p(a, v + 0.19, z), p(b, v + 0.19, z), p(b, v + 0.747, z), p(a, v + 0.747, z), BLUE)
                g.plate(
                    p(a, v + 0.19, z - 0.372),
                    p(b, v + 0.19, z - 0.372),
                    p(b, v + 0.19, z),
                    p(a, v + 0.19, z),
                    IRON,
                )


def gate(f, x, v):
    f.b(x, v, 0.164, 1.586, 0.296, 2.449, BLACK)
    for s in (-1, 1):
        f.b(x + s * 0.747, v - 0.154, 0.154, 0.128, 0.166, 2.611, ALLOY)
    for j in range(9):
        f.b(x + (j - 4) * 0.149, v - 0.167, 0.198, 0.043, 0.072, 2.33, MESH)
    for h in (0.362, 2.415):
        f.b(x, v - 0.211, h, 1.476, 0.084, 0.075, ALLOY)
    f.b(x, v - 0.095, 2.504, 1.65, 0.319, 0.461, BLUE)
    f.b(x, v - 0.269, 2.912, 0.886, 0.154, 0.072, LIGHT)


def glazing(f, x, y, z, w, h, count):
    f.wall(x, y, z, w, h, GLASS)
    for height in (z, z + h):
        f.b(x, y - 0.066, height, w, 0.156, 0.112, ALLOY)
    for j in range(count + 1):
        u = x + (j / count - 0.5) * w
        f.b(u, y - 0.064, z, 0.086, 0.163, h, ALLOY)
        if j % 5 == 1:
            f.wall(u + w / (2 * count), y - 0.019, z + 0.08, w / count - 0.079, h - 0.148, 229)


def tower(f, x, y, w):
    # Curved metal skins wrap projecting stairs at both ends of the offices.
    r = w * 0.5
    f.b(x, y + 1.29, 0.166, w, 2.61, 17.836, BLUE)
    for j in range(21):
        a = j * pi / 21
        b = (j + 1) * pi / 21
        u, v = x - r * cos(a), y - r * sin(a)
        U, V = x - r * cos(b), y - r * sin(b)
        f.plate((u, v, 0.147), (U, V, 0.147), (U, V, 18.03), (u, v, 18.03), BLUE)
        f.b(u, v, 0.269, 0.058, 0.061, 17.734, BLUE)
        tri(f.p(u, v, 18.03), f.p(U, V, 18.03), f.p(x, y, 18.03), BLUE, f.k)
    glazing(f, x, y - r - 0.042, 5.189, 1.136, 10.658, 2)
    for z in (8.13, 11.37, 14.66):
        f.b(x, y - r - 0.119, z, 1.196, 0.093, 0.112, ALLOY)


def roof_plant(f):
    for x in (-31.81, 11.34, 36.24):
        f.b(x, 3.071, 17.131, 6.071, 4.327, 2.116, 173)
        f.b(x, 3.071, 19.209, 6.339, 4.501, 0.237, SLATE)
        for k in (-1, 1):
            f.wall(x + k * 1.26, 0.901, 17.749, 1.72, 1.082, BLACK)
            for j in range(6):
                f.b(x + k * 1.26, 0.846, 17.824 + 0.167 * j, 1.721, 0.126, 0.066, ALLOY)
    for x in (-42, -18, -16.4, -12.1, 19, 27.6):
        shaft(*f.p(x, 4, 17.17), 4.311, 0.083, MESH, f.k, 8)
        for j in range(3):
            a = j * pi * 2 / 3
            g = f.at(x, 4, a)
            g.b(0, -0.431, 19.541, 0.304, 0.143, 1.643, ALLOY)
            for h in (19.671, 21.071):
                g.b(0, -0.214, h, 0.073, 0.471, 0.061, IRON)
    railing(f, 0, 0.17, 17.299, 92.136)


def offices():
    f = GROUND.at(-4.61, 59.14, pi, 42)
    f.b(0, 2.774, 0.156, 110.47, 5.68, 17.007, STONE)
    f.b(0, 2.674, 17.14, 110.82, 5.925, 0.205, SLATE)
    f.b(0, -0.334, 4.162, 87.59, 4.82, 12.874, STONE)
    f.b(0, -0.613, 0.163, 87.53, 4.25, 4.019, BLUE)
    f.b(0, -0.331, 16.997, 88.03, 4.972, 0.212, 173)
    for x, y, w in [(0, -2.755, 87.21), (-49.32, -0.085, 10.66), (49.32, -0.085, 10.69)]:
        for j in range(3):
            z = 5.434 + j * 4.068
            glazing(f, x, y, z, w, 1.833, round(w / 2.35))
            f.b(x, y - 0.071, z - 0.361, w, 0.19, 0.241, 173)
        for k in range(round(w / 5.802)):
            u = x + (k / round(w / 5.802) - 0.5) * w
            f.b(u, y - 0.039, 4.55, 0.058, 0.066, 12.361, STEEL)
    tower(f, -37.113, -6.84, 5.78)
    tower(f, 21.76, -2.844, 4.363)
    roof_plant(f)
    g = GROUND.at(4.38, 65.75, pi, 43)
    g.b(0, 2.578, 3.864, 49.61, 5.23, 4.526, 173)
    g.b(0, 1.871, 8.359, 49.921, 4.137, 0.199, ALLOY)
    glazing(g, 0, -0.109, 6.31, 49.45, 1.972, 37)
    g.b(0, -0.242, 7.197, 49.49, 0.137, 0.142, WHITE)
    g.b(0, -0.16, 4.012, 49.88, 0.372, 2.269, WHITE)
    g.b(0, -0.128, 3.921, 50.02, 0.617, 0.147, ALLOY)
    g.sign("LOFTUS ROAD STADIUM", 0, -0.39, 4.414, 33.12, 1.412, BLUE, 0.138)
    for s in (-1, 1):
        g.b(21.119 * s, -0.377, 4.398, 3.06, 0.112, 1.505, BLUE)
        g.sign("QPR", 21.119 * s, -0.457, 4.709, 2.572, 0.819, WHITE, 0.111)
    g.b(0, 2.539, 0.137, 48.95, 3.079, 3.818, BLUE)
    for x in (-19.82, -12.07, -5, 0, 5.11, 12.31, 19.72):
        g.b(x, 0.638, 0.15, 0.416, 1.316, 3.829, BLUE)
        g.b(x, 0.06, 3.73, 1.249, 0.396, 0.167, LIGHT)
    for x in (-7.76, -2.315, 2.315):
        glazing(g, x, 0.976, 0.191, 4.139, 2.858, 4)
        for z in (0.54, 0.83):
            g.b(x, 0.864, z, 4.14, 0.137, 0.145, WHITE)
    for x, label in ((8.693, "BOX OFFICE"), (-16.11, "TICKETS")):
        glazing(g, x, 0.959, 1.17, 5.749, 1.363, 4)
        g.sign(label, x, 0.792, 2.838, 4.66, 0.413, WHITE)
    for x in (-22.339, 16.52, 22.417):
        for j in (-0.911, 0.911):
            gate(g, x + j, 0.82)
    for x in (-47.98, 48.62):
        g = f.at(x, -0.214)
        for j in (-3, -1, 1, 3):
            gate(g, j, 0)
        g.b(0, -0.255, 3.023, 8.612, 0.27, 0.882, BLUE)
        g.sign("TURNSTILES", 0, -0.422, 3.199, 6.874, 0.447, WHITE)


def yard():
    f = GROUND.at(0, 0, 0, 55)
    for s in (-1, 1):
        # Completed corners join the flat office roof to the low goal end spans.
        w, x = (20.81, -64.561) if s < 0 else (14.212, 62.041)
        g = f.at(x, 34.084)
        h = 17.017 if s < 0 else 16.234
        g.b(0, 12.381 if s < 0 else 7.422, 0.143, w, 19.771 if s < 0 else 14.886, h - 0.144, BLUE)
        d = 22.265 if s < 0 else 14.838
        g.b(0, d * 0.5, h - 0.39, w + 0.139, d + 0.117, 0.433, 189)
        g.b(0, 0.725, 14.244, w + 0.176, 3.071, 2.024, BLUE)
        g.b(0, d - 0.342, 0.139, w, 1.116, 3.88, BRICK)
        q = g.at(0, d + 0.29, pi)
        for j in range(6):
            gate(q, (j - 2.5) * 1.811, 0)
        q.b(0, -0.15, 3.039, 12.86, 0.29, 0.938, BLUE)
        q.sign(
            "SCHOOL END" if s < 0 else "LOFTUS ROAD",
            0.389 if s < 0 else 0,
            -0.311,
            3.251,
            9.128 if s < 0 else 10.017,
            0.477,
            WHITE,
        )
    # Painted kerb and vehicle bays track the bends in South Africa Road.
    g = f.at(-26, 67.11, atan2(18.6, 104.8))
    for y in (1.821, 2.071):
        g.flat(-8, y, 0.19, 89, 0.097, 177)
    for j in range(7):
        x = 27 + j * 5.63
        g.flat(x, 3.128, 0.198, 0.103, 1.87, 107)
        g.flat(x + 2.785, 2.213, 0.198, 5.629, 0.102, 107)
    for x in (-47.5, -3, 25.411):
        g.b(x, 1.171, 0.149, 0.141, 0.129, 7.416, IRON)
        g.b(x, 1.984, 7.497, 0.193, 1.852, 0.133, STEEL)
        g.b(x, 2.842, 7.382, 0.276, 0.563, 0.109, LIGHT)
    # Brick-lined route between the terraces to the home end.
    g = f.at(74.54, -6.07, pi * 0.5)
    g.flat(-0.412, -20, 0.176, 5.19, 40, 105)
    for s in (-1, 1):
        g.b((2.437 if s > 0 else -3.64), -16.938, 0.129, 0.318, 34.516, 2.072, BRICK)
        g.b((2.437 if s > 0 else -3.64), -16.938, 2.181, 0.426, 34.623, 0.133, BUFF)
    for x in (-1.931, 0, 1.931):
        gate(g, x, 0)
    g.b(0, -0.132, 3.037, 6.279, 0.273, 0.943, BLUE)
    g.sign("LOFTUS ROAD", 0, -0.298, 3.313, 5.58, 0.427, WHITE)
    for a, b in [
        ((73.93, 46.327), (27.119, 75.88)),
        ((73.94, 46.29), (74.12, -2.91)),
        ((74.48, -9.22), (74.872, -47.27)),
    ]:
        p = f.at((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, atan2(b[1] - a[1], b[0] - a[0]))
        w = hypot(b[0] - a[0], b[1] - a[1])
        p.b(0, 0, 0.16, w, 0.248, 1.42, BRICK)
        p.b(0, 0, 1.562, w, 0.297, 0.121, 173)
        p.b(0, 0, 2.751, w, 0.124, 0.101, IRON)
        for i in range(round(w / 0.173)):
            p.wall(i * 0.173 - w * 0.5, 0, 1.631, 0.042, 1.153, IRON)


def run():
    prism(CLEARANCE, 0.087, 0.164, 173, GROUND.k, 105)
    pitch(GROUND.at(0, 0, -pi * 0.5), 66, 102)
    bowles()
    end(False)
    end(True)
    paddock()
    offices()
    yard()
