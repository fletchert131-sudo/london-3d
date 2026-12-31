"""Leadenhall Market. Gracechurch Street to the central crossing and its three arms."""

import retail
from math import sin, cos, pi, atan2, hypot, tan
from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
from mesh import pieces, prism, tri
from wren import block, panel, clock, ASH, TRIM, BRICK, LEAD, IRON, BRONZE
from lettering import letters
from bank_forms import Frame
import horace

WINE, HOLLY, GOLD, CREAM, GLASS, SHOP, ROOF, LAMP, TILE, ENAMEL = 223, 224, 217, 222, 230, 231, 232, 233, 234, 235
R = 3.55
HUB = R / tan(pi / 8)


def rect(t, x0, x1, y0, y1):
    return Polygon([t.p(x, y)[:2] for x, y in [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]])


def column(g, x, y):
    # Multi-part castings. The leaf-shaped spurs carry the aisle arches.
    g.block(x, y, 0.145, 0.385, 0.385, 0.39, WINE)
    g.lathe(
        x,
        y,
        [
            (0.52, 0.23),
            (0.63, 0.23),
            (0.68, 0.156),
            (1.21, 0.13),
            (1.31, 0.18),
            (1.4, 0.134),
            (4.01, 0.102),
            (4.24, 0.13),
            (4.39, 0.235),
        ],
        WINE,
        10,
    )
    for z, w in [(0.57, 0.468), (1.27, 0.32), (4.07, 0.276), (4.34, 0.441), (4.48, 0.487)]:
        g.block(x, y, z, w, w, 0.046, GOLD)
    g.block(x, y, 4.38, 0.46, 0.46, 0.108, HOLLY)
    for s in (-1, 1):
        g.rail((x + s * 0.11, y, 3.83), (x + s * 0.62, y, 4.48), 0.078, WINE)
        g.rail((x + s * 0.19, y, 4.08), (x + s * 0.44, y, 4.48), 0.047, GOLD)


def bay(f, w, k, name):
    """A painted stall riser, recessed doorway, curved clerestory and office lights."""
    colour = [HOLLY, WINE, 215, IRON, HOLLY][k % 5]
    block(f, 0.035, 0, 0.1, w + 0.012, 0.083, 8.64, WINE)
    block(f, -0.05, 0, 0.17, w - 0.09, 0.09, 0.61, colour)
    block(f, -0.06, 0, 0.72, w - 0.06, 0.158, 0.079, GOLD)
    window = retail.room(f,w,"market arcade",name)
    block(window, -0.06, 0, 0.789, w - 0.093, 0.051, 2.449, 120)
    retail.bead(f,-.086,0,.789,w-.093,2.449,GOLD,colour)
    for y in (-0.37, -0.09, 0.14, 0.37):
        block(f, -0.11, y * w, 0.77, 0.054, 0.052, 2.39, BRONZE)
    block(f, -0.123, 0, 2.692, w - 0.08, 0.055, 0.076, colour)
    block(f, -0.068, 0, 3.174, w, 0.196, 0.575, colour)
    for z in (3.19, 3.696):
        block(f, -0.265, 0, z, w - 0.04, 0.041, 0.029, GOLD)
    if name:
        letters(f, name, -0.276, 0, 3.344, min(w - 0.67, len(name) * 0.223), 0.25, TRIM, serif=True)
    for z, h, m in [
        (3.787, 0.065, GOLD),
        (4.436, 0.148, CREAM),
        (4.58, 0.113, WINE),
        (4.71, 0.056, GOLD),
        (7.91, 0.156, HOLLY),
        (8.071, 0.056, GOLD),
        (8.156, 0.24, WINE),
        (8.4, 0.118, CREAM),
    ]:
        block(f, -0.047, 0, z, w, 0.295, h, m)
    for j in range(-3, 4):
        block(f, -0.07, j * w / 7, 3.87, 0.069, 0.18, 0.52, HOLLY)
        block(f, -0.135, j * w / 7, 8.21, 0.183, 0.174, 0.13, GOLD)
    # One glazed leaf with a brass bar, flanked by solid pilasters.
    y = (-1 if k % 2 == 0 else 1) * (0.5 * w - 0.733)
    block(f, -0.17, y, 0.18, 1.042, 0.097, 2.66, colour)
    panel(window, -0.28, y, 0.78, 0.792, 1.82, 120)
    panel(f, -0.28, y, 0.334, 0.756, 0.263, ENAMEL)
    block(f, -0.276, y + 0.308, 1.188, 0.049, 0.12, 0.415, GOLD)
    for s in (-1, 1):
        block(f, -0.065, s * (w / 2 - 0.129), 0.169, 0.253, 0.189, 4.27, colour)
        block(f, -0.057, s * (w / 2 - 0.16), 4.79, 0.306, 0.168, 3.16, BRICK)
    # Arched fanlight, radial glazing bars and paired impost bands.
    r = w * 0.38
    block(f, -0.06, 0, 4.94, r * 2, 0.034, 1.917, ENAMEL)
    for y in [-r, -r * 0.333, 0, r * 0.333, r]:
        block(f, -0.093, y, 4.94, 0.064, 0.107, 1.914, CREAM if abs(y) == r else WINE)
    for z in (4.9, 5.028, 6.245, 6.746):
        block(f, -0.101, 0, z, r * 2 + 0.17, 0.117, 0.087, GOLD if z == 4.9 else WINE)
    for j in range(10):

        def edge(a, x):
            return (x, r * cos(a), 6.81 + sin(a) * 0.931)

        a, b = pi * j / 10, pi * (j + 1) / 10
        tri(f.p(-0.1, 0, 6.81), f.p(*edge(a, -0.1)), f.p(*edge(b, -0.1)), GLASS, f.key)
        f.rail(edge(a, -0.173), edge(b, -0.173), 0.121, CREAM)
        if j % 2:
            f.rail((-0.149, 0, 6.805), edge(a, -0.149), 0.048, HOLLY)
    for y in (-w * 0.35, 0, w * 0.35):
        block(f, -0.128, y, 4.04, 0.557, 0.042, 0.064, GOLD)


def pendant(g, x, z):
    g.limb((x, 0, z), (x, 0, 8.08), 0.028, 0.028, IRON, 6)
    g.lathe(x, 0, [(7.77, 0.435), (7.843, 0.431), (7.983, 0.134), (8.116, 0.061)], WINE, 8)
    g.lathe(x, 0, [(7.113, 0.176), (7.717, 0.32), (7.779, 0.291)], LAMP, 8)
    g.lathe(x, 0, [(6.826, 0.018), (7.081, 0.252), (7.164, 0.253)], GOLD, 8)
    for j in range(8):
        u, v = cos(j * pi / 4), sin(j * pi / 4)
        g.rail((x + u * 0.217, v * 0.217, 7.115), (x + u * 0.356, v * 0.356, 7.774), 0.035, IRON)


def aisle(g, length, n, seed, overlap=0):
    pitch = length / n
    for s in (-1, 1):
        for i in range(n):
            x = (i + 0.5) * pitch
            shop = g.child(x, s * R, s * pi / 2, key=seed * 100 + i + 23 * s)
            name = ("WINE", "BOOKS", "TAILOR", "LEATHER", "COFFEE")[shop.key % 5]
            bay(shop, pitch, i + s + seed, name if i % 2 == 1 else "")
        for j in range(n + 1):
            column(g, j * pitch, s * (R - 0.404))
        for z, w, m in [(4.694, 0.087, GOLD), (8.498, 0.183, HOLLY), (8.602, 0.09, GOLD)]:
            g.rail((0, s * (R - 0.323), z), (length, s * (R - 0.323), z), w, m)

    # Roof is broken into individual facets with genuine raised ribs and purlins.
    def pt(x, j, dr=0):
        a = pi * j / 16
        return x, (R + dr) * cos(a), 8.55 + (3.22 + dr) * sin(a)

    for j in range(16):
        a, b = -overlap, length + overlap
        g.face(pt(a, j), pt(a, j + 1), pt(b, j + 1), pt(b, j), GLASS)
        if j % 2 == 0:
            g.rail(pt(a, j, -0.09), pt(b, j, -0.09), 0.079, HOLLY)
            g.rail(pt(a, j, 0.035), pt(b, j, 0.035), 0.066, BRONZE)
    for i in range(n + 1):
        x = i * pitch
        for j in range(16):
            g.rail(pt(x, j, -0.14), pt(x, j + 1, -0.14), 0.176, WINE)
            g.rail(pt(x, j, -0.27), pt(x, j + 1, -0.27), 0.052, GOLD)
            if j % 2 == 0:
                g.rail(pt(x, j, -0.23), pt(x, j + 1, -0.49), 0.063, HOLLY)
        for s in (-1, 1):
            g.rail((x, s * 3.153, 4.71), (x, s * 3.153, 9.33), 0.148, WINE)
            g.rail((x, s * 3.00, 4.8), (x, s * 3.00, 9.43), 0.048, GOLD)
            g.rail((x, s * 3.09, 7.52), (x, s * 2.12, 10.619), 0.113, HOLLY)
            for j in range(4):
                y = 3.03 - j * 0.246
                g.rail((x, s * y, 8.662 + j * 0.589), (x, s * (y - 0.239), 8.03 + j * 0.652), 0.063, GOLD)
        if i % 2 == 0:
            pendant(g, x, 11.53)
    # Mineral paving, channels, paired brass edges.
    for y, w, m, z in [(0, 2 * R, TILE, 0.153)] + [
        (s * a, b, c, d)
        for s in (-1, 1)
        for a, b, c, d in [(2.761, 0.171, 113, 0.159), (2.43, 0.078, 106, 0.163), (2.58, 0.03, 108, 0.165)]
    ]:
        g.face((0, y - w / 2, z), (length, y - w / 2, z), (length, y + w / 2, z), (0, y + w / 2, z), m)


def crossing(c):
    # Octagon on the four axes of the lanes. The crown transitions to a square.
    rim = []
    for i in range(8):
        g = c.child(0, 0, i * pi / 4)
        rim.append(g.p(HUB, -R)[:2])
        f = g.child(HUB, 0)
        for z, h, m in [
            (10.95, 0.265, HOLLY),
            (11.221, 0.08, GOLD),
            (11.321, 0.38, WINE),
            (11.71, 0.136, CREAM),
            (13.94, 0.19, GOLD),
            (14.162, 0.29, HOLLY),
        ]:
            f.block(-0.066, 0, z, 0.364, 2 * R + 0.113, h, m)
        for j in range(-4, 5):
            y = R * j / 4
            f.block(-0.03, y, 11.833, 0.202, 0.142, 2.155, WINE)
            if j < 4:
                panel(f, 0.019, y + R / 8, 11.818, R / 4, 2.184, GLASS)
                f.rail((-0.088, y, 11.931), (-0.088, y + R / 4, 13.831), 0.051, GOLD)
                f.rail((-0.088, y, 13.831), (-0.088, y + R / 4, 11.931), 0.051, GOLD)
        if i % 2:
            for j in [-1, 1]:
                bay(f.child(0, j * R / 2), R, i + j, "")
            column(f, -0.49, 0)
            panel(f, -0.045, 0, 8.491, 2 * R, 2.61, WINE)
            f.disk(-0.146, 0, 9.651, 1.13, GOLD, 32)
            clock(f.child(-0.18, 0, z=9.651), 0.988)
            for s in (-1, 1):
                letters(
                    f,
                    ["EC3", "1881", "CITY", "1881"][i // 2],
                    -0.136,
                    s * 2.291,
                    9.412,
                    1.569,
                    0.462,
                    GOLD,
                    serif=True,
                )
        else:
            # Curved entrance to the arm. Fill the spandrels above each opening.
            for j in range(16):

                def end(j, x):
                    a = j * pi / 16
                    return x, R * cos(a), 8.53 + 2.57 * sin(a)

                a, b = end(j, 0), end(j + 1, 0)
                f.face(a, b, (0, b[1], 11.128), (0, a[1], 11.128), WINE)
                f.rail(end(j, -0.1), end(j + 1, -0.1), 0.181, CREAM)
                f.rail(end(j, -0.21), end(j + 1, -0.21), 0.065, GOLD)
        column(f, -0.412, -R + 0.117)
        f.block(-0.341, -R + 0.113, 4.51, 0.237, 0.25, 6.58, HOLLY)
        f.block(-0.49, -R + 0.113, 4.51, 0.088, 0.111, 6.58, GOLD)
        f.rail((-0.35, -R + 0.173, 7.71), (-1.05, -R + 0.561, 11.0), 0.17, WINE)

        # Each roof plane bridges the octagon and the square lantern. Side
        # faces carry the light, diagonal hips use solid panelled metal.
        def crown(j, ratio):
            theta = (i - 0.5 + j / 9) * pi / 4
            x, y = cos(theta), sin(theta)
            reach = 3.57 / max(abs(x), abs(y))
            return (reach * x * ratio, reach * y * ratio, 16.59 + (1 - ratio) * 1.46)

        for j in range(9):
            a, b = g.p(HUB, R * (2 * j / 9 - 1), 14.37), g.p(HUB, R * (2 * (j + 1) / 9 - 1), 14.37)
            u, v = c.p(*crown(j, 1)), c.p(*crown(j + 1, 1))
            from mesh import quad, beam

            quad(a, b, v, u, GLASS if i % 2 == 0 else ENAMEL, c.key)
            beam(a, u, 0.205 if j == 0 else 0.086, GOLD if j == 0 else HOLLY, c.key)
            beam(u, v, 0.213, WINE, c.key)
            tri(u, v, c.p(0, 0, 18.06), GLASS, c.key)
            beam(u, c.p(0, 0, 18.06), 0.097, HOLLY, c.key)
        if i % 2 == 0:
            pendant(g, HUB - 0.741, 11.1)
        g.rail((0, 0, 13.74), (HUB - 0.15, 0, 14.186), 0.127, HOLLY)
        g.rail((0, 0, 13.61), (HUB - 0.22, 0, 14.045), 0.063, GOLD)
    c.lathe(0, 0, [(18, 0.384), (18.34, 0.384), (18.61, 0.166), (19.56, 0.057)], BRONZE, 12)
    c.ball(0, 0, 19.61, 0.21, 0.21, 0.21, GOLD)
    pendant(c, 0, 18.17)
    # Concentric stonework set into the floor of the crossing.
    for j in range(64):
        a, b = j * pi / 32, (j + 1) * pi / 32
        for r, w, m in [
            (6.88, 0.191, 106),
            (6.48, 0.061, 108),
            (3.48, 0.17, 106),
            (3.19, 0.06, 108),
            (1.44, 0.153, 106),
        ]:
            c.face(
                (r * cos(a), r * sin(a), 0.166),
                (r * cos(b), r * sin(b), 0.166),
                ((r + w) * cos(b), (r + w) * sin(b), 0.166),
                ((r + w) * cos(a), (r + w) * sin(a), 0.166),
                m,
            )
    return Polygon(rim)


def draw(p):
    t = Frame(15.49, 331.19, -0.2549, key=3120)
    horace.draw(t)
    c = t.child(56.36, 0)
    hub = crossing(c)
    from mesh import cap, plan

    cap(plan(hub, 0.152), TILE, c.key)
    gate = rect(t, -3, 7.503, -11.7, 11.7)
    cap(plan(rect(t, -1.014, 7.501, -R, R), 0.149), TILE, t.key)
    for s in (-1, 1):
        bay(t.child(4.02, s * 3.811, s * pi / 2), 6.92, s + 2, "MARKET")
    cuts = [hub.buffer(0.046), gate]
    east = atan2(-6.69, 23.84)
    for g, d, n, k in [
        (t.child(7.5, 0), 56.36 - HUB - 7.5, 10, 4),
        (c.child(0, -HUB, -pi / 2), 27.52 - HUB, 5, 7),
        (c.child(HUB, 0, east), hypot(23.84, 6.69), 6, 2),
    ]:
        cuts.append(rect(g, -1.06, d + 1.17, -R, R))
        aisle(g, d, n, k, 1.06 if k == 2 else 0)
    cuts.append(rect(c, HUB - 0.38, HUB + 1.33, -R, R))
    cuts.append(rect(c, -R, R, HUB - 0.12, 13.14))
    # The original shell on the survey plot is cut right through, including
    # its collision faces. Keep party walls and the stepped backlots.
    shops = p.difference(unary_union(cuts))
    from bishopsgate import elevations

    for side in (-1, 1):
        f = t.child(3.77, side * 8.906, -side * pi / 2)
        for z in (4.53, 8.28, 11.17, 13.7):
            block(f, 0.042, 0, z, 7.536, 0.274, 0.198, TRIM)
        for y in (-2.346, 0, 2.346):
            for z in (1.033, 5.423, 8.872, 11.676):
                horace.window(f, y, z, 1.026, 2.539 if z < 6 else 1.541, d=-0.119, glass=ENAMEL)
    for part in pieces(shops):
        prism(part, 0, 8.5, BRICK, t.key, LEAD)
        for f, w in elevations(part, 3120):
            if w < 3 or p.contains(Point(f.p(-0.147, 0)[:2])):
                continue
            outside(f, w)
        for q in pieces(part.buffer(-0.25, join_style=2)):
            prism(q, 8.49, 8.81, ASH, t.key, LEAD)
        for q in pieces(part.buffer(-1.31, join_style=2)):
            if q.area > 11:
                prism(q, 8.79, 10.122, 221, t.key, 232)
        for q in pieces(part.buffer(-2.226, join_style=2)):
            if q.area > 8:
                prism(q, 10.108, 10.658, 221, t.key, LEAD)
    # Return walls above shop heads, distinct from the main arcade.
    for y in (-6.45, 6.45):
        t.block(7.53, y, 8.49, 0.145, 5.091, 5.511, BRICK)
        f = t.child(7.613, y, pi)
        for a in (-1.2, 1.2):
            horace.window(f, a, 10.874, 1.12, 1.914, d=-0.098, glass=ENAMEL)
    for s in (-1, 1):
        f = t.child(7.56, s * 9.388)
        block(f, 0.151, 0, 0, 1.68, 0.408, 8.68, BRICK)
        for z in (0.28, 4.35, 7.97, 8.551):
            block(f, -0.17, 0, z, 1.712, 0.194, 0.19, TRIM)
    return shops


def outside(g, w):
    """Stone shop arcades under the projecting brick parapets."""
    n = max(1, round(w / 3.629))
    d = w / n
    for z, ht, pr, m in [
        (0, 0.427, 0.16, ASH),
        (3.64, 0.57, 0.22, HOLLY),
        (4.24, 0.231, 0.339, TRIM),
        (7.852, 0.211, 0.196, ASH),
        (8.27, 0.279, 0.314, TRIM),
        (8.57, 0.294, 0.158, BRICK),
        (8.864, 0.128, 0.254, ASH),
    ]:
        block(g, 0.05, 0, z, w + 0.11, pr, ht, m)
    for j in range(n):
        f = g.child(0, d * (j + 0.5 - n / 2), key=g.key + j)
        width = d - 0.45
        window = retail.room(f,width,"market edge")
        panel(window, -0.052, 0, 0.408, width, 3.233, 120)
        retail.bead(f,-.052,0,.408,width,3.233,BRONZE,IRON)
        for sign in (-1, 1):
            block(f, 0, sign * (d / 2 - 0.145), 0.053, 0.291, 0.271, 4.228, ASH)
            block(f, -0.196, sign * (d / 2 - 0.145), 3.29, 0.45, 0.157, 0.34, TRIM)
            block(f, -0.113, sign * width * 0.45, 0.49, 0.087, 0.118, 3.123, HOLLY)
        for z in (0.49, 0.812, 2.87, 3.541):
            block(f, -0.085, 0, z, width, 0.124, 0.089, HOLLY)
        for s in (-1, 0, 1):
            block(f, -0.073, s * width * 0.22, 0.777, 0.091, 0.114, 2.774, HOLLY)
        for z in (3.688, 4.11):
            block(f, -0.171, 0, z, width + 0.294, 0.057, 0.037, GOLD)
        if j % 3 == 1:
            letters(
                f, ("MARKET", "STORES", "COFFEE")[j % 2], -0.219, 0, 3.767, min(width - 0.16, 2.11), 0.245, TRIM
            )
        for s in (-1, 1):
            horace.window(f, s * d * 0.219, 4.951, d * 0.276, 2.117, n=2, d=-0.112, glass=ENAMEL)
        for a in (-0.344, 0, 0.344):
            block(f, -0.102, d * a, 8.026, 0.158, 0.165, 0.247, ASH)
