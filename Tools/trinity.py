"""Borough to Trinity Village and Tabard Gardens. Sources and assumptions in Tests/Trinity.md."""

import json
from math import atan2, cos, sin, pi
import shapely as sh
import mesh
from mesh import prism, tri, shaft, poly
from fulham import Frame
from elephant import edges, bays, cap, upright
from merchants import arch, light, lettering
from borough_depth import tiles, rect, deck

STOCK, BROWN, RED, BUFF = 167, 168, 169, 170
BATH, TRIM, DUST, CLAY, LEAD = 171, 172, 173, 174, 175
IRON, ALLOY, GLASS, OAK = 204, 206, 207, 208
GOLD, WHITE, WINE, GREEN = 217, 222, 223, 224
BLACK, SLATE, STEEL, SHOP, LAMP, SASH = 205, 228, 229, 231, 233, 235
WOOD, GEORGE, BUCK = 30656594, 73703733, 100275592
SHERE, SELBOURNE, BECKET, LONGSTONE = 66065772, 76911172, 76911174, 100275632
EMPIRE = (71246810, 71246811, 71246815, 71246816)
ESTATE = {
    26248678,
    26248998,
    26249000,
    26249001,
    26249003,
    70068729,
    70068730,
    70068731,
    100614986,
    100614900,
    100614998,
    100057771,
    45494160,
    SHERE,
    SELBOURNE,
    BECKET,
    *range(26249217, 26249222),
    26249223,
}
HIGH_STREET = {
    100275561,
    100275602,
    100275543,
    100275530,
    100614913,
    100614927,
    100615001,
    100275546,
    100275653,
    LONGSTONE,
}
SQUARE = {
    *range(1537887143, 1537887166),
    *range(1537887167, 1537887203),
    45494171,
    45494175,
    100275554,
    100275562,
    100275577,
    1203887842,
    762556689,
}
PLOTS = ESTATE | HIGH_STREET | SQUARE | {WOOD, GEORGE, BUCK, *EMPIRE}


def disc(f, x, y, z, r, m, n=24):
    for j in range(n):
        a, b = 2 * pi * j / n, 2 * pi * (j + 1) / n
        tri(
            f.p(x, y, z),
            f.p(x + cos(a) * r, y, z + sin(a) * r),
            f.p(x + cos(b) * r, y, z + sin(b) * r),
            m,
            f.k,
        )


def window(f, x, z, w, h, trim=WHITE, detail=True, y=-0.092, glass=SASH):
    # The jambs, sill and lintel stand proud of the recessed glass plane.
    f.wall(x, y + 0.026, z - 0.064, w + 0.127, h + 0.134, trim)
    pane = f
    if glass == SASH:
        # Stable per-window occupancy, matching the Borough illumination range.
        code = round((f.x + x * f.c) * 7) + round((f.y + x * f.s) * 11) + round(z * 31)
        pane = f.at(0, 0, index=62700 + code % 257 - f.k)
    pane.wall(x, y, z, w, h, glass)
    f.wall(x, y - 0.026, z + 0.52 * h, w, 0.057, trim)
    if w > 1.028:
        f.wall(x, y - 0.014, z, 0.046, h, trim)
    if detail:
        f.flat(x, y - 0.041, z - 0.034, w + 0.239, 0.282, BATH)
        f.wall(x, y - 0.182, z - 0.123, w + 0.239, 0.091, BATH)
        for s in [-1, 1]:
            a = x + s * (w * 0.5 + 0.051)
            f.plate(
                (a, y + 0.026, z),
                (a, y - 0.091, z),
                (a, y - 0.091, z + h),
                (a, y + 0.026, z + h),
                DUST,
            )


def railing(f, w, z, dy, num):
    for a in (0.23, 0.916):
        f.b(0, dy, z + a, w, 0.042, 0.052, IRON)
    for x in bays(w, num):
        f.wall(x, dy - 0.009, z, 0.037, 1.036, BLACK)


def clock(f, z, r):
    for j, m in enumerate([TRIM, GOLD, BLACK]):
        disc(f, 0, -0.135 - 0.02 * j, z, r * (1.0 - 0.12 * j), m)
    for j in range(12):
        a = j * pi / 6
        f.bar(
            (0.59 * r * sin(a), -0.211, z + 0.59 * r * cos(a)),
            (0.714 * r * sin(a), -0.211, z + 0.714 * r * cos(a)),
            0.044,
            WHITE,
        )
    for a, l in [(-1.15, 0.483), (1.038, 0.642)]:
        f.bar((0, -0.24, z), (r * l * sin(a), -0.24, z + r * l * cos(a)), 0.067, GOLD)
    disc(f, 0, -0.29, z, 0.083, GOLD, 10)


def pediment(f, z, w, h, mat):
    tri(f.p(-w / 2, -0.275, z), f.p(w / 2, -0.275, z), f.p(0, -0.275, z + h), mat, f.k)
    f.b(0, -0.133, z - 0.241, w + 0.42, 0.8, 0.293, TRIM)
    for s in [-1, 1]:
        f.bar((s * (w / 2 + 0.14), -0.347, z), (0, -0.347, z + h), 0.326, BATH)
        f.bar(
            (s * (w / 2 + 0.14), -0.38, z - 0.223), (0, -0.38, z + h - 0.224), 0.1, TRIM
        )


def lantern(frame, george):
    z = 16.08 if george else 16.29
    width = 7.55 if george else 5.72
    top = z + (7.94 if george else 8.6)
    frame.b(0, 0, z - 0.5, width, width, top - z + 0.5, BATH)
    for h, d, t in [
        (z, 0.45, 0.45),
        (z + 1, 0.12, 0.18),
        (top - 0.56, 0.26, 0.2),
        (top, 0.62, 0.38),
    ]:
        frame.b(0, 0, h, width + d, width + d, t, TRIM)
    for i in range(4):
        f = frame.at(0, 0, i * pi / 2).at(0, -width / 2)
        if not george:
            clock(f, z + 2.24, 1.19)
        h = 4.1 if george else 2.22
        base = top - 1.86 - h
        f.wall(0, -0.062, base, 2.31, h, BLACK)
        arch(f, 0, top - 1.86, 1.155, 0.16, -0.214, TRIM, BLACK, segments=12)
        for k in range(int(h / 0.19)):
            f.wall(0, -0.098, base + k * 0.19, 2.19, 0.052, STEEL)
        for s in (-1, 1):
            f.b(s * 1.23, -0.106, base, 0.173, 0.234, h, TRIM)
            if not george:
                shaft(*f.p(s * 1.779, -0.173, base - 0.264), 3.61, 0.231, BATH, f.k, 10)
    if george:
        frame.b(0, 0, top + 0.25, 5.75, 5.75, 3.84, BATH)
        for i in range(4):
            clock(frame.at(0, 0, i * pi / 2).at(0, -2.93), top + 2.06, 1.963)
        top += 4.13
    else:
        top += 0.37
    radius = 2.95 if george else 2.136
    length = 6.45 if george else 4.69

    def ring(r, h):
        return [
            frame.p(r * cos((i + 0.5) * pi / 4), r * sin((i + 0.5) * pi / 4), h)
            for i in range(8)
        ]

    for z0, h, r in [
        (top, 0.42, radius + 0.32),
        (top + 0.42, length, radius),
        (top + length + 0.3, 0.41, radius + 0.26),
    ]:
        mesh.loft([ring(r, z0), ring(r, z0 + h)], BATH, frame.k)
    for i in range(8):
        f = frame.at(0, 0, i * pi / 4).at(0, -radius * cos(pi / 8))
        f.wall(0, -0.067, top + 1.11, radius * 0.46, length - 1.89, SLATE)
        arch(
            f,
            0,
            top + length - 0.78,
            radius * 0.23,
            0.079,
            -0.138,
            TRIM,
            SLATE,
            segments=9,
        )
        for s in [-1, 1]:
            shaft(
                *f.p(s * radius * 0.302, -0.042, top + 0.58),
                length - 0.43,
                0.129,
                TRIM,
                f.k,
                8
            )
    z = top + length + 0.71
    h = 10.57 if george else 1.89
    mesh.loft([ring(radius, z), ring(0.28, z + h)], TRIM if george else LEAD, frame.k)
    for a in range(8):
        frame.bar(
            (radius * cos((a + 0.5) * pi / 4), radius * sin((a + 0.5) * pi / 4), z),
            (0, 0, z + h + 0.124),
            0.09,
            BATH if george else STEEL,
        )
    shaft(frame.x, frame.y, z + h, 1.7, 0.067, GOLD, frame.k, 8)
    frame.b(0, 0, z + h + 1.18, 0.986, 0.095, 0.11, GOLD)


def church(i, p, h, k):
    george = i == GEORGE
    front = (
        Frame(-581.95, -957.82, -1.961, k)
        if george
        else Frame(-643.6, -1248.58, 2.614, k)
    )
    # Preserve the mapped body behind the projecting portico.
    for f, w in edges(p, k):
        f.wall(0, -0.042, 0.032, w, h, RED if george else BATH)
        cap(f, 0, 0.144, w, 0.153, 0.651, DUST)
        for z, b in [(5.21, 0.172), (h - 0.62, 0.27), (h - 0.286, 0.388)]:
            cap(f, 0, z, w, b, 0.159, TRIM)
        for side in (-1, 1):
            upright(f, side * (w / 2 - 0.37), 0.34, 0.701, 0.194, h - 0.51, TRIM)
            if george:
                for r in range(10):
                    f.wall(
                        side * (w / 2 - 0.445),
                        -0.205,
                        0.87 + 1.22 * r,
                        0.89,
                        0.537,
                        WHITE,
                    )
        if (george and f.x < -578) or (not george and abs(f.x + 643.6) < 1):
            continue
        count = (6 if george else 5) if w > 26 else 3 if w > 14 else 1
        for x in bays(w - 2.46, count):
            for z, ww, hh, rise in [
                (1.37, 1.84, 2.52, 0.54),
                (6.37, 2.277, 4.365, 1 if george else 0.4),
            ]:
                window(f, x, z, ww, hh, STEEL, True, -0.133, GLASS)
                for s in (-1, 1):
                    upright(f, x + s * (ww / 2 + 0.105), z, 0.214, 0.251, hh, TRIM)
                arch(f, x, z + hh, ww / 2, 0.22, -0.251, TRIM, GLASS, rise, 12)
    for i0 in range(6):
        front.b(
            0,
            -1.03 + 0.126 * i0,
            0.099 + i0 * 0.164,
            8.05 if george else 20.65,
            2.305 - 0.238 * i0,
            0.162,
            BATH,
        )
    if george:
        front.wall(0, -0.116, 0.917, 7.22, 11.33, BATH)
        for x in (-6.53, 6.53):
            window(front, x, 1.16, 2.1, 3.13, BLACK, True, -0.172, SLATE)
            window(front, x, 6.46, 2.18, 4.24, STEEL, True, -0.162)
            arch(front, x, 10.7, 1.09, 0.28, -0.312, TRIM, GLASS)
        arch(front, 0, 7.12, 2.875, 0.48, -0.346, TRIM, DUST)
        front.b(0, -0.22, 1, 3.476, 0.33, 5.31, TRIM)
        front.wall(0, -0.422, 1.01, 2.876, 4.711, BLACK)
        arch(front, 0, 6.437, 1.17, 0.167, -0.43, TRIM, GLASS)
        arch(front, 0, 12.85, 4.227, 0.391, -1.48, BATH, DUST, 0.423)
        cap(front, 0, 12.413, 8.931, 1.65, 0.504, BATH)
    else:
        for x in bays(19.01, 5):
            window(front, x, 1.054, 1.86, 3.62, STEEL, True, -0.136, BLACK)
            window(front, x, 6.27, 2.27, 4.29, STEEL, True, -0.138, GLASS)
            arch(front, x, 10.56, 1.135, 0.19, -0.19, TRIM, GLASS, 0.42, 12)
            arch(front, x, 4.674, 0.93, 0.162, -0.19, TRIM, BLACK, 0.49, 12)
        pediment(front.at(0, -1.204), 13.08, 21.16, 2.853, BATH)
    for x in ([-3.15, 3.15] if george else [-9.32, -5.592, -1.864, 1.864, 5.592, 9.32]):
        shaft(*front.p(x, -1.12, 1.112), 10.431, 0.482, BATH, k, 16)
        for z, a, r in [
            (1.032, 0.415, 0.674),
            (1.469, 0.193, 0.575),
            (11.33, 0.354, 0.551),
            (11.686, 0.468, 0.68),
        ]:
            shaft(*front.p(x, -1.12, z), a, r, TRIM, k, 16)
        front.b(x, -1.12, 12.131, 1.582, 1.582, 0.273, BATH)
    front.b(0, -0.58, 12.39, 8.44 if george else 20.821, 1.916, 0.651, BATH)
    # Long roof and lantern have different axes on the two churches.
    rf = front.at(0, 18.7, pi / 2) if george else front.at(0, 18.2)
    w, d = (37.3, 17.83) if george else (32.75, 20.25)
    # Stone attic course above the cornice. Both original flat-roof service
    # blocks must sit wholly below the new pitches, including their corners.
    rise = 1.422 if george else 0.991
    rf.b(0, 0, h - 0.068, w, d, rise + 0.068, TRIM if george else BATH)
    rf.b(0, 0, h + rise - 0.272, w + 0.179, d + 0.179, 0.191, TRIM)
    rf.b(0, 0, h + rise - 0.074, w + 0.259, d + 0.259, 0.073, LEAD)
    h += rise
    for s in (-1, 1):
        rf.plate(
            (-w / 2, s * d / 2, h),
            (w / 2, s * d / 2, h),
            (w / 2, 0, h + 3.28),
            (-w / 2, 0, h + 3.28),
            LEAD,
        )
        tri(
            rf.p(s * w / 2, -d / 2, h),
            rf.p(s * w / 2, d / 2, h),
            rf.p(s * w / 2, 0, h + 3.28),
            BATH,
            k,
        )
        for x in bays(w, round(w / 1.42)):
            rf.bar((x, s * d / 2, h + 0.041), (x, 0, h + 3.321), 0.055, STEEL)
    lantern(front.at(0, 4.812 if george else 5.1), george)


def roebuck(p, h, k):
    for f, w in edges(p, k):
        f.wall(0, -0.026, 0.034, w, h - 0.032, RED)
        if w < 2:
            continue
        corner = 4.8 < w < 6
        cap(f, 0, 4.09, w, 0.266, 0.446, BLACK)
        cap(f, 0, 8.98, w, 0.429, 0.397, BATH)
        cap(f, 0, 9.44, w, 0.334, 0.139, IRON)
        f.wall(0, -0.041, 9.569, w, h - 9.571, LEAD)
        n = 1 if corner else max(1, round(w / 3.79))
        for j, x in enumerate(bays(w, n)):
            b = w / n
            ww = b * 0.79
            window(f, x, 4.948, ww, 3.42, TRIM, True, -0.151)
            for r in (-1, 1):
                f.wall(x + r * ww * 0.262, -0.234, 4.94, 0.091, 3.483, BATH)
                f.b(x + r * (b / 2 - 0.171), -0.177, 0.159, 0.253, 0.277, 8.776, RED)
                f.b(x + r * (b / 2 - 0.171), -0.204, 8.524, 0.337, 0.38, 0.422, BATH)
            f.wall(x, -0.166, 0.511, ww, 2.368, GLASS if corner else SHOP)
            if corner:
                f.b(0, -0.276, 0.133, 2.131, 0.236, 2.758, OAK)
                for side in [-1, 1]:
                    f.wall(side * 0.488, -0.415, 0.923, 0.841, 1.766, GLASS)
                    f.wall(side * 0.488, -0.429, 0.292, 0.718, 0.462, BROWN)
                    f.b(side * 0.123, -0.451, 1.169, 0.035, 0.071, 0.431, GOLD)
                f.b(0, -0.358, 2.851, 2.28, 0.18, 0.127, IRON)
            arch(f, x, 2.875, ww / 2, 0.191, -0.321, CLAY, GLASS, 0.553, 12)
            for u in bays(ww, 5):
                f.wall(x + u, -0.214, 0.49, 0.069, 2.46, IRON)
            f.b(x, -0.174, 0.14, ww, 0.286, 0.439, BROWN)
            f.b(x, -0.162, 9.65, b * 0.737, 0.599, 2.92, RED if corner else TRIM)
            window(f, x, 10.05, b * 0.591, 2.18, WHITE, True, -0.57)
            if corner:
                for t in range(4):
                    f.b(
                        x, -0.281, 12.38 + 0.44 * t, 4.06 - t * 0.741, 1.145, 0.469, RED
                    )
                disc(f, x, -0.962, 13.23, 0.577, BATH)
                disc(f, x, -0.988, 13.23, 0.428, BLACK)
                lettering(f, "THE ROEBUCK", 0, -0.279, 4.302, 4.76, 0.296, GOLD)
            else:
                arch(f, x, 12.57, b * 0.354, 0.144, -0.43, TRIM, CLAY, 0.56, 10)
                if j % 2 == 0:
                    light(f, x - b * 0.42, 3.64)
        if w > 10:
            for v in [-1, 1]:
                f.b(v * (w / 2 - 1.477), 0.769, 10.717, 0.785, 1.263, 4.49, BROWN)
            f.plate(
                (-w * 0.32, -0.17, 3.863),
                (w * 0.32, -0.17, 3.863),
                (w * 0.32, -1.82, 3.127),
                (-w * 0.32, -1.82, 3.127),
                WINE,
            )
            f.wall(0, -1.82, 2.874, w * 0.64, 0.255, WINE)
        elif corner:
            for x in [-1.14, 1.14]:
                light(f, x, 3.24)


def empire(p, h, k):
    # Upper floors sit over the Long Lane / Tabard Street corner of the west block.
    f = Frame(-487.61, -1005.58, -0.106, 62682)
    f.b(0, 0, h - 0.1, 20.72, 15.46, 38.41, ALLOY)
    f.b(3.41, -0.84, 66.81, 11.39, 11.74, 4.2, STEEL)
    for j in range(4):
        g = f.at(0, 0, j * pi / 2)
        w, d = (20.72, 15.46) if not j % 2 else (15.46, 20.72)
        g = g.at(0, -d / 2)
        n = 7 if not j % 2 else 5
        a = w / n
        for m in range(13):
            z = h + 2.946 * m
            for r, x in enumerate(bays(w, n)):
                blue = r < 2 if j < 2 else r >= n - 2
                g.wall(
                    x,
                    -0.043,
                    z + 0.058,
                    a - 0.074,
                    2.878 if blue else 2.179,
                    GLASS if blue else SASH,
                )
                if not blue:
                    g.wall(x, -0.066, z + 2.254, a, 0.699, WHITE)
                g.wall(x + 0.41 * a, -0.083, z, 0.052, 2.963, STEEL)
            cap(g, 0, z - 0.02, w, 0.178, 0.092, ALLOY)
            if j in [1, 3]:
                dx = (-1 if j == 1 else 1) * 3.061
                g.b(dx, -0.876, z, 4.8, 1.82, 0.185, TRIM)
                g.wall(dx, -1.787, z + 0.198, 4.79, 1.034, GLASS)
                g.b(dx, -1.79, z + 1.246, 4.8, 0.075, 0.063, ALLOY)
                for s in (-1, 1):
                    g.b(dx + s * 2.32, -0.788, z + 0.16, 0.061, 1.577, 1.033, GLASS)
        for x in (-w / 2 + 0.15, w / 2 - 0.15):
            upright(g, x, h, 0.25, 0.131, 38.46, WHITE)
        if j % 2 == 0:
            x = (-1 if not j else 1) * (w / 2 - 2.7)
            g.b(x, -0.348, h, 5.42, 0.772, 42.914, GLASS)
            for u in bays(5.42, 4):
                g.b(x + u, -0.748, h, 0.065, 0.09, 43.226, ALLOY)
            for r in range(15):
                g.wall(x, -0.77, h + r * 2.949, 5.432, 0.065, STEEL)
        g.b(0, 0, 67.103, w + 0.035, 0.294, 0.384, ALLOY)


def longstone(f, w, h):
    # Warm ceramic rainscreen, three vertical window stacks and horizontal end lights.
    f.wall(0, -0.056, 0.145, w, h - 0.15, RED)
    f.wall(0, -0.076, 0.384, w, 3.062, SLATE)
    for j, x in enumerate(bays(w, 16)):
        f.wall(
            x, -0.097, 0.48, w / 16 - 0.223, 2.875, SHOP if j in range(5, 11) else STEEL
        )
        for t in range(9):
            f.wall(x - 0.92 + t * 0.237, -0.121, 0.511, 0.066, 2.726, IRON)
    for j, x in enumerate(bays(w - 8.45, 3)):
        pitch = (w - 8.45) / 3
        f.b(x, -0.298, 3.611, pitch - 0.011, 0.561, 14.728, TRIM)
        for a in range(1, 25):
            f.wall(x, -0.598, 3.64 + a * 0.587, pitch - 0.021, 0.021, TRIM)
        for a in range(6):
            f.wall(
                x - pitch / 2 + (a + 0.5) * pitch / 6,
                -0.601,
                3.649,
                0.019,
                14.526,
                TRIM,
            )
        f.wall(x, -0.61, 4.485, 5.464, 12.856, BLACK)
        for n in range(5):
            for dx in bays(5.16, 4):
                window(f, x + dx, 4.62 + n * 2.517, 1.204, 2.237, STEEL, False, -0.654)
            for s in [-1, 1]:
                window(
                    f,
                    x + s * 5.677,
                    4.642 + n * 2.514,
                    3.525 if j != 1 else 1.47,
                    1.206,
                    IRON,
                    False,
                    -0.675,
                )
    for s in [-1, 1]:
        for n in range(6):
            window(f, s * (w / 2 - 2.126), 4.52 + n * 2.811, 3.214, 1.113, BLACK)
    for x in bays(w - 8.46, 19):
        window(f, x, 18.879, (w - 8.46) / 19 - 0.086, 2.517, IRON, False)
    cap(f, 0, h - 0.25, w, 0.826, 0.22, STEEL)
    for u in bays(w - 4, 8):
        f.b(u, -0.398, 0.117, 0.248, 0.34, 3.499, TRIM)


def roofline(i, p, h, k, mat, terrace):
    f, w = max(edges(p.minimum_rotated_rectangle, k), key=lambda v: v[1])
    d = p.minimum_rotated_rectangle.area / w
    if terrace:
        # Steep slate cheeks, shallow crown, lead dormer, chimney on party wall.
        if d > 14 or w > 30 or p.area < 0.68 * w * d:
            return
        a = f.at(0, d / 2)
        z = h + 0.013

        def loop(u, b, t):
            return [a.p(x, y, t) for x, y in [(-u, -b), (u, -b), (u, b), (-u, b)]]

        mesh.loft(
            [loop(w * 0.498, d * 0.498, z), loop(w * 0.349, d * 0.398, z + 1.537)],
            SLATE,
            k,
        )
        a.b(-w * 0.143, d * 0.391, z + 0.21, 0.901, 0.397, 2.041, mat)
        for t in [-0.209, 0.209]:
            shaft(*a.p(t - w * 0.143, d * 0.391, z + 2.236), 0.494, 0.139, CLAY, k, 7)
        for s in (-1, 1):
            b = a.at(s * (w / 2 - 0.564), 0, pi / 2 * s)
            b.b(0, 0.262, z + 0.196, 1.51, 0.97, 1.301, LEAD)
            b.b(0, 0.149, z + 1.493, 1.699, 1.264, 0.099, STEEL)
            window(b, 0, z + 0.316, 1.089, 1.046, WHITE, False, -0.264)
    else:
        inner = p.buffer(-0.23, join_style=2)
        for part in mesh.pieces(p.difference(inner)):
            prism(part, h - 0.037, h + 0.371, mat, k, LEAD)
        for q in mesh.pieces(inner):
            mesh.cap(mesh.plan(q, h + 0.021), SLATE if i % 2 else 113, k)
        for j, (g, l) in enumerate(edges(p, k)):
            if l < 12:
                continue
            if i in ESTATE:
                for x in bays(l - 2, max(1, round(l / 16))):
                    r = g.at(x, 1.192)
                    if p.contains(rect(r, 1.317, 1.29)):
                        r.b(0, 0, h, 1.309, 0.614, 1.408, BROWN if i % 2 else mat)
                        r.b(0, 0, h + 1.349, 1.4, 0.744, 0.197, BATH)
                        for u in (-0.414, 0, 0.414):
                            r.b(u, 0, h + 1.517, 0.26, 0.267, 0.364, CLAY)
            elif l > 20:
                for x in bays(l - 4, round(l / 10)):
                    r = g.at(x, 2.534)
                    if p.contains(rect(r, 3.65, 2.966)):
                        r.b(0, 0, h + 0.028, 3.4, 1.78, 0.417, STEEL)
                        r.flat(0, 0, h + 0.452, 3.22, 1.63, GLASS)
                        for u in [-1, 0, 1]:
                            r.b(u, 0, h + 0.47, 0.091, 1.72, 0.084, ALLOY)
        if p.area > 340:
            q = p.representative_point()
            w = min(11, q.distance(p.boundary) * 1.18)
            if w > 2:
                g = Frame(q.x, q.y, 0, k)
                if i in ESTATE:
                    g.b(0, 0, h, w + 0.13, 0.81 * w + 0.11, 1.039 + 0.45 * (i % 6), mat)
                    g.b(
                        0,
                        0,
                        h + 1.035 + 0.45 * (i % 6),
                        w + 0.24,
                        0.81 * w + 0.22,
                        0.167,
                        SLATE,
                    )
                else:
                    deck(
                        g, h + 0.011, w + 0.16, 0.81 * w + 0.15, 0.926 + 0.45 * (i % 6)
                    )


def houses(f, w, h, i, mat, allowed):
    # Group the double plots by a door and a pair of upper sashes.
    n = max(1, round(w / 5.172))
    b = w / n
    cap(f, 0, 0.051, w, 0.216, 1.127, BATH)
    for z, dep, th in [
        (3.733, 0.216, 0.177),
        (h - 0.62, 0.323, 0.22),
        (h - 0.367, 0.391, 0.15),
    ]:
        cap(f, 0, z, w, dep, th, TRIM)
    for j, u in enumerate(bays(w, n)):
        g = f.at(u, 0)
        x = b * (-0.274 if (i + j) % 3 else 0.274)
        for k in range(3):
            z = (1.329, 4.403, 7.687)[k]
            height = min([2.044, 2.398, 1.897][k], h - z - 0.831)
            if height < 0.68:
                continue
            for dx in [-b * 0.23, b * 0.23]:
                if k == 0 and x * dx > 0:
                    continue
                window(g, dx, z, min(1.392, b * 0.28), height, WHITE)
                g.wall(
                    dx, -0.047, z + height + 0.101, min(1.63, b * 0.323), 0.223, CLAY
                )
                g.wall(dx, -0.126, z + height + 0.08, 0.162, 0.288, TRIM)
        if h > 11.6:
            for dx in [-b * 0.23, b * 0.23]:
                window(g, dx, h - 2.13, min(1.204, 0.25 * b), 1.194)
        g.b(x, -0.128, 0.456, 1.383, 0.215, 2.628, TRIM)
        g.wall(x, -0.254, 0.58, 1.09, 2.123, [BLACK, GREEN, WINE, SLATE][(i + j) % 4])
        for t in [-0.23, 0.23]:
            for z in (0.87, 1.75):
                g.wall(x + t, -0.269, z, 0.322, 0.664, BLACK)
        g.b(x, -0.281, 1.395, 0.378, 0.041, 0.101, GOLD)
        arch(g, x, 2.759, 0.537, 0.153, -0.27, TRIM, GLASS, 0.927, 10)
        for a in [-0.91, -0.48, 0, 0.48, 0.91]:
            g.bar(
                (x, -0.265, 2.76),
                (x + 0.531 * sin(a), -0.265, 2.76 + 0.473 * cos(a)),
                0.02,
                TRIM,
            )
        if allowed:
            for k in range(3):
                g.b(
                    x,
                    -0.974 + k * 0.321,
                    0.12 + 0.159 * k,
                    1.439,
                    1.1 - 0.31 * k,
                    0.162,
                    DUST,
                )
            bw = b * 0.53
            railing(g.at(-x * 0.784, 0), bw, 0.175, -1.334, max(6, round(bw / 0.166)))
            for s in (-1, 1):
                g.b(-x * 0.784 + s * bw / 2, -1.334, 0.13, 0.069, 0.08, 1.054, BLACK)
            g.flat(-x * 0.784, -0.72, 0.145, bw, 1.341, SLATE)
        if b > 4.39:
            g.b(-b / 2 + 0.105, -0.17, 0.133, 0.084, 0.112, h - 0.764, IRON)


def mansion(f, w, h, i, mat, allowed):
    levels = 4 if i in (SHERE, SELBOURNE, 100614986) or h < 14.4 else 5
    if h < 10:
        levels = 3
    step = (h - 0.19) / levels
    count = max(1, round((w - 0.57) / (3.06 if i == SHERE else 2.893)))
    pitch = (w - 0.621) / count
    gallery = allowed and w > 24 and i not in (SHERE, SELBOURNE, BECKET) and f.s > 0.22
    cap(f, 0, 0.133, w, 0.171, 0.724, BROWN)
    cap(f, 0, h - 0.386, w, 0.271, 0.22, TRIM)
    for j, x in enumerate(bays(w - 0.621, count)):
        stair = i == SHERE and j % 6 in (2, 3) and w > 19
        for level in range(levels):
            z = level * step
            if j % 8 == 3 and not level and w > 19:
                f.b(x, -0.121, 0.174, 1.95, 0.296, 2.554, TRIM)
                f.wall(x, -0.282, 0.192, 1.636, 2.28, SLATE)
                f.wall(x, -0.31, 1.076, 1.26, 1.244, GLASS)
                f.b(x, -0.34, 2.671, 2.343, 0.755, 0.162, LEAD)
                continue
            width = min(2.14 if i == SHERE else 1.42, pitch * 0.746)
            window(f, x, z + 0.835, width, step * 0.534, WHITE, level < 2 or j % 3 == 1)
            if stair and level and (allowed or f.a < 0):
                f.b(x, -0.646, z + 0.068, pitch - 0.092, 1.368, 0.142, BATH)
                f.wall(x, -1.326, z + 0.208, pitch - 0.09, 0.39, TRIM)
                railing(f.at(x, 0), pitch - 0.079, z + 0.155, -1.302, 11)
                s = -1 if j % 6 == 2 else 1
                f.b(
                    x + s * (pitch / 2 - 0.094),
                    -0.645,
                    z + 0.187,
                    0.104,
                    1.286,
                    0.894,
                    WHITE,
                )
                if level == 1:
                    f.b(
                        x + s * (pitch / 2 - 0.108),
                        -1.21,
                        z + 0.174,
                        0.139,
                        0.126,
                        (levels - 2) * step,
                        LEAD,
                    )
            if i == BECKET:
                f.wall(x, -0.133, z + step * 0.811, width + 0.136, 0.138, CLAY)
        if i == BECKET and j % 5 in (0, 4):
            upright(f, x - pitch * 0.479, 0.153, 0.361, 0.205, h - 0.167, RED)
        if j % 6 == 0:
            f.b(x - pitch * 0.432, -0.132, 0.117, 0.076, 0.127, h - 0.154, IRON)
    for j in range(1, levels):
        z = j * step
        if gallery:
            f.b(0, -0.669, z, w - 0.312, 1.331, 0.103, TRIM)
            railing(f, w - 0.369, z + 0.119, -1.297, round(w / 0.289))
            if j == 1:
                for dx in bays(w - 0.522, round(w / 3.25)):
                    f.b(dx, -1.281, z, 0.068, 0.077, step * (levels - 1), IRON)
        elif (i != SHERE and j in (1, levels - 1)) or j == 1:
            cap(f, 0, z + 0.109, w, 0.18, 0.162, BROWN if i == BECKET else TRIM)


def mixed(f, w, h, i, proj):
    modern = i in EMPIRE
    n = max(1, round(w / (3.14 if modern else 2.76)))
    pitch = (w - 0.324) / n
    bays0 = bays(w - 0.324, n)
    levels = {71246810: 8, 71246815: 8, 71246816: 7, 100614927: 4, 100615001: 7}.get(
        i, max(2, round(h / 3.35))
    )
    ground = min(4.12, h / levels * 1.22)
    step = (h - ground - 0.17) / (levels - 1)
    for j, x in enumerate(bays0):
        width = pitch * (0.808 if modern else 0.608)
        f.wall(x, -0.07, 0.38, pitch - 0.209, ground - 0.836, SHOP)
        f.wall(x, -0.091, ground - 0.992, pitch - 0.204, 0.09, ALLOY)
        for m in (-0.31, 0.31):
            f.wall(x + m * pitch, -0.113, 0.42, 0.062, ground - 0.911, IRON)
        if j % 4 == 2:
            f.wall(x, -0.15, 0.14, pitch * 0.632, 2.693, BLACK)
            f.wall(x, -0.173, 0.39, pitch * 0.486, 2.345, GLASS)
            f.wall(x, -0.199, 0.23, 0.055, 2.43, ALLOY)
        for row in range(levels - 1):
            z = ground + row * step
            if modern:
                f.wall(
                    x, -0.072, z + 0.21, width, step - 0.62, GLASS if j % 5 else SASH
                )
                f.wall(x + 0.23 * width, -0.099, z + 0.19, 0.076, step - 0.57, ALLOY)
                if proj and j % 5 in (1, 2) and w > 14:
                    f.b(x, -0.528, z, pitch - 0.067, 1.051, 0.167, TRIM)
                    f.wall(x, -1.05, z + 0.162, pitch - 0.07, 0.953, GLASS)
                    f.wall(x, -1.067, z + 1.096, pitch, 0.06, ALLOY)
            else:
                window(
                    f,
                    x,
                    z + 0.716,
                    width,
                    step * 0.581,
                    IRON if i % 3 else WHITE,
                    row == 0,
                )
        if j % 3 == 0:
            upright(
                f,
                x - pitch * 0.471,
                0.122,
                0.252,
                0.191,
                h - 0.131,
                TRIM if modern else DUST,
            )
    for z in (ground - 0.481, h - 0.331):
        cap(f, 0, z, w, 0.289, 0.317, STEEL)
    if i == 71246810 and w > 51 and f.y > -1011:
        f.b(7, -0.286, ground - 0.687, 13.1, 0.4, 0.903, WHITE)
        lettering(f, "TESCO", 7, -0.496, ground - 0.232, 4.525, 0.639, WINE)


def building(i, p, h, key, lanes, tree):
    if i in (WOOD, GEORGE):
        return church(i, p, h, key)
    if i == BUCK:
        return roebuck(p, h, key)
    house = i in SQUARE
    mat = (
        [STOCK, BROWN, STOCK, STOCK][i % 4]
        if house
        else (
            RED
            if i in [BECKET, SELBOURNE, 71246815, LONGSTONE]
            else (
                BROWN
                if i == SHERE
                else (
                    (STOCK, BROWN, CLAY)[i % 3]
                    if i in ESTATE
                    else (DUST, BATH, STEEL, RED)[i % 4]
                )
            )
        )
    )
    for f, w in edges(p, key):
        if w < 0.304:
            continue
        if lanes.intersects(rect(f.at(0, -0.253), w + 0.43, 0.657)):
            continue
        if len(tree.query(sh.Point(*f.p(0, -0.299, 0)[:2]), predicate="within")):
            continue
        f.wall(0, -0.026, 0.026, w, h - 0.024, mat)
        if w < 2.88:
            continue
        porch = rect(f.at(0, -0.914), w, 1.763)
        allowed = not lanes.intersects(porch) and not len(
            tree.query(porch, predicate="intersects")
        )
        if house:
            houses(f, w, h, i, mat, allowed)
        elif i == LONGSTONE and w > 58:
            longstone(f, w, h)
        elif i in ESTATE:
            mansion(f, w, h, i, mat, allowed)
        else:
            mixed(f, w, h, i, allowed)
    roofline(i, p, h, key, mat, house)
    if i == EMPIRE[0]:
        empire(p, h, key)


def context(data):
    selected = [r[0] for r in data["buildings"] if r[0] in PLOTS]
    assert set(selected) == PLOTS and len(selected) == len(PLOTS) == 105
    region = sh.box(-768, -1440, -148, -919)
    road = sh.union_all([poly(r) for r in data["roads"] if region.intersects(poly(r))])
    sh.prepare(road)
    return road, sh.STRtree(
        [poly(r) for i, r, h, b in data["buildings"] if region.intersects(poly(r))]
    )


def finish(data, rows, roads, tree):
    old = {r[0] for r in rows}
    more = [r for r in data["buildings"] if r[0] in PLOTS - old]
    for j, (i, r, h, b) in enumerate(more):
        building(i, poly(r), h, 62400 + j, roads, tree)
    print(
        "Trinity plots",
        len(more) + len(old & PLOTS),
        len(more),
        "new",
        len(old & PLOTS),
        "reworked",
    )
    streets(data, roads, tree)


def streets(data, roads, tree):
    # Cut the paving from the same polygons as the asphalt. A scraped centreline
    # is useful for spacing furniture but is never a safe substitute for the kerb.
    from lettering import letters

    extra = json.loads((mesh.root / "Model" / "trinity.json").read_text())
    k = 61802
    area = sh.box(-681.996, -1431, -179, -948)
    blocked = sh.union_all(tree.geometries)
    green = sh.union_all([poly(r) for r in data["parks"] if area.intersects(poly(r))])
    free = area.difference(blocked.buffer(0.026)).difference(green)
    lines = [(i, n, sh.LineString(p)) for i, n, p in extra["streets"]]
    # The original extract has square ends where ways split at bends. Close
    # those joints before deriving any footway, gully or line. Match the
    # 10 m and 5 m road classes in horizon.py and keep paint on original tar.
    surveyed = roads
    joins = [
        l.buffer(5 if n == "Great Dover Street" else 2.5, quad_segs=6)
        for _, n, l in lines
    ]
    joined = sh.union_all([roads, *joins])
    rounded = joined.buffer(1.86, quad_segs=5).buffer(-1.86, quad_segs=5)
    roads = joined.union(rounded.simplify(0.024))
    lanes = roads.intersection(area)
    paving = roads.buffer(3.557, quad_segs=3).difference(roads).intersection(free)
    for q in mesh.pieces(paving):
        prism(q, 0.016, 0.121, 106, k, 105)

    def edge(a, b):
        return (
            roads.buffer(b, quad_segs=3)
            .difference(roads.buffer(a, quad_segs=3))
            .intersection(free)
        )

    tiles(edge(0.002, 0.209), 0.133, 106, k)
    tiles(edge(3.249, 3.428), 0.128, 111, k)
    tiles(edge(-0.337, -0.004), 0.055, 113, k)
    tiles(lanes.intersection(free).buffer(-0.034), 0.049, 104, k)
    eligible = [l for _, n, l in lines if n == "Great Dover Street"]
    main = sh.union_all(eligible)
    # A bus bay or a crossing interrupts both stripes. Drains have their own gaps.
    gaps = []
    whites = []
    drainage = []
    bays0 = []

    def pose(line, t):
        pt = line.interpolate(t)
        a = line.interpolate(max(0, t - 0.41))
        b = line.interpolate(min(line.length, t + 0.41))
        return Frame(pt.x, pt.y, atan2(b.y - a.y, b.x - a.x), k)

    def box(g, w, d, into):
        q = rect(g, w, d)
        if lanes.contains(q) and surveyed.contains(q):
            into.append(q)

    for x, y in extra["crossings"]:
        point = sh.Point(x, y)
        if main.distance(point) > 1.18:
            continue
        line = min(eligible, key=point.distance)
        f = pose(line, line.project(point))
        gaps.append(rect(f, 9.68, 12.74))
        for s in (-1, 1):
            box(f.at(s * 3.44, s * 2.147), 0.247, 4.16, whites)
            for j in range(-10, 11):
                box(f.at(1.651 * s, j * 0.432), 0.132, 0.105, whites)
            g = f.at(0, s * 5.977)
            if paving.covers(rect(g, 1.661, 1.226)):
                g.flat(0, 0, 0.139, 1.644, 1.186, 109)
                pole = g.at(1.721, 0, pi / 2 if s == 1 else -pi / 2)
                if paving.covers(rect(pole, 0.643, 0.574)):
                    shaft(pole.x, pole.y, 0.133, 3.953, 0.094, IRON, k, 8)
                    pole.b(0, 0, 2.792, 0.507, 0.263, 1.237, BLACK)
                    for i, m in enumerate((126, 127, 125)):
                        pole.b(0, -0.137, 2.878 + i * 0.371, 0.228, 0.087, 0.232, m)
                        pole.b(0, -0.233, 3.118 + i * 0.371, 0.297, 0.219, 0.044, IRON)
    stop_key = 61805
    for point in map(sh.Point, extra["stops"]):
        l = min(eligible, key=point.distance)
        u = pose(l, l.project(point))
        s = 1 if (point.x - u.x) * -u.s + (point.y - u.y) * u.c > 0 else -1
        b = u.at(0, s * 3.082, pi if s < 0 else 0)
        gaps.append(rect(b, 21.8, 4.636))
        q = rect(b, 17.91, 2.767)
        if lanes.contains(q) and surveyed.contains(q):
            b.key = stop_key
            for side in (-1, 1):
                for j in range(10):
                    box(b.at((j - 4.5) * 1.81, side * 1.308), 1.21, 0.121, bays0)
                box(b.at(side * 8.86, 0), 0.133, 2.604, bays0)
            for i, label in enumerate(("BUS", "STOP")):
                letters(
                    b, label, -1.127 + i * 2.21, 0, 0.088, 1.796, 1.654, 108, road=True
                )
        g = b.at(0, 3.432)
        if paving.contains(rect(g, 0.96, 0.99)):
            shaft(g.x, g.y, 0.129, 3.73, 0.066, BLACK, k, 8)
            g.b(0, 0, 2.92, 0.763, 0.15, 0.93, WHITE)
            disc(g, 0, -0.089, 3.554, 0.211, WINE)
            disc(g, 0, -0.114, 3.554, 0.139, WHITE)
            g.wall(0, -0.144, 3.515, 0.556, 0.074, WINE)
            g.wall(0, -0.11, 3.043, 0.671, 0.182, SLATE)
            g.b(0, 0, 1.442, 0.388, 0.141, 0.833, TRIM)
    crossings = list(gaps) + [sh.Point(q).buffer(2.22) for q in extra["keep_clear"]]
    poles = []
    for num, name, path in lines:
        is_main = name == "Great Dover Street"
        width = 5 if is_main else 2.5
        if is_main and num not in (211781358, 211782554, 539540878, 539540881):
            for t in range(3, int(path.length) - 1, 6):
                g = pose(path, t)
                for v in (
                    [0]
                    if num not in (211780349, 539534592, 1134995870)
                    else [-1.61, 1.61]
                ):
                    q = rect(g.at(0, v), 2.09, 0.107)
                    if lanes.contains(q) and not any(q.intersects(b) for b in gaps):
                        whites.append(q)
        for j, t in enumerate(range(9, int(path.length) - 2, 25)):
            g = pose(path, t)
            for s in [-1, 1]:
                grate = g.at(0, s * (width - 0.593))
                if roads.boundary.distance(sh.Point(grate.x, grate.y)) < 1.056:
                    q = rect(grate, 0.713, 0.363)
                    if lanes.contains(q) and not any(q.intersects(b) for b in gaps):
                        drainage.append(q)
                        gaps.append(q.buffer(0.111))
                        for dx in bays(0.682, 6):
                            grate.flat(dx, 0, 0.087, 0.037, 0.318, 113)
                h = g.at(0, s * (width + 1.19), pi if s == -1 else 0)
                if not is_main and s == (-1 if j % 2 else 1):
                    continue
                pt = sh.Point(h.x, h.y)
                if not paving.contains(rect(h, 0.976, 0.874)) or any(
                    pt.distance(p) < 11 for p in poles
                ):
                    continue
                if any(pt.distance(p) < 2 for p in crossings):
                    continue
                poles.append(pt)
                z = 7.22 if is_main else 5.947
                shaft(h.x, h.y, 0.115, z, 0.079, IRON, k, 7)
                shaft(h.x, h.y, 0.124, 0.843, 0.153, BLACK, k, 8)
                h.bar((0, 0, z), (0, -0.946, z + 0.367), 0.091, STEEL)
                h.b(0, -1.066, z + 0.258, 0.399, 0.726, 0.146, SLATE)
                h.flat(0, -1.066, z + 0.251, 0.352, 0.643, LAMP)
    marks = sh.union_all(whites)
    grates = sh.union_all(drainage)
    tiles(marks, 0.075, 107, k)
    tiles(grates, 0.079, 110, k)
    avoid = sh.union_all([marks, grates, *gaps]).buffer(0.102, quad_segs=2)
    paint = sh.union_all([edge(-0.519, -0.411), edge(-0.339, -0.231)]).difference(avoid)
    paint = paint.intersection(surveyed.buffer(-0.003, quad_segs=3))
    red = main.buffer(6.491, quad_segs=3)
    tiles(paint.intersection(red), 0.072, 129, k)
    minor = sh.union_all([l for _, n, l in lines if n != "Great Dover Street"]).buffer(
        3.18, quad_segs=3
    )
    tiles(sh.union_all(bays0), 0.073, 108, stop_key)
    tiles(
        paint.difference(red).intersection(minor),
        0.073,
        108,
        k,
    )
    # Iron railings and a run of low garden walls along the mansion blocks.
    for i, r, h, b in data["buildings"]:
        if i not in (SHERE, BECKET, 100614986, 26249220, 26248678, 26249217):
            continue
        for f, w in edges(poly(r), 61804):
            if w < 30:
                continue
            n = round(w / 9)
            for j, x in enumerate(bays(w - 2, n)):
                g = f.at(x, -2.497)
                ww = (w - 2) / n - 0.124
                bed = rect(g, ww, 1.29)
                if (
                    j % 4 == 2
                    or not free.covers(bed)
                    or roads.buffer(0.64).intersects(bed)
                ):
                    continue
                g.b(0, 0, 0.02, ww, 1.18, 0.486, BROWN)
                g.b(0, 0, 0.51, ww + 0.08, 1.235, 0.085, DUST)
                railing(g, ww, 0.531, -0.511, round(ww / 0.233))
                for u in (-1, 1):
                    g.b(u * (ww / 2 - 0.121), -0.423, 0.549, 0.181, 0.201, 1.055, IRON)
    # Garden fence, paired piers and the two walks from Trinity Street.
    garden = sh.Polygon(extra["garden"])
    for f, w in edges(garden, 61803):
        if w > 39 and f.s < 0:
            continue
        for s in (-1, 1):
            g = f.at(s * (w / 4 + 0.784), 0)
            railing(g, w / 2 - 1.568, 0.092, 0, round(w / 0.392))
            for a in bays(w / 2 - 1.58, round(w / 5.2)):
                g.b(a, 0, 0.09, 0.079, 0.079, 1.414, BLACK)
            f.b(s * 1.422, 0, 0.084, 0.443, 0.434, 1.814, BATH)
            f.b(s * 1.422, 0, 1.907, 0.577, 0.598, 0.201, TRIM)
    spine = Frame(-631.49, -1236.28, -0.535, 61803)
    tiles(
        rect(spine, 2.472, 27.74).union(rect(spine, 44.15, 1.81)).intersection(garden),
        0.067,
        105,
        61803,
    )
    path = sh.union_all([sh.LineString(p) for p in extra["paths"]]).buffer(
        1.17, quad_segs=3
    )
    tiles(path.intersection(green).difference(roads), 0.081, 105, 61803)
    # Low planting and timber benches flank the central walk. Keep all legs in the garden.
    from riverside import crown

    for i, (u, v) in enumerate(
        [(-18.3, 7.77), (16.6, 8.6), (-16.2, -8.7), (19.1, -8.7)]
    ):
        g = spine.at(u, v)
        q = sh.Point(g.x, g.y)
        if min(q.distance(sh.Point(x, y)) for x, y in data["trees"]) > 3.44:
            crown(g.x, g.y, 0.057, 9.322 + i * 0.93, 3.61, 61821 + i, small=True)
    for x in [-8.1, 8.1]:
        for y in [-1.861, 1.861]:
            b = spine.at(x, y, 0 if y > 0 else pi)
            for j in range(5):
                b.b(0, j * 0.103, 0.519, 2.01, 0.091, 0.071, OAK)
                b.b(0, 0.427 + 0.03 * j, 0.716 + j * 0.102, 2.01, 0.062, 0.078, OAK)
            for s in [-0.744, 0.744]:
                b.b(s, 0.21, 0.068, 0.088, 0.374, 0.45, IRON)
                b.b(s, 0.42, 0.509, 0.079, 0.081, 0.688, IRON)
    print(
        len(poles),
        "lamps",
        len(grates.geoms) if hasattr(grates, "geoms") else 1,
        "drains",
    )
