"""Kensington Church Court. The shop return spans the carriageway.

The mapped opening (way 113746556) passes through plot 113746555.
Width, 4 m signed headroom, surface and floor count are mapped. Face
profiles, room arrangement, joinery and light positions are estimates.
"""

from math import cos, pi, sin

import mesh
import shapely as sh
from stockedge import elevation, pane

PLOT = 113746555
WAY = 113746556
ROAD = [[-7430.98, -883.88], [-7421.06, -882.55]]
F, D = elevation(*ROAD, 60812)
IRON, BLACK, WHITE, STOCK, RED, KEY, BRASS = 204, 205, 222, 197, 196, 203, 208
BASE = 4.323
CROWN = 4.914
Z = 11.057
HALF = 1.483


def court():
    return [WAY, ROAD, 1.10, "unclassified", "Kensington Church Court", 0, 0, 0]


def opening():
    return sh.Polygon(
        [
            F.p(x, y, 0)[:2]
            for x, y in [(-2.18, -HALF), (D + 1, -HALF), (D + 1, HALF), (-2.18, HALF)]
        ]
    )


def shoulders():
    return sh.union_all(
        [
            sh.Polygon(
                [
                    F.p(a, b * sign, 0)[:2]
                    for a, b in [
                        (-1.12, 1.144),
                        (D + 0.48, 1.144),
                        (D + 0.48, 2.4),
                        (-1.12, 2.4),
                    ]
                ]
            )
            for sign in (-1, 1)
        ]
    )


def span(row):
    return mesh.poly(row[1]).difference(opening())


def transverse(x, y, z):
    return F.p(x, y, z)


def vault():
    # The west mouth cuts diagonally into the courtyard.
    def loft(a, b, rad, z):
        for q in range(24):
            t = pi * q / 24
            u = t + pi / 24
            mesh.quad(
                *[
                    transverse(x, cos(s) * rad, BASE + sin(s) * (CROWN - BASE) + z)
                    for x, s in ((a, t), (b, t), (b, u), (a, u))
                ],
                STOCK,
                F.k,
            )

    loft(-0.742, D + 0.025, HALF, 0.0)
    for x, sign in ((-0.765, -1), (D + 0.023, 1)):
        for q in range(24):
            a = pi * q / 24
            b = a + pi / 24
            keystone = q in (11, 12)
            for r, h, j in [(HALF, CROWN - BASE, 0.22 if keystone else 0.17)]:

                def p(t, offset, xf=x, sg=sign, radius=r, rise=h):
                    return transverse(
                        xf + sg * offset * 0.09,
                        cos(t) * (radius + offset),
                        BASE + sin(t) * (rise + offset),
                    )

                mesh.quad(
                    p(a, 0),
                    p(b, 0),
                    p(b, j),
                    p(a, j),
                    KEY if keystone or q % 4 == 0 else RED,
                    F.k,
                )
                mesh.quad(
                    p(a, j),
                    p(b, j),
                    transverse(x, cos(b) * (r + j), CROWN + 0.254),
                    transverse(x, cos(a) * (r + j), CROWN + 0.254),
                    STOCK,
                    F.k,
                )
        g = F.at(x, 0, pi * 0.5 if sign == 1 else -pi * 0.5)
        for side in (-1, 1):
            g.b(1.565 * side, 0.034, 0.045, 0.185, 0.203, BASE - 0.041, STOCK)
            g.b(1.565 * side, 0.008, 0.166, 0.233, 0.25, 0.515, IRON)
            g.b(1.565 * side, -0.028, BASE - 0.067, 0.253, 0.26, 0.109, KEY)
            for k in range(5):
                g.b(1.556 * side, -0.04, 0.773 + k * 0.211, 0.208, 0.172, 0.098, KEY)
        g.b(0, 0.011, CROWN + 0.197, 3.478, 0.226, 0.149, KEY)
        g.b(0, -0.127, CROWN + 0.344, 1.014, 0.051, 0.333, WHITE)
        g.sign("4 M", 0, -0.161, CROWN + 0.509, 0.57, 0.182, BLACK)
    for x in (1.41, 5.011, 8.747):
        F.b(x, 0, CROWN - 0.056, 0.704, 0.254, 0.064, IRON)
        F.b(x, 0, CROWN - 0.073, 0.589, 0.178, 0.024, 207)
    for side in (-1, 1):
        F.b(4.631, side * 1.455, 0.147, 10.751, 0.048, 0.462, IRON)
        for j in range(4):
            F.b(1.107 + 2.548 * j, side * 1.414, 0.492, 0.194, 0.033, 0.084, KEY)


def build(row):
    p = mesh.poly(row[1])
    for q in mesh.pieces(span(row)):
        mesh.prism(q, -0.05, CROWN + 0.186, STOCK, F.k)
    mesh.prism(p, CROWN + 0.185, Z, RED, F.k)
    vault()
    for i, side in enumerate((-1, 1)):
        f = F.at(D + 0.021 if side == 1 else -0.35, 0, pi * 0.5 * side)
        if side == -1:
            f = F.at(-0.815, 0, -pi * 0.5)
        # Narrow stepped return over the covered way.
        f.b(0, 0.358, CROWN + 0.36, 3.556, 0.815, Z - CROWN - 0.36, RED)
        f.b(0, -0.018, Z - 0.538, 3.671, 0.336, 0.138, KEY)
        f.b(0, 0.071, Z - 0.029, 3.627, 0.625, 0.093, 204)
        for j in (0, 1):
            z = CROWN + 1.044 + 2.428 * j
            for k in (-1, 1):
                g = f.at(k * 0.756, -0.066, index=12 * i + j + 2)
                pane(g, 0, z, 0.906, 1.363, WHITE, 0.5)
                g.wall(0, -0.102, z + 0.694, 0.92, 0.05, WHITE)
                g.b(0, -0.086, z - 0.083, 1.083, 0.181, 0.108, KEY)
                g.wall(0, -0.093, z + 1.38, 1.082, 0.146, KEY)
    # The top reads as pitches from the mews and from the church tower.
    for j in range(2):
        q = p.buffer(-0.262 - j * 0.314, join_style="mitre")
        for part in mesh.pieces(q):
            mesh.prism(part, Z + 0.294 * j - 0.01, Z + 0.294 * (j + 1), STOCK, F.k, 19)
    for x in (0.9, 7.58):
        F.b(x, 4.21, Z, 0.464, 1.23, 1.247, RED)
        F.b(x, 4.21, Z + 1.201, 0.613, 1.32, 0.149, KEY)
        for k in range(3):
            F.b(x, 3.833 + k * 0.399, Z + 1.34, 0.244, 0.244, 0.49, 199)


CAMERAS = [
    F.view("Kensington Church Court", (-8.25, -0.744, 1.88), (1.42, 0.018, 3.931), 59),
    F.view("Inside Church Court", (1.674, 0.023, 1.761), (D + 4, 0.03, 2.03), 64),
    F.view(
        "Back to Church Street", (D + 0.48, -0.167, 2.158), (-2.29, 0.131, 2.54), 62
    ),
]
