"""St Martin, St Bride, St Dunstan and the marker at Temple Bar."""

from math import pi
from bank_forms import Frame
from wren import (
    ASH,
    TRIM,
    SHADE,
    LEAD,
    IRON,
    GILT,
    PANE,
    OAK,
    BRONZE,
    around,
    block,
    clock,
    cornice,
    fan,
    order,
    figure,
    pediment,
    railings,
)
from mesh import tri
from lettering import letters


def vane(f, z, span):
    f.lathe(0, 0, [(z - 0.13, 0.129), (z + span, 0.046)], GILT, 10)
    f.ball(0, 0, z + 0.38, 0.362, 0.362, 0.395, GILT)
    f.rail((0, -0.979, z + span * 0.73), (0, 1.162, z + span * 0.73), 0.078, GILT)
    for s in [-1, 1]:
        tri(
            f.p(0, 1.361, z + span * 0.73),
            f.p(0, 0.563, z + span * 0.73 + s * 0.29),
            f.p(0, 0.612, z + span * 0.73),
            GILT,
            f.key,
        )
        tri(
            f.p(0, -0.553, z + span * 0.73),
            f.p(0, -1.363, z + span * 0.73 + s * 0.43),
            f.p(0, -1.113, z + span * 0.73),
            GILT,
            f.key,
        )


def martin():
    f = Frame(-1212.743, 450.846, pi / 2 - 0.233, key=2610)
    f.block(11.27, 0, 0.12, 22.537, 17.36, 15.53, ASH)
    f.block(11.711, 0, 15.31, 18.92, 15.622, 0.86, LEAD)
    f.gable(1.893, 0, 15.96, 7.759, 2.966, 18.967, LEAD)
    for side in (-1, 1):
        y = side * 5.936
        fan(f, 0, y, 3.344, 1.52, 6.921, 0.241)
        for u in [3.723, 8.151]:
            block(f, 0, u * side, 0.222, 0.87, 0.466, 14.34, TRIM)
            for j in range(26):
                block(f, -0.371, u * side, 0.286 + j * 0.531, 0.97, 0.134, 0.47, ASH)
        block(f, 0, y, 0.175, 5.675, 0.36, 1.712, SHADE)
        cornice(f, -0.08, y, 12.568, 5.614, 0.77)
    cornice(f, -0.274, 0, 14.67, 17.4, 0.956, True)
    f.block(3.052, 0, 0.11, 7.25, 6.79, 23.819, ASH)
    g = f.child(3.052, 0)
    for j, a in enumerate(around(g, 4, 3.629)):
        if j == 0:
            fan(a, 0, 0, 0.32, 1.331, 3.19, 0.312, OAK, 0)
            for s in (-1, 1):
                order(a, -0.415, s * 1.957, 0.243, 4.391, 0.269, 12, True)
                for y in [0.288, 0.926]:
                    for z in [0.652, 1.727, 2.778]:
                        block(a, -0.043, s * y, z, 0.488, 0.124, 0.824, BRONZE)
            cornice(a, -0.53, 0, 4.703, 5.077, 0.739, True)
            pediment(a, -0.867, 5.45, 5.273, 1.178, 0.845)
            fan(a, 0, 0, 7.591, 1.105, 3.016, 0.218)
            letters(a, "ST MARTIN LUDGATE", -0.413, 0, 13.55, 5.734, 0.336, IRON, serif=True)
        fan(a, 0.018, 0, 17.562, 1.218, 3.319, 0.246, IRON, 5, True)
        for s in (-1, 1):
            block(a, 0.296, 2.928 * s, 15.456, 0.954, 0.672, 7.68, TRIM)
        cornice(a, 0.264, 0, 22.974, 7.38, 1.185, True)
    # Lead spire with a steep lower ogee, a glazed lantern and a thin needle.
    g.lathe(
        0,
        0,
        [(23.834, 4.456), (24.62, 3.02), (25.82, 2.301), (26.732, 2.034), (27.399, 2.461)],
        LEAD,
        8,
        pi / 8,
    )
    g.lathe(0, 0, [(27.323, 1.762), (30.945, 1.762)], IRON, 8, pi / 8)
    for q in around(g, 8, 1.926):
        order(q, 0, 0.799, 27.318, 3.596, 0.154, 9)
        fan(q, 0.12, 0, 27.727, 0.464, 1.934, 0.091, PANE, 2)
    rim = [(30.687, 2.157), (31.097, 2.331), (31.452, 1.95), (33.327, 1.384), (46.63, 0.178), (47.23, 0.115)]
    g.lathe(0, 0, rim, LEAD, 8, pi / 8)
    for q in around(g, 8, 0, pi / 8):
        for (z, r), (u, v) in zip(rim, rim[1:]):
            q.rail((-r, 0, z), (-v, 0, u), 0.065, IRON)
    vane(g, 47.16, 2.18)


def bride():
    f = Frame(-1474.073, 426.615, 0.035, key=2611)
    f.block(17.75, 0, 0.1, 36.431, 20.63, 14.532, ASH)
    f.gable(-0.49, 0, 14.55, 9.12, 4.72, 36.512, LEAD)
    for s in (-1, 1):
        q = f.child(17.5, s * 10.336, -s * pi / 2)
        for i in range(-3, 4):
            fan(q, 0, i * 4.78, 3.236, 1.36, 7.411, 0.271)
        cornice(q, 0, 0, 13.92, 36.65, 1.13)
    f.block(0, 0, 0.077, 8.477, 8.777, 28.664, ASH)
    for j, q in enumerate(around(f, 4, 4.321)):
        for s in (-1, 1):
            block(q, 0.21, 3.822 * s, 12.112, 1.032, 0.574, 16.58, TRIM)
            q.lathe(
                -0.05, 3.81 * s, [(28.87, 0.493), (29.36, 0.343), (30.52, 0.172), (31.51, 0.013)], TRIM, 9
            )
        if j == 0:
            fan(q, -0.062, 0, 0.33, 1.522, 4.757, 0.316, OAK, 0)
        fan(q, -0.114, 0, 17.911, 1.462, 4.14, 0.295, IRON, 4, True)
        clock(q.child(-0.188, 0, 0, 25.771), 1.511)
        cornice(q, 0.018, 0, 27.962, 8.804, 1.277, True)
    # Receding octagons. Leave real openings between the coupled columns.
    for j, (z, h, r) in enumerate(
        [
            (29.05, 7.91, 4.212),
            (36.96, 6.91, 3.369),
            (43.87, 5.811, 2.71),
            (49.681, 4.968, 2.193),
            (54.649, 4.144, 1.681),
        ]
    ):
        f.lathe(
            0,
            0,
            [(z - 0.24, r * 1.153), (z + 0.195, r * 1.171), (z + 0.511, r * 1.069), (z + 0.561, r)],
            TRIM,
            8,
            pi / 8,
        )
        f.lathe(0, 0, [(z + 0.491, r * 0.539), (z + h - 0.251, r * 0.512)], ASH, 8, pi / 8)
        for k, a in enumerate(around(f, 8, r * 0.876)):
            w = r * 0.323
            for v in [-1, 1]:
                order(a, 0, w * v, z + 0.454, h - 1.067, 0.065 * r, 8)
            if j < 3:
                a.arch(-0.167, 0, z + h - 0.592 - w, w * 0.811, 0.134 * r, 0.372, ASH, 10)
            if j < 2:
                railings(a, -0.182, 0, z + 0.449, 1.64 * w, 0.913, 0.247)
            block(a, 0.111, 0, z + h - 0.698, 0.779 * r, 0.36, 0.538, TRIM)
        f.lathe(
            0,
            0,
            [(z + h - 0.727, r), (z + h - 0.416, 1.128 * r), (z + h + 0.019, r * 1.119)],
            TRIM,
            8,
            pi / 8,
        )
    f.lathe(
        0, 0, [(58.49, 1.813), (59.22, 1.27), (60.71, 0.967), (65.51, 0.296), (66.66, 0.117)], TRIM, 8, pi / 8
    )
    vane(f, 66.531, 2.467)


def dunstan():
    f = Frame(-1782.207, 462.776, pi / 2 + 0.294, key=2612)
    f.block(10.87, 0, 0.161, 17.833, 19.569, 17.118, SHADE)
    f.lathe(10.6, 0, [(16.92, 12.58), (21.17, 3.334)], LEAD, 8)
    f.block(0.0, 0, 0.112, 10.143, 10.137, 19.795, ASH)
    for j, g in enumerate(around(f, 4, 5.073)):
        fan(g, 0, 0, 0.296, 1.846, 4.73, 0.263, OAK, 0)
        fan(g, 0, 0, 8.461, 2.031, 6.714, 0.277, PANE, 7)
        for v in (-1, 1):
            block(g, 0.076, v * 4.287, 0.139, 1.201, 0.716, 20.224, TRIM)
            g.lathe(-0.273, v * 4.287, [(20.211, 0.813), (21.326, 0.537), (23.078, 0.064)], ASH, 6)
            g.rail((-0.455, 0, 18.345), (-0.455, v * 2.485, 15.63), 0.256, TRIM)
        cornice(g, 0.022, 0, 19.219, 10.32, 0.81)
    f.lathe(0, 0, [(19.86, 5.046), (21.522, 4.061), (32.125, 4.088), (32.78, 4.66)], ASH, 8, pi / 8)
    f.lathe(0, 0, [(32.649, 2.444), (39.53, 2.24), (40.927, 1.673)], LEAD, 8, pi / 8)
    for g in around(f, 8, 3.792):
        fan(g, 0, 0, 22.489, 1.124, 6.559, 0.202, IRON, 4, True)
        for v in (-1, 1):
            block(g, 0.104, 1.548 * v, 21.396, 0.299, 0.592, 15.64, TRIM)
            g.rail((-0.227, 1.546 * v, 35.405), (1.563, 0, 41.38), 0.353, ASH)
            g.lathe(-0.227, 1.546 * v, [(36.471, 0.311), (37.124, 0.331), (38.487, 0.038)], ASH, 6)
        g.rail((-0.242, 0, 32.633), (1.233, 0, 40.359), 0.261, TRIM)
        g.ball(1.434, 0, 40.992, 0.166, 0.242, 0.674, TRIM, 8)
        for k in range(4):
            block(g, 0.05, (k - 1.5) * 0.849, 32.63, 0.412, 0.468, 0.794, TRIM)
    # Bracket clock with a pair of striking figures and their bells.
    g = f.child(-5.268, 0)
    g.block(-1.329, 0, 10.08, 3.414, 1.867, 0.276, IRON)
    g.block(-1.543, 0, 9.957, 3.632, 0.477, 0.261, GILT)
    for s in (-1, 1):
        g.rail((0.626, 0.726 * s, 6.228), (-2.312, 0.726 * s, 8.139), 0.164, IRON)
    for s in (-1, 1):
        g.rail((0.395, 0.587 * s, 7.343), (-1.833, 0.48 * s, 10.151), 0.123, IRON)
        clock(g.child(-1.856, 0.41 * s, -s * pi / 2, 8.896), 1.084)
        figure(g.child(-1.515, 0.568 * s, s * pi / 2, 10.279), 1.419, BRONZE)
        g.rail((-1.429, 0.59 * s, 11.179), (-1.923, 0.291 * s, 12.027), 0.082, GILT)
        g.lathe(-2.031, 0.293 * s, [(11.847, 0.279), (12.092, 0.196), (12.197, 0.053)], BRONZE, 10)
        for u in (-0.638, -2.647):
            order(g, u, s * 0.759, 10.296, 2.219, 0.056, 7)
    g.limb((-1.856, -0.408, 8.896), (-1.856, 0.408, 8.896), 1.101, 1.101, IRON, 32)
    g.block(-1.608, 0, 12.423, 2.491, 1.982, 0.231, ASH)
    g.lathe(-1.608, 0, [(12.63, 1.42), (12.978, 1.074), (13.718, 0.053)], LEAD, 4, pi / 4)


def memorial():
    g = Frame(-1903.18, 416.29, 0.257, key=2613)
    for i, (z, r, h, m) in enumerate(
        [
            (0.23, 2.19, 0.23, SHADE),
            (0.46, 1.973, 0.52, TRIM),
            (0.98, 1.693, 1.19, ASH),
            (2.17, 1.924, 0.371, SHADE),
            (2.541, 1.383, 5.19, TRIM),
            (7.731, 1.72, 0.459, ASH),
            (8.19, 1.289, 0.781, ASH),
        ]
    ):
        g.block(0, 0, z, r, r, h, m)
    for a in around(g, 4, 0.69):
        block(a, 0.01, 0, 3.223, 1.006, 0.087, 3.926, BRONZE)
        figure(a.child(-0.157, 0, 0, 3.38), 3.048, SHADE)
        for v in (-1, 1):
            order(a, -0.073, 0.581 * v, 2.54, 5.14, 0.077, 8)
    # Bronze dragon above the boundary marker.
    g.ball(0, 0, 9.514, 0.493, 0.354, 0.649, BRONZE)
    for v in (-1, 1):
        for j in range(6):
            a = (0, v * 0.221, 9.696)
            b = (-0.19 + j * 0.162, v * (1.187 - j * 0.058), 10.724 - j * 0.082)
            c = (-0.19 + (j + 1) * 0.162, v * (1.187 - (j + 1) * 0.058), 10.724 - (j + 1) * 0.082)
            tri(g.p(*a), g.p(*b), g.p(*c), BRONZE, g.key)
            g.limb(a, b, 0.027, 0.037, IRON, 6)
        g.limb((0.017, v * 0.182, 9.461), (-0.372, v * 0.323, 8.972), 0.157, 0.081, BRONZE, 7)
    g.limb((-0.199, 0, 9.732), (-0.359, 0, 10.453), 0.212, 0.159, BRONZE, 7)
    g.ball(-0.541, 0, 10.418, 0.337, 0.154, 0.156, BRONZE)
    g.limb((0.203, 0, 9.226), (0.902, 0, 9.091), 0.171, 0.081, BRONZE, 7)
    g.limb((0.902, 0, 9.091), (1.114, 0, 9.688), 0.087, 0.023, BRONZE, 7)


def draw():
    martin()
    bride()
    dunstan()
    memorial()
