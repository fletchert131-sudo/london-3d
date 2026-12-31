"""The two river towers and the low hotel and retail edges of One Blackfriars.

The original mapped rings still control the building lines. The glass meridians
run through the shoulder and then turn into the inclined roof.
"""

import json
from itertools import pairwise
from math import cos, dist, pi, sin, tau

import mesh
import shapely as sh
from fulham import Frame
from shapely.geometry.polygon import orient
from stockedge import casting, elevation

import upperground
from riverside import crown

VASE, PODIUM, HOTEL, KINGS = 389881291, 389881294, 659501771, 28815418
REPLACE = {VASE, PODIUM, HOTEL, KINGS}
V, P, H, K = (id % 65521 for id in (VASE, PODIUM, HOTEL, KINGS))
CX, CY = -1413.644, -231.962
FOIL = 190
GLASS, CLEAR, VALANCE, TINT = 191, 201, 207, 188
STEEL, SLATE, STONE, BLACK, BRONZE = 227, 229, 203, 228, 186
FROST, COPPER, LAMP, FILL, DECK = 206, 216, 193, 47, 208

CAMERAS = [
    ("Blackfriars from St Paul’s", (-970, 235, 58), (-1418, -240, 78), 39),
    ("Blackfriars Crown", (-1339, -325, 167), (-1412, -226, 149), 37),
    ("South Bank from the river", (-1536, 20, 48), (-1460, -241, 83), 44),
    ("The Vase", (-1393.65, -286.99, 1.95), (-1410, -235, 66), 68),
    ("Blackfriars Road", (-1387, -225, 2.14), (-1410, -260, 7), 60),
    ("Bankside Hotel", (-1419, -262, 1.85), (-1437, -256, 6), 53),
    ("One Blackfriars Plaza", (-1425, -266, 1.86), (-1437, -250, 8), 56),
    ("Bankside corner", (-1409, -307, 1.94), (-1416, -282, 7), 59),
    ("South Bank Tower", (-1688, -138, 86), (-1576, -255, 84), 50),
    ("King’s Reach", (-1532, -277, 156), (-1576, -255, 139), 51),
    ("South Bank colonnade", (-1596, -235, 1.96), (-1578, -262, 26), 60),
]


CAMERAS.extend(upperground.CAMERAS)


def plots():
    rows = json.loads((mesh.root / "Model/west.json").read_bytes())["plots"]
    return {i: orient(mesh.poly(r)) for i, r, _, _ in rows if i in REPLACE}


def mix(a, b, t):
    return tuple(u + (v - u) * t for u, v in zip(a, b))


def profile(p, count, r):
    # Round the corners without extending over the building line.
    t = orient(p.buffer(-r, quad_segs=18).buffer(r, quad_segs=18))
    ring = t.exterior
    start = ring.project(sh.Point(CX, CY + 31))
    return [
        ring.interpolate((start + ring.length * i / count) % ring.length).coords[0]
        for i in range(count)
    ]


def belt(a, b, thick, m, key):
    # Floor rails project in front of the outer pane. Build their returns as
    # well as the visible edge so the glass remains clean from overhead.
    mesh.shell(a, b, m, key)
    x, y, _ = (sum(v[i] for v in a) / len(a) for i in range(3))
    ledge = [(u + (x - u) * thick, v + (y - v) * thick, h) for u, v, h in b]
    mesh.shell(b, ledge, STEEL, key)


def pane(a, b, c, d, key, m=GLASS):
    mesh.quad(a, b, c, d, m, key)


def one(p):
    # Longitudinal offset, width, depth and lean. There is no broad flat
    # penthouse roof. The eaves rise away from the river at the tip.
    path = profile(p, 104, 3.05)
    levels = [
        (0, 0.83, 0.817, 0.11, -0.33),
        (8.08, 0.874, 0.859, 0.275, -0.375),
        (21.9, 0.886, 0.887, 0.317, -0.557),
        (81, 1.054, 0.984, 1.14, -1.744),
        (94.7, 1.081, 1.025, 1.208, -2.318),
        (99.8, 1.064, 1.016, 1.162, -2.17),
        (159.6, 0.645, 0.602, 0.855, 3.34),
    ]

    def row(z, out=0, scale=1):
        for a, b in pairwise(levels):
            if z <= b[0] + 1e-3:
                break
        _, w, l, dx, dy = mix(a, b, (z - a[0]) / (b[0] - a[0]))
        result = []
        for u, v in path:
            x, y = u - CX, v - CY
            slope = min(1, max(0, (z - 148) / 11.6))
            tilt = slope * (0.073 * x - 0.194 * y)
            result.append(
                (
                    CX + x * (w * scale + out * 0.057) + dx,
                    CY + y * (l * scale + out * 0.041) + dy,
                    z + tilt,
                )
            )
        return result

    floors = [0.035, 3.82, 8.08] + [8.08 + j * (151.52 / 47) for j in range(1, 48)]
    for level, (low, high) in enumerate(pairwise(floors)):
        r, s = row(low), row(high)
        offset = 0.053 if level > 1 else 0.14
        band = 0.14 if level > 1 else 0.233
        seam = row(low, offset)
        belt(seam, row(low + band, offset), 0.014, FOIL, V)
        left, right = row(low + band * 0.85, offset * 0.63), row(high, offset * 0.63)
        for j, (a, b) in enumerate(zip(r, s)):
            before = (j - 1) % len(r)
            # The warm fins sit on the inner skin. Narrow vent strips break
            # the reflective plane above the winter gardens.
            mat = CLEAR if level < 2 else TINT if j % 13 == 4 and level < 42 else GLASS
            pane(r[before], a, b, s[before], V, mat)
            w = 0.047 if level > 1 else 0.085
            if level > 2 and (j + 3 * level) % 21 == 0:
                w = 0.177
            g = left[j]
            h = right[j]
            frac = min(0.267, w / dist(g, left[before]))
            pane(
                mix(g, left[before], frac),
                g,
                h,
                mix(h, right[before], frac),
                V,
                BLACK if w > 0.136 else STEEL,
            )
    # Varying elliptical sections form a soft turn into the silver roof.
    a = row(159.6)
    for j in range(1, 14):
        t = j / 13
        angle = t * pi * 0.5
        scale = 0.04 + 0.96 * cos(angle) ** 0.745
        source = row(159.6, scale=scale)
        b = [
            (u, v, 159.6 + (h - 159.6) * (1 - 0.57 * t) + 8.137 * sin(angle))
            for u, v, h in source
        ]
        for k in range(len(a)):
            pane(a[k - 1], a[k], b[k], b[k - 1], V, VALANCE)
            if k % 3 == 1:
                q, r = mix(a[k], a[k - 1], 0.055), mix(b[k], b[k - 1], 0.055)
                off = lambda p: (
                    p[0] + 0.0021 * (p[0] - CX),
                    p[1] + 0.0021 * (p[1] - CY),
                    p[2] + 0.037,
                )
                pane(off(q), off(a[k]), off(b[k]), off(r), V, STEEL)
        if j in (2, 5, 8, 11):
            edge = [
                (u + 0.0016 * (u - CX), v + 0.0016 * (v - CY), z + 0.028)
                for u, v, z in b
            ]
            mesh.shell(edge, [mix(q, a[k], 0.06) for k, q in enumerate(edge)], STEEL, V)
        a = b
    mesh.cap([a], FROST, V)
    # Door portals, tall bronze fins, and paired cantilevered entrance hoods.
    for j in (27, 77):
        r = row(0.15)
        f, w = elevation(r[j][:2], r[(j + 6) % len(r)][:2], V)
        f.b(w / 2, -0.69, 3.37, w + 0.32, 1.982, 0.16, STEEL)
        f.b(w / 2, -1.51, 3.284, w + 0.21, 0.045, 0.055, LAMP)
        for n in range(5):
            f.b(w * n / 4, -0.418, 0.076, 0.073, 0.154, 3.298, BRONZE)
        for n in (1, 2, 3, 4):
            f.wall((n - 0.5) * w / 4, -0.414, 0.114, w / 4 - 0.075, 3.164, CLEAR)
        f.sign("ONE BLACKFRIARS", w / 2, -1.698, 3.415, w * 0.855, 0.173, BLACK)


def southbank(p):
    # Successive rings have clipped corners, paired concrete ribs and
    # projecting end bays. The upper extension is lighter and recessed.
    o = p.centroid
    path = list(orient(p.buffer(-0.23, join_style="mitre")).exterior.coords)[:-1]

    def strip(x, z, amount=1.0):
        return (o.x + (x[0] - o.x) * amount, o.y + (x[1] - o.y) * amount, z)

    mesh.cap([[strip(q, 143.708) for q in path]], 221, K)
    for j, b in enumerate(path):
        a = path[j - 1]
        f, w = elevation(a, b, K)
        bays = max(1, round(w / 1.518))
        for lo, hi in ((0.023, 5.147), (5.147, 108.218), (108.218, 143.708)):
            count = 1 if lo < 4 else 29 if lo < 105 else 10
            pitch = (hi - lo) / count
            for n in range(count):
                z = lo + pitch * n
                f.wall(w / 2, 0, z, w, pitch, GLASS if lo > 4 else CLEAR)
                f.b(
                    w / 2,
                    -0.068,
                    z,
                    w,
                    0.133,
                    0.132 if lo > 105 else 0.362,
                    FOIL if lo > 105 else SLATE,
                )
                if lo > 100:
                    f.wall(w / 2, -0.074, z + 0.132, w, 0.227, TINT)
            for k in range(bays):
                width = 0.131 if lo > 105 or lo < 4 else 0.208
                x = w * k / bays
                f.b(x, -0.089, lo, width, 0.171, hi - lo, STEEL if lo > 105 else STONE)
                f.wall(x, -0.181, lo, 0.047, hi - lo, SLATE)
                if lo < 4:
                    f.b(x + 0.19, -0.151, lo, 0.088, 0.1, 4.966, BLACK)
            f.b(w / 2, -0.096, hi - 0.093, w, 0.202, 0.094, STEEL)
    # Curved upper roof and the raised central rib cage.
    for z, r, h, bays, mat in [
        (143.708, 10.78, 10.57, 64, GLASS),
        (154.278, 8.87, 0.713, 48, SLATE),
    ]:
        bottom = mesh.ring(o.x, o.y, z, r, bays)
        top = mesh.ring(o.x, o.y, z + h, r, bays)
        mesh.shell(bottom, top, mat, K)
        mesh.cap([top], 221, K)
        if z < 145:
            for d in (0.16, 3.58, 7.07, 10.23):
                mesh.shell(
                    mesh.ring(o.x, o.y, z + d, r + 0.06, bays),
                    mesh.ring(o.x, o.y, z + d + 0.131, r + 0.06, bays),
                    FOIL,
                    K,
                )
            centre = Frame(o.x, o.y, 0, K)
            for j in range(bays):
                f = centre.at(0, 0, j * tau / bays)
                f.b(10.859, 0, z, 0.21, 0.146, h + 0.143, STEEL)
                if j % 2 == 0:
                    f.b(11.034, 0, z, 0.14, 0.082, h - 0.29, BLACK)
    for j in range(6):
        angle = j * tau / 6
        x, y = o.x + 6.5 * cos(angle), o.y + 6.5 * sin(angle)
        mesh.box(x, y, 155.019, 2.07, 1.484, 0.133, 228, K, angle)
    for i in (1, 3):
        for k in range(i, 24, 4):
            ang = k * tau / 24
            mesh.box(
                o.x + 11.82 * cos(ang),
                o.y + 11.82 * sin(ang),
                143.722,
                1.087,
                0.447,
                0.62,
                SLATE,
                K,
                ang,
            )


def podium(p):
    # Round the ceramic return and recess the glazing deeply below its eaves.
    outer = orient(p.buffer(-1.83).buffer(1.62, quad_segs=7))
    inner = outer.buffer(-0.421, join_style="mitre")
    for poly, z, h, m in ((inner, 0.031, 4.958, CLEAR), (outer, 4.958, 13.869, 222)):
        ring = list(orient(poly).exterior.coords)[:-1]
        mesh.shell([(*q, z) for q in ring], [(*q, h) for q in ring], m, P)
        mesh.cap([[(*q, h) for q in ring]], 221, P)
        if m == 222:
            mesh.cap([[(*q, z) for q in ring]], STONE, P)
        for j, b in enumerate(ring):
            a = ring[j - 1]
            f, w = elevation(a, b, P)
            if w < 0.085:
                continue
            f.b(w / 2, -0.035, h - 0.088, w, 0.09, 0.103, STEEL)
            if m == 222:
                f.b(w / 2, -0.063, z + 0.065, w, 0.144, 0.086, FOIL)
                # Inset cobalt diamond windows on Blackfriars Road.
                if w > 4 and (a[0] + b[0]) / 2 > -1410:
                    for i in range(1, round(w / 1.364)):
                        for n in range(4):
                            if (i * 17 + j * 341 + n * 7) % 16 < 4:
                                x = i * w / round(w / 1.364) + 0.354 * (n % 2)
                                y = 6.66 + n * 1.103
                                f.plate(
                                    (x, -0.024, y + 0.518),
                                    (x + 0.317, -0.024, y),
                                    (x, -0.024, y - 0.518),
                                    (x - 0.317, -0.024, y),
                                    188 if (n + i) % 2 else 204,
                                )
            elif w > 0.35:
                bays = max(1, round(w / 1.491))
                for i in range(bays):
                    x = i * w / bays
                    f.b(x, -0.033, z, 0.057, 0.105, 4.86, BLACK)
                    if i % 4 == 2:
                        f.b(x + 0.126, -0.123, 1.19, 0.036, 0.035, 0.943, BRONZE)
                f.b(w / 2, -0.06, 3.21, w, 0.083, 0.061, BLACK)
                f.b(w / 2, -0.2, 4.884, w, 0.035, 0.043, LAMP)
    f = Frame(-1415.442, -282.819, 0.201, P)
    f.b(0, 0, 13.884, 14.22, 10.08, 0.51, 221)
    for j in range(3):
        for i in (-1, 1):
            u, v = -4.184 + 4.114 * j, i * 2.129
            f.b(u, v, 14.397, 3.34, 2.872, 0.68, 204)
            casting(f).lathe(u, v, [(15.079, 1.01), (15.159, 0.948)], 228, 12)
            for n in range(5):
                f.b(u, v + (n - 2) * 0.329, 15.16, 1.441, 0.032, 0.021, STEEL)
    for sign in (-1, 1):
        for j in range(23):
            f.b((j - 11) * 0.698, sign * 5.198, 13.885, 0.123, 0.18, 1.41, FOIL)
        f.b(0, sign * 5.198, 15.274, 15.59, 0.18, 0.096, STEEL)


def bankside(p):
    hotel = orient(p.buffer(-0.419, join_style="mitre"))
    room = orient(hotel.buffer(-0.487, join_style="mitre"))
    verts = list(hotel.exterior.coords)[:-1]
    mesh.cap([[(*q, 21.243) for q in verts]], 221, H)
    mesh.cap([[(*q, 4.681) for q in verts]], STONE, H)
    for j, b in enumerate(verts):
        f, w = elevation(verts[j - 1], b, H)
        if w < 0.123:
            continue
        # Chamfered corner piers and a full two-storey public return.
        f.wall(w / 2, 0.196, 0.024, w, 4.667, CLEAR)
        f.b(w / 2, 0.042, 4.587, w, 0.622, 0.117, STONE)
        f.b(w / 2, -0.21, 4.71, w, 0.196, 0.401, 222)
        f.b(w / 2, -0.21, 20.941, w, 0.211, 0.338, 222)
        n = max(1, round(w / 1.847))
        for i in range(n):
            f.b(
                i * w / n,
                0.118,
                0.043,
                0.073,
                0.203,
                4.603,
                BRONZE if j in (6, 13, 2) else SLATE,
            )
            if i % 3 == 1:
                f.b(i * w / n, -0.035, 0.022, 0.191, 0.32, 4.575, STONE)
        f.wall(w / 2, 0.059, 3.312, w, 0.083, BLACK)
        f.wall(w / 2, 0.068, 0.076, w, 0.183, STONE)
        for r in range(5):
            z = 4.728 + r * 3.301
            f.wall(w / 2, 0, z, w, 3.301, GLASS)
            f.b(w / 2, -0.034, z, w, 0.074, 0.188, FOIL)
            f.wall(w / 2, -0.033, z + 0.197, w, 0.43, TINT)
        for i in range(n):
            x = i * w / n
            f.b(x, -0.094, 4.764, 0.067, 0.2, 16.391, STEEL)
            if i % 2 == 0 and w > 3:
                f.b(
                    x + 0.164,
                    -0.125,
                    4.774,
                    0.138,
                    0.244,
                    16.294,
                    STEEL if j < 8 else STONE,
                )
        if j in (6, 13, 2):
            mid = w * 0.5
            awning = min(w * 0.824, 8.642)
            f.b(mid, -0.795, 3.814, awning, 2.033, 0.227, SLATE)
            f.b(mid, -1.807, 3.878, awning, 0.07, 0.12, BRONZE)
            f.b(mid, -1.693, 3.726, awning - 0.161, 0.042, 0.079, LAMP)
            f.sign("BANKSIDE", mid, -1.845, 4.136, awning * 0.715, 0.289, STONE)
            for t in (-1, 0, 1):
                f.b(mid + t * 1.092, 0.01, 0.018, 0.069, 0.246, 3.319, BRONZE)
                f.b(mid + t * 1.092 + 0.06, -0.128, 1.039, 0.051, 0.064, 0.976, BRONZE)
            for i in range(3):
                f.b(
                    mid,
                    -0.248 - i * 0.348,
                    0.018,
                    awning - 0.211,
                    0.35,
                    0.183 - i * 0.049,
                    203,
                )
                f.b(
                    mid,
                    -0.419 - i * 0.348,
                    0.198 - i * 0.049,
                    awning - 0.238,
                    0.036,
                    0.014,
                    SLATE,
                )
    screen = orient(room.buffer(-2.54, join_style="mitre"))
    for a, b in pairwise(screen.exterior.coords):
        f, w = elevation(a, b, H)
        f.b(w / 2, 0, 21.259, w, 0.15, 1.324, SLATE)
        for i in range(6):
            f.b(w / 2, -0.118, 21.334 + 0.207 * i, w, 0.13, 0.083, 204)
    for j in range(9):
        x, y = -1444.74, -222.87 - 6.95 * j
        if not screen.contains(sh.box(x - 3, y - 3, x + 3, y + 3)):
            continue
        f = Frame(x, y, -0.052, H)
        f.b(0, 0, 21.257, 4.42, 5.4, 1.463, 204)
        for k in (1, -1):
            casting(f).lathe(
                0.74, k * 1.397, [(22.725, 1.052), (22.862, 0.958)], SLATE, 18
            )
            for c in range(7):
                f.b(
                    0.74,
                    k * 1.397 + (c - 3) * 0.233,
                    22.857,
                    1.287,
                    0.044,
                    0.024,
                    STEEL,
                )
        for c in range(9):
            f.b(
                -1.816 + 0.132 * c,
                0,
                22.72 + (c % 2) * 0.021,
                0.093,
                4.073,
                0.021,
                STEEL,
            )


def gardens():
    for j, (x, y, a, length) in enumerate(
        (
            (-1428.98, -262.87, 1.446, 6.17),
            (-1431.85, -275.42, -1.996, 5.06),
            (-1418.51, -262.93, 0.842, 3.55),
            (-1436.68, -281.07, -1.99, 6.29),
        )
    ):
        f = Frame(x, y, a, H)
        f.b(0, 0, 0.079, length, 1.45, 0.417, STONE)
        f.b(0, 0, 0.486, length - 0.17, 1.284, 0.039, FILL)
        f.b(0, -0.669, 0.49, length, 0.373, 0.083, SLATE)
        for k in range(4):
            f.b(0, -0.84 + k * 0.097, 0.573, length - 0.15, 0.084, 0.048, DECK)
        for k in (-1, 1):
            f.b(k * (length - 0.14) * 0.5, 0, 0.497, 0.144, 1.46, 0.067, STONE)
        if j != 2:
            crown(*f.p(0.225, 0.212, 0.52), 5.18 + j * 0.313, 1.452, H, small=True)
        for i in range(round(length / 0.23)):
            u = (i + 0.55) * 0.23 - length / 2
            for k in range(3):
                theta = 2.3 * (i + k)
                a = f.p(u, 0.114, 0.531)
                b = f.p(
                    u + 0.23 * cos(theta),
                    0.114 + 0.28 * sin(theta),
                    0.754 + 0.122 * cos(theta) + 0.032 * k,
                )
                mesh.tri(a, b, f.p(u + 0.093, 0.177, 0.576), 48, H)
    f = Frame(-1422.357, -263.863, 0.763, H)
    f.b(0, 0, 0.082, 6.026, 4.329, 0.034, 106)
    for j in range(5):
        f.b(0, -1.944 + j * 0.98, 0.118, 5.897, 0.031, 0.007, 113)


def run():
    plan = plots()
    one(plan[VASE])
    southbank(plan[KINGS])
    bankside(plan[HOTEL])
    podium(plan[PODIUM])
    gardens()
    upperground.run()
