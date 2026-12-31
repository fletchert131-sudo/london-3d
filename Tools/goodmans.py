"""Leman Street Junction, Mill Yard and the Cable Street arches.

East and west ends are section cuts. Coordinates in metres in the City grid.
Centre lines and crossing alignments © OpenStreetMap contributors, ODbL.
"""

from itertools import pairwise
from math import cos, pi, sin

import mesh
import rejoin
import shapely as sh
from fulham import Frame
from stockedge import elevation

KEY = 58200
BRICK, STOCK, STONE, SOOT = 196, 197, 198, 200
GLASS, DARK, IVORY, IRON, BLACK, ALLOY, GREEN = 201, 202, 203, 204, 205, 206, 210
BLUE, STEEL, SLATE = 215, 228, 227
CAMERAS = [
    ("Leman Street undercroft", (1110.4, 86.3, 2.25), (1106.4, 120, 4.2), 49),
    ("East from Ensign Street", (1161, 99.5, 2.15), (1182, 116.8, 3.3), 51),
    ("Mill Yard", (1153, 101.2, 1.92), (1150.2, 115, 2.96), 48),
    ("Back Church Lane", (1225, 108.6, 2.25), (1224.8, 128, 3.6), 48),
    ("Fletcher Street arches", (1279, 110.9, 2.1), (1300, 134, 3.6), 50),
    ("The junction", (1245, 60, 82), (1188, 132, 3), 48),
    ("Leman Street north", (1098, 159, 2.1), (1105.8, 131, 4.5), 52),
    ("Under Back Church Lane bridge", (1224.2, 142, 1.92), (1225.1, 113, 2.45), 50),
]

# Main-line pairs, then the stepped DLR junction, including its crossovers.
WAYS = {
    502417616: [
        (1085.0, 118.54),
        (1095.39, 119.65),
        (1119.97, 122.23),
        (1146.1, 125.16),
    ],
    140372167: [
        (1146.1, 125.16),
        (1173.42, 128.02),
        (1222.9, 133.77),
        (1272.57, 138.37),
        (1296.9, 141.93),
        (1359.25, 148.01),
        (1390.0, 150.51),
    ],
    140372163: [
        (1085.0, 122.23),
        (1095.14, 123.39),
        (1119.51, 125.59),
        (1146.1, 128.64),
    ],
    502417615: [
        (1146.1, 128.64),
        (1173.36, 131.06),
        (1222.14, 137.06),
        (1270.75, 141.86),
        (1296.59, 145.28),
        (1358.26, 151.52),
        (1390.0, 154.13),
    ],
    1472994761: [(1085.0, 130.05), (1118.85, 134.24), (1144.26, 137.82)],
    502417614: [
        (1144.26, 137.82),
        (1166.01, 140.25),
        (1192.69, 142.01),
        (1219.79, 143.17),
        (1239.88, 143.57),
        (1255.46, 144.4),
        (1270.55, 145.59),
        (1296.46, 148.39),
        (1358.35, 154.77),
        (1390.0, 157.51),
    ],
    502417613: [(1085.0, 133.67), (1117.95, 137.7), (1144.01, 141.42)],
    162274896: [
        (1144.01, 141.42),
        (1165.5, 143.6),
        (1193.0, 145.64),
        (1219.35, 147.06),
        (1240.56, 147.51),
        (1269.25, 149.11),
        (1296.79, 152.07),
        (1351.73, 157.63),
        (1357.69, 158.23),
        (1390.0, 161.02),
    ],
    10331564: [
        (1085.0, 103.86),
        (1093.89, 104.75),
        (1138.14, 112.05),
        (1152.45, 115.15),
        (1170.56, 119.4),
        (1194.78, 123.74),
    ],
    3636480: [(1194.78, 123.74), (1224.17, 127.37), (1260.6, 131.09)],
    3663203: [(1260.6, 131.09), (1293.84, 135.35)],
    4420430: [(1293.84, 135.35), (1322.42, 139.02), (1369.8, 143.76), (1390.0, 145.26)],
    173441894: [(1085.0, 111.95), (1148.13, 118.45)],
    655761451: [(1148.13, 118.45), (1165.28, 120.69), (1194.78, 123.74)],
    1017394205: [(1085.0, 108.31), (1109.35, 111.03)],
    173441893: [
        (1109.35, 111.03),
        (1125.55, 111.47),
        (1138.14, 112.05),
        (1149.73, 112.25),
        (1160.38, 112.94),
    ],
    655780511: [(1109.35, 111.03), (1148.13, 118.45)],
    655780512: [
        (1085.0, 100.62),
        (1094.0, 101.5),
        (1119.83, 105.07),
        (1138.25, 108.2),
        (1160.38, 112.94),
    ],
    1300119374: [
        (1160.38, 112.94),
        (1175.84, 116.59),
        (1189.74, 119.01),
        (1204.42, 121.6),
        (1230.46, 124.36),
        (1274.98, 129.48),
        (1321.28, 135.19),
        (1346.79, 138.13),
    ],
    1300119382: [(1346.79, 138.13), (1371.32, 140.2), (1390.0, 141.8)],
    163579114: [(1293.84, 135.35), (1321.28, 135.19)],
    163579116: [(1230.46, 124.36), (1260.6, 131.09)],
}

SOUTH = [
    (1085, 114),
    (1092, 114.83),
    (1128.5, 117.65),
    (1148.2, 118.3),
    (1152.1, 118.75),
    (1197, 123.82),
    (1219.38, 126.26),
    (1230.34, 127.4),
    (1304, 134.55),
    (1390, 142.55),
]
NORTH = [
    (1085, 135.64),
    (1092.69, 136.71),
    (1113, 140.35),
    (1144.42, 144.78),
    (1148.39, 145.24),
    (1189, 149.65),
    (1218.17, 150.17),
    (1228.91, 150.43),
    (1261, 151.42),
    (1318.33, 156.72),
    (1342.62, 158.96),
    (1390, 162.96),
]
LOW = [
    (1085, 98.56),
    (1094, 99.44),
    (1119.83, 103.01),
    (1138.25, 106.14),
    (1160.38, 110.88),
    (1175.84, 114.53),
    (1189.74, 116.95),
    (1204.42, 119.54),
    (1230.46, 122.3),
    (1274.98, 127.42),
    (1321.28, 133.13),
    (1346.79, 136.07),
    (1371.32, 138.14),
    (1390, 139.74),
]
MID = WAYS[502417616] + WAYS[140372167][1:]
GATES = [
    (SOUTH[1], SOUTH[2], NORTH[1], NORTH[2]),
    (SOUTH[3], SOUTH[4], NORTH[3], NORTH[4]),
    (SOUTH[6], SOUTH[7], NORTH[6], NORTH[7]),
]
LEM = [(1107.31, 102.11), (1106.09, 108.79), (1101.63, 140.54), (1099.47, 150.51)]
SPUR = [(1121.11, 114.33), (1110.19, 132.22), (1101.63, 140.54)]
BACK = [
    (1225.02, 113.93),
    (1225.13, 121.41),
    (1224.29, 136.1),
    (1223.42, 151.45),
    (1222.74, 160.27),
]
MILL = [(1151.35, 107.18), (1151.2, 108.09), (1146.37, 145.8), (1144.28, 162.19)]


def ypos(profile, x):
    for (a, u), (b, v) in pairwise(profile):
        if a - 1e-5 <= x <= b + 1e-5:
            return u + (v - u) * (x - a) / (b - a)
    raise ValueError(x)


def dlr(x):
    return 7.71 - max(0, x - 1215) * 0.008


def deck():
    # Model both deck profiles, including the deep DLR overhang to the south.
    cuts = sorted({x for x, y in SOUTH + NORTH + LOW + MID} | {1215})
    for a, b in pairwise(cuts):

        def p(x, j, z):
            y = (ypos(LOW, x), ypos(MID, x) - 2.35, ypos(NORTH, x))[j]
            return x, y, z

        for j in [0, 1]:
            z, t = (dlr(a), dlr(b)) if j == 0 else (6.035, 6.035)
            base = 5.49
            k = KEY + j
            mesh.quad(p(a, j, z), p(b, j, t), p(b, j + 1, t), p(a, j + 1, z), 19, k)
            mesh.quad(
                p(a, j, base),
                p(a, j + 1, base),
                p(b, j + 1, base),
                p(b, j, base),
                STEEL,
                k,
            )
            for line in (j, j + 1):
                if j == 1 and line == 1:
                    continue
                h = 6.035 if line == 1 else base
                mesh.quad(
                    p(a, line, h),
                    p(b, line, h),
                    p(b, line, t),
                    p(a, line, z),
                    SLATE if line == 0 else SOOT,
                    k,
                )
            for x, h in ((a, z), (b, t)):
                if x in (1085, 1390):
                    mesh.quad(
                        p(x, j, base),
                        p(x, j + 1, base),
                        p(x, j + 1, h),
                        p(x, j, h),
                        SOOT,
                        k,
                    )
    for profile in (LOW, NORTH):
        south = profile is LOW
        for a, b in pairwise(profile):
            f, w = elevation(a, b, KEY + 2)
            h = dlr if south else lambda x: 6.035
            z, t = h(a[0]), h(b[0])
            # Containment, cap and two thin tubes of fall protection.
            for v, u, th, m in [
                (-0.06, 0.11, 0.19, STEEL),
                (-0.13, 0.37, 0.069, SLATE),
                (-0.13, 1.03, 0.066, IRON),
                (-0.13, 0.69, 0.049, IRON),
            ]:
                f.bar((0, v, z + u), (w, v, t + u), th, m)
            n = max(1, round(w / 2.59))
            for i in range(n):
                x = i * w / n
                f.b(x, -0.13, z + (t - z) * i / n, 0.073, 0.091, 1.075, IRON)
            if south:
                f.wall(w / 2, -0.018, 5.5, w, 0.136, IRON)
                for i in range(n):
                    x = (i + 0.5) * w / n
                    f.b(x, -0.04, 5.62, 0.083, 0.095, z + (t - z) * x / w - 5.57, IRON)
    # DLR trusses over the broad Leman forecourt. Paired round painted shafts.
    for x, y in (
        (1090, 104.8),
        (1114, 109.65),
        (1129, 111.11),
        (1143.4, 111.84),
        (1161.18, 115.38),
    ):
        for i, (z, h, m) in enumerate(
            (
                (0.08, 1.4, BLUE),
                (1.48, 0.48, 223),
                (1.96, 0.53, IVORY),
                (2.49, 2.79, IRON),
                (5.28, 0.21, SLATE),
            )
        ):
            mesh.shaft(x, y, z, h, 0.39 if i == 4 else 0.316, m, KEY + 3, 10)
    for a, b in [((1085, 104.08), (1144, 112.7)), ((1092, 111.04), (1129, 115.33))]:
        f, w = elevation(a, b, KEY + 3)
        f.b(w / 2, 0, 5.335, w, 0.38, 0.16, IRON)
        f.b(w / 2, 0, 5.325, w, 0.53, 0.035, SLATE)
        for q in range(1, int(w / 7)):
            f.b(q * 7, -0.57, 5.376, 1.23, 0.28, 0.121, IRON)
            f.flat(q * 7, -0.57, 5.374, 1.11, 0.146, 214)


def railway():
    # Coherent sleepers along the approaches. Thin rail head and darker web,
    # with real 1,435mm inner gauge. Do not double every turnout's sleepers.
    for j, (uid, points) in enumerate(WAYS.items()):
        main = j < 8
        k = KEY + 4 + j
        level = (lambda x: 6.035) if main else dlr
        if not main and points[0][0] < 1215 < points[-1][0]:
            points = sorted([*points, (1215, ypos(points, 1215))])
        for a, b in pairwise(points):
            f, w = elevation(a, b, k)
            z, t = level(a[0]), level(b[0])

            def p(x, y, h, z=z, t=t, w=w):
                return x, y, z + (t - z) * x / w + h

            for side in (-1, 1):
                y = side * 0.754
                f.plate(
                    p(0, y, 0.04), p(w, y, 0.04), p(w, y, 0.185), p(0, y, 0.185), IRON
                )
                f.plate(
                    p(0, y - 0.0365, 0.19),
                    p(w, y - 0.0365, 0.19),
                    p(w, y + 0.0365, 0.19),
                    p(0, y + 0.0365, 0.19),
                    ALLOY,
                )
            if main:
                f.bar(p(0, 0, 5.03), p(w, 0, 5.03), 0.031, IRON)
            elif uid not in (163579116, 163579114, 655780511, 173441893):
                y = -1.23 if uid in (655780512, 1300119374, 1300119382) else 1.23
                f.bar(p(0, y, 0.22), p(w, y, 0.22), 0.094, SLATE)
            if uid not in (163579116, 163579114, 655780511, 173441893):
                n = max(1, round(w / 0.76))
                for l in range(n):
                    x = w * (l + 0.5) / n
                    h = 0.057 + 0.0017 * (j % 5)
                    f.plate(
                        p(x - 0.113, -1.243, h),
                        p(x + 0.113, -1.243, h),
                        p(x + 0.113, 1.243, h),
                        p(x - 0.113, 1.243, h),
                        SOOT if main else IRON,
                    )
    # Cross-track portals for the four FSS1 lines, never over the DLR.
    for x in (1091, 1138, 1183, 1238, 1283, 1334, 1385):
        y0, y1 = ypos(MID, x) - 1.88, ypos(NORTH, x) - 0.53
        f = Frame(x, y0, 0, KEY + 26)
        w = y1 - y0
        for y in (0, w):
            f.b(0, y, 6.035, 0.234, 0.25, 6.46, IRON)
            f.b(0, y, 6.035, 0.53, 0.51, 0.42, SLATE)
        for z in [11.845, 12.415]:
            f.b(0, w / 2, z, 0.168, w, 0.1, IRON)
        n = round(w / 1.1)
        for i in range(n):
            f.bar(
                (0, i * w / n, 11.88 + 0.58 * (i % 2)),
                (0, (i + 1) * w / n, 12.46 - 0.58 * (i % 2)),
                0.064,
                IRON,
            )
        for p, q in [
            (502417616, 140372167),
            (140372163, 502417615),
            (1472994761, 502417614),
            (502417613, 162274896),
        ]:
            y = ypos(WAYS[p] + WAYS[q][1:], x) - y0
            f.b(0, y, 11.065, 0.044, 0.044, 0.79, STEEL)
            f.b(0, y, 11.49, 0.094, 0.094, 0.36, IVORY)


def bay(f, w, i, rear=False):
    # Raised concentric brick rings, deep reveal, recessed masonry and springers.
    r = w * 0.394
    d = 0.31 if rear else 0.43
    shell = SOOT if i % 4 else BRICK
    jamb = STOCK if i % 3 else SOOT
    starts = 2.54
    rise = 2.14 if not rear else 1.98
    n = 9 if rear else 15
    for s in [-1, 1]:
        x = s * r
        f.wall(s * (r + w * 0.5) / 2, 0, 0.045, w * 0.5 - r, 5.52, shell)
        f.plate((x, 0, 0.045), (x, d, 0.045), (x, d, starts), (x, 0, starts), SOOT)
        f.b(s * (r + 0.15), -0.048, 0.09, 0.315, 0.124, starts - 0.09, jamb)
        f.b(s * (r + 0.16), -0.073, starts - 0.16, 0.447, 0.155, 0.158, STONE)
        f.wall(
            s * (r + 0.31 + w * 0.5) / 2, -0.012, 0.08, w * 0.5 - r - 0.31, 0.56, STEEL
        )
    f.wall(0, d, 0.045, r * 2, starts - 0.045, STOCK)

    def ring(j, b, v):
        t = j * pi / n
        return (r + b) * cos(t), v, starts + (rise + b) * sin(t)

    for j in range(n):
        a, b = ring(j, 0, 0), ring(j + 1, 0, 0)
        c, e = ring(j, 0, d), ring(j + 1, 0, d)
        f.plate(a, b, (b[0], 0, 5.56), (a[0], 0, 5.56), shell)
        f.plate(a, b, e, c, SOOT)
        mesh.tri(f.p(*c), f.p(*e), f.p(0, d, starts), STOCK, f.k)
        f.plate(
            ring(j, 0, -0.072),
            ring(j + 1, 0, -0.072),
            ring(j + 1, 0.322, -0.072),
            ring(j, 0.322, -0.072),
            jamb if j % 3 else BRICK,
        )
        if not rear:
            f.plate(
                ring(j, 0.337, -0.039),
                ring(j + 1, 0.337, -0.039),
                ring(j + 1, 0.41, -0.039),
                ring(j, 0.41, -0.039),
                SOOT,
            )
            f.plate(
                ring(j + 0.03, 0, -0.085),
                ring(j + 0.073, 0, -0.085),
                ring(j + 0.073, 0.32, -0.085),
                ring(j + 0.03, 0.32, -0.085),
                DARK,
            )
    if not rear:
        f.b(-w * 0.47, -0.09, 0.14, 0.1, 0.11, 5.33, IRON)
        for z in (0.68, 2.37, 4.47):
            f.b(-w * 0.47, -0.1, z, 0.16, 0.126, 0.071, SLATE)
    if (rear and i % 4 != 2) or (i > 8 and i % 5 in [0, 3, 4]):
        # Blind arches with differently aged patching and vents.
        if i % 3:
            f.wall(0.42, d - 0.026, 1.19, 1.29, 0.51, STEEL)
            for z in range(4):
                f.wall(0.42, d - 0.04, 1.25 + z * 0.115, 1.21, 0.031, IRON)
        return
    shops = {
        2: "SILK MOTORS",
        3: "69",
        6: "E1 AUTO GARAGE",
        7: "DIRECT HOMES",
        8: "DIRECT AUTO",
    }
    width = min(4.61, r * 1.39)
    x = -0.57 if i % 2 else 0.57
    h = 3.16
    paint = (GREEN, 215, BLUE, 223, IRON)[i % 5]
    f.wall(x, d - 0.03, 0.19, width + 0.23, h + 0.1, STEEL)
    f.wall(x, d - 0.05, 0.27, width, h - 0.06, SLATE if i % 3 else IRON)
    if not rear and i in [3, 7, 8]:
        f.wall(x, d - 0.062, 0.73, width - 0.14, 2.34, GLASS)
        for j in range(1, 5):
            f.b(
                x - width * 0.5 + j * width * 0.2,
                d - 0.086,
                0.7,
                0.083,
                0.088,
                2.49,
                paint,
            )
        f.b(x, d - 0.09, 2.6, width, 0.078, 0.067, paint)
        f.b(x, d - 0.2, 0.69, width, 0.44, 0.092, IVORY)
    elif not rear:
        for j in range(17):
            f.wall(
                x, d - 0.068, 0.37 + j * 0.171, width, 0.028, IRON if i % 3 else STEEL
            )
    for s in (-1, 1):
        f.b(x + s * (width + 0.12) * 0.5, d - 0.108, 0.234, 0.117, 0.197, h, paint)
    side = (-1 if x > 0 else 1) * (r - 0.71)
    f.wall(side, d - 0.048, 0.2, 1.137, 2.44, STEEL)
    f.wall(side, d - 0.061, 0.3, 0.952, 2.238, paint)
    f.wall(side, d - 0.085, 1.67, 0.678, 0.61, BLACK)
    f.b(side + 0.31, d - 0.124, 1.18, 0.057, 0.09, 0.235, ALLOY)
    f.b(x, d - 0.15, 3.32, width + 0.35, 0.328, 0.49, paint)
    if i in shops and not rear:
        f.b(x, d - 0.223, 3.814, width + 0.39, 0.491, 0.082, STEEL)
        f.b(x, d - 0.278, 3.781, 1.117, 0.093, 0.035, 214)
        f.sign(
            shops[i],
            x,
            d - 0.333,
            3.415,
            min(len(shops[i]) * 0.28, width - 0.05),
            0.294,
            IVORY,
        )
        f.wall(-0.08, d - 0.026, 3.985, 1.123, 0.439, STEEL)
        f.sign(str(i + 66), -0.08, d - 0.055, 4.074, 0.465, 0.261, IVORY)


def masonry():
    for side, profile in enumerate((SOUTH, NORTH)):
        ix = -1
        for j, (a, b) in enumerate(pairwise(profile)):
            if j in (1, 3, 6):
                continue
            if side and 1318 <= a[0] < 1342.5:
                # In situ backs of arches sharing a party wall with the existing row.
                continue
            f, w = elevation(a, b, KEY + 30 + 35 * side + ix)
            count = round(w / 9.23)
            for i in range(count):
                bay(
                    f.at(w * (i + 0.5) / count, 0, pi * side, i),
                    w / count,
                    ix + i,
                    bool(side),
                )
            f.b(w / 2, 0, 5.272, w, 0.32, 0.138, STONE)
            f.wall(
                w / 2, 0.14 if side else -0.038, 5.45, w, 0.59 if side else 0.04, SOOT
            )
            ix += count
    for a, b in ((SOUTH[0], NORTH[0]), (SOUTH[-1], NORTH[-1])):
        f, w = elevation(a, b, KEY + 99)
        f.wall(w / 2, 0, 0.04, w, 5.46, SOOT)


def girder(a, b, height):
    f, w = elevation(a, b, KEY + 100)
    f.wall(w / 2, -0.17, 5.379, w, 1.403, IRON)
    for z in (5.365, 5.69, 6.75):
        f.b(w / 2, -0.19, z, w, 0.33, 0.088, STEEL)
    n = round(w / 1.39)
    for j in range(n):
        x = (j + 0.5) * w / n
        f.b(x, -0.221, 5.76, 0.096, 0.17, 0.99, SLATE)
        for z in [5.907, 6.592]:
            f.wall(x, -0.324, z, 0.058, 0.06, STEEL)
    for x in (w * 0.24, w * 0.76):
        f.b(x, -0.36, 5.812, 1.157, 0.087, 0.725, 223)
        f.wall(x, -0.411, 5.864, 1.053, 0.618, IVORY)
        f.sign(height, x, -0.426, 6.018, 0.69, 0.303, BLACK)
    for j in range(int((w - 0.35) / 0.68)):
        x = j * 0.68
        f.plate(
            (x, -0.376, 5.456),
            (x + 0.34, -0.376, 5.456),
            (x + 0.56, -0.376, 5.671),
            (x + 0.22, -0.376, 5.671),
            217,
        )


def passages():
    for i, (a, b, c, d) in enumerate(GATES):
        for start, end in [(a, c), (b, d)]:
            f, w = elevation(start, end, KEY + 101 + i)
            f.wall(w / 2, 0, 0.04, w, 5.45, SOOT)
            for z, h, m in (
                (0.13, 0.66, IRON),
                (0.79, 0.06, STEEL),
                (3.02, 0.17, BRICK),
                (4.79, 0.43, IRON),
            ):
                f.b(w / 2, 0, z, w, 0.109, h, m)
            if i == 1:
                for j in range(5):
                    f.b(w * (j + 0.5) / 5, 0, 2.8, 0.692, 0.163, 0.123, 214)
        if i != 1:
            girder(a, b, "4.8" if i == 0 else "5.0")
            girder(d, c, "4.8" if i == 0 else "5.0")
            for j in range(1, 9):
                pts = [
                    (x + (u - x) * j / 9, y + (v - y) * j / 9)
                    for ((x, y), (u, v)) in [(a, c), (b, d)]
                ]
                f, w = elevation(*pts, KEY + 104)
                f.b(w / 2, 0, 5.387, w, 0.263, 0.112, IRON)
                if j % 2:
                    for s in (0.13, 0.87):
                        f.b(w * s, 0, 5.35, 1.067, 0.143, 0.056, 214)
    # Paved refuge between the two diverging Leman bores.
    splitter = sh.Polygon(
        [(1108.91, 116.16), (1115.15, 116.89), (1107.71, 128.71), (1107.22, 128.63)]
    )
    mesh.prism(splitter, 0.15, 5.49, SOOT, KEY + 105)
    # Mill Yard has a gate marked locked at its north end.
    f, w = elevation(*GATES[1][2:], KEY + 106)
    for j in range(27):
        f.b((j + 0.5) * w / 27, 0, 0.236, 0.033, 0.041, 2.192, STEEL)
    for z in (0.37, 1.23, 2.354):
        f.b(w / 2, 0, z, w, 0.082, 0.064, STEEL)
    # Shallow barrel above the foot passage.
    a, b, c, d = GATES[1]

    def pt(a, b, t):
        u = (1 + cos(t)) * 0.5
        return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, 2.99 + 1.58 * sin(t)

    for j in range(13):
        u, v = j * pi / 13, (j + 1) * pi / 13
        mesh.quad(pt(a, b, u), pt(c, d, u), pt(c, d, v), pt(a, b, v), SOOT, KEY + 107)
        for m, n in [(a, b), (d, c)]:
            A, B = pt(m, n, u), pt(m, n, v)
            mesh.quad(A, B, (*B[:2], 5.51), (*A[:2], 5.51), BRICK, KEY + 107)
            mesh.beam(A, B, 0.126, STONE, KEY + 107)


def roadbed(path, r):
    return sh.LineString(path).buffer(r, cap_style="flat", join_style="mitre")


def approaches():
    # The legacy district mask excludes covered streets. Restore the three
    # carriageways and the forecourt, preserving the separate blue cycleway.
    db = rejoin.register()
    cycle = next(row[1] for row in db["tracks"] if row[0] == rejoin.CYCLE)
    cable = next(row[1] for row in db["roads"] if row[0] == rejoin.CABLE)
    track = roadbed(cycle, 1.3)
    # Match the extra 0.72 half-width at the restored Cable Street end cap.
    f, w = elevation(*cable[-2:], KEY)
    old = roadbed([*cable[:-1], f.p(w + 0.72 * 1.884, 0, 0)[:2]], 1.884)
    leman = roadbed([(1108.41, 96.5), *LEM], 3.33)
    back = roadbed([(1225.02, 110.23), *BACK], 3.08)
    spur = roadbed(SPUR, 2.93)
    area = sh.union_all([leman, back, spur], grid_size=0.001)
    for route, code in [(leman, 61196), (back, 61186), (spur.difference(leman), 61243)]:
        rejoin.fill(
            route.difference(track.union(old).buffer(0.001)),
            rejoin.ASPHALT + 0.002,
            104,
            code,
        )
    # Mitred double lines stop short of the crossings. No centre stripe in
    # Back Church Lane or the narrower east passage.
    axes = [(LEM, 3.33), (BACK, 3.08), (SPUR, 2.93)]
    inks = []
    for path, width in axes:
        g = sh.LineString(path)
        usable = area.difference(track.buffer(2.1)).difference(old)
        if path is SPUR:
            usable = usable.difference(leman.buffer(0.27))
        if path is LEM:
            usable = usable.difference(spur.buffer(0.27))
        for sign in [-1, 1]:
            for gap in [0.178, 0.356]:
                kerb = g.offset_curve(sign * (width - gap), join_style="mitre")
                inks.append(
                    kerb.buffer(
                        0.042, cap_style="flat", join_style="mitre"
                    ).intersection(usable)
                )
    rejoin.fill(sh.union_all(inks), rejoin.ASPHALT + 0.014, 108, KEY + 109)
    centre = sh.LineString(LEM)
    for i in range(8):
        a, b = [centre.interpolate(5.63 + 5.14 * i + j).coords[0] for j in (0, 2.84)]
        rejoin.fill(roadbed([a, b], 0.059), rejoin.ASPHALT + 0.014, 107, KEY + 109)
    # Existing crossing studs belong to the cycle layer. Set the give-way
    # blocks into the lane above, outside the track and its edge strips.
    f = Frame(1225.07, 116.96, 0.133, KEY + 109)
    for j in range(5):
        for y in (0, 0.303):
            f.flat(1.65 + (j - 2) * 0.585, y, rejoin.ASPHALT + 0.015, 0.387, 0.148, 107)
    # The apron extends beneath the southern overhang to each recessed arch.
    apron = sh.Polygon(
        [
            *cycle[::-1],
            (1390, 143.2),
            *[(x, y + 0.58) for x, y in SOUTH[1:-1][::-1]],
            (1092, 105.15),
        ]
    )
    walk = sh.union_all(
        [
            apron,
            leman.buffer(2.32),
            back.buffer(1.92),
            spur.buffer(1.52),
            roadbed(MILL, 1.385),
            roadbed([(1094.68, 145.73), (1096.2, 139.56), (1103.22, 104.46)], 1.19),
        ]
    )
    walk = walk.difference(area.union(old).union(track.buffer(0.196)))
    walk = walk.intersection(
        sh.union_all(
            [sh.box(1088, 104.55, 1110, 150.51), sh.box(1110, 103.78, 1390, 162.19)]
        )
    )
    exclusions = sh.union_all(
        [
            sh.Point(*pt).buffer(1.32)
            for pt in (BACK[1], (1225.05, 116.52), SPUR[0], LEM[1])
        ]
    )
    edge = (
        area.buffer(0.188, join_style="mitre").difference(area).difference(exclusions)
    )
    # South of the crossing rejoin already owns the short flags and kerbs.
    walk = walk.difference(old.buffer(0.002)).difference(sh.box(1218, 109, 1231, 114))
    for zone, code in [(walk.intersection(edge), 106), (walk.difference(edge), 105)]:
        h = rejoin.EDGE + 0.001 if code == 106 else rejoin.WALK + 0.002
        for extent, key in [
            (sh.box(1085, 107, 1125, 151), 61196),
            (sh.box(1217, 118, 1233, 163), 61186),
        ]:
            rejoin.fill(zone.intersection(extent), h, code, key)
            zone = zone.difference(extent)
        rejoin.fill(zone, h, code, 61013)
    # Recessed channel gullies alongside the yellow restrictions.
    for axis, width, stations in [
        (LEM, 3.33, (9, 23, 38)),
        (BACK, 3.08, (10, 25, 37)),
        (SPUR, 2.93, (6, 15)),
    ]:
        line = sh.LineString(axis)
        for j, s in enumerate(stations):
            f = rejoin.axis(line, s, KEY + 110)
            v = (width - 0.269) * (1 if j % 2 else -1)
            f.flat(0, v, rejoin.ASPHALT + 0.017, 0.563, 0.41, STEEL)
            for n in range(7):
                f.flat((n - 3) * 0.07, v, rejoin.ASPHALT + 0.022, 0.026, 0.334, IRON)


def run():
    deck()
    railway()
    masonry()
    passages()
    approaches()
