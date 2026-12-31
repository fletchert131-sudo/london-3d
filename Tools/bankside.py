"""The western portion of Bankside Yards, modelled at the close of 2026.

© OpenStreetMap contributors, ODbL 1.0. Opus way 964724670 was still
tagged construction. The two crowns and the lobby are inferred from photos.
"""

import json
from itertools import pairwise
from math import atan2, cos, hypot, pi, sin
from random import Random

import mesh
import shapely as sh
from bridges import tube
from fulham import Frame

from riverside import crown

OPUS, ARBOR = 65077, 65078
ARBOR_WAY = 742635807
# The eleven mapped vertices resolve onto a repeating 2.56 m façade module.
OPUS_PLAN = [
    (-1364.58, -211.05),
    (-1365.32, -234.09),
    (-1360.19, -234.26),
    (-1357.62, -234.34),
    (-1357.79, -239.45),
    (-1339.85, -240.02),
    (-1339.11, -216.98),
    (-1341.69, -216.90),
    (-1341.36, -206.67),
    (-1359.29, -206.10),
    (-1359.45, -211.22),
]
O = Frame(*OPUS_PLAN[1], -0.03198, OPUS)
A = Frame(-1365.8, -253.34, -0.01616, ARBOR)
HEIGHT = 162.9
GRC, STONE, IVORY, WHITE = 222, 212, 203, 222
IRON, CHARCOAL, BLACK, ZINC, STEEL = 204, 228, 205, 229, 227
SHADOW, LEAD, BLACKENED, BRONZE, WOOD = 178, 221, 202, 186, 208
GREEN, BRICK, SOIL = 194, 196, 47
LAMP, WARM, RED = 193, 187, 219
MIRROR, SPANDREL, HOME, OFFICE, LOBBY, SHOP = 191, 188, 207, 165, 164, 231
CAMERAS = [
    ("South Bank from Blackfriars", (-1453, 68, 43), (-1353, -240, 70), 43),
    ("From the railway", (-1086, -258, 101), (-1352, -233, 76), 43),
    ("Opus crown", (-1412, -279, 184), (-1352, -222, 146), 36),
    ("Stepped shoulder", (-1288, -163, 120), (-1350, -216, 112), 45),
    ("The Gallery", (-1371, -173, 81), (-1351, -210, 73), 40),
    ("River approach", (-1344.64, -172.67, 2.18), (-1350, -209, 10.8), 53),
    ("Arbor north entrance", (-1351, -196, 1.78), (-1351, -207, 3.96), 50),
    ("Arbor from the junction", (-1390.34, -327.77, 3.05), (-1356, -294, 21.763), 69),
    ("The urban room", (-1372.03, -298.3, 2.029), (-1359.43, -292.6, 6.292), 59),
    ("Arbor loggias", (-1374.73, -346.11, 57.19), (-1351.56, -310.61, 47.58), 49),
    ("Railway arches", (-1337.04, -322.47, 2.34), (-1334.34, -310.2, 5.13), 53),
    ("River skyline", (-1256, 199, 73), (-1350, -245, 67), 32),
]


def facades(loop, key):
    for a, b in pairwise([*loop, loop[0]]):
        x, y = a
        u, v = b
        yield (
            Frame((x + u) / 2, (y + v) / 2, atan2(v - y, u - x), key),
            hypot(u - x, v - y),
        )


def world(f, points):
    return [f.p(*p, 0)[:2] for p in points]


def deck(poly, z, t, m, key, top=None):
    for p in sh.get_parts(poly):
        if p.geom_type != "Polygon" or p.area < 0.001:
            continue
        lo = mesh.plan(p, z)
        hi = mesh.plan(p, z + t)
        for a, b in zip(lo, hi):
            mesh.shell(a, b, m, key)
        mesh.cap(lo, m, key)
        mesh.cap(hi, top or m, key)


def plant(f, x, y, z, w, h, rng):
    f.b(x, y, z, w, 0.587, 0.469, IRON)
    f.flat(x, y, z + 0.473, w - 0.104, 0.466, SOIL)
    for i in range(round(w * 2)):
        a = f.at(x + w * ((i + 0.5) / round(w * 2) - 0.5), y, i * 2.4)
        v = h * rng.uniform(0.6, 1)
        for j in range(5):
            g = a.at(0, 0, j * 2.45)
            g.plate(
                (-0.077, 0, z + 0.417),
                (0.141, 0, z + 0.423),
                (0.273, 0.201, z + 0.316 + v),
                (0.051, 0.153, z + 0.557 + v),
                41,
            )


def rails(f, x, y, z, w, n):
    f.b(x, y, z + 1.088, w, 0.073, 0.058, STEEL)
    for i in range(n + 1):
        f.b(x + (i / n - 0.5) * w, y, z, 0.042, 0.053, 1.093, CHARCOAL)
    for i in range(n):
        f.wall(
            x + w * ((i + 0.5) / n - 0.5),
            y + 0.026,
            z + 0.155,
            w / n - 0.065,
            0.641,
            SPANDREL,
        )
        f.wall(
            x + w * ((i + 0.5) / n - 0.5),
            y + 0.026,
            z + 0.785,
            w / n - 0.065,
            0.051,
            STEEL,
        )


def condenser(f, x, y, z, w, d):
    f.b(x, y, z, w, d, 0.877, ZINC)
    for s in (-1, 1):
        q = f.at(x, y + s * (d * 0.5), 0 if s == -1 else pi)
        q.wall(0, -0.019, z + 0.102, w - 0.284, 0.638, BLACK)
        for i in range(6):
            q.wall(0, -0.027, z + 0.163 + i * 0.099, w - 0.235, 0.031, STEEL)
    n = max(1, round(w / d))
    for i in range(n):
        a = x + w * ((i + 0.5) / n - 0.5)
        r = min(w / n, d) * 0.352
        tube(f, a, y, z + 0.871, r, 0.111, CHARCOAL, 10)
        tube(f, a, y, z + 0.981, r * 0.239, 0.063, STEEL, 7)
        for k in range(5):
            q = f.at(a, y, k * pi / 5)
            q.flat(0, 0, z + 1.001, r * 1.911, 0.042, IRON)


def entrance(f, w, name):
    # Deep bronze-lined reveal, pair of portals and a subdued header.
    f.b(0, 0.272, 0.082, w - 0.041, 0.686, 4.187, BLACK)
    f.b(0, -0.192, 4.409, w, 0.93, 0.235, CHARCOAL)
    f.flat(0, -0.377, 4.399, w - 0.417, 0.46, WARM)
    f.b(0, -0.319, 3.853, w - 0.045, 0.406, 0.594, BLACK)
    f.sign(name, 0, -0.543, 4.036, w * 0.508, 0.269, WHITE, 0.132)
    for s in (-1, 1):
        f.b(s * (w * 0.5 - 0.131), -0.206, 0.129, 0.306, 0.837, 4.418, BRONZE)
        f.b(s * (w * 0.5 - 0.131), -0.639, 0.203, 0.227, 0.036, 4.138, IRON)
    f.b(0, -0.463, 0.039, w + 0.53, 1.39, 0.127, STONE)
    n = round(w / 2.36)
    d = (w - 0.617) / n
    for j in range(n):
        q = f.at(d * (j + 0.5 - n / 2), 0)
        q.wall(0, -0.157, 0.179, d, 3.744, SHOP if j == 1 else LOBBY)
        for x in (-d * 0.5, 0, d * 0.5 - 0.044):
            q.b(x, -0.209, 0.15, 0.051, 0.081, 3.737, BRONZE)
        for h in (0.232, 2.919, 3.787):
            q.b(0, -0.219, h, d, 0.077, 0.069, BRONZE)
        for s in (-1, 1):
            q.b(s * 0.131, -0.387, 0.78, 0.042, 0.048, 1.156, STEEL)
            for z in (0.792, 1.897):
                q.b(s * 0.131, -0.305, z, 0.036, 0.163, 0.043, STEEL)
        for z in (1.116, 1.414):
            q.wall(0, -0.268, z, d - 0.061, 0.022, IVORY)


def opus_grid():
    # G, 1, 2, the homes on 3–22, the 23rd floor terrace, then the two
    # upper apartment groups. The wet-room and lift layouts are not modelled.
    heights = [0.079, 4.872, 8.179, 11.557]
    for i in range(3, 50):
        heights.append(
            heights[-1]
            + (3.098 if i < 23 else 4.254 if i == 23 else 3.052 if i < 41 else 3.059)
        )
    return heights


def opus_parts():
    # The unobstructed north terrace, east shoulder and roof plant form three
    # distinct steps. The two upper outlines are estimates from the drone stills.
    lower = [p for i, p in enumerate(OPUS_PLAN) if i != 2]
    middle = world(
        O,
        [
            (0, 0),
            (7.704, 0),
            (7.698, -5.116),
            (25.647, -5.113),
            (25.65, 17.939),
            (23.068, 17.937),
            (23.068, 23.048),
            (0, 23.052),
        ],
    )
    upper = world(O, [(0, 5.127), (17.946, 5.127), (17.946, 23.043), (0, 23.043)])
    return lower, middle, upper


def opus_face(f, w, lo, hi, z, seed):
    n = round(w / 2.564)
    step = w / n
    rng = Random(711 + seed * 310)
    base = z[lo]
    cap = z[hi]
    # Full-height dark gaskets continue across the offset two-storey frames.
    for i in range(n + 1):
        u = (i - n / 2) * step
        pier = i in (0, n) or (i * 11 + seed) % 7 in (0, 1, 3, 6)
        if i in (0, n) or pier:
            f.b(
                u,
                -0.128,
                base,
                0.271 if i in (0, n) else 0.224,
                0.303,
                cap - base,
                IVORY if i % 4 else GRC,
            )
            f.wall(u, -0.293, base, 0.104, cap - base, WHITE)
        else:
            f.b(u, -0.061, base, 0.11, 0.136, cap - base, CHARCOAL)
    for i in range(n):
        u = step * (i + 0.5 - n * 0.5)
        skyline = (i + 2 * seed) % 7
        for k in range(lo, hi):
            floor = z[k]
            h = z[k + 1] - floor
            colour = rng.random()
            glass = HOME if colour < 0.39 else MIRROR if colour < 0.88 else SPANDREL
            if k in (11, 23, 41, 45) and i % 4 in (1, 2):
                glass = 235
            # Jamb returns, transoms and small shadows come from actual geometry.
            f.wall(u, 0, floor, step, h, glass)
            transom = 0.23 if k < 41 else 0.161
            width = step - 0.059
            heavy = (k + skyline) % 2 == 1 or skyline in (1, 5)
            f.wall(u, -0.014, floor, width, transom + 0.079, CHARCOAL)
            f.wall(u, -0.023, floor + h - 0.128, width, 0.128, IRON)
            if heavy:
                # Ends and the rear lie behind the vertical jambs. Keep the
                # soffit, drip and top, avoiding six hidden faces on every bar.
                f.wall(u, -0.18, floor - 0.082, width, 0.211, GRC)
                for level in (floor - 0.082, floor + 0.129):
                    f.flat(u, -0.089, level, width, 0.182, GRC)
            if skyline in (0, 2, 3, 6):
                x = u + 0.37 * (1 if i % 2 else -1)
                f.wall(x, -0.061, floor + 0.04, 0.071, h - 0.056, BLACK)
                f.wall(x + 0.022, -0.067, floor + 0.04, 0.022, h - 0.056, ZINC)
            if skyline in (1, 4) and k % 3 != 1:
                f.wall(u, -0.046, floor + 0.184, width, 0.174, BLACK)
            if k in (23, 40, 48):
                f.wall(u, -0.109, floor + 0.971, width, 0.032, STEEL)
                f.wall(u, -0.088, floor + 0.079, width, 0.445, SPANDREL)
            if colour > 0.927:
                f.wall(u - 0.094, -0.043, floor + 0.34, 0.682, h - 0.588, ZINC)
                f.wall(u + 0.28, -0.062, floor + 0.344, 0.043, h - 0.582, BLACK)
    f.b(0, -0.069, cap - 0.131, w + 0.101, 0.231, 0.226, IVORY)


def opus_crown(tier, z):
    top = z[50]
    # Perforated plant screen between seven pale fins on each main face.
    deck(sh.Polygon(tier), top - 0.163, 0.271, CHARCOAL, OPUS, LEAD)
    for g, w in facades(tier, OPUS):
        h = HEIGHT - top
        g.wall(0, 0, top, w, h - 0.113, ZINC)
        for j in range(31):
            g.wall(0, -0.042, top + 0.167 + j * (h - 0.496) / 30, w, 0.062, STEEL)
        for i in range(8):
            g.b(w * (i / 7 - 0.5), -0.106, top, 0.258, 0.289, h - 0.104, GRC)
        g.b(0, -0.051, HEIGHT - 0.327, w + 0.417, 0.561, 0.193, WHITE)
        g.b(0, 0.037, HEIGHT - 0.149, w + 0.514, 0.78, 0.149, LEAD)
        g.b(-w * 0.5, 0.03, HEIGHT - 0.20, 0.183, 0.172, 0.192, RED)
    for x in (3.333, 9.023, 14.341):
        for y in (8.271, 18.774):
            condenser(O, x, y, top + 0.108, 4.303, 2.573)
    O.b(8.85, 13.162, top + 0.063, 10.62, 5.449, 3.186, STEEL)
    O.b(8.85, 13.162, top + 3.217, 10.901, 5.759, 0.194, IRON)
    for x in (2.27, 15.33):
        O.b(x, 13.482, top + 0.08, 1.071, 6.718, 1.717, LEAD)
    for j in range(5):
        O.b(8.84, 11.331 + j * 0.919, top + 3.401, 9.841, 0.303, 0.146, STEEL)
    for s in (-1, 1):
        y = 14.02 + s * 7.817
        O.b(8.897, y, top + 0.619, 15.716, 0.124, 0.205, IRON)
        for i in range(5):
            O.b(1.59 + i * 3.704, y, top + 0.102, 0.144, 0.157, 0.573, STEEL)


def opus():
    z = opus_grid()
    lower, middle, upper = opus_parts()
    for i, (ring, lo, hi) in enumerate(
        ((lower, 3, 23), (middle, 23, 41), (upper, 41, 50))
    ):
        deck(sh.Polygon(ring), z[lo] - 0.107, 0.132, IRON, OPUS, LEAD)
        for j, (g, w) in enumerate(facades(ring, OPUS)):
            opus_face(g, w, lo, hi, z, j + 25 * i)
    # Space between the stepped upper prisms. Open terrace, side guards,
    # provision for roof equipment. Never plug the whole shoulder with a box.
    for a, cut, z0 in ((lower, middle, z[23]), (middle, upper, z[41])):
        deck(
            sh.Polygon(a).difference(sh.Polygon(cut).buffer(0.036)),
            z0 - 0.108,
            0.187,
            GRC,
            OPUS,
            STONE,
        )
    y = 28.17
    rails(O, 14.098, y - 0.213, z[23], 17.805, 11)
    for s in (-1, 1):
        rails(O.at(14.103 + s * 8.745, y - 2.611, pi / 2), 0, 0, z[23], 4.511, 3)
    for x in (7.761, 15.812, 20.223):
        plant(O, x, 27.468, z[23] + 0.073, 3.406, 0.663, Random(int(x * 132)))
    for x in (10.655, 13.802, 17.272):
        O.b(x, 25.064, z[23] + 0.078, 1.916, 0.546, 0.369, IRON)
        O.b(x, 25.064, z[23] + 0.415, 1.979, 0.593, 0.111, WOOD)
    for g, x, y, w in (
        (O, 16.531, -4.945, 17.761),
        (O.at(25.471, 6.35, pi / 2), 0, 0, 22.445),
        (O.at(20.509, 22.851, pi), 0, 0, 4.827),
    ):
        rails(g, x, y, z[41] + 0.059, w, round(w / 1.638))
    for x in (11.032, 17.132, 22.003):
        condenser(O, x, -2.34, z[41] + 0.094, 3.612, 2.138)
    for y in (3.743, 9.861, 15.701):
        condenser(O, 21.39, y, z[41] + 0.094, 4.753, 2.421)
    opus_crown(upper, z)
    # North entrance and three-level dark bronze podium with pale stone portals.
    for i, (g, w) in enumerate(facades(lower, OPUS)):
        n = round(w / 2.563)
        g.wall(0, 0, 0.072, w, z[3] - 0.064, MIRROR)
        g.b(0, -0.099, 0.024, w, 0.241, 0.334, CHARCOAL)
        for j in range(n + 1):
            x = w * (j / n - 0.5)
            g.b(x, -0.081, 0.099, 0.136, 0.212, z[3] - 0.099, CHARCOAL)
            if j % 2 == 0 or j == n:
                g.b(x, -0.213, 0.103, 0.299, 0.479, z[3] - 0.111, GRC)
                g.wall(x, -0.459, 0.126, 0.137, z[3] - 0.147, IVORY)
        for z0 in z[1:4]:
            g.b(0, -0.156, z0 - 0.162, w, 0.326, 0.274, IRON)
            g.b(0, -0.292, z0 - 0.11, w, 0.142, 0.085, BRONZE)
        if i == 7:
            entrance(g.at(0, -0.513), 8.224, "OPUS")
            g.b(0, -1.37, 4.517, 9.884, 2.803, 0.257, BRONZE)
            for x in (-4.219, -3.218, -2.221, -1.222, 0, 1.222, 2.221, 3.218, 4.219):
                g.b(x, -1.512, 4.437, 0.042, 2.516, 0.096, WARM)
        if i == 0:
            entrance(g.at(3.87, -0.508), 5.676, "OPUS")


def arbor_ring():
    source = json.loads((mesh.root / "Model/horizon.json").read_bytes())
    (r,), height = next(
        (p, z) for uid, p, z, *_ in source["buildings"] if uid == ARBOR_WAY
    )
    if len(r) != 4 or height != 80.0:
        raise ValueError("Recheck the Arbor quadrilateral and upper datum.")
    return [r[3], r[2], r[1], r[0]]


def arbor_panel(g, x0, x1, z0, z1, top0, top1, mat):
    g.plate((x0, 0, z0), (x1, 0, z1), (x1, 0, top1), (x0, 0, top0), mat)


def arbor_stack(g, w, side, n, base, top):
    # The typical frame uses 6 metre bays and the façade rhythm halves that
    # pitch. Horizontal frames alternate in projection between stacked panels.
    h = 3.961
    f4 = 15.97
    f18 = f4 + 14 * h
    d = w / n
    east = side == 1

    def interp(t, x):
        return t[0] + (t[1] - t[0]) * x / n

    g.bar((-w * 0.5, -0.132, base[0]), (w * 0.5, -0.132, base[1]), 0.17, IRON)
    g.bar(
        (-w * 0.5, -0.121, top[0] - 0.08),
        (w * 0.5, -0.121, top[1] - 0.08),
        0.145,
        CHARCOAL,
    )
    for j in range(n):
        x0 = -w * 0.5 + j * d
        x1 = x0 + d
        u = (x0 + x1) / 2
        a, c = interp(base, j), interp(base, j + 1)
        r, s = interp(top, j), interp(top, j + 1)
        service = east and 9 <= j < 17
        if service:
            # Offset service core toward the north, with two narrow stair reeds.
            arbor_panel(g.at(0, -0.102), x0, x1, 0.088, 0.088, r, s, ZINC)
            if j in (9, 16):
                x = x0 if j == 9 else x1
                g.plate(
                    (x, -0.103, 0.079),
                    (x, 2.384, 0.079),
                    (x, 2.384, 11.754),
                    (x, -0.103, 11.754),
                    CHARCOAL,
                )
            for off in (-0.816, 0, 0.816):
                g.wall(u + off, -0.131, 0.137, 0.018, r - 0.665, CHARCOAL)
            for floor in range(19):
                z = 0.185 + floor * h
                g.wall(u, -0.161, z, d, 0.046, IRON)
                if j in (11, 14):
                    g.wall(u, -0.19, z + 0.309, 1.995, 3.209, BLACK)
                    g.wall(u, -0.202, z + 0.488, 1.736, 2.857, OFFICE)
                    g.wall(u, -0.215, z + 0.478, 0.07, 2.876, STEEL)
                    g.wall(u, -0.227, z + 0.368, 1.938, 0.068, BRONZE)
            continue
        arbor_panel(g, x0, x1, a, c, f4, f4, MIRROR)
        q = g.at(0, -0.079)
        arbor_panel(q, x0, x1, a - 0.015, c - 0.015, a + 0.31, c + 0.31, BLACK)
        for i in range(4, 19):
            z = f4 + (i - 4) * h
            recessed = (
                side in (0, 2) and n // 2 <= j < n // 2 + 3 and i % 2 == 0 and i <= 16
            )
            if recessed:
                continue
            # The first floors over the street and upper meeting space read as one
            # uninterrupted room. Other floors have a baffle behind the spandrel.
            high = (f4 + (i - 3) * h) if i < 18 else min(r, s) - 0.396
            m = OFFICE if (j + 3 * i + side) % 7 < 4 else MIRROR
            if i == 18:
                m = LOBBY
            g.wall(u, 0, z, d, high - z, m)
            g.wall(u, -0.032, z + 0.041, d, 0.513 if i != 18 else 0.24, SPANDREL)
            g.wall(u, -0.049, z + 0.01, d, 0.147, CHARCOAL)
            g.wall(u, -0.059, z + 0.784, d, 0.035, IRON)
            if i == 18:
                arbor_panel(g, x0, x1, high - 0.003, high - 0.003, r, s, BLACK)
                if side == 1:
                    for y in range(9):
                        g.wall(u, -0.111, z + 1.123 + y * 0.338, d, 0.148, IRON)
        # Anodised stick profiles in front of the double glazing.
        g.b(x0, -0.102, a, 0.101, 0.239, r - a, BLACK)
        g.wall(x0, -0.233, a, 0.047, r - a, IRON)
        g.wall(u, -0.042, (a + c) * 0.5, 0.039, (r + s - a - c) * 0.5, CHARCOAL)
    g.b(w * 0.5, -0.094, base[1], 0.111, 0.228, top[1] - base[1], BLACK)
    for i in range(4, 19):
        z = f4 + (i - 4) * h
        g.b(0, -0.091, z - 0.083, w + 0.047, 0.247, 0.18 if i % 2 else 0.262, CHARCOAL)
        g.wall(0, -0.219, z - 0.005, w, 0.046, STEEL)
        if side in (0, 2) and i % 2 == 0 and i <= 16:
            balcony(g.at((n // 2 + 1.5) * d - w * 0.5, 0), 3 * d, z, h, i)
    if side in (0, 3):
        for j in range(n // 2):
            # Additional narrow openings sit at the uppermost corner.
            if j >= 2:
                break
            x = (j + 0.5) * d - w * 0.5
            y = f18 + 3.055
            g.wall(x, -0.082, y, d - 0.172, 1.471, BLACK)
            for u in (-1, 1):
                g.wall(x + u * 0.588, -0.122, y + 0.176, 0.923, 0.893, STEEL)


def balcony(g, w, z, h, i):
    g.b(0, 1.405, z + 0.027, w, 2.832, 0.182, LEAD)
    g.b(0, 1.366, z + h - 0.241, w, 2.731, 0.174, WOOD)
    g.wall(0, 2.718, z + 0.155, w, h - 0.323, MIRROR)
    for side in (-1, 1):
        g.at(side * w * 0.5, 1.361, pi * 0.5).wall(
            0, 0, z + 0.089, 2.776, h - 0.156, IRON
        )
    for j in range(6):
        x = (j - 2.5) * w / 6
        g.b(x, 2.681, z + 0.145, 0.046, 0.067, h - 0.277, BRONZE)
        g.flat(x, 1.081, z + h - 0.254, 0.192, 0.152, LAMP)
    for j in range(1, 3):
        g.b((j / 3 - 0.5) * w, -0.044, z + 0.017, 0.107, 0.17, h, CHARCOAL)
    rails(g, 0, 0.161, z + 0.177, w - 0.063, 6)
    plant(
        g, (-1 if i % 4 else 1) * w * 0.303, 1.003, z + 0.201, 2.769, 0.582, Random(i)
    )
    g.b(0, 1.522, z + 0.205, 2.011, 0.579, 0.373, CHARCOAL)
    g.b(0, 1.522, z + 0.549, 2.118, 0.654, 0.098, WOOD)


def undercroft(r):
    # A continuous dark ceiling follows the angled outer fascia.
    b = [14.061, 11.61, 11.61, 14.061]
    for i in (1, 2):
        mesh.tri(*[(*r[j], b[j]) for j in (0, i, i + 1)], CHARCOAL, ARBOR)
    # High brick-arch side columns passing to the first complete office plate.
    for u in (1.359, 26.269):
        h = 13.96 if u < 10 else 11.709
        for y in (
            (-5.189, -17.237, -29.355, -45.82)
            if u < 10
            else (-5.19, -22.2, -40.56, -62.914)
        ):
            A.b(u, y, 0.031, 0.719, 0.775, h + 0.068, CHARCOAL)
            for s in (-1, 1):
                A.b(u + s * 0.362, y, 0.157, 0.087, 0.901, h - 0.098, IRON)
            A.b(u, y, 0.059, 0.931, 0.967, 0.205, BLACK)
            A.b(u, y, h - 0.543, 0.983, 1.223, 0.644, BLACK)
    # Illuminated square soffits, arranged in the slightly tilted steel frame.
    for j in range(14):
        x = 1.268 + j * 1.918
        z = 14.061 - 0.0888 * x
        y = -47.12 - 0.72 * x
        A.b(x, y * 0.5 + 0.177, z - 0.278, 0.196, -y - 0.407, 0.319, CHARCOAL)
        if x > 11.5:
            continue
        for i in range(19):
            a = -8.983 - i * 1.936
            A.flat(x + 0.959, a, z - 0.142, 1.733, 1.761, WARM if (j + i) % 7 else LAMP)
            A.b(x + 0.959, a - 0.948, z - 0.244, 1.822, 0.11, 0.145, BLACK)
    for y in (-7.251, -21.231, -32.794, -43.714):
        A.bar((0.213, y, 13.709), (27.143, y, 11.315), 0.407, CHARCOAL)
    # Rear riser backs onto the railway. Leave a clear arcade on the street.
    p = A.outline(
        [(13.847, -41.739), (26.159, -51.128), (26.35, -2.515), (13.847, -2.428)]
    )
    deck(p, 0.083, 11.579, LOBBY, ARBOR, IRON)
    for g, w in facades(list(p.exterior.coords)[:-1], ARBOR):
        for i in range(round(w / 1.679)):
            g.b(
                -w * 0.5 + w * i / round(w / 1.679),
                -0.108,
                0.092,
                0.067,
                0.184,
                11.62,
                BRONZE,
            )
        for z in (1.076, 1.431, 4.313, 8.066, 11.418):
            g.b(0, -0.081, z, w, 0.139, 0.108, IRON)
    # Timber entrance portal, slim signage and an external escalator pair.
    q = A.at(13.822, -26.209, -pi / 2)
    entrance(q, 7.091, "ARBOR")
    for x in (-4.102, 4.102):
        q.b(x, -0.222, 0.099, 0.291, 0.533, 11.624, BLACK)
        q.wall(x, -0.498, 0.146, 0.078, 11.564, BRONZE)
    for x in (6.751, 8.373):
        for j in range(28):
            A.b(x, -7.216 - j * 0.299, 0.128 + j * 0.177, 1.342, 0.299, 0.18, IRON)
            A.flat(x, -7.105 - j * 0.299, 0.313 + j * 0.177, 1.263, 0.048, STEEL)
        for s in (-1, 1):
            g = A.at(x + 0.721 * s, 0, pi * 0.5)
            g.plate(
                (-7.118, 0, 0.166),
                (-15.669, 0, 5.069),
                (-15.669, 0, 6.162),
                (-7.118, 0, 1.269),
                SPANDREL,
            )
            g.bar((-7.118, 0, 1.269), (-15.669, 0, 6.162), 0.104, BLACK)
    A.b(12.116, -17.391, 4.697, 12.927, 3.556, 0.538, CHARCOAL)
    A.b(12.117, -17.391, 5.193, 12.964, 3.617, 0.14, STONE)
    rails(A, 12.079, -19.157, 5.321, 12.894, 8)
    for x in (6.146, 9.191):
        A.b(x, -17.964, 0.098, 0.229, 0.238, 4.642, BLACK)
    # Slatted timber seats and low grasses frame the route, below the columns.
    for y in (-11.08, -21.84, -36.644, -40.98):
        g = A.at(2.225, y, pi / 2)
        plant(g, 0, 0, 0.103, 3.834, 0.709, Random(int(-y * 8)))
        for k in range(6):
            g.b(0, -0.428 - 0.09 * k, 0.494, 2.994, 0.069, 0.149, WOOD)
        for x in (-1.127, 1.127):
            g.b(x, -0.641, 0.097, 0.163, 0.53, 0.456, IRON)


def arbor():
    r = arbor_ring()
    undercroft(r)
    heights = [80.0, 80.0, 76.03, 76.03]
    base = [14.061, 11.61, 11.61, 14.061]
    for i, (g, w) in enumerate(facades(r, ARBOR)):
        j = (i + 1) % 4
        arbor_stack(
            g, w, i, [11, 22, 9, 16][i], (base[i], base[j]), (heights[i], heights[j])
        )
    deck(sh.Polygon(r).buffer(-0.064), 75.653, 0.265, CHARCOAL, ARBOR, LEAD)
    A.b(13.63, -20.862, 75.912, 17.791, 29.911, 2.256, ZINC)
    for i in range(15):
        A.b(13.624, -6.827 - 1.959 * i, 78.131, 17.879, 0.174, 0.177, IRON)
    for x in (3.513, 10.191, 16.735, 22.219):
        for y in (-39.154, -44.231):
            condenser(A, x, y, 75.919, 4.159, 3.462)
    for i in range(2):
        g = A.at(18.134 + i * 4.416, -51.811)
        g.b(0, 0, 75.867, 3.863, 8.754, 2.026, LEAD)
        for j in range(5):
            g.b(0, 3.641 - j * 1.81, 77.875, 3.651, 0.208, 0.182, STEEL)
    A.b(13.43, -31.41, 78.294, 7.384, 3.094, 0.991, STEEL)
    A.b(14.02, -31.896, 79.239, 16.78, 0.274, 0.279, CHARCOAL)


def arch(g, length, n):
    r = length * 0.385
    spring = 3.028
    for s in (-1, 1):
        d = length * 0.5 - r
        x = s * (r + d * 0.5)
        g.b(x, 0.234, -0.062, d, 0.579, 8.911, BRICK)
        g.b(x, 0.186, 0.053, d + 0.021, 0.72, 0.51, IRON)
        g.b(x, 0.184, spring - 0.098, d + 0.091, 0.754, 0.182, STONE)
    g.b(0, 0.28, 8.76, length, 0.843, 0.291, STONE)
    g.b(0, 0.312, 8.978, length, 0.946, 0.151, CHARCOAL)
    for i in range(16):
        a, b = i * pi / 16, (i + 1) * pi / 16
        x0, x1 = r * cos(a), r * cos(b)
        z0, z1 = spring + r * sin(a), spring + r * sin(b)
        g.plate(
            (x0, -0.062, z0),
            (x1, -0.062, z1),
            (x1, -0.062, 8.84),
            (x0, -0.062, 8.84),
            BRICK,
        )
        g.plate(
            (x0, -0.064, z0),
            (x1, -0.064, z1),
            (x1, 1.681, z1),
            (x0, 1.681, z0),
            BLACKENED,
        )
        u = r + 0.348
        g.plate(
            (x0, -0.106, z0),
            (x1, -0.106, z1),
            (u * cos(b), -0.106, spring + u * sin(b)),
            (u * cos(a), -0.106, spring + u * sin(a)),
            199 if i % 4 else 200,
        )
        g.plate(
            (x0, 1.689, 0.056),
            (x1, 1.689, 0.056),
            (x1, 1.689, z1),
            (x0, 1.689, z0),
            MIRROR if n % 4 in (1, 2) else IRON,
        )
        if i % 2 == 1:
            g.wall(x0, 1.61, 0.087, 0.082, z0 - 0.03, BLACK)
    for s in (-1, 1):
        g.at(s * r, 0.811, pi / 2).wall(0, 0, 0.035, 1.793, 3.038, BLACKENED)
    g.b(0, 1.599, spring, 2 * r, 0.101, 0.123, BLACK)
    g.b(0, 1.603, 2.088, 2 * r, 0.106, 0.037, ZINC)
    for i in range(6):
        x = length * ((i + 0.5) / 6 - 0.5)
        g.b(x, 0.297, 9.011, 0.049, 0.047, 1.142, CHARCOAL)
    for z in (9.627, 10.093):
        g.b(0, 0.275, z, length, 0.065, 0.069, CHARCOAL)
    if n % 3 == 0:
        g.b(0, 1.254, spring - 0.169, 1.041, 0.175, 0.139, WARM)


def railway():
    # Trace the curve of the active Thameslink tracks. The span count refers
    # to the overall Yards scheme. The 14 portal openings are estimates here.
    def points(i):
        t = i / 14
        y = -188.57 - 132.994 * t
        x = -1324.012 - 11.102 * t - 3.54 * sin(t * pi)
        return (x, y), (x + 24.022 + 5.981 * t, y)

    for i in range(14):
        (x0, y0), (X0, _) = points(i)
        (x1, y1), (X1, _) = points(i + 1)
        for k, (a, b) in enumerate((((x0, y0), (x1, y1)), ((X1, y1), (X0, y0)))):
            g = Frame(
                (a[0] + b[0]) / 2, (y0 + y1) / 2, atan2(b[1] - a[1], b[0] - a[0]), ARBOR
            )
            w = hypot(a[0] - b[0], a[1] - b[1])
            arch(g, w, i + k)
            if i == 11 and k == 0:
                g.sign(
                    "BANKSIDE YARDS", 0, -0.136, 7.431, w - 0.324, 0.602, IVORY, 0.127
                )
        # Connect both portal fronts with a ballast bed. The arches terminate
        # behind their gated faces in the model.
        deck(
            sh.Polygon(
                [(x0 + 0.211, y0), (x1 + 0.211, y1), (X1 - 0.211, y1), (X0 - 0.211, y0)]
            ),
            8.341,
            0.531,
            IRON,
            ARBOR,
            173,
        )
        for k in range(4):
            x = x0 + 5.231 + k * 4.117
            u = x1 + 5.231 + k * 4.117
            for s in (-0.716, 0.716):
                mesh.beam((x + s, y0, 9.015), (u + s, y1, 9.015), 0.106, STEEL, ARBOR)
            for j in range(11):
                t = (j + 0.5) / 11
                mesh.quad(
                    *[
                        (x * (1 - t) + u * t + dx, y0 * (1 - t) + y1 * t + dy, 8.912)
                        for dx, dy in [
                            (-1.46, -0.103),
                            (1.46, -0.103),
                            (1.46, 0.103),
                            (-1.46, 0.103),
                        ]
                    ],
                    BLACKENED,
                    ARBOR,
                )
    for i in (0, 14):
        (x, y), (u, _) = points(i)
        mesh.box((x + u) * 0.5, y, 0, u - x, 0.138, 8.76, BRICK, ARBOR)


def grounds():
    # A bounded pavement follows the two corner plots and is cut back against
    # the existing street polygons. Their lane and collision flags are untouched.
    tile = json.loads((mesh.root / "Model/horizon.json").read_bytes())
    p = sh.Polygon(
        [
            (-1368.04, -201.65),
            (-1331.903, -201.701),
            (-1335.616, -283.557),
            (-1336.593, -321.276),
            (-1340.72, -323.547),
            (-1367.273, -306.097),
            (-1368.129, -303.017),
        ]
    )
    lanes = sh.union_all(
        [mesh.poly(r) for r in tile["roads"] if -1437 < r[0][0][0] < -1288]
    )
    p = p.difference(lanes.buffer(0.32))
    deck(p, -0.034, 0.128, STONE, ARBOR, STONE)
    for x, y, a, w in (
        (-1352.21, -244.951, -0.019, 24.61),
        (-1367.397, -277.576, pi / 2, 46.159),
        (-1336.672, -278.08, pi / 2, 46.109),
    ):
        g = Frame(x, y, a, ARBOR)
        g.flat(0, 0, 0.108, w, 0.182, IRON)
        for j in range(round(w * 0.58)):
            g.flat(
                (j + 0.5) * w / round(w * 0.58) - 0.5 * w, 0, 0.114, 0.054, 0.171, STEEL
            )
    # Modest construction screens at the river approach, outside the entry.
    for x, w in ((-1364.713, 4.104), (-1337.808, 8.75)):
        g = Frame(x, -205.95 if x < -1350 else -202.254, pi, OPUS)
        g.b(0, 0, 0.091, w, 0.118, 2.218, IRON)
        for i in range(round(w)):
            u = (i + 0.5) * w / round(w) - w * 0.5
            g.wall(u, -0.073, 0.117, w / round(w) - 0.029, 2.143, BLACK)
        g.sign("OPUS", 0, -0.096, 1.042, 2.039, 0.444, GRC, 0.081)
        g.b(0, 0, 2.277, w, 0.157, 0.095, CHARCOAL)
    for x in (-1359.77, -1342.107):
        for y in (-243.3, -248.34):
            g = Frame(x, y, 0, ARBOR)
            plant(g, 0, 0, 0.099, 4.866, 0.87, Random(round(x * y)))
            crown(x, y, 0.298, 5.947, 1.291, ARBOR, small=True)
            g.b(0, -0.538, 0.096, 4.52, 0.461, 0.408, IRON)
            g.b(0, -0.536, 0.474, 4.64, 0.554, 0.134, WOOD)
    for x, y in (
        (-1366.941, -251.537),
        (-1337.362, -248.961),
        (-1337.788, -211.657),
        (-1367.27, -287.877),
    ):
        g = Frame(x, y, 0, ARBOR)
        tube(g, 0, 0, 0.081, 0.072, 4.494, CHARCOAL, 8)
        tube(g, 0, 0, 4.55, 0.171, 0.356, LAMP, 8)
        tube(g, 0, 0, 4.864, 0.21, 0.082, IRON, 8)


def run():
    opus()
    arbor()
    railway()
    grounds()
