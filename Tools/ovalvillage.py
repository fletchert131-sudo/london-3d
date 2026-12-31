"""Kennington gasworks, looking north from The Oval. Units in metres.

Use the four parcel axes and the old guide frame as independent datums. Floors
above the retail base follow the stepped outlines of the apartment locators.
"""

from itertools import pairwise
from math import atan2, cos, hypot, pi, sin, tau

from fulham import Frame
from mesh import cap, tri
from oval import GAS
from shapely import get_parts
from shapely.geometry import Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union
from shrubs import shrub

EXCLUDE = {17187649, 1228899476, 1228899477, 1228899478}
SITE = Frame(GAS.x, GAS.y, 0, 59800)
HALO = SITE
WORKS = SITE.at(-115.75, 32.93, 0.26605411, 10)
PINNACLE = SITE.at(-90.1, 39.92, 0.25579561, 20)
JUNIPER = SITE.at(-36.65, 113.1, 0.08177033, 30)
PHOENIX = SITE.at(-146.44, 119.30, 0.04871708, 40)
RED, STOCK, BUFF, CLAY, BROWN = range(196, 201)
LIT, RECESS, IVORY, STEEL, DARK, SILVER, PANE, BRONZE, CHALK, FIR = range(201, 211)
CAMERAS = [
    SITE.view("Oval Village", (42, -114, 109), (-51, 64, 23), 45),
    SITE.view("The Halo", (55, -86, 57), (0, 0, 19), 40),
    SITE.view("Gasholder Place", (-35, 69, 1.83), (-62, 88, 22), 64),
    SITE.view("Juniper Gardens", (-39, 81, 7), (-14, 130, 21), 58),
    SITE.view("Phoenix Court", (-88, 197.8, 13), (-103, 149, 19), 51),
    WORKS.view("Vauxhall Street", (-13, -16, 2.1), (3, 21, 11), 46),
]


def contours(shape):
    for p in get_parts(shape):
        if not isinstance(p, Polygon) or p.area < 0.002:
            continue
        q = orient(p, 1.0)
        yield [q.exterior, *q.interiors]


def rim(f, shape):
    for group in contours(shape):
        for ring in group:
            xy = list(ring.coords)
            # GEOS may begin a closed ring in the middle of a straight facade.
            while len(xy) > 4:
                (ax, ay), (bx, by), (cx, cy) = xy[-2], xy[0], xy[1]
                if abs((bx - ax) * (cy - ay) - (by - ay) * (cx - ax)) > 1e-6:
                    break
                xy = xy[1:-1] + xy[1:2]
            for (x, y), (a, b) in pairwise(xy):
                width = hypot(a - x, b - y)
                if width > 0.001:
                    yield f.at((x + a) * 0.5, (y + b) * 0.5, atan2(b - y, a - x)), width


def lid(f, shape, z, colour):
    for group in contours(shape):
        cap(
            [[f.p(x, y, z) for x, y in ring.coords[:-1]] for ring in group], colour, f.k
        )


def band(f, span, z, height, reach, colour):
    """Continuous projecting sill with a soffit and top flashing."""
    f.wall(0, -reach, z, span, height, colour)
    f.flat(0, -reach * 0.5, z + height, span, reach, colour)
    f.flat(0, -reach * 0.5, z, span, reach, STEEL)


def pier(f, x, z, w, h, depth, colour):
    f.wall(x, -depth, z, w, h, colour)
    for end in (x - w * 0.5, x + w * 0.5):
        f.plate(
            (end, 0, z), (end, -depth, z), (end, -depth, z + h), (end, 0, z + h), colour
        )


def rail(f, w, z, colour, n):
    f.wall(0, 0, z + 0.94, w, 0.065, colour)
    f.wall(0, 0, z + 0.09, w, 0.055, colour)
    for i in range(n + 1):
        f.wall((w - 0.04) * (i / n - 0.5), -0.006, z, 0.036, 0.99, colour)


def balcony(f, w, z, depth, colour):
    f.b(0, -depth * 0.5, z - 0.129, w, depth, 0.137, STEEL)
    rail(f.at(0, -depth + 0.043), w - 0.09, z + 0.008, colour, 10)
    for sign in (-1, 1):
        rail(
            f.at(sign * (w * 0.5 - 0.045), -depth * 0.5, pi * 0.5),
            depth - 0.09,
            z + 0.008,
            colour,
            3,
        )


def blades(f, span, y, z, h, count, colour):
    for j in range(count):
        f.wall(
            0, y, z + h * (j + 0.5) / count, span, min(0.054, h * 0.44 / count), colour
        )


def plantroom(f, x, y, w, d, z, h):
    f.b(x, y, z, w, d, h, STEEL)
    f.b(x, y, z + h, w + 0.31, d + 0.31, 0.13, SILVER)
    for g, span in rim(f, box(x - w / 2, y - d / 2, x + w / 2, y + d / 2)):
        blades(g, span - 0.42, -0.028, z + 0.24, h - 0.43, 10, RECESS)
        for i in (-1, 1):
            g.wall(i * span * 0.25, -0.038, z, 0.13, h, STEEL)
    for i in range(3):
        f.b(x + w * (i - 1) * 0.27, y, z + h + 0.13, 1.14, 1.17, 0.44, STEEL)
        f.flat(x + w * (i - 1) * 0.27, y, z + h + 0.58, 0.99, 1.02, DARK)


def planter(f, x, y, z, w, count):
    f.b(x, y, z, w, 1.17, 0.48, BROWN)
    f.flat(x, y, z + 0.488, w - 0.18, 1.02, FIR)
    for i in range(count):
        shrub(
            f,
            x + w * ((i + 0.5) / count - 0.5),
            y,
            z + 0.47,
            w / count,
            1.03,
            0.93 + 0.27 * sin(4 * i + x),
        )


def portal(f, w, height, label):
    """Glazing return, double leaf, transom and projecting canopy."""
    f.b(0, -0.29, height - 0.87, w + 0.06, 0.58, 0.76, STEEL)
    f.flat(0, -0.32, height - 0.875, w - 0.2, 0.46, IVORY)
    f.sign(label, 0, -0.6, height - 0.68, w * 0.82, 0.346, CHALK, 0.102)
    for sign in (-1, 1):
        f.b(sign * (w * 0.5 - 0.09), -0.235, 0.08, 0.17, 0.47, height - 0.95, BRONZE)
        f.wall(sign * 0.531, -0.136, 0.16, 1.02, 2.32, PANE)
        f.b(sign * 0.118, -0.194, 0.82, 0.037, 0.085, 0.68, SILVER)
    f.wall(0, -0.151, 2.47, w - 0.39, 0.115, BRONZE)
    f.b(0, -0.193, 0.12, 0.054, 0.084, 2.37, STEEL)
    f.wall(0, -0.119, 0.09, w - 0.33, 0.185, STEEL)


def lobby(f, w, h, brick, label=None, grid=3.74):
    f.wall(0, 0, -0.05, w, h + 0.05, brick)
    if w < 2.35:
        return
    n = max(1, round(w / grid))
    if label and n % 2 == 0:
        n -= 1
    a = w / n
    band(f, w, h - 0.34, 0.28, 0.26, IVORY)
    f.wall(0, -0.024, 0.091, w, 0.29, STEEL)
    for i in range(n):
        g = f.at((i + 0.5 - n * 0.5) * a, 0)
        g.wall(0, -0.045, 0.38, a - 0.4, h - 0.86, PANE)
        g.wall(0, -0.069, h - 1.19, a - 0.39, 0.084, STEEL)
        if label and i == n // 2:
            portal(g, a - 0.38, h - 0.36, label)
        else:
            g.wall(0, -0.078, 0.32, 0.094, h - 0.77, STEEL)
            g.wall(0, -0.097, 0.53, a - 0.42, 0.064, BRONZE)
        if i:
            pier(g, -a * 0.5, 0.11, 0.4, h - 0.46, 0.235, brick)
    for s in (-1, 1):
        pier(f, s * (w * 0.5 - 0.1), 0.11, 0.2, h - 0.46, 0.235, brick)


def works():
    # Vauxhall Street elevation. Five open office floors over reception.
    shape = box(1.15, 1.73, 24.75, 64.92)
    base, step = 4.87, 3.92
    top = base + 5 * step
    for i, (g, w) in enumerate(rim(WORKS, shape)):
        west = cos(g.a - WORKS.a + pi / 2) > 0.99
        lobby(g, w, base, BROWN, "OVAL WORKS" if west else None, 4.75)
        n = round(w / 4.25)
        pitch = w / n
        g.wall(0, 0, base, w, top - base + 0.61, BROWN)
        for j in range(n):
            x = (j + 0.5 - 0.5 * n) * pitch
            s = g.at(x, 0, index=1 + j % 7)
            s.wall(0, -0.046, base, pitch - 0.61, 5 * step, PANE)
            for t in (-1.5, -0.5, 0.5, 1.5):
                s.wall(t * (pitch - 0.59) * 0.25, -0.092, base, 0.083, 5 * step, STEEL)
            for k in range(5):
                z = base + step * k
                s.wall(0, -0.126, z + 0.87, pitch - 0.55, 0.068, STEEL)
                s.wall(0, -0.126, z + step - 0.85, pitch - 0.55, 0.075, STEEL)
                if (i + 2 * j + 3 * k) % 6 == 2:
                    s.wall(0.16, -0.083, z + step - 1.17, pitch - 0.98, 0.84, 198)
            if j:
                pier(s, -pitch * 0.5, base, 0.62, top - base, 0.405, BROWN)
                s.wall(-pitch * 0.5, -0.413, base, 0.092, top - base, STOCK)
        for k in range(6):
            z = base + step * k
            band(g, w, z - 0.17, 0.43, 0.427, BUFF)
            g.wall(0, -0.453, z - 0.142, w, 0.057, STEEL)
        for side in (-1, 1):
            pier(g, side * (w * 0.5 - 0.18), base, 0.36, top - base, 0.409, BROWN)
        band(g, w, top + 0.48, 0.175, 0.46, IVORY)
        rail(g.at(0, 0.06), w - 0.21, top + 0.63, STEEL, round(w / 0.56))
        if west:
            fascia = g.at(w * 0.5 - 1.04, -0.51)
            fascia.b(0, 0, 9.35, 1.31, 0.27, 13.41, STEEL)
            for j, ch in enumerate("OVAL WORKS"):
                if ch != " ":
                    fascia.sign(
                        ch, 0, -0.159, 21.22 - j * 1.257, 0.83, 0.896, CHALK, 0.12
                    )
    lid(WORKS, shape, top, BUFF)
    # Roof clubroom and screened services separated by a planted deck.
    room = box(4, 6.1, 19.5, 18.1)
    for g, w in rim(WORKS, room):
        g.wall(0, 0, top, w, 3.47, PANE)
        for i in range(10):
            pier(g, (i - 4.5) * w / 10, top, 0.102, 3.46, 0.136, STEEL)
    WORKS.b(11.75, 12.1, top + 3.44, 16.22, 12.76, 0.33, STEEL)
    plantroom(WORKS, 12.96, 44.1, 12.12, 22.4, top, 2.83)
    for x in (2.63, 22.08):
        planter(WORKS.at(x, 14.4, pi * 0.5), 0, 0, top, 19.78, 9)
    for j in range(6):
        for y in (20.5, 27.74):
            WORKS.b(6.49 + j * 2.46, y, top, 0.16, 0.16, 2.79, BRONZE)
        WORKS.b(6.49 + j * 2.46, 24.12, top + 2.76, 0.18, 7.62, 0.15, BRONZE)
    for j in range(9):
        WORKS.b(12.64, 20.73 + 0.84 * j, top + 2.91, 13.42, 0.12, 0.115, STEEL)


def diamond(f, z, w, h):
    """Four shallow folded facets in a spandrel panel."""
    c = f.p(0, -0.205, z + h / 2)
    points = [
        f.p(x, -0.122, z + y)
        for x, y in [(-w / 2, h / 2), (0, 0), (w / 2, h / 2), (0, h)]
    ]
    for j, b in enumerate(points):
        tri(points[j - 1], b, c, STEEL if j % 2 else BRONZE, f.k)


def bays(f, w, z, count, pitch, kind, wall, side):
    height = count * pitch
    f.wall(0, 0, z, w, height, wall)
    if w < 2.16:
        if kind == "juniper":
            for k in range(count):
                band(f, w, z + (k + 1) * pitch - 0.49, 0.407, 0.35, wall)
                f.wall(0, -0.361, z + (k + 1) * pitch - 0.31, w, 0.057, BUFF)
        return
    screen = kind == "ridge"
    curved = kind == "juniper"
    n = max(1, round(w / (3.44 if screen else 3.18)))
    a = w / n
    spacing = 0.29 if screen else 0.62 if curved else 0.51
    reach = 0.29 if curved else 0.188
    bronze = BRONZE if screen or curved else STEEL
    for j in range(n):
        bay = f.at((j + 0.5 - n * 0.5) * a, 0, index=(j + side * 3) % 9)
        bal = (
            n > 2 and (j + side) % 3 == 0 and abs(j + 0.5 - n * 0.5) * a < w / 2 - 1.85
        )
        glass = a - spacing
        bay.wall(0, -0.025, z, glass, height, DARK)
        bay.wall(0.189 * glass, -0.074, z, 0.086, height, bronze)
        if j:
            pier(bay, -a * 0.5, z, spacing, height, reach, wall)
            if screen:
                bay.wall(-a * 0.5, -reach - 0.009, z, 0.057, height, BRONZE)
            elif curved:
                bay.wall(-a * 0.5 + 0.22, -reach - 0.012, z, 0.098, height, BUFF)
        for level in range(count):
            h = z + pitch * level
            sill = 0.098 if bal else 0.275
            m = LIT if (j + side + level * 3) % 6 in (1, 2) else PANE
            bay.wall(0, -0.051, h + sill, glass - 0.1, pitch - sill - 0.53, m)
            bay.wall(0, -0.088, h + pitch - 0.95, glass - 0.01, 0.053, STEEL)
            if screen:
                diamond(bay, h + pitch - 0.508, glass - 0.28, 0.47)
            if bal:
                balcony(bay, glass + 0.15, h + 0.09, 1.345 if screen else 1.24, bronze)
    for end in (-1, 1):
        pier(f, end * (w * 0.5 - spacing * 0.25), z, spacing * 0.5, height, reach, wall)
    for k in range(count):
        h = z + k * pitch
        if curved:
            band(f, w, h + pitch - 0.49, 0.407, 0.35, wall)
            f.wall(0, -0.361, h + pitch - 0.31, w, 0.057, BUFF)
        elif not screen:
            band(f, w, h + pitch - 0.48, 0.368, 0.179, wall)
        else:
            f.wall(0, -0.109, h + 0.012, w, 0.055, BRONZE)
    band(f, w, z + height - 0.104, 0.136, reach + 0.052, IVORY if not screen else STEEL)


def tiers(f, levels, kind, base, step):
    """Stack nested floorplates and leave the podium gardens open to the sky."""
    z = base
    for j, (shape, storeys, material) in enumerate(levels):
        for i, (side, w) in enumerate(rim(f, shape)):
            bays(side, w, z, storeys, step, kind, material, i)
        z += storeys * step
        roof = shape
        if j + 1 < len(levels):
            nxt = levels[j + 1][0]
            assert nxt.difference(shape).area < 0.001
            roof = shape.difference(nxt)
        lid(f, roof, z, STEEL if j == len(levels) - 1 else BUFF)
        # Recessed inset parapets only along exposed edges.
        for g, w in rim(f, roof):
            if w > 1:
                g.wall(0, 0.097, z, w - 0.15, 0.47, material)
                g.flat(0, 0.097, z + 0.47, w - 0.15, 0.195, SILVER)
    return z


def pinnacle():
    # B1/B2. The cut-out between the wings faces Oval Works. The elongated
    # eastern spine loses its southern arm before the north tower steps in.
    shape = Polygon(
        [
            (8.47, 62.7),
            (8.47, 43.45),
            (28.41, 43.45),
            (28.41, 19.98),
            (1.3, 19.98),
            (1.3, 1.58),
            (45.12, 1.58),
            (45.12, 62.7),
        ]
    )
    for i, (g, w) in enumerate(rim(PINNACLE, shape)):
        lobby(g, w, 4.53, BROWN, "THE PINNACLE" if i == 7 else None)
    above = shape.intersection(box(7, 20, 46, 63))
    stages = [
        (shape, 8, BROWN),
        (above, 1, BROWN),
        (box(19.93, 43.45, 45.12, 62.7), 5, BROWN),
        (box(21.14, 44.22, 44.34, 62.03), 4, STEEL),
    ]
    top = tiers(PINNACLE, stages, "ridge", 4.53, 3.06)
    plantroom(PINNACLE, 32.42, 53.63, 9.32, 7.88, top, 2.17)
    z = 4.53 + 8 * 3.06
    for y in (3.69, 17.86):
        planter(PINNACLE, 16.01, y, z, 23.43, 7)
    plantroom(PINNACLE, 35.7, 10.28, 9.76, 9.87, z, 2.03)
    deck = PINNACLE.at(31.1, 31, pi / 2)
    planter(deck, 0, 0, z + 3.06, 15.86, 5)
    for i in range(4):
        deck.b(4.81 - i * 3.7, -4.2, z + 3.06, 1.91, 0.6, 0.39, STOCK)
    # Low green court in the western recess.
    PINNACLE.flat(18.54, 31.66, 0.118, 18.95, 21.54, BUFF)
    PINNACLE.flat(18.34, 31.81, 0.137, 11.92, 14.82, FIR)
    for i in (-1, 1):
        planter(PINNACLE, 18.42, 31.81 + i * 7.18, 0.14, 11.82, 6)


def juniper():
    # The southern corners turn towards Gasholder Place on a real radius.
    def round_wing(x0, y0, x1, y1, r=2.34):
        return box(x0 + r, y0 + r, x1 - r, y1 - r).buffer(r, quad_segs=5)

    tower = round_wing(0.84, 1.02, 24.48, 32.06)
    east = round_wing(36.03, 1.02, 56.93, 34.27)
    centre = box(12, 1.02, 47, 32.06)
    main = unary_union([tower, east, centre]).simplify(0.004)
    # Clip the north-east corner clear of the existing Kennington Lane tree.
    arm = Polygon(
        [(0.84, 23.84), (11.25, 23.84), (11.25, 65.21), (6.73, 70.76), (0.84, 70.76)]
    )
    shape = main.union(arm).simplify(0.004)
    for g, w in rim(JUNIPER, shape):
        lobby(
            g,
            w,
            4.61,
            RED,
            "JUNIPER GARDENS" if w > 38 and abs(g.a - JUNIPER.a) < 0.1 else None,
        )
    stages = [
        (shape, 4, RED),
        (main, 4, CLAY),
        (tower.union(east), 2, BUFF),
        (tower, 2, BUFF),
        (round_wing(1.72, 2.28, 23.38, 29.8), 4, BUFF),
    ]
    top = tiers(JUNIPER, stages, "juniper", 4.61, 2.905)
    plantroom(JUNIPER, 12.47, 15.3, 10.16, 13.56, top, 2.02)
    plantroom(JUNIPER, 46.1, 17.91, 7.27, 9.86, 4.61 + 10 * 2.905, 1.94)
    for x in (2.12, 9.89):
        planter(JUNIPER.at(x, 52.72, pi / 2), 0, 0, 4.61 + 4 * 2.905, 30.17, 9)
    for y in (5.71, 23.72):
        planter(JUNIPER, 30.14, y, 4.61 + 8 * 2.905, 8.27, 4)


def phoenix():
    base = 4.91
    # Preserve the exact retail datum and the mapped Tesco already in retailers.
    outline = Polygon(
        [
            (-12.52396, 62.03349),
            (-6.87506, 31.89264),
            (0, 0),
            (72.51158, 0.31922),
            (88.50501, 0),
            (88.50044, 46.72566),
            (89.04959, 64.56008),
            (16.33023, 63.47006),
        ]
    )
    for i, (g, w) in enumerate(rim(PHOENIX, outline)):
        if i == 6:
            g.wall(9.83 - w * 0.5, 0, -0.05, 10.72, base + 0.05, BROWN)
            # Kennington Lane looks west from the Cutlers Way corner.
            for start, end in ((0, 4.47), (15.19, w)):
                h = g.at((start + end - w) / 2, 0)
                lobby(h, end - start, base, STOCK)
            band(g.at(9.83 - w * 0.5, 0), 10.72, 4.44, 0.33, 0.49, IVORY)
        else:
            lobby(g, w, base, BROWN, "PHOENIX COURT" if i == 2 else None)
    outer = Polygon([(-11.28, 61.21), (0.92, 1.08), (87.42, 1.08), (87.42, 63.41)])
    court = Polygon([(11.51, 44.34), (17.04, 19.9), (67.12, 19.9), (67.12, 44.34)])
    ring = outer.difference(court)
    lid(PHOENIX, outline.difference(ring), base, BUFF)
    south = box(45.27, 1.08, 71.2, 19.9)
    levels = [
        (ring, 7, STOCK),
        (ring.intersection(box(5, 1, 88, 64)), 2, BUFF),
        (south, 4, STOCK),
        (box(46.34, 1.73, 70.1, 19.28), 3, BUFF),
    ]
    top = tiers(PHOENIX, levels, "court", base, 2.886)
    plantroom(PHOENIX, 58.7, 10.5, 9.44, 7.73, top, 2.13)
    lower = base + 9 * 2.886
    for x in (22.62, 69.72):
        plantroom(PHOENIX, x, 53.65, 11.22, 7.65, lower, 1.95)
    # Landscaped podium. Two paths enter the planted centre from the north court.
    PHOENIX.flat(41.53, 32.14, base + 0.034, 43.38, 18.55, FIR)
    for j in range(22):
        x = 19.84 + (j + 0.5) * 1.98
        PHOENIX.flat(x, 32.18 + sin(j * 0.32) * 2.41, base + 0.064, 1.986, 2.87, BUFF)
    for x in (24.12, 39.66, 55.26):
        for y in (25.09, 39.12):
            planter(PHOENIX, x, y, base + 0.038, 7.98, 5)
            PHOENIX.b(
                x,
                y + (1.16 if y < 30 else -1.16),
                base + 0.041,
                4.02,
                0.61,
                0.44,
                STOCK,
            )


def halo():
    """Topped-out floor plates, three cores and the cut into the fifth-floor terrace.

    Keep the line of the existing 24 iron standards. There are three bays between
    each pair, with a balcony on two. Use no occupied-window material here.
    """
    arc = tau / 72
    outer, inner = 26.82, 11.6
    start = 4.23
    rise = 3.187
    top = start + 10 * rise
    deck = start + 4 * rise

    def pt(i, r, z):
        return r * cos(i * arc), r * sin(i * arc), z

    def sector(i, r1, r2, z, m):
        HALO.plate(pt(i, r1, z), pt(i, r2, z), pt(i + 1, r2, z), pt(i + 1, r1, z), m)

    def skin(i, r, z, h, m):
        HALO.plate(
            pt(i, r, z), pt(i + 1, r, z), pt(i + 1, r, z + h), pt(i, r, z + h), m
        )

    def back(i, r, z, h, m):
        HALO.plate(
            pt(i + 1, r, z), pt(i, r, z), pt(i, r, z + h), pt(i + 1, r, z + h), m
        )

    def side(i, r1, r2, z, h, m):
        HALO.plate(pt(i, r1, z), pt(i, r2, z), pt(i, r2, z + h), pt(i, r1, z + h), m)

    def chord(i, r):
        ang = (i + 0.5) * arc
        d = r * cos(arc * 0.5)
        return HALO.at(d * cos(ang), d * sin(ang), ang + pi * 0.5)

    for i in range(72):
        terrace = 46 <= i < 54
        limit = deck if terrace else top
        # Construction apron kept inside the masonry base of the historic tank.
        sector(i, outer, 31.61, 1.223, STEEL)
        skin(i, outer, 0.117, limit - 0.117, DARK)
        back(i, inner, 0.117, limit - 0.117, STEEL)
        sector(i, inner, outer, limit, BUFF if terrace else STEEL)
        skin(i, outer, limit, 0.57, CHALK)
        back(i, inner, limit, 0.39, IVORY)
        sector(i, outer - 0.31, outer, limit + 0.57, CHALK)
        sector(i, inner, inner + 0.23, limit + 0.39, IVORY)
        if i in (46, 54):
            side(i, inner, outer, deck, top - deck, BUFF)
            for k in range(6):
                side(i, inner, outer, deck + k * rise, 0.19, CHALK)
        # Recessed dark infill and concrete uprights in bays awaiting glazing.
        bay = chord(i, outer)
        w = 2 * outer * sin(arc * 0.5)
        height = limit - 0.16
        pier(bay, -w * 0.5 + 0.19, 0.16, 0.38, height, 0.231, IVORY if i % 3 else BUFF)
        bay.wall(w * 0.19, -0.084, 0.16, 0.073, height, STEEL)
        bay.wall(0, -0.105, 0.23, w - 0.1, 0.85, FIR)
        if i % 3 == 0:
            bay.wall(-w * 0.5 + 0.193, -0.248, 0.16, 0.062, height, CHALK)
        for level in range(5 if terrace else 11):
            z = 0.16 if not level else start + (level - 1) * rise
            h = start - 0.16 if not level else rise
            if (i // 3 + level // 3) % 7 != 2:
                bay.wall(0.191, -0.048, z + 0.29, w - 0.47, h - 0.69, STEEL)
                bay.wall(-0.229, -0.068, z + 0.32, 0.88, h - 0.75, DARK)
                bay.wall(0.184, -0.111, z + h - 0.901, w - 0.426, 0.071, BRONZE)
            y = z + h - 0.37
            skin(i, outer + 0.251, y, 0.357, CHALK)
            sector(i, outer, outer + 0.251, y, IVORY)
            sector(i, outer, outer + 0.251, y + 0.357, CHALK)
            back(i, inner - 0.302, y, 0.36, IVORY)
            sector(i, inner - 0.302, inner, y + 0.36, IVORY)
            if level and i % 3 != 2:
                # Deep curved balconies. Slab edge, deck, return and guard.
                r = 28.63
                sector(i, outer, r, z + 0.087, BUFF)
                sector(i, outer, r, z - 0.131, IVORY)
                skin(i, r, z - 0.131, 0.218, CHALK)
                skin(i, r - 0.056, z + 1.018, 0.057, STEEL)
                railbay = chord(i, r - 0.057)
                for j in range(5):
                    railbay.wall((j - 2) * 0.476, 0, z + 0.087, 0.038, 1, STEEL)
                edge = i if i % 3 == 0 else i + 1
                side(edge, outer, r, z - 0.131, 0.218, IVORY)
                side(edge, outer + 0.15, r - 0.056, z + 1.018, 0.057, STEEL)
                if level == 1:
                    v = HALO.at(*pt(edge, r - 0.056, 0)[:2], edge * arc)
                    v.wall(-0.028, 0, z + 0.087, 0.055, height - z, STEEL)
        # The viewing deck opens above the fifth floor towards the wicket.
        if terrace:
            skin(i, outer - 0.048, deck + 1.12, 0.057, STEEL)
            for j in range(4):
                chord(i, outer - 0.051).wall(
                    (j - 1.5) * 0.569, 0, deck + 0.57, 0.04, 0.56, STEEL
                )
        else:
            sector(i, inner + 1.61, inner + 3.39, top + 0.075, SILVER)
            skin(i, inner + 3.39, top, 0.075, STEEL)
        if not i % 3:
            chord(i, inner).wall(0, 0.034, 0.164, 0.218, limit - 0.164, BUFF)
    # Round void, ground slab and three roof cores. No speculative furniture.
    cap([[HALO.p(*pt(i, inner, 1.223)) for i in range(72)]], BUFF, HALO.k)
    for i in (5, 29, 64):
        g = chord(i, 18.73)
        plantroom(g, 0, 0, 6.69, 5.21, top, 2.28)
    for i in range(24):
        # Paint references at the foot of the guide standards without reskinning them.
        ang = i * tau / 24
        g = HALO.at(29.93 * cos(ang), 29.93 * sin(ang), ang + pi * 0.5)
        g.b(0, 0, 1.224, 1.62, 0.67, 0.777, FIR)
        g.b(0, 0, 2.001, 1.72, 0.73, 0.09, IVORY)


def run():
    halo()
    works()
    pinnacle()
    juniper()
    phoenix()
