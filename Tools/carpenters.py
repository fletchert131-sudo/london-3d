# Design contribution, Claude Opus 5.6
"""The Carpenters Arms, Whitfield Street / Howland Street: relief for one street wall.
Local x < 0 projects over the pavement, y runs along the wall, z is up. block() is centred on y."""

from math import sin, cos, pi
from wren import block
from lettering import letters

BOTTLE, CREAM, BRICK, GREEN, PUBGLASS, LAMP = 248, 249, 250, 251, 252, 253
GOLD, IVORY, BLACK, GLASS, OAK = 254, 255, 178, 201, 179
GROUND, HEAD, SILL = 4.35, 3.2, 0.8  # ground storey, opening heads, pub window sills
ROWS = ((5.15, 1.75), (7.85, 1.5))  # upper window sill height, window height


def slab(f, y0, y1, z0, z1, d, m, x=0):
    if y1 - y0 > 0.005 and z1 - z0 > 0.005:
        block(f, x, (y0 + y1) / 2, z0, y1 - y0, d, z1 - z0, m)


def sheet(f, a, b, c, d, m, o=(0, 0, -0.012)):
    f.face(a, b, c, d, m)  # thin two-sided cloth or plate
    f.face(*[tuple(p[i] + o[i] for i in range(3)) for p in (d, c, b, a)], m)


def gaps(w, openings):
    at = -w / 2
    for y, b in sorted(openings):
        yield at, y - b / 2
        at = y + b / 2
    yield at, w / 2


def tiles(f, y0, y1, z0, z1, d):
    slab(f, y0, y1, z0, z1, d - 0.014, CREAM)
    ny, nz = max(1, round((y1 - y0) / 0.42)), max(1, round((z1 - z0) / 0.3))
    p, q = (y1 - y0) / ny, (z1 - z0) / nz
    for i in range(ny):
        for k in range(nz):
            block(f, -d + 0.014, y0 + (i + 0.5) * p, z0 + k * q + 0.006, p - 0.012, 0.014, q - 0.012, CREAM)


def border(f, y0, y1, z0, z1, t, d, m, x=0):
    slab(f, y0, y0 + t, z0, z1, d, m, x)
    slab(f, y1 - t, y1, z0, z1, d, m, x)
    slab(f, y0 + t, y1 - t, z0, z0 + t, d, m, x)
    slab(f, y0 + t, y1 - t, z1 - t, z1, d, m, x)


def lattice(f, y0, y1, z0, z1, x, cell=0.27):
    ny, nz = max(1, round((y1 - y0) / cell)), max(1, round((z1 - z0) / (cell * 1.3)))
    p, q = (y1 - y0) / ny, (z1 - z0) / nz
    for i in range(ny):
        for k in range(nz):
            a, b, c, d = y0 + i * p, y0 + (i + 1) * p, z0 + k * q, z0 + (k + 1) * q
            f.rail((x, a, c), (x, b, d), 0.012, BLACK)
            f.rail((x, a, d), (x, b, c), 0.012, BLACK)


def pub_window(f, y, w):
    a, b, mid = y - w / 2, y + w / 2, 2.38
    slab(f, a, b, SILL, HEAD, 0.02, PUBGLASS)
    border(f, a, b, SILL, HEAD, 0.075, 0.10, GREEN)
    slab(f, a, b, mid, mid + 0.08, 0.11, GREEN)
    slab(f, a - 0.04, b + 0.04, SILL - 0.07, SILL, 0.23, BOTTLE)
    slab(f, a, b, 0.3, SILL - 0.07, 0.12, CREAM)
    border(f, a + 0.1, b - 0.1, 0.36, SILL - 0.11, 0.05, 0.025, BOTTLE, -0.12)
    n = max(2, round(w / 0.85))
    p = (w - 0.15) / n
    for i in range(n):
        u = a + 0.075 + i * p
        border(f, u, u + p, SILL + 0.075, mid, 0.028, 0.075, GREEN)
        border(f, u, u + p, mid + 0.08, HEAD - 0.075, 0.024, 0.07, GREEN)
        lattice(f, u + 0.024, u + p - 0.024, mid + 0.104, HEAD - 0.1, -0.03)
        for j in (1, 2):  # rectangular lead cames below the transom
            slab(f, u + p * j / 3 - 0.006, u + p * j / 3 + 0.006, SILL + 0.1, mid - 0.03, 0.034, BLACK)
        for k in range(1, 4):
            z = SILL + 0.075 + (mid - SILL - 0.075) * k / 4
            slab(f, u + 0.028, u + p - 0.028, z - 0.006, z + 0.006, 0.034, BLACK)


def door(f, y, w):
    a, b = y - w / 2, y + w / 2
    slab(f, a, b, 0, 0.08, 0.34, BLACK)
    slab(f, a, b, 0.08, HEAD, 0.02, PUBGLASS)
    border(f, a, b, 0.08, HEAD, 0.08, 0.12, GREEN)
    slab(f, a, b, 2.4, 2.5, 0.13, GREEN)
    lattice(f, a + 0.08, b - 0.08, 2.5, HEAD - 0.08, -0.03, 0.22)
    for u, v, side in ((a + 0.08, y - 0.006, 1), (y + 0.006, b - 0.08, -1)):
        slab(f, u, v, 0.1, 1.05, 0.055, GREEN)
        border(f, u, v, 1.05, 2.4, 0.085, 0.055, GREEN)
        border(f, u + 0.085, v - 0.085, 1.135, 2.315, 0.018, 0.022, OAK, -0.045)
        slab(f, u + 0.085, v - 0.085, 1.70, 1.72, 0.045, GREEN)
        border(f, u + 0.08, v - 0.08, 0.38, 0.97, 0.025, 0.025, GREEN, -0.055)
        slab(f, u + 0.03, v - 0.03, 0.13, 0.29, 0.012, GOLD, -0.055)
        hy = y - side * 0.055
        f.rail((-0.12, hy, 1.08), (-0.12, hy, 1.5), 0.024, GOLD)
        for z in (1.1, 1.48):
            f.rail((-0.05, hy, z), (-0.12, hy, z), 0.02, GOLD)


def casement(f, y, z, w, h):
    a, b, top = y - w / 2, y + w / 2, z + h * 0.72
    slab(f, a, b, z, z + h, 0.02, GLASS)
    border(f, a, b, z, z + h, 0.04, 0.075, IVORY)
    p = (w - 0.08) / 3
    for i in range(3):
        u = a + 0.04 + i * p
        border(f, u, u + p, z + 0.04, top, 0.022, 0.06, IVORY)
        border(f, u, u + p, top, z + h - 0.04, 0.022, 0.06, IVORY)
        for k in (1, 2):
            bar = z + 0.04 + (top - z - 0.04) * k / 3
            slab(f, u, u + p, bar - 0.008, bar + 0.008, 0.045, IVORY)
        f.rail((-0.075, u + p - 0.04, z + 0.5), (-0.075, u + p - 0.04, z + 0.62), 0.014, GOLD)
    slab(f, a - 0.1, b + 0.1, z - 0.09, z, 0.21, CREAM)
    slab(f, a - 0.06, b + 0.06, z - 0.13, z - 0.09, 0.16, CREAM)
    n = 2 * int(w / 0.22) + 1  # soldier-course lintel
    for i in range(n):
        block(f, 0, a - 0.1 + (i + 0.5) * (w + 0.2) / n, z + h, (w + 0.2) / n - 0.012, 0.138, 0.225, BRICK)


def awning(f, y, w, text_w):
    n = 2 * int(w / 0.62) + 1
    p, x0, x1, z0, z1 = w / n, -0.19, -1.22, 3.32, 2.86

    def pt(yy, t, sag):
        return x0 + (x1 - x0) * t, yy, z0 + (z1 - z0) * t - sag * sin(pi * t)

    for i in range(n):
        a, m = y - w / 2 + i * p, GREEN if i % 2 else BOTTLE
        for u, v, s, r in ((a, a + p / 2, 0, 0.05), (a + p / 2, a + p, 0.05, 0)):
            for k in range(3):  # canvas sagging between its ribs
                t, q = k / 3, (k + 1) / 3
                sheet(f, pt(u, t, s), pt(v, t, r), pt(v, q, r), pt(u, q, s), m)
        fold = [
            (x1 - 0.015 - 0.03 * sin(2 * pi * j / 6), a + p * j / 6, z1 - 0.37 - 0.08 * sin(pi * j / 6))
            for j in range(7)
        ]
        for (xa, ya, za), (xb, yb, zb) in zip(fold, fold[1:]):
            sheet(f, (xa, ya, za), (xa, ya, z1 - 0.29), (xb, yb, z1 - 0.29), (xb, yb, zb), m, (0.008, 0, 0))
    block(f, x1, y, z1 - 0.3, w, 0.03, 0.3, GREEN)
    letters(f, "THE CARPENTERS ARMS", x1 - 0.04, y, z1 - 0.245, text_w, 0.19, IVORY)
    for z in (z1 - 0.01, z1 - 0.29):
        f.rail((x1 - 0.03, y - w / 2, z), (x1 - 0.03, y + w / 2, z), 0.016, GOLD)
    for yy in (y - w / 2 + 0.04, y + w / 2 - 0.04):
        f.rail((x0, yy, 2.5), (x1, yy, z1 - 0.06), 0.028, BLACK)


def lantern(f, y):
    f.rail((-0.15, y, 2.36), (-0.34, y, 2.2), 0.025, GOLD)
    f.lathe(-0.34, y, [(2.17, 0.02), (2.2, 0.065), (2.23, 0.065)], GOLD, 8)
    f.lathe(-0.34, y, [(2.23, 0.055), (2.47, 0.08)], LAMP, 8)
    f.lathe(-0.34, y, [(2.47, 0.092), (2.5, 0.092), (2.58, 0.035), (2.64, 0.012)], GOLD, 8)


def fascia_lamp(f, y):
    f.rail((-0.4, y, 4.24), (-0.7, y, 4.31), 0.025, GOLD)
    f.rail((-0.7, y, 4.31), (-0.78, y, 4.17), 0.025, GOLD)
    f.lathe(-0.78, y, [(4.03, 0.125), (4.12, 0.07), (4.2, 0.025)], GREEN, 10)
    f.ball(-0.78, y, 4.04, 0.1, 0.1, 0.08, LAMP)


def planter(f, y, w):
    block(f, -0.13, y, GROUND, w, 0.26, 0.22, GREEN)
    block(f, -0.12, y, GROUND + 0.2, w + 0.04, 0.29, 0.04, BOTTLE)
    n = int(w / 0.2)
    for i in range(n):
        yy, r = y - w / 2 + (i + 0.5) * w / n, sin(i * 2.4 + y)
        f.ball(-0.26, yy, 4.65 + 0.04 * r, 0.24, 0.25, 0.25 + 0.06 * r, GREEN if i % 2 else BOTTLE, 7, 4)
        f.ball(-0.39, yy + 0.04 * r, 4.7 + 0.06 * r, 0.06, 0.06, 0.06, GOLD if i % 3 == 0 else IVORY, 6, 4)
        if i % 2:
            f.ball(-0.42, yy, 4.52 + 0.03 * r, 0.1, 0.13, 0.24, BOTTLE, 6, 4)


def hanging_sign(f, y):
    f.rail((-0.1, y, 6.95), (-1.5, y, 6.95), 0.045, BLACK)
    arc = [(-0.12 - 1.25 * sin(k * pi / 16), y, 6.95 + 0.38 * cos(k * pi / 16)) for k in range(9)]
    curl = [(-0.45 - 0.15 * cos(k * pi / 5), y, 7.12 + 0.13 * sin(k * pi / 5)) for k in range(9)]
    for path, m in ((arc, BLACK), (curl, GOLD)):
        for a, b in zip(path, path[1:]):
            f.rail(a, b, 0.025, m)
    f.ball(-1.53, y, 6.95, 0.1, 0.1, 0.1, GOLD)
    for x in (-0.6, -1.16):
        f.rail((x, y, 6.95), (x, y, 6.68), 0.02, GOLD)
    block(f, -0.38, y, 5.35, 0.07, 1, 1.35, GREEN)
    rows = ((6.55, 0.34), (6.15, 0.34), (5.95, 0.27), (5.8, 0.15), (5.7, 0.01))
    for turn in (pi / 2, -pi / 2):  # the same face painted on both sides
        g = f.child(-0.88, y, turn)
        slab(g, -0.43, 0.43, 5.65, 6.62, 0.01, IVORY, -0.035)
        border(g, -0.5, 0.5, 5.35, 6.7, 0.035, 0.022, GOLD, -0.035)
        for (za, a), (zb, b) in zip(rows, rows[1:]):
            sheet(
                g,
                (-0.052, -b, zb),
                (-0.052, -a, za),
                (-0.052, a, za),
                (-0.052, b, zb),
                BLACK,
                (0.004, 0, 0),
            )
            for s in (-1, 1):
                g.rail((-0.054, s * a, za), (-0.054, s * b, zb), 0.02, GOLD)
        g.rail((-0.054, -0.34, 6.55), (-0.054, 0.34, 6.55), 0.02, GOLD)
        sheet(
            g,
            (-0.064, -0.238, 5.986),
            (-0.064, 0.125, 6.44),
            (-0.064, 0.215, 6.36),
            (-0.064, -0.202, 5.954),
            IVORY,
            (0.004, 0, 0),
        )
        g.rail((-0.066, 0.14, 6.44), (-0.066, 0.24, 6.35), 0.055, OAK)  # saw handle
        g.rail((-0.078, 0.2, 5.98), (-0.078, -0.16, 6.38), 0.032, OAK)  # crossed mallet
        g.rail((-0.08, -0.235, 6.313), (-0.08, -0.085, 6.447), 0.085, GOLD)
        for s in (-1, 1):
            g.rail((-0.062, 0, 6.03), (-0.062, s * 0.075, 5.85), 0.018, GOLD)
        letters(g, "CARPENTERS ARMS", -0.046, 0, 5.46, 0.82, 0.11, IVORY)


def table(f, y):
    x = -1.25
    f.lathe(x, y, [(0, 0.2), (0.03, 0.2), (0.06, 0.035), (0.68, 0.03), (0.7, 0.12)], BLACK)
    f.lathe(x, y, [(0.7, 0.29), (0.715, 0.3), (0.735, 0.3), (0.745, 0.29), (0.745, 0)], OAK, 20)
    for s in (-1, 1):
        f.lathe(x + s * 0.08, y + s * 0.12, [(0.745, 0.028), (0.86, 0.038)], GOLD, 8)
        f.lathe(x + s * 0.08, y + s * 0.12, [(0.86, 0.039), (0.885, 0.037), (0.885, 0)], IVORY, 8)
        yy = y + s * 0.56
        f.lathe(x, yy, [(0.43, 0.15), (0.44, 0.17), (0.47, 0.17), (0.48, 0.155), (0.48, 0)], OAK, 14)
        legs = [(cos(k * pi / 2 + pi / 4), sin(k * pi / 2 + pi / 4)) for k in range(4)]
        for (a, b), (c, d) in zip(legs, legs[1:] + legs[:1]):
            f.rail((x + 0.16 * a, yy + 0.16 * b, 0), (x + 0.11 * a, yy + 0.11 * b, 0.44), 0.024, BLACK)
            f.rail(
                (x + 0.142 * a, yy + 0.142 * b, 0.16), (x + 0.142 * c, yy + 0.142 * d, 0.16), 0.016, BLACK
            )


def chalkboard(f, y):
    g = f.child(-1.2, y, 0.12)
    slab(g, -0.3, 0.3, 0.2, 1.12, 0.025, BLACK)
    border(g, -0.34, 0.34, 0.16, 1.16, 0.045, 0.045, OAK, 0.005)
    for s in (-1, 1):
        slab(g, s * 0.3 - 0.025, s * 0.3 + 0.025, 0, 0.17, 0.04, OAK)
        g.rail((0.01, s * 0.27, 1.1), (0.36, s * 0.27, 0), 0.03, OAK)
    for word, z, b in (("ALES", 0.86, 0.38), ("AND", 0.66, 0.22), ("STOUTS", 0.42, 0.46)):
        letters(g, word, -0.035, 0, z, b, 0.13, IVORY)


def frontage(f, w, h, long):
    s = w / (17.1 if long else 6.55)
    if long:
        wins, doors = ((-6.75, 2.5), (-2.1, 2.7), (1.45, 2.7), (6.5, 2.6)), ((-4.55, 1.2), (3.9, 1.2))
        ups, lamps, shade = (-6.6, -3.3, 0, 3.3, 6.6), (-5.325, -3.7, 3.05, 4.85), (-0.325, 6.45, 5.5)
        signs = (("WENLOCK", -5.7, 3.0), ("ALES AND STOUTS", 5.45, 4.3))
    else:
        wins, doors = ((-1.55, 2.3), (2.15, 1.5)), ((0.55, 1.1),)
        ups, lamps, shade = (-1.6, 1.6), (-0.2, 1.25), (-1.55, 2.5, 2.25)
        signs = (("WENLOCK", -1.65, 2.1), ("ALES AND STOUTS", 1.5, 2.8))
    wins, doors = [[(y * s, b * s) for y, b in part] for part in (wins, doors)]
    ups, bay = [y * s for y in ups], 1.5 * s
    for a, b in gaps(w, wins + doors):  # faience piers with bottle green margins
        tiles(f, a, b, 0.3, HEAD, 0.15)
        slab(f, a, b, 0, 0.3, 0.19, BOTTLE)
        for u in (a, b - 0.07):
            slab(f, u, u + 0.07, 0.3, HEAD, 0.17, BOTTLE)
    for y, b in wins:
        slab(f, y - b / 2, y + b / 2, 0, 0.3, 0.19, BOTTLE)
        pub_window(f, y, b)
    for y, b in doors:
        door(f, y, b)
    e = w / 2
    tiles(f, -e, e, 3.34, 3.96, 0.16)
    for z0, z1, d, m in (
        (HEAD, 3.34, 0.19, BOTTLE),
        (3.96, 4.08, 0.19, BOTTLE),
        (4.08, 4.16, 0.26, CREAM),
        (4.16, 4.27, 0.35, CREAM),
        (4.27, GROUND, 0.42, BOTTLE),
    ):
        slab(f, -e, e, z0, z1, d, m)
    for word, y, b in signs:
        letters(f, word, -0.171, y * s, 3.46, b * s, 0.38, BOTTLE)
        for k in (-0.3, 0.3):
            fascia_lamp(f, (y + k * b) * s)
    for y in lamps:
        lantern(f, y * s)
    awning(f, *(v * s for v in shade))
    for a, b in gaps(w, [(y, bay) for y in ups]):
        slab(f, a, b, GROUND, h, 0.12, BRICK)
    for y in ups:  # brick skin leaves true window reveals
        at = GROUND
        for z, tall in ROWS:
            slab(f, y - bay / 2, y + bay / 2, at, z, 0.12, BRICK)
            casement(f, y, z, bay, tall)
            at = z + tall
        slab(f, y - bay / 2, y + bay / 2, at, h, 0.12, BRICK)
        planter(f, y, 2.2 * s)
    slab(f, -e, e, 7.38, 7.53, 0.15, BRICK)
    n = int(w / 0.3)
    for i in range(n):
        block(f, 0, -e + (i + 0.5) * w / n, h - 0.52, 0.12, 0.16, 0.1, BRICK)
    slab(f, -e, e, h - 0.42, h - 0.28, 0.18, BRICK)
    slab(f, -e, e, h - 0.09, h, 0.22, CREAM)
    pipe = -e + 0.25
    f.lathe(-0.19, pipe, [(GROUND, 0.045), (h - 0.8, 0.045), (h - 0.7, 0.1), (h - 0.54, 0.1)], BLACK, 10)
    for z in (5.2, 6.8, 8.4):
        block(f, -0.11, pipe, z, 0.16, 0.14, 0.04, BLACK)
    if long:
        hanging_sign(f, 1.65 * s)
        for y in (-2.1, 1.45, 6.5):
            table(f.child(0, 0, z=0.231), y * s)
        chalkboard(f.child(0, 0, z=0.231), -6.75 * s)
        cy = 4.95 * s  # chimney stands on the roof, behind the parapet
        for x, z, b, d, t, m in (
            (1.4, h, 1.7, 0.8, 1.15, BRICK),
            (1.46, h + 1.15, 1.82, 0.92, 0.1, BRICK),
            (1.5, h + 1.25, 1.9, 1, 0.07, CREAM),
        ):
            block(f, x, cy, z, b, d, t, m)
        for k in range(4):
            f.lathe(
                1,
                cy - 0.6 + k * 0.4,
                [(h + 1.32, 0.13), (h + 1.62, 0.1), (h + 1.66, 0.13), (h + 1.72, 0.13)],
                BRICK,
                10,
            )


def corner(f, w, h):
    # The splayed entrance is only 1.63 m. Carry the mitred tile courses
    # and coping through the turn without stretching the main pub bays.
    for side in (-1, 1):
        tiles(f, min(side * w / 2, side * 0.535), max(side * w / 2, side * 0.535), 0.23, HEAD, 0.157)
        block(f, -0.15, side * (w / 2 - 0.056), 0.23, 0.143, 0.046, HEAD - 0.23, BOTTLE)
    door(f, 0, 1.07)
    tiles(f, -w / 2, w / 2, 3.34, 3.96, 0.16)
    letters(f, "W", -0.174, 0, 3.445, 0.49, 0.409, BOTTLE, serif=True)
    for low, high, d, m in (
        (HEAD, 3.34, 0.19, BOTTLE),
        (3.96, 4.08, 0.19, BOTTLE),
        (4.08, 4.16, 0.26, CREAM),
        (4.16, 4.27, 0.35, CREAM),
        (4.27, GROUND, 0.42, BOTTLE),
        (GROUND, h, 0.115, BRICK),
        (7.38, 7.53, 0.15, BRICK),
        (h - 0.42, h - 0.28, 0.18, BRICK),
        (h - 0.09, h, 0.22, CREAM),
    ):
        block(f, 0, 0, low, w + 0.81 * d, d, high - low, m)
    lantern(f.child(0, 0, z=0.573), 0)
    for z, tall in ROWS:
        casement(f.child(-0.116, 0), 0, z, 1.07, tall)
