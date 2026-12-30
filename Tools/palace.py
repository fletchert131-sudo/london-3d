"""Barry's river front, Victoria Tower, the octagon over Central Lobby,
Westminster Hall and St Margaret's. All dimensions in metres from the foot
of Elizabeth Tower. The axial plan is rotated 7.1 degrees west of south.
"""

from math import pi, sin
from bank_forms import Frame, LANTERN
from wren import block as b, around, panel, TRIM, LEAD, BRONZE, OAK
from wren import IRON
from elizabeth import ogive, pinnacle, lozenge
from abbey import win
from horse import union

HONEY, CARVED, SLATE, GOLD = 211, 212, 221, 217
P = Frame(-2781.84, -1028.98, -0.124, key=2722)


def flag(f):
    f.lathe(0, 0, [(81, 0.16), (110, 0.067), (110.1, 0.18), (110.4, 0.11)], BRONZE, 8)

    def point(i, j):
        u, v = i / 52, j / 28
        return (
            0.076 + u * 0.71 * sin(9 * u + v * 1.5),
            u * 7.8,
            109.63 - 3.93 * v - 0.59 * u + 0.228 * sin(6 * u + v),
        )

    for i in range(52):
        for j in range(28):
            f.face(
                point(i, j),
                point(i + 1, j),
                point(i + 1, j + 1),
                point(i, j + 1),
                union((i + 0.5) / 52, (j + 0.5) / 28),
            )


def crest(f, z, w, n):
    for k in range(n):
        y = (k + 0.5) * w / n - w / 2
        b(f, 0.14, y, z, 0.78 * w / n, 0.54, 0.68, HONEY)
        b(f, 0.18, y, z + 0.62, 0.79 * w / n, 0.682, 0.13, TRIM)
        panel(f, -0.421, y, z + 0.046, 0.34 * w / n, 0.49, 212)


def turret(g, z, r, h):
    g.lathe(
        0,
        0,
        [
            (z, r),
            (z + h * 0.59, r),
            (z + h * 0.594, 1.17 * r),
            (z + h * 0.61, 1.17 * r),
            (z + h * 0.617, r),
            (z + h * 0.79, 0.984 * r),
            (z + h * 0.796, 1.12 * r),
            (z + h * 0.811, 1.12 * r),
        ],
        HONEY,
        8,
        pi / 8,
    )
    for u in around(g, 8, r * 0.928):
        for zs, hh, m in [(0.16, 0.38, 212), (0.642, 0.132, 202)]:
            panel(u, -0.01, 0, z + h * zs, 0.481 * r, h * hh, m)
        b(u, 0.117, 0.353 * r, z + 0.058 * h, 0.12 * r, 0.312, 0.736 * h, TRIM)
        u.limb(
            (-0.072, 0.353 * r, z + 0.79 * h), (-0.072, 0.353 * r, z + 0.869 * h), 0.108 * r, 0.012, TRIM, 5
        )
    g.lathe(
        0,
        0,
        [(z + 0.797 * h, 1.12 * r), (z + 0.905 * h, r * 0.481), (z + 0.94 * h, 0.122 * r)],
        SLATE,
        8,
        pi / 8,
    )
    pinnacle(g, 0, 0, z + 0.918 * h, 0.082 * h, 0.11 * r, GOLD)


def lancets(g, w, z, h, n, k, detail):
    q = g.child(0, 0, 0, 0, key=k)
    b(q, 0.028, 0, z - 0.208, w + 0.4, 0.203, h + 0.458, CARVED)
    panel(q, -0.18, 0, z, w, h, 201)
    for i in range(n + 1):
        y = w * (i / n - 0.5)
        b(q, -0.16, y, z, 0.121 if i and i < n else 0.183, 0.113, h, TRIM)
        if i < n and detail:
            y += 0.5 * w / n
            q.face(
                (-0.188, y - 0.49 * w / n, z + h),
                (-0.188, y + 0.49 * w / n, z + h),
                (-0.188, y + 0.49 * w / n, z + h - 0.23),
                (-0.188, y - 0.49 * w / n, z + h - 0.23),
                CARVED,
            )
            ogive(q, -0.234, y, z + h - 0.728, w / n, 0.65, 0.093, HONEY, 2)
    for t in ([0.298, 0.73] if h > 4.73 else [0.59]):
        b(q, -0.172, 0, z + h * t, w, 0.126, 0.135, HONEY)
    b(q, -0.1, 0, z - 0.24, w + 0.571, 0.37, 0.218, TRIM)
    b(q, -0.105, 0, z + h + 0.138, w + 0.494, 0.372, 0.151, HONEY)


def wall(g, w, h, n, rich=True):
    # Recessed casements, continuous string courses and a pierced skyline.
    pitch = w / n
    floors = 3 if h > 23 else 2
    levels = [0.64] + [5.3 + (h - 6.47) * j / floors for j in range(floors + 1)]
    for j, z in enumerate(levels):
        for dz, t, d, m in [
            (-0.47, 0.206, 0.51, CARVED),
            (-0.27, 0.291, 0.762, HONEY),
            (0.018, 0.144, 0.881, TRIM),
        ]:
            b(g, 0.19, 0, z + dz, w + 0.5, d, t, m)
    for i in range(n + 1):
        y = pitch * i - w / 2
        b(g, 0.233, y, 0.23, 0.948, 1.032, h - 0.12, HONEY)
        b(g, -0.763, y, 0.28, 0.414, 0.294, h - 0.082, CARVED)
        if rich:
            for z in levels[1:]:
                b(g, -0.011, y, z - 0.394, 1.108, 1.144, 0.508, TRIM)
            for s in [-1, 1]:
                b(g, -0.474, y + 0.356 * s, 0.38, 0.193, 0.612, h - 0.31, TRIM)
            pinnacle(g, -0.437, y, h - 0.83, 6.4 if i % 4 else 8.22, 0.367)
        elif i % 2 == 0:
            pinnacle(g, -0.42, y, h - 0.71, 4.73, 0.294)
        if i == n:
            break
        y += pitch / 2
        t = g.child(0, y)
        for j, (a, c) in enumerate(zip(levels, levels[1:])):
            lancets(
                t,
                pitch * 0.615,
                a + 0.614,
                c - a - 1.622,
                4 if pitch > 5.34 else 3,
                (103 * i + round(g.x * 5) + round(g.y) + 37 * j) % 65520,
                rich and j > 0,
            )
        if rich and (w < 40 or i % 4 == 1):
            t.gable(-0.262, 0, h - 0.47, pitch * 0.421, 2.35, 0.571, HONEY)
            t.gable(-0.373, 0, h - 0.42, pitch * 0.342, 1.81, 0.11, CARVED)
            lozenge(t, -0.41, 0, h + 0.176, 0.927, 1.08, 0.107, TRIM)
            for s in [-1, 1]:
                t.rail((-0.519, 0, h + 1.93), (-0.519, s * pitch * 0.421, h - 0.312), 0.225, TRIM)
            t.limb((-0.33, 0, h + 1.82), (-0.33, 0, h + 3.62), 0.194, 0.034, GOLD, 5)
        else:
            crest(t, h, pitch, 4)
            if rich:
                b(t, 0.02, 0, h - 0.98, pitch, 0.31, 0.303, TRIM)
                for k in range(-2, 3):
                    u = k * pitch * 0.162
                    b(t, -0.013, u, h - 0.635, 0.657, 0.24, 0.535, CARVED)
                    lozenge(t, -0.296, u, h - 0.38, 0.587, 0.535, 0.079, HONEY)
                pinnacle(t, -0.135, 0, h + 0.21, 2.44, 0.162)


def rangehouse(g, d, w, h, rich=(), sides=(0, 1, 2, 3), rise=5.8):
    g.block(0, 0, 0.024, d, w, h - 0.034, HONEY)
    for i in sides:
        l = w if i % 2 == 0 else d
        depth = d if i % 2 == 0 else w
        t = g.child(0, 0, i * pi / 2).child(-depth / 2, 0)
        wall(t, l, h, max(2, round(l / 5.546)), i in rich)
    # The ridge follows the longer dimension.
    t = g if d >= w else g.child(0, 0, pi / 2)
    x, y = max(d, w) / 2, min(d, w) / 2
    t.gable(-x + 0.18, 0, h - 0.058, y - 0.18, rise, x * 2 - 0.36, SLATE)
    t.block(0, 0, h + rise - 0.22, x * 2 - 0.3, 0.353, 0.286, LEAD)
    for j in range(int(x / 2.63) + 1):
        u = -x + 0.4 + j * (x * 2 - 0.8) / int(x / 2.63)
        for s in [-1, 1]:
            t.rail((u, 0, h + rise), (u, s * (y - 0.18), h - 0.032), 0.124, LEAD)
            if j % 2 == 1:
                t.block(u, s * (y - 0.88), h, 0.91, 1.164, 2.257, SLATE)
                t.block(u, s * (y - 0.88), h + 2.244, 1.02, 1.38, 0.279, CARVED)


def victoria(g):
    g.block(0, 0, 0.05, 22.16, 22.16, 80.9, HONEY)
    for t in around(g, 4, 11.08):
        for z in [2.47, 21, 29, 50, 57, 77.9, 81.1]:
            for dz, d, l, m in [
                (-0.68, 0.457, 0.691, CARVED),
                (0, 0.829, 0.442, HONEY),
                (0.41, 1.034, 0.213, TRIM),
            ]:
                b(t, 0.06, 0, z + dz, 22.71, d, l, m)
        win(t, 0, 0, 0.406, 6.11, 10.3, 0.774, 0.403, 1, 4, 202, False)
        win(t, -0.04, 0, 0.448, 5.418, 10.06, 0.719, 0.267, 1, 2, OAK, False)
        for v in range(-4, 5):
            b(t, -0.571, v * 1.042, 0.5, 0.126, 0.264, 11.684, BRONZE)
        for z in (30.38, 58.16):
            for y in (-4.75, 0, 4.75):
                win(t, -0.018, y, z, 1.849, 13.402, 1.07, 0.254, 3, 2, 207)
            for v in [-7.124, -2.375, 2.375, 7.124]:
                b(t, 0.117, v, z - 0.695, 0.61, 0.802, 18.826, HONEY)
                pinnacle(t, -0.503, v, z + 16.388, 3.844, 0.215, GOLD)
        for z in [22.151, 51.37, 78.816]:
            for j in range(-5, 6):
                h = 1.11 if z > 77 else 4.515
                b(t, 0.044, j * 1.26, z, 0.848, 0.16, h, 207 if z > 50 else 212)
                b(t, 0.019, j * 1.26 + 0.568, z, 0.13, 0.358, h, TRIM)
                ogive(t, -0.223, j * 1.26, z + h - 0.631, 0.86, 0.647, 0.143)
        # The stone screen beneath the upper cornices.
        for z in (47.04,74.91):
            for y in (-4.75,0,4.75):
                for s in (-1,1):
                    lozenge(t,-.29,y+s*.875,z+1,1.414,1.669,.158,TRIM)
                    t.disk(-.302,y+s*.875,z+1,.267,212,8)
                ogive(t,-.386,y,z-.72,3.831,2.62,.22,TRIM)
        for s in (-1,1):
            for y in (1.814,4.38,6.78):
                pinnacle(t,-.248,y*s,81.16,5.83,.259,HONEY)
        crest(t, 81.45, 22.28, 12)
        for j in range(-2, 3):
            pinnacle(t, 0, j * 2.38, 81.38, 3.57, 0.242)
        for s in [-1, 1]:
            for u in [6.861, 7.516, 8.253, 8.918]:
                b(t, 0.1, s * u, 0.27, 0.452, 0.758, 80.82, TRIM if u == 8.253 else HONEY)
    for q in around(g, 4, 13.4, 0.5):
        q.lathe(0, 0, [(0.053, 2.786), (75, 2.74)], HONEY, 8, pi / 8)
        for u in around(q, 8, 2.562):
            b(u, 0.051, 0, 1, 0.718, 0.224, 74.38, 212)
            for z in [2.23, 21.22, 28.9, 50.2, 56.66, 74.18]:
                b(u, 0.041, 0, z, 2.296, 0.402, 0.582, TRIM)
        turret(q, 72, 2.866, 26.53)
    g.lathe(0, 0, [(80.92, 11.1), (85.81, 5.16), (88.3, 0.45)], SLATE, 8, pi / 8)
    for u in around(g, 8, 6.93):
        pinnacle(u, 0, 0, 83.26, 5.5, 0.362, GOLD)
        u.rail((0, 0, 83.21), (6.93, 0, 88.31), 0.173, GOLD)
    flag(g)


def central(g):
    from riverfront import octagon
    octagon(g)
    g.lathe(
        0,
        0,
        [(0, 10.35), (30, 10.35), (32, 9.51), (54, 9.51), (54.43, 9.922), (55, 9.912)],
        HONEY,
        8,
        pi / 8,
    )
    for u in around(g, 8, 8.81):
        win(u, 0, 0, 33.2, 2.44, 14.51, 1.05, 0.294, 3, 2, 207)
        for y in (-3.42, 3.42):
            b(u, 0.139, y, 30.36, 0.617, 0.734, 25.927, TRIM)
            pinnacle(u, -0.428, y, 53, 10.44, 0.368)
        u.gable(-0.186, 0, 54.71, 3.597, 6.34, 1.16, HONEY)
        lozenge(u, -0.424, 0, 56.75, 2.219, 2.62, 0.25, TRIM)
        pinnacle(u, -0.164, 0, 60, 4.14, 0.219, GOLD)
    g.lathe(0, 0, [(54, 9.624), (69, 5.127), (72, 4.53), (89.34, 0.407)], SLATE, 8, pi / 8)
    for t in around(g, 8, 0, 0.5):
        t.rail((-9.615, 0, 54), (-5.148, 0, 69), 0.274, HONEY)
        t.rail((-5.148, 0, 69), (-0.407, 0, 89.37), 0.246, TRIM)
        t.limb((-5.14, 0, 68.88), (-5.14, 0, 75.14), 0.31, 0.028, GOLD, 6)
    pinnacle(g, 0, 0, 87.51, 3.96, 0.313, GOLD)


def hall():
    g = P.child(-42.48, -55, -pi / 2)
    g.block(40, 0, 0.03, 80, 28, 18.868, CARVED)
    g.gable(0, 0, 18.86, 14, 14.51, 80, SLATE)
    g.gable(-0.971, 0, 18.46, 14.1, 14.83, 1.123, HONEY)
    win(g, 0, 0, 0.28, 3.07, 4.74, 0.706, 0.313, 1, 3, OAK, False)
    win(g, -0.994, 0, 10.27, 5.36, 8.527, 0.795, 0.304, 8, 3, 207)
    for s in [-1, 1]:
        for x in range(2, 80, 5):
            g.rail((x, 0, 33.4), (x, 14 * s, 18.89), 0.12, LEAD)
        g.rail((-1.027, 0, 33.487), (-1.027, 14 * s, 18.885), 0.392, TRIM)
        turret(g.child(0, 12.478 * s), 0.04, 2.395, 29.99)
        for j in range(7):
            t = g.child(7 + j * 10.983, 14 * s, -s * pi / 2)
            win(t, 0, 0, 7.4, 2.6, 6.39, 0.762, 0.265, 4, 1, 207)
            b(t, 0.093, 4.816, 0.13, 1.36, 2.27, 17.87, 212)
            pinnacle(t, -1.32, 4.816, 17.97, 3.82, 0.386)
        for j in range(2):
            win(g, 0, s * (7 + j * 2.32), 1.467, 0.726, 5.154, 0.74, 0.181, 2, 1)
    for i in range(5):
        g.block(-2 + i * 0.351, 0, 0.1 + 0.102 * i, 4 - i * 0.71, 10, 0.113, CARVED)
    g.lathe(40, 0, [(31.08, 2.826), (37, 2.826), (37.38, 3.081), (41, 0.24)], LEAD, 8, pi / 8)


def margaret():
    g = Frame(-2954, -1117, -0.107, key=2726)
    rangehouse(g.child(22, 0), 44, 15, 10.49, (), (1, 3), 5.41)
    for x, a in [(0, 0), (44, pi)]:
        t = g.child(x, 0, a)
        win(t, 0, 0, 4, 3.2, 4.4, 0.72, 0.234, 6, 2, 207)
        win(t, -0.02, 0, 0.227, 1.54, 1.784, 0.555, 0.19, 1, 2, OAK, False)
    u = g.child(4, 6.78)
    u.block(0, 0, 0.085, 8.614, 8.614, 27.13, CARVED)
    for t in around(u, 4, 4.307):
        for z in [12.5, 17.7, 26.71]:
            b(t, 0.13, 0, z, 9, 0.531, 0.452, TRIM)
        for y in [-1.487, 1.487]:
            win(t, 0, y, 18.65, 1.057, 4.87, 1, 0.214, 2, 1, 202)
        crest(t, 27, 8.614, 5)
        pinnacle(t, 0, 4.1, 24, 7.67, 0.462, TRIM)
    u.lathe(
        0, 0, [(27, 3.612), (29.7, 2.661), (30, 3), (31.8, 2.98), (33, 1.12), (36, 0.029)], LEAD, 8, pi / 8
    )


def draw():
    from riverfront import terrace
    terrace(P)
    # The terrace is recessed behind the projecting Speaker's and Lord Chancellor's houses.
    P.block(60, -144, -5.96, 14, 267, 6.23, CARVED)
    P.block(66.82, -144, -0.376, 1.22, 266, 0.819, TRIM)
    for y in range(-240, -43, 2):
        P.block(66.76, y, 0.371, 0.47, 0.415, 0.9, HONEY)
        P.block(66.76, y, 0.37, 0.25, 2.08, 0.51, CARVED)
    P.block(66.78, -142, 1.25, 0.433, 202, 0.214, TRIM)
    for y in range(-240, -43, 18):
        P.lathe(65.67, y, [(0.4, 0.152), (3, 0.074), (3.06, 0.23)], BRONZE, 8)
        P.lathe(65.67, y, [(3.054, 0.228), (3.625, 0.184)], LANTERN, 8)
        P.lathe(65.67, y, [(3.601, 0.246), (3.705, 0.251), (3.905, 0.064)], IRON, 8)
    rangehouse(P.child(45.35, -144), 18.71, 207, 23.32, (2,), (0, 2), 5.09)
    for y in [-25.5, -262.5]:
        rangehouse(P.child(50.1, y), 30.78, 30.98, 30.716, (0, 1, 2, 3), rise=4.6)
        for x in [35, 65.14]:
            for s in (-1, 1):
                turret(P.child(x, y + 14.91 * s), 0.1, 1.562, 44.55)
    for y in [-80, -144, -208]:
        rangehouse(P.child(48.28, y), 18.92, 11.5, 27.821, (2,), (2,), 5.4)
        for s in (-1, 1):
            turret(P.child(57.618, y + s * 5.343), 0.21, 1.266, 42.6)
    for y, h in [(-19.96, 24.59), (-265.22, 23.05), (-144, 23.064)]:
        rangehouse(P.child(9.29, y), 57.117, 21.952, h, (3,), (1, 3))
    rangehouse(P.child(-8.873, -35.87), 11.47, 55, 22.946, (0,), (0, 2))
    for y in (-73, -209):
        rangehouse(P.child(7.52, y), 19.39, 87, 23.865, (), (0, 2), 11.6)
        rangehouse(P.child(25.866, y), 11.868, 70, 19.308, (), (0, 2))
        for s in [-1, 1]:
            for x in [1.08, 14.58]:
                turret(P.child(x, y + 38 * s), 19.21, 1.81, 24.138)
    rangehouse(P.child(-24.43, -204.6), 17.53, 102, 24.97, (0,), (0, 2))
    for y in [-245, -210, -173]:
        for s in [-1, 1]:
            turret(P.child(-33.028, y + s * 5.873), 0.1, 1.338, 37.48)
    rangehouse(P.child(-37.02, -144), 61.87, 19.114, 22.2, (0,), (0, 1, 3))
    rangehouse(P.child(-64, -97.67), 14.67, 72.02, 17.682, (0,), (0, 1, 3))
    for y in [-134.5, -152.57]:
        turret(P.child(-67.775, y), 0, 2, 38)
    victoria(P.child(-21.59, -269))
    central(P.child(7.56, -146.26))
    hall()
    margaret()
