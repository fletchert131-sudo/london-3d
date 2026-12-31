"""The listed row at 1–8 Stockwell Terrace, from the junction to the west end."""

from math import atan2, cos, dist, pi, sin

import shapely as sh
from district import data, fill
from fulham import Frame
from mesh import cap, quad, shaft, shell, tri
from shrubs import shrub

ORDER = [
    1007068986,
    1007068985,
    1007068984,
    1007068983,
    1007068982,
    1007068981,
    1007068980,
    171299017,
]
EXCLUDE = set(ORDER)
STOCK, STONE, WHITE, IVORY, IRON, BLACK, BRASS = 197, 198, 222, 203, 204, 205, 208
CAMERAS = [
    ("Stockwell Terrace", (-2608.8, -4064.94, 2.14), (-2595.0, -4055.5, 5.23), 59),
    ("Stockwell steps", (-2595.3, -4063.56, 1.79), (-2596.23, -4055.97, 2.68), 54),
    ("Stockwell roofline", (-2574.71, -4074.33, 14.36), (-2593.21, -4056.57, 7.41), 56),
]


def bow(f, x, y, z, r, m, rim, flat=1.0):
    for i in range(18):
        a, b = i * pi / 18, (i + 1) * pi / 18

        def p(t, k):
            return f.p(x + k * cos(t), y, z + flat * k * sin(t))

        tri(p(a, r), p(b, r), f.p(x, y, z), m, f.k)
        quad(p(a, r), p(a, r + rim), p(b, r + rim), p(b, r), IVORY, f.k)


def window(f, z, w, h, bars=3, arch=False):
    # The joinery sits inside a separate projecting sash box. A slightly
    # different blind drop in each room survives the jump into evening light.
    f.wall(0, -0.011, z, w, h, 202)
    f.wall(
        0, -0.032, z + 0.046, w - 0.084, h - 0.092, (191, 201, 207, 207, 201)[f.k % 5]
    )
    if f.k % 7 < 3:
        drop = h * (0.111 + 0.044 * (f.k % 8))
        f.wall(
            0, -0.049, z + h - drop - 0.05, w - 0.091, drop, 173 if f.k % 3 else IVORY
        )
        f.wall(0, -0.052, z + h - drop - 0.05, w - 0.091, 0.019, IRON)
    for sign in (-1, 1):
        f.b(sign * (w / 2 - 0.023), -0.078, z, 0.053, 0.15, h, IVORY)
    for i in range(1, bars):
        f.wall(w * (i / bars - 0.5), -0.079, z + 0.016, 0.021, h - 0.032, WHITE)
    for t in range(5):
        g = 0.055 if t % 2 == 0 else 0.021
        f.wall(0, -0.096, z + (h - g) * t / 4, w, g, WHITE)
    f.b(0, -0.128, z - 0.084, w + 0.19, 0.274, 0.085, IVORY)
    if arch:
        bow(f, 0, -0.06, z + h, w / 2, 201, 0.064, 0.64)
        for i in range(1, bars):
            u = w * (i / bars - 0.5)
            f.wall(u, -0.089, z + h, 0.022, 0.64 * ((w / 2) ** 2 - u * u) ** 0.5, WHITE)


def hood(f, top, kind):
    for sign in (-1, 1):
        f.b(sign * 0.725, -0.099, 4.248, 0.111, 0.195, top - 4.248, IVORY)
        for j in range(3):
            f.b(
                sign * 0.718,
                -0.162,
                top - 0.264 + 0.086 * j,
                0.14 + 0.016 * j,
                0.22 + 0.039 * j,
                0.087,
                WHITE,
            )
    f.b(0, -0.151, top, 1.81, 0.32, 0.126, IVORY)
    f.b(0, -0.183, top + 0.123, 1.91, 0.395, 0.062, WHITE)
    if kind == 1:
        for s in (-1, 1):
            f.bar((s * 0.93, -0.16, top + 0.185), (0, -0.16, top + 0.511), 0.113, WHITE)
        tri(
            f.p(-0.889, -0.087, top + 0.185),
            f.p(0.889, -0.087, top + 0.185),
            f.p(0, -0.087, top + 0.491),
            IVORY,
            f.k,
        )
    if kind == 2:
        bow(f, 0, -0.174, top + 0.19, 0.854, IVORY, 0.102, 0.39)


def entrance(f, colour, number):
    for j in range(5):
        z = 0.16 + j * 0.162
        f.b(0, -1.917 + j * 0.299, z, 1.594, 0.307, 0.167, STONE)
        f.b(0, -1.933 + j * 0.299, z + 0.135, 1.63, 0.319, 0.031, IVORY)
    f.b(0, -0.276, 0.142, 1.684, 0.564, 0.833, IVORY)
    f.wall(0, -0.025, 0.97, 1.443, 2.108, 202)
    f.b(0, -0.079, 0.975, 1.095, 0.118, 2.101, colour)
    for s in (-1, 1):
        f.b(s * 0.619, -0.137, 0.972, 0.135, 0.279, 2.121, IVORY)
        for base, h in ((1.103, 0.711), (2.044, 0.87)):
            f.wall(s * 0.246, -0.152, base, 0.402, h, 202)
            f.b(s * 0.246, -0.169, base + 0.034, 0.354, 0.054, h - 0.067, colour)
        f.b(s * 0.654, -0.166, 2.992, 0.216, 0.346, 0.112, WHITE)
        f.bar((s * 0.783, -2.015, 1.248), (s * 0.783, -0.534, 2.046), 0.049, IRON)
        for j in range(5):
            f.b(s * 0.783, -1.972 + j * 0.317, 0.28 + j * 0.162, 0.032, 0.035, 1, IRON)
    f.b(0, -0.169, 1.92, 0.324, 0.078, 0.068, BRASS)
    f.b(0.371, -0.202, 1.788, 0.087, 0.125, 0.091, BRASS)
    f.b(0, -0.169, 3.073, 1.47, 0.318, 0.096, IVORY)
    bow(f, 0, -0.052, 3.17, 0.675, 207, 0.098)
    f.sign(str(number), 0, -0.225, 2.53, 0.149, 0.194, BRASS)
    for j in range(1, 6):
        a = j * pi / 6
        f.bar(
            (0, -0.093, 3.182),
            (0.666 * cos(a), -0.093, 3.17 + 0.666 * sin(a)),
            0.019,
            WHITE,
        )


def balcony(f, w):
    f.b(w / 2, -0.429, 3.979, w - 0.009, 0.877, 0.166, IVORY)
    f.b(w / 2, -0.863, 4.08, w - 0.008, 0.105, 0.073, WHITE)
    for z in (4.211, 4.896, 5.054):
        f.b(w / 2, -0.806, z, w - 0.011, 0.054, 0.046, BLACK)
    n = round(w / 0.139)
    for i in range(n):
        x = (i + 0.5) * w / n
        f.b(x, -0.806, 4.135, 0.027, 0.029, 0.926, IRON)
        f.b(x, -0.806, 4.683, 0.048, 0.048, 0.088, BLACK)
        if i % 4 == 0:
            for s in (-1, 1):
                f.bar((x, -0.806, 4.392), (x + s * 0.067, -0.806, 4.57), 0.014, IRON)
                f.bar((x, -0.806, 4.718), (x + s * 0.067, -0.806, 4.57), 0.014, IRON)
    for t in (0.08, 0.41, 0.59, 0.92):
        f.bar((w * t, -0.074, 3.587), (w * t, -0.661, 4.005), 0.049, IRON)


def gardens(f, w, door, i):
    depth = (4.12, 4.44, 4.61, 4.80, 4.83, 4.78, 4.96, 4.97)[i]
    f.b(w / 2, -depth * 0.5, -0.015, w - 0.062, depth, 0.171, 198)
    f.b(door, -depth - 0.349, 0.012, 1.368, 0.71, 0.113, STONE)
    f.b(door, -depth - 0.851, 0.014, 1.36, 0.317, 0.106, STONE)
    f.flat(door, -(depth + 1.445) * 0.5, 0.168, 1.57, depth - 1.445, 182)
    for x in (door - 0.851, door + 0.851):
        f.b(x, -depth, 0.0, 0.34, 0.338, 1.013, 197)
        f.b(x, -depth, 1.006, 0.421, 0.416, 0.114, IVORY)
        f.b(x, -depth, 1.113, 0.31, 0.31, 0.084, STONE)
    for lo, hi in ((0.18, door - 1.0), (door + 1.0, w - 0.16)):
        if hi - lo < 0.48:
            continue
        width = hi - lo
        centre = (lo + hi) / 2
        f.b(centre, -depth, 0.004, width, 0.204, 0.522, STOCK)
        f.b(centre, -depth, 0.526, width + 0.011, 0.238, 0.079, IVORY)
        f.b(centre, -depth, 1.064, width, 0.038, 0.035, IRON)
        count = max(2, round(width / 0.133))
        for j in range(count):
            f.b(
                lo + width * (j + 0.5) / count, -depth, 0.601, 0.025, 0.025, 0.562, IRON
            )
        f.flat(centre, -(depth - 0.19) * 0.5, 0.171, width, depth - 0.19, 210)
        for j in range(5):
            x = lo + (0.22 + 0.54 * ((j * 7 + i * 3) % 13) / 12) * width
            y = -depth + 0.975 + (j % 2) * 1.46
            shrub(
                f.at(0, 0, 0, j + 1),
                x,
                y,
                0.18,
                min(1.48, width * 0.63),
                1.14,
                0.623 + 0.31 * ((j + 2 * i) % 4),
            )
        if i in (0, 2, 5, 7):
            f.b(centre, -2.64, 0.188, 0.097, 0.106, 1.688, 200)
            for j in range(5):
                shrub(
                    f.at(0, 0, 0, j + 7),
                    centre + 0.473 * sin(j * 2.43),
                    -2.64 + 0.59 * cos(j * 2.43),
                    1.138 + 0.162 * j,
                    1.81,
                    1.65,
                    1.537 + 0.41 * (j % 2),
                )


def roof(f, w, left, right, idx):
    # Half-hip over the two-storey returns. The main mansards have
    # slate cheeks, pale flashings and a shallow lead flat behind.
    a, b = left, w - right
    for sign, x in ((1, a), (-1, b)):
        if sign == 1 or idx == 7:
            a0 = x + sign * 0.112
            f.bar((a0, 0.093, 9.867), (a0, 1.212, 12.087), 0.173, IVORY)
            f.b(a0, 2.351, 11.876, 0.174, 2.38, 0.194, IVORY)
            f.b(x + sign * 0.172, 3.918, 11.63, 0.389, 1.531, 1.86, STOCK)
            f.b(x + sign * 0.172, 3.918, 13.421, 0.466, 1.628, 0.128, IVORY)
            for p in range(4):
                xy = f.p(x + sign * 0.172, 3.387 + p * 0.354, 13.529)
                h = 0.58 + 0.098 * (p % 2)
                shaft(*xy, h, 0.127, 199, f.k, 8)
                shaft(*xy[:2], xy[2] + h - 0.094, 0.084, 0.145, 196, f.k, 8)
                shaft(*xy[:2], xy[2] + h - 0.011, 0.023, 0.105, 202, f.k, 8)
    for edge, offset in ((0.0, 1.0), (8.34, -1.0)):
        f.plate(
            (a, edge, 9.79),
            (b, edge, 9.79),
            (b, edge + offset * 1.215, 12.046),
            (a, edge + offset * 1.215, 12.046),
            19,
        )
    f.flat((a + b) * 0.5, 4.17, 12.046, b - a, 5.91, 19)
    for x in (a, b):
        f.plate(
            (x, 0, 9.79), (x, 8.34, 9.79), (x, 7.125, 12.046), (x, 1.215, 12.046), 200
        )
    for j in range(2):
        x = a + (j + 0.5) * (b - a) * 0.5
        f.b(x, 0.886, 10.126, 1.404, 1.456, 1.785, 203)
        window(f.at(x, 0.157, 0, 140 + j), 10.262, 1.121, 1.493, 2)
        f.b(x, 0.91, 11.876, 1.523, 1.695, 0.106, 19)


def house(rec, i):
    ring = rec[1][0]
    a, b = ring[:2]
    f = Frame(*a, atan2(b[1] - a[1], b[0] - a[0]), 56530 + i * 19)
    w = dist(a, b)
    side = 2.221
    left, right = (side if i == 0 else 0), (side if i == 7 else 0)
    # Preserve the surveyed footprint on both returns.
    bottom = [(*p, -0.04) for p in ring]
    line = [(*p, 4.071) for p in ring]
    shell(bottom, line, STONE, f.k)
    wall = [(*p, 7.283) for p in ring]
    shell(line, wall, STOCK, f.k)
    if left or right:
        cap([wall], 19, f.k)
        wall = [
            f.p(x, y, 7.283)
            for x, y in ((left, 0), (w - right, 0), (w - right, 8.38), (left, 8.38))
        ]
    eaves = [(*p[:2], 9.86) for p in wall]
    shell(wall, eaves, STOCK, f.k)
    cap([eaves], 19, f.k)
    main = w - left - right
    middle = left + main / 2
    outside = bool(left or right)
    door = (
        side / 2
        if left
        else w - side / 2
        if right
        else middle + main * (-0.25 if i % 2 else 0.25)
    )
    for j in range(2):
        x = middle + main * (j - 0.5) * 0.5
        if outside or abs(x - door) > 0.83:
            window(f.at(x, 0, 0, j + 4), 0.89, 1.337, 2.03, 3, True)
        window(f.at(x, 0, 0, j + 6), 4.233, 1.346, 2.338, 3)
        hood(f.at(x, 0), (6.535 if i in (3, 4) else 6.572), (1, 0, 0, 2, 2, 0, 0, 1)[i])
        window(f.at(x, 0, 0, j + 10), 7.634, 1.146, 1.721, 3)
    if outside:
        window(f.at(door, 0, 0, 14), 4.584, 1.19, 1.837, 3)
    entrance(f.at(door, 0), (183, 185, 184, 203, 185, 183, 185, 184)[i], 8 - i)
    balcony(f, w)
    f.b(w / 2, -0.093, 7.28, w - 0.014, 0.215, 0.156, IVORY)
    for z, depth, h in (
        (9.484, 0.154, 0.071),
        (9.613, 0.256, 0.099),
        (9.71, 0.349, 0.142),
        (9.844, 0.298, 0.096),
    ):
        f.b(
            middle,
            -depth * 0.472,
            z,
            main - 0.008,
            depth,
            h,
            WHITE if z > 9.7 else IVORY,
        )
    teeth = round(main / 0.237)
    for j in range(teeth):
        f.b(left + main * (j + 0.5) / teeth, -0.092, 9.546, 0.122, 0.192, 0.128, WHITE)
    for j in range(1, 8):
        f.wall(w / 2, -0.004, 0.22 + j * 0.444, w - 0.03, 0.012, 173)
    f.b(0.08, -0.041, 4.191, 0.069, 0.078, 5.383, 204)
    # Less ornate rear elevation onto the gardens, measured on the
    # footprint itself. Do not carry the front balcony around the corner.
    u, v = ring[2:4] if not outside else ring[2:4] if left else ring[4:6]
    back = Frame(*u, atan2(v[1] - u[1], v[0] - u[0]), f.k + 137)
    rear = dist(u, v)
    for j in range(2):
        x = (j + 0.5) * rear * 0.5
        for k, (z, h) in enumerate(((0.924, 2.006), (4.614, 1.911), (7.642, 1.622))):
            window(back.at(x, 0, 0, 8 * j + k), z, 1.207, h, 3)
    roof(f, w, left, right, i)
    gardens(f, w, door, i)


def run():
    plots = {row[0]: row for row in data()["buildings"] if row[0] in EXCLUDE}
    # Carry the paving under the stepped gate thresholds to the mapped
    # path band. Keep the lane and its narrow kerb fully exposed.
    points, half = next(r[1:3] for r in data()["roads"] if r[0] == 24100701)
    lane = sh.LineString(points).buffer(half + 0.66)
    for i, key in enumerate(ORDER):
        rec = plots[key]
        house(rec, i)
        a, b = rec[1][0][:2]
        frame = Frame(*a, atan2(b[1] - a[1], b[0] - a[0]), 56530 + i * 19)
        w = dist(a, b)
        apron = frame.outline(
            [(-0.29, -3.78), (w + 0.29, -3.78), (w + 0.54, -9.41), (-0.54, -9.41)]
        )
        key = 61000 + round(360 * (frame.a % pi) / pi)
        fill(apron.difference(lane), 0.114 + 0.001 * (i % 2), 105, key)
