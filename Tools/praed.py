"""153–159 Praed Street. Local x runs into the shops, positive y towards 153."""

from math import cos, pi, sin

from bank_forms import Frame
from lettering import letters
from mesh import pieces, prism
from park_edge import edges, pane
from praed_stock import furnish
from shapely import Polygon

SITES = (155494890, 155494954, 155494914, 155494926)
# This palette is local to the four study keys. See Praed.metal.
DARK, OAK, WALNUT, CREAM, JADE, STEEL, BRASS, RED, INK, PAPER, HONEY, GLOW, CLAY, MINT, COCOA = range(
    200, 215
)
(
    STOCK,
    STUCCO,
    DRESS,
    SLATE,
    SOOT,
    WINDOW,
    GLAZING,
    SAGE,
    SEA,
    PLASTER,
    LETTER,
    TEAL,
    MAPLE,
    BUFF,
    BANNER,
) = range(215, 230)
PLATE, FAWN, VEIL, PARQUET, GRILLE, LEAD, PIER, CHALK, OFFWHITE, CLARET = range(230, 240)


def arch(f, x, y, z, w, rise, d, m):
    # A segmental arch with a moulded outer edge, voussoirs and two returns.
    for j in range(12):
        u = (j - 6) / 6
        v = u + 1 / 6
        a = y + w * u * 0.5
        b = y + w * v * 0.5
        h = z + rise * (1 - u * u)
        k = z + rise * (1 - v * v)
        for edge, top, off in [(x, 0.116, 0.0), (x - 0.042, 0.038, 0.079)]:
            f.face(
                (edge, a, h + off),
                (edge, b, k + off),
                (edge, b, k + top + off),
                (edge, a, h + top + off),
                m,
            )
            for dz in [off, top + off]:
                f.face((edge, a, h + dz), (edge, b, k + dz), (x + d, b, k + dz), (x + d, a, h + dz), m)
        f.face((x + d, a, h), (x + d, b, k), (x + d, b, z + rise + 0.14), (x + d, a, z + rise + 0.14), m)


def window(f, y, z, w, h, level, j):
    t = f.child(0, y, z=z)
    first = level == 1
    dormer = level == 3
    # Thin glazing bars stand forward of the lower sash. Deep stone reveals.
    pane(t, 0.156, 0, -0.012, w + 0.01, h + 0.018, WINDOW)
    for s in (-1, 1):
        t.block(0.06, s * (w / 2 + 0.05), -0.035, 0.368, 0.128, h + 0.092, DRESS)
        t.block(0.062, s * (w / 2 - 0.022), 0, 0.183, 0.058, h, OFFWHITE)
        t.block(0.018, s * (w / 2 - 0.079), 0, 0.105, 0.038, h * 0.493, OFFWHITE)
        if first:
            for z0, lift, extra in [
                (h - 0.232, 0.072, 0.021),
                (h - 0.167, 0.16, 0.056),
                (h + 0.182, 0.113, 0.082),
            ]:
                t.block(-0.156, s * (w / 2 + 0.072), z0, 0.174 + extra, 0.17 + extra, lift, DRESS)
            t.block(-0.159, s * (w * 0.5 + 0.034), 0.127, 0.106, 0.042, h - 0.354, BUFF)
    for z0, x, d, ht in [
        (-0.038, -0.102, 0.484, 0.095),
        (0.052, -0.215, 0.261, 0.049),
        (h * 0.49, 0.011, 0.114, 0.054),
        (h - 0.066, 0.069, 0.203, 0.072),
    ]:
        t.block(x, 0, z0, d, w + (0.315 if z0 < 0.1 else 0), ht, DRESS if z0 < 0.1 else OFFWHITE)
    if first or dormer:
        arch(t, -0.21 if first else -0.173, 0, h - 0.067, w + 0.239, 0.158, 0.296, DRESS)
    else:
        t.block(-0.047, 0, h, 0.221, w + 0.273, 0.127, DRESS)
        t.block(-0.09, 0, h + 0.121, 0.274, 0.231, 0.315, DRESS)
    if first:
        for a, b, c0 in [(0.207, 0.301, 0.065), (0.265, 0.374, 0.079), (0.344, 0.48, 0.058)]:
            t.block(-0.137, 0, h + a, b, w + 0.483 + c0, 0.079 if a != 0.344 else 0.049, DRESS)
    if j % 3 == 1:
        t.block(0.004, 0, 0.097, 0.048, 0.03, h - 0.166, OFFWHITE)


def upper(f, w, brick, k):
    mat = STOCK if brick else STUCCO
    # The backing starts behind the sashes, leaving actual recesses in the street wall.
    for level, z, h, ww in [(1, 4.833, 2.051, 1.407), (2, 8.097, 1.872, 1.278)]:
        for j in range(2):
            y = (j - 0.5) * w / 2
            for side in (-1, 1):
                width = w / 4 - ww / 2
                f.block(0.158, y + side * (ww + width) / 2, z - 0.005, 0.316, width + 0.004, h + 0.016, mat)
            window(f, y, z, ww, h, level, k * 2 + j)
        end = 8.093 if level == 1 else 11.014
        f.block(0.166, 0, z + h, 0.336, w, end - z - h, mat)
    for z, d, h, m in [
        (4.44, 0.28, 0.345, mat),
        (4.761, 0.47, 0.074, DRESS),
        (7.623, 0.272, 0.058, DRESS),
        (7.706, 0.363, 0.095, DRESS),
        (7.861, 0.306, 0.05, DRESS),
        (10.455, 0.205, 0.134, DRESS),
        (10.583, 0.313, 0.095, DRESS),
        (10.666, 0.513, 0.121, DRESS),
        (10.772, 0.654, 0.086, BUFF),
        (10.853, 0.677, 0.097, DRESS),
        (10.939, 0.713, 0.066, LEAD),
    ]:
        f.block(0.061 - d * 0.32, 0, z, d, w, h, m)
    for j in range(round(w / 0.21)):
        t = w / round(w / 0.21)
        f.block(-0.128, t * (j + 0.5) - w / 2, 10.539, 0.117, 0.11, 0.104, DRESS)

    # Slate mansards, curved dormer caps and chimney stacks cast separately.
    def roof(y, z):
        return (0.029 + (z - 11) * 0.49, y, z)

    f.face(roof(-w / 2, 11), roof(w / 2, 11), roof(w / 2, 13.05), roof(-w / 2, 13.05), SLATE)
    f.block(1.84, 0, 10.98, 1.62, w, 2.072, LEAD)
    for j in (-1, 1):
        y = j * w / 4
        t = f.child(0.041, y)
        t.block(0.676, 0, 10.999, 0.909, 1.414, 1.814, SOOT)
        for s in (-1, 1):
            t.block(0.472, s * 0.631, 11, 0.987, 0.162, 1.746, DRESS)
        window(t, 0, 11.132, 1.091, 1.493, 3, k)
        t.block(0.562, 0, 12.718, 1.119, 1.433, 0.115, LEAD)
    y = w * 0.5 - 0.09
    f.block(1.902, y, 11.0, 4.091, 0.19, 2.389, DRESS)
    f.block(3.568, y, 12.94, 1.454, 0.514, 1.417, mat)
    f.block(3.568, y, 14.328, 1.5, 0.624, 0.105, LEAD)
    for u in (-0.46, 0, 0.46):
        t = f.child(3.568 + u, y)
        t.lathe(
            0,
            0,
            [
                (14.427, 0.163),
                (14.721, 0.117),
                (14.732, 0.148),
                (14.789, 0.146),
                (14.796, 0.108),
                (14.718, 0.099),
            ],
            CLAY,
            12,
        )
    if k in (0, 3):
        y = -w / 2 + 0.088
        t = f.child(-0.19, y)
        t.lathe(0, 0, [(0.23, 0.058), (10.36, 0.058), (10.41, 0.119), (10.527, 0.136)], SOOT, 10)
        for z in (0.38, 1.91, 3.22, 4.67, 6.18, 7.94, 9.64, 10.327):
            t.lathe(0, 0, [(z, 0.079), (z + 0.085, 0.078)], SOOT, 10)
            t.block(0.058, 0, z + 0.021, 0.221, 0.04, 0.041, SOOT)


def shop_house(way, p, h):
    k = SITES.index(way)
    tag = 62310 + k
    f, w = next((f, w) for f, w in edges(p, tag) if abs(f.a + 0.837) < 0.1)
    # Preserve the mapped back yards. Cut a true four metre shop from this shell.
    footprint = Polygon([f.p(x, y)[:2] for x, y in [(-1, w), (-1, -w), (5.04, -w), (5.04, w)]])
    for part in pieces(p.difference(footprint)):
        prism(part, 0.001, 13.04, STOCK if k < 2 else STUCCO, tag, LEAD)
    f.block(2.711, 0, 4.429, 4.91, w, 6.573, SOOT)
    f.block(3.173, 0, 10.967, 3.98, w, 2.082, LEAD)
    upper(f, w, k < 2, k)
    shop(f, w, k)


def shop(f, w, k):
    finish = [MINT, MAPLE, SEA, SAGE][k]
    fascia = [MINT, OFFWHITE, JADE, SAGE][k]
    W = w * 0.5
    s = [0, -1, 1, 1][k]
    room = w - (1.075 if s else 0.33) - 0.164
    t = f.child(0, -0.451 * s)
    R = room * 0.5
    f.block(2.636, 0, 0, 5.24, w, 0.236, LEAD)
    f.block(2.645, 0, 3.188, 5.31, w, 1.287, PLASTER)
    for side in [-1, 1]:
        f.block(2.546, side * (W - 0.082), 0.226, 5.12, 0.164, 3.244, PLASTER)
        t.block(2.651, side * R, 0.22, 4.956, 0.072, 3.146, [BUFF, INK, DRESS, CREAM][k])
    # A continuous room with independently positioned fixtures sits behind every pane.
    t.block(2.604, 0, 0.226, 5.066, room, 0.026, PARQUET)
    t.block(5.019, 0, 0.217, 0.139, room, 2.998, JADE if k == 3 else PLASTER)
    furnish(t.child(0.101, 0, z=0.252), room - 0.114, ["deli", "gifts", "grill", "coffee"][k])
    for i in (-1, 0, 1):
        t.block(1.636, i * room * 0.283, 3.108, 0.723, 0.093, 0.082, GLOW)
    # Recess of the separate upstairs door. Brass slot, jamb and rectangular panels.
    if s:
        u = f.child(0, s * (W - 0.615))
        u.block(0.14, 0, 0.223, 0.149, 0.96, 2.949, SOOT)
        u.block(0.06, 0, 2.525, 0.105, 0.804, 0.641, WINDOW)
        door = [JADE, OAK, SOOT, SAGE][k]
        u.block(0.057, 0, 0.238, 0.119, 0.855, 2.236, door)
        for j in (-1, 1):
            for z, h in [(0.394, 0.587), (1.19, 1.111)]:
                u.block(-0.012, 0.201 * j, z, 0.034, 0.342, h, PIER)
                u.block(-0.041, 0.201 * j, z + 0.042, 0.031, 0.262, h - 0.084, door)
            u.block(-0.108, 0.47 * j, 0.234, 0.304, 0.098, 3.079, finish)
        u.block(-0.036, 0, 1.059, 0.046, 0.32, 0.071, BRASS)
        u.block(-0.061, -0.321, 1.24, 0.088, 0.043, 0.193, BRASS)
        u.block(-0.112, 0, 2.401, 0.239, 0.955, 0.149, finish)
        u.block(-0.126, 0, 2.262, 0.031, 0.231, 0.116, BUFF)
        letters(u, str(153 + k * 2), -0.149, 0, 2.282, 0.165, 0.071, SOOT)
    # Window walls and paired transoms. A dark line at the glass is a separate gasket.
    width = 1.114 if k != 3 else 1.286
    door_y = 0.84 if k == 1 else 0.0
    if k == 2:
        # The takeaway has an open service hatch and a metal roller above.
        t.block(0.215, 0, 2.816, 0.528, room, 0.391, SOOT)
        for j in range(7):
            t.block(-0.051, 0, 2.836 + 0.054 * j, 0.04, room, 0.021, STEEL)
        for side in (-1, 1):
            t.block(0.419, side * (R - 0.195), 0.249, 0.678, 0.345, 2.561, TEAL)
        t.block(0.31, 0, 0.252, 0.604, room - 0.681, 0.049, BUFF)
        for j in range(22):
            t.block(0.23, (j - 10.5) * (room - 0.88) / 22, 0.303, 0.405, 0.017, 0.016, DARK)
    else:
        for side in (-1, 1):
            y = door_y + side * width * 0.5
            a, b = sorted([y, side * R])
            v = t.child(0, (a + b) * 0.5)
            span = b - a
            sill = [0.794, 0.439, 0.372, 0.543][k]
            pane(v, 0.036, 0, sill, span, 3.192 - sill, GLAZING)
            v.block(0.024, 0, 0.218, 0.212, span, sill - 0.192, finish)
            v.block(-0.064, 0, sill - 0.049, 0.247, span, 0.061, finish)
            v.block(-0.14, 0, 0.223, 0.195, span, 0.129, LEAD)
            if sill > 0.48:
                v.block(-0.098, 0, 0.382, 0.053, span - 0.16, sill - 0.461, PIER)
                v.block(-0.128, 0, 0.414, 0.042, span - 0.248, sill - 0.527, finish)
            if k == 0 or span > 1.82:
                v.block(-0.027, 0, sill, 0.078, 0.032, 3.193 - sill, finish)
            t.block(0.021, y, 0.246, 0.414, 0.089, 2.954, finish)
            t.block(0.093, y - side * 0.068, 0.238, 0.102, 0.063, 2.254, finish)
            if k != 1:
                t.block(0.067, door_y + side * 0.081, 1.04, 0.057, 0.038, 0.481, BRASS if k == 0 else STEEL)
                for z in (1.06, 1.481):
                    t.block(0.112, door_y + side * 0.081, z, 0.1, 0.04, 0.026, BRASS)
        t.block(-0.025, 0, 2.457, 0.195, room, 0.087, finish)
        pane(t, 0.027, door_y, 2.547, width, 0.639, GLAZING)
        if k != 1:
            pane(t, 0.157, door_y, 0.504, width, 1.951, GLAZING)
            t.block(0.127, door_y, 0.238, 0.098, width, 0.285, finish)
            t.block(0.117, door_y, 0.497, 0.114, width, 0.047, BRASS)
            t.block(0.125, door_y, 0.236, 0.109, 0.044, 2.242, finish)
        for z, d, m in [(0.231, 0.418, LEAD), (0.252, 0.35, BUFF)]:
            t.block(0.012, door_y, z, d, width, 0.026, m)
    for side in (-1, 1):
        f.block(-0.063, side * (W - 0.083), 0.222, 0.277, 0.168, 3.107, finish)
        f.block(-0.127, side * (W - 0.082), 0.232, 0.284, 0.177, 0.29, LEAD)
        q = f.child(-0.224, side * (W - 0.133))
        for j in range(8):
            q.block(0.036 - 0.02 * j, 0, 3.411 + j * 0.122, 0.398 + 0.038 * j, 0.207, 0.132, finish)
        for z, r in [(4.076, 0.089), (4.281, 0.124)]:
            for j in range(12):
                a = j * pi / 6
                q.block(-0.405, r * sin(a), z + r * cos(a), 0.141, 0.049, 0.053, BUFF if k < 2 else finish)
    # Each fasciaboard has a different profile, a shadow gap and a raised inscription.
    f.block(-0.034, 0, 3.151, 0.381, w - 0.207, 1.339, fascia)
    for z, d, h, m in [
        (3.169, 0.736, 0.104, finish),
        (3.266, 0.532, 0.067, finish),
        (4.296, 0.604, 0.066, finish),
        (4.359, 0.79, 0.081, finish),
        (4.438, 0.867, 0.067, LEAD),
    ]:
        f.block(-0.073, 0, z, d, w - 0.081, h, m)
    if k == 0:
        letters(f, "MIHBAJ", -0.249, 0, 3.819, 1.991, 0.322, CLARET, weight=0.136, serif=True)
        letters(f, "CAFE KITCHEN", -0.25, -0.723, 3.53, 1.88, 0.136, COCOA)
        for s in (-1, 1):
            t.block(-0.063, s * 1.636, 2.578, 0.152, 1.939, 0.372, JADE)
            letters(t, "MIHBAJ" if s == 1 else "CAFE KITCHEN", -0.175, s * 1.636, 2.713, 1.42, 0.119, PAPER)
    elif k == 1:
        for s in (-1, 1):
            u = f.child(-0.258, s * (W - 0.643), z=3.83)
            for x, mat, ww in [(0, INK, 0.722), (-0.023, PAPER, 0.593), (-0.047, CLARET, 0.554)]:
                u.block(x, 0, -ww / 2, 0.026, ww, ww, mat)
            for m in (-1, 1):
                u.rail((-0.066, -0.301, m * 0.301), (-0.066, 0.301, -m * 0.301), 0.055, PAPER)
            u.block(-0.082, 0, -0.052, 0.026, 0.637, 0.104, PAPER)
            u.block(-0.082, 0, -0.313, 0.026, 0.095, 0.619, PAPER)
        for x, z, mat in [(-0.237, 3.711, INK), (-0.265, 3.751, CLARET)]:
            letters(f, "BRITISH", x, 0, z, 2.728, 0.391, mat, weight=0.156, serif=True)
        letters(f, "COLLECTIONS", -0.254, 0, 3.441, 2.313, 0.162, INK, weight=0.155)
        f.block(-0.37, 0, 3.022, 0.224, w - 0.298, 0.248, WALNUT)
        letters(f, "ELECTRONICS   SOUVENIRS   LUGGAGE", -0.49, 0, 3.09, 4.355, 0.107, PAPER)
    elif k == 2:
        letters(f, "CLEOPATRA", -0.272, 0.355, 3.797, 3.471, 0.383, OFFWHITE, weight=0.136)
        letters(f, "MEDITERRANEAN CUISINE", -0.276, 0.36, 3.519, 3.149, 0.149, BUFF, weight=0.137)
        for j in range(9):
            f.block(
                -0.261,
                -1.971 + j * 0.054,
                3.538 - 0.019 * j,
                0.07,
                0.059,
                0.621 + 0.08 * sin(j * 0.53),
                BRASS,
            )
        f.face((-0.341, -R, 3.25), (-0.88, -R, 3.064), (-0.88, R, 3.064), (-0.341, R, 3.25), TEAL)
        f.block(-0.863, 0, 2.871, 0.064, 2 * R, 0.199, JADE)
        letters(f, "EGYPTIAN   MEDITERRANEAN", -0.903, 0, 2.93, 3.025, 0.092, BUFF)
        for side in (-1, 1):
            f.rail((-0.26, side * (R - 0.039), 2.668), (-0.851, side * (R - 0.039), 3.053), 0.038, STEEL)
        f.block(-0.878, 0, 3.067, 0.045, 2 * R, 0.045, BUFF)
    else:
        letters(f, "BLANK STREET COFFEE", -0.236, -0.05, 3.668, 4.575, 0.298, PIER, weight=0.205)
        letters(f, "BLANK STREET COFFEE", -0.31, 0, 3.722, 4.575, 0.298, LETTER, weight=0.191)
        t = f.child(-0.587, -W + 0.107)
        t.block(0, 0, 3.266, 0.843, 0.128, 0.71, SAGE)
        for s in (-1, 1):
            u = t.child(0, s * 0.071, -s * pi / 2)
            for j, word in enumerate(["STREET", "BLANK"]):
                letters(u, word, 0, 0, 3.421 + 0.18 * j, 0.603, 0.106, PAPER, weight=0.149)


def corner_houses(p, key):
    # London Street return has an extra floor above the two Praed Street bays.
    prism(p, 0.001, 14.312, STUCCO, key, LEAD)
    for t, w in edges(p, key):
        if not -0.9 < t.a < 1:
            continue
        f = t.child(-0.329, 0)
        for z, d in [(4.399, 0.41), (7.936, 0.36), (10.817, 0.47), (13.901, 0.59), (14.199, 0.73)]:
            f.block(0.026, 0, z, d, w + 0.243, 0.158, DRESS)
            f.block(0.072, 0, z - 0.141, 0.317, w + 0.121, 0.121, DRESS)
        for j in range(round(w / 0.19)):
            f.block(-0.103, w * ((j + 0.5) / round(w / 0.19) - 0.5), 13.716, 0.207, 0.109, 0.197, DRESS)
        n = 2 if w < 9 else 5
        for i in range(n):
            q = f.child(0, w * ((i + 0.5) / n - 0.5))
            for l, (z, h) in enumerate([(4.814, 2.071), (8.311, 1.923), (11.265, 1.832)]):
                q.block(0.218, 0, z - 0.139, 0.234, w / n, h + 0.437, STUCCO)
                window(q, 0, z, 1.249, h, 1 if l == 0 else 2, i + l)
            for u in (-1, 1):
                q.rail((-0.285, 0.978 * u, 7.381), (-0.285, 0, 7.745), 0.108, DRESS)
            q.block(0.109, 0, 14.227, 0.489, 0.094, 0.156, LEAD)
            q.block(0.051, 0, 0.082, 0.606, w / n, 4.225, SOOT)
            pane(q, -0.284, 0, 0.55, w / n - 0.204, 2.378, WINDOW)
            q.block(-0.274, 0, 2.387, 0.201, w / n, 0.074, STEEL)
            q.block(-0.297, -0.413, 0.551, 0.115, 0.062, 2.353, SOOT)
            q.block(-0.173, 0, 3.045, 0.226, w / n, 1.249, DARK)
        for side in (-1, 1):
            for i in range(11):
                f.block(0.146, side * (w * 0.5 - 0.112), 4.541 + i * 0.286, 0.377, 0.282, 0.265, DRESS)
            f.block(0.113, side * (w / 2 - 0.047), 8.073, 0.391, 0.124, 5.825, DRESS)
        letters(f, "MCDONALDS", -0.34, 0, 3.55, 3.7, 0.361, LETTER, weight=0.164)
        letters(
            f,
            "PRAED STREET" if w < 9 else "LONDON STREET",
            -0.166,
            -w * 0.5 + 0.754 if w < 9 else w * 0.5 - 0.754,
            4.795,
            1.086,
            0.117,
            SOOT,
            weight=0.151,
        )
    f = Frame(p.centroid.x, p.centroid.y, -0.837, key=key)
    for y in (-2.29, 2.29):
        f.block(0, y, 14.298, 1.979, 0.469, 1.583, DRESS)
        f.block(0, y, 15.842, 2.054, 0.541, 0.152, LEAD)


def pavement():
    f = Frame(-6250.49, 682.6, -0.8371, key=62314)
    # Dress the kerb in one-metre stones. Stay behind the zigzags.
    for j in range(-14, 15):
        y = j * 0.918 + 0.459
        q = f.child(0, y)
        q.block(-1.695, 0, 0.151, 0.208, 0.912, 0.076, 105)
        q.block(-1.78, 0, 0.204, 0.039, 0.904, 0.024, 105)
        if j % 5 == 3:
            for dy in (-0.369, 0.369):
                q.block(-1.678, dy, 0.229, 0.124, 0.062, 0.007, 108)
    for y in (-6.31, 6.68):
        q = f.child(-1.96, y)
        q.block(0, 0, 0.151, 0.27, 0.743, 0.011, 110)
        q.block(0, 0, 0.163, 0.23, 0.693, 0.008, GRILLE)
        for k in range(14):
            q.block(0, (k - 6.5) * 0.048, 0.171, 0.225, 0.021, 0.008, LEAD)
        for x in (-0.122, 0.122):
            q.block(x, 0, 0.157, 0.023, 0.742, 0.022, LEAD)
    # Small cast access covers on the flags. The cover lip is flush.
    for y in (-10.86, -2.038, 7.2):
        q = f.child(-0.947, y)
        q.block(0, 0, 0.219, 0.514, 0.628, 0.014, LEAD)
        q.block(0, 0, 0.233, 0.468, 0.58, 0.006, GRILLE)
        for i in range(10):
            for j in range(7):
                q.block(
                    (j - 3) * 0.064, (i - 4.5) * 0.056, 0.239, 0.042, 0.015, 0.004, LEAD, 0.71 * (-1) ** i
                )
    # Black iron road cover set into a square asphalt reinstatement.
    t = f.child(-4.57, 6.17)
    t.lathe(0, 0, [(0.151, 0.39), (0.154, 0.39), (0.154, 0.36), (0.153, 0.356), (0.153, 0.001)], LEAD, 32)
    for i in range(-6, 7):
        for j in range(-6, 7):
            if i * i + j * j < 42:
                t.block(i * 0.05, j * 0.05, 0.154, 0.044, 0.016, 0.002, GRILLE, 0.762 * (-1) ** j)
    threshold(f)


# The sides of the same street visible in the glass and at the crossing.
MERCURE = 344153537
STATION = 1317078048
NEIGHBOURS = (MERCURE, STATION, 155488598, 155494904, 155488587)


def neighbour(way, p, h):
    key = 62316 + NEIGHBOURS.index(way)
    if way == 155488587:
        corner_houses(p, key)
        return
    if way in (155488598, 155494904):
        # Align the two adjacent terraces to the same cornice. The footprint
        # at 149–151 has a shop height only in the underlying tile.
        f, w = next((f, w) for f, w in edges(p, key) if abs(f.a + 0.837) < 0.08)
        boundary = Polygon([f.p(x, y)[:2] for x, y in [(-1, w), (-1, -w), (1.8, -w), (1.8, w)]])
        for part in pieces(p.difference(boundary)):
            prism(part, 0, 13.04, STUCCO, key, LEAD)
        f.block(1.171, 0, 3.34, 1.861, w, 7.668, STUCCO)
        for j in [-0.25, 0.25] if w > 10 else [0]:
            upper(f.child(0, j * w), w / 2 if w > 10 else w, False, 4)
        f.block(0.92, 0, 0.02, 1.84, w, 0.227, LEAD)
        f.block(0.9, 0, 3.007, 2, w, 1.46, SOOT)
        f.block(1.761, 0, 0.203, 0.14, w, 2.835, COCOA)
        for j in range(round(w / 1.4)):
            span = w / round(w / 1.4)
            t = f.child(0, span * (j + 0.5) - w / 2)
            pane(t, 0.137, 0, 0.25, span, 2.86, GLAZING)
            t.block(0.026, -span * 0.5, 0.219, 0.21, 0.077, 2.841, SOOT)
            t.block(0.047, 0, 2.486, 0.136, span, 0.068, STEEL)
            t.block(0.797, 0, 0.236, 0.772, span - 0.132, 0.713, WALNUT)
            t.block(0.797, 0, 0.949, 0.843, span - 0.071, 0.052, OAK)
            t.block(1.415, 0, 1.754, 0.12, span - 0.14, 0.721, CLARET if j % 2 else SOOT)
            for r in range(6):
                t.block(1.332, 0, 1.859 + 0.089 * r, 0.032, span * 0.63 - 0.166 * (r % 3), 0.022, CREAM)
            t.block(0.933, 0, 2.935, 0.361, 0.339, 0.072, GLOW)
        if w < 10:
            for mid in (-0.204, 0.204):
                for j in range(10):
                    a, b = pi * j / 10, pi * (j + 1) / 10
                    f.rail(
                        (-0.114, mid + 0.217 * cos(a), 3.484 + 0.667 * sin(a)),
                        (-0.114, mid + 0.217 * cos(b), 3.484 + 0.667 * sin(b)),
                        0.087,
                        HONEY,
                    )
            f.block(-0.147, 0, 3.276, 0.331, w, 0.054, LEAD)
        else:
            for i in (-1, 1):
                g = f.child(0, w * 0.244 * i)
                g.block(-0.211, 0, 3.171, 0.362, w * 0.469, 1.156, CLARET)
                letters(g, "KFC", -0.427, 0, 3.432, 1.873, 0.64, LETTER, weight=0.225, serif=True)
                for j in (-1, 1):
                    g.block(-0.4, j * w * 0.185, 3.179, 0.055, 0.287, 1.126, OFFWHITE)
        return
    if way == STATION:
        prism(p, 0, h, CLAY, key, LEAD)
        f, w = next((f, w) for f, w in edges(p, key) if abs(f.a - 2.29) < 0.08)
        for j in range(7):
            t = f.child(0, w * ((j + 0.5) / 7 - 0.5))
            t.block(-0.062, 0, 0.224, 0.227, w / 7, 4.235, SOOT)
            pane(t, -0.211, 0, 0.322, w / 7 - 0.122, 2.686, WINDOW)
            t.block(-0.172, 0, 3.013, 0.362, w / 7 - 0.012, 0.941, INK)
            for z in (4.44, 7.39, 10.34, 13.29):
                t.block(-0.12, 0, z, 0.32, w / 7 - 0.492, 2.618, SOOT)
                pane(t, -0.286, 0, z + 0.076, w / 7 - 0.597, 2.457, WINDOW)
                for dz in (0.648, 1.285, 1.92):
                    t.block(-0.31, 0, z + dz, 0.097, 1.689, 0.052, LEAD)
                t.block(-0.303, 0, z + 0.057, 0.143, 0.054, 2.475, LEAD)
        for z in [4.062, 16.264, 16.65]:
            f.block(-0.161, 0, z, 0.619, w, 0.242, LEAD)
        return
    # Mercure. The short diagonal bay carries the same pediment as the long runs.
    prism(p, 0, h - 0.61, STOCK, key, LEAD)
    for f, w in edges(p, key):
        if f.a < 0:
            continue
        bays = 1 if w < 3 else 9 if w > 20 else 6
        width = w / bays
        for z, d, height in [
            (3.941, 0.292, 0.336),
            (4.367, 0.47, 0.119),
            (8.204, 0.184, 0.129),
            (11.428, 0.309, 0.146),
            (14.058, 0.398, 0.19),
            (14.272, 0.691, 0.208),
            (16.527, 0.393, 0.474),
        ]:
            f.block(-d * 0.45, 0, z, d, w + 0.114, height, DRESS)
        for j in range(bays):
            q = f.child(0, width * (j + 0.5) - w / 2)
            for z, hh in [(4.61, 2.652), (8.501, 2.084), (11.689, 1.768), (14.71, 1.51)]:
                ww = min(width * 0.622, 1.313)
                t = q.child(-0.272, 0, z=z)
                t.block(0.205, 0, 0, 0.159, ww + 0.23, hh + 0.103, SOOT)
                pane(t, 0.087, 0, 0.036, ww, hh - 0.063, WINDOW)
                for side in (-1, 1):
                    t.block(0.066, side * (ww + 0.096) * 0.5, -0.029, 0.258, 0.121, hh + 0.183, DRESS)
                    t.block(0.045, 0, side * hh * 0.47 + hh * 0.5, 0.205, ww + 0.351, 0.1, DRESS)
                t.block(0.055, 0, hh * 0.461, 0.091, ww, 0.049, OFFWHITE)
                t.block(-0.051, 0, -0.109, 0.369, ww + 0.438, 0.124, DRESS)
                if z < 5:
                    t.block(-0.129, 0, hh + 0.133, 0.526, ww + 0.532, 0.159, DRESS)
                    for s in (-1, 1):
                        t.rail(
                            (-0.304, s * (ww * 0.5 + 0.29), hh + 0.292),
                            (-0.304, 0, hh + 0.606),
                            0.101,
                            DRESS,
                        )
                        t.block(-0.163, s * (ww * 0.5 + 0.086), hh - 0.205, 0.264, 0.21, 0.36, DRESS)
            for a in range(8):
                q.block(-0.305, (a - 3.5) * width / 8, 13.971, 0.214, 0.119, 0.223, BUFF)
            q.block(-0.17, 0, 16.956, 0.511, width, 0.858, SLATE)
            q.block(-0.346, 0, 17.012, 0.231, 1.157, 0.779, DRESS)
            pane(q, -0.475, 0, 17.058, 0.96, 0.664, WINDOW)
            q.block(-0.316, 0, 17.779, 0.602, 1.39, 0.115, LEAD)
            entrance = bays == 9 and j in (2, 3)
            q.block(-0.066, 0, 0.216, 0.194, width, 3.186, SOOT)
            pane(q, -0.181, 0, 0.292, width - 0.118, 2.771, WINDOW)
            q.block(-0.183, 0, 0.218, 0.176, width, 0.392, SOOT if entrance else WALNUT)
            if entrance:
                q.block(-0.225, 0, 1.046, 0.086, 0.038, 0.771, BRASS)
            else:
                q.block(-0.229, 0, 1.77, 0.052, width, 0.053, MAPLE)
                q.block(-0.263, 0, 0.583, 0.164, width, 0.069, MAPLE)
                q.block(-0.207, 0, 0.557, 0.081, 0.051, 2.136, SOOT)
            q.block(-0.185, -width * 0.497, 0.215, 0.343, 0.127, 3.17, STEEL)
            q.block(-0.181, 0, 2.741, 0.298, width, 0.078, BRASS)
            q.block(-0.243, 0, 3.067, 0.552, width + 0.012, 0.803, DRESS if entrance else CLARET)
            if not entrance:
                q.face(
                    (-0.451, width / 2, 3.27),
                    (-0.847, width / 2, 2.83),
                    (-0.847, -width / 2, 2.83),
                    (-0.451, -width / 2, 3.27),
                    CLARET,
                )
                q.block(-0.832, 0, 2.685, 0.047, width, 0.173, CLARET)
                q.block(-0.844, 0, 2.711, 0.054, width, 0.03, BUFF)
        if bays == 9:
            letters(f, "MERCURE", -0.567, -2.68, 3.326, 3.004, 0.29, CLARET, weight=0.127)
            for y in (-3.898, -1.411):
                f.rail((-0.323, y, 4.659), (-1.827, y, 7.35), 0.044, BRASS)
                f.face(
                    (-1.811, y, 7.22),
                    (-1.139, y, 5.972),
                    (-1.18, y - 0.121, 4.728),
                    (-1.84, y - 0.21, 5.91),
                    CLARET,
                )
            letters(f, "GARFUNKELS", -0.547, 5.13, 3.368, 3.861, 0.312, LETTER, weight=0.146, serif=True)


def threshold(f):
    # Keep the shop additions on the building side of the walking line.
    for k, (y, w) in enumerate([(8.49, 6.19), (2.69, 5.39), (-2.75, 5.51), (-8.58, 6.14)]):
        t = f.child(0, y)
        for side in [-1, 1]:
            q = t.child(-0.176, side * (w / 2 - 0.206))
            q.block(0, 0, 0.264, 0.292, 0.207, 0.416, LEAD)
            q.block(0.007, 0, 0.681, 0.265, 0.176, 0.057, BUFF)
            # Grooves and outer leaf of each scrolled shop console.
            for j in range(3):
                q.block(-0.035, (j - 1) * 0.04, 0.757, 0.044, 0.017, 2.373, BUFF if k < 2 else SEA)
            for z in [1.39, 1.584]:
                q.block(-0.041, 0, z, 0.038, 0.124, 0.161, BRASS if k == 1 else SOOT)
                q.block(-0.064, 0, z + 0.103, 0.023, 0.046, 0.029, STEEL)
    # Pavement display at British Collections. Individually turned souvenirs
    # and small printed cards in two sloping racks below the window.
    for k in range(2):
        t = f.child(-0.245, 2.027, z=0.237 + k * 0.174)
        t.block(0, 0, 0, 0.235, 2.121, 0.143, MAPLE)
        t.block(-0.113, 0, 0.121, 0.027, 2.126, 0.045, SOOT)
        for j in range(18):
            q = t.child(-0.006, (j - 8.5) * 0.111)
            m = (RED, INK, PAPER, BRASS, JADE, CLARET)[(j * 7 + k) % 6]
            q.block(0, 0, 0.138, 0.062, 0.086, 0.155, m)
            q.block(-0.035, 0, 0.213, 0.018, 0.064, 0.042, OFFWHITE if m != PAPER else INK)
    # Window stickers, hand-written menu boards and brass clips.
    for y in [10.23, 7.015]:
        t = f.child(-0.059, y)
        t.block(0, 0, 1.039, 0.041, 0.675, 1.024, COCOA)
        for i in range(3):
            for j in (-1, 1):
                q = t.child(-0.041, j * 0.156, z=1.267 + 0.291 * i)
                q.disk(0, 0, 0, 0.126, CREAM, 16)
                q.disk(-0.007, 0, 0, 0.094, (HONEY, CLAY, JADE)[i], 14)
                for l in range(5):
                    q.disk(
                        -0.013,
                        0.048 * cos(l * 1.257),
                        0.048 * sin(l * 1.257),
                        0.032,
                        (RED, JADE, COCOA, BUFF, HONEY)[(l + j) % 5],
                        7,
                    )
        t.block(-0.012, 0, 1.087, 0.021, 0.454, 0.054, OFFWHITE)
        for s in (-1, 1):
            t.rail((0, s * 0.262, 2.049), (0, s * 0.262, 2.49), 0.011, SOOT)
    # Slim framed menu by Blank Street, against its plinth.
    t = f.child(-0.267, -9.851, -0.127)
    t.block(0, 0, 0.398, 0.045, 0.572, 0.804, JADE)
    t.disk(-0.028, 0, 1.014, 0.096, MINT, 16)
    letters(t, "COFFEE", -0.031, 0, 0.734, 0.423, 0.083, OFFWHITE)
    letters(t, "MATCHA", -0.031, 0, 0.583, 0.422, 0.067, MINT)
    for s in (-1, 1):
        t.block(0, s * 0.301, 0.23, 0.063, 0.035, 1.011, SOOT)
        t.rail((0.202, s * 0.301, 0.234), (0, s * 0.301, 1.216), 0.032, SOOT)
        t.block(0, 0, 0.814 + s * 0.416, 0.059, 0.644, 0.036, SOOT)
    # Tile strip and the menu above the open service counter.
    t = f.child(-0.104, -3.209)
    for j in [-1, 0, 1]:
        u = t.child(0, j * 1.256)
        u.block(0, 0, 2.167, 0.067, 1.239, 0.483, SOOT)
        u.block(-0.036, 0, 2.194, 0.026, 1.17, 0.427, CREAM)
        # Illustrative menu and a plated dish. The lettering is geometry, like the fascias.
        u.disk(-0.061, 0.316, 2.408, 0.184, MAPLE, 24)
        u.disk(-0.064, 0.316, 2.408, 0.172, OFFWHITE, 24)
        u.disk(-0.068, 0.316, 2.408, 0.141, BUFF, 24)
        for i in range(31):
            a = i * 2.4 + j
            r = 0.021 * (i + 1) ** 0.5
            color = (
                (HONEY, COCOA, JADE, CLAY, COCOA),
                (CLAY, COCOA, CLAY, RED, BUFF),
                (RED, MINT, JADE, CREAM, JADE),
            )[j]
            u.disk(
                -0.073 - 0.0015 * i,
                0.316 + r * cos(a),
                2.408 + r * sin(a),
                0.02 + 0.013 * (i % 3),
                color[(i * 7) % 5],
                8,
            )
        menu = (
            ("FALAFEL", "CHICKPEA WRAP", "HALLOUMI", "MIXED MEZZE"),
            ("GRILL", "LAMB SHAWARMA", "CHICKEN SHISH", "KOFTA WRAP"),
            ("SALADS", "TABBOULEH", "FATTOUSH", "GREEK SALAD"),
        )[j]
        letters(u, menu[0], -0.057, -0.214, 2.511, len(menu[0]) * 0.069, 0.071, CLARET, weight=0.13)
        u.block(-0.057, -0.214, 2.484, 0.006, 0.575, 0.008, MAPLE)
        for i, text in enumerate(menu[1:]):
            letters(
                u, text, -0.058, -0.214, 2.409 - i * 0.078, len(text) * 0.039, 0.045, SOOT, weight=0.138
            )
    # The takeaway has a different texture and use at every height.
    for j in range(24):
        y = (j - 11.5) * 0.155
        t.block(1.119, y, 0.328, 0.212, 0.144, 0.767, SEA if j % 3 else JADE)
    t.block(0.886, 1.491, 0.245, 0.779, 0.541, 0.853, JADE)
    t.block(0.886, 1.491, 1.098, 0.811, 0.56, 0.024, STEEL)
    for x in [0.616, 0.914]:
        for j in range(3):
            q = t.child(x, 1.66 - j * 0.163, z=1.122)
            q.lathe(
                0,
                0,
                [(0, 0.057), (0.152, 0.057), (0.181, 0.027), (0.217, 0.027)],
                (RED, PAPER, HONEY)[j],
                10,
            )
            q.lathe(0, 0, [(0.216, 0.023), (0.251, 0.008)], SOOT, 9)
