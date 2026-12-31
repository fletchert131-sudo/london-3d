"""Warwick and Brindley towers, and Hamilton House at Vicarage Gate.

Roof deck and service-room positions are estimated from the 1 m terrain
difference cells. The estate's balcony stacks are recessed within the mapped
outline, including on the lane side of Brinklow House.
"""

from itertools import pairwise
from math import atan2, dist, pi

from fulham import Frame
from mesh import cap, shell
from rejoin import polygon, register
from riverside import crown
from shrubs import shrub
from stockedge import casting

WILMCOTE, BRINKLOW, POLESWORTH, OVERSLEY, HAMILTON = (
    41859805,
    41859807,
    239261186,
    403160089,
    86968455,
)
EXCLUDE = {POLESWORTH, OVERSLEY}
INFILL = {WILMCOTE, BRINKLOW, HAMILTON}
# Name, deck height, lift overrun centre, width, depth and top.
DATA = {
    WILMCOTE: ("WILMCOTE HOUSE", 58.49, 8.38, 8.18, 6.42, 9.18, 60.63),
    BRINKLOW: ("BRINKLOW HOUSE", 58.03, 11.84, 5.66, 6.37, 8.64, 60.69),
    POLESWORTH: ("POLESWORTH HOUSE", 57.91, 9.12, 7.12, 5.76, 9.23, 60.79),
    OVERSLEY: ("OVERSLEY HOUSE", 57.90, 9.98, 6.78, 6.46, 9.33, 60.82),
    HAMILTON: ("HAMILTON HOUSE", 30.91, 15.61, 4.27, 8.17, 6.91, 32.07),
}
SLATE, PAVING, GRANITE, BRONZE = 19, 105, 106, 186
BRICK, STOCK, STONE, TILE, BROWN = 196, 197, 198, 199, 200
GLASS, RECESS, IVORY, IRON, BLACK, SILVER, ROOM, WOOD, CHALK = range(201, 210)
COPING, LAMP, LEAD, WHITE, GREEN, STEEL = 212, 214, 221, 222, 224, 227


def plots():
    from district import data

    rows = {r[0]: r for _, r in register()["plots"] if r[0] in INFILL}
    rows.update({r[0]: r for r in data()["buildings"] if r[0] in EXCLUDE})
    for i, uid in enumerate(DATA):
        row = rows[uid]
        a, b = row[1][0][1:3] if uid == HAMILTON else row[1][0][:2]
        yield (
            uid,
            Frame(*a, atan2(b[1] - a[1], b[0] - a[0]), 60440 + 3 * i),
            polygon(row),
            row[1][0],
        )


def mass(p, z0, z1, m, key, roof=None):
    r = list(p.exterior.coords)[:-1]
    hi = [(*pt, z1) for pt in r]
    shell([(*pt, z0) for pt in r], hi, m, key)
    if roof is not None:
        cap([hi], roof, key)


def ends(ring, key):
    for a, b in pairwise([*ring, ring[0]]):
        yield Frame(*a, atan2(b[1] - a[1], b[0] - a[0]), key), dist(a, b)


def grille(f, x, y, z, w, h, count, m):
    f.wall(x, y, z, w, h, BLACK)
    for j in range(count):
        f.wall(x, y - 0.013, z + (j + 0.16) * h / count, w, 0.57 * h / count, m)


def plant(f, uid):
    _, deck, x, y, w, d, h = DATA[uid]
    home = uid == HAMILTON
    g = f.at(x, y)
    g.b(0, 0, deck - 0.037, w, d, h - deck - 0.013, BRICK if home else IVORY)
    g.b(0, 0, h - 0.131, w + 0.165, d + 0.151, 0.135, LEAD)
    g.flat(0, 0, h + 0.009, w - 0.247, d - 0.272, SLATE)
    for j in range(4):
        length, depth = (w, d) if j % 2 == 0 else (d, w)
        a = g.at(0, 0, j * pi / 2).at(0, -depth / 2)
        a.b(0, 0, deck, length + 0.015, 0.11, 0.168, IRON)
        if j in (0, 2):
            grille(
                a,
                -0.214 * w,
                -0.009,
                deck + 0.307,
                w * 0.299,
                min(0.901, h - deck - 0.55),
                7,
                IRON,
            )
            a.wall(0.31 * w, -0.011, deck + 0.145, 1.062, h - deck - 0.357, LEAD)
            a.wall(0.31 * w, -0.019, deck + 0.211, 0.942, h - deck - 0.488, IRON)
        else:
            for v in (-0.218, 0.218):
                grille(
                    a,
                    v * length,
                    -0.015,
                    deck + 0.365,
                    0.272 * length,
                    min(0.69, h - deck - 0.536),
                    6,
                    STEEL,
                )
    for s in (-1, 1):
        u = 1.095 * s
        g.b(u, 0.022, h + 0.007, 1.385, 1.296, 0.144 if home else 0.258, IRON)
        z = h + (0.15 if home else 0.263)
        casting(g).lathe(
            u, 0.022, [(z, 0.503), (z + 0.084, 0.507), (z + 0.114, 0.459)], STEEL, 12
        )
        g.flat(u, 0.022, z + 0.067, 0.908, 0.915, BLACK)
        for k in range(-3, 4):
            g.flat(
                u,
                k * 0.116 + 0.022,
                z + 0.123,
                0.659 if abs(k) == 3 else 0.834,
                0.026,
                STEEL,
            )
    if not home:
        g.b(0.83, -1.261, h + 0.01, 0.071, 0.071, 0.603, IRON)
        for z in (0.328, 0.464):
            g.b(0.829, -1.261, h + z, 0.541, 0.025, 0.022, STEEL)
        g.b(0, d * 0.303, h + 0.017, w * 0.527, 0.084, 0.077, STEEL)


def roofline(f, w, z, home):
    # Low parapet with an independent drip, roof-side return and coping.
    f.b(w / 2, 0.135, z - 0.431, w - 0.046, 0.192, 0.759, BRICK if home else CHALK)
    f.b(w / 2, 0.13, z + 0.316, w - 0.021, 0.243, 0.079, COPING if home else LEAD)
    f.b(w / 2, 0.077, z - 0.467, w - 0.081, 0.075, 0.054, IRON)


def window(g, x, y, z, w, h, m=CHALK, split=0.382, door=False):
    # Recess and double light. An opening leaf has an external meeting stile.
    g.wall(x, y, z, w, h, BLACK)
    mat = ROOM if (g.k + int(z * 1.44) + int(x * 2.18)) % 5 < 2 else GLASS
    g.wall(x, y - 0.012, z + 0.048, w - 0.109, h - 0.091, mat)
    for side in (-1, 1):
        g.wall(x + side * (w / 2 - 0.028), y - 0.024, z + 0.01, 0.051, h - 0.022, m)
    u = x + (split - 0.5) * w
    g.wall(u, y - 0.028, z, 0.052, h, m)
    g.wall(x, y - 0.023, z + h - 0.051, w, 0.048, m)
    g.wall(x, y - 0.023, z + 0.005, w, 0.047, m)
    if not door:
        g.wall(x + split * w / 2, y - 0.027, z + 0.672 * h, w * (1 - split), 0.042, m)
    else:
        g.wall(x - w * 0.32, y - 0.032, z + 0.312, w * 0.324, 0.035, m)


def gallery(f, w, z, pitch, index):
    # Open floor slab, balcony door, contrasting fascia, rails and side reveals.
    g = f.at(0, 0, index=index % 3)
    window(g, w * 0.5, 1.148, z + 0.082, w - 0.245, 2.064, IVORY, 0.375, True)
    g.wall(w / 2, 1.16, z + 2.155, w, pitch - 2.129, IRON)
    g.flat(w / 2, 0.657, z + 0.038, w, 1.21, COPING)
    g.flat(w / 2, 0.628, z - 0.093, w, 1.173, IRON)
    g.wall(w / 2, 0.037, z - 0.097, w, 0.142, CHALK)
    g.wall(w / 2, 0.091, z + 0.105, w - 0.067, 0.773, IRON)
    g.wall(w / 2, 0.083, z + 0.146, w - 0.189, 0.687, LEAD)
    g.wall(w / 2, 0.071, z + 0.86, w - 0.026, 0.054, STEEL)
    for u in (0.059, 0.49 * w, w - 0.054):
        g.wall(u, 0.051, z + 0.042, 0.039, 1.051, SILVER)
    g.wall(w / 2, 0.041, z + 1.044, w, 0.057, CHALK)
    g.flat(w / 2, 0.064, z + 1.102, w, 0.084, STEEL)
    if index % 13 == 2:
        # Small planter behind a handful of guards.
        g.b(0.728, 0.353, z + 0.73, 0.684, 0.292, 0.225, BROWN)
        g.b(0.712, 0.337, z + 0.937, 0.603, 0.266, 0.141, 210)


def longside(f, w, z0, h, face):
    # Three flats per long side. Project the room bays forward on either side
    # of the inset balcony. The long reveals span every floor.
    pitch = (h - 0.292 - z0) / 20
    left = 1.065
    module = (w - 2 * left) / 3
    for k in range(3):
        g = f.at(left + k * module, 0)
        gap = module * 0.326
        a = (module - gap) * 0.5
        for side in (0, 1):
            offset = 0 if not side else a + gap
            centre = offset + a / 2
            g.b(centre, 0.736, z0 - 0.067, a, 1.13, h - z0 - 0.015, CHALK)
            g.b(offset + 0.062, 0.143, z0 - 0.052, 0.126, 0.121, h - z0 - 0.062, IVORY)
            for j in range(20):
                z = z0 + j * pitch
                t = g.at(0, 0, index=(j + k * 2 + face + side) % 3)
                window(
                    t,
                    centre + 0.018,
                    0.117,
                    z + 0.683,
                    a - 0.394,
                    1.528,
                    IVORY,
                    0.363 if side else 0.637,
                )
                t.wall(centre, 0.146, z + 0.556, a - 0.326, 0.133, IRON)
                t.flat(centre, 0.092, z + 0.681, a - 0.312, 0.158, STEEL)
                t.wall(centre, 0.149, z + pitch - 0.087, a - 0.132, 0.042, COPING)
        for x in (a - 0.04, a + gap + 0.04):
            g.b(x, 0.639, z0 - 0.132, 0.139, 1.228, h - z0 + 0.106, IVORY)
            g.wall(x, 0.014, z0, 0.036, h - z0 - 0.204, STEEL)
        for j in range(20):
            gallery(g.at(a, 0), gap, z0 + j * pitch, pitch, face * 4 + k * 20 + j)
    f.b(w / 2, 0.58, h - 0.374, w - 0.257, 1.145, 0.309, CHALK)


def shortside(f, w, z0, h, south):
    pitch = (h - 0.292 - z0) / 20
    f.b(w / 2, 0.779, z0 - 0.043, w - 1.881, 1.098, h - z0 - 0.081, CHALK)
    for a in (0.125, 0.875):
        x = a * w
        f.b(x, 0.139, z0 - 0.024, w * 0.142, 0.199, h - z0 - 0.036, IVORY)
        f.wall(x, 0.021, z0 + 0.081, 0.095, h - z0 - 0.382, COPING)
    for a in (0.224, 0.392, 0.608, 0.776):
        f.b(w * a, 0.19, z0, 0.144, 0.267, h - z0 - 0.082, WHITE)
    for u in (0.309, 0.691):
        for j in range(20):
            z = z0 + j * pitch
            g = f.at(0, 0, index=(j + int(u * 13)) % 3)
            window(g, u * w, 0.151, z + 0.643, 2.483, 1.624, IVORY, 0.375)
            g.wall(u * w, 0.18, z + 0.528, 2.543, 0.113, LEAD)
            g.wall(u * w, 0.125, z + pitch - 0.084, 0.16 * w, 0.042, COPING)
    # Staggered stair landing lights on the end nearest the lift overrun.
    f.b(w / 2, 0.194, z0, 2.77, 0.192, h - z0 - 0.196, IRON if south else IVORY)
    for j in range(20):
        z = z0 + j * pitch
        if south:
            g = f.at(0, 0, index=1)
            g.wall(w / 2, 0.088, z + 0.553, 1.411, 1.627, GLASS)
            g.wall(w / 2, 0.067, z + 0.55, 0.049, 1.633, STEEL)
            g.wall(w / 2, 0.063, z + 1.566, 1.415, 0.037, STEEL)
            g.flat(w / 2, 0.093, z + 0.56, 1.512, 0.167, IRON)
        else:
            window(f, w / 2, 0.048, z + 0.777, 1.948, 1.453, IVORY, 0.481)
        f.wall(w / 2, 0.053, z + 0.28, 2.743, 0.024, LEAD)


def entrance(g, uid, z0):
    name = DATA[uid][0]
    home = uid == HAMILTON
    metal = BRONZE if home else IRON
    # Central pairs of doors, side lights and a deep shelter.
    g.b(0, 0.402, 0.19, 4.598, 0.171, z0 - 0.193, BLACK)
    for side in (-1, 1):
        window(g, side * 1.625, 0.288, 0.416, 1.029, 1.971, metal)
        g.wall(side * 0.519, 0.248, 0.297, 0.994, 2.126, ROOM)
        g.wall(side * 0.519, 0.227, 0.348, 0.844, 0.208, metal)
        for x in (0.484, 0.986):
            g.b(side * x, 0.226, 0.29, 0.046, 0.06, 2.146, metal)
        g.b(side * 0.124, 0.155, 0.942, 0.034, 0.046, 0.661, BRONZE if home else SILVER)
        for z in (0.968, 1.546):
            g.b(side * 0.124, 0.191, z, 0.033, 0.138, 0.027, STEEL)
        g.b(
            side * 2.242, 0.132, 0.164, 0.247, 0.821, z0 - 0.1, BRICK if home else CHALK
        )
        g.b(side * 2.248, -0.316, 1.835, 0.155, 0.111, 0.332, IRON)
        g.wall(side * 2.248, -0.379, 1.889, 0.128, 0.231, LAMP)
    g.b(0, 0.212, 0.214, 0.071, 0.069, 2.328, metal)
    g.b(0, 0.234, 2.421, 4.325, 0.092, 0.123, metal)
    g.b(0, -0.661, 2.556, 5.416, 1.916, 0.207, metal)
    g.b(0, -0.694, 2.716, 5.523, 1.958, 0.103, COPING if home else STEEL)
    g.b(0, -1.592, 2.515, 5.217, 0.225, 0.387, BLACK)
    g.sign(name, 0, -1.717, 2.627, 3.788, 0.153, BRONZE if home else WHITE)
    g.flat(0, -0.745, 2.538, 1.862, 0.126, LAMP)
    g.b(0, 0.109, 0.156, 4.49, 0.913, 0.104, STONE)
    g.flat(0, -0.161, 0.269, 2.088, 0.349, IRON)
    for j in range(-7, 8):
        g.flat(j * 0.136, -0.148, 0.271, 0.019, 0.29, STEEL)
    for x in (-1.089, 1.089):
        g.b(x, -0.479, 2.395, 0.044, 1.256, 0.164, IRON)


def pavement(f, uid, w):
    # Keep the estate stairs and canopies short of the nearest service lane.
    reach = {
        WILMCOTE: 3.021,
        BRINKLOW: 4.674,
        POLESWORTH: 5.342,
        OVERSLEY: 5.362,
        HAMILTON: 7.941,
    }[uid]
    g = f.at(w / 2, 0)
    bearing = 61000 + round((g.a % pi) * 360 / pi)
    apron = min(1.739, reach - 0.802)
    g.flat(
        0,
        -apron / 2 + 0.252,
        0.143,
        w - (3.28 if uid == BRINKLOW else 1.12 if uid == POLESWORTH else 0.671),
        apron + 0.51,
        PAVING,
        bearing,
    )
    g.flat(0, -0.724, 0.151, w - 0.722, 0.224, GRANITE, bearing)
    g.flat(0, -0.538, 0.155, w - 0.752, 0.057, IRON)
    g.flat(0, -reach * 0.5, 0.168, 4.733, reach, GRANITE, bearing)
    g.flat(0, -reach * 0.5, 0.174, 4.276, reach - 0.081, PAVING, bearing)
    g.flat(0, -0.873, 0.178, 2.676, 0.15, IRON)
    for j in range(-17, 18):
        g.flat(j * 0.073, -0.877, 0.181, 0.034, 0.128, STEEL)
    for side in (-1, 1):
        x = side * (3.383 if uid != HAMILTON else 3.411)
        y = -1.759 if uid == WILMCOTE else -2.021
        g.b(x, y, 0.031, 1.53, 0.863, 0.588, BRICK if uid == HAMILTON else STONE)
        g.b(x, y, 0.597, 1.601, 0.939, 0.092, COPING)
        g.flat(x, y, 0.693, 1.427, 0.752, BROWN)
        for s in (-1, 1):
            shrub(g, x + 0.361 * s, y, 0.669, 1.02, 0.897, 0.784)
    if uid == HAMILTON:
        # North approach and residents' garden wall.
        for side in (-1, 1):
            x = side * 3.693
            g.b(x, -6.927, 0.024, 2.64, 0.328, 0.881, BRICK)
            g.b(x, -6.927, 0.902, 2.727, 0.397, 0.089, COPING)
            g.b(side * 2.457, -6.927, 0.019, 0.464, 0.464, 1.447, BRICK)
            g.b(side * 2.457, -6.927, 1.443, 0.51, 0.51, 0.115, STONE)
            for i in range(13):
                g.b(x + (i - 6) * 0.182, -6.934, 0.981, 0.027, 0.032, 0.496, IRON)
            g.b(x, -6.929, 1.406, 2.411, 0.042, 0.038, IRON)
            g.flat(side * 3.654, -4.595, 0.083, 2.47, 3.872, 2)
            for i in range(3):
                shrub(
                    g,
                    side * 3.59,
                    -5.875 + i * 0.925,
                    0.078,
                    1.399,
                    1.342,
                    0.914 + 0.097 * i,
                )
    if uid == POLESWORTH:
        # Retain the eastern approach, set the cycle stand 2.68 m inside
        # its tagged position so the service lane keeps its full width.
        g = g.at(-2.68, 0)
        g.flat(17.51, 26.16, 0.142, 1.884, 2.26, PAVING, bearing)
        for i in range(3):
            y = 25.394 + i * 0.762
            for x in (16.968, 17.995):
                g.b(x, y, 0.091, 0.054, 0.056, 0.847, IRON)
            g.b(17.482, y, 0.91, 1.073, 0.055, 0.054, STEEL)


def lower(f, w, uid, z0, entry):
    home = uid == HAMILTON
    paint = BRICK if home else STONE
    f.b(w / 2, 0.349, 0.089, w - 0.265, 0.219, 0.315, BROWN if home else COPING)
    f.b(w / 2, 0.24, z0 - 0.296, w - 0.245, 0.334, 0.314, BRICK if home else IVORY)
    if entry:
        entrance(f.at(w / 2, 0), uid, z0)
        pavement(f, uid, w)
    lo = 0.723
    runs = ((lo, w / 2 - 2.561), (w / 2 + 2.561, w - lo)) if entry else ((lo, w - lo),)
    for a, b in runs:
        bays = max(1, round((b - a) / 2.956))
        for j in range(bays):
            size = (b - a) / bays
            x = a + (j + 0.5) * size
            if j == 1 and b - a > 8.25:
                grille(f, x, 0.207, 0.716, size - 0.456, 1.567, 10, IRON)
            else:
                window(f, x, 0.194, 0.667, size - 0.446, 1.629, IRON if home else CHALK)
                f.b(x, 0.207, 0.596, size - 0.363, 0.245, 0.078, COPING)
            f.b(x - size * 0.5, 0.229, 0.162, 0.23, 0.358, z0 - 0.274, paint)
        f.b(b, 0.201, 0.186, 0.241, 0.331, z0 - 0.293, paint)


def estate(uid, f, p, ring):
    z = DATA[uid][1]
    z0 = 3.325
    mass(p.buffer(-0.351, join_style="mitre"), 0.002, z0, STONE, f.k)
    mass(p.buffer(-1.214, join_style="mitre"), z0 - 0.05, z - 0.144, IRON, f.k)
    lid = p.buffer(-0.075, join_style="mitre")
    mass(lid, z - 0.153, z, CHALK, f.k, SLATE)
    # Soffit over the setback ground floor.
    cap([[(*pt, z0 - 0.053) for pt in list(lid.exterior.coords)[:-1]]], COPING, f.k)
    for j, (g, w) in enumerate(ends(ring, f.k)):
        lower(g, w, uid, z0, j == 0)
        g.b(0.587, 0.628, 0.028, 1.051, 1.118, z - 0.114, CHALK)
        g.b(0.153, 0.083, z0 - 0.016, 0.091, 0.064, z - z0 - 0.207, IVORY)
        if j % 2:
            longside(g, w, z0, z, j)
        else:
            shortside(g, w, z0, z, j == 0)
        roofline(g, w, z, False)
    plant(f, uid)


def brick_face(f, w, z0, h, face):
    # Vicarage Gate has narrow dark vertical lights, brick piers and recesses
    # deep enough for the south-facing living-room balconies.
    pitch = (h - 0.327 - z0) / 10
    count = round((w - 0.946) / 2.687)
    balcony = face in (1, 3)
    width = (w - 1.05) / count
    for k in range(count):
        x = 0.525 + (k + 0.5) * width
        centre = balcony and k == count // 2
        g = f.at(x, 0)
        if centre:
            # Recessed door and shallow metal guards between projecting brick cheeks.
            g.b(0, 0.927, z0 - 0.023, width, 0.456, h - z0 - 0.019, BRICK)
            for j in range(10):
                z = z0 + j * pitch
                t = g.at(0, 0, index=j % 3)
                window(t, 0, 0.664, z + 0.122, width - 0.279, 2.092, IRON, 0.391, True)
                t.b(0, 0.19, z - 0.099, width, 0.997, 0.194, COPING)
                t.b(0, -0.267, z + 0.076, width - 0.081, 0.097, 0.35, BRICK)
                t.b(0, -0.272, z + 1.077, width - 0.063, 0.052, 0.063, IRON)
                for a in range(10):
                    t.wall(
                        (a - 4.5) * (width - 0.129) / 10,
                        -0.287,
                        z + 0.402,
                        0.027,
                        0.706,
                        IRON,
                    )
        else:
            g.b(0, 0.808, z0 - 0.043, width, 1.221, h - z0 - 0.067, BROWN)
            gap = width * (0.785 if face in (0, 4, 7) else 0.656)
            for j in range(10):
                z = z0 + j * pitch
                t = g.at(0, 0, index=(j + k) % 3)
                window(
                    t, 0, 0.164, z + 0.586, gap, 1.915, BLACK, 0.25 if k % 2 else 0.667
                )
                t.wall(0, 0.136, z + 0.083, gap, 0.459, IRON)
                t.flat(0, 0.139, z + 0.562, gap + 0.117, 0.158, LEAD)
                t.wall(0, 0.128, z + 0.536, gap + 0.113, 0.056, COPING)
        if k:
            # Keep the piers unbroken across storeys.
            g.b(-width / 2, 0.164, z0 - 0.067, 0.483, 0.605, h - z0 + 0.226, BRICK)
            g.wall(-width / 2 + 0.14, -0.151, z0, 0.046, h - z0 - 0.019, BROWN)
            g.b(-width / 2, 0.143, h + 0.082, 0.534, 0.702, 0.101, COPING)
    for x in (0.239, w - 0.239):
        f.b(x, 0.297, z0 - 0.103, 0.592, 0.858, h - z0 + 0.208, BRICK)
    f.b(w / 2, 0.579, h - 0.373, w - 0.577, 1.031, 0.315, BRICK)


def motor_court(f):
    # The 1 m survey resolves a low, long return to the west of the T.
    # The division into lock-ups and the planting beds are estimates.
    g = f.at(-5.883, 19.46, -pi / 2, index=3)
    g.flat(
        18.18, -2.591, 0.138, 37.55, 5.798, PAVING, 61000 + round((g.a % pi) * 360 / pi)
    )
    for off, count in ((0, 8), (26.574, 3)):
        a = g.at(off, 0)
        w = 2.79 * count
        a.b(w * 0.5, 2.564, 0.025, w, 5.127, 2.311, BROWN)
        a.b(w * 0.5, 2.545, 2.315, w + 0.114, 5.362, 0.173, LEAD)
        a.b(w * 0.5, -0.076, 2.194, w, 0.219, 0.183, IRON)
        for j in range(count):
            x = 2.79 * (j + 0.5)
            a.wall(x, -0.022, 0.152, 2.542, 2.041, BLACK)
            a.wall(x, -0.051, 0.174, 2.439, 1.923, IVORY if j % 3 else CHALK)
            for k in range(11):
                a.wall(x + (k - 5) * 0.207, -0.068, 0.207, 0.019, 1.836, STEEL)
            a.wall(x, -0.082, 0.94, 0.217, 0.047, IRON)
            a.b(x - 1.371, -0.027, 0.025, 0.178, 0.192, 2.245, BRICK)
        for x in (0.107, w - 0.108):
            a.b(x, -0.176, 0.138, 0.071, 0.079, 2.182, IRON)
    # Communal garden in the angle of the two wings. Keep both approaches open.
    f.flat(7.42, -8.412, 0.081, 11.818, 15.711, 2)
    f.flat(7.1, -2.277, 0.122, 12.518, 2.791, PAVING)
    f.flat(11.831, -7.114, 0.124, 1.246, 8.017, PAVING)
    for x in (4.143, 8.342):
        f.b(x, -3.316, 0.429, 1.744, 0.464, 0.103, WOOD)
        f.b(x, -3.515, 0.528, 1.704, 0.084, 0.391, WOOD)
        for s in (-1, 1):
            f.b(x + s * 0.612, -3.319, 0.061, 0.066, 0.338, 0.437, IRON)
    for x, y, turn in ((2.183, -6.564, pi / 2), (6.761, -13.811, 0)):
        a = f.at(x, y, turn)
        a.b(0, 0, 0.063, 5.421, 1.124, 0.314, BRICK)
        a.flat(0, 0, 0.389, 5.207, 0.977, BROWN)
        for j in range(5):
            shrub(a, (j - 2) * 1.02, 0.036, 0.354, 1.31, 1.196, 0.861 + 0.24 * (j % 2))
    for j, (x, y, h, r) in enumerate(
        (
            (-4.05, 22.84, 15.42, 2.984),
            (9.07, 23.16, 14.72, 2.965),
            (6.43, -19.91, 12.85, 3.289),
        )
    ):
        crown(*f.p(x, y, 0.048), h, r, 37051 + j)


def mansion(f, p, ring):
    z = DATA[HAMILTON][1]
    z0 = 3.286
    mass(p.buffer(-0.339, join_style="mitre"), 0.023, z0, BRICK, f.k)
    mass(p.buffer(-1.051, join_style="mitre"), z0 - 0.09, z - 0.151, BROWN, f.k)
    mass(p, z - 0.189, z, BRICK, f.k, SLATE)
    cap([[(*pt, z0 - 0.111) for pt in list(p.exterior.coords)[:-1]]], COPING, f.k)
    for j, (g, w) in enumerate(ends(ring, f.k)):
        lower(g, w, HAMILTON, z0, j == 5)
        brick_face(g, w, z0, z, j)
        roofline(g, w, z, True)
    plant(f, HAMILTON)
    motor_court(f)


def run():
    for uid, f, p, ring in plots():
        if uid == HAMILTON:
            mansion(f, p, ring)
        else:
            estate(uid, f, p, ring)


CAMERAS = [
    ("Woodchester Square", (-7430.09, 1276.38, 11.17), (-7469.93, 1330.1, 27.17), 53),
    ("Wilmcote approach", (-7453.18, 1304.77, 1.86), (-7469.33, 1318.35, 4.377), 42),
    ("Brinklow House", (-7431.71, 1134.02, 7.1), (-7473.17, 1178.44, 26.82), 58),
    (
        "Balconies at Torquay Street",
        (-7440.32, 1168.45, 19.8),
        (-7468.27, 1187.65, 21.72),
        45,
    ),
    ("Alfred Road", (-7567.65, 1226.01, 4.38), (-7581.5, 1285.77, 26.28), 58),
    ("Oversley House", (-7633.08, 1231.88, 1.89), (-7657.53, 1244.63, 5.43), 44),
    (
        "Warwick and Brindley",
        (-7534.97, 1098.18, 113.93),
        (-7468.71, 1334.14, 32.44),
        55,
    ),
    ("Vicarage Gate", (-7461.95, -567.41, 2.35), (-7422.53, -595.67, 14.236), 46),
    ("Hamilton entrance", (-7435.26, -570.35, 1.86), (-7424.08, -582.38, 4.415), 43),
    (
        "Hamilton House, south",
        (-7410.93, -651.26, 12.637),
        (-7420.43, -599.67, 15.1),
        44,
    ),
]
