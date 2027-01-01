"""Fenchurch to Leadenhall. Dimensions, dated sources and limits in Tests/Merchants.md."""

import itertools
import random
from math import atan2, cos, dist, pi, sin, tan, tau

from city_wood import run as trees
from fulham import Frame
from mesh import data, pieces, prism, ring, shaft, shell, tri
from shapely.geometry import Polygon
from wren import ASH, BRICK, BRONZE, GILT, IRON, LEAD, OAK, SHADE, TRIM

WHITE, WINE, GREEN, RED, LAMP, SASH = 222, 223, 224, 226, 233, 235
SLATE, GLASS, BLUE, SHOP = 121, 191, 215, 231
PAVING, SETTS = 105, 111


def survey(number):
    return next(r[0] for i, r, *_ in data["buildings"] if i == number)


def front(a, b, key):
    return Frame(
        (a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(b[1] - a[1], b[0] - a[0]), key
    )


def lettering(f, name, x, y, z, w, h, mat, serif=True):
    from bank_forms import Frame as Stone
    from lettering import letters

    letters(
        Stone(f.x, f.y, f.a + pi / 2, key=f.k),
        name,
        y,
        -x,
        z,
        w,
        h,
        mat,
        weight=0.105,
        serif=serif,
    )


def rim(p, z, h, r, m, key):
    # Hollow coping, including the angled corner returns.
    prism(
        p.buffer(r, join_style=2).difference(p.buffer(-0.11, join_style=2)),
        z,
        z + h,
        m,
        key,
        m,
    )


def pane(f, x, z, w, h, ink=BRONZE, glass=SASH, cols=2, rows=2, d=-0.036):
    f.wall(x, d, z, w, h, glass)
    for j in range(cols + 1):
        t = 0.062 if j == 0 or j == cols else 0.025
        f.b(x + w * (j / cols - 0.5), d - 0.034, z, t, 0.065, h, ink)
    for j in range(rows + 1):
        t = 0.059 if j in (0, rows) or 2 * j == rows else 0.026
        f.b(x, d - 0.058, z + h * j / rows - t / 2, w + 0.048, 0.045, t, ink)


def arch(f, x, z, r, w, d, m, glass=None, rise=1.0, segments=18):
    # Intrados, voussoir faces and soffits all share their arris.
    def pt(k, rad, y):
        a = pi * k / segments
        return x + rad * cos(a), y, z + rise * rad * sin(a)

    for k in range(segments):
        a, b = pt(k, r, d), pt(k + 1, r, d)
        c, e = pt(k + 1, r + w, d), pt(k, r + w, d)
        f.plate(a, b, c, e, m)
        f.plate(a, b, pt(k + 1, r, 0.035), pt(k, r, 0.035), m)
        f.plate(c, e, pt(k, r + w, 0.035), pt(k + 1, r + w, 0.035), m)
        if glass:
            tri(
                f.p(x, d + 0.044, z),
                f.p(*pt(k, r, d + 0.044)),
                f.p(*pt(k + 1, r, d + 0.044)),
                glass,
                f.k,
            )


def light(f, x, z):
    f.b(x, -0.201, z - 0.18, 0.19, 0.21, 0.095, IRON)
    f.b(x, -0.23, z - 0.087, 0.168, 0.172, 0.266, LAMP)
    f.b(x, -0.23, z + 0.18, 0.273, 0.273, 0.063, IRON)
    for s in (-1, 1):
        f.bar(
            (x + s * 0.078, -0.308, z - 0.09),
            (x + s * 0.103, -0.334, z + 0.197),
            0.021,
            BRONZE,
        )


def door(f, x, w, ink, y=-0.153, h=2.72):
    f.b(x, y, 0.125, w, 0.102, h, ink)
    pane(f, x, 1.0, w - 0.22, h - 0.996, GILT, GLASS, 1, 1, y - 0.063)
    f.b(x, y - 0.062, 0.233, w - 0.174, 0.042, 0.63, BRONZE)
    f.wall(x, y - 0.09, 0.283, w - 0.29, 0.51, ink)
    f.b(x, y - 0.103, 0.149, w - 0.073, 0.029, 0.127, GILT)
    f.b(x + w * 0.316, y - 0.139, 1.133, 0.033, 0.046, 0.51, GILT)
    for z in (1.154, 1.622):
        f.b(x + w * 0.316, y - 0.083, z, 0.042, 0.118, 0.034, GILT)
    f.b(x, y - 0.18, 0.094, w + 0.095, 0.435, 0.047, SHADE)


def basket(f, x, z, w):
    f.b(x, -0.201, z, w, 0.39, 0.18, BRONZE)
    f.b(x, -0.21, z + 0.132, w + 0.064, 0.415, 0.065, IRON)
    rng = random.Random(f.k + int(x * 20))
    for i in range(int(w * 22)):
        u = x + rng.uniform(-0.5, 0.5) * w
        a = f.p(u, -0.286, z + 0.18)
        b = f.p(
            u + rng.uniform(-0.13, 0.13),
            rng.uniform(-0.53, -0.277),
            z + rng.uniform(0.06, 0.52),
        )
        for t in (-0.08, 0.08):
            c = f.p(u + t, -0.434, z + 0.316)
            tri(a, b, c, BRONZE if i % 3 else GREEN, f.k)
        if i % 6 == 1:
            f.b(u, -0.42, z + rng.uniform(0.21, 0.417), 0.054, 0.066, 0.051, RED)


def pub():
    key = 61367
    a, b, c, d, e = survey(231202433)[:5]
    p = Polygon((a, b, c, d, e))
    short, long, corner = front(c, b, key), front(e, d, key), front(d, c, key)
    # Chord on the survey carries the gilded number. The stone bands turn
    # continuously around it. Inset the core for recessed blind windows.
    prism(p.buffer(-0.159, join_style=2), 0, 14.36, BRICK, key, LEAD)
    for z, h, r, m in [
        (0, 0.94, 0.027, SHADE),
        (4.52, 0.138, 0.119, TRIM),
        (8.01, 0.099, 0.118, TRIM),
        (8.109, 0.761, 0.07, TRIM),
        (8.87, 0.134, 0.133, TRIM),
        (11.42, 0.213, 0.082, TRIM),
        (14.09, 0.14, 0.109, ASH),
        (14.245, 0.102, 0.221, TRIM),
        (14.355, 0.587, 0.023, ASH),
        (14.932, 0.082, 0.083, TRIM),
    ]:
        rim(p, z, h, r, m, key)
    for f, w, n in [
        (short, dist(b, c), 2),
        (long, dist(d, e), 3),
        (corner, dist(c, d), 0),
        (front(b, a, key), dist(b, a), 0),
        (front(a, e, key), dist(a, e), 0),
    ]:
        f.b(0, -0.003, 0.955, w + 0.055, 0.041, 3.565, BRICK)
        for z, h in [(4.66, 3.35), (9.005, 2.41), (11.64, 2.45)]:
            if not n:
                f.b(0, 0.09, z, w + 0.021, 0.183, h, BRICK)
                continue
            for i in range(n):
                u = w / n
                x = (i + 0.5 - n * 0.5) * u
                blind = f is short and i == 1
                width = 1.42 if f is short else 1.315
                sill = z + (0.413 if z < 6 else 0.32)
                wh = h - (0.76 if z < 6 else 0.63)
                for s in (-1, 1):
                    f.b(
                        x + s * (u + width) / 4,
                        0.107,
                        z,
                        (u - width) / 2 + 0.003,
                        0.219,
                        h,
                        BRICK,
                    )
                for zz, hh in [(z, sill - z), (sill + wh, z + h - sill - wh)]:
                    f.b(x, 0.092, zz, width, 0.19, hh, BRICK)
                f.b(x, -0.072, sill - 0.112, width + 0.182, 0.318, 0.113, TRIM)
                f.b(x, -0.028, sill + wh, width + 0.19, 0.077, 0.147, BRICK)
                if not blind:
                    pane(f, x, sill, width - 0.093, wh, TRIM, SASH, 3, 4, 0.122)
        if n:
            basket(f, 0, 4.683, w - 0.53)
    lettering(short, "EAST INDIA ARMS", 0, -0.082, 8.293, 5.61, 0.385, IRON)
    lettering(corner, "67", 0, -0.086, 8.284, 0.697, 0.392, GILT)
    # Arched return windows with stone imposts. Nothing projects into the road.
    lights = display(long, 0, 64751, 9.37, 3, "EAST INDIA ARMS")
    for x in (-3.16, 0, 3.16):
        pane(lights, x, 0.973, 1.39, 2.016, TRIM, 120, 3, 3, -0.062)
        arch(long, x, 2.989, 0.7, 0.17, -0.141, BRICK, SASH)
        for j in range(1, 6):
            long.bar(
                (x, -0.119, 2.986),
                (x + 0.67 * cos(j * pi / 6), -0.119, 2.986 + 0.665 * sin(j * pi / 6)),
                0.023,
                TRIM,
            )
        long.b(x, -0.143, 0.881, 1.634, 0.314, 0.111, ASH)
    for x in (-4.717, 4.68):
        long.b(x, -0.095, 0.054, 0.098, 0.109, 14.083, BRONZE)
        for z in (1.53, 4.481, 7.83, 10.75, 13.44):
            long.b(x, -0.113, z, 0.146, 0.129, 0.066, IRON)
    long.b(0, -0.097, 8.123, 9.52, 0.104, 0.714, BRICK)
    for x in (-3.04, 3.04):
        short.b(x, -0.09, 0.94, 0.633, 0.237, 3.552, BRICK)
        light(short, x, 3.29)
    short.b(0, -0.049, 0.16, 5.54, 0.057, 3.612, OAK)
    bar = display(short, 0, 64743, 5.372, 3, "EAST INDIA ARMS")
    for x, w in [(-1.63, 2.19), (1.935, 1.56)]:
        pane(bar, x, 1.136, w, 2.288, TRIM, 120, 4, 4, -0.094)
        short.b(x, -0.222, 1.055, w + 0.147, 0.303, 0.087, BRONZE)
        for j in (-1, 1):
            short.b(x + w * j * 0.239, -0.131, 0.26, w * 0.409, 0.055, 0.614, IRON)
    door(short, 0.261, 1.237, OAK)
    pane(short, 0.261, 2.939, 1.2, 0.481, TRIM, SASH, 3, 1, -0.109)
    short.b(0, -0.14, 3.699, 6.118, 0.288, 0.162, IRON)
    for s in (-1, 1):
        short.bar((s * 2.768, -0.147, 2.613), (s * 2.768, -2.07, 3.137), 0.031, IRON)
        short.bar((s * 2.768, -0.147, 3.685), (s * 2.768, -2.07, 3.137), 0.037, BRONZE)
    for j in range(12):
        l = -2.89 + j * 5.78 / 12
        r = l + 5.78 / 12
        short.plate(
            (l, -0.161, 3.727),
            (r, -0.161, 3.727),
            (r, -2.109, 3.142),
            (l, -2.109, 3.142),
            RED,
        )
        short.bar((l, -0.16, 3.744), (l, -2.108, 3.154), 0.011, WINE)
    short.b(0, -2.103, 2.931, 5.788, 0.045, 0.214, WINE)
    lettering(short, "EAST INDIA ARMS", 0, -2.137, 2.976, 1.741, 0.113, WHITE)
    # The wrought bracket is above the footway. Both sign faces are readable.
    long.b(-3.95, -0.773, 7.205, 0.071, 1.592, 0.072, IRON)
    long.bar((-3.95, -0.071, 6.707), (-3.95, -0.98, 7.185), 0.051, IRON)
    long.b(-3.95, -0.941, 5.673, 0.112, 1.107, 1.299, IRON)
    for s in (-1, 1):
        long.b(-3.95, -0.948 + 0.391 * s, 6.94, 0.036, 0.031, 0.281, IRON)
        g = long.at(-3.95, -0.941, s * pi / 2)
        g.wall(0, -0.063, 5.723, 0.992, 1.198, WHITE)
        for z in (5.749, 6.716):
            g.wall(0, -0.071, z, 0.946, 0.181, WINE)
        lettering(g, "EAST INDIA", 0, -0.081, 6.748, 0.841, 0.105, WHITE)
        lettering(g, "ARMS", 0, -0.081, 5.785, 0.483, 0.11, WHITE)
        g.plate(
            (-0.38, -0.073, 6.249),
            (0.382, -0.073, 6.249),
            (0.246, -0.073, 6.083),
            (-0.203, -0.073, 6.083),
            IRON,
        )
        for u in (-0.189, 0.05, 0.216):
            g.b(u, -0.087, 6.22, 0.021, 0.018, 0.461, BRONZE)
            g.wall(u + 0.066, -0.102, 6.31, 0.139, 0.217, GILT)
    # Return to the churchyard and the chimney breasts.
    rear = front(b, a, key)
    for x in (-3.801, -0.481, 2.719):
        for z in (1.18, 5.064, 9.419, 12.043):
            pane(rear, x, z, 1.223, 2.361 if z < 8 else 1.691, TRIM, SASH, 3, 4, -0.046)
    for x in (-3.0, 2.41):
        short.b(x, 4.338, 14.34, 0.72, 1.672, 1.208, BRICK)
        short.b(x, 4.338, 15.475, 0.867, 1.8, 0.161, ASH)
        for i in (-1, 0, 1):
            shaft(*short.p(x, 4.338 + i * 0.455, 15.634), 0.55, 0.163, BRICK, key)
            shaft(*short.p(x, 4.338 + i * 0.455, 16.12), 0.085, 0.19, OAK, key)


def cornice(f, w, z, d=0.47):
    for h, t, q, m in [
        (0, 0.12, 0.31, SHADE),
        (0.12, 0.259, 0.41, ASH),
        (0.38, 0.083, 0.69, TRIM),
        (0.49, 0.176, 0.56, SHADE),
        (0.663, 0.14, 1, TRIM),
        (0.811, 0.118, 0.79, ASH),
    ]:
        f.b(0, -d * q / 2 + 0.04, z + h, w + 0.047, d * q + 0.081, t, m)
    n = round(w / 0.317)
    for i in range(n):
        f.b(
            w * ((i + 0.5) / n - 0.5),
            -d * 0.632,
            z + 0.467,
            0.147,
            d * 0.424,
            0.191,
            TRIM,
        )


def archbay(f, x, z, w, h):
    r = w * 0.5
    pane(f, x, z, w, h, BRONZE, GLASS, 1, 2, -0.079)
    arch(f, x, z + h, r, 0.054, -0.172, BRONZE, GLASS)
    arch(f, x, z + h, r + 0.055, 0.103, -0.221, ASH)
    arch(f, x, z + h, r + 0.159, 0.074, -0.262, TRIM)
    for s in (-1, 1):
        f.b(x + s * (r + 0.109), -0.074, z, 0.167, 0.207, h, ASH)
        f.b(x + s * (r + 0.13), -0.118, z + h - 0.121, 0.267, 0.295, 0.146, TRIM)
    f.b(x, -0.082, z - 0.129, w + 0.524, 0.417, 0.143, TRIM)
    k = z + h + r
    f.plate(
        (x - 0.088, -0.293, k - 0.093),
        (x + 0.088, -0.293, k - 0.093),
        (x + 0.183, -0.293, k + 0.424),
        (x - 0.183, -0.293, k + 0.424),
        TRIM,
    )
    f.b(x, -0.09, k, 0.155, 0.37, 0.396, TRIM)


# The old four Gracechurch glass slots stay addressable. Additional
# windows append after the last pre-existing City record.
windows = {}


def display(f, x, id, w, kind, label=""):
    g = f.at(x, 0, index=id - f.k)
    windows[id] = {
        "id": id,
        "group": "Merchant streets",
        "origin": [round(g.x, 4), round(g.y, 4)],
        "axis": [round(g.c, 7), round(g.s, 7)],
        "width": round(w, 3),
        "height": 3.25,
        "kind": kind,
        "variant": id % 2,
        "node": 0,
        "label": label,
        "depth": 0,
    }
    return g


def stall(f, x, w, ink, id, kind, name="", entry=0):
    display(f, x, id, w, kind, name)
    shop = f.at(0, 0, index=id - f.k)
    f.b(x, -0.104, 0.126, w, 0.251, 3.911, ink)
    f.b(x, -0.246, 0.145, w, 0.143, 0.146, SHADE)
    f.b(x, -0.254, 0.686, w, 0.167, 0.083, BRONZE)
    f.b(x, -0.258, 3.151, w, 0.173, 0.812, ink)
    for z in (3.187, 3.875):
        f.b(x, -0.352, z, w, 0.041, 0.027, GILT)
    if not name:
        # Raised panel and moulded rosettes on unconfirmed retail leases.
        for s in (-1, 1):
            for j in range(3):
                u = x + s * (w * 0.367 + j * 0.121)
                f.b(
                    u,
                    -0.357,
                    3.387 + j * 0.043,
                    0.036,
                    0.046,
                    0.325 - j * 0.086,
                    BRONZE,
                )
        f.b(x, -0.345, 3.537, w * 0.433, 0.046, 0.038, BRONZE)
        for s in (-1, 1):
            f.bar((x, -0.382, 3.441), (x + s * 0.123, -0.382, 3.555), 0.031, GILT)
            f.bar((x, -0.382, 3.67), (x + s * 0.123, -0.382, 3.555), 0.031, GILT)
    if name:
        lettering(
            f, name, x, -0.366, 3.402, min(w - 0.42, len(name) * 0.313), 0.294, WHITE
        )
    panes = max(1, round((w - 1.24) / 1.5))
    for k in range(panes):
        u = (w - 1.31) / panes
        c = x - entry * 0.571 + u * (k + 0.5 - panes / 2)
        pane(shop, c, 0.806, u - 0.066, 2.246, BRONZE, 120, 1, 1, -0.253)
        f.b(c, -0.277, 0.313, u - 0.129, 0.111, 0.304, BRONZE)
        f.wall(c, -0.347, 0.361, u - 0.22, 0.208, ink)
        f.b(c, -0.321, 2.677, u, 0.093, 0.059, ink)
    u = x + entry * (w * 0.5 - 0.681)
    door(f, u, 1.071, ink, -0.264)
    pane(f, u, 2.906, 1.09, 0.154, BRONZE, GLASS, 2, 1, -0.28)


def register():
    # The 41 m laser height belongs to the offices behind the two stone
    # buildings. Split the survey where the 7.5 m deep entrance wing ends.
    r = survey(56441629)
    f = front(r[1], r[0], 61371)
    p = Polygon(r)

    def cut(x, u, y, v):
        return f.outline([(x, y), (u, y), (u, v), (x, v)])

    # The passage axis follows footways 583753536 and 583753538.
    # Use that alignment to split the survey into separate frontages.
    a = p.intersection(cut(3.98, 21, -1, 10))
    b = p.intersection(cut(-30, 3.98, -1, 22.216))
    rear = p.difference(cut(-30, 21, -1, 22.216))
    for part in pieces(rear):
        prism(part, 0.01, 41.31, 191, f.k, LEAD)
        rim(part, 41.29, 0.559, 0.097, LEAD, f.k)
        for l, h in zip(part.exterior.coords, list(part.exterior.coords)[1:]):
            w = dist(l, h)
            if w < 1.4:
                continue
            g = front(l, h, f.k)
            n = round(w / 1.69)
            for i in range(n + 1):
                g.b(w * (i / n - 0.5), 0, 0.009, 0.091, 0.257, 41.36, 228)
            for j in range(11):
                g.b(0, 0, j * 4.03 + 0.83, w, 0.245, 0.379, 228)
                g.b(0, 0, j * 4.03 + 1.219, w, 0.279, 0.101, 227)
    for x in (-12, 6):
        f.b(x, 57, 41.31, 9, 17, 3.661, 228)
        for i in range(11):
            f.b(x, 57, 41.42 + 0.31 * i, 9.23, 17.35, 0.098, 227)
    # 68–69. A real passage to the courtyard, vaulted at the street end.
    g = f.at(11.22, 0)
    passage = g.outline([(-1.94, -1), (1.94, -1), (1.94, 9), (-1.94, 9)])
    for piece in pieces(a.difference(passage)):
        prism(piece, 0, 6.472, ASH, f.k, ASH)
    prism(a, 6.471, 17.16, ASH, f.k, LEAD)
    rim(a, 17.156, 0.47, 0.104, ASH, f.k)
    g.b(0, 3.86, 17.163, 14.04, 6.42, 2.751, LEAD)
    for j in range(22):

        def archpoint(k, y, top=False):
            t = k * pi / 22
            return 1.94 * cos(t), y, 6.501 if top else 4.538 + 1.94 * sin(t)

        u, v = archpoint(j, -0.02), archpoint(j + 1, -0.02)
        g.plate(u, v, archpoint(j + 1, 7.411), archpoint(j, 7.411), SHADE)
        g.plate(u, v, archpoint(j + 1, -0.02, True), archpoint(j, -0.02, True), ASH)
    for j in range(2):
        arch(
            g, 0, 4.538, 1.94 + 0.144 * j, 0.143, -0.18 - j * 0.102, TRIM if j else ASH
        )
    g.b(0, 3.73, 0.011, 3.89, 7.8, 0.093, SETTS)
    for y in (1.69, 4.42, 6.91):
        g.b(0, y, 6.347, 0.379, 0.42, 0.172, LAMP)
    for s in (-1, 1):
        stall(
            g, 4.586 * s, 3.873, BRONZE, 64744 + int(s > 0), 7 if s > 0 else 2, entry=-s
        )
        for u in (2.324, 6.891):
            for i in range(10):
                g.b(u * s, -0.043, 0.021 + i * 0.422, 0.637, 0.638, 0.406, ASH)
        for x in (3.354, 5.933):
            pane(g, s * x, 4.72, 1.429, 2.212, TRIM, SASH, 2, 2)
        for x in (3.486, 5.773):
            g.b(s * x, -0.32, 7.173, 2.236, 0.896, 8.243, ASH)
            pane(g, s * x, 7.522, 1.812, 2.387, TRIM, GLASS, 2, 2, -0.797)
            g.b(x * s, -0.762, 10.0, 2.25, 0.352, 0.166, TRIM)
            archbay(g.at(0, -0.781), s * x, 10.486, 1.56, 1.568)
            for t in (-1, 1):
                g.bar(
                    (s * x, -0.961, 13.54),
                    (s * x + 1.103 * t, -0.961, 12.908),
                    0.122,
                    TRIM,
                )
            pane(g, s * x, 13.71, 1.791, 1.438, BRONZE, GLASS, 2, 1, -0.801)
            arch(g, s * x, 15.17, 0.919, 0.141, -0.981, TRIM, rise=0.591)
        g.b(4.643 * s, -0.23, 16.154, 4.354, 0.782, 3.126, ASH)
        for t in (-1, 1):
            pane(
                g, 4.643 * s + t * 1.047, 16.83, 1.45, 1.984, TRIM, GLASS, 2, 2, -0.659
            )
        cornice(g.at(s * 4.643, -0.593), 4.551, 19.226)
        for j in range(3):
            x = s * (0.798 + 0.05 * j)
            pane(g, x, 7.593 + j * 2.984, 1.111, 1.886, BRONZE, GLASS, 2, 2)
        g.b(1.986 * s, -0.113, 4.197, 0.431, 0.538, 0.273, TRIM)
    cornice(g, 14.477, 15.319, 0.911)
    # Collcutt House. Rusticated order below the balustrade and the
    # corner drums. A lower, plainer return runs into Lloyd's Avenue.
    prism(b, 0, 15.73, ASH, f.k, LEAD)
    rim(b, 15.64, 0.553, 0.099, TRIM, f.k)
    g = f.at(-7.24, 0)
    g.b(0, 11.246, 15.74, 17.36, 21.572, 3.456, LEAD)
    g.b(0, 12.336, 19.208, 15.31, 18.769, 2.516, 191)
    for k in range(5):
        x = (k - 2) * 4.289
        archbay(g, x, 0.379, 2.491, 3.07)
        archbay(g, x, 6.367, 1.955, 2.383)
        pane(g, x, 11.632, 2.12, 2.602, TRIM, GLASS, 3, 2)
        g.b(x, -0.177, 11.251, 2.545, 0.677, 0.211, TRIM)
        for s in (-1, 1):
            g.bar((x, -0.393, 10.857), (x + s * 1.42, -0.393, 10.103), 0.182, TRIM)
        if abs(k - 2) < 2:
            g.b(x, 0.235, 15.771, 2.64, 1.139, 2.815, ASH)
            pane(g, x, 16.1, 1.986, 2.287, TRIM, SASH, 2, 2, -0.362)
            cornice(g.at(x, -0.257), 2.871, 18.527)
    for k in range(6):
        x = (k - 2.5) * 4.289
        for i in range(13):
            shaft(*g.p(x, -0.31, 0.16 + 0.395 * i), 0.365, 0.342, ASH, f.k)
        for z, rad, h in [
            (5.98, 0.364, 0.451),
            (6.44, 0.261, 3.926),
            (10.37, 0.385, 0.327),
        ]:
            shaft(*g.p(x, -0.299, z), h, rad, TRIM, f.k)
        for z in (0, 4.961, 5.26, 10.633):
            g.b(x, -0.279, z, 0.835, 0.895, 0.276, ASH)
    for z in (5.259, 10.633, 14.647):
        cornice(g, 22.428, z, 0.719)
    for k in range(55):
        g.b((k - 27) * 0.397, -0.326, 15.571, 0.117, 0.172, 0.513, TRIM)
    g.b(0, -0.281, 16.087, 22.428, 0.284, 0.166, TRIM)
    for s in (-1, 1):
        x, y, _ = g.p(9.258 * s, 0.974, 0)
        shaft(x, y, 14.496, 4.619, 1.688, ASH, f.k, 20)
        for z in (15.12, 15.83, 18.651, 19.119):
            shaft(x, y, z, 0.212, 1.852, TRIM, f.k, 20)
        for k in range(12):
            a = tau * k / 12
            u = Frame(x, y, a, f.k).at(0, -1.661)
            pane(u, 0, 16.181, 0.614, 2.176, BRONZE, GLASS, 1, 2)
        for k in range(9):

            def drum(i, x=x, y=y):
                return ring(
                    x,
                    y,
                    19.302 + 1.809 * sin(i * pi / 18),
                    max(0.079, 1.786 * cos(i * pi / 18)),
                    20,
                )

            shell(drum(k), drum(k + 1), LEAD, f.k)
        shaft(x, y, 21.04, 0.783, 0.119, GILT, f.k)
    side = front(r[2], r[1], f.k)
    for i in range(7):
        u = dist(r[1], r[2]) / 2 - (i + 0.5) * 3.374
        for z in (1.18, 6.341, 11.274):
            pane(side, u, z, 2.01, 3.196, BRONZE, GLASS, 2, 2)
            side.b(u, -0.103, z - 0.219, 2.44, 0.436, 0.217, TRIM)


def harris():
    # Harris & Dixon. Seven arches, seven pairs of attic sashes. The
    # northern shop and the two southern windows frame Bull's Head Passage.
    r = survey(143113914)
    f = front(r[1], r[-2], 61381)
    p = Polygon(r[1:-1])
    route = f.outline([(-4.216, -2), (-0.983, -2), (-0.983, 23), (-4.216, 23)])
    for part in pieces(p.difference(route)):
        prism(part, 0, 4.14, ASH, f.k, ASH)
    prism(p, 4.14, 18.931, ASH, f.k, LEAD)
    rim(p, 18.93, 0.477, 0.063, ASH, f.k)
    for z in (4.14, 9.292, 13.798, 17.971):
        cornice(f, 19.418, z, 0.63 if z > 16 else 0.424)
    for s in (-1, 1):
        for j in range(22):
            f.b(
                s * 9.18,
                -0.099,
                5.12 + j * 0.392,
                1.018 if j % 2 == 0 else 0.736,
                0.316,
                0.349,
                TRIM,
            )
    for j in range(7):
        x = (j - 3) * 2.587
        archbay(f, x, 5.311, 1.476, 2.696)
        archbay(f, x, 10.381, 1.469, 2.199)
        for s in (-1, 1):
            pane(f, x + 0.481 * s, 14.942, 0.849, 2.741, TRIM, GLASS, 1, 2, -0.074)
        for z, h, radius in [
            (14.755, 0.311, 0.143),
            (15.071, 1.017, 0.092),
            (16.093, 0.143, 0.119),
            (16.244, 1.298, 0.108),
            (17.543, 0.193, 0.158),
        ]:
            shaft(*f.p(x, -0.147, z), h, radius, ASH, f.k)
        f.b(x, -0.159, 17.711, 0.382, 0.383, 0.161, TRIM)
    for i in range(8):
        x = (i - 3.5) * 2.587
        f.b(x, -0.111, 14.73, 0.572, 0.331, 3.174, TRIM)
        for j in range(5):
            f.b(x + (j - 2) * 0.097, -0.284, 14.864, 0.037, 0.035, 0.87, SHADE)
        for z in (15.792, 17.746):
            f.b(x, -0.186, z, 0.664, 0.332, 0.123, ASH)
        f.bar((x - 0.188, -0.297, 17.17), (x + 0.188, -0.297, 17.519), 0.045, ASH)
        f.bar((x + 0.188, -0.297, 17.17), (x - 0.188, -0.297, 17.519), 0.045, ASH)
    # Guilloche frieze, modelled in relief above the arch keys.
    for k in range(65):
        x = (k - 32) * 0.292
        for j in range(10):

            def scroll(i, x=x):
                return (
                    x + 0.147 * cos(i * tau / 10),
                    -0.219,
                    14.059 + 0.103 * sin(i * tau / 10),
                )

            f.bar(scroll(j), scroll(j + 1), 0.022, SHADE)
    stall(f, -7.008, 4.63, GREEN, 62554, 5, "ROBERT DYAS", -1)
    stall(f, 1.341, 3.896, BRONZE, 62555, 2, entry=1)
    stall(f, 5.352, 3.854, BRONZE, 62556, 2, entry=-1)
    door(f, 8.471, 1.427, BRONZE, h=3.036)
    arch(f, 8.466, 3.139, 0.722, 0.178, -0.281, TRIM, GLASS)
    for x in (-9.369, -4.52, -0.703, 7.621, 9.433):
        f.b(x, -0.131, 0.14, 0.612, 0.695, 0.462, SHADE)
        for j in range(9):
            f.b(x, -0.161, 0.611 + 0.35 * j, 0.576, 0.551, 0.328, TRIM)
        for z, w in [(3.779, 0.689), (3.901, 0.781), (4.033, 0.861)]:
            f.b(x, -0.162, z, w, w * 0.93, 0.127, TRIM)
    f.b(-2.597, 4.022, 0.022, 3.238, 8.923, 0.084, PAVING)
    f.b(-2.6, -0.329, 4.182, 3.272, 0.126, 0.36, IRON)
    lettering(
        f, "BULL'S HEAD PASSAGE", -2.599, -0.404, 4.265, 2.666, 0.187, WHITE, False
    )
    for x, s in [(-4.179, 1), (-1.021, -1)]:
        g = f.at(x, 0, s * pi / 2)
        for i in range(4):
            xx = s * (i * 1.83 + 1.014)
            g.b(xx, -0.004, 0.127, 1.825, 0.087, 0.602, BRONZE)
            if i == 0:
                idx = 62557 if s == 1 else 64746
                display(g, s * 3.74, idx, 7.32, 1 if s == 1 else 5)
            pane(
                g.at(0, 0, index=idx - g.k),
                xx,
                0.749,
                1.704,
                2.401,
                BRONZE,
                120,
                2,
                1,
                -0.065,
            )
            g.b(xx, -0.05, 3.245, 1.821, 0.238, 0.348, BRONZE)
        if s == 1:
            for y in (1.104, 3.977, 6.75):
                f.b(-2.58, y, 3.946, 0.291, 0.367, 0.189, LAMP)
        shaft(*f.p(x + 0.236 * s, -0.691, 0.123), 1.172, 0.087, IRON, f.k)
        shaft(*f.p(x + 0.236 * s, -0.691, 1.082), 0.092, 0.095, RED, f.k)
    for k in range(2):
        f.b(3.2, 10.49 + 6 * k, 18.931, 5.219, 3.864, 0.957, LEAD)
        for i in range(7):
            f.b(3.2, 10.49 + 6 * k, 19.06 + i * 0.121, 5.402, 4.172, 0.052, BRONZE)
    for u, v in itertools.pairwise(r[1:-1]):
        w = dist(u, v)
        if w < 3.6:
            continue
        g = front(v, u, f.k)
        n = round(w / 2.73)
        for j in range(n):
            for z in (5.416, 10.242, 14.846):
                pane(g, w * ((j + 0.5) / n - 0.5), z, 1.367, 2.315, TRIM, GLASS, 2, 2)


def deco():
    # Red line from the 2022 planning statement, clipped to adjoining surveys.
    f = front((10.59, 322.33), (2.03, 299.57), 61385)
    p = Polygon(
        [
            (2.03, 299.57),
            (10.59, 322.33),
            (23.12, 318.2),
            (40.35, 314.85),
            (52.92, 311.34),
            (51.01, 293.65),
            (50.43, 289.932),
            (28.77, 290.571),
            (19.22, 293.41),
            (13.12, 295.5),
            (13.51, 296.39),
        ]
    )
    for number in [143113914, 143113927, 143113935]:
        p = p.difference(Polygon(survey(number)))
    p = max(pieces(p), key=lambda a: a.area)
    # Retain the Art Deco flank above a recessed ground floor. The
    # continuous footway 1511787495 passes beneath the edge of the soffit.
    setback = 0.883
    shop_line = f.outline([(-60, setback), (60, setback), (60, 65), (-60, 65)])
    prism(p.intersection(shop_line), 0, 4.236, ASH, f.k, ASH)
    prism(p, 4.235, 17.3, ASH, f.k, LEAD)
    rim(p, 17.3, 0.427, 0.041, WHITE, f.k)
    levels = [(17.28, 24.56, 2.81), (24.55, 28.07, 5.429), (28.061, 31.47, 7.497)]
    for z, h, d in levels:
        step = p.intersection(f.outline([(-39, d), (39, d), (39, 63), (-39, 63)]))
        prism(step, z, h, 191, f.k, LEAD)
        rim(step, h, 0.292, 0.117, TRIM, f.k)
        for a, b in zip(step.exterior.coords, list(step.exterior.coords)[1:]):
            g = front(a, b, f.k)
            w = dist(a, b)
            if w < 1:
                continue
            n = max(1, round(w / 1.534))
            for i in range(n + 1):
                g.b(w * (i / n - 0.5), 0, z, 0.122, 0.26, h - z, 227)
            for i in range(2 if h - z > 5 else 1):
                g.b(0, 0, z + i * 3.51, w, 0.369, 0.776, BRONZE)
    # Triple central lights divided by combed Portland stone uprights.
    for x, w in [(-10.51, 1.663), (-6, 5.01), (0, 5.01), (6, 5.01), (10.51, 1.663)]:
        for k in range(3):
            z = 4.844 + 3.74 * k
            pane(f, x, z, w, 2.823, IRON, GLASS, 3 if w > 3 else 1, 1, -0.098)
            f.b(x, -0.101, z + 2.831, w, 0.177, 0.823, BRONZE)
            for y in (2.977, 3.457):
                f.b(x, -0.21, z + y, w, 0.067, 0.058, 227)
            for j in range(3 if w > 3 else 1):
                h = x + (j - 1) * w / 3 if w > 3 else x
                f.b(h, -0.207, z + 3.078, 1.136, 0.072, 0.294, IRON)
                f.b(h, -0.244, z + 3.12, 0.833, 0.043, 0.217, BRONZE)
        for j in range(2 if w > 3 else 0):
            f.b(x + w * (j - 0.5) / 3, -0.198, 4.786, 0.098, 0.204, 11.17, IRON)
    for x in (-11.77, -9.109, -3, 3, 9.109, 11.77):
        f.b(x, -0.089, 4.675, 0.797, 0.565, 11.959, TRIM)
        for i in range(72):
            f.b(x, -0.386, 5.181 + i * 0.152, 0.561, 0.083, 0.099, ASH)
    for z, d, h in [
        (4.232, 0.612, 0.351),
        (4.589, 0.393, 0.193),
        (16.063, 0.413, 0.83),
        (16.903, 0.62, 0.162),
        (17.083, 0.421, 0.361),
    ]:
        f.b(0, -d * 0.5, z, 24.332, d, h, TRIM)
    f = f.at(0, setback)
    for s in (-1, 1):
        for i in range(2):
            number = 64747 + i + 2 * int(s > 0)
            stall(
                f,
                s * (5.351 + 4.48 * i),
                4.214,
                BRONZE if i else IRON,
                number,
                [0, 4, 5, 7][number - 64747],
                entry=-s,
            )
        f.b(s * 2.907, -0.201, 0.127, 0.726, 0.804, 4.08, TRIM)
        f.b(s * 5.11, -0.473, 3.818, 4.68, 0.873, 0.134, BRONZE)
        door(f, s * 0.667, 1.299, BRONZE, -0.171, 3.418)
        pane(f, s * 1.912, 0.24, 1.141, 3.338, BRONZE, GLASS, 1, 2, -0.143)
    f.b(0, -0.093, 3.66, 5.171, 0.403, 0.55, IRON)
    f.sign("85", 0, -0.314, 3.739, 0.629, 0.364, WHITE)
    # Mat recess and narrow drainage channels, aligned with the portals.
    for x in (-9.831, -5.351, 0, 5.351, 9.831):
        f.b(x, -0.911, 0.103, 2.371, 0.759, 0.015, SETTS)
        for i in range(6):
            f.b(x, -0.706 - i * 0.069, 0.12, 1.941, 0.022, 0.014, BRONZE)
    f = f.at(0, -setback)
    for x in (-4.5, 4.5):
        f.b(x, 28, 31.469, 7.156, 10.27, 1.278, 228)
        for i in range(7):
            f.b(x, 28, 31.642 + i * 0.164, 7.359, 10.41, 0.075, 227)


def badge(f, x, ink, letters):
    # Cast bracket high enough to miss the shop door. Two faces, so the
    # projecting sign reads along the aisle in either direction.
    f.b(x, -0.704, 3.541, 0.052, 1.164, 0.069, BRONZE)
    f.bar((x, -0.243, 3.916), (x, -0.923, 3.578), 0.034, BRONZE)
    for i in (-1, 1):
        f.b(x, -0.911 + i * 0.195, 3.276, 0.039, 0.033, 0.269, GILT)
    f.b(x, -0.911, 2.574, 0.081, 0.731, 0.729, GILT)
    for s in (-1, 1):
        g = f.at(x, -0.911, s * pi / 2)
        g.wall(0, -0.046, 2.606, 0.676, 0.669, ink)
        for k in range(20):
            a, b = tau * k / 20, tau * (k + 1) / 20
            g.bar(
                (0.271 * cos(a), -0.054, 2.937 + 0.269 * sin(a)),
                (0.271 * cos(b), -0.054, 2.937 + 0.269 * sin(b)),
                0.014,
                GILT,
            )
        lettering(
            g,
            letters,
            0,
            -0.066,
            2.84,
            0.361 if len(letters) == 2 else 0.188,
            0.193,
            WHITE,
        )


def avenue():
    # North counts up from Gracechurch. South returns from the crossing.
    # The 10 existing structural bays are retained. Set-outs within them
    # approximate the unit widths in the market's November 2026 directory.
    pitch = (56.36 - 3.55 / tan(pi / 8) - 7.5) / 10
    t = Frame(15.49, 331.19, -0.2549, 61410)
    north = [
        (IRON, "AUX MERVEILLEUX", "1", "F", 4),
        (IRON, "DE FRED", "2", "", 4),
        (IRON, "", "3", "", 4),
        (GREEN, "", "4", "", 2),
        (GREEN, "", "5", "", 2),
        (WINE, "SFRIGOLA", "6", "S", 7),
        (WINE, "", "7", "", 7),
        (BRONZE, "", "8", "", 0),
        (BRONZE, "HAGEN", "9", "H", 0),
        (BRONZE, "", "", "", 0),
    ]
    south = [
        (GREEN, "", "", "", 5),
        (GREEN, "", "", "", 6),
        (GREEN, "", "", "", 5),
        (WINE, "BUNS FROM HOME", "16", "B", 4),
        (IRON, "", "17", "", 3),
        (IRON, "AMATHUS", "18", "A", 3),
        (IRON, "", "19", "", 3),
        (BLUE, "", "20", "", 7),
        (BLUE, "PIZZA EXPRESS", "21", "P", 7),
        (BLUE, "", "22", "", 7),
    ]
    for s, units in [(1, north), (-1, south)]:
        for i, (ink, name, num, initial, kind) in enumerate(units):
            u = 7.5 + (i + 0.5) * pitch
            f = t.at(u, 3.55 * s, 0 if s == 1 else pi, index=i + 10 * s)
            idx = 62568 + i + 10 * int(s > 0)
            display(f, 0, idx, pitch, kind, name)
            f.b(0, -0.322, 3.154, pitch - 0.104, 0.106, 0.609, ink)
            for z in (3.171, 3.723):
                f.b(0, -0.382, z, pitch - 0.121, 0.061, 0.032, GILT)
            if name:
                lettering(
                    f,
                    name,
                    0,
                    -0.385,
                    3.337,
                    min(3.313, len(name) * 0.245),
                    0.239,
                    WHITE,
                    ink != BLUE,
                )
            if num and len(name) < 13:
                f.b(-1.613, -0.394, 3.266, 0.314, 0.056, 0.393, GILT)
                f.wall(-1.613, -0.428, 3.297, 0.271, 0.326, ink)
                f.sign(num, -1.613, -0.439, 3.386, 0.209, 0.144, WHITE)
            if initial:
                badge(f, 1.373, ink, initial)
            # Keep the central aisle and the column bases clear. Recase
            # the existing lights and repeated green/red stall risers.
            pos = (1 if (i + s + 4) % 2 == 0 else -1) * (pitch * 0.5 - 0.733)
            for j in (-1, 1):
                f.b(j * (pitch / 2 - 0.197), -0.192, 0.237, 0.167, 0.169, 2.919, ink)
                f.b(pos + j * 0.494, -0.241, 0.192, 0.092, 0.202, 2.604, ink)
                f.b(pos + j * 0.459, -0.342, 0.274, 0.019, 0.019, 2.362, GILT)
            f.b(pos, -0.235, 2.737, 1.128, 0.194, 0.142, ink)
            f.b(pos, -0.337, 0.224, 0.915, 0.054, 0.441, ink)
            f.b(pos, -0.371, 0.282, 0.816, 0.022, 0.332, GILT)
            f.wall(pos, -0.395, 0.301, 0.781, 0.293, ink)
            f.b(pos, -0.406, 0.158, 0.982, 0.286, 0.061, SHADE)
            for k in range(3):
                x = (k - 1.5) * 0.842 * (1 if pos > 0 else -1)
                f.b(x, -0.171, 0.273, 0.836, 0.116, 0.417, ink)
                f.wall(x, -0.236, 0.327, 0.734, 0.309, BRONZE)
                f.wall(x, -0.243, 0.354, 0.681, 0.251, ink)
            f.b(0, -0.176, 2.683, pitch - 0.402, 0.094, 0.069, ink)
            for j in range(7):
                x = (j - 3) * 0.511
                for sign in (-1, 1):
                    f.bar(
                        (x, -0.224, 2.756),
                        (x + sign * 0.219, -0.224, 3.12),
                        0.018,
                        GILT,
                    )
            if 4 <= i <= 9 and s == -1:
                # Upper restaurant windows tie six bays together.
                f.b(0, -0.241, 4.409, pitch - 0.087, 0.153, 0.298, WINE)
                if i in (5, 8):
                    lettering(
                        f, "LUC'S BRASSERIE", 0, -0.332, 4.475, 2.42, 0.166, WHITE
                    )
    for s, ink in ((-1, GREEN), (1, WINE)):
        g = t.at(4.02, s * 3.811, 0 if s == 1 else pi)
        g.b(0, -0.312, 3.251, 6.608, 0.088, 0.417, ink)
        if s == 1:
            lettering(g, "CHANGO EMPANADAS", 0, -0.367, 3.336, 3.403, 0.233, WHITE)


def run():
    trees()
    pub()
    register()
    harris()
    deco()
    avenue()


def update_displays():
    import json
    import struct

    from mesh import root

    path = root / "Model/fronts.json"
    rows = json.loads(path.read_bytes())
    for id, record in sorted(windows.items()):
        i = id - 62500
        if i == len(rows):
            rows.append(record)
        elif 62568 <= id < 62588:
            original = rows[i]
            assert (
                original["group"] == "market arcade"
                and dist(original["origin"], record["origin"]) < 0.002
            )
            for k in ("label", "kind", "variant", "node"):
                original[k] = record[k]
        else:
            assert rows[i]["group"] in ("City and river", "Merchant streets")
            rows[i] = record
    packed = b"".join(
        struct.pack(
            "<8f",
            *a["origin"],
            *a["axis"],
            a["width"],
            a["height"],
            2 * a["kind"] + a["variant"],
            a["depth"],
        )
        for a in rows
    )
    path.with_suffix(".bin").write_bytes(packed)
    path.write_text(json.dumps(rows, ensure_ascii=False, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    run()
    update_displays()
