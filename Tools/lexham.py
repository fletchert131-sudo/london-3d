"""Lexham Gardens. Wyand's north side, Mineard's south side and Ashfold's return.

Council appraisal photographs and the survey basis are listed in Tests/Elevations.md.
All frontage axes start at the left corner seen from the pavement.
"""

import gzip
import json
from itertools import pairwise
from math import cos, pi, sin

import shapely as sh
from shapely.geometry.polygon import orient
from mesh import poly, prism, root, shaft, tri
from stockedge import casting, elevation

ROYAL = {821726344, 821726345, 821719583, 821523171, 821726339}
HOUSE = 33267604
EXCLUDE = ROYAL | {HOUSE}
GAULT, CREAM, CHALK, IRON, RECESS, BRICK, STOCK, LEAD = (
    182,
    203,
    222,
    204,
    205,
    196,
    197,
    175,
)
GLASS, LIT, OAK, DARK, STONE = 191, 207, 208, 173, 114

# Ordered by the numbers on the street. No 46 is at the Lexham Walk break.
WYAND = [
    ((-7418.57, -1522.27), (-7384.09, -1519.67), [80, 78, 76, 74, 72]),
    ((-7384.09, -1519.67), (-7291.74, -1512.38), list(range(70, 47, -2))),
    ((-7282.62, -1515.21), (-7269.89, -1534.79), [44, 42, 40]),
]
MINEARD = ((-7318.75, -1563.81), (-7383.9, -1570.01))
CORNER = ((-7305.16, -1561.02), (-7318.75, -1561.75))
LEXHAM = ((-7386.38, -1572.05), (-7423.15, -1575.05))
ASHFOLD = [
    (-7304.37, -1599.65),
    (-7297.53, -1586.90),
    (-7292.26, -1574.03),
    (-7289.10, -1563.39),
]
CAMERAS = [
    ("Lexham Gardens", (-7300.815, -1522.268, 2.05), (-7329.676, -1517.597, 6.558), 52),
    (
        "Lexham Gardens south",
        (-7366.349, -1558.331, 2.157),
        (-7343.518, -1565.473, 6.621),
        52,
    ),
    (
        "Lexham Gardens porticos",
        (-7394.974, -1528.091, 2.091),
        (-7386.583, -1520.34, 4.017),
        57,
    ),
]
STUDY = [
    ("Lexham House", (-7383.815, -1554.054, 2.146), (-7402.958, -1574.144, 7.026), 51),
    ("Lexham Walk", (-7294.614, -1537.554, 2.242), (-7276.548, -1524.038, 8.44), 49),
    (
        "Lexham Gardens 29",
        (-7311.91, -1549.682, 2.121),
        (-7312.811, -1561.287, 6.45),
        62,
    ),
    (
        "Lexham Gardens 66",
        (-7373.117, -1528.227, 2.044),
        (-7365.092, -1518.28, 6.149),
        57,
    ),
    (
        "Lexham Gardens east",
        (-7275.618, -1570.257, 2.116),
        (-7294.911, -1577.384, 8.347),
        54,
    ),
    (
        "Lexham Gardens roofs",
        (-7442.723, -1571.107, 59.399),
        (-7356.327, -1513.321, 15.511),
        51,
    ),
    (
        "Lexham Gardens approach",
        (-7296.614, -1541.216, 2.217),
        (-7304.14, -1560.708, 7.413),
        54,
    ),
    ("Lexham steps", (-7331.912, -1558.744, 1.977), (-7339.497, -1565.119, 2.941), 56),
    (
        "Lexham Gardens parapets",
        (-7324.288, -1529.014, 27.163),
        (-7352.072, -1517.586, 15.073),
        48,
    ),
]


def outlines():
    tiles = json.loads((root / "Model/royal.json").read_bytes())
    infill = json.loads(gzip.decompress((root / "Model/infill.json.gz").read_bytes()))
    blocks = {i: poly(p) for i, p, _ in tiles["plots"] if i in ROYAL}
    blocks[HOUSE] = next(poly(r[1]) for _, r in infill["plots"] if r[0] == HOUSE)
    for uid, p, _ in tiles["plots"]:
        if uid in (821523172, 821166864):
            key = 821523171 if uid == 821523172 else 821726339
            blocks[key] = blocks[key].difference(poly(p).buffer(0.032))
    return blocks


def rod(f, x, y, z, w, h, m=IRON):
    f.wall(x, y, z, w, h, m)
    f.plate(
        (x, y - w * 0.5, z),
        (x, y + w * 0.5, z),
        (x, y + w * 0.5, z + h),
        (x, y - w * 0.5, z + h),
        m,
    )


def arch(f, x, y, z, w, h, m, n=8):
    for j in range(n):
        a, b = pi * j / n, pi * (j + 1) / n
        p = (x + w * cos(a), y, z + h * sin(a))
        q = (x + w * cos(b), y, z + h * sin(b))
        f.plate(p, q, (q[0], y, q[2] + 0.103), (p[0], y, p[2] + 0.103), m)


def sash(f, x, z, w, h, style="", index=0):
    # Each reveal has a dark return and offset meeting rails. The light
    # behind the glass varies independently of the colour of the joinery.
    f.wall(x, -0.021, z - 0.084, w + 0.209, h + 0.204, CREAM)
    f.wall(x, -0.034, z - 0.016, w + 0.059, h + 0.077, RECESS)
    f.wall(
        x,
        -0.049,
        z + 0.063,
        w - 0.061,
        h - 0.064,
        [GLASS, 188, 201, GLASS, 228, LIT, 201][index % 7],
    )
    if index % 5 in (1, 2):
        f.wall(x, -0.057, z + h * 0.72, w - 0.07, h * 0.247, 171 if index % 2 else 114)
    f.wall(x, -0.078, z + h * 0.49, w + 0.033, 0.055, CHALK)
    f.b(x, -0.073, z - 0.121, w + 0.302, 0.239, 0.119, CREAM)
    if style == "plain":
        return
    for side in (-1, 1):
        rod(f, x + side * (w * 0.5 + 0.072), -0.095, z - 0.012, 0.066, h + 0.123, CHALK)
    if style in ("camber", "arch"):
        height = 0.18 if style == "camber" else w * 0.453
        for j in range(8):
            a, b = pi * j / 8, pi * (j + 1) / 8
            tri(
                f.p(x, -0.102, z + h),
                f.p(x + w * 0.51 * cos(a), -0.102, z + h + height * sin(a)),
                f.p(x + w * 0.51 * cos(b), -0.102, z + h + height * sin(b)),
                GLASS,
                f.k,
            )
        arch(f, x, -0.123, z + h - 0.011, w * 0.57, height + 0.021, CHALK)
        f.wall(x, -0.128, z + h, w + 0.013, 0.044, CREAM)
        f.b(x, -0.137, z + h + height, 0.166, 0.116, 0.197, CREAM)
    if style in ("hood", "panel"):
        f.b(x, -0.118, z + h + 0.123, w + 0.415, 0.273, 0.143, CHALK)
        for side in (-1, 1):
            f.b(x + side * w * 0.455, -0.124, z + h - 0.036, 0.103, 0.227, 0.177, CREAM)
        if style == "panel":
            f.wall(x, -0.056, z + h + 0.286, w + 0.275, 0.512, CREAM)
            f.wall(x, -0.071, z + h + 0.344, w + 0.114, 0.378, 182)


def iron(f, a, b, z, h, detail=False):
    if b - a < 0.12:
        return
    n = max(1, round((b - a) / 0.213))
    for dz in (0.114, h - 0.133):
        f.b((a + b) * 0.5, 0, z + dz, b - a, 0.041, 0.043, IRON)
    for j in range(n + 1):
        x = a + (b - a) * j / n
        rod(f, x, 0, z, 0.073 if j % 7 == 0 else 0.032, h, IRON)
        if detail and j % 2 == 0:
            tri(
                f.p(x - 0.061, -0.008, z + h - 0.047),
                f.p(x + 0.061, -0.008, z + h - 0.047),
                f.p(x, -0.008, z + h + 0.089),
                IRON,
                f.k,
            )
        if not detail and j % 3 == 1 and j + 2 <= n:
            u = x + 0.187
            for i in range(8):
                p = i * pi / 4
                q = p + pi / 4
                f.plate(
                    (u + 0.181 * cos(p), -0.006, z + h * 0.51 + 0.195 * sin(p)),
                    (u + 0.181 * cos(q), -0.006, z + h * 0.51 + 0.195 * sin(q)),
                    (u + 0.153 * cos(q), -0.006, z + h * 0.51 + 0.157 * sin(q)),
                    (u + 0.153 * cos(p), -0.006, z + h * 0.51 + 0.157 * sin(p)),
                    IRON,
                )


def bottle(f, w, z):
    f.b(0, -0.093, z, w, 0.252, 0.14, CREAM)
    f.b(0, -0.12, z + 0.663, w, 0.321, 0.149, CHALK)
    n = round(w / 0.31)
    for i in range(n):
        x = w * ((i + 0.5) / n - 0.5)
        if i % 9 == 0:
            f.b(x, -0.101, z + 0.095, 0.301, 0.267, 0.643, CREAM)
        else:
            rod(f, x, -0.099, z + 0.138, 0.117, 0.55, CHALK)
            rod(f, x, -0.103, z + 0.158, 0.174, 0.207, CREAM)


def doorway(f, num, colour, z=1.171):
    f.wall(0, -0.047, z, 1.688, 3.143, RECESS)
    f.wall(0, -0.069, z + 0.048, 1.317, 2.494, colour)
    for side in (-1, 1):
        for v, height in [(0.143, 0.596), (0.937, 1.402)]:
            f.wall(0.303 * side, -0.086, z + v, 0.519, height, 204)
            f.wall(0.303 * side, -0.098, z + v + 0.056, 0.414, height - 0.119, colour)
        f.b(side * 0.743, -0.091, z, 0.121, 0.186, 2.974, CREAM)
    f.wall(0, -0.088, z + 2.615, 1.285, 0.445, 207 if num % 3 else 193)
    f.b(0, -0.144, z + 2.561, 1.563, 0.219, 0.091, CHALK)
    f.b(0.031, -0.118, z + 0.829, 0.412, 0.081, 0.076, 177)
    f.b(0.452, -0.161, z + 1.132, 0.086, 0.121, 0.117, 177)
    f.sign(str(num), 0, -0.107, z + 2.723, 0.431, 0.217, 204)


def planting(f, x, y, i):
    f.b(x, y, 0.162, 0.661, 0.581, 0.415, 199 if i % 2 else 173)
    f.b(x, y, 0.556, 0.705, 0.626, 0.088, 114)
    f.flat(x, y, 0.65, 0.587, 0.524, 47)
    for j in range(3):
        u = x + (0.165 * j - 0.161)
        h = 0.557 + 0.093 * ((j + i) % 4)
        casting(f).lathe(
            u,
            y + 0.077 * (j % 2),
            [(0.639, 0.084), (0.781, 0.229), (0.65 + h, 0.136)],
            224 if j % 2 else 194,
            6,
        )


def porch(f, num, depth, ash=False):
    # Upper ground floors reached across individual basement areas.
    z = 1.171
    doorway(f, num, [205, 185, 184, 183, 228, 205, 224][num % 7], z)
    f.b(0, -0.889, 0.121, 2.621, 1.849, z - 0.126, 114)
    f.flat(0, -0.919, z, 2.468, 1.774, 105)
    d = min((depth - 1.785) / 6, 0.323)
    for j in range(6):
        y = -1.814 - (j + 0.5) * d
        top = z - 0.161 * j
        f.b(0, y, 0.123, 2.236, d + 0.002, top - 0.126, 114)
        f.flat(0, y - 0.026, top, 2.258, d - 0.037, 115)
    for side in (-1, 1):
        u = side * 1.019
        base = casting(f)
        f.b(u, -1.513, z, 0.492, 0.49, 0.18, CREAM)
        base.lathe(
            u,
            -1.513,
            [
                (1.349, 0.215),
                (1.451, 0.194),
                (1.536, 0.171),
                (4.134, 0.149),
                (4.225, 0.201),
                (4.36, 0.218),
            ],
            CHALK,
            10,
        )
        f.b(u, -1.513, 4.338, 0.441, 0.453, 0.15, CREAM)
        f.bar(
            (side * 1.09, -1.812, 1.972),
            (side * 1.09, -1.811 - 6 * d, 1.061),
            0.052,
            IRON,
        )
        for j in (0, 3, 5):
            rod(f, side * 1.09, -1.872 - j * d, z - 0.161 * j, 0.046, 0.814, IRON)
        f.b(side * 1.312, -depth, 0.162, 0.229, 0.241, 1.071, IRON)
        f.b(side * 1.312, -depth, 1.211, 0.262, 0.268, 0.106, 114)
    f.b(0, -0.944, 4.466, 2.863, 1.938, 0.464, CREAM)
    f.b(0, -0.991, 4.921, 3.018, 2.034, 0.181, CHALK)
    f.b(0, -0.989, 4.563, 2.934, 1.972, 0.079, 171)
    f.flat(0, -0.955, 4.44, 0.292, 0.284, 214)
    for i in range(8):
        f.wall((i - 3.5) * 0.347, -1.938, 4.685, 0.103, 0.174, CHALK)
    if ash:
        bottle(f.at(0, -1.819), 2.837, 5.103)
    else:
        iron(f.at(0, -1.899), -1.376, 1.376, 5.107, 0.811)
    for side in (-1, 1):
        rail = f.at(side * 1.366, -1.011, side * pi / 2)
        iron(rail, -0.844, 0.839, 5.11, 0.804)
    if num % 3 != 0:
        planting(f, -1.507, -1.889, num)


def bay(f, w, num, mode):
    height = 5.059 if mode == "high" else 8.913
    d = 1.173 if mode == "high" else 1.425
    pts = [(-w * 0.5, 0), (-w * 0.246, -d), (w * 0.246, -d), (w * 0.5, 0)]
    # Clipped forward returns stop short of the neighbouring porch.
    prism(f.outline(pts), 0.159, height, CREAM if mode == "high" else GAULT, f.k, 114)
    for j, (a, b) in enumerate(pairwise(pts)):
        face, width = elevation(f.p(*a, 0)[:2], f.p(*b, 0)[:2], f.k)
        h = face.at(width * 0.5, 0)
        h.wall(0, -0.014, 0.213, width, 1.073, 173)
        h.wall(0, -0.019, 0.296, width * 0.658, 0.709, 191)
        h.wall(0, -0.026, 0.724, width * 0.679, 0.049, 171)
        h.b(0, -0.032, 1.354, width, 0.149, 0.151, CHALK)
        if mode in ("ash", "high", "corner"):
            h.wall(0, -0.011, 1.123, width, 3.901, CREAM)
            for k in range(9):
                h.wall(0, -0.015, 1.32 + k * 0.393, width, 0.021, 114)
        sash(
            h,
            0,
            1.79,
            width * 0.69,
            2.297,
            "camber" if mode in ("high", "wyand") else "",
            j + num,
        )
        h.b(0, -0.052, 4.824, width + 0.012, 0.262, 0.199, CHALK)
        h.b(0, -0.061, 5.014, width + 0.024, 0.287, 0.088, 171)
        if height > 6:
            sash(
                h,
                0,
                5.444,
                width * 0.681,
                2.602,
                "camber" if mode == "wyand" else "panel" if mode == "ash" else "",
                j + num + 1,
            )
            h.b(0, -0.066, 8.632, width + 0.018, 0.269, 0.214, CREAM)
            h.b(0, -0.106, 8.826, width + 0.011, 0.285, 0.099, CHALK)
            if mode in ("mineard", "corner"):
                iron(h.at(0, -0.183), -width * 0.486, width * 0.489, 5.189, 0.603)


def cornice(f, w, h, balcony):
    f.b(0, -0.118, h - 0.712, w, 0.308, 0.168, CREAM)
    n = round(w / 0.404)
    for i in range(n):
        x = w * ((i + 0.5) / n - 0.5)
        f.b(x, -0.187, h - 0.522, 0.138, 0.334, 0.306, CHALK)
    f.b(0, -0.191, h - 0.255, w + 0.021, 0.478, 0.164, CREAM)
    f.b(0, -0.235, h - 0.094, w + 0.051, 0.577, 0.167, CHALK)
    if balcony:
        bottle(f, w, h + 0.083)
    else:
        f.b(0, -0.053, h + 0.075, w, 0.231, 0.227, 114)


def roof(f, width, h, num, mode):
    # Lead, slate, pale cheeks and varied dormers visible above the principal
    # cornice. Leave a terrace behind the parapet at the south-side returns.
    w = width - 0.117
    if mode in ("ash", "high"):
        f.b(0, 5.556, h - 0.098, w, 10.94, 0.394, LEAD)
        f.b(0, 6.483, h + 0.279, w * 0.701, 5.366, 0.776, 173)
    else:
        rise = 2.709 + (0.317 if num in (48, 54, 60, 68, 44, 31, 39) else 0)
        start = 1.013 if mode == "wyand" else 2.368
        p = [
            (-w * 0.494, start),
            (w * 0.494, start),
            (w * 0.494, 11.541),
            (-w * 0.494, 11.541),
        ]
        prism(f.outline(p), h - 0.082, h + 0.429, 114, f.k, 175)
        for side in (-1, 1):
            x = side * w * 0.49
            f.plate(
                (x, start, h + 0.418),
                (x, start + 1.747, h + rise),
                (x, 9.874, h + rise),
                (x, 11.481, h + 0.418),
                LEAD,
            )
        for y, q in ((start, start + 1.747), (11.489, 9.874)):
            f.plate(
                (-w * 0.49, y, h + 0.418),
                (w * 0.49, y, h + 0.418),
                (w * 0.49, q, h + rise),
                (-w * 0.49, q, h + rise),
                229,
            )
        f.flat(
            0,
            (start + 1.747 + 9.874) / 2,
            h + rise,
            w * 0.98,
            9.874 - start - 1.747,
            LEAD,
        )
        count = 2 if num % 3 else 3
        if num in (40, 42, 44):
            count = {40: 1, 42: 2, 44: 2}[num]
        for i in range(count):
            x = ((i + 0.5) / count - 0.5) * w * 0.7
            y = start + 0.712
            front = f.at(x, y)
            front.b(0, 0.891, h + 0.519, 1.555, 1.815, 2.192, 229 if num % 3 else 190)
            sash(front.at(0, -0.031), 0, h + 0.849, 1.031, 1.48, "plain", num + i)
            front.b(0, 0.89, h + 2.627, 1.763, 2.062, 0.162, 227)
    g = f.at(-w * 0.44, 6.634 + (num % 3) * 1.45)
    z = h + (1.261 if mode in ("ash", "high") else 3.024)
    g.b(0, 0, h - 0.071, 0.532, 1.533, z - h + 0.191, STOCK)
    g.b(0, 0, z, 0.683, 1.661, 0.178, 114)
    for j in range(4):
        shaft(
            *g.p(0, (j - 1.5) * 0.368, z + 0.146),
            0.551 if j % 2 else 0.481,
            0.136,
            199,
            g.k,
            7,
        )


def terrace(f, width, num, mode, h, depth):
    w = width - 0.031
    tall = mode in ("ash", "high")
    balcony = mode in ("mineard", "corner")
    right = mode in ("high", "wyand")
    door = (1 if right else -1) * (w * 0.5 - 1.633)
    bull = door * (-0.601 if w < 7.9 else -0.67)
    bw = min(4.381, w * 0.523)
    # The rebuilt house at 66 has the extra floor within a brown brick front.
    if num == 66:
        f.wall(0, -0.019, 0.119, w, h - 0.106, 200)
        for j in range(5):
            for x in (-0.294, 0, 0.294):
                sash(
                    f.at(0, -0.033),
                    w * x,
                    0.951 + 3.136 * j,
                    1.319,
                    1.919,
                    "plain",
                    j + 1,
                )
        f.b(door, -0.713, 0.151, 2.017, 1.435, 3.003, 200)
        doorway(f.at(door, -1.455), num, 204, 0.193)
        f.b(door, -1.071, 3.081, 2.419, 1.612, 0.21, 114)
        f.b(0, 0, h - 0.044, w + 0.017, 0.39, 0.182, 171)
        f.b(0, 5.943, h - 0.051, w, 11.667, 2.539, 229)
        f.flat(door, -depth * 0.5, 0.184, 1.794, depth, 105)
        for x in (-2.106, 0.143, 2.339):
            sash(f.at(x, 0.093), 0, h + 0.391, 1.272, 1.404, "plain", num)
    else:
        f.wall(
            0,
            -0.007,
            0.146,
            w,
            h - 0.157,
            STOCK if mode == "ash" else (GAULT, 182, 182, 182, 197)[num % 5],
        )
        f.b(0, -0.031, 0.186, w, 0.088, 0.799, 114)
        for z in (1.481, 5.162, 8.966, 12.421, *([15.79] if tall else [])):
            f.b(0, -0.062, z - 0.086, w, 0.193, 0.111, CREAM)
        for z in [5.431, 9.367, 12.753, *([16.224] if tall else [])]:
            top = z > 15
            upper = z > 12
            if z < 6:
                sash(
                    f,
                    door,
                    z,
                    1.358,
                    2.537,
                    "panel" if mode == "ash" else "camber" if mode == "wyand" else "",
                    num,
                )
                if mode == "high":
                    for dx in (-0.959, 0.959):
                        sash(f, bull + dx, z, 1.225, 2.513, "", num + int(dx * 2))
                continue
            heading = (
                "arch"
                if top and mode == "ash"
                else "plain"
                if top
                else ""
                if upper
                else "camber"
                if balcony
                else "hood"
                if mode in ("high", "ash")
                else ""
            )
            size = 1.563 if top else 2.141 if upper else 2.376
            sash(f, door, z, 1.156, size, heading, num + int(z))
            if mode == "wyand":
                for j in (-1, 0, 1):
                    sash(
                        f,
                        bull + j * 1.191,
                        z,
                        1.204 if j == 0 else 0.858,
                        size,
                        "plain",
                        num + j + int(z),
                    )
                f.b(bull, -0.143, z + size + 0.106, 3.724, 0.248, 0.141, CHALK)
            else:
                for dx in (-0.924, 0.924):
                    sash(f, bull + dx, z, 1.139, size, heading, num + int(z + dx))
        bay(f.at(bull, 0), bw, num, mode)
        porch(f.at(door, 0), num, depth, mode in ("ash", "corner"))
        cornice(f, w, h, balcony)
        roof(f, w, h, num, mode)
    garden(f, w, door, depth, num)


def garden(f, w, door, depth, num):
    # Lightwell, coping, front bridge, side railings and a short public apron.
    f.flat(0, -depth / 2, 0.152, w, depth, 114)
    f.flat(0, -depth * 0.5, 0.159, w - 0.248, depth - 0.381, 173)
    f.flat(door, -(depth + 1.225) * 0.5, 0.169, 2.322, depth - 1.064, 105)
    # Join the garden bridge to the public paving across the deeper
    # forecourts on the south side and at the eastern turn.
    apron = 2.545 if 31 <= num <= 43 and num % 2 else 3.867 if num < 29 else 0.672
    f.flat(0, -depth - apron * 0.5, 0.147, w, apron, 105)
    for u in (-0.33, 0, 0.33):
        f.flat(u * w, -depth - apron * 0.5, 0.151, 0.022, apron, 114)
    for a, b in [(-w * 0.5, door - 1.158), (door + 1.158, w * 0.5)]:
        if b - a < 0.117:
            continue
        f.b((a + b) * 0.5, -depth, 0.153, b - a, 0.196, 0.157, 114)
        iron(f.at(0, -depth), a + 0.044, b - 0.044, 0.31, 1.043, True)
        if b - a > 3:
            f.b((a + b) * 0.5, -depth + 0.641, 0.172, b - a - 0.217, 0.897, 0.191, 171)
            f.flat((a + b) * 0.5, -depth + 0.641, 0.372, b - a - 0.314, 0.812, 47)
            for i in range(5):
                x = a + 0.46 + (b - a - 0.915) * i / 4
                g = f.at(x, -depth + 0.607)
                casting(g).lathe(
                    0,
                    0,
                    [
                        (0.385, 0.107),
                        (0.528, 0.283),
                        (0.777 + 0.116 * ((i + num) % 3), 0.17),
                    ],
                    194 if i % 3 else 224,
                    5,
                )
    iron(
        f.at(-w * 0.5, -depth * 0.5, pi / 2),
        -depth * 0.471,
        depth * 0.473,
        0.199,
        0.97,
        True,
    )


def postwar(shape):
    """1954–56, paired recessed stairs, steel frames and polished doors."""
    f, w = elevation(*LEXHAM, 60576)
    stairs = (-8.939, 8.939)
    g = f.at(w * 0.5, 0)
    prism(shape, 0.072, 16.973, 199, g.k, 175)
    for side in (-1, 1):
        face = g if side == 1 else g.at(0, 9.316, pi)
        face.b(0, -0.044, 0.127, w, 0.147, 1.066, 114)
        face.b(0, -0.039, 16.864, w + 0.041, 0.193, 0.169, 114)
        for x in (-15.685, -11.756, -5.913, -2.094, 2.094, 5.913, 11.756, 15.685):
            for j in range(5):
                z = 1.676 + j * 3.019
                width = 3.063 if abs(x) > 13 else 2.481
                face.wall(x, -0.089, z - 0.095, width + 0.162, 2.187, 171)
                face.wall(x, -0.106, z, width, 1.99, 188 if (j + int(x)) % 3 else 201)
                face.wall(x, -0.126, z + 1.427, width, 0.044, 227)
                for s in (-1, 1):
                    face.wall(x + s * width * 0.22, -0.128, z, 0.046, 2.013, 227)
                face.b(x, -0.119, z - 0.09, width + 0.226, 0.173, 0.127, 114)
        for x in stairs:
            face.wall(x, -0.084, 0.093, 2.694, 16.814, 200)
            for j in range(4):
                z = 3.671 + j * 3.098
                face.wall(x, -0.107, z, 1.926, 1.828, 171)
                face.wall(x, -0.119, z + 0.083, 1.796, 1.679, 191)
                face.wall(x, -0.128, z + 0.812, 1.84, 0.056, 227)
                face.wall(x, -0.133, z, 0.049, 1.761, 227)
                face.b(x, -0.094, z - 0.104, 2.088, 0.336, 0.152, 114)
            if side < 0:
                continue
            door = face.at(x, 0)
            door.wall(0, -0.112, 0.211, 2.274, 2.807, 205)
            for k in (-1, 1):
                door.wall(k * 0.467, -0.132, 0.307, 0.901, 2.355, OAK)
                door.wall(k * 0.467, -0.149, 0.961, 0.657, 1.545, 191)
                door.b(k * 0.123, -0.193, 1.006, 0.048, 0.091, 0.5, 177)
            door.b(0, -0.901, 2.735, 2.993, 1.864, 0.193, 190)
            door.b(0, -0.927, 2.918, 3.161, 1.993, 0.107, CHALK)
            door.flat(0, -0.974, 2.721, 0.663, 0.19, 214)
            door.flat(0, -3.722, 0.172, 2.932, 7.413, 105)
            door.b(0, 3.761, 16.968, 3.109, 6.291, 2.717, 199)
            door.b(0, 3.797, 19.638, 3.354, 6.418, 0.171, 114)
    for x in (-14.491, 0, 14.491):
        span = 7.141 if x else 14.601
        g.b(x, -7.147, 0.124, span, 0.352, 0.988, 199)
        g.b(x, -7.131, 1.089, span + 0.028, 0.414, 0.089, 114)
        g.flat(x, -4.241, 0.158, span, 5.623, 47)
        for j in range(round(span / 0.671)):
            u = x + ((j + 0.5) / round(span / 0.671) - 0.5) * span
            g.b(
                u,
                -6.245,
                0.173,
                0.686,
                1.231,
                1.167 + 0.141 * (j % 3),
                194 if j % 4 else 224,
            )
    g.flat(0, -8.209, 0.133, w, 1.798, 105)


def back(f, w, h):
    # The exposed brick returns have a much lighter treatment than the fronts.
    n = max(1, round(w / 3.452))
    for j in range(n):
        x = w * (j + 0.496) / n
        for i in range(4 if h < 18 else 5):
            z = 1.833 + 3.459 * i
            f.wall(x, -0.027, z - 0.059, 1.498, 2.116, 173)
            f.wall(x, -0.037, z, 1.261, 1.989, 201 if (i + j) % 4 else 191)
            f.wall(x, -0.058, z + 0.915, 1.281, 0.081, 171)
            f.wall(x, -0.064, z - 0.123, 1.512, 0.127, CREAM)


def shells(blocks):
    for uid, h, key in [
        (821726345, 19.721, 60550),
        (821726344, 16.357, 60555),
        (821726339, 16.357, 60567),
        (821719583, 16.641, 60570),
        (821523171, 20.213, 60574),
    ]:
        area = blocks[uid]
        if uid == 821726345:
            f, _ = elevation(*WYAND[0][:2], key)
            extension = area.intersection(
                f.outline([(6.935, -1), (35, -1), (35, 21), (6.935, 21)])
            )
            prism(area, 0.076, 16.357, GAULT, key, LEAD)
            prism(extension, 16.319, h, GAULT, key, LEAD)
        elif uid == 821523171:
            # The low infill between nos. 27 and 29 leaves a visible slot.
            recess = sh.box(-7305.23, -1567.305, -7298.416, -1559)
            for v in sh.get_parts(area.difference(recess)):
                prism(v, 0.083, h, STOCK, key, LEAD)
            prism(area.intersection(recess), 0.079, 4.986, STOCK, key, LEAD)
        else:
            prism(area, 0.078, h, GAULT, key, LEAD)
        for a, b in pairwise(orient(area, sign=1.0).exterior.coords):
            f, w = elevation(a, b, key)
            if w < 3.253:
                continue
            # Only non-street-facing rear runs, avoiding party walls.
            if uid == 821719583 and (f.c < 0.7 or w < 24):
                continue
            if uid in (821726344, 821726345) and (f.c > -0.61 and f.s < 0.781):
                continue
            if uid == 821726339 and (f.s < 0.2 or f.y < -1521):
                continue
            if uid == 821523171:
                continue
            probe = sh.Point(f.p(w * 0.5, -0.896, 0)[:2])
            if not any(v.covers(probe) for v in blocks.values()):
                back(f, w, h)


def run():
    blocks = outlines()
    shells(blocks)
    key = 60550
    for row, (a, b, numbers) in enumerate(WYAND):
        edge, w = elevation(a, b, key)
        step = w / len(numbers)
        for j, n in enumerate(numbers):
            high = 72 <= n <= 78
            f = edge.at(step * (j + 0.5), 0, index=j)
            depth = [3.914, 3.771 - 0.037 * j, 3.583][row]
            terrace(
                f,
                step,
                n,
                "high" if high else "wyand",
                19.721 if high else 16.357,
                depth,
            )
        key += len(numbers)
    edge, w = elevation(*MINEARD, 60570)
    for j in range(7):
        f = edge.at(w * (j + 0.5) / 7, 0, index=j // 3)
        terrace(f, w / 7, 31 + 2 * j, "mineard", 16.641, 5.026)
    # No. 29 has an unequal pair of fronts and a single entrance.
    edge, w = elevation(*CORNER, 60573)
    terrace(edge.at(4.551, 0), 9.102, 29, "corner", 16.641, 4.619)
    wing = edge.at((w + 9.102) * 0.5, 0.021)
    bay(wing, 3.519, 29, "corner")
    for z in (9.367, 12.753):
        for x in (-0.868, 0.868):
            sash(wing.at(0, -0.052), x, z, 1.122, 2.103, "hood", 29)
    cornice(wing, w - 9.113, 16.641, True)
    iron(wing.at(0, -4.553), -2.19, 2.19, 0.28, 1.203, True)
    for n, (a, b) in enumerate(pairwise(ASHFOLD)):
        edge, w = elevation(a, b, 60574)
        houses = 2 if n < 2 else 1
        for i in range(houses):
            num = 19 + n * 4 + 2 * i
            terrace(
                edge.at(w * (i + 0.5) / houses, 0),
                w / houses,
                num,
                "ash",
                20.213,
                4.691,
            )
    ret, w = elevation((-7290.28, -1561.29), (-7298.35, -1560.53), 60575)
    ret.wall(w * 0.5, -0.016, 0.133, w, 4.917, CREAM)
    for j in range(11):
        ret.wall(w * 0.5, -0.033, 0.296 + j * 0.433, w, 0.027, 114)
    for z in (1.347, 5.153, 8.971, 12.455, 15.791):
        ret.b(w * 0.5, -0.046, z, w, 0.286, 0.181, CREAM)
        for x in (1.762, w * 0.5, w - 1.762):
            ret.wall(x, -0.036, z + 0.429, 1.546, 2.221, CREAM)
            ret.wall(x, -0.062, z + 0.569, 1.271, 1.99, STOCK)
    cornice(ret.at(w * 0.5, 0), w, 20.213, False)
    low, w = elevation((-7298.35, -1560.53), (-7305.16, -1561.02), 60575)
    low.wall(w * 0.5, -0.041, 0.148, w, 4.751, CREAM)
    low.b(w * 0.5, -0.175, 4.781, w, 0.397, 0.209, CHALK)
    for j in range(10):
        low.wall(w * 0.5, -0.056, 0.667 + j * 0.417, w, 0.031, 114)
    for x in (1.74, 4.836):
        sash(low.at(0, -0.072), x, 1.545, 1.517, 2.447, "plain", int(x))
    low.flat(w * 0.5, -3.411, 0.149, w, 6.813, 105)
    iron(low.at(0, -4.417), 0.133, w - 0.149, 0.22, 1.073, True)
    postwar(blocks[HOUSE])
