"""Civic buildings and the smaller details that meet the ceremonial streets."""

from math import pi, sin, cos, atan2, hypot
from bank_forms import Frame, ENAMEL, LANTERN
from wren import TRIM, GILT, IRON, block as b, cornice, fan, order, railings
from aldwych import hip, grid, sash, stack, tunnel
from lettering import letters
from fleet import face
from route import station, mall
from trees import plane
from bank_street import lamp
from palace import P, wall
from procession import boxphone
from shapely.geometry import Point, Polygon


def downing():
    f = Frame(-2986.83, -737, pi / 2 - 0.018, key=2910)
    # The Georgian terrace and short return, seen above the gate from Whitehall.
    for m, start, end, h, x in [
        (10, -13.93, 16.49, 13.21, 0),
        (11, 16.5, 29.89, 12.97, 0.2),
        (12, 29.89, 48, 12.32, -1.93),
        (9, -48, -29, 12.35, -7),
    ]:
        w = end - start
        g = f.child(x, (start + end) / 2)
        g.block(8, 0, 0.14, 16, w, h, 200)
        hip(g, 1.24, 14.92, -w / 2, w / 2, h, 2.13, 2.542)
        for i in range(int(w // 6)):
            stack(g, 3.75, w / 2 - 2.85 - i * 6, h, 3.04, 1.43, 200)
        for z in [0.631, 4.364, 8.52, h - 0.533]:
            b(g, 0.01, 0, z, w, 0.167, 0.137, 212)
        cornice(g, 0.1, 0, h - 0.5, w, 0.52)
        n = round(w / 3.089)
        for j in range(n):
            y = w * ((j + 0.5) / n - 0.5)
            for l, z in enumerate([1.23, 5.224, 9.122]):
                if m == 10 and not l and abs(g.p(0, y)[0] - f.x) < 2.1:
                    continue
                s = g.child(0, y, key=2950 + m * 60 + j * 7 + l)
                a = [2.39, 2.36, 1.928][l]
                b(s, 0.036, 0, z - 0.094, 1.681, 0.191, a + 0.206, ENAMEL)
                b(s, -0.162, 0, z, 1.421, 0.036, a, 201)
                for t in [-1, 1]:
                    b(s, -0.201, 0.239 * t, z, 0.041, 0.044, a, ENAMEL)
                for k in range(1, 6):
                    b(s, -0.199, 0, z + a * k / 6, 1.453, 0.044, 0.05 if k != 3 else 0.081, ENAMEL)
                b(s, -0.039, 0, z - 0.192, 1.897, 0.35, 0.12, TRIM)
        for a in [pi / 2, -pi / 2]:
            grid(g.child(8, -w / 2 if a > 0 else w / 2, a), 15, 4, [(1.18, 2.23), (5.2, 2.34), (9.2, 1.99)])
    f.block(25, 4, 0, 20, 26, 13.12, 200)
    for k in range(3):
        f.block(-0.444 - 0.213 * (2 - k), 0, 0.242 + 0.129 * k, 1.20 + 0.424 * (2 - k), 2.984, 0.13, 212)
    fan(f, -0.18, 0, 0.591, 0.853, 2.402, 0.169, 207, 8)
    for s in [-1, 1]:
        b(f, -0.16, s * 0.98, 0.595, 0.281, 0.351, 2.411, ENAMEL)
        b(f, -0.15, s * 0.978, 2.944, 0.521, 0.419, 0.161, TRIM)
        railings(f, -1.83, 6.99 * s, 0.269, 10.35, 1.284, 0.154)
        f.lathe(
            -1.83,
            1.823 * s,
            [(0.251, 0.097), (1.656, 0.073), (1.694, 0.093), (1.845, 0.052), (1.916, 0.068), (2.045, 0.03)],
            IRON,
            10,
        )
        f.rail((-1.83, s * 1.823, 1.719), (-0.382, s * 1.23, 2.093), 0.062, IRON)
    b(f, -0.312, 0, 0.581, 1.741, 0.16, 2.415, 205)
    for y in [-0.401, 0.401]:
        for z, h in [(0.743, 0.54), (1.43, 0.729), (2.273, 0.577)]:
            b(f, -0.473, y, z, 0.638, 0.045, h, IRON)
            b(f, -0.519, y, z + 0.052, 0.559, 0.015, h - 0.112, 205)
    letters(f, "10", -0.565, 0, 2.538, 0.299, 0.217, ENAMEL, weight=0.122, serif=True)
    f.ball(-0.582, 0, 2.116, 0.069, 0.061, 0.079, 208, 15, 7)
    f.disk(-0.597, 0, 2.012, 0.039, 208, 20)
    from wren import bezel

    bezel(f, -0.653, 0, 2.051, 0.069, 0.017, 217, 22)
    for s in [-1, 1]:
        f.ball(-0.627, s * 0.038, 2.163, 0.019, 0.024, 0.029, 208, 8, 4)
    f.ball(-0.612, 0, 1.41, 0.052, 0.048, 0.05, 217, 16, 8)
    b(f, -0.539, 0, 1.099, 0.688, 0.052, 0.165, 217)
    b(f, -0.592, 0, 1.16, 0.561, 0.02, 0.043, IRON)
    f.block(-0.552, 0, 4.166, 0.951, 1.382, 0.117, IRON)
    f.rail((-0.2, 0, 4.612), (-1, 0, 4.218), 0.073, IRON)
    f.lathe(-0.876, 0, [(3.706, 0.092), (4.04, 0.169)], LANTERN, 6)
    f.lathe(-0.876, 0, [(4.025, 0.186), (4.065, 0.187), (4.193, 0.066)], IRON, 6)
    for i in range(6):
        a = i * pi / 3
        f.rail(
            (-0.876 + 0.097 * cos(a), 0.097 * sin(a), 3.702),
            (-0.876 + 0.172 * cos(a), 0.172 * sin(a), 4.051),
            0.018,
            IRON,
        )
    f.lathe(-0.876, 0, [(3.626, 0.05), (3.667, 0.063), (3.711, 0.118)], IRON, 8)
    gate = Frame(-2907.38, -753.92, pi, key=2929)
    for y in [-8.19, -4.12, 4.12, 8.19]:
        gate.block(0, y, 0.16, 0.576, 0.542, 3.57, IRON)
        gate.ball(0, y, 3.857, 0.17, 0.17, 0.218, 217)
    railings(gate, 0, 0, 0.2, 16.45, 3.322, 0.162)
    gate.block(-0.25, -5.89, 1.474, 0.133, 2.918, 0.586, ENAMEL)
    letters(gate, "DOWNING STREET", -0.333, -5.89, 1.663, 2.658, 0.244, IRON, weight=0.117)
    for y in [-6.31, 6.31]:
        lamp(gate, 0, y)


def portcullis():
    g = Frame(-2801.84, -958.94, -0.039, key=2930)
    # Gridded stone piers, recessed shops and the distinctive ranks of exhaust cowls.
    g.block(0, 0, 0.1, 67.839, 46.48, 20.741, 207)
    for i in range(4):
        t = g.child(0, 0, i * pi / 2)
        d, w, n = (38, 54, 9) if not i % 2 else (27, 76, 13)
        u = t.child(-d, 0)
        u.block(2.5, 0, 4.4, 5, w, 16.98, 212)
        for y in [-w / 2, w / 2]:
            u.block(0.567, y, 0.15, 1.231, 0.991, 21.621, 212)
        for j in range(n):
            v = u.child(0, w * ((j + 0.5) / n - 0.5), key=2969 + j)
            b(v, 0.745, -w / (2 * n), 0.114, 0.743, 1.412, 22.16, 198)
            b(v, 0.92, -w / (2 * n), 4.188, 1.581, 1.871, 0.781, 212)
            for k in range(4):
                z = 5.139 + 4.041 * k
                r = v.child(0, 0, key=2930 + j + k * 29)
                b(r, 0.02, 0, z, 4.823, 0.106, 3.3, 201)
                for y in (-1.61, 0, 1.61):
                    b(r, -0.085, y, z, 0.096, 0.201, 3.322, 205)
                b(r, 0, 0, z + 2.48, 4.86, 0.277, 0.155, 208)
                b(r, 0.151, 0, z - 0.365, 5.927, 0.568, 0.333, 212)
            if j % 2 == 0:
                v.block(0.087, 0, 4.128, 0.4, 5.683, 0.114, LANTERN)
                v.block(2.941, 0, 21.26, 4.61, 2.841, 9.394, 202)
                for z in (24, 25.3, 26.6, 27.9, 29.2, 30.5):
                    v.block(2.941, 0, z, 4.967, 3.091, 0.334, 204)
                v.block(2.941, 0, 30.733, 5.198, 3.311, 0.293, 205)
            v.rail((-0.23, 0, 20.9), (8, 0, 29.21), 0.32, 205)
        u.block(0, 0, 20.998, 1.422, w + 0.53, 0.592, 205)
        u.block(0.275, 0, 4.44, 1.37, w + 0.76, 0.413, 198)
    hip(g, -38, 38, -27, 27, 21.37, 7.891, 8.34, 204)
    g.block(0, 0, 29, 41.72, 27.05, 1.095, 207)
    for i in range(-10, 11):
        g.block(2 * i, 0, 30, 0.159, 27.01, 0.33, 202)
    # Clock Tower courtyard and screen parallel with Bridge Street.
    wall(P.child(-8.873, -8.37, -pi / 2), 11.47, 22.94, 2, True)
    wall(P.child(-19.266, -19.96, 0), 21.95, 24.59, 4, True)
    fence = Frame(-2841, -1012, -pi / 2 - 0.093)
    for k in [-1, 1]:
        railings(fence, 0, k * 25, 0.214, 39, 2.416, 0.196)
        for j in range(6):
            t = fence.child(0, k * (5.48 + j * 7.82))
            t.block(0, 0, 0.169, 1.167, 1.114, 2.989, 211)
            t.block(0, 0, 3.1, 1.36, 1.351, 0.267, TRIM)
            t.lathe(0, 0, [(3.33, 0.561), (4.215, 0.271), (4.67, 0.082)], 211, 8)
            if j == 0:
                lamp(t, 1.25, 0)
    for i in range(3):
        boxphone(Frame(-2836 + i * 1.442, -1009.29, -pi / 2))


def county():
    # Riverside semicircle and columned pediment, flanked by long mansard wings.
    g = Frame(-2432.5, -882.46, -0.129, key=2942)
    g.block(61, 0, 0.05, 54, 220, 22.516, 212)
    for s in [-1, 1]:
        g.block(17, s * 69.65, 0.12, 34, 81.31, 22.391, 198)
        hip(g, 0.01, 52, s * 69.65 - 40.64, s * 69.65 + 40.64, 22.49, 7.19, 5.641, 204)
        u = g.child(22, 110.3 * s, -s * pi / 2)
        grid(u, 44, 11, [(1.5, 2.6), (6, 3), (10.45, 2.98), (14.787, 2.27), (18.663, 2.052)], 1.755)
        for j in range(5):
            stack(g, 8, s * (33 + j * 17.25), 27.12, 4.964, 1.846)
    for k in range(15):
        a = (0.5 - (k + 0.5) / 15) * pi
        x = 28.933 * cos(a)
        y = 28.933 * sin(a)
        t = g.child(x, y, a)
        t.block(4, 0, 0.1, 8.001, 7.815, 21.797, 198)
        order(t, -0.971, 0, 5.23, 15.76, 0.836, 10)
        grid(t, 6, 2, [(1.63, 2.43), (7.3, 2.23), (11.41, 2.405), (16.9, 2.315)])
        cornice(t, -0.6, 0, 20.9, 6.81, 1.19)
        t.block(1.044, 0, 21.986, 5.363, 6.61, 3.72, 212)
    for s in [-1, 1]:
        u = g.child(0, 69.651 * s)
        for j in range(19):
            t = u.child(0, (j - 9) * 4.281, key=2940 + j)
            fan(t, -0.023, 0, 0.826, 1.25, 2.732, 0.228, 201, 4)
            for z in [6, 10.31, 14.642, 18.345]:
                sash(t, 0, z, 1.874, 2.86 if z < 13 else 2.178, 0, False)
            t.block(0.92, 0, 22.497, 2.114, 2.133, 2.571, 212)
            b(t, -0.14, 0, 22.902, 1.33, 0.148, 1.798, 201)
            t.gable(-0.439, 0, 25.052, 1.21, 0.991, 2.435, 204)
        for z in [5.22, 13.691, 21.42]:
            cornice(u, 0, 0, z, 81.174, 0.839)
        for j in range(6):
            plane(*g.p(-8, s * (26 + 14.797 * j))[:2], 4019 + j * 3 + s)
    g.gable(23, 0, 22.225, 17.438, 5.53, 19.29, TRIM)
    g.gable(22.7, 0, 22.672, 14.092, 4.261, 0.31, 212)
    g.disk(22.52, 0, 24.228, 1.412, 208, 18)
    g.lathe(33, 0, [(23.187, 0.138), (41.798, 0.07)], GILT, 8)


def admiralty():
    g = station(mall, mall.project(Point(-3059, -354)))
    for j in range(-2, 3):
        u = g.child(0, j * 9.434)
        r = 2.22 if abs(j) == 2 else 3.297
        tunnel(u, -6, 6, 0, 6.12, r, 10.13, 198)
        for s in [-1, 1]:
            u.block(0, s * (4.717 + r) * 0.5, 0.17, 12, 4.717 - r, 5.95, 212)
            if s > 0:
                u.block(0, 4.718, 0.15, 12, 0.754, 10.19, 198)
            t = u.child(s * 6, 0, pi if s > 0 else 0)
            if s == 1:
                t.arch(-0.36, 0, 6.12, r, 0.456, 0.343, TRIM, 13)
            for v in [-1, 1]:
                order(t, -0.376, 4.039 * v, 0.27, 10.041, 0.51, 9)
            sash(t, 0, 14.46, 2.434, 3.352, 1)
    g.block(0, 0, 10.126, 12, 47.17, 9.223, 198)
    for t in (g.child(-6, 0), g.child(6, 0, pi)):
        for z in [10.16, 13.351, 18.425]:
            cornice(t, 0, 0, z, 47.134)
        letters(
            t,
            "ANNO DECIMO EDWARDI SEPTIMI REGIS VICTORIAE REGINAE CIVES GRATISSIMI",
            -0.125,
            0,
            11.77,
            41.347,
            0.761,
            208,
            serif=True,
        )
        railings(t, -0.048, 0, 19.396, 47.39, 1.04, 0.264)
    for s in [-1, 1]:
        v = g.child(-1.769, s * 35.174, -s * 0.157)
        v.block(0, 0, 0.03, 21.18, 23.57, 21.763, 198)
        hip(v, -10.589, 10.589, -11.78, 11.78, 21.78, 4.748, 3.058)
        for i in [0, 1, 2, 3]:
            u = v.child(0, 0, i * pi / 2).child(-10.59 if i % 2 == 0 else -11.785, 0)
            grid(u, 21.232, 5, [(1, 3.49), (6.13, 3.5), (11.45, 3.411), (16.779, 2.874)], 1.881)
            cornice(u, 0, 0, 20.852, 21.931)


def bridges():
    # Five Waterloo spans and the twin cable-stayed pedestrian crossings either side of the railway.
    for a, z, d, w, n in [
        ((-2280, -96), (-2136, -359), 0, 25, 5),
        ((-2614, -344), (-2339, -489), 0, 32, 6),
    ]:
        dx, dy = z[0] - a[0], z[1] - a[1]
        g = Frame(*a, atan2(dy, dx), key=2971)
        length = hypot(dx, dy)
        p = length / n
        g.block(length / 2, 0, -1.45, length + 13, w, 1.555, 212)
        for j in range(n + 1):
            g.block(j * p, 0, -6.11, 4.095, w + 2, 5.76, 212)
            for s in (-1, 1):
                t = g.child(j * p, s * w * 0.5)
                if n == 5:
                    lamp(t, 0, 0)
                    if j < n:
                        for k in range(7):
                            h = 0.71 + 1.35 * (1 - sin((k + 0.5) / 7 * pi))
                            t.block((k + 0.5) * p / 7, 0, -h, p / 7, 0.881, h, 212)
                else:
                    t.limb((0, 0, 0), (-7, 5 * s, 24), 0.657, 0.268, ENAMEL, 9)
                    for v in range(-4, 5):
                        t.rail((-7, 5 * s, 23.87), (v * 5.52, 0, 0.187), 0.112, ENAMEL)
                    if j < n:
                        t.block(p / 2, 0, -0.943, p, 5.71, 1.117, TRIM)
        for s in [-1, 1]:
            g.block(length / 2, (w / 2) * s, 0, length, 0.182, 1.026, IRON)
            g.block(length / 2, (w / 2) * s, 1.029, length, 0.287, 0.151, TRIM)
        if n == 6:
            for i in range(-5, 6):
                g.block(length / 2, i * 2.03, 0.098, length, 0.134, 0.153, IRON)


def draw():
    downing()
    portcullis()
    county()
    admiralty()
    bridges()
    face(Polygon([(-2996, -494), (-2963, -665), (-3077, -683), (-3115, -517)]), 0.075, 1)
    for j in range(12):
        plane(-3116 + j * 3.086, -514 - j * 14.71, 3890 + j)
    for j in range(15):
        u = P.child(65.867, -23.1 - j * 17.736)
        u.block(1.1, 0, -5.8, 0.722, 1.924, 5.83, 212)
        u.block(1.1, 0, -0.36, 1.2, 2.235, 0.618, TRIM)
        if j in (0, 14):
            continue
        u.block(1.29, 0, 0.15, 0.36, 17.7, 0.292, 211)
        railings(u, 1.211, 0, 0.406, 17.72, 0.84, 0.283)
