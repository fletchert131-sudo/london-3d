"""Fitzroy Square. Garden, trees and internal paths belong to squares.

Recesses, orders, columns, bay counts and return doors follow the listed
elevations. Front dimensions are in metres. Plot and street coordinates
© OpenStreetMap contributors, ODbL. The local x axis follows Fitzroy Street.
"""

import json
from itertools import pairwise
from math import cos, pi, sin, tau

import mesh
import shapely as sh
from dulwich import leaves, loop
from fulham import Frame
from shapely.geometry.polygon import orient
from stockedge import disc, elevation

EAST = (
    426232629,
    420120028,
    420120029,
    420120022,
    420120032,
    420120024,
    420120030,
    420120031,
    420120023,
    420120027,
)
NORTH = (
    420411267,
    420411271,
    420411264,
    420411273,
    420411275,
    420411276,
    420411278,
    420411279,
)
WEST = (
    1386072187,
    1386072201,
    1386072200,
    1386072199,
    1386072198,
    1386072197,
    1386072196,
    1386072195,
    1386072194,
    40859812,
    1386072193,
    1386072203,
    435928180,
)
SOUTH = (40860201,)
EXCLUDE = set(EAST + NORTH + WEST + SOUTH)
F = Frame(-3858.39, 1448.16, -0.983, 60531)
RUBY, STOCK, STONE, RED, SOOT = 196, 197, 198, 199, 200
GLASS, SHADE, CREAM, IRON, INK, SILVER, ROOM, WOOD = range(201, 209)
GREEN, LIGHT, BRASS, LEAD, WHITE, PLUM, ZINC, STEEL = (
    210,
    214,
    186,
    221,
    222,
    223,
    227,
    228,
)
PAVE, KERB = 105, 106

CAMERAS = [
    F.view("East side at Adam House", (6.4, 31.89, 2.12), (24.71, 50.193, 6.56), 54),
    F.view("South portico", (32.3532, -4.1155, 2.553), (53, 1.38, 8.07), 53),
    F.view("The east arcade", (-22.29, 42.72, 1.96), (-4.58, 49.49, 3.45), 51),
    F.view("West stucco", (-12.314, -32.61, 2.184), (4.54, -44.91, 6.91), 53),
    F.view("Fitzrovia Hospital", (-30.1, 26.58, 2.01), (-44.149, 11.6, 5.31), 49),
    F.view("From Conway Street", (-37.19, -25.86, 2.45), (-44.294, 7.75, 5.049), 54),
    F.view("The Adam wings", (-61, -68, 69.43), (29.5, 50.8, 6.1), 53),
    F.view("From the lawn", (4, -6, 2.278), (22.698, 49.551, 8.85), 43),
    F.view("Numbers 34 and 35", (47.274, -12.328, 1.936), (52.941, -15.704, 2.4), 58),
    F.view("Iron lamps", (2.872, 42.699, 1.882), (-3.682, 49.61, 3.461), 56),
]


def arc(f, x, y, z, r, mat, border=0.102, fan=False, circle=False):
    steps = 20 if circle else 12

    def p(i, b, d=0):
        a = i * (tau if circle else pi) / steps
        return x + b * cos(a), y + d, z + b * sin(a)

    for i in range(steps):
        mesh.tri(f.p(x, y, z), f.p(*p(i, r)), f.p(*p(i + 1, r)), mat, f.k)
        f.plate(
            p(i, r, -0.046),
            p(i + 1, r, -0.046),
            p(i + 1, r + border, -0.046),
            p(i, r + border, -0.046),
            STONE if i % 4 else CREAM,
        )
        if fan and i % 2 == 1:
            f.plate(
                (x - 0.009, y - 0.017, z),
                (x + 0.009, y - 0.017, z),
                p(i - 0.107, r, -0.017),
                p(i + 0.107, r, -0.017),
                WHITE,
            )


def grid(f, x, y, z, w, h, colour, div=2):
    f.wall(x, y, z, w, h, GLASS if (round(x * 3) + f.k + int(z)) % 4 else ROOM)
    for s in (-1, 1):
        f.wall(x + s * (w - 0.043) / 2, y - 0.029, z, 0.055, h, colour)
        f.wall(x, y - 0.035, z + h * (0.5 + s * 0.484), w, 0.052, colour)
    for i in range(1, div):
        f.wall(x - w / 2 + w * i / div, y - 0.041, z, 0.023, h, colour)
    for i in (1, 2, 3):
        f.wall(x, y - 0.056, z + i * h / 4, w, 0.052 if i == 2 else 0.02, colour)


def sash(f, x, z, w, h, i, arch=False, split=False, blind=False):
    q = i % 4
    f.wall(x, -0.033, z - 0.041, w + 0.217, h + 0.173, STONE if blind else SHADE)
    if arch:
        arc(f, x, -0.039, z + h + 0.063, (w + 0.193) / 2, STONE, 0.089)
    if not blind:
        grid(f, x, -0.059, z, w, h, WHITE if q != 1 else CREAM, 3 if w > 1.32 else 2)
        if split:
            for s in (-1, 1):
                f.wall(x + s * w * 0.239, -0.125, z, 0.098, h, CREAM)
        if (i + int(z)) % 7 == 2:
            f.wall(x, -0.081, z + h * 0.768, w - 0.095, h * 0.199, SLATE)
    # The sill and the two jambs cast a shadow across the recessed pane.
    f.plate(
        (x - w * 0.5 - 0.149, -0.23, z - 0.048),
        (x + w * 0.5 + 0.149, -0.23, z - 0.048),
        (x + w * 0.5 + 0.149, 0.01, z - 0.048),
        (x - w * 0.5 - 0.149, 0.01, z - 0.048),
        STONE,
    )
    f.wall(x, -0.229, z - 0.135, w + 0.298, 0.089, CREAM)
    for s in (-1, 1):
        u = x + s * (w / 2 + 0.093)
        f.plate(
            (u, -0.128, z - 0.035),
            (u, 0, z - 0.035),
            (u, 0, z + h + 0.13),
            (u, -0.128, z + h + 0.13),
            STONE,
        )


SLATE = 229


def rail(f, a, b, y, z, h, front=False):
    n = max(1, round(abs(b - a) / (0.155 if front else 0.137)))
    for t in (0.142, h - 0.109):
        f.wall((a + b) / 2, y, z + t, b - a, 0.044 if front else 0.033, INK)
    for i in range(n + 1):
        x = a + (b - a) * i / n
        w = 0.035 if i % 7 == 0 else 0.023
        f.wall(x, y, z, w, h, STEEL)
        if front:
            mesh.tri(
                f.p(x - 0.047, y, z + h - 0.041),
                f.p(x + 0.047, y, z + h - 0.041),
                f.p(x, y, z + h + 0.103),
                INK,
                f.k,
            )
        if i % 7 == 0:
            f.plate(
                (x, y - 0.04, z),
                (x, y + 0.04, z),
                (x, y + 0.04, z + h),
                (x, y - 0.04, z + h),
                INK,
            )
    if not front:
        for i in range(n // 2):
            x = a + (2 * i + 1) * (b - a) / n
            for s in (-1, 1):
                u = x + s * (b - a) / n
                f.plate(
                    (x, y, z + 0.16),
                    (x + 0.027, y, z + 0.16),
                    (u + 0.027, y, z + h * 0.52),
                    (u, y, z + h * 0.52),
                    IRON,
                )
                f.plate(
                    (u, y, z + h * 0.52),
                    (u + 0.027, y, z + h * 0.52),
                    (x + 0.027, y, z + h - 0.08),
                    (x, y, z + h - 0.08),
                    IRON,
                )


def lamp(f, x, y):
    a, b, _ = f.p(x, y, 0)
    for z, h, r, m in (
        (0.3, 2.81, 0.063, STEEL),
        (1.65, 0.182, 0.107, INK),
        (3.095, 0.166, 0.133, IRON),
        (3.245, 0.064, 0.235, INK),
        (3.315, 0.39, 0.184, LIGHT),
        (3.705, 0.097, 0.245, STEEL),
        (3.799, 0.161, 0.115, STEEL),
        (3.951, 0.11, 0.04, BRASS),
    ):
        mesh.shaft(a, b, z, h, r, m, f.k, 7)


def door(f, x, num, depth, paint):
    # Three stone steps bridge the area. Keep the spaces alongside them dark.
    g = f.at(x, 0)
    for j in range(3):
        level = 0.36 + j * 0.151
        g.b(
            0,
            -(depth - j * 0.231) / 2,
            0.221,
            1.682,
            depth - j * 0.231,
            level - 0.221,
            STONE,
        )
        g.wall(0, -depth + j * 0.231 - 0.018, level - 0.051, 1.691, 0.048, CREAM)
    g.flat(0, -0.736, 0.671, 1.277, 0.762, IRON)
    for s in (-1, 1):
        g.flat(s * 0.504, -0.72, 0.678, 0.063, 0.705, CREAM)
    g.wall(0, -0.073, 0.641, 1.486, 2.496, SHADE)
    g.wall(0, -0.094, 0.667, 1.237, 2.392, paint)
    for s in (-1, 1):
        for z, h in [(0.812, 0.463), (1.432, 0.758), (2.347, 0.414)]:
            g.wall(0.293 * s, -0.119, z, 0.496, h, SHADE)
            g.wall(0.293 * s, -0.148, z + 0.038, 0.414, h - 0.076, paint)
        g.b(s * 0.746, -0.159, 0.633, 0.184, 0.34, 2.429, STONE)
        g.b(s * 0.746, -0.167, 2.899, 0.259, 0.37, 0.11, CREAM)
        g.b(s * 0.952, -depth, 0.26, 0.104, 0.119, 1.477, INK)
    g.b(0, -0.197, 1.393, 0.365, 0.096, 0.073, BRASS)
    disc(g, 0.417, -0.16, 1.734, 0.059, BRASS, 8)
    disc(g, 0, -0.151, 1.973, 0.104, BRASS, 10)
    g.sign(str(num), 0, -0.162, 2.807, 0.238 if num > 9 else 0.119, 0.151, IVORY)
    g.b(0, -0.158, 3.053, 1.703, 0.398, 0.109, CREAM)
    arc(g, 0, -0.102, 3.163, 0.711, GLASS, 0.166, True)
    # Wrought-iron handrail from the gate back to the door surround.
    for side in (-1, 1):
        q = g.at(0.96 * side, -depth, pi / 2)
        rail(q, 0.06, depth - 0.118, 0, 0.656, 1.013)


IVORY = 222


def balcony(f, w, z, plant):
    f.b(w * 0.5, -0.314, z - 0.138, w, 0.643, 0.133, STONE)
    rail(f, 0, w, -0.613, z, 0.983)
    if plant:
        f.b(w * 0.502, -0.606, z + 0.537, 0.727, 0.192, 0.173, IRON)
        leaves(f, w * 0.5, -0.608, z + 0.703, 0.742, 0.244, 91 + plant, plant % 3 == 0)


def order(f, x, y, z, h, ionic=True):
    u, v, _ = f.p(x, y, 0)
    r = 0.244 if ionic else 0.192
    for a, b, t, m in (
        (z, 0.228, r * 1.412, STONE),
        (z + 0.216, 0.11, r * 1.29, CREAM),
        (z + 0.316, h - 0.771, r, STONE),
        (z + h - 0.463, 0.098, r * 1.17, CREAM),
        (z + h - 0.377, 0.22, r * 1.29, STONE),
    ):
        mesh.shaft(u, v, a, b, t, m, f.k, 12)
    f.b(x, y, z + h - 0.173, r * 3.246, r * 2.996, 0.176, CREAM)
    if ionic:
        for s in (-1, 1):
            disc(f, x + s * 0.267, y - 0.323, z + h - 0.289, 0.134, STONE, 10)
            disc(f, x + s * 0.267, y - 0.332, z + h - 0.289, 0.078, CREAM, 9)
            disc(f, x + s * 0.267, y - 0.345, z + h - 0.289, 0.033, SOOT, 7)


def entablature(f, w, H, finish=CREAM, rich=False):
    for z, h, d, m in [
        (0.239, 0.376, 0.136, STONE),
        (3.01, 0.133, 0.131, STONE),
        (4.528, 0.217, 0.186, STONE),
        (4.833, 0.136, 0.228, finish),
        (9.15, 0.162, 0.127, STONE),
        (12.505, 0.244, 0.212, STONE),
        (12.75, 0.44, 0.114, finish),
        (13.186, 0.167, 0.233, STONE),
        (13.352, 0.136, 0.352, finish),
        (13.499, 0.129, 0.256, STONE),
        (H - 0.556, 0.159, 0.254, STONE),
        (H - 0.402, 0.402, 0.145, finish),
    ]:
        f.b(w / 2, -d * 0.466, z, w, d + 0.024, h, m)
    if rich:
        for i in range(round(w / 0.428)):
            f.wall(0.183 + i * 0.428, -0.143, 12.89, 0.127, 0.195, STONE)


def archway(f, x, i, blind=False):
    arc(f, x, -0.083, 3.148, 0.699, STONE if blind else GLASS, 0.144, not blind)
    sash(f, x, 1.097, 1.299, 2.003, i, blind=blind)
    if i % 7 == 0 and not blind:
        f.b(x, -0.238, 0.878, 1.338, 0.29, 0.162, IRON)
        leaves(f, x, -0.195, 1.061, 1.32, 0.197, i * 878, True)


def area(f, w, depth, openings):
    # Black well sits just above the pavement. The continuous City datum
    # cannot be excavated locally. Leave each stoop clear.
    f.flat(w / 2, -depth * 0.5, 0.259, w, depth, STEEL)
    a = 0.031
    for x in [*sorted(openings), w + 0.881]:
        b = x - 0.911
        if b > a:
            rail(f, a, b, -depth, 0.305, 1.262, True)
            f.b((a + b) / 2, -depth, 0.251, b - a, 0.161, 0.106, STONE)
        a = x + 0.911


def drum(f, x, z, r, y=-0.174):
    arc(f, x, y, z, r, GLASS, 0.121, False, True)
    f.wall(x, y - 0.037, z - r, 0.046, r * 2, WHITE)
    f.wall(x, y - 0.042, z - 0.019, r * 2, 0.044, WHITE)


def festoon(f, x, y, z, w):
    for j in range(9):
        p = (j / 8 - 0.5) * w
        disc(
            f,
            x + p,
            y,
            z - 0.182 * sin(pi * j / 8),
            0.063 if j % 2 else 0.084,
            CREAM,
            6,
        )


def adam_front(f, w, east):
    h = 17.32 if east else 17.71
    n = 17 if east else 24
    t = w / n
    # Three projecting pavilions. The two wings remain behind the main fronts.
    for lo, hi, depth in [
        (0, 3, 0.462),
        (3, n // 2 - 2, 0.093),
        (n // 2 - 2, n - n // 2 + 2, 0.532),
        (n - n // 2 + 2, n - 3, 0.093),
        (n - 3, n, 0.462),
    ]:
        s = f.at(lo * t, -depth)
        span = (hi - lo) * t
        s.b(span / 2, 0.82, 0.198, span, 1.64, h - 0.198, STONE)
        entablature(s, span, h, rich=depth > 0.3)
        if depth > 0.3:
            for x in (0.18, span - 0.18):
                s.b(x, -0.09, 5.037, 0.351, 0.21, 7.529, CREAM)
    if east:
        # Eight parcels in the original composition, with north/south paired
        # entrances. Individual door centres stay on the ground-floor grid.
        doors = [
            ((j + 0.5) * w / 24, num)
            for j, num in zip((0, 3, 8, 9, 14, 15, 20, 21), range(8, 0, -1))
        ]
    else:
        doors = [
            ((j + 0.5) * w / 24, num)
            for j, num in zip((0, 5, 6, 11, 12, 17, 18, 23), range(40, 32, -1))
        ]

    def offset(x):
        if x < t * 3 or x > w - t * 3:
            return 0.462
        return 0.532 if abs(x - w / 2) < (n / 2 - (n // 2 - 2)) * t else 0.093

    area(f, w, 2.619, [x for x, num in doors])
    for j in range(24):
        x = (j + 0.5) * w / 24
        s = f.at(x, -offset(x))
        number = dict(doors).get(x)
        if number:
            door(s, 0, number, 2.619 - offset(x), INK if number % 3 else PINE)
            if east and number in (4, 5):
                lamp(f, x + 1.174, -2.573)
        elif east and j == 5:
            grid(s, 0, -0.026, 1.162, 1.778, 2.209, STEEL)
        else:
            archway(s, 0, j)
    for j in range(n):
        x = (j + 0.5) * t
        g = f.at(x, -offset(x))
        k = min(j, n - 1 - j)
        end = k < 3
        centre = abs(j - (n - 1) / 2)
        balcony(
            g.at(-t / 2, 0),
            t,
            5.044,
            (j + 3) if j % 3 == 1 or east and j % 4 == 2 else 0,
        )
        if end and k == 1:
            if east:
                sash(g, 0, 5.251, 2.461, 3.744, j, split=True)
                arc(g, 0, -0.133, 9.808, 1.413, GLASS, 0.172)
                for u in (-0.482, 0.482):
                    g.wall(u, -0.176, 9.808, 0.104, 1.328, CREAM)
                g.b(0, -0.129, 9.618, 3.012, 0.276, 0.182, CREAM)
            else:
                sash(g, 0, 5.311, 2.129, 3.146, j, split=True)
                sash(g, 0, 9.603, 1.623, 2.161, j)
            for u in (-1, 1):
                order(
                    g,
                    u * (1.197 if east else 0.941),
                    -0.361,
                    5.022,
                    4.447 if east else 7.413,
                )
            if not east:
                arc(g, 0, -0.078, 14.559, 1.185, GLASS, 0.187)
                g.b(0, -0.143, 14.42, 2.69, 0.284, 0.15, CREAM)
                for u in (-0.412, 0.412):
                    g.wall(u, -0.148, 14.553, 0.077, 1.111, IVORY)
            elif j == 1:
                drum(g, 0, 15.134, 0.609)
            else:
                sash(g, 0, 14.162, 1.386, 1.578, j)
        elif end and not east:
            g.b(0, -0.061, 6.481, 1.465, 0.153, 3.123, CHALK)
            disc(g, 0, -0.123, 10.943, 0.666, CREAM, 24)
            disc(g, 0, -0.153, 10.943, 0.547, STONE, 24)
            # Simplified relief bust in each of the inset medallions.
            disc(g, 0.046, -0.196, 11.107, 0.181, CREAM, 12)
            g.plate(
                (-0.344, -0.191, 10.72),
                (0.344, -0.191, 10.72),
                (0.079, -0.191, 10.986),
                (-0.129, -0.191, 10.986),
                CREAM,
            )
            g.wall(0, -0.098, 14.647, 1.43, 0.691, CREAM)
            festoon(g, 0, -0.13, 15.133, 1.117)
        else:
            sash(g, 0, 5.332, 1.421, 2.935, j, east and (end or centre <= 2))
            sash(g, 0, 9.611, 1.383, 2.126, j + 1)
            if not east and centre < 2:
                continue
            if east and centre == 2:
                drum(g, 0, 15.196, 0.669)
            else:
                sash(g, 0, 14.196, 1.313, 1.549, j + 2, end and east and j < 3)
            if (east and centre <= 1) or (not east and centre < 2.01):
                g.b(-t / 2, -0.092, 5.038, 0.329, 0.259, 7.487, CREAM)
    mid = f.at(w / 2, -0.532)
    for s in (-1, 1):
        x = s * (0.519 * t if east else 1.098 * t)
        order(mid, x, -0.396, 5.039, 7.457)
        if east:
            mid.b(x, -0.159, 13.598, 0.523, 0.341, 3.19, CREAM)
        else:
            mid.b(s * 1.75 * t, -0.164, 5.083, 0.392, 0.358, 7.446, CREAM)
            festoon(mid, s * 2.04, -0.189, 14.41, 1.344)
    if not east:
        for i in (-2, -1, 0, 1, 2):
            drum(mid, i * 2.043, 15.37, 0.579)
        # Fan window between the two occupied upper rooms.
        arc(mid, 0, -0.19, 10.286, 0.947, GLASS, 0.14)
        mid.b(0, -0.154, 10.207, 2.226, 0.329, 0.126, CREAM)
        for x in (-0.311, 0.311):
            mid.wall(x, -0.243, 10.29, 0.079, 0.913, CREAM)


PINE = 210
CHALK = 203


def town(f, w, num, H, west=False, north=False):
    # Stucco north and west, with a stone return and darker brick to No 10.
    hospital = num == 13
    brick = num == 10
    mat = STOCK if brick else WHITE if not west and num % 3 else CREAM
    n = 6 if hospital else 3
    t = w / n
    doorx = t * (0.5 if num % 2 == 0 else 2.5)
    if num == 20:
        doorx = t * 2.5
    if hospital:
        doorx = w / 2
    entry = num not in (11, 19)
    d = 1.401 if north else 2.245
    area(f, w, d, [doorx] if entry else [])
    if entry:
        door(
            f,
            doorx,
            num,
            d,
            GREEN if num in (10, 20, 25) else PLUM if num % 5 == 2 else INK,
        )
        if num in (21, 29, 33):
            disc(f, w * 0.501, -0.125, 3.643, 0.249, 215, 14)
    if hospital:
        f.b(w / 2, -0.359, 3.937, 4.341, 0.893, 0.234, IRON)
        f.sign("FITZROVIA HOSPITAL", w / 2, -0.829, 3.983, 3.832, 0.151, IVORY)
    if num in (11, 12, 15, 16, 17, 18, 19, 20, 32):
        f.b(0.106, -0.147, 5.064, 0.231, 0.326, 7.488, CREAM)
    entablature(f, w, H, mat if brick else CREAM, rich=north)
    if not brick:
        balcony(f, w, 5.063, num if num % 3 else 0)
    for j in range(n):
        x = t * (j + 0.5)
        i = num * 4 + j
        if not entry or abs(x - doorx) > 1.365:
            archway(f, x, i)
        if hospital:
            for level in range(1, 5):
                a = 4.873 + 3.317 * (level - 1)
                sash(f, x, a + 0.319, 1.227, 2.032, i + level, level == 4)
            continue
        trip = west and num in (25, 27) and j == 1
        sash(f, x, 5.313, 1.314 if not trip else 1.694, 2.913, i, split=trip)
        sash(f, x, 9.617, 1.262 if not trip else 1.677, 2.133, i + 1, split=trip)
        sash(f, x, 14.184, 1.216, 1.501, i + 2)
        if brick:
            balcony(f.at(x - 0.831, 0), 1.662, 5.084, 0)
    if west and num in (25, 26, 27):
        for x in (
            (0.093, w / 3, 2 * w / 3, w - 0.093)
            if num == 26
            else (t * 0.804, t * 2.196)
        ):
            if num == 26:
                order(f, x, -0.336, 5.079, 7.412)
            else:
                f.b(x, -0.114, 5.094, 0.29, 0.263, 7.412, STONE)
    f.b(w - 0.112, -0.087, 0.221, 0.107, 0.121, H - 0.461, IRON)


def returning(f, w, no, outer):
    n = 5 if outer else 4
    t = w / n
    for j in range(n):
        x = t * (j + 0.5)
        if j == 1 and not outer:
            door(f, x, no, 1.955, INK)
            for u in (-1, 1):
                order(f, x + u * 1.179, -1.412, 0.318, 3.659, False)
            f.b(x, -0.964, 3.973, 3.352, 2.006, 0.381, STONE)
        else:
            archway(f, x, j, blind=j > 1)
        for a, h in ((5.348, 2.826), (9.568, 2.228), (14.023, 1.697)):
            sash(f, x, a, 1.326, h, j, blind=j != 1 and (outer or no == 11))


def shell(row, axis, h, key):
    # The new façade has a shallow build-up. The rear keeps the original
    # survey outline, basement steps in the plan and party walls.
    uid, rings, *_ = row
    q = mesh.poly(rings)
    mesh.prism(q, 0.011, h, STOCK, key, 19)
    local = loop(axis, rings[0])
    v = min(y for x, y in local)
    a, b = sorted([x for x, y in local if y < v + 1.69])[
        :: len([x for x, y in local if y < v + 1.69]) - 1
    ]
    world = axis.at(a, v, 0, key - axis.k)
    # Roof planes over the main rooms; a narrow flat valley stays behind the parapet.
    ridge = min(h + 1.851, 19.641) if h < 18 else h + 1.074
    frame = axis.outline(
        [
            (a + 0.144, v + 0.31),
            (b - 0.144, v + 0.31),
            (b - 0.144, v + 13.5),
            (a + 0.144, v + 13.5),
        ]
    )
    for side, back in ((0.296, 5.997), (6.053, 13.552)):
        strip = world.outline([(0, side), (b - a, side), (b - a, back), (0, back)])
        for part in mesh.pieces(q.intersection(frame).intersection(strip)):

            def slope(x, y, side=side, back=back):
                t = ((y - world.y) * world.c - (x - world.x) * world.s - side) / (
                    back - side
                )
                return x, y, h + 0.042 + (ridge - h) * (t if side < 1 else 1 - t)

            mesh.cap(
                [[slope(x, y) for x, y in list(part.exterior.coords)[:-1]]], LEAD, key
            )
    # Party stacks and grouped clay chimney pots.
    width = b - a
    for i in range(max(1, round(width / 8.39))):
        x = 0.642 + i * width / max(1, round(width / 8.39))
        g = world.at(x, 6.051)
        if not q.covers(sh.Point(g.x, g.y)):
            continue
        high = ridge + 0.652 + 0.207 * ((uid + i) % 3)
        g.b(0, 0, h, 0.721, 1.447, high - h, SOOT)
        g.b(0, 0, high - 0.177, 0.86, 1.586, 0.254, RED)
        for k in (-1, 0, 1):
            xx, yy, _ = g.p(0, 0.466 * k, 0)
            mesh.shaft(xx, yy, high + 0.075, 0.427, 0.137, RUBY, g.k, 6)
    return world, width


def rear(rows):
    # Dress exposed walls only, never bury a wall of windows in a neighbour.
    district_shapes = [mesh.poly(row[1]) for row in rows.values()]
    union = sh.union_all(district_shapes)
    for uid, row in rows.items():
        p = orient(mesh.poly(row[1]))
        for j, (a, b) in enumerate(pairwise(p.exterior.coords)):
            g, t = elevation(a, b, 60546)
            if t < 3.997:
                continue
            x, y, _ = g.p(t / 2, -0.756, 0)
            toward = g.s * (F.x - x) - g.c * (F.y - y)
            if toward > 29 or union.contains(sh.Point(x, y)):
                continue
            if (
                uid in SOUTH
                and t >= 12.2
                and abs(g.s * F.s + g.c * F.c) > 0.992
                and min(q[0] for q in loop(F, [a, b])) < 54
            ):
                returning(g, t, 33 if loop(F, [a])[0][1] < 0 else 40, True)
                continue
            if (
                uid in (420411267, 420411279)
                and 5 < t < 8
                and max(q[0] for q in loop(F, [a, b])) > -45
                and abs(g.s * F.s + g.c * F.c) > 0.97
            ):
                returning(g, t, 11 if uid == 420411267 else 19, False)
                continue
            n = round(t / 3.076)
            g.b(t / 2, -0.068, 12.511, t, 0.16, 0.143, STONE)
            for u in range(n):
                x = (u + 0.5) * t / n
                if union.covers(sh.Point(g.p(x, -0.631, 0)[:2])):
                    continue
                for z, h in [(1.26, 2.29), (5.22, 2.59), (9.62, 1.99), (14.21, 1.296)]:
                    g.wall(x, -0.027, z, 1.113, h, GLASS)
                    g.wall(x, -0.049, z + 0.51 * h, 1.133, 0.061, CREAM)
                    g.wall(x, -0.046, z, 0.047, h, CREAM)
                    g.wall(x, -0.082, z - 0.095, 1.314, 0.11, STONE)


def blockwork(rows):
    for j, uid in enumerate(EAST):
        f, w = shell(rows[uid], F, 17.32, 60531 + j % 4)
        if j >= 8:
            town(f.at(0, -0.087), w, 1 + j, 17.32)
    e = F.at(-32.594, 49.394)
    adam_front(e, 69.463, True)
    e = F.at(-37.22, 50.221)
    e.b(2.318, 0.421, 0.112, 4.636, 0.852, 17.208, STONE)
    entablature(e, 4.636, 17.32)
    area(e, 4.636, 1.98, [])
    for x in [1.18, 3.414]:
        archway(e, x, 2)
        for z, h in [(5.26, 2.931), (9.637, 2.08), (14.29, 1.419)]:
            sash(e, x, z, 1.177, h, 11)
    for j, uid in enumerate(NORTH):
        h = 20.217 if j == 2 else 17.142
        f, w = shell(rows[uid], F.at(0, 0, pi / 2), h, 60535 + j % 4)
        g = f.at(0, -0.086)
        if j == 2:
            g.b(w / 2, 0.49, 0.092, w, 0.985, h - 0.092, CREAM)
        town(g, w, 11 + j + (j >= 3), h, north=True)
    for j, uid in enumerate(WEST):
        f, w = shell(rows[uid], F.at(0, 0, pi), 16.923, 60539 + j % 4)
        offset = 0.173 if j in (0, 5, 6, 7, 12) else 0.059
        g = f.at(0, -offset)
        g.b(w / 2, 0.392, 0.031, w, 0.784, 16.892, CREAM)
        town(g, w, 20 + j, 16.923, west=True)
    f, w = shell(rows[SOUTH[0]], F.at(0, 0, -pi / 2), 17.71, 60543)
    adam_front(f.at(0, -0.039), w, False)
    rear(rows)


def promenade(db, rows):
    # Three arms are a pedestrian street shared with bicycles. The northern
    # carriageway, cycle access, garden paths and existing tactile work stay.
    from squares import source

    garden = next(mesh.poly(r[1]) for r in source()["parks"] if r[0] == 8382251)
    route = [
        (-39.7, -35.7),
        (-35.4, -36.9),
        (-34.5, -37.2),
        (34.4, -38.3),
        (37.8, -37.4),
        (41.3, -34.8),
        (43.4, -31.6),
        (44.4, -28.5),
        (44, 0.9),
        (43.8, 30.3),
        (42.2, 34.2),
        (40, 37.6),
        (36.8, 40.5),
        (32.3, 41.9),
        (-35, 42.4),
        (-39.3, 39.5),
    ]
    line = sh.LineString([F.p(*p, 0)[:2] for p in route])
    region = F.outline(
        [
            (-39.63, -43.535),
            (42.12, -43.535),
            (51.44, -34.173),
            (51.44, 34.52),
            (38.88, 48.18),
            (-38.82, 48.18),
        ]
    )
    veh = sh.union_all(
        [
            sh.LineString(p).buffer(w + 0.48, join_style="mitre")
            for _, _, w, _, p in db["roads"]
            if sh.LineString(p).distance(garden) < 29
        ]
    )
    space = region.difference(veh.union(garden.buffer(0.127)))
    asphalt = line.buffer(2.48, join_style="round", quad_segs=4).intersection(space)
    kerb = asphalt.buffer(0.234, quad_segs=2).difference(asphalt).intersection(space)
    for geom, z, m in [
        (asphalt, 0.232, 104),
        (kerb, 0.247, KERB),
        (space.difference(asphalt.union(kerb)), 0.235, PAVE),
    ]:
        for part in mesh.pieces(sh.set_precision(geom.simplify(0.009), 0.003)):
            mesh.cap(mesh.plan(part, z), m, 60547)
    # Low access bollards on the pedestrian side of the two cycle connections.
    f = F.at(0, 0, index=17)
    for x, y in [(38.2, -35.58), (43.82, -40.33), (36.89, 37.25), (42.574, 34.58)]:
        p, q, _ = f.p(x, y, 0)
        for z, w, h, m in (
            (0.196, 0.114, 0.188, IRON),
            (0.38, 0.083, 0.647, INK),
            (1.024, 0.105, 0.057, CREAM),
            (1.079, 0.087, 0.085, STEEL),
        ):
            mesh.shaft(p, q, z, h, w, m, f.k, 9)
    for x, y in [
        (-27.1, 45.68),
        (25.291, 45.19),
        (48.127, 16.41),
        (47.93, -20.08),
        (28.191, -41.06),
        (-20.94, -40.98),
    ]:
        lamp(f, x, y)


def run():
    db = json.loads((mesh.root / "Model/north.json").read_bytes())
    rows = {r[0]: r for r in db["plots"] if r[0] in EXCLUDE}
    assert len(rows) == len(EXCLUDE) == 32
    # The inherited rear outline of Adam House clips the side of the mews
    # and its turning end. Pull only that edge inside the surveyed curb.
    mews = sh.union_all(
        [
            sh.LineString(p).buffer(w + 0.459, join_style="mitre")
            for i, n, w, l, p in db["roads"]
            if i in (4816639, 241718925, 294658106, 294658108)
        ]
    )
    r = rows[EAST[0]]
    trimmed = mesh.poly(r[1]).difference(mews)
    assert trimmed.geom_type == "Polygon" and trimmed.area > mesh.poly(r[1]).area * 0.9
    rows[EAST[0]] = [r[0], [list(trimmed.exterior.coords)[:-1]], *r[2:]]
    blockwork(rows)
    promenade(db, rows)
