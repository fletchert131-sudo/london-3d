"""Cornhill churches. Distinct west towers behind the shop plots."""

from math import pi, sin, cos
from mesh import prism, pieces
from bishopsgate import elevations
from bank_forms import Frame
from wren import (
    ASH,
    TRIM,
    BRICK,
    LEAD,
    IRON,
    SHADE,
    GILT,
    PANE,
    fan,
    cornice,
    around,
    block,
    bezel,
    pediment,
    order,
)
from abbey import win
from elizabeth import ogive, lozenge

MICHAEL, PETER = 166436974, 166437431


def north(g):
    import porch

    g.block(3.2, 0, 0.087, 6.4, 6.99, 8.27, ASH)
    for s in (-1, 1):
        g.face((0, s * 3.52, 8.329), (6.6, s * 3.52, 8.329), (6.6, 0, 10.97), (0, 0, 10.97), LEAD)
    g.gable(0, 0, 8.318, 3.51, 2.63, 6.406, ASH)
    porch.porch(g)


def michael(p, h):
    prism(p, 0, h, ASH, MICHAEL, LEAD)
    f = Frame(-76.21, 365.163, 0.043, key=MICHAEL)
    f.block(0, 0, 0, 8.073, 8.073, 35.141, ASH)
    north(Frame(-77.844, 375.51, -pi / 2 + 0.047, key=MICHAEL))
    # Taper the successive stages and set the stonework proud of the sound louvres.
    for z, h0, r, m in [
        (14.34, 0.303, 8.71, SHADE),
        (14.67, 0.415, 8.993, TRIM),
        (22.43, 0.237, 8.49, TRIM),
        (23.051, 0.42, 8.713, ASH),
        (32.65, 0.447, 8.617, SHADE),
        (33.168, 0.33, 8.957, TRIM),
        (34.948, 0.27, 8.881, TRIM),
    ]:
        f.block(0, 0, z, r, r, h0, m)
    for g in around(f, 4, 4.041):
        win(g, 0, 0, 15.711, 1.924, 3.294, k=0.69, t=0.18, n=3, m=235)
        for s in (-1, 1):
            y = s * 1.51
            win(g, -0.029, y, 24.241, 1.124, 5.314, k=0.86, t=0.143, n=2, m=IRON)
            for j in range(15):
                block(g, -0.078, y, 24.417 + j * 0.324, 2.176, 0.082, 0.183, LEAD)
            for u in (3.309, 3.837):
                block(g, 0.06, u * s, 15.032, 0.318, 0.367, 18.142, TRIM)
            for z in (19.945, 28.065, 32.141):
                block(g, -0.226, 3.432 * s, z, 0.893, 0.369, 0.283, ASH)
        block(g, 0.034, 0, 23.526, 0.411, 0.336, 9.296, TRIM)
        for j in range(-3, 4):
            y = 0.92 * j
            block(g, -0.01, y, 33.651, 0.707, 0.19, 1.236, SHADE)
            lozenge(g, -0.248, y, 34.222, 0.604, 1.019, 0.089)
            block(g, -0.094, y, 35.154, 0.391, 0.328, 0.681, ASH)
            block(g, -0.172, y, 35.786, 0.513, 0.294, 0.122, TRIM)
    for s in [-1, 1]:
        for t in [-1, 1]:
            a = f.child(3.948 * s, 3.948 * t)
            a.lathe(
                0,
                0,
                [
                    (14.813, 0.623),
                    (32.213, 0.618),
                    (33.088, 0.861),
                    (33.81, 0.666),
                    (37.599, 0.636),
                    (37.818, 0.729),
                    (38.07, 0.509),
                    (39.481, 0.104),
                ],
                ASH,
                8,
                pi / 8,
            )
            for g in around(a, 4, 0.552):
                block(g, 0, 0, 33.85, 0.431, 0.122, 3.336, SHADE)
                block(g, -0.125, 0, 33.87, 0.102, 0.067, 3.553, TRIM)
                ogive(g, -0.154, 0, 37.093, 0.574, 0.47, 0.112)
            a.ball(0, 0, 39.542, 0.147, 0.147, 0.18, TRIM)
    for g, w in elevations(p, MICHAEL):
        if w > 21 and g.y < 360:
            for j in range(5):
                win(g, -0.06, (j - 2) * 4.79 - 3, 3.16, 1.54, 6.9, k=0.814, n=3)
    f.block(14.949, 0, h, 24.316, 9.663, 0.54, LEAD)
    for s in (-1, 1):
        f.face(
            (3.426, 0, h + 2.34),
            (3.426, s * 5.097, h + 0.45),
            (27.23, s * 5.097, h + 0.45),
            (27.23, 0, h + 2.34),
            221,
        )


def peter(p, h):
    prism(p, 0, h, ASH, PETER, LEAD)
    for q in pieces(p.buffer(-1.032, join_style=2)):
        prism(q, h - 0.041, h + 0.635, TRIM, PETER, 221)
    f = Frame(-17.7, 367.72, -0.186, key=PETER)
    f.block(0, 0, 0.03, 7.431, 7.431, 25.812, BRICK)
    for g in around(f, 4, 3.716):
        for z in (16.351, 18.23, 24.948, 25.36):
            block(g, 0, 0, z, 7.873, 0.338, 0.213, TRIM)
        fan(g, -0.022, 0, 19.352, 1.238, 3.349, t=0.217, blinds=True)
        for s in (-1, 1):
            for j in range(15):
                block(g, 0.123, 3.36 * s, 15.746 + j * 0.581, 0.567 + 0.238 * (j % 2), 0.266, 0.541, ASH)
        for j in range(-6, 7):
            block(g, -0.092, j * 0.532, 25.124, 0.17, 0.231, 0.289, ASH)
    # Segmented lead cap, lantern and St Peter's key.
    profile = [
        (25.654, 3.66),
        (26.061, 3.721),
        (26.681, 3.572),
        (27.41, 3.121),
        (28.066, 2.076),
        (28.469, 1.188),
        (28.69, 1.123),
        (28.842, 1.376),
        (29.079, 1.333),
        (29.324, 1.051),
    ]
    f.lathe(0, 0, profile, LEAD, 24)
    for j in range(12):
        a = j * pi / 6
        pts = [(r * cos(a), r * sin(a), z) for z, r in profile]
        for u, v in zip(pts, pts[1:]):
            f.rail(u, v, 0.085, 227)
    f.lathe(
        0,
        0,
        [
            (29.259, 1.03),
            (31.183, 1.01),
            (31.333, 1.26),
            (31.55, 1.13),
            (32.249, 0.681),
            (32.901, 0.427),
            (36.919, 0.044),
        ],
        LEAD,
        8,
        pi / 8,
    )
    for g in around(f, 8, 0.969):
        block(g, -0.009, 0, 29.408, 0.49, 0.101, 1.595, IRON)
        block(g, -0.021, 0.359, 29.372, 0.144, 0.155, 1.685, TRIM)
    f.ball(0, 0, 36.906, 0.268, 0.268, 0.308, GILT)
    f.rail((0, 0, 36.79), (0, 0, 38.16), 0.064, GILT)
    f.rail((0, -0.891, 37.816), (0, 1.27, 37.816), 0.109, GILT)
    bezel(f, 0, -0.935, 37.816, 0.381, 0.103, GILT, 16)
    for j in range(3):
        f.block(0, 0.81 + 0.235 * j, 37.495, 0.134, 0.162, 0.269 if j == 1 else 0.321, GILT)
    # The ashlar east end faces Gracechurch Street.
    g = Frame(11.925, 364.06, pi - 0.2438, key=PETER)
    for z in (0.921, 3.612, 11.237, 13.524):
        cornice(g, 0, 0, z, 15.81, 0.612)
    for s in (-1, 1):
        for a in [4.633, 6.907]:
            order(g, -0.311, s * a, 1.22, 11.966, 0.394, 12)
        fan(g, -0.218, 5.779 * s, 4.127, 0.687, 4.001, t=0.144, m=PANE)
        bezel(g, -0.214, 5.758 * s, 10.222, 0.626, 0.137, TRIM, 16)
        g.disk(-0.1, 5.758 * s, 10.222, 0.609, 235)
    fan(g, -0.172, 0, 3.962, 2.622, 5.318, t=0.311, m=235, divisions=9)
    pediment(g, -0.646, 14.024, 14.896, 3.573, 1.22)
    g.disk(-0.689, 0, 15.392, 0.89, LEAD)
    bezel(g, -0.727, 0, 15.392, 0.912, 0.146, TRIM, 24)
    for s in (-1, 1):
        for j in range(2):
            block(g, -0.354, 3.52 * s, 0.76 + j * 5.278, 0.368, 0.111, 4.889, ASH)
    g.block(13.866, 0, 15.717, 19.34, 8.042, 0.435, 221)
    for s in (-1, 1):
        g.face(
            (1.179, 0, 17.38), (1.179, s * 5.487, 15.819), (24.945, s * 5.487, 15.819), (24.945, 0, 17.38), 221
        )
