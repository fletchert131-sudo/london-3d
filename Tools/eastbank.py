"""The eastern end of Bank Street, the Churchill Place offices and Amory Tower.

Plans and survey datums are in Tests/EastBank.md. Local X points along the
estate grid on the north side of the dock and follows Marsh Wall on the south.
"""

from math import atan2, cos, pi, sin, tau
from random import Random

from bank_forms import Frame
from canary import roof_plant
from lettering import letters
from marsh import quay
from mesh import tri
from pancras import camera, course, front, panel, prism
from wardian import (
    ALLOY,
    BLUE,
    DARK,
    GLASS,
    GREY,
    LIGHT,
    ROOM,
    STEEL,
    WHITE,
    faces,
    planting,
    tree,
)

EXCLUDE = {
    183241875,
    140235068,
    5986929,
    183241873,
    373827544,
    887532529,
    887532530,
    140235964,
    193407939,
}
TEN = Frame(4692, -818, -0.172, key=58400)
ONE = Frame(4870, -536, -0.172, key=58420)
SOUTH = Frame(4839, -691, -0.172, key=58440)
AMORY = Frame(4919, -1097, -0.186, key=58460)
CAMERAS = [
    camera(ONE, "One Churchill Place", (98, 159, 119), (0, 0, 81), 60),
    camera(ONE, "Churchill Place atria", (23, -68, 8), (0, -30, 32), 68),
    camera(SOUTH, "25 Churchill Place", (-68, -113, 59), (0, 0, 59), 72),
    camera(TEN, "10 Upper Bank Street", (-76, -125, 86), (0, 3, 71), 69),
    camera(TEN, "Montgomery Square", (9, 85, 2.15), (-21, 64, 5.4), 63),
    camera(TEN, "Bank Street turning circle", (-59, -5, 2.3), (-33, 24, 9), 62),
    camera(AMORY, "Amory Tower", (72, -149, 98), (0, 0, 87), 68),
    camera(AMORY, "Liberty Square", (12.1, -17.62, 1.98), (6.37, -10.54, 2.96), 63),
]
STONE, WOOD, NAVY = 212, 208, 215


def sign(f, title, z, width, height, depth, m=LIGHT):
    letters(f.child(0, -depth, pi / 2), title, 0, 0, z, width, height, m, weight=0.112)


def edges(f, ring):
    for i, a in enumerate(ring):
        g, w = front(f, a, ring[(i + 1) % len(ring)])
        yield g.child(w / 2, 0), w


def wall(g, w, lo, hi, m, spacing=1.5, depth=0.147, trim=STEEL):
    panel(g, 0, 0, lo, w, hi - lo, m)
    n = max(1, round(w / spacing))
    for i in range(n):
        course(g, w * (i / n - 0.5), 0, lo, 0.089, depth, hi - lo, trim)


def hall(f, ring, high, face, name):
    prism(f, ring, high - 0.27, high, DARK, GREY)
    for i, (g, w) in enumerate(edges(f, ring)):
        wall(g, w, 0.04, high - 0.27, 20, 1.59, 0.204)
        for z in (0.13, 3.31, high - 0.97):
            course(g, 0, 0, z, w, 0.227, 0.142, DARK)
        if i != face:
            continue
        width = min(15.74, w * 0.82)
        g.block(0, -1.21, 4.18, width, 2.72, 0.34, DARK)
        g.block(0, -2.574, 4.51, width + 0.12, 0.12, 0.085, ALLOY)
        sign(g, name, 4.225, min(width * 0.81, len(name) * 0.247), 0.225, 2.59)
        for j in range(-4, 5):
            g.block(width * j / 10, -1.27, 4.119, 0.069, 2.34, 0.062, LIGHT)
        for x in (-1.84, 1.84):
            g.lathe(x, -0.26, [(0.11, 1.39), (3.51, 1.39)], GLASS, 18)
            for z, r, h, m in (
                (0.17, 1.42, 0.1, GREY),
                (3.48, 1.46, 0.17, STEEL),
                (3.66, 1.42, 0.06, LIGHT),
                (3.73, 1.49, 0.31, DARK),
            ):
                g.lathe(x, -0.26, [(z, r), (z + h, r)], m, 18)
            for i in range(-4, 5):
                a = i * pi / 9
                g.block(
                    x + 1.39 * sin(a),
                    -0.26 - 1.39 * cos(a),
                    0.13,
                    0.074,
                    0.092,
                    3.42,
                    ALLOY,
                    a,
                )
        for s in (-1, 1):
            h = g.child(s * (width * 0.5 - 0.38), -0.42)
            h.block(0, 0, 0.096, 0.59, 0.49, 2.06, DARK)
            panel(h, 0, -0.25, 0.65, 0.49, 1.34, STEEL)
            for j in range(6):
                panel(h, -0.033, -0.259, 0.86 + 0.142 * j, 0.28, 0.042, LIGHT)


def seat(f, x, y, a=0):
    g = f.child(x, y, a)
    for s in (-1, 1):
        g.block(0.95 * s, 0, 0.049, 0.136, 0.55, 0.426, GREY)
        g.rail((0.95 * s, 0.21, 0.39), (0.95 * s, 0.29, 0.89), 0.055, STEEL)
    for j in range(6):
        g.block(0, -0.254 + j * 0.098, 0.475, 2.34, 0.087, 0.071, WOOD)
    for j in range(3):
        g.block(0, 0.21 + 0.017 * j, 0.624 + 0.095 * j, 2.34, 0.074, 0.079, WOOD)


def lantern(f, x, y):
    f.lathe(
        x, y, [(0.075, 0.125), (0.53, 0.128), (0.71, 0.069), (3.68, 0.056)], DARK, 9
    )
    f.lathe(x, y, [(3.68, 0.106), (3.89, 0.236)], STEEL, 10)
    f.lathe(x, y, [(3.89, 0.235), (4.09, 0.309)], 123, 10)
    f.lathe(x, y, [(4.09, 0.345), (4.14, 0.351), (4.22, 0.116)], DARK, 10)


def kerb(f, p, q, w, side):
    # Single straight runs only. End before the crossing and turning heads.
    g, span = front(f, p, q)
    n = round(span / 1.36)
    for j in range(n):
        x = span * (j + 0.5) / n
        g.block(x, side * (w + 0.163), 0.117, span / n - 0.016, 0.226, 0.089, 106)
        if j % 9 == 3:
            g.block(x, side * (w + 0.511), 0.124, 0.708, 0.345, 0.012, 113)
            for t in range(-4, 5):
                g.block(
                    x + t * 0.069, side * (w + 0.511), 0.136, 0.032, 0.311, 0.004, 110
                )


def signal(f, x, y, a):
    g = f.child(x, y, a)
    g.lathe(0, 0, [(0.117, 0.087), (3.65, 0.061)], 124, 8)
    g.block(0, -0.12, 2.17, 0.45, 0.279, 1.296, 124)
    for j in range(3):
        b = g.child(0, -0.282, pi / 2)
        z = 2.43 + j * 0.392
        b.disk(0, 0, z, 0.158, GREY, 12)
        b.disk(-0.017, 0, z, 0.123, 125 if j == 2 else 124, 12)
        b.block(-0.098, 0, z + 0.151, 0.243, 0.326, 0.03, 124)
    g.block(0, -0.072, 0.99, 0.2, 0.21, 0.29, 217)
    panel(g, 0, -0.18, 1.032, 0.158, 0.216, 124)


def upper_bank(f, rng):
    # The podium only reaches about a fifth of the height of the north block.
    # Its two wings surround a higher plant enclosure on the dock side.
    base = [
        (-25.9, -58.3),
        (26.64, -58.3),
        (26.64, -52.43),
        (30.8, -52.43),
        (30.8, -20.9),
        (26.91, -20.9),
        (26.91, 4.2),
        (-30.2, 4.2),
        (-30.2, -52.43),
        (-25.9, -52.43),
    ]
    for i, (g, w) in enumerate(edges(f, base)):
        if i == 6:
            continue
        wall(g, w, 0.05, 30.8, 11, 1.58, 0.164)
        for j in range(7):
            z = 4.13 + 4.06 * j
            course(g, 0, 0, z, w, 0.274, 0.333, STEEL)
            panel(g, 0, -0.196, z - 0.73, w, 0.71, GREY)
        for j in range(max(1, round(w / 8))):
            x = (j / max(1, round(w / 8)) - 0.5) * w
            course(g, x, 0, 0.06, 0.45, 0.411, 30.7, ALLOY)
        course(g, 0, 0, 0.11, w, 0.23, 0.71, GREY)
    prism(f, base, 30.63, 30.86, ALLOY, GREY)
    # Raked roof above the waterfront glazing, sloping toward the main tower.
    for s in (-1, 1):
        g = f.child(13.17 * s + 0.37, -40.3)
        g.block(0, 0, 30.86, 25.6, 22.9, 4.98, 86)
        g.block(0, 0, 35.84, 25.91, 23.27, 0.22, ALLOY)
        for i in range(-6, 7):
            g.block(i * 1.94, 0, 36.063, 1.79, 22.69, 0.076, GREY)
        for x in (-6, -1, 6):
            roof_plant(g, x, 0, 36.14)
        for j in range(11):
            g.block(0, -11.59, 31.04 + 0.406 * j, 25.65, 0.28, 0.113, STEEL)
    f.block(0.4, -35, 36.062, 8.2, 14, 3.26, GREY)
    f.block(0.4, -35, 39.322, 8.48, 14.3, 0.21, ALLOY)
    for s in (-1, 1):
        for i in range(9):
            f.block(0.4 + 4.16 * s, -35, 36.2 + i * 0.352, 0.34, 13.78, 0.083, STEEL)
    for i in range(-9, 10):
        x = 0.38 + i * 2.76
        f.face(
            (x - 1.37, -58.32, 35.79),
            (x + 1.37, -58.32, 35.79),
            (x + 1.37, -51.9, 36),
            (x - 1.37, -51.9, 36),
            BLUE,
        )
        f.rail((x - 1.37, -58.32, 35.79), (x - 1.37, -51.9, 36), 0.115, ALLOY)
    for side in (-1, 1):
        f.block(0.38 + side * 26.08, -55.11, 30.86, 0.19, 6.42, 4.91, GLASS)
    f.block(0.38, -58.18, 30.86, 52.56, 0.32, 4.93, GLASS)
    for j in range(4):
        f.block(0.38, -58.37, 31.71 + j * 1.31, 52.57, 0.24, 0.097, STEEL)
    for i in range(-3, 4):
        planting(f, 7.45 * i, -23.87, 30.86, 6.92, 1.36, rng)
        for j in range(3):
            f.block(7.45 * i, -20 + j * 4, 30.86, 6.61, 3.65, 0.14, BLUE)
    hall(
        f,
        [(-31, 4.2), (30, 4.2), (30, 49.44), (-31, 49.44)],
        8.42,
        3,
        "10 UPPER BANK STREET",
    )
    # Three unequal parallel blades. Each extends past the glass at the ends.
    for i, (x, y, w, d, top) in enumerate(
        (
            (-0.36, 10.22, 66.85, 12.04, 138.8),
            (0.01, 29.22, 78.54, 25.96, 150.9),
            (-0.36, 46.82, 66.87, 9.24, 120.31),
        )
    ):
        g = f.child(x, y, key=f.key + 1 + 4 * i)
        prism(
            g,
            [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)],
            8.22,
            8.42,
            STEEL,
            GREY,
        )
        for side, (h, b) in enumerate(faces(g, w, d)):
            if side % 2 == 0:
                # Only detail the exposed wall above the neighbouring blade.
                if (i, side) in ((0, 2), (2, 0)):
                    continue
                start = 8.42
                if i == 1:
                    start = 138.8 if side == 0 else 120.31
                    for end in (-1, 1):
                        wall(
                            h.child(end * (b / 2 - 3.17), 0),
                            6.34,
                            8.42,
                            start,
                            11,
                            1.47,
                            0.54,
                            STEEL,
                        )
                wall(h, b, start, top, 11, 1.47, 0.54, STEEL)
                for s in (-1, 1):
                    h.block(
                        s * (b / 2 - 0.248), -0.09, 8.42, 0.654, 1.31, top - 7.83, ALLOY
                    )
            else:
                wall(h, b, 8.42, top - (6.14 if i == 1 else 0), 10, 1.51, 0.118)
                for j in range(33):
                    z = 8.42 + 4.06 * j
                    if z + 0.86 > top:
                        break
                    panel(h, 0, -0.051, z, b, 0.773, GREY)
                    for dz in (0.043, 0.719):
                        course(h, 0, 0, z + dz, b, 0.203, 0.094, ALLOY)
                if i == 1:
                    wall(h, b, top - 6.14, top, 167, 1.3, 0.08)
                    for z in (top - 6, top - 3.7, top - 0.18):
                        h.block(0, -0.09, z, b, 0.171, 0.11, STEEL)
            h.block(0, 0.045, top - 0.14, b, 0.31, 0.15, ALLOY)
        roof = top - (6.14 if i == 1 else 0.27)
        g.block(0, 0, roof - 0.26, w, d, 0.26, GREY)
        if i == 1:
            g.block(0, 0, roof, 51.2, 12.46, 5.17, 86)
            g.block(0, 0, roof + 5.17, 51.62, 12.93, 0.28, ALLOY)
            for j in range(-5, 6):
                roof_plant(g, j * 4.57, 0, roof + 5.45)
            for s in (-1, 1):
                for j in range(9):
                    g.block(0, s * 6.31, roof + j * 0.53, 51.34, 0.33, 0.113, STEEL)
                for x in (-36.8, 36.8):
                    g.lathe(x, s * 12.19, [(top, 0.11), (top + 0.87, 0.082)], GREY, 8)
                    g.lathe(
                        x, s * 12.19, [(top + 0.87, 0.171), (top + 1.21, 0.137)], 246, 8
                    )
        else:
            for j in range(-10, 11):
                g.block(j * 2.92, 0, roof, 2.76, d - 0.47, 0.084, STEEL)
    for s in (-1, 1):
        for y in (7, 16.92, 25, 34, 41.56, 48.81):
            if y == 25 and s == -1:
                continue
            x = s * (37.26 if 16 < y < 42 else 32.21)
            f.block(x, y, 0.05, 0.92, 0.96, 8.19, STEEL)
            f.block(x, y, 0.14, 1.03, 1.08, 0.42, GREY)
            f.block(x, y, 7.77, 1.13, 1.21, 0.51, ALLOY)
    for i in range(8):
        f.block(-34.61, 18.18 + 3 * i, 8.143, 5.4, 0.124, 0.077, LIGHT)


def square(f, rng):
    # The rail follows the water line, leaving the through walk clear behind it.
    quay((4632.6, -870.18), f.p(63.5, -62.11)[:2])
    f.block(0.1, -59.82, 0.021, 108.4, 3.64, 0.068, 105)
    f.block(-38.23, -27.69, 0.035, 14.97, 61.21, 0.06, 105)
    f.block(1, 53.36, 0.037, 83, 4.16, 0.06, 105)
    f.block(-42.17, 29.2, 0.036, 9.28, 47.89, 0.062, 105)
    for i in range(13):
        f.block(-38.23, -55 + i * 4.45, 0.095, 14.86, 0.147, 0.009, 106)
    for x in (-39.7, 34.11):
        for y in (-48, -30, -12):
            planting(f, x, y, 0.089, 3.48, 1.54, rng)
            seat(f, x, y - 1.08)
            lantern(f, x + (1.91 if x > 0 else 2.19), y)
    for y in (14, 39, 49):
        planting(f.child(-42.76, y, pi / 2), 0, 0, 0.099, 4.86, 1.19, rng)
        lantern(f, -45.18, y)
    for x in (-25, -18, 18, 25):
        planting(f, x, 52.43, 0.097, 4.54, 0.97, rng)
        seat(f, x, 53.39, pi)
    kerb(f, (-52.79, 19.44), (-50.68, 54.3), 3.33, -1)
    kerb(f, (-43, 58.16), (30.62, 57.99), 2.45, -1)
    kerb(f, (-43, 58.16), (-3.11, 58.07), 2.45, 1)
    signal(f, -46.41, 54.86, pi / 2)
    signal(f, 33.14, 54.98, pi / 2)
    # Fosterito at the east end of the Jubilee line platforms. A curved back
    # rises to a cylindrical hood. Its eastern mouth and the steps stay open.
    g = f.child(-26.75, 70.55)
    g.block(3.44, 0, 0.041, 27.3, 11.21, 0.054, 105)
    for j in range(-3, 4):
        g.block(3.44, j * 1.51, 0.095, 27.24, 0.058, 0.008, 106)

    def point(i, j):
        a = j * pi / 16
        t = max(0, 1 - i / 7)
        return (
            i * 1.29 - 6.89 * t * cos(a - pi / 2),
            4.21 * cos(a),
            0.126 + sin(a) * (5.49 - 3.46 * t),
        )

    for i in range(12):
        for j in range(16):
            a, b = point(i, j), point(i, j + 1)
            h, k = point(i + 1, j), point(i + 1, j + 1)
            if i == 0:
                g.face((a[0], a[1], 0.08), a, b, (b[0], b[1], 0.08), BLUE)
            g.face(a, h, k, b, BLUE)
            g.rail(a, b, 0.134 if i % 3 == 0 else 0.065, STEEL)
            if i == 0:
                g.rail(a, point(7, j), 0.062, DARK)
            if i == 7:
                g.rail(a, point(12, j), 0.076, DARK)
            if i == 11:
                g.rail(h, k, 0.23, ALLOY)
    for s in (-1, 1):
        g.block(7.76, s * 4.2, 0.096, 15.91, 0.31, 0.266, GREY)
        g.block(7.76, s * 4.36, 0.36, 15.92, 0.083, 0.077, LIGHT)
        for x in (2, 6, 10, 15.56):
            g.block(x, s * 3.68, 0.17, 0.12, 0.12, 2.52, ALLOY)
    for y in (-2.53, 0, 2.53):
        g.rail((6.4, y, 0.14), (11.37, y, 1.27), 0.191, STEEL)
    g.block(6.09, 0, 0.11, 0.193, 7.12, 2.38, GLASS)
    for i in range(4):
        for s in (-1, 1):
            g.block(7.06 + i * 1.25, s * 1.25, 0.125, 1.21, 2.11, 0.074, DARK)
    g.block(15.59, 0, 3.92, 0.52, 5.38, 0.72, 215)
    sign(g.child(15.88, 0, pi / 2), "UNDERGROUND", 4.09, 4.51, 0.37, 0.01)
    for x in (-39, 1, 19):
        lantern(f, x, 67)
        seat(f, x, 65.82)
        planting(f, x, 66.64, 0.058, 3.3, 0.66, rng)


def barclays(f, rng):
    # The west stair and the public route under the north end both cut into
    # the mapped footprint, so continue the curtain walls above the arcade.
    ring = [
        (-31.8, -29.5),
        (-12.4, -29.5),
        (-12.4, -27),
        (12.84, -27),
        (12.84, -29.5),
        (32.8, -29.5),
        (32.8, 28.78),
        (26.7, 28.78),
        (26.7, 31.18),
        (-26.6, 31.18),
        (-26.6, 28.78),
        (-31.8, 28.78),
        (-31.8, -19.93),
        (-20.28, -19.93),
        (-20.28, -25.38),
        (-31.8, -25.38),
    ]
    hall(f, ring, 9.37, 2, "1 CHURCHILL PLACE")
    plate = [
        (-34.89, -30.73),
        (-12.4, -30.73),
        (-12.4, -27.81),
        (12.84, -27.81),
        (12.84, -30.73),
        (34.72, -30.73),
        (34.72, 29.71),
        (32.44, 29.71),
        (32.44, 32.71),
        (28.77, 32.71),
        (28.77, 36.08),
        (11.42, 36.08),
        (11.42, 37.16),
        (-11.28, 37.16),
        (-11.28, 36.08),
        (-27.54, 36.08),
        (-27.54, 32.72),
        (-31.13, 32.72),
        (-31.13, 30.71),
        (-34.89, 30.71),
    ]
    prism(f, plate, 9.16, 9.37, GREY, GREY)
    prism(f, plate, 151.1, 151.36, GREY, GREY)
    for i, (g, w) in enumerate(edges(f, plate)):
        if i == 2:
            # HOK's five stacked six-storey atria interrupt the spandrels.
            wall(g, w, 9.37, 155.2, GLASS, 3.14, 0.174)
            for j in range(5):
                z = 9.37 + 28.13 * j
                course(g, 0, 0, z, w, 0.483, 0.88, STEEL)
                for k in range(1, 6):
                    panel(g, 0, -0.056, z + 4.688 * k, w, 0.113, STEEL)
                for s in (-1, 1):
                    course(g, 9.22 * s, 0, z + 1, 0.148, 0.39, 27.13, ALLOY)
                    panel(g, s * 7.11, -0.106, z + 1.16, 6.54, 0.161, 247)
            for j in range(7):
                course(g, 0, 0, 150.27 + j * 0.68, w, 0.274, 0.14, STEEL)
            continue
        if w < 5:
            wall(g, w, 9.37, 156, GLASS, 1.49, 0.223, DARK)
            continue
        wall(g, w, 9.37, 144.64, 10, 1.49, 0.247)
        # Pale fritted spandrels, fine stainless steel fins and a broad vent
        # zone above the taller trading floors.
        for j in range(29):
            z = 27.61 + j * 4.06
            panel(g, 0, -0.072, z, w, 1.46, STEEL)
            panel(g, 0, -0.088, z + 0.053, w, 0.221, DARK)
            course(g, 0, 0, z + 1.42, w, 0.169, 0.107, ALLOY)
        for j in range(4):
            course(g, 0, 0, 9.53 + 4.45 * j, w, 0.186, 1.62, GREY)
        for j in range(8):
            panel(g, 0, -0.215, 23.94 + j * 0.441, w, 0.157, DARK)
        wall(g, w, 144.64, 156, BLUE, 2.94, 0.349, ALLOY)
        for j in range(6):
            course(g, 0, 0, 145.01 + 1.197 * j, w, 0.41, 0.277, STEEL)
        g.block(0, 0, 155.83, w, 0.472, 0.17, ALLOY)
        if i in (5, 19, 12):
            h = g.child(0 if i == 12 else (-11 if i == 5 else 11), 0)
            h.block(0, -0.41, 149.9, 19.9, 0.244, 3.97, 240)
            sign(h, "BARCLAYS", 150.62, 17.56, 2.43, 0.578, NAVY)
    # Enclosed plant to the north and a planted roof with inset service aisles.
    f.block(0, 16, 151.36, 61.42, 16.1, 4.61, 86)
    f.block(0, 16, 155.97, 61.78, 16.52, 0.33, ALLOY)
    for j in range(-5, 6):
        f.block(j * 5.47, 16, 156.3, 5.05, 15.95, 0.16, 194)
        if j % 2 == 0:
            f.block(j * 5.47, 16, 156.46, 1.41, 14.41, 0.31, GLASS)
    for x in (-26, -21, -16, -11, -6, 0, 6, 11, 16, 21, 26):
        for y in (-18, -5):
            f.block(x, y, 151.36, 4.24, 9.5, 2.19, STEEL)
            roof_plant(f, x, y, 153.55)
    for j in range(6):
        f.block(0, -25.63, 151.36 + 0.599 * j, 57.6, 0.32, 0.146, ALLOY)
    for x in range(-28, 29, 7):
        f.block(x, -25.63, 151.35, 0.17, 0.361, 3.53, GREY)
    # The projecting glass vestibule is below the stack of atria.
    for s in (-1, 1):
        f.block(s * 9.7, -31.88, 0.07, 0.48, 9.77, 10.26, GLASS)
        for y in (-28.36, -31.84, -36.48):
            f.block(s * 9.74, y, 0.07, 0.65, 0.56, 10.39, STEEL)
        for x in (15.47, 24.91, 31.14):
            f.block(x * s, -30.18, 0.05, 0.71, 0.79, 9.16, STEEL)
        for x in (15.21, 24.85):
            f.block(x * s, 32.9, 0.05, 0.92, 0.89, 9.2, STEEL)
            planting(f, s * x, -33.92, 0.096, 6.3, 1.17, rng)
            seat(f, s * x, -34.86)
        g = f.child(6.12 * s, -36.53)
        wall(g, 7, 0.063, 10.13, BLUE, 1.35, 0.175)
    f.block(0, -31.85, 10.13, 20.76, 10.23, 0.44, STEEL)
    f.block(0, -36.91, 9.71, 20.62, 0.19, 0.416, DARK)
    for j in range(-5, 6):
        f.block(j * 1.72, -32.18, 10.57, 0.123, 10.08, 0.131, ALLOY)
        f.block(j * 1.72, -32.18, 10.076, 0.089, 8.96, 0.055, 247)
    for j in range(-4, 5):
        f.block(j * 1.72, -36.84, 9.57, 0.095, 0.073, 0.143, LIGHT)
    f.block(0, -33.94, 0.023, 68.11, 11.62, 0.073, 105)
    f.block(0, 33.69, 0.031, 71.7, 7.03, 0.066, 105)
    for y in (-25, -14, -3, 8, 19, 29):
        planting(f.child(40.12, y, pi / 2), 0, 0, 0.045, 3.6, 1.24, rng)
        if y in (-14, 8, 29):
            lantern(f, 41.39, y)
    kerb(f, (0.8, -45.13), (23.61, -45.1), 2.01, 1)
    signal(f, -26.95, -39.39, pi)
    quay(f.p(-37.8, 38.04)[:2], f.p(-13.72, 38.06)[:2])
    quay(f.p(-13.63, 40.31)[:2], f.p(14.22, 40.42)[:2])
    quay(f.p(14.14, 38.11)[:2], f.p(51.59, 37.32)[:2])


def churchill(f, rng):
    # The two long flanks turn into the ends via splayed, dark glass corners.
    hall(
        f,
        [
            (-19, -29.34),
            (18, -29.34),
            (20, -27),
            (20, 29.14),
            (-20.8, 29.14),
            (-20.8, -26.6),
        ],
        13.11,
        3,
        "25 CHURCHILL PLACE",
    )
    shape = [
        (-17.61, -33.02),
        (21.46, -33.02),
        (23.39, -30.51),
        (23.39, 29.63),
        (20.87, 32.18),
        (-19, 32.18),
        (-23.68, 28.04),
        (-23.68, -29.41),
    ]
    prism(f, shape, 12.88, 13.11, DARK, GREY)
    prism(f, shape, 109.06, 109.3, STEEL, GREY)
    for i, (g, w) in enumerate(edges(f, shape)):
        if i % 2:
            wall(g, w, 13.11, 109.08, GLASS, 1.51, 0.09, DARK)
            for j in range(22):
                panel(g, 0, -0.065, 13.11 + 4.38 * j, w, 0.243, GREY)
            panel(g, 0, 0, 109.08, w, 7.89, 86)
            continue
        end = i % 4 == 0
        wall(g, w, 13.11, 113.91, 11 if end else 10, 1.47, 0.15, DARK)
        for j in range(23):
            z = 13.11 + 4.38 * j
            course(g, 0, 0, z, w, 0.28 if end else 0.14, 0.48 if end else 0.23, ALLOY)
            panel(g, 0, -0.092, z + 0.5, w, 0.45, GREY)
        for side in (-1, 1):
            g.block(side * (w / 2 - 0.27), -0.091, 13.11, 0.54, 0.741, 105.15, 240)
        course(g, 0, 0, 13.11, w, 0.32, 1.82, 240)
        course(g, 0, 0, 113.84, w, 0.367, 4.16, 240 if end else ALLOY)
        if end:
            for j in range(-2, 3):
                g.block(j * 7.06, 1.11, 0.073, 0.83, 0.78, 12.91, STEEL)
                if i == 0:
                    g.block(j * 7.06, 0.46, 0.081, 0.122, 0.24, 12.97, DARK)
            if i == 0:
                for j in range(23):
                    g.block(0, 0.42, 0.74 + j * 0.503, w - 0.91, 0.41, 0.122, STEEL)
        else:
            for j in range(8):
                panel(g, 0, -0.391, 114.02 + j * 0.421, w - 0.9, 0.113, GREY)
    f.block(-5.44, -4.31, 109.3, 29.5, 44.07, 7.7, 86)
    f.block(-5.44, -4.31, 117, 29.81, 44.36, 0.351, ALLOY)
    for j in range(11):
        f.block(-5.44, -24.28 + 4 * j, 117.351, 29.16, 3.7, 0.11, GREY)
    for y in range(-23, 24, 8):
        roof_plant(f, 14.91, y, 109.3)
    for x in (-14, -6, 2, 10):
        planting(f, x, -34.28, 0.061, 4.44, 0.96, rng)
    for y in (-21, -9, 3, 15, 25):
        planting(f.child(25.9, y, pi / 2), 0, 0, 0.048, 6.16, 1.14, rng)
        seat(f, 27.2, y, pi / 2)
        lantern(f, 28.11, y - 4.23)
    f.block(27, 0, 0.022, 9.89, 62.71, 0.066, 105)
    f.block(0, -34.78, 0.024, 44.61, 6.41, 0.067, 105)
    kerb(f, (2.11, 35.76), (24.91, 35.53), 2.01, -1)


def rounded(ring, r):
    # Three short chords soften each of the six corners. The inset loggias
    # stay on the straight bays between tangencies.
    points = []
    for i, p in enumerate(ring):

        def towards(q, p=p):
            a = atan2(q[1] - p[1], q[0] - p[0])
            return p[0] + r * cos(a), p[1] + r * sin(a)

        a, b = towards(ring[i - 1]), towards(ring[(i + 1) % len(ring)])
        for t in (0, 1 / 3, 2 / 3, 1):
            points.append(
                tuple(
                    (1 - t) ** 2 * x + 2 * t * (1 - t) * y + t * t * z
                    for x, y, z in zip(a, p, b)
                )
            )
    return points


def residential(f, ring, lo, hi, n, upper):
    prism(f, ring, lo - 0.29, lo, DARK, GREY)
    prism(f, ring, hi - 0.26, hi, STEEL, GREY)
    for i, (g, w) in enumerate(edges(f, ring)):
        if w < 2:
            panel(g, 0, 0, lo, w, hi - lo, GLASS)
            for j in range(n):
                panel(g, 0, -0.025, lo + (hi - lo) * j / n, w, 0.134, DARK)
            continue
        count = round(w / 1.096)
        pitch = w / count
        axis = i // 4
        open_bay = upper and axis in (0, 1, 3, 4, 5)
        k = (count - 3) // 2 if axis not in (1, 3) else (3 if axis == 1 else count - 6)
        if open_bay:
            gap = pitch * 3
            x = (k + 1.5) * pitch - w / 2
            # Deep slots open to the weather, with distinct slabs and guards.
            panel(g, x, 1.32, lo, gap, hi - lo, ROOM)
            for side in (-1, 1):
                g.block(x + side * gap / 2, 0.65, lo, 0.124, 1.43, hi - lo, DARK)
            for j in range(n):
                z = lo + (hi - lo) * j / n
                g.block(x, 0.69, z, gap, 1.49, 0.197, GREY)
                panel(g, x, 0.043, z + 0.197, gap, 1.069, GLASS)
                g.block(x, 0.041, z + 1.266, gap, 0.11, 0.061, ALLOY)
                g.block(x, 0.032, z + 0.19, 0.061, 0.072, 1.081, STEEL)
            spans = [(-w / 2, x - gap / 2), (x + gap / 2, w / 2)]
        else:
            spans = [(-w / 2, w / 2)]
        for a, b in spans:
            panel(
                g,
                (a + b) / 2,
                0,
                lo,
                b - a,
                hi - lo,
                11 if axis in (1, 3, 5) else GLASS,
            )
            for j in range(n):
                z = lo + (hi - lo) * j / n
                panel(g, (a + b) / 2, -0.037, z, b - a, 0.299, DARK)
                panel(g, (a + b) / 2, -0.052, z + 0.296, b - a, 0.067, STEEL)
        for j in range(count + 1):
            if open_bay and k < j < k + 3:
                continue
            x = pitch * j - w / 2
            depth = 0.11 + 0.31 * (j / count if axis in (1, 4, 5) else 1 - j / count)
            course(g, x, 0, lo, 0.097, depth, hi - lo, STEEL)
            panel(g, x, -depth - 0.012, lo, 0.085, hi - lo, 240)
            if j % 4 == 2 and j < count and (not open_bay or j < k - 1 or j > k + 2):
                for t in range((j + axis) % 6, n, 6):
                    z = lo + (hi - lo) * t / n
                    course(g, x + 0.41, -0.01, z + 0.86, 0.636, 0.125, 1.43, 205)
                    g.rail(
                        (x + 0.103, -0.125, z + 0.85),
                        (x + 0.103, -0.314, z + 2.28),
                        0.055,
                        GREY,
                    )
        g.block(0, 0.079, hi - 0.19, w, 0.22, 0.24, ALLOY)


def coffee(g):
    """Interpret the 43 m² commercial unit with a counter in the open bay."""
    g.block(0, 1.94, 0.081, 6.8, 4.3, 0.089, 106)
    g.block(0, 3.85, 0.17, 6.69, 0.63, 3.35, WOOD)
    for i in range(4):
        g.block(0.55, 3.21, 0.77 + i * 0.506, 4.98, 0.68, 0.052, ALLOY)
        for k in range(13):
            x = -1.65 + k * 0.361
            g.block(
                x,
                3.18,
                0.831 + i * 0.506,
                0.246,
                0.245,
                0.325,
                (183, 184, 187, 192)[(k // 3 + i) % 4],
            )
    g.block(0.64, 1.19, 0.17, 4.17, 0.91, 0.92, WOOD)
    for j in range(42):
        g.block(-1.36 + 0.098 * j, 0.708, 0.21, 0.034, 0.041, 0.86, 118)
    g.block(0.64, 1.19, 1.09, 4.31, 1.02, 0.097, STONE)
    g.block(0.43, 1.31, 1.187, 1.17, 0.486, 0.43, STEEL)
    g.block(0.43, 1.03, 1.51, 1.19, 0.256, 0.084, DARK)
    for j in range(6):
        g.lathe(-1.16 + 0.134 * j, 0.98, [(1.19, 0.041), (1.35, 0.06)], WHITE, 7)
    for j in range(4):
        x = -0.72 + j * 0.92
        g.block(x, 1.18, 2.39, 0.028, 0.028, 1.44, DARK)
        g.lathe(x, 1.18, [(2.32, 0.231), (2.53, 0.081)], 118, 10)
        g.lathe(x, 1.18, [(2.274, 0.17), (2.33, 0.171)], 123, 9)
    for s in (-1, 1):
        g.block(s * 3.23, 0, 0.086, 0.192, 0.55, 3.78, ALLOY)
    for x in (-1.46, -1.32, 0.72, 2.88):
        g.block(x, -0.061, 0.153, 0.069, 0.093, 3.21, DARK)
    panel(g, -2.26, -0.03, 0.153, 1.37, 3.21, GLASS)
    g.block(-1.77, -0.142, 0.97, 0.044, 0.117, 0.98, ALLOY)
    g.block(0.81, 0, 0.128, 4.67, 0.19, 0.31, DARK)
    g.block(0, 0, 3.31, 6.39, 0.71, 0.565, 183)
    sign(g, "COFFEE", 3.429, 2.43, 0.321, 0.371)
    # Bistro chairs on the terrace. Keep a route to both doors.
    for j in range(2):
        h = g.child(-0.17 + j * 2.04, -1.36)
        h.lathe(
            0, 0, [(0.11, 0.289), (0.17, 0.283), (0.19, 0.049), (0.82, 0.04)], DARK, 9
        )
        h.lathe(0, 0, [(0.82, 0.39), (0.883, 0.388)], WOOD, 14)
        h.lathe(0.093, 0.12, [(0.884, 0.045), (1.017, 0.07)], WHITE, 8)
        for s in (-1, 1):
            chair = h.child(s * 0.653, 0, -s * pi / 2)
            for side in (-1, 1):
                chair.rail(
                    (side * 0.194, -0.204, 0.089),
                    (side * 0.176, 0.162, 0.604),
                    0.036,
                    STEEL,
                )
                chair.rail(
                    (side * 0.193, 0.212, 0.089),
                    (side * 0.158, -0.179, 0.531),
                    0.036,
                    DARK,
                )
                chair.rail(
                    (side * 0.176, 0.16, 0.51), (side * 0.18, 0.221, 0.89), 0.038, STEEL
                )
            for k in range(4):
                chair.block(0, -0.164 + k * 0.104, 0.528, 0.42, 0.084, 0.045, 183)
            for k in range(2):
                chair.block(0, 0.203, 0.718 + 0.091 * k, 0.431, 0.053, 0.075, 183)


def amory(f, rng):
    lower = rounded(
        [
            (-15.8, -10.19),
            (-2.88, -16.4),
            (20.57, -4.52),
            (20.57, 4.39),
            (-3.01, 15.16),
            (-15.81, 9.61),
        ],
        1.31,
    )
    upper = rounded(
        [
            (-15.9, -10.09),
            (-3.13, -16.18),
            (20.61, -4.69),
            (20.61, 4.46),
            (-3.78, 15.86),
            (-15.93, 9.69),
        ],
        1.32,
    )
    base = [
        (-14.67, -9.46),
        (-2.87, -15.32),
        (19.53, -3.99),
        (19.53, 3.79),
        (-3.22, 14.1),
        (-14.68, 8.89),
    ]
    # Open the street elevation for the commercial frontage and recess
    # the resident doors on Liberty Square, opposite the garden.
    prism(f, base, 3.76, 3.89, GREY, DARK)
    for i, (g, w) in enumerate(edges(f, base)):
        if i == 1:
            coffee(g.child(-2.55, 0))
            for a, b in ((-w / 2, -5.83), (0.74, w / 2)):
                wall(
                    g.child((a + b) / 2, 0), b - a, 0.055, 3.89, GLASS, 1.36, 0.16, DARK
                )
        else:
            wall(g, w, 0.055, 3.89, 20 if i == 2 else GLASS, 1.39, 0.15, DARK)
            course(g, 0, 0, 0.108, w, 0.19, 0.24, GREY)
        if i == 2:
            g.lathe(0, -0.171, [(0.117, 1.341), (3.304, 1.341)], GLASS, 17)
            for j in range(-3, 4):
                a = j * 0.38
                g.block(
                    1.34 * sin(a),
                    -0.17 - 1.34 * cos(a),
                    0.112,
                    0.062,
                    0.093,
                    3.201,
                    ALLOY,
                    a,
                )
            g.lathe(0, -0.171, [(3.31, 1.386), (3.51, 1.39)], STEEL, 16)
            g.block(0, -0.97, 3.52, 6.84, 2.28, 0.39, DARK)
            sign(g, "AMORY TOWER", 3.593, 3.89, 0.23, 2.132)
            for s in (-1, 1):
                planting(g, 2.73 * s, -1, 0.088, 1.64, 0.96, rng)
        if i == 5:
            for x in (-4.46, 5.31):
                course(g, x, 0, 0.142, 2.24, 0.212, 2.92, STEEL)
                panel(g, x, -0.239, 0.149, 1.95, 2.76, DARK)
                panel(g, x, -0.265, 1.37, 1.81, 0.097, ALLOY)
        if i == 3:
            course(g, -1, 0, 0.114, 5.87, 0.21, 3.31, 86)
            sign(g.child(-1, 0), "CAR LIFT", 3.13, 1.11, 0.131, 0.236)
        wall(g, w, 3.89, 7.81, 11, 1.17, 0.39, ALLOY)
        course(g, 0, 0, 3.89, w, 0.401, 0.17, DARK)
    residential(f, lower, 7.81, 53.66, 14, False)
    # A recessed amenity floor and balustrade form the break in the fins.
    for g, w in edges(f, [(0.819 * x, 0.809 * y) for x, y in base]):
        wall(g, w, 53.66, 57.87, 20, 1.56, 0.124)
        course(g, 0, 0, 57.32, w, 0.337, 0.39, DARK)
        planting(g, 0, -1.03, 53.66, w * 0.57, 0.95, rng)
    for g, w in edges(f, lower):
        panel(g, 0, 0, 53.66, w, 1.118, GLASS)
        g.block(0, 0, 54.78, w, 0.09, 0.075, STEEL)
    residential(f, upper, 57.9, 170.26, 35, True)
    # Recessed penthouse and open eastern deck over the glass tip.
    roof = rounded(
        [
            (-13.53, -9.86),
            (-3.4, -14.5),
            (13.39, -6.37),
            (13.39, 6.28),
            (-3.76, 14.1),
            (-13.6, 8.81),
        ],
        1.18,
    )
    for g, w in edges(f, roof):
        wall(g, w, 170.26, 176.57, GLASS, 1.19, 0.265, ALLOY)
        panel(g, 0, -0.121, 173.27, w, 0.24, DARK)
    for g, w in edges(f, upper):
        g.block(0, 0.079, 170.264, w, 0.173, 1.32, GLASS)
        g.block(0, 0.079, 171.585, w, 0.2, 0.092, ALLOY)
    prism(f, roof, 176.51, 176.82, STEEL, GREY)
    f.block(0, 0.12, 176.82, 15.4, 9.81, 3.41, 86)
    f.block(0, 0.12, 180.23, 15.68, 10.06, 0.157, ALLOY)
    for x in (-5, 0, 5):
        roof_plant(f, x, 0.12, 180.387)
    for y in (-3.17, 2.79):
        planting(f, 16.62, y, 170.26, 4.71, 0.94, rng)
    for s in (-1, 1):
        f.lathe(s * 7, -4, [(180.38, 0.071), (181.94, 0.059)], GREY, 7)
        f.lathe(s * 7, -4, [(181.94, 0.14), (182.21, 0.132)], 246, 8)


# The terrace and play garden in the two ground-level photo sets use
# ornamental grasses, lavender-coloured spikes and drooping coneflowers.
LEAF, CREAM, MULCH, EVERGREEN, SEDGE = 42, 45, 47, 48, 49
# The park shader reserves these seeds for the two flower pigments.
VIOLET, PINK = 56567, 56568
OAK, BARK = 17, 145


def coneflower(f, radius, pink):
    """A convex seed head above a ring of folded, pendant petals."""
    centre = f.p(0, 0, radius * 0.51)
    rim = []
    for j in range(10):
        a = tau * j / 10
        rim.append(f.p(radius * 0.38 * cos(a), radius * 0.38 * sin(a), 0))
        g = f.child(0, 0, a, key=PINK if pink else f.key)
        reach = radius * (1 + 0.083 * sin(a * 3.1))
        tip = -radius * (0.51 + 0.193 * cos(a * 2.4))
        for side in (-1, 1):
            w = side * radius
            g.face(
                (radius * 0.23, 0, 0.004),
                (radius * 0.41, w * 0.19, -0.002),
                (reach * 0.91, w * 0.128, tip),
                (reach, 0, tip + 0.004),
                46 if pink else CREAM,
            )
    for j in range(len(rim)):
        tri(centre, rim[j - 1], rim[j], MULCH, f.key)


def bloom(f, rng, spike):
    """Lean a spray outwards and attach the blossom at the tip of each stem."""
    for j in range(3 if spike else 2):
        g = f.child(0, 0, j * 2.4)
        h, r = rng.uniform(0.46, 0.77), rng.uniform(0.062, 0.19)
        g.face((0, -0.006, 0.14), (0, 0.006, 0.14), (r, 0.003, h), (r, -0.003, h), LEAF)
        g.face(
            (-0.005, 0, 0.14),
            (0.005, 0, 0.14),
            (r + 0.003, 0, h),
            (r - 0.003, 0, h),
            LEAF,
        )
        for s in (-1, 1):
            t = 0.43 + 0.089 * s
            node = g.child(r * t, 0, s * 1.15, 0.14 + t * (h - 0.14))
            node.face(
                (0, 0, 0),
                (0.046, 0.023, 0.037),
                (0.108, 0.01, 0.063),
                (0.053, -0.021, 0.025),
                EVERGREEN if s < 0 else LEAF,
            )
        if not spike:
            coneflower(
                g.child(r, 0, z=h), rng.uniform(0.046, 0.067), rng.random() < 0.22
            )
            continue
        # Offset four narrowing whorls along each stalk.
        for k in range(4):
            z = h - k * 0.035
            bud = g.child(r * (z - 0.14) / (h - 0.14), 0, k * 2.4, z, key=VIOLET)
            base = bud.p(0, 0, -0.023)
            width = 0.018 + k * 0.004
            lip = [
                bud.p(width * cos(a), width * sin(a), 0.019 + 0.009 * sin(a * 2.6))
                for a in (0, pi / 2, pi, 1.5 * pi)
            ]
            for i in range(4):
                tri(base, lip[i - 1], lip[i], 46, bud.key)


def tussock(f, r, h, rng, close):
    """Shade the heart of a clump and bend tapering grass blades over its edge."""
    shoulder = []
    for i in range(7):
        a = i * tau / 7
        shoulder.append(
            f.p(0.69 * r * cos(a), 0.69 * r * sin(a), h * rng.uniform(0.32, 0.6))
        )
    base, top = f.p(0, 0, 0), f.p(0.09 * r, 0, 0.73 * h)
    for i in range(7):
        tri(base, shoulder[i], shoulder[i - 1], EVERGREEN, f.key)
        tri(top, shoulder[i - 1], shoulder[i], LEAF, f.key)
    for i in range(16 if close else 7):
        blade = f.child(0, 0, i * 2.4)
        w = rng.uniform(0.009, 0.023) if close else 0.041
        reach = r * rng.uniform(0.42, 1.21)
        high = h * rng.uniform(0.78, 1.23)
        mat = rng.choice((LEAF, LEAF, EVERGREEN, SEDGE))
        foot = (reach * 0.15, -w, h * 0.13), (reach * 0.15, w, h * 0.13)
        knee = (reach * 0.36, -w, high * 0.72), (reach * 0.36, w, high * 0.72)
        blade.face(*foot, knee[1], knee[0], mat)
        tip = blade.p(reach, 0.034 * sin(i), high * (1.32 - 0.55 * reach / r))
        if close:
            crest = (
                (reach * 0.65, -w * 0.57, high * 0.929),
                (reach * 0.65, w * 0.57, high * 0.917),
            )
            blade.face(*knee, crest[1], crest[0], mat)
            knee = crest
        tri(blade.p(*knee[0]), blade.p(*knee[1]), tip, mat, blade.key)


def terrace_border(f, rng):
    # Low, jointed stone edge on the Marsh Wall side, set within the
    # original 13.06 x 3.52 m bed. The dark rebate sits below the coping.
    def point(a, inset, z):
        return ((6.53 - inset) * cos(a), (1.76 - inset) * sin(a), z)

    profile = [
        (0.02, 0.333),
        (0, 0.341),
        (0, 0.397),
        (0.012, 0.409),
        (0.175, 0.409),
        (0.187, 0.397),
        (0.187, 0.308),
    ]
    for j in range(48):
        a, b = tau * j / 48, tau * (j + 1) / 48
        tri(
            f.p(0, 0, 0.31),
            f.p(*point(a, 0.17, 0.31)),
            f.p(*point(b, 0.17, 0.31)),
            MULCH,
            f.key,
        )
        f.face(
            point(a, 0.02, 0.085),
            point(b, 0.02, 0.085),
            point(b, 0.02, 0.312),
            point(a, 0.02, 0.312),
            106,
        )
        f.face(
            point(a, 0.02, 0.312),
            point(b, 0.02, 0.312),
            point(b, 0.02, 0.343),
            point(a, 0.02, 0.343),
            113,
        )
        f.face(
            point(a, -0.1, 0.101),
            point(b, -0.1, 0.101),
            point(b, 0.02, 0.101),
            point(a, 0.02, 0.101),
            111,
        )
        for (u, z), (v, h) in zip(profile, profile[1:]):
            f.face(
                point(a + 0.001, u, z),
                point(b - 0.001, u, z),
                point(b - 0.001, v, h),
                point(a + 0.001, v, h),
                106,
            )

    # Offset the rows and vary the plant heights in drifts across the bed.
    for i in range(-12, 13):
        for j in range(-3, 4):
            x = (i + 0.46 * (j % 2)) * 0.492 + rng.uniform(-0.099, 0.099)
            y = j * 0.409 + rng.uniform(-0.083, 0.083)
            if (x / 6.04) ** 2 + (y / 1.352) ** 2 > 1:
                continue
            g = f.child(x, y, rng.uniform(0, tau), 0.303)
            drift = sin(1.64 * x + 1.3 * y) + 0.44 * cos(3.1 * y - x)
            tussock(
                g,
                rng.uniform(0.266, 0.35),
                rng.uniform(0.289, 0.467) + 0.06 * drift,
                rng,
                True,
            )
            if rng.random() < 0.41:
                bloom(g, rng, drift > -0.12)
            elif drift < -0.24:
                # Pale seed heads rise from the dry patches between the flowers.
                for j in range(3):
                    stalk = g.child(0, 0, j * 2.4)
                    z = 0.57 + 0.13 * cos(j + x + y)
                    stalk.face(
                        (0, -0.004, 0.09),
                        (0, 0.004, 0.09),
                        (0.154, 0.003, z),
                        (0.154, -0.003, z),
                        SEDGE,
                    )
                    for side in (-1, 1):
                        stalk.face(
                            (0.154, 0, z),
                            (0.163, side * 0.014, z + 0.036),
                            (0.186, 0, z + 0.114),
                            (0.188, -side * 0.006, z + 0.051),
                            40,
                        )


def terrace_pine(f, height, rng):
    """Paving collar, dark mulched tree pit and open tiers of evergreen shoots."""
    f.lathe(0, 0, [(0.091, 0.429), (0.112, 0.429)], 113, 24)
    f.lathe(0, 0, [(0.111, 0.393), (0.118, 0.393)], MULCH, 24)
    f.lathe(
        0, 0, [(0.116, 0.182), (0.34, 0.137), (2.31, 0.109), (height, 0.029)], 69, 9
    )
    for i in range(25):
        t = i / 25
        g = f.child(0, 0, i * 2.4 + rng.uniform(-0.23, 0.23))
        z = 2.27 + t * (height - 2.82)
        r = (1.0 - 0.79 * t * t) * rng.uniform(0.91, 1.34)
        g.limb((0, 0, z), (r, 0, z + 0.36), 0.046, 0.013, 69, 4)
        for j in (-1, 0, 1):
            spray = g.child(r * 0.69, 0, j * 1.094, z + 0.237)
            spray.limb((0, 0, 0), (r * 0.38, 0, 0.302), 0.025, 0.01, 69, 3)
            spray.face(
                (0, 0, 0),
                (r * 0.36, 0.138, 0.19),
                (r * 0.57, 0, 0.427),
                (r * 0.42, -0.14, 0.14),
                5,
            )
            for k in range(5):
                shoot = spray.child(0.13 * r, 0, (k - 2) * 0.74, 0.049)
                rise = rng.uniform(0.205, 0.586)
                tri(
                    shoot.p(0, 0, 0),
                    shoot.p(r * 0.424, 0.223, rise + 0.11),
                    shoot.p(r * 0.493, -0.213, rise - 0.084),
                    41,
                    rng.randrange(58475, 58480),
                )


def terrace_seat(g):
    """Backless timber modules with recessed legs, slat gaps and steel straps."""
    for s in (-1, 1):
        x = 0.934 * s
        g.block(x, 0, 0.085, 0.223, 0.398, 0.326, 144)
        g.block(x, 0, 0.411, 0.14, 0.508, 0.047, DARK)
        g.block(x, 0, 0.53, 0.03, 0.559, 0.018, STEEL)
    for j in range(6):
        y = (j - 2.5) * 0.094
        g.block(0, y, 0.458, 2.56, 0.085, 0.078, OAK)
        for s in (-1, 1):
            g.block(1.187 * s, y, 0.536, 0.013, 0.013, 0.003, GREY)


def meadow(g, rx, ry, rng, flowers=True):
    def p(t, k, z):
        return rx * cos(t) * k, ry * sin(t) * k, z

    for j in range(24):
        a, b = tau * j / 24, tau * (j + 1) / 24

        g.face(
            p(a, 1, 0.086), p(b, 1, 0.086), p(b, 0.96, 0.241), p(a, 0.96, 0.241), 194
        )
        g.face(
            p(a, 0.96, 0.241), p(b, 0.96, 0.241), p(b, 0.46, 0.31), p(a, 0.46, 0.31), 2
        )
        tri(g.p(*p(a, 0.46, 0.31)), g.p(*p(b, 0.46, 0.31)), g.p(0, 0, 0.33), 2, g.key)
    if not flowers:
        return
    for _ in range(round(rx * ry * 1.95)):
        a = rng.uniform(0, tau)
        k = rng.uniform(0.56, 0.83)
        clump = g.child(rx * k * cos(a), ry * k * sin(a), a, 0.23)
        tussock(clump, rng.uniform(0.32, 0.45), rng.uniform(0.42, 0.76), rng, False)
        if rng.random() < 0.26:
            bloom(clump, rng, sin(a * 4) > -0.27)


def liberty(f, rng):
    # The two paved axes meet at the residential entrance. The garden path
    # sweeps down to the playground between two planted areas.
    f.block(9, -2.31, 0.036, 49, 34.13, 0.057, 105)
    f.block(52.22, 0.19, 0.04, 41.26, 29.39, 0.049, 2)
    # Start on the outer joint of the paved forecourt. Continuing under
    # the revolving door would cut through the wall and the door planter.
    f.block(47.4475, 0.56, 0.089, 49.375, 2.65, 0.027, 105)
    for a, b in [
        ((22.76, -5.67 + 5.76 * 6.22 / 14.46), (31.46, 0.55)),
        ((33.7, -0.1), (66, -19.1)),
        ((24.41, 0.27), (37.2, 14.97)),
        ((57.5, 0.62), (66.5, -7.5)),
        ((66.5, -7.5), (61.29, -15.77)),
    ]:
        g, w = front(f, a, b)
        g.block(w / 2, 0, 0.086, w, 2.28, 0.026, 105)
        g.block(w / 2, 1.123, 0.112, w, 0.094, 0.009, 106)
    for x in (22.76, 24.81, 26.86):
        f.block(x, 0, 0.093, 0.104, 10.41, 0.008, 106)
    meadow(f.child(45.8, 6.66), 13.32, 3.52, rng, False)
    # Leave the north-west fork and both climbing frames outside the beds.
    meadow(f.child(52.32, 12.62), 14.61, 1.71, rng)
    meadow(f.child(30.04, -6.17, -0.08), 4.79, 1.75, rng)
    meadow(f.child(53.24, -4.76), 4.76, 2.49, rng)
    terrace_border(f.child(11.07, -15.42), Random(f.key))
    for x in [31.65] + [39.1 + 3.69 * i for i in range(8)]:
        tree(
            f,
            x,
            12.52 + rng.uniform(-0.41, 0.54),
            0.085 if x < 37 else 0.23,
            rng.uniform(4.23, 6.51),
            rng,
        )
    for x, y in (
        (26.31, 6.79),
        (32.76, 5.39),
        (57.03, -4.21),
        (30.91, -6.37),
        (51.14, -4.96),
    ):
        tree(f, x, y, 0.085, rng.uniform(4.06, 5.96), rng)
    for x, y, h in ((3.32, -14.22, 5.34), (16.67, -9.94, 5.72), (21.84, -7.5, 5.19)):
        terrace_pine(f.child(x, y), h, rng)
    for x in (11.1, 13.7, 16.3):
        terrace_seat(f.child(x, -12.36))
    for x, y in ((31.2, 2.38), (39.76, 2.35), (47.73, 2.36), (55.69, 2.31)):
        lantern(f, x - 1.97, y)
        terrace_seat(f.child(x, y))
    # Low timber climbing frame and rope net over a soft play surface.
    for x, y, r, z in [
        (35, -12, 4.26, 0.113),
        (42, -13.46, 3.47, 0.121),
        (48, -13.76, 3.19, 0.115),
        (61, -7.9, 3.37, 0.113),
    ]:
        f.lathe(x, y, [(0.076, r), (z, r - 0.112)], 40, 20)
    for x, y in ((34.6, -12), (61, -7.9)):
        g = f.child(x, y)
        for j in range(6):
            a = tau * j / 6

            def vertex(t, h):
                # Attach every rope directly to the tilted timber posts.
                top = h / 2.93
                return (
                    2.3 * (1 - top) * cos(t) + 0.63 * top * cos(t + 1.1),
                    2.3 * (1 - top) * sin(t) + 0.63 * top * sin(t + 1.1),
                    0.113 + h,
                )

            g.limb(vertex(a, 0), vertex(a, 2.93), 0.089, 0.062, OAK, 7)
            g.rail(vertex(a, 2.87), vertex(a + tau / 6, 2.87), 0.074, BARK)
            for i in range(6):
                z = 0.36 + i * 0.37
                g.rail(vertex(a, z), vertex(a + tau / 6, z), 0.036, DARK)
                g.rail(vertex(a, z), vertex(a + tau / 6, z + 0.37), 0.029, STEEL)
    for j in range(11):
        x = 39.64 + j * 0.821
        y = -13.31 + 0.39 * sin(j * 1.83)
        f.lathe(x, y, [(0.109, 0.214), (0.46 + 0.11 * sin(j * 0.87), 0.21)], BARK, 8)
    # The mapped east stair pavilion replaces the plain gabled extrusion.
    h = f.child(67.03, 5.47)
    h.block(0, 0, 0.086, 6.47, 5.94, 4.36, GREY)
    h.block(0, 0, 4.446, 6.89, 6.34, 0.28, ALLOY)
    for g, w in faces(h, 6.49, 5.96):
        wall(g, w, 0.16, 4.43, GLASS, 1.01, 0.243)
    for x in range(-3, 4):
        h.block(x * 0.826, 0, 4.726, 0.732, 4.89, 0.158, BLUE)
    for x in (22.1, 23.52, 24.94):
        f.block(x, 4.39, 0.11, 0.082, 0.082, 0.89, DARK)
        f.block(x, 4.99, 0.11, 0.082, 0.082, 0.89, DARK)
        f.block(x, 4.69, 0.999, 0.084, 0.68, 0.076, STEEL)
    # Marsh Wall at the junction with Limeharbour. Keep the shelter inside
    # the mapped pavement, set back from the bus stop point in the road.
    kerb(f, (-47, -23.75), (-19.62, -23.73), 3.33, 1)
    kerb(f, (-16.4, -23.73), (14.5, -23.71), 3.33, 1)
    kerb(f, (27.1, -23.73), (66.91, -23.93), 3.33, 1)
    h = f.child(-30.31, -17.48)
    h.block(0, 0, 0.031, 11.94, 4.5, 0.07, 105)
    h.block(0, 0, 2.64, 4.73, 1.93, 0.19, DARK)
    h.block(0, -0.97, 2.693, 4.76, 0.071, 0.127, 219)
    for x in (-2.16, 0, 2.16):
        h.block(x, 0.74, 0.079, 0.102, 0.116, 2.59, STEEL)
    for s in (-1, 1):
        panel(h, 1.08 * s, 0.72, 0.37, 2.06, 2.27, GLASS)
        h.block(s * 1.08, 0.694, 1.44, 2.1, 0.06, 0.083, WHITE)
    h.block(0, 0.25, 0.53, 3.86, 0.337, 0.104, 129)
    for s in (-1, 1):
        h.block(s * 1.63, 0.25, 0.098, 0.11, 0.21, 0.436, STEEL)
    h.lathe(-3.41, -1.25, [(0.06, 0.071), (3.49, 0.053)], STEEL, 8)
    h.block(-3.41, -1.32, 2.63, 0.72, 0.122, 0.83, 240)
    sign(h.child(-3.41, 0), "BUS", 2.936, 0.54, 0.18, 1.409, 129)


def passage(f, north):
    # The old mapped enclosures ran all the way to the ground. Lift the
    # glazed spans above the flat walking layer and leave both landings open.
    left, right, y, depth = (
        (-61.43, -35.1, -3.64, 4.94) if north else (-64.4, -23.9, -9.37, 5.18)
    )
    w = right - left
    g = f.child((left + right) / 2, y)
    g.block(0, 0, 5.34, w, depth, 0.58, GREY)
    g.block(0, 0, 5.92, w + 0.17, depth + 0.113, 0.17, ALLOY)
    g.block(0, 0, 10.17, w + 0.33, depth + 0.43, 0.241, STEEL)
    for i in range(round(w / 2.08)):
        x = left + 1.04 + i * 2.08
        f.block(x, y, 5.13, 0.19, depth, 0.213, DARK)
        f.block(x, y, 10.411, 1.92, depth - 0.157, 0.103, BLUE)
    for side in (-1, 1):
        h = g.child(0, side * depth / 2, pi if side > 0 else 0)
        wall(h, w, 6.09, 10.171, BLUE, 1.49, 0.156, DARK)
        course(h, 0, 0, 6.11, w, 0.179, 0.61, GREY)
        course(h, 0, 0, 7.21, w, 0.193, 0.101, ALLOY)
        course(h, 0, 0, 9.81, w, 0.139, 0.164, STEEL)
        for x in (-55.28, -40.84) if north else (-55.09, -34.71):
            # Splayed supports at each end of the water crossing.
            t = f.child(x, y + side * 1.91)
            t.block(0, 0, -1.6, 0.84, 0.54, 4.09, GREY)
            for s in (-1, 1):

                def edge(j, d, s=s):
                    a = pi * j / 18
                    return (s * (3.33 - 3.23 * cos(a) + d), 0, 2.43 + 2.94 * sin(a))

                for j in range(9):
                    t.face(
                        edge(j, -0.12),
                        edge(j, 0.34),
                        edge(j + 1, 0.34),
                        edge(j + 1, -0.12),
                        GREY,
                    )
                    t.rail(edge(j, 0.32), edge(j + 1, 0.32), 0.124, STEEL)
    # Canopies over each stair flight. They follow the opposite turns at
    # the two ends of the southern footbridge.
    for x, b, span in (
        [(-59.16, -27.94, 5.37), (-37.4, -25.68, 4.33)]
        if north
        else [(-61.55, -31.49, 5.73), (-25.49, 19.21, 4.27)]
    ):
        a = y + (depth / 2 if b > y else -depth / 2)
        start, end = (10.33, 4.45)
        for j in range(12):

            def station(r, t, x=x, b=b, a=a, start=start, end=end):
                return x + r, a + t * (b - a), start + t * (end - start)

            k, u = j / 12, (j + 1) / 12
            r = span / 2
            f.face(station(-r, k), station(-r, u), station(r, u), station(r, k), GLASS)
            f.rail(station(-r, u), station(r, u), 0.122, STEEL)
            for s in (-1, 1):
                if j == 0:
                    f.rail(station(r * s, 0), station(r * s, 1), 0.193, STEEL)
                if j in (3, 7, 11):
                    v = station(r * s, u)
                    f.block(v[0], v[1], 0.069, 0.139, 0.14, v[2] - 0.063, DARK)
    if not north:
        for x in (-31, -29):
            f.block(x, 0, 0.05, 0.381, 39.9, 0.039, 106)
        for y in (-27, -18, 3, 11, 20):
            seat(f, -32.4, y, -pi / 2)
            planting(
                f.child(-31.5, y, pi / 2), 0, 0, 0.064, 3.42, 0.83, Random(58496 + y)
            )
            lantern(f, -32, y + 2.53)
        quay(f.p(-36.25, -31.6)[:2], f.p(-36.22, -12.65)[:2])
        quay(f.p(-36.16, -6.11)[:2], f.p(-36, 23.6)[:2])


def run():
    rng = Random(TEN.key)
    upper_bank(TEN, rng)
    square(TEN.child(0, 0, key=58415), rng)
    barclays(ONE, rng)
    churchill(SOUTH, rng)
    passage(ONE.child(0, 0, key=58480), True)
    passage(SOUTH.child(0, 0, key=58490), False)
    amory(AMORY, rng)
    liberty(AMORY.child(0, 0, key=58470), rng)
    from riverlight import wharf_detail
    wharf_detail()
    import northquay
    northquay.draw()
