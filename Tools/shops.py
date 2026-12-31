"""Cheapside. Physical cut-ins with joinery, displays and a few shop-specific fittings.

Daunt Books (61) follows the shop photograph. Other fascias describe the trade,
apart from mapped names and the One New Change entrance. No current tenancy claim.
"""

import retail
from math import atan2, pi, sin, cos, hypot
import books
from random import Random
from shapely.geometry import Polygon, Point
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from bank_forms import Frame, LANTERN, ENAMEL
from lettering import letters
from mesh import prism, pieces
from wren import block, bezel, panel, ASH, TRIM, SHADE, IRON, OAK, BRONZE, GILT, EDGE

GREEN, RED, NAVY, BRASS, CALICO, BOTTLE, CLARET, ZINC, SKY, COPPER, BULB, LEAF, PAPER = range(183, 196)
# Trade, painted fascia and display type. Physical shelves sit behind the frame.
stock = [
    ("FLOWERS", GREEN, 1),
    ("COFFEE", CLARET, 2),
    ("OPTICIANS", NAVY, 3),
    ("BAKERY", OAK, 2),
    ("TAILOR", NAVY, 4),
    ("APOTHECARY", GREEN, 3),
    ("WATCHES", IRON, 5),
    ("STATIONERS", RED, 0),
    ("TEA ROOM", GREEN, 2),
    ("LEATHER", OAK, 4),
    ("PERFUMERY", CLARET, 3),
    ("JEWELLER", IRON, 5),
]
names = {
    160093286: ("DAUNT BOOKS", GREEN, 0),
    160093290: ("NATIONWIDE", NAVY, 6),
    160093291: ("BOW LANE", IRON, 4),
    1313841228: ("COFFEE", OAK, 2),
    160093293: ("FLOWERS", GREEN, 1),
}
entries = []


def bookcase(g, w, seed):
    rng = Random(seed)
    count = max(5, int(w / 0.157))
    for i in range(6):
        z = 0.49 + 0.291 * i
        g.block(0.103, 0, z, 0.371, w, 0.037, OAK)

        for j in range(count):
            y = w * ((j + 0.5) / count - 0.5)
            a = w / count - 0.012
            h = rng.uniform(0.201, 0.255)
            color = rng.choice((CALICO, BOTTLE, NAVY, CLARET, BRASS, PAPER, RED, GREEN))
            # Thin books share a dark backing. Individual covers and spines step forward.
            v = -0.029 - rng.uniform(0.001, 0.046)
            panel(g, v, y, z + 0.034, a, h, color)
            panel(g, v - 0.004, y - a * 0.433, z + 0.034, 0.011, h, BRONZE)
            panel(g, v - 0.008, y, z + h * 0.863, a * 0.774, 0.016, CALICO if color != CALICO else IRON)
            panel(g, v - 0.009, y, z + h * 0.74, a * 0.525, 0.011, ENAMEL if color != CALICO else NAVY)
            if (i + j) % 3 == 0:
                g.disk(v - 0.009, y, z + h * 0.48, 0.038, GILT, 8)
            else:
                panel(
                    g,
                    v - 0.012,
                    y,
                    z + h * 0.338,
                    a * 0.626,
                    h * 0.221,
                    [BOTTLE, CALICO, CLARET, BRASS][(i + 2 * j) % 4],
                )
        panel(g, 0.038, 0, z + 0.017, w, 0.242, OAK)


def bouquet(g, seed=0):
    rng = Random(seed)
    g.lathe(0, 0, [(0, 0.117), (0.24, 0.164), (0.259, 0.182)], ZINC, 8)
    for k in range(7):
        a = k * 0.8976
        x, y = 0.144 * cos(a), 0.144 * sin(a)
        z = rng.uniform(0.497, 0.688)
        g.limb((0, 0, 0.18), (x, y, z), 0.021, 0.012, LEAF, 4)
        g.ball(x, y, z, 0.092, 0.084, 0.093, [RED, CALICO, BRASS, CLARET][(k + seed) % 4], 4, 2)


def display(g, w, kind, seed):
    if kind == 0:
        bookcase(g, w, seed)
        return
    g.block(0.057, 0, 0.192, 0.571, w, 0.532, OAK)
    g.block(0.017, 0, 0.708, 0.611, w, 0.059, CALICO)
    if kind == 1:
        for i in range(3):
            bouquet(g.child(0, (i - 1) * w * 0.277, z=0.762), seed + i)
    elif kind == 2:
        for i in range(3):
            for j in [-1, 0, 1]:
                g.ball(
                    0.034 + i * 0.13,
                    j * w * 0.255,
                    0.831,
                    0.093,
                    w * 0.106,
                    0.085,
                    BRASS if (i + j) % 2 else CALICO,
                    5,
                    3,
                )
        for s in [-1, 1]:
            g.block(-0.24, s * (w * 0.5 - 0.032), 0.761, 0.033, 0.033, 0.504, BRONZE)
        g.block(0, 0, 1.253, 0.54, w, 0.031, EDGE)
    elif kind == 3:
        for k in range(3):
            g.block(0.03, 0, 0.783 + k * 0.37, 0.36, w, 0.04, BRASS)
            for j in range(5):
                a = 0.068 + j * 0.005
                z = 0.823 + k * 0.37
                g.lathe(
                    0,
                    (j - 2) * w * 0.19,
                    [(z, a), (z + 0.146, a), (z + 0.186, 0.035), (z + 0.243, 0.031)],
                    BOTTLE if (j + k) % 3 else CLARET,
                    5,
                )
    elif kind == 4:
        for s in [-1, 1]:
            y = s * w * 0.224
            g.lathe(
                0,
                y,
                [
                    (0.766, 0.047),
                    (1.113, 0.057),
                    (1.136, 0.184),
                    (1.322, 0.134),
                    (1.626, 0.214),
                    (1.752, 0.083),
                ],
                NAVY if s < 0 else CLARET,
                9,
            )
            g.ball(0, y, 1.865, 0.108, 0.105, 0.144, CALICO)
            for u in [-1, 1]:
                g.limb((-0.143, y + u * 0.134, 1.651), (-0.152, y, 1.408), 0.054, 0.024, CALICO, 5)
    else:
        for i in range(3):
            g.block(0.026, (i - 1) * w * 0.282, 0.742, 0.374, w * 0.221, 0.286 + (1 - i % 2) * 0.15, NAVY)
            if kind == 5:
                g.ball(
                    -0.044, (i - 1) * w * 0.282, 1.102 + (1 - i % 2) * 0.15, 0.084, 0.092, 0.093, GILT, 7, 4
                )
    for s in [-1, 1]:
        g.limb((0.131, s * w * 0.276, 3.264), (0.131, s * w * 0.276, 2.618), 0.014, 0.013, IRON, 5)
        g.lathe(0.131, s * w * 0.276, [(2.473, 0.171), (2.703, 0.037)], BRASS, 9)
        g.ball(0.131, s * w * 0.276, 2.449, 0.091, 0.094, 0.083, BULB, 6, 3)


def canopy(g, w, color):
    w -= 0.191
    n = 2 * int(w / 0.692) + 1
    for j in range(n):
        l = w * (j / n - 0.5)
        r = l + w / n
        m = CALICO if j % 2 else color
        g.face((-0.26, l, 3.61), (-1.379, l, 2.943), (-1.379, r, 2.943), (-0.26, r, 3.61), m)
        panel(g, -1.376, (l + r) / 2, 2.746, w / n, 0.211, m)
    for s in [-1, 1]:
        g.rail((-0.071, s * w * 0.491, 2.104), (-1.358, s * w * 0.491, 2.927), 0.047, IRON)
    g.rail((-1.354, -w / 2, 2.917), (-1.354, w / 2, 2.917), 0.042, BRASS)


def storefront(g, w, depth, store, seed):
    name, c, kind = store
    special = name == "DAUNT BOOKS"
    # Coffer ceiling, side walls, lit back and a recessed doorway.
    g.block(depth / 2, 0, 0.086, depth + 0.138, w, 0.111, SHADE)
    g.block(depth / 2, 0, 3.516, depth, w, 1.623, ASH)
    g.block(depth / 2, 0, 3.487, depth, w, 0.042, OAK)
    if special or kind==6:
        panel(g, depth - 0.013, 0, 0.193, w, 3.342, OAK if special else PAPER)
    else:
        # Retain the solid merchandise and fitted joinery in the actual cut-in.
        window = retail.room(g,w,"City to Strand",name,{0:1,1:6,2:0,3:5,4:2,5:5,7:3}.get(kind),depth)
        panel(window, depth - 0.013, 0, 0.193, w, 3.342, 120)
        for j in (-1,1):
            block(g,depth-.11,j*(w*.5-.21),.211,.081,.142,3.251,BRONZE)
    for s in [-1, 1]:
        g.block(depth / 2, s * (w * 0.5 - 0.079), 0.172, depth, 0.158, 3.495, OAK)
        block(g, 0.13, s * (w / 2 - 0.136), 0.132, 0.274, 0.37, 4.944, TRIM)
        for z in [0.162, 3.366, 4.589]:
            block(g, -0.121, s * (w / 2 - 0.136), z, 0.349, 0.193, 0.126, SHADE)
    if special:
        # The bookshop shares the front with a much narrower stair door.
        w2 = w - 1.83
        g.block(0.061, -w * 0.5 + 0.935, 0.183, 0.171, 1.428, 3.291, OAK)
        for i in range(18):
            block(g, -0.034, -w * 0.5 + 0.935, 0.374 + i * 0.162, 1.363, 0.042, 0.079, IRON)
        block(g, 0, -w * 0.5 + 1.725, 0.124, 0.264, 0.283, 4.52, TRIM)
        g = g.child(0, 0.874)
        w = w2
    else:
        w -= 0.305
    awning = kind in (1, 2) and seed % 3 != 1
    block(g, 0.016, 0, 3.518, w, 0.273, 0.958, c)
    for z in (3.458, 4.413, 4.575):
        block(g, -0.172, 0, z, w + 0.137, 0.174, 0.076, BRASS if z == 3.458 and not special else c)
    # Small painted end stops keep the pale pilaster caps behind the fascia.
    for side in (-1, 1):
        block(g, -0.241, side * (w * 0.5 - 0.036), 3.509, 0.099, 0.118, 0.958, c)
    if special:
        books.nameboard(g)
        books.lanterns(g)
    elif name:
        letters(
            g,
            name,
            -0.274,
            0,
            3.816,
            min(w * 0.782, len(name) * 0.34),
            0.304,
            GILT if c == IRON else ENAMEL,
            weight=0.122,
        )
    if awning:
        canopy(g, w, c)
    if name and seed % 3 == 0 and not special and kind != 7:
        q = g.child(-0.73, -w * 0.428, pi / 2)
        q.block(0, -0.389, 3.526, 0.067, 1.465, 0.071, IRON)
        q.block(0, 0, 2.58, 0.09, 0.883, 0.776, c)
        for side in [0, pi]:
            mark = q.child(0, 0, side)
            bezel(mark, -0.067, 0, 2.966, 0.317, 0.027, BRASS, 20)
            letters(mark, name[0], -0.085, 0, 2.802, 0.273, 0.326, CALICO, weight=0.117)
    door = 1.435 if special else 1.494
    doorY = 0.472 if special else 0
    for s in (-1, 1):
        near = doorY + s * door / 2
        far = s * (w / 2 - 0.097)
        wy = (near + far) / 2
        span = abs(near - far)
        g.block(0.055, wy, 0.183, 0.232, span, 0.189, c)
        g.block(0.057, wy, 3.096, 0.124, span, 0.092, c)
        for y in [near, far]:
            g.block(0.054, y, 0.153, 0.131, 0.102, 3.364, c)
            g.block(-0.024, y, 0.201, 0.031, 0.027, 3.221, BRASS)
        for j in range(1, int(span / 1.185) + 1):
            g.block(0.061, near + (far - near) * j / (int(span / 1.185) + 1), 0.261, 0.097, 0.044, 3.297, c)
        if kind == 7:
            # Stained timber, leaded lights and staggered runs of labelled bottles.
            block(g, 0.045, wy, 0.187, span, 0.167, 0.663, c)
            for z in (0.282, 0.788, 0.95, 2.471, 3.04):
                block(g, -0.126, wy, z, span, 0.053, 0.038, BRASS)
            for v in range(1, 5):
                block(g, -0.05, near + (far - near) * v * 0.2, 2.514, 0.038, 0.064, 0.562, c)
            for j in range(2):
                z = 0.817 + j * 0.618
                g.block(0.51, wy, z, 0.459, span, 0.077, OAK)
                n = max(2, int(span / 0.169))
                for k in range(n):
                    y = wy + ((k + 0.5) / n - 0.5) * (span - 0.126)
                    x = 0.417 + 0.038 * (k % 3)
                    color = [BOTTLE, OAK, GREEN, CLARET][(k // 3 + j) % 4]
                    g.lathe(x, y, [(z+0.073, 0.058), (z+0.299, 0.056), (z+0.336, 0.026), (z+0.45, 0.024)], color, 7)
                    block(g, x-0.046, y, z+0.135, 0.084, 0.018, 0.107, CALICO if k%3 else GILT)
            block(g, 1.18, s * 0.358, 0.223, 0.642, 0.105, 0.628, c)
            block(g, 1.096, s * 0.358, 2.302, 0.65, 0.113, 0.069, c)
        elif span > 0.912:
            display(g.child(0.497, wy), min(span - 0.13, 2.235), kind, seed)
            if name and not special and kind != 0:
                panel(g, depth - 0.044, wy, 1.312, span * 0.641, 1.413, c)
                letters(g, name[0], depth - 0.084, wy, 1.641, 0.55, 0.669, CALICO)
        # Recess, threshold, brass handles and overlight.
        g.block(0.584, near, 0.188, 1.066, 0.064, 2.74, c)
        if not special:
            g.block(1.078, doorY + s * 0.166, 1.073, 0.047, 0.045, 0.59, BRASS)
        g.block(1.103, doorY + s * 0.698, 0.171, 0.131, 0.064, 2.705, c)
        block(g, -0.002, wy, 0.347, span, 0.027, 0.029, BRASS)
        g.block(0.732, s * w * 0.262, 3.432, 0.393, 0.072, 0.057, BULB if special or seed % 3 else LANTERN)
    if special:
        # The entry is open and goes into a darker, shelved lobby.
        for x in (1.437, 2.712):
            for s in (-1, 1):
                g.block(x, s * 0.59, 3.297, 0.26, 0.087, 0.056, BULB)
        bookcase(g.child(depth - 0.367, 0, z=0.277), w - 0.542, 61)
        for s in (-1, 1):
            bookcase(g.child(depth * 0.573, s * (w / 2 - 0.242), -s * pi / 2), depth * 0.582, seed + s)
    else:
        panel(g, depth - 0.032, doorY, 0.195, door, 2.41, BRONZE)
        for j in range(3):
            block(g, depth - 0.044, doorY, 0.671 + j * 0.429, door, 0.133, 0.041, BRASS)
    g.block(0.186, doorY, 2.836, 0.414, door, 0.113, c)
    g.block(0.562, doorY, 0.176, 1.277, door, 0.048, BRASS)
    if not special:
        g.block(1.149, doorY, 0.241, 0.13, 0.046, 2.594, c)
    for z in (0.297, 2.715):
        g.block(1.15, doorY, z, 0.134, door, 0.083, c)
    g.block(0.583, doorY, 3.421, 0.574, 0.095, 0.068, BULB)
    entries.append((name, g.p(0, 0, 0), g.a, w))


def glass(g, w, h):
    # A canted bronze outer plane with an expressed transom and near-black reveals.
    n = max(1, round(w / 3.07))
    for i in range(n):
        a = w * (i / n - 0.5)
        b = a + w / n
        for j in range(7):
            z = 5.121 + (h - 5.121) * j / 7
            t = 5.121 + (h - 5.121) * (j + 1) / 7

            def edge(k):
                return -0.611 - 0.369 * cos(i * 0.41 + k * 0.586)

            g.face(
                (edge(j), a, z),
                (edge(j), b, z),
                (edge(j + 1), b, t),
                (edge(j + 1), a, t),
                COPPER if (i // 4 + j // 3) % 3 else SKY,
            )
            g.rail((edge(j), a, z), (edge(j + 1), a, t), 0.133, IRON)
            g.rail((edge(j), a, z), (edge(j), b, z), 0.107, IRON)
            if i:
                g.face((edge(j), a, z), (edge(j + 1), a, t), (0.01, a, t), (0.01, a, z), BRONZE)
        block(g, 0.071, (a + b) / 2, h - 0.184, b - a, 0.915, 0.25, EDGE)


def row(i, p, h, spine):
    cuts = []
    outline = list(orient(p).exterior.coords)
    for a, b in zip(outline, outline[1:]):
        x, y = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        dx, dy = b[0] - a[0], b[1] - a[1]
        length = hypot(dx, dy)
        if length < 4.45:
            continue
        g = Frame(x, y, atan2(dx, -dy), key=2030 + i % 83)
        if i == 33083748 and length > 8 and (x < -748 or (y > 457 and x < -700)):
            if abs(x + 740) > 0.14:
                glass(g, length, h)
        q = spine.interpolate(spine.project(Point(x, y)))
        if (
            spine.distance(Point(x, y)) > 15.5
            or abs(dy) > length * 0.61
            or (q.x - x) * g.c + (q.y - y) * g.s > 0
        ):
            continue
        if not (-816 < x < -469) or (i == 156167673 and y < 405):
            continue
        # The bays descend from left to right along the oriented boundary.
        n = max(1, round(length / 8.47))
        if i == 160093291:
            n = 1
        for j in range(n):
            w = length / n - 0.093
            frame = g.child(0, length * (0.5 - (j + 0.5) / n))
            seed = round(frame.x * 1.312) + j * 13
            name = names.get(i, stock[(i + 7 * j + round(x / 3)) % len(stock)])
            if i == 156167685 and length < 7:
                name = ("ARCADE", IRON, 4)
            if i == 156167672 and j == 4:
                name = ("TAILOR", NAVY, 4)
            if i == 156167674 and name[0] == "FLOWERS":
                name = ("SURVEYORS", IRON, 4)
            if i == 33083748 and x < -755 and j == 2:
                name = ("ONE NEW CHANGE", IRON, 5)
            d = 3.9 if i == 160093286 else 2.16
            cut = Polygon(
                [
                    frame.p(u, v)[:2]
                    for u, v in [(-0.31, -w * 0.5), (-0.31, w * 0.5), (d, w * 0.5), (d, -w * 0.5)]
                ]
            )
            cuts.append(cut)
            storefront(frame, w, d, name, seed)
        if i != 33083748:
            # The limestone piers subdivide the existing upper office elevations.
            pitch = length / max(1, round(length / 3.86))
            for k in range(round(length / pitch) + 1):
                yy = -length * 0.5 + pitch * k
                block(g, 0.018, yy, 4.93, 0.33, 0.231, h - 4.93, SHADE if i % 3 else ASH)
                if k < round(length / pitch) and h < 27:
                    for z in range(6, int(h) - 2, 4):
                        block(g, 0, yy + pitch / 2, z - 0.09, pitch * 0.704, 0.23, 2.831, TRIM)
                        panel(g, -0.24, yy + pitch * 0.5, z + 0.134, pitch * 0.592, 2.363, BOTTLE)
                        block(g, -0.191, yy + pitch * 0.5, z + 0.153, 0.084, 0.106, 2.295, TRIM)
                        block(g, -0.241, yy + pitch * 0.5, z + 1.917, pitch * 0.586, 0.047, 0.071, TRIM)
                        block(g, -0.159, yy + pitch * 0.5, z - 0.243, pitch * 0.756, 0.27, 0.164, TRIM)
            for z in [4.767, h - 0.311]:
                block(g, 0.13, 0, z, length + 0.12, 0.691, 0.312, TRIM)
    for wall in pieces(p.difference(unary_union(cuts))):
        prism(wall, 0.064, 5.14, ASH, i)
