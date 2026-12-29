"""St Paul's, built round the crossing of way 369161987. Heights above the
west steps from Table 1B of the City of London's St Paul's Heights Study.
Secondary details and sculptural groups are interpreted from the elevations.
"""

from math import pi, tau, sin, cos
from bank_forms import Frame, LANTERN
from wren import (
    ASH,
    TRIM,
    SHADE,
    LEAD,
    EDGE,
    GILT,
    IRON,
    PANE,
    OAK,
    BRONZE,
    MARBLE,
    around,
    bezel,
    block,
    clock,
    cornice,
    fan,
    figure,
    order,
    pediment,
    railings,
    panel,
)

crossing = Frame(-959, 426, 0.106, key=2010)


def gallery(f, r, z, h, count):
    for i in range(count):
        a = tau * i / count
        x, y = r * cos(a), r * sin(a)
        if i % 5 == 0:
            f.block(x, y, z, 0.474, 0.481, h, TRIM, a)
        else:
            f.lathe(x, y, [(z, 0.119), (z + h * 0.236, 0.146), (z + h * 0.619, 0.08), (z + h, 0.124)], ASH, 6)
        b = tau * (i + 1) / count
        f.rail((x, y, z + h), (r * cos(b), r * sin(b), z + h), 0.281, TRIM)


def dome():
    f = crossing.child(0, 0, key=2011)
    f.lathe(
        0,
        0,
        [
            (30, 21.655),
            (33.21, 21.655),
            (34.03, 21.96),
            (35.95, 21.8),
            (36.0, 21.39),
            (36.72, 20.816),
            (39.79, 20.825),
            (40.18, 21.095),
            (40.84, 21.22),
            (41.12, 21.741),
            (41.58, 21.748),
            (42.0, 21.001),
        ],
        ASH,
        80,
    )
    f.lathe(
        0,
        0,
        [
            (41.91, 16.8),
            (53.47, 16.8),
            (53.51, 20.11),
            (53.96, 20.44),
            (54.24, 20.231),
            (55.172, 20.325),
            (55.607, 20.893),
            (56.035, 20.918),
            (56.193, 20.542),
        ],
        TRIM,
        96,
    )
    for j, g in enumerate(around(f, 32, 19.02, 0.5)):
        order(g, 0, 0, 42.0, 11.56, 0.827, 16, True)
        if j % 4 == 0:
            g.block(1.15, 0, 41.98, 4.041, 2.782, 11.568, ASH)
            for s in [-1, 1]:
                block(g, -0.884, 0.988 * s, 43.79, 0.154, 0.166, 7.92, TRIM)
    for j, g in enumerate(around(f, 32, 16.542)):
        fan(g, -0.29, 0, 43.344, 1.018, 6.113, 0.23, PANE if j % 2 else SHADE, 3 if j % 2 else 0)
        cornice(g, -0.19, 0, 50.857, 2.422, 0.514)
    # The Stone Gallery runs around the foot of the attic.
    gallery(f, 20.277, 56.115, 1.285, 230)
    f.lathe(
        0,
        0,
        [
            (55.97, 16.814),
            (57.67, 16.81),
            (57.968, 16.946),
            (62.005, 16.976),
            (62.332, 17.282),
            (63.734, 17.342),
            (64.132, 17.664),
            (64.919, 17.607),
            (65.5, 17.193),
        ],
        ASH,
        96,
    )
    for j, g in enumerate(around(f, 32, 16.94)):
        block(g, -0.09, 0, 58.071, 1.68, 0.169, 3.196, TRIM)
        block(g, -0.259, 0, 58.31, 1.293, 0.028, 2.694, PANE if j % 2 else SHADE)
        block(g, -0.26, 0, 61.193, 1.914, 0.33, 0.191, TRIM)
        block(g, -0.02, 1.626, 57.77, 0.561, 0.257, 4.467, TRIM)
        for z in [57.797, 61.844]:
            block(g, -0.148, 1.626, z, 0.731, 0.341, 0.31, TRIM)

    # The dome swells from a vertical spring. Meridional rolls run to the lantern.
    def profile(i):
        a = i / 40 * 1.401
        return 65.5 + 19.37 * sin(a), 17.187 * cos(a)

    f.lathe(0, 0, [profile(j) for j in range(41)], LEAD, 192)
    for j, g in enumerate(around(f, 64)):
        for i in range(40):
            z, r = profile(i)
            h, u = profile(i + 1)
            g.rail((-r, 0, z), (-u, 0, h), 0.112 if j % 2 else 0.205, EDGE)
    for i in [7, 15, 23, 32]:
        z, r = profile(i)
        f.lathe(0, 0, [(z - 0.045, r + 0.068), (z + 0.045, r + 0.052)], EDGE, 96)
    f.lathe(
        0,
        0,
        [
            (83.661, 5.66),
            (84.283, 5.976),
            (84.628, 6.178),
            (84.879, 5.811),
            (85.834, 5.614),
            (86.06, 5.804),
            (86.37, 5.067),
            (87.4, 4.651),
            (87.828, 4.558),
        ],
        LEAD,
        56,
    )
    gallery(f, 5.141, 86.325, 1.08, 72)
    f = f.child(0, 0, key=2012)
    f.lathe(0, 0, [(86.1, 3.776), (88.9, 3.73), (89.126, 3.88), (89.34, 3.307)], ASH, 24)
    for g in around(f, 8, 2.929, 0.5):
        g.block(0.14, 0, 89.1, 0.97, 0.834, 6.25, ASH)
        for y in [-0.51, 0.51]:
            order(g, -0.242, y, 89.155, 6.26, 0.246, 10)
    f.lathe(
        0,
        0,
        [
            (95.36, 3.492),
            (95.88, 3.884),
            (96.51, 3.613),
            (96.95, 3.18),
            (98.137, 2.972),
            (99.591, 2.346),
            (100.622, 1.224),
            (100.961, 1.031),
            (101.215, 1.381),
            (101.849, 0.661),
            (102.317, 0.299),
        ],
        LEAD,
        32,
    )
    for g in around(f, 8):
        g.rail((-3.246, 0, 96.812), (-2.953, 0, 98.2), 0.193, GILT)
        g.rail((-2.953, 0, 98.2), (-1.29, 0, 100.602), 0.172, GILT)
    f.ball(0, 0, 103.136, 1.083, 1.083, 1.174, GILT, 20, 11)
    f.block(0, 0, 104.121, 0.457, 0.479, 7.479, GILT)
    # The long arm reads east and west from the two approaches.
    f.block(0, 0, 108.953, 0.482, 4.868, 0.501, GILT)
    f.ball(0, 0, 109.19, 0.409, 0.424, 0.431, GILT)


def parapet(g, w):
    cornice(g, 0, 0, 29.2, w, 1.267, True)
    block(g, 0.096, 0, 30.454, w + 0.51, 0.793, 1.046, TRIM)
    block(g, 0.09, 0, 31.495, w + 0.28, 0.479, 0.341, SHADE)
    n = max(4, round(w / 0.681))
    for i in range(n):
        y = w * ((i + 0.5) / n - 0.5)
        if i % 6 == 0:
            block(g, 0.141, y, 31.733, 0.734, 0.653, 2.073, TRIM)
        else:
            g.lathe(-0.17, y, [(31.757, 0.156), (32.253, 0.231), (33.016, 0.113), (33.579, 0.188)], TRIM, 6)
    block(g, 0.183, 0, 33.53, w, 0.714, 0.37, TRIM)


def pier(g, y, width=1.11):
    for z, h in [(1.83, 13.674), (17.17, 12.046)]:
        block(g, 0.083, y, z, width, 0.509, h, TRIM)
        for dz, d, w in [
            (0, 0.681, 1.33),
            (0.537, 0.77, 1.201),
            (h - 1.339, 0.547, 1.062),
            (h - 0.804, 0.741, 1.297),
            (h - 0.371, 0.866, 1.446),
        ]:
            block(g, 0.091, y, z + dz, width * w, d, 0.412, TRIM)
        for j in (-1, 1):
            g.ball(-0.556, y + j * 0.534, z + h - 0.617, 0.241, 0.241, 0.234, TRIM, 6, 3)


def side(g, w, count):
    block(g, 0.102, 0, 0.071, w + 0.316, 0.789, 1.527, SHADE)
    block(g, 0.055, 0, 1.585, w + 0.3, 0.858, 0.335, TRIM)
    cornice(g, 0, 0, 15.438, w, 1.396)
    block(g, 0.037, 0, 16.813, w, 0.382, 0.371, ASH)
    pitch = w / count
    for j in range(count):
        a = g.child(0, (j + 0.5 - count * 0.5) * pitch)
        for u in [-1, 1]:
            pier(a, u * (pitch * 0.5 - 0.814), 0.874)
        fan(a, 0, 0, 3.314, 1.713, 8.741, 0.293, PANE, 6)
        for z in [3.05, 11.947, 13.893]:
            block(a, 0, 0, z, 4.391, 0.314, 0.22, TRIM)
        block(a, 0, 0, 19.622, 3.877, 0.31, 6.817, TRIM)
        panel(a, -0.318, 0, 19.95, 3.101, 6.164, SHADE)
        block(a, -0.321, 0, 20.169, 2.762, 0.032, 5.716, ASH)
        for s in [-1, 1]:
            block(a, 0, s * 1.902, 19.03, 0.34, 0.551, 7.23, TRIM)
            a.ball(-0.549, s * 1.838, 19.35, 0.249, 0.297, 0.403, TRIM, 6, 3)
        cornice(a, -0.121, 0, 26.04, 4.493, 0.641)
        if j % 2:
            a.gable(-0.391, 0, 26.617, 2.387, 0.917, 0.508, TRIM)
        else:
            for i in range(12):
                v = (i - 6) / 6
                u = v + 0.16667
                a.rail(
                    (-0.427, v * 2.066, 27.37 - v * v * 0.718),
                    (-0.427, u * 2.066, 27.37 - u * u * 0.718),
                    0.227,
                    TRIM,
                )
        a.ball(-0.302, 0, 18.768, 0.314, 0.59, 0.637, TRIM, 8, 4)
    parapet(g, w)


def tower(f, clockside):
    # Carry all four square faces through the clock surround and the cornice.
    # The octagon above is inset, so it cannot support the outside mouldings.
    f.block(0, 0, 0.1, 13.88, 13.88, 40.067, ASH)
    for j, g in enumerate(around(f, 4, 6.94)):
        cornice(g, 0.012, 0, 39.54, 13.88, 0.63)
        g.disk(-0.181, 0, 36.182, 2.664, SHADE, 36)
        if j == 0:
            g.disk(-0.235, 0, 36.182, 2.076, IRON, 36)
            for y in [-1.8, -1.5, -1.2, -0.9, -0.6, -0.3, 0, 0.3, 0.6, 0.9, 1.2, 1.5, 1.8]:
                reach = (2.076**2 - y * y) ** 0.5
                block(g, -0.235, y, 36.182 - reach, 0.061, 0.052, 2 * reach, EDGE)
        bezel(g, -0.262, 0, 36.182, 2.911, 0.436, TRIM, 36)
        bezel(g, -0.282, 0, 36.182, 2.64, 0.157, TRIM, 36)
        bezel(g, -0.282, 0, 36.182, 3.22, 0.168, TRIM, 36)
        if clockside and j == 0:
            clock(g.child(-0.27, 0, z=36.182), 2.73)
        for s in (-1, 1):
            g.rail((-0.321, s * 3.013, 36.72), (-0.321, s * 5.116, 32.639), 0.391, TRIM)
        if j == 0:
            for y in [-5.21, -3.776, 3.776, 5.21]:
                order(g, -0.674, y, 1.77, 13.794, 0.593, 12, True)
            for y in [-5.008, 5.008]:
                order(g, -0.587, y, 17.08, 12.127, 0.551, 12, True)
            fan(g, 0, 0, 3.48, 1.952, 7.75, 0.34, PANE, 6)
            block(g, 0, 0, 18.992, 4.584, 0.249, 7.51, TRIM)
            panel(g, -0.26, 0, 19.541, 3.686, 6.634, PANE)
            g.gable(-0.462, 0, 26.473, 2.659, 1.24, 0.53, TRIM)
            cornice(g, 0, 0, 15.38, 13.888, 1.634, True)
            cornice(g, 0, 0, 29.2, 13.773, 1.43, True)
            block(g, 0.073, 0, 30.563, 14.234, 0.898, 0.937, TRIM)
            for s in (-1, 1):
                y = s * 5.608
                block(g, 0, y, 31.43, 1.097, 0.754, 1.465, ASH)
                figure(g.child(-0.443, y, 0, 32.87), 2.977, TRIM)
    # Alternating broad and narrow openings on the two lantern stages.
    f.lathe(0, 0, [(37.584, 6.701), (39.14, 6.18), (40.131, 6.312)], ASH, 8, pi / 8)
    f.lathe(0, 0, [(39.31, 3.205), (49.89, 3.205)], IRON, 12)
    for j, g in enumerate(around(f, 4, 5.102)):
        g.block(0.441, 0, 39.373, 1.237, 6.812, 9.324, ASH)
        fan(g, -0.209, 0, 39.785, 1.49, 6.27, 0.246, IRON, 0)
        for s in [-1, 1]:
            order(g, -0.078, 2.576 * s, 39.493, 9.277, 0.457, 12, True)
            order(g, 1.121, 3.962 * s, 39.493, 9.194, 0.474, 12)
            g.rail((-1.34, s * 2.611, 39.336), (-0.203, s * 2.611, 42.411), 0.499, TRIM)
        cornice(g, -0.159, 0, 48.67, 6.291, 1.01)
        g.gable(-0.441, 0, 49.56, 3.49, 1.724, 0.733, TRIM)
    f.lathe(
        0,
        0,
        [(48.63, 5.795), (49.708, 5.944), (50.87, 4.935), (51.264, 4.539), (51.437, 4.867)],
        ASH,
        16,
        pi / 8,
    )
    f.lathe(0, 0, [(50.3, 2.944), (56.781, 2.502)], SHADE, 16)
    for g in around(f, 8, 3.213):
        for y in [-0.39, 0.39]:
            order(g, 0, y, 51.391, 5.273, 0.251, 9)
        fan(g, 0.394, 0, 51.941, 0.479, 3.093, 0.085, IRON, 0)
        for i in range(11):
            a = i / 11
            b = (i + 1) / 11
            g.rail(
                (-2.081 * (1 - a) ** 3, 0, 51.33 + 4.493 * a),
                (-2.081 * (1 - b) ** 3, 0, 51.33 + 4.493 * b),
                0.433,
                TRIM,
            )
        bezel(g.child(-1.814, 0, pi / 2, 51.955), 0, 0, 0, 0.461, 0.171, TRIM, 12)
    f.lathe(
        0,
        0,
        [
            (56.586, 3.751),
            (57.141, 3.978),
            (57.474, 3.335),
            (58.132, 2.902),
            (58.789, 2.471),
            (59.707, 2.276),
            (60.497, 2.125),
            (61.367, 1.424),
            (61.693, 0.998),
            (62.072, 1.087),
            (62.386, 0.556),
        ],
        LEAD,
        32,
    )
    for g in around(f, 8):
        g.rail((-3.312, 0, 57.483), (-2.433, 0, 58.688), 0.141, EDGE)
        g.rail((-2.433, 0, 58.688), (-2.02, 0, 60.738), 0.141, EDGE)
        g.rail((-2.02, 0, 60.738), (-1.039, 0, 61.618), 0.141, EDGE)
    # Gold pineapples distinguish the west towers from the cross on the dome.
    f.ball(0, 0, 63.308, 0.688, 0.688, 1.097, GILT, 16, 10)
    for g in around(f, 9):
        g.limb((-0.235, 0, 63.875), (-0.544, 0, 64.962), 0.204, 0.033, GILT, 6)
        for j in range(4):
            g.ball(-0.645, 0, 62.851 + j * 0.271, 0.102, 0.124, 0.121, GILT, 5, 3)
    f.lathe(0, 0, [(64.043, 0.307), (65.246, 0.047)], GILT, 9)


def front():
    f = crossing.child(-85.84, 0, key=2013)
    # The steps meet the western edge of the portico.
    for j in range(18):
        f.block(-11.734 + 0.615 * j, 0, 0.083 + 0.102 * j, 2.513, 34.33 - 0.104 * j, 0.103, SHADE)
        for s in [-1, 1]:
            f.block(-11.734 + 0.615 * j, s * (17.18 - 0.051 * j), 0.123, 1.177, 0.924, 0.526 + 0.102 * j, ASH)
    f.block(4.146, 0, 0.112, 10.892, 32.787, 1.856, SHADE)
    f.block(17.929, 0, 0.07, 26.186, 33.27, 31.401, SHADE)
    for j in [-1, 0, 1]:
        g = f.child(4.841, j * 9.625)
        r = 1.883 if j else 2.286
        fan(g, 0, 0, 1.925, r, 8.037, 0.38, OAK, 0)
        for k in range(4):
            for i in [-1, 1]:
                block(g, -0.031, i * r * 0.491, 2.263 + 1.824 * k, r * 0.81, 0.131, 1.653, BRONZE)
                block(g, -0.167, i * r * 0.491, 2.391 + 1.824 * k, r * 0.681, 0.051, 1.418, OAK)
        cornice(g, -0.205, 0, 12.267, r * 2 + 0.905, 0.718)
        fan(g, 0, 0, 18.833, 1.714, 6.382, 0.212, PANE, 5)
        for i in [-1, 1]:
            block(g, 0.02, i * 3.021, 1.92, 1.111, 0.457, 13.24, TRIM)
            g.block(-0.67, i * 2.306, 5.95, 0.343, 0.28, 0.589, LANTERN)
    for j in range(-2, 3):
        f.block(2.373, j * 6.052, 15.371, 5.628, 0.231, 0.246, SHADE)
        f.block(2.396, j * 6.052, 29.056, 4.244, 0.261, 0.253, SHADE)
    # Six lower and four upper pairs, the deep central intercolumniation faces Ludgate Hill.
    for s in [-1, 1]:
        for y in [3.081, 9.13, 14.455]:
            for delta in [-1.146, 1.146]:
                order(f, 0, (y + delta) * s, 1.963, 13.446, 0.812, 16, True)
        for y in (3.884, 10.46):
            for delta in (-1.061, 1.061):
                order(f, 0.571, (y + delta) * s, 17.273, 11.902, 0.688, 16, True)
        for y in [14.021, 16.078]:
            order(f, 3.73, s * y, 17.121, 12.159, 0.564, 11, True)
        figure(f.child(-0.299, s * 14.368, 0, 17.26), 2.483, MARBLE)
        f.block(3.411, s * 16.321, 17.104, 3.571, 1.143, 13.261, ASH)
    for z, w, x, h in [(15.372, 34.22, -1.117, 1.944), (29.108, 26.012, -0.383, 1.884)]:
        block(f, 6.151, 0, z, w, 6.152 - x, h, ASH)
        cornice(f, x, 0, z + 0.405, w, 1.431, True)
        for k in [-1, 1]:
            block(f, x, k * (w * 0.5 - 0.11), z, 0.396, 0.372, 1.873, TRIM)
    pediment(f, -0.433, 31.026, 26.46, 6.413, 6.262)
    for j in range(-8, 9):
        h = 0.703 + (8 - abs(j)) * 0.386 + 0.277 * cos(j * 4.12)
        figure(f.child(-0.72 - 0.134 * cos(j * 1.62), j * 1.343, 0.467 * sin(j * 1.47), 31.079), h, MARBLE)
        if abs(j) < 6:
            f.limb(
                (-0.71, j * 1.343, 31.2),
                (-0.845, j * 1.343 + 0.971, 31.721 + h * 0.442),
                0.233,
                0.142,
                TRIM,
                6,
            )
            f.ball(-0.898, j * 1.343 + 0.661, 31.43 + 0.246 * cos(j), 0.273, 0.492, 0.329, ASH, 6, 4)
    for y, z in [(0, 37.63), (-12.501, 31.97), (12.501, 31.97)]:
        f.block(0.028, y, z, 0.961, 0.952, 0.537, TRIM)
        figure(f.child(0.024, y, 0, z + 0.476), 3.451, TRIM)


def transept(g):
    # Semicircular portico below a rectangular attic and the projecting pediment.
    g.block(6.177, 0, 0.083, 12.35, 37.225, 31.43, ASH)
    side(g.child(0, -13.466), 10.38, 1)
    side(g.child(0, 13.466), 10.38, 1)
    for s in [-1, 1]:
        side(g.child(5.847, s * 18.612, -s * pi / 2), 11.744, 1)
    for j in range(14):
        g.lathe(
            0.314,
            0,
            [(0.104 + j * 0.128, 12.274 - j * 0.236), (0.234 + j * 0.128, 12.274 - j * 0.236)],
            SHADE,
            48,
        )
    for j in range(6):
        a = (j - 2.5) * 0.554
        order(g, -7.684 * cos(a), 7.684 * sin(a), 1.889, 13.44, 0.701, 14, True)
    g.lathe(
        0,
        0,
        [(15.28, 8.528), (15.813, 8.723), (16.581, 8.644), (17.082, 9.117), (17.394, 9.146), (17.811, 8.74)],
        TRIM,
        64,
    )
    fan(g, 0, 0, 1.871, 2.337, 8.603, 0.343, OAK, 0)
    for x in [-6.91, -5.302, 5.302, 6.91]:
        order(g, -0.466, x, 17.792, 11.583, 0.639, 12, True)
    fan(g, 0, 0, 19.127, 2.263, 5.611, 0.311, PANE, 6)
    cornice(g, -0.374, 0, 29.147, 17.611, 1.24, True)
    pediment(g, -0.924, 30.364, 18.76, 4.549, 5.424)
    for j in range(-5, 6):
        figure(g.child(-1.11, 1.403 * j, 0.11 * j, 30.55), 3.042 - abs(j) * 0.442, MARBLE)
    figure(g.child(-0.57, 0, 0, 35.12), 2.457, TRIM)


def precinct():
    # Forecourt and a stepped plinth under the Queen Anne group.
    f = crossing.child(-105.226, 0, key=2014)
    for z, r, h in [
        (0.197, 4.3, 0.124),
        (0.317, 3.981, 0.155),
        (0.47, 3.581, 0.157),
        (0.623, 3.089, 0.167),
        (0.789, 2.461, 0.52),
    ]:
        f.lathe(0, 0, [(z, r), (z + h, r)], SHADE, 32)
    for s in [-1, 1]:
        f.block(0, s * 1.295, 1.188, 2.03, 2.13, 1.148, TRIM)
        f.block(s * 1.294, 0, 1.188, 2.144, 1.936, 1.148, TRIM)
    f.lathe(
        0,
        0,
        [
            (1.09, 1.563),
            (1.56, 1.739),
            (1.85, 1.33),
            (4.243, 1.101),
            (4.421, 1.342),
            (4.614, 1.331),
            (4.832, 1.114),
        ],
        ASH,
        12,
    )
    figure(f.child(0, 0, 0, 4.783), 3.635, MARBLE)
    f.limb((-0.414, -0.532, 6.466), (-0.881, -0.934, 8.108), 0.051, 0.05, GILT)
    for g in around(f, 4, 1.88, 0.5):
        figure(g.child(0, 0, 0, 1.092), 2.077, MARBLE)
    for g in around(f, 16, 4.898, 0.5):
        railings(g, 0, 0, 0.169, 1.957, 0.879)
    # St Augustine, Watling Street. The surviving campanile marks the view from the east.
    g = Frame(-858.093, 446.03, 0.115, key=2015)
    g.block(0, 0, 0.066, 7.35, 7.253, 22.17, ASH)
    for a in around(g, 4, 3.681):
        cornice(a, 0, 0, 20.74, 7.397, 0.879)
        fan(a, 0, 0, 15.34, 1.027, 3.254, 0.132, IRON, 1, True)
        a.disk(-0.072, 0, 11.84, 1.476, SHADE)
        bezel(a, -0.155, 0, 11.84, 1.506, 0.187, TRIM)
        a.block(0, 2.933, 21.541, 1.012, 0.94, 2.201, TRIM)
        a.lathe(0, 2.933, [(23.674, 0.56), (25.434, 0.061)], TRIM, 8)
    g.lathe(
        0,
        0,
        [
            (22.083, 3.472),
            (23.338, 2.902),
            (24.833, 2.421),
            (25.448, 2.562),
            (30.652, 2.026),
            (30.974, 2.988),
            (31.91, 2.083),
            (34.821, 1.003),
            (41.341, 0.091),
        ],
        LEAD,
        8,
    )
    for a in around(g, 8, 2.21):
        order(a, 0, 0, 25.312, 5.191, 0.187, 7)
    g.ball(0, 0, 41.592, 0.371, 0.372, 0.391, GILT)


def draw():
    f = crossing
    f.block(-3.269, 0, 0.032, 132.2, 37.394, 30.974, ASH)
    f.block(0, 0, 0.042, 51.196, 50.773, 31.498, ASH)
    # Gabled lead roofs join behind the parapets.
    f.gable(-78.63, 0, 30.942, 17.202, 5.056, 141.16, LEAD)
    f.child(0, -35.801, pi / 2).gable(0, 0, 31.08, 17.881, 4.753, 71.673, LEAD)
    for s in [-1, 1]:
        g = f.child(-77.38, s * 20.536, key=2016 if s < 0 else 2017)
        tower(g, s < 0)
        f.block(-62.107, s * 21.203, 0.111, 17.163, 11.821, 30.949, ASH)
        for x, y, w, n in [
            (-69.312, 27.361, 29.291, 3),
            (-39.566, 18.697, 27.931, 3),
            (43.876, 18.697, 36.64, 4),
            (0, 25.403, 51.344, 5),
        ]:
            side(f.child(x, s * y, -s * pi / 2), w, n)
        side(f.child(-53.554, s * 22.881, pi), 8.456, 1)
        side(f.child(62.813, s * 13.639, pi), 10.434, 1)
        transept(f.child(0, s * 36.803, -s * pi / 2, key=2018))
    # Close the eastern verge behind the choir pediment.
    g = f.child(62.703, 0, pi)
    pediment(g, -0.194, 31.04, 37.631, 5.071, 1.122)
    g.block(2.578, 0, 30.924, 5.4, 36.926, 0.235, ASH)
    for s in [-1, 1]:
        g.block(0.238, s * 17.856, 31.123, 1.491, 1.342, 2.392, ASH)
        figure(g.child(0.238, s * 17.856, 0, 33.504), 2.582, TRIM)
    g.lathe(
        0,
        0,
        [
            (0.12, 9.394),
            (1.671, 9.516),
            (2.092, 9.128),
            (29.012, 9.128),
            (29.302, 9.722),
            (30.901, 9.771),
            (31.565, 9.432),
        ],
        ASH,
        48,
    )
    for j in range(-2, 3):
        a = j * pi / 5
        b = g.child(-8.976 * cos(a), -8.976 * sin(a), a)
        fan(b, -0.212, 0, 3.13, 1.477, 8.842, 0.237)
        fan(b, -0.212, 0, 19.214, 1.328, 5.155, 0.221)
        for y in [-2.17, 2.17]:
            pier(b, y, 0.719)
    # Join the coping around the high shoulders to the transepts.
    for s in [-1, 1]:
        f.block(0, s * 23.982, 30.902, 51.18, 8.29, 0.642, ASH)
        f.block(0, s * 29.836, 30.943, 36.194, 9.41, 0.351, ASH)
        f.block(-68.9, s * 22.74, 30.775, 29.842, 9.184, 0.677, ASH)
    front()
    dome()
    precinct()
