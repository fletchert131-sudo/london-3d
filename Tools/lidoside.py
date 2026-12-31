"""Dulwich Road, between Milton Road and the Lido. © OpenStreetMap contributors.

Five independent hipped pairs. Mapped orientation, width, depth and surveyed
ridge heights. The slope of the pavement sets each garden's individual length.
"""

from itertools import pairwise
from math import cos, pi, sin
from random import Random

import district
import mesh
import riverside
from dulwich import F, edge, loop, shape
from stockedge import elevation

PAIRS = (1026352877, 1026352878, 1026352875, 1026352874, 1026352873)
EXCLUDE = set(PAIRS)
COURTS = (142242674, 1259070300)
BASE = 60370
RUBY, STOCK, ASHLAR, RED, SOOT = 196, 197, 198, 199, 200
GLASS, BLACK, CREAM, IRON, INK, SILVER, ROOM, WOOD = range(201, 209)
PINE, BLOOM, BLUE, GOLD, LEAD, WHITE, OXBLOOD = 210, 214, 215, 217, 221, 222, 223
ALLOY, STEEL, SLATE = 227, 228, 229
PAVE, GRANITE, WHITE_LINE, YELLOW = 105, 106, 107, 108
CAMERAS = [
    F.view("Dulwich Road garden steps", (-54.7, 61.11, 2.12), (-66.1, 40.8, 4.66), 53),
    F.view("Regent Road mouth", (-18.026, 55.886, 2.12), (-31.5, 73.43, 3.1), 55),
    F.view("Across from Brockwell Lido", (-48.2, 26.2, 57), (-34, 93, 2.47), 58),
    F.view("Front garden", (-78.35, 54.52, 1.98), (-73.7, 42, 3.72), 54),
    F.view("Milton Road corner", (-90.53, 64.29, 2.1), (-113.11, 43.11, 5.38), 49),
    F.view("Roofscape", (-98.2, 88.14, 34.7), (-99.61, 37.05, 7.2), 54),
    F.view("Park side", (-58.63, 8.83, 4.44), (-83.16, 32.2, 5.91), 51),
    F.view("Regent Road courts", (-21.5, 90.2, 2.15), (-38.49, 112.31, 2.41), 53),
    F.view("Behind the pub", (-33.15, 105.24, 12.43), (-52.13, 82.13, 3.84), 57),
]


def sash(f, x, z, w, h, i, trim=WHITE, dress=True):
    # Deep black pocket, pane, blind and projecting sill, stepped vertically
    # to leave the brick visible between the lintel and the next window.
    f.wall(x, -0.024, z - 0.05, w + 0.174, h + 0.124, BLACK)
    f.wall(x, -0.047, z, w, h, ROOM if i % 5 in (1, 3) else GLASS)
    if i % 4 != 2:
        d = h * (0.079 + 0.059 * (i % 4))
        f.wall(x, -0.061, z + h - d, w - 0.09, d, SLATE if i % 3 else CREAM)
    for s in (-1, 1):
        f.wall(x + s * w * 0.5, -0.081, z - 0.01, 0.074, h + 0.02, trim)
    for d in (0, 0.485, 0.982):
        f.wall(x, -0.095, z + d * h, w + 0.078, 0.056, trim)
    if i % 4 in (1, 2) and w > 0.77:
        f.wall(x, -0.104, z, 0.035, h, trim)
    if not dress:
        return
    f.b(x, -0.077, z - 0.115, w + 0.32, 0.255, 0.114, ASHLAR)
    if i % 4:
        f.plate(
            (x - 0.5 * w - 0.092, -0.052, z + h + 0.043),
            (x + 0.5 * w + 0.092, -0.052, z + h + 0.043),
            (x + 0.5 * w + 0.21, -0.052, z + h + 0.28),
            (x - 0.5 * w - 0.21, -0.052, z + h + 0.28),
            RUBY if i % 3 else ASHLAR,
        )
        f.wall(x, -0.067, z + h + 0.038, 0.141, 0.302, CREAM)
    else:
        f.b(x, -0.084, z + h + 0.06, w + 0.28, 0.22, 0.16, CREAM)


def bay(f, x, crown, j, body):
    # Canted three-light bays, one and two principal-storey variants.
    b = f.at(x, 0)
    profile = [(-1.87, 0), (-1.206, -1.029), (1.206, -1.029), (1.87, 0)]
    shape(b, profile, 0.045, crown, body, LEAD)
    for n, (a, c) in enumerate(pairwise(profile)):
        g, w = edge(b, a, c)
        for z, h, proj, m in [
            (0.213, 0.135, 0.077, SOOT),
            (2.116, 0.186, 0.089, ASHLAR),
            (2.314, 0.074, 0.163, CREAM),
            (crown - 0.245, 0.139, 0.099, ASHLAR),
            (crown - 0.096, 0.091, 0.186, CREAM),
        ]:
            g.b(w / 2, -proj * 0.48, z, w + proj * 0.79, proj + 0.017, h, m)
        heights = [(0.538, 1.327), (2.693, 2.088)]
        if crown > 6:
            heights.append((5.923, 1.896))
        for level, (z, h) in enumerate(heights):
            for u in (0.277, 0.723) if n == 1 else (0.5,):
                sash(
                    g,
                    u * w,
                    z,
                    w * (0.36 if n == 1 else 0.674),
                    h,
                    j + n + level + int(u * 7),
                    WHITE,
                    False,
                )
            if n == 1:
                g.b(w / 2, -0.069, z - 0.091, 0.119, 0.206, h + 0.231, CREAM)
            g.wall(w * 0.5, -0.042, z + h + 0.074, w, 0.104, CREAM)
        g.b(0.033, -0.062, 0.39, 0.132, 0.153, crown - 0.656, ASHLAR)
        if crown > 6:
            g.b(w / 2, -0.046, 5.361, w + 0.081, 0.162, 0.143, ASHLAR)
            g.wall(w / 2, -0.03, 5.558, w - 0.2, 0.127, CREAM)
    # Lead flashing dies back into the primary wall.
    b.b(0, -0.064, crown, 3.57, 0.143, 0.142, LEAD)


def rail(f, a, b, h, foot=0):
    # Pickets follow the sloping line to the landing.
    g, w = edge(f, a[:2], b[:2])
    for v in (0.154, h):
        g.bar((0, 0, a[2] + v), (w, 0, b[2] + v), 0.044 if v == h else 0.026, INK)
    n = max(2, round(w / 0.141))
    for j in range(n + 1):
        z = a[2] + (b[2] - a[2]) * j / n
        d = 0.046 if j in (0, n) else 0.02
        x = w * j / n
        g.wall(x, 0, z - foot, d, h + foot + 0.046, INK)
        g.plate(
            (x, -d / 2, z - foot),
            (x, d / 2, z - foot),
            (x, d / 2, z + h + 0.046),
            (x, -d / 2, z + h + 0.046),
            INK,
        )


def entrance(f, i):
    z = 2.177
    paint = (PINE, INK, OXBLOOD, STEEL, INK, BLUE, STEEL, OXBLOOD, PINE, INK)[i]
    f.wall(0, -0.043, 2.05, 1.63, 2.433, BLACK)
    f.wall(0, -0.078, z, 1.216, 2.109, paint)
    for s in (-1, 1):
        f.b(0.759 * s, -0.169, z, 0.24, 0.341, 2.235, ASHLAR)
        for u, w, h in ((0, 0.33, 0.29), (2.103, 0.364, 0.112)):
            f.b(0.761 * s, -0.208, z + u, w, 0.433, h, CREAM)
        for p, h in ((0.146, 0.432), (0.713, 0.503), (1.389, 0.628)):
            f.wall(0.294 * s, -0.091, z + p, 0.463, h, BLACK)
            f.wall(0.294 * s, -0.112, z + p + 0.038, 0.403, h - 0.076, paint)
    f.b(0, -0.151, z + 0.975, 0.371, 0.105, 0.06, 186)
    f.b(0.483, -0.147, z + 0.878, 0.088, 0.091, 0.135, 186)
    f.b(-0.796, -0.355, z + 1.169, 0.117, 0.06, 0.257, IRON)
    f.b(0, -0.118, z + 2.102, 1.442, 0.252, 0.113, WHITE)
    # Segmented round-headed surround with recessed fanlight and keystone.
    spring = z + 2.223

    def pt(u, r, y):
        return r * cos(u), y, spring + r * sin(u)

    for j in range(15):
        a, b = j * pi / 15, (j + 1) * pi / 15
        r = 0.998 if j == 7 else 0.928
        f.plate(
            pt(a, 0.624, -0.32),
            pt(b, 0.624, -0.32),
            pt(b, r, -0.32),
            pt(a, r, -0.32),
            CREAM if j == 7 else RUBY if i in (2, 3, 8, 9) else ASHLAR,
        )
        f.plate(
            pt(a, 0.624, -0.32),
            pt(b, 0.624, -0.32),
            pt(b, 0.624, -0.057),
            pt(a, 0.624, -0.057),
            SOOT,
        )
        f.plate(
            pt(a, r, -0.32),
            pt(b, r, -0.32),
            pt(b, r, 0),
            pt(a, r, 0),
            RED if i in (2, 3, 8, 9) else ASHLAR,
        )
        mesh.tri(
            f.p(0, -0.057, spring),
            f.p(*pt(a, 0.624, -0.057)),
            f.p(*pt(b, 0.624, -0.057)),
            ROOM,
            f.k,
        )
        if j in (3, 6, 9, 12):
            f.plate(
                (-0.016, -0.109, spring),
                (0.016, -0.109, spring),
                pt(a - 0.022, 0.624, -0.109),
                pt(a + 0.022, 0.624, -0.109),
                WHITE,
            )
    f.b(0, -0.601, 0.042, 1.896, 1.194, z - 0.042, SOOT)
    f.b(0, -0.613, z - 0.092, 1.942, 1.213, 0.092, GRANITE)
    for j in range(11):
        level = 0.131 + (j + 1) * 0.186
        y = -4.349 + j * 0.30
        f.b(0, y, 0.045, 1.713, 0.30, level - 0.045, ASHLAR)
        f.wall(0, y - 0.156, level - 0.039, 1.738, 0.035, CREAM)
    for s in (-1, 1):
        u = 0.79 * s
        rail(f, (u, -4.496, 0.31), (u, -1.2, z), 0.87, 0.189)
        rail(f, (u, -1.2, z), (u, -0.31, z), 0.87)
        f.b(u, -4.604, 0.103, 0.206, 0.207, 1.104, SOOT)
        f.b(u, -4.606, 1.199, 0.255, 0.253, 0.101, ASHLAR)


def roof(f, w, d, z, rise, j):
    a, b, c, h = [
        (-0.144, -0.163, z),
        (w + 0.144, -0.163, z),
        (w + 0.144, d + 0.167, z),
        (-0.144, d + 0.167, z),
    ]
    f.plate(a, b, c, h, SOOT)
    e = (d * 0.409, d / 2, z + rise)
    t = (w - e[0], d / 2, z + rise)
    m = LEAD if j != 2 else SLATE
    f.plate(a, b, t, e, m)
    f.plate(c, h, e, t, m)
    mesh.tri(f.p(*a), f.p(*e), f.p(*h), m, f.k)
    mesh.tri(f.p(*b), f.p(*c), f.p(*t), m, f.k)
    for u, v in ((a, e), (h, e), (b, t), (c, t), (e, t)):
        f.bar(u, v, 0.119, IRON)
    # Offset stacks on the party wall and outer hips. Pots in grouped flues.
    for x, y in [(w * 0.5, d * 0.383), (1.558, d * 0.549), (w - 1.555, d * 0.549)]:
        top = z + rise + (0.647 if x == w * 0.5 else 0.17)
        f.b(x, y, z, 0.673, 1.363, top - z, SOOT)
        f.b(x, y, top - 0.278, 0.812, 1.484, 0.125, RED)
        f.b(x, y, top - 0.08, 0.891, 1.547, 0.145, ASHLAR)
        for p in (-0.421, 0, 0.421):
            xx, yy, _ = f.p(x, y + p, 0)
            mesh.shaft(
                xx, yy, top + 0.065, 0.502, 0.134, RED if j % 2 else RUBY, f.k, 7
            )
            mesh.shaft(xx, yy, top + 0.563, 0.061, 0.154, SOOT, f.k, 7)
    for x in [4.35, 5.616, 10.77] if j in (0, 2) else [w - 4.61] if j != 4 else []:

        def p(u, y, dz, x=x):
            return x + u, y, z + dz + rise * (y + 0.163) / (d * 0.5 + 0.163)

        for dz, s, m in ((0.041, 0, IRON), (0.066, 0.068, GLASS)):
            f.plate(
                p(s - 0.45, 1.24 + s, dz),
                p(0.45 - s, 1.24 + s, dz),
                p(0.45 - s, 2.624 - s, dz),
                p(s - 0.45, 2.624 - s, dz),
                m,
            )


def bed(f, x, y, h, n):
    # Spread the leaf atlas around each basal stem rather than boxing in the hedge.
    rng = Random(n)
    for i in range(22):
        t = i * 2.4
        r = rng.uniform(0.06, 0.361)
        p = f.p(x + r * cos(t), y + r * sin(t), 0.052)
        for j in range(3):
            riverside.spray(
                p,
                t + j * 2.399,
                rng.uniform(0.624, 1.22) * h,
                rng.uniform(0.86, 1.55),
                rng.random() * pi,
                f.k,
            )


def garden(f, w, depth, entry, i):
    # The gate, checkerwork path and raised landing are on the same axis.
    x = entry
    g = f.at(x, 0)
    d = depth(x)
    g.flat(0, -(d + 4.41) / 2, 0.123, 1.563, d - 4.21, PAVE)
    for s in [-1, 1]:
        g.flat(
            0.693 * s,
            -(d + 4.51) / 2,
            0.129,
            0.08,
            d - 4.52,
            OXBLOOD if i % 3 else IRON,
        )
        g.b(
            0.968 * s,
            0.39 - d,
            0.039,
            0.406,
            0.38,
            1.08,
            SOOT if i in (4, 5) else STOCK,
        )
        g.b(0.968 * s, 0.39 - d, 1.1, 0.478, 0.459, 0.131, ASHLAR)
        g.b(0.968 * s, 0.39 - d, 1.23, 0.381, 0.363, 0.08, CREAM)
    if i in (0, 3, 4, 6, 9):
        for j in range(6):
            for u in (-1, 0, 1):
                m = OXBLOOD if (j + u) % 2 else IRON
                g.at(0.376 * u, -4.932 - j * 0.378, pi / 4).flat(
                    0, 0, 0.133, 0.147, 0.147, m
                )
    for a, b in ((0.028, x - 1.146), (x + 1.146, w - 0.028)):
        if b - a < 0.12:
            continue
        s, t = edge(f, (a, 0.42 - depth(a)), (b, 0.42 - depth(b)))
        z = 0.532 if i % 4 else 0.741
        s.b(t / 2, 0, 0.03, t, 0.238, z, STOCK if i % 3 else SOOT)
        s.b(t / 2, 0, z + 0.03, t + 0.019, 0.306, 0.091, ASHLAR)
        if i in (0, 1, 4, 7, 8):
            rail(s, (0, 0, z + 0.11), (t, 0, z + 0.11), 0.416)
    side = 1 if entry < w / 2 else -1
    for u in range(4):
        xx = entry + side * (1.907 + u * 1.03)
        bed(f, xx, 1.037 - depth(xx), 0.73 + (i + u) % 4 * 0.149, 7333 + i * 9 + u)
    if i in (1, 3, 6, 8, 9):
        riverside.crown(
            *g.p(side * 3.946, 2.892 - d, 0.027),
            [5.11, 3.8, 5.669, 4.82, 6.38][i // 2],
            1.531,
            f.k,
            True,
        )
    for j in range(2):
        bed(
            g,
            side * (1.28 + 0.43 * j),
            -3.57 + j * 0.86,
            0.851 + i % 3 * 0.184,
            i * 622 + j,
        )
    # Glazed basement lightwell in the shoulder next to each stair.
    if i in (0, 2, 5, 8):
        g.b(-side * 1.175, -1.042, 0.105, 0.465, 0.473, 0.474, SOOT)
        bed(g, -side * 1.175, -1.042, 1.108, 900 + i)


def pair(row, walk, j):
    a, b, c, d = row[1][0]
    z, _, _, survey, _, _ = district.envelope(row)
    f, w = elevation(c, d, BASE + j * 2)
    east, west = loop(f, [b, a])
    length = (west[1] + east[1]) * 0.5
    kerb = sorted(loop(f, walk))

    def depth(x):
        for (u, y), (v, t) in pairwise(kerb):
            if u <= x <= v:
                return -(y + (x - u) * (t - y) / (v - u)) - 1.29
        raise ValueError(x)

    h = w / 2
    for s in range(2):
        i = 2 * j + s
        g = f.at(s * h, 0, index=s)
        mat = (STOCK, STOCK, SOOT, STOCK, STOCK, SOOT, STOCK, STOCK, SOOT, SOOT)[i]
        # End rooms follow each actual trapezoid. A single roof spans both houses.
        axis = length
        p = [
            (0, 0),
            (h, 0),
            (h, axis) if not s else (west[0] - h, west[1]),
            (0, axis) if s else east,
        ]
        for n, (u, v) in enumerate(pairwise([*p, p[0]])):
            if (n == 1 and s == 0) or (n == 3 and s == 1):
                continue
            q, t = edge(g, u, v)
            q.wall(t / 2, 0, 0.001, t, z - 0.001, mat)
            q.wall(t / 2, -0.012, 0.022, t, 0.296, SOOT)
            q.b(t / 2, 0, z - 0.196, t, 0.246, 0.178, CREAM)
            q.b(t / 2, -0.136, z - 0.073, t + 0.131, 0.116, 0.131, IRON)
            if n == 2:
                for u in (1.517, 4.064, t - 1.19):
                    for v in range(4):
                        sash(
                            q,
                            u,
                            0.559 + v * (z - 0.435) / 4,
                            1.096,
                            1.64 if v else 1.46,
                            i + v + int(u),
                            CREAM,
                            False,
                        )
                q.b(t - 0.297, -0.09, 0.092, 0.134, 0.127, z - 0.136, IRON)
                q.flat(t / 2, -1.511, 0.114, t - 0.352, 3.071, PAVE)
                q.b(t / 2, -2.971, 0.026, t - 0.121, 0.108, 0.152, GRANITE)
                if i % 2:
                    rail(q, (0.206, -2.896, 0.118), (t - 1.406, -2.896, 0.118), 0.746)
                for r in range(4):
                    bed(q, 0.762 + 1.633 * r, -3.692, 0.938, i * 409 + r)
                if i in (1, 4, 7):
                    riverside.crown(*q.p(3.358, -8.2, 0.023), 5.469, 2.49, q.k, True)
                # Brick rear boundaries and timber panel dividers.
                q.b(0.21, -7, 0.039, 0.146, 13.95, 1.456, WOOD)
                q.b(t / 2, -13.98, 0.035, t, 0.207, 1.452, SOOT)
                q.b(t / 2, -13.98, 1.453, t + 0.02, 0.244, 0.116, ASHLAR)
            elif n in (1, 3):
                for v in range(3):
                    sash(
                        q, t * 0.54, 2.025 + 2.928 * v, 0.881, 1.43, i + v, CREAM, False
                    )
        door = 1.704 if s == 0 else h - 1.704
        centre = h - 2.736 if s == 0 else 2.736
        tall = i in (0, 1, 4, 5, 8)
        bay(g, centre, 8.429 if tall else 5.411, i, mat)
        entrance(g.at(door, 0), i)
        for x in (door, centre - 1.019, centre + 1.019):
            if x == door or not tall:
                sash(g, x, 5.969, 1.257, 1.864, i + int(x))
            sash(g, x, z - 2.625, 1.159, 1.712, i + int(x) + 1)
        g.b(h * 0.5, -0.063, z - 0.393, h, 0.149, 0.086, RUBY if j % 2 else ASHLAR)
        g.b(h * 0.5, -0.055, 2.335, h, 0.121, 0.102, ASHLAR)
        if i % 3 != 2:
            for n in range(14):
                g.b((n + 0.5) * h / 14, -0.116, z - 0.305, 0.121, 0.178, 0.116, ASHLAR)
        x = 0.247 if not s else h - 0.247
        g.b(x, -0.091, 0.13, 0.101, 0.115, z - 0.132, IRON)
        for zz in (1.74, 5.334, 8.916):
            g.b(x, -0.139, zz, 0.16, 0.091, 0.059, SLATE)
        garden(g, h, lambda x, off=s * h: depth(x + off), door, i)
    roof(f, w, length, z, survey[-1], j)


def courts(rows):
    # Surveyed flat two-storey return blocks. Retain original masses and
    # provide each with a stoop, paths and a different infill rhythm.
    for j, uid in enumerate(COURTS):
        points = rows[uid][1][0]
        f, w = elevation(points[-2], points[-1], BASE + 10 + j)
        z = district.envelope(rows[uid])[0]
        f = f.at(0, -0.071)
        f.wall(w / 2, 0, 0.012, w, z, SOOT if j else STOCK)
        f.b(w / 2, -0.062, z - 0.216, w, 0.156, 0.254, ASHLAR)
        f.b(w / 2, -0.021, z + 0.022, w, 0.189, 0.069, IRON)
        for n in range(4):
            g = f.at(w * (n + 0.5) / 4, 0)
            t = w / 4
            s = 1 if n % 2 else -1
            x = s * t * 0.291
            g.b(t * 0.5, -0.054, 0.051, 0.141, 0.141, z - 0.234, IRON)
            g.b(x, -0.119, 0.122, 1.328, 0.246, 2.178, IRON)
            g.wall(
                x, -0.254, 0.17, 1.011, 2.043, (PINE, OXBLOOD, IRON, CREAM)[(n + j) % 4]
            )
            g.wall(x, -0.293, 1.508, 0.739, 0.581, GLASS)
            g.b(x, -0.323, 1.192, 0.309, 0.083, 0.091, 186)
            g.b(x, -0.533, 2.265, 1.666, 1.296, 0.141, ASHLAR)
            g.b(x, -0.146, 2.084, 1.461, 0.187, 0.052, IRON)
            for k in (0, 1):
                sash(
                    g,
                    -s * 0.716,
                    0.73 + 2.546 * k,
                    2.458,
                    1.504,
                    n + k + j,
                    CREAM,
                    False,
                )
                g.b(-s * 0.716, -0.116, 0.644 + 2.546 * k, 2.687, 0.206, 0.096, CREAM)
                g.wall(-s * 0.716, -0.125, 0.73 + 2.546 * k, 0.059, 1.468, WHITE)
            sash(g, x, 3.54, 1.073, 1.306, n + j, CREAM, False)
            g.b(x, -0.482, 0.02, 1.436, 1.004, 0.162, GRANITE)
            g.flat(x, -2.331, 0.126, 1.14, 2.94, PAVE)
            g.flat(-s * 0.716, -1.987, 0.038, 3.251, 3.716, 2)
            for i in (-1, 0, 1):
                bed(g, -s * 0.716 + i, -2.549, 0.828, 1800 + 151 * j + 5 * n + i)
        # End return visible from the pub.
        e, t = elevation(points[-3], points[-2], BASE + 12 + j)
        e = e.at(0, -0.068)
        e.wall(t / 2, 0, 0.018, t, z - 0.015, STOCK if j else SOOT)
        for a in (0.244, 0.656):
            for level in range(2):
                sash(e, t * a, 1.068 + 2.43 * level, 1.175, 1.058, 3 + j + level)
        e.b(t / 2, -0.092, z - 0.204, t, 0.206, 0.184, ASHLAR)
        # North gallery paths lead east to the Regent Road pavement.
        f.flat(w / 2 - 0.473, -4.472, 0.118, w + 1.767, 1.416, PAVE)
        f.flat(w / 2, -7.588, 0.035, w, 4.717, 2)
        for r in (4.11, 13.464, 20.127):
            riverside.crown(*f.p(r, -7.315, 0.035), 4.156 + r * 0.091, 1.88, f.k, True)
        # South private gardens with staggered doors, individual gates and tiles.
        for k, (p, q) in enumerate(pairwise(points[:-2])):
            g, t = elevation(p, q, BASE + 14 + j)
            if t < 4:
                continue
            g = g.at(0, -0.068)
            g.wall(t / 2, 0, 0.02, t, z - 0.023, SOOT if j else STOCK)
            g.b(t / 2, -0.059, z - 0.22, t, 0.142, 0.206, ASHLAR)
            n = round(t / 5.37)
            for a in range(n):
                h = g.at(t * (a + 0.5) / n, 0)
                for u in (0.611, 3.17):
                    sash(h, 0.789, u, 2.16, 1.51, a + k, CREAM, False)
                h.b(-1.119, -0.086, 0.129, 1.218, 0.214, 2.084, IRON)
                h.wall(-1.119, -0.208, 0.817, 0.941, 1.29, GLASS)
                sash(h, -1.119, 3.41, 1.06, 1.166, a + k, WHITE, False)
                h.flat(0, -2.054, 0.035, t / n, 4.31, 2)
                h.flat(-1.119, -2.126, 0.104, 1.26, 4.357, PAVE)
                h.b(t / (2 * n) - 0.24, -2.141, 0.08, 0.13, 4.138, 1.305, WOOD)
                bed(h, 1.013, -3.508, 1.428, a * 15 + j)


def street():
    import dulwich

    f, w = edge(F, (-26.18, 86.04), (-19.78, 159.141))
    f = f.at(0, 0, index=BASE + 16 - f.k)
    for j in range(4):
        dulwich.drains(f, 7.3 + 16.74 * j, 2.99)
        dulwich.cover(f, 11.27 + 15.813 * j, -0.916)
    # The rear of the west terrace has private fenced plots. Keep the
    # pub's back yard and the side entrance on Regent Road unblocked.
    g, w = edge(F, (-84.082, 83.71), (-50.366, 81.228))
    g = g.at(0, 0, index=BASE + 17 - g.k)
    for j in range(6):
        d = 14.273 if j < 5 else 11.824
        t = w / 6
        h = g.at(t * (j + 0.5), 0.066)
        h.flat(0, d / 2, 0.036, t, d, 2)
        h.flat(0, 1.519, 0.093, t - 0.261, 3.124, PAVE)
        h.flat(1.638, d / 2, 0.105, 0.811, d, GRANITE)
        h.b(t / 2 - 0.092, d / 2, 0.038, 0.129, d, 1.661, WOOD)
        h.b(0.017, d, 0.038, t, 0.174, 1.534, SOOT)
        for i in range(4):
            bed(h, -1.596, 3.86 + i * 2.174, 1.256, (j + 1) * 457 + i)
        if j in (0, 3, 5):
            riverside.crown(*h.p(-0.576, d - 2.411, 0.035), 5.661, 1.954, g.k, True)
    q = F.at(0, 0, index=BASE + 18 - F.k)
    for a, b in [
        ((-50.21, 85.49), (-49.57, 99.46)),
        ((-49.57, 99.46), (-33.18, 98.08)),
    ]:
        f, w = edge(q, a, b)
        f.b(w / 2, 0, 0.021, w, 0.247, 1.587, SOOT)
        f.b(w / 2, 0, 1.602, w + 0.083, 0.312, 0.086, ASHLAR)
    for i in range(3):
        riverside.crown(
            *q.p(-48.1 + i * 6.11, 95.1, 0.032), 6.314 + i * 0.38, 2.295, q.k, True
        )
    q.flat(-41.7, 90.61, 0.042, 13.471, 12.281, 2)
    q.flat(-40.74, 85.561, 0.064, 13.219, 5.667, PAVE)


def run():
    db = district.data()
    rows = {r[0]: r for r in db["buildings"] if r[0] in EXCLUDE or r[0] in COURTS}
    walk = next(r[1] for r in db["roads"] if r[0] == 847308003)
    for j, uid in enumerate(PAIRS):
        pair(rows[uid], walk, j)
    courts(rows)
    street()
