"""Signal crossing and short transition at Kiln Theatre. Details reconstructed,
not a survey. Keep both open junctions and the existing studs and tactile pads.
"""

from itertools import pairwise
from math import atan2, cos, pi, sin

import numpy as np
from fulham import Frame
from kilburn import KILN
from mesh import tri
from stockedge import casting, disc

f = Frame(KILN.x, KILN.y, KILN.a, 59702)
CAMERAS = [
    f.view("Kilburn signals", (-18, -5.25, 1.83), (-10, 14.8, 2.36), 54),
    f.view("Buckley approach", (-14.1, 35.6, 2.01), (-9, 14.9, 3.53), 53),
    f.view("Kilburn lane plan", (-23, 17, 43), (-8, 17, 0.1), 63),
    f.view("Kilburn crossing", (-20.38, 21.4, 2.46), (-3, 7.91, 3.17), 57),
    f.view("Buckley forecourt", (-17.09, 50.1, 2.48), (-5.63, 31.04, 2.381), 56),
    f.view("Kilburn kerb", (-6.64, 25.3, 1.82), (-8.5, 10, 2.37), 54),
]


# The three consecutive ways run north, against the local section axis.
# Replace the first leg of the long way and both single-leg ways. Their
# remaining nodes still set the mitres and cap decisions on neighbouring roads.
NORTH, CROSSING, SOUTH = 1071976824, 1071976825, 1071976826
SIGNAL_CROSSING = (-7998.84, 3715.05)
SIGNALS = {(-7996.20, 3711.49), (-8002.03, 3719.10)}


def ends_of_approach():
    from district import data, join, normal

    ways = {
        uid: (p, w, lanes)
        for uid, p, w, _, _, lanes, _, _ in data()["roads"]
        if uid in (NORTH, CROSSING, SOUTH)
    }
    north, width, _ = ways[NORTH]
    middle, across, _ = ways[CROSSING]
    south, narrow, lanes = ways[SOUTH]
    assert width == across == 5.35 and narrow == 3.33 and lanes == 2
    assert (
        len(middle) == len(south) == 2
        and north[0] == middle[-1]
        and middle[0] == south[-1]
    )
    assert tuple(north[0]) == SIGNAL_CROSSING and tuple(south[-1]) in SIGNALS

    # At the drive the next leg keeps its original mitred end. At the
    # opposite end retain the same terminal pad and painted road style
    # as district.ribbon, including the one-ended junction height bias.
    across_north = join(normal(*north[:2]), normal(*north[1:3]))
    nx, ny = normal(*south)
    tip = south[0][0] - ny * 1.88, south[0][1] + nx * 1.88
    theta = atan2(-nx, ny) % pi
    capped = 21000 + 18000 + 1800 * lanes + round(1800 * theta / pi) % 1800

    def local(centre, direction, radius, z):
        x, y = centre
        u, v = direction
        pts = np.array(
            [(x + u * d, y + v * d, z) for d in (-radius, radius)], dtype=float
        )
        pts[:, :2] = (pts[:, :2] - [f.x, f.y]) @ np.array([[f.c, -f.s], [f.s, f.c]])
        return pts

    for m, z, extra in ((105, 0.121, 1.98), (106, 0.134, 0.233), (104, 0.1508, 0)):
        first = local(north[1], across_north, width + extra, z)
        end = local(tip, (nx, ny), narrow + extra, z + 0.00018 if m == 104 else z)
        yield m, z, extra, first, end, capped


def section(y):
    x = np.interp(
        y, [-14.525, 12.46, 16.89, 131.33], [-11.9055, -13.80, -13.98, -18.811]
    )
    w = np.interp(y, [16.89, 30.89], [5.35, 3.33])
    a = np.interp(y, [-14.525, 12.46, 16.89], [0.0555, 0.05, 0.04218])
    return x, w, a


def pt(y, d, z):
    x, _, a = section(y)
    return x + cos(a) * d, y + sin(a) * d, z


def strip(a, b, c, d, m, k):
    A, B, C, D = (f.p(*v) for v in (a, b, c, d))
    tri(A, B, C, m, k)
    tri(C, D, A, m, k)


def lanes():
    for m, z, extra, prior, end, capped in ends_of_approach():
        for y in (12.46, 16.89, 30.89, 50.49, None):
            if y is None:
                ends = end
            else:
                w = section(y)[1] + extra
                ends = [pt(y, u * w, z) for u in (-1, 1)]
            dx, dy = (np.mean(ends, axis=0) - np.mean(prior, axis=0))[:2]
            key = 61000 + round(360 * ((f.a + atan2(dy, dx)) % pi) / pi)
            strip(*prior, *ends[::-1], m, capped if m == 104 and y is None else key)
            prior = ends


def markings():
    for side in (-1, 1):
        y = 12.46 + side * 2.57
        f.at(*pt(y, side * 2.638, 0)[:2], section(y)[2]).flat(
            0, 0, 0.169, 5.222, 0.229, 107
        )
        for track in (-1, 0, 1):
            last = None
            for i in range(9):
                v = 12.46 + side * (3.218 + i * 1.9)
                _, w, _ = section(v)
                d = track * (w - 0.577) + (0.201 if i % 2 else -0.201)
                lo, hi = [pt(v, d + e, 0.165) for e in (-0.052, 0.052)]
                if last:
                    strip(*last, hi, lo, 107, 59702)
                last = (lo, hi)
    for side, y in [(1, -9.2), (-1, 5.4), (1, 23.3), (-1, 31.2)]:
        _, w, a = section(y)
        grate = f.at(
            *pt(y, side * (w - 0.195), 0)[:2],
            a + (side * 0.14 if 17 < y < 30.89 else 0),
        )
        grate.flat(0, 0, 0.154, 0.344, 0.464, 110)
        for i in range(7):
            grate.flat(0, (i - 3) * 0.057, 0.158, 0.264, 0.028, 113)


def lights():
    for side in (-1, 1):
        y = 12.46 + side * 3.267
        a = section(y)[2]
        head = f.at(*pt(y, side * 5.975, 0)[:2], a + (pi if side > 0 else 0))
        casting(head).lathe(
            0,
            0,
            [
                (0.107, 0.102),
                (0.284, 0.102),
                (0.325, 0.069),
                (3.542, 0.069),
                (3.569, 0.057),
            ],
            124,
            10,
        )
        head.b(0, -0.112, 2.28, 0.44, 0.058, 1.148, 132)
        head.b(0, -0.155, 2.311, 0.395, 0.103, 1.086, 124)
        for j, z in enumerate([2.552, 2.854, 3.156]):
            disc(head, 0, -0.21, z, 0.13, 130, 16)
            disc(head, 0, -0.216, z, 0.105, 125 if j == 2 else 134, 16)
            for h in range(8):

                def rim(t, z=z):
                    ang = t * pi / 8
                    return [
                        (0.132 * cos(ang), v, z + 0.132 * sin(ang))
                        for v in (-0.209, -0.31 - 0.055 * sin(ang))
                    ]

                head.plate(*rim(h), *rim(h + 1)[::-1], 124)
        button = head.at(0, 0, 0.5 * pi)
        button.b(0, -0.113, 0.994, 0.165, 0.144, 0.309, 108)
        button.wall(0, -0.19, 1.013, 0.137, 0.267, 130)
        disc(button, 0, -0.194, 1.08, 0.036, 132, 12)
        button.wall(0, -0.195, 1.211, 0.089, 0.026, 125)


def turning():
    # Unit tangents on the High Road and Buckley Road in theatre coordinates.
    high = np.array([-0.04222, 1.0])
    high /= np.linalg.norm(high)
    low = np.array([1.0, 0.1272])
    low /= np.linalg.norm(low)
    base = np.array([-13.98, 16.89])

    def main(t):
        return np.array(pt(t, 3.33, 0)[:2])

    def row(A, B, z, tag, mat):
        for i in range(len(A) - 1):
            strip((*A[i], z), (*A[i + 1], z), (*B[i + 1], z), (*B[i], z), mat, tag)

    for side in (-1, 1):
        # Analytic intersection with existing side-street edges.
        r = 1.71
        origin = np.array([-15.27, 43.72])
        corner = base + np.array([3.33, 0.14])
        point = origin + np.array([-low[1], low[0]]) * side * 3.31
        dist = np.linalg.solve(np.array([high, -low]).T, point - corner)[0]
        pivot = corner + high * dist

        def edge(offset, pivot=pivot, side=side, r=r):
            # Offset the quadrant in the oblique basis, maintaining common joins.
            c = pivot - offset * (low + side * high)
            ray = r + offset
            end = main(30.92 if side < 0 else 50.44) - offset * low
            return (
                [end]
                + [
                    c + ray * ((1 - t) ** 2 * side * high + t * t * low)
                    for t in np.linspace(0, 1, 13)
                ]
                + [pivot + low * 13 - side * offset * high]
            )

        line = edge(0)
        centre = f.p(*(pivot - high * side * 0.19 - low * 0.12), 0.1519)
        for A, B in pairwise(line[1:-1]):
            tri(f.p(*A, 0.1519), f.p(*B, 0.1519), centre, 104, 61083)
        # Override the continuous granite on the main street through the turning.
        if side < 0:
            start = pivot
        else:
            strip(
                (*start, 0.1515),
                (*(start + 0.47 * low), 0.1515),
                (*(pivot + 0.47 * low), 0.1515),
                (*pivot, 0.1515),
                104,
                61083,
            )
        row(line[1:-1], edge(-0.196)[1:-1], 0.154, 61083, 106)
        for d in (0.189, 0.383):
            row(edge(d - 0.043), edge(d + 0.043), 0.158, 59702, 108)
    # High Road centre and far kerb. Keep the Espalier Gardens mouth clear.
    for start, end in [(30.9, 38.92), (43.63, 50.49)]:
        for d in (0.189, 0.383):
            strip(
                *[
                    pt(y, -3.33 + d + o, 0.158)
                    for y, o in [
                        (start, -0.042),
                        (start, 0.042),
                        (end, 0.042),
                        (end, -0.042),
                    ]
                ],
                108,
                59702,
            )
    for y in (32.94, 38.94, 44.94):
        f.at(*pt(y, 0, 0)[:2], section(y)[2]).flat(0, 0, 0.16, 0.098, 1.93, 107)
    # Broken white line on the exit from Buckley Road.
    side = f.at(-10.88, 44.277, atan2(low[1], low[0]))
    for j in range(4):
        for k in range(2):
            side.flat(0.25 + 0.237 * k, -(0.399 + 0.732 * j), 0.164, 0.108, 0.51, 107)
    # Faceted cast posts and unusually broad spacing at the side gate.
    for x, y in [
        (-10.713, 36.278),
        (-10.44, 38.035),
        (-9.723, 39.248),
        (-7.41, 40.002),
        (-5.37, 40.12),
        (-1.248, 40.997),
    ]:
        h = f.at(x, y, atan2(low[1], low[0]))
        casting(h).lathe(
            0,
            0,
            [
                (0.089, 0.132),
                (0.492, 0.126),
                (0.573, 0.094),
                (0.88, 0.091),
                (0.943, 0.049),
                (0.957, 0.021),
            ],
            124,
            4,
            pi / 4,
        )
        casting(h).lathe(0, 0, [(0.778, 0.096), (0.821, 0.096)], 134, 4, pi / 4)
    # Both cabinets sit between the side door and the rear timber screen.
    from buckley import F

    origin = F.at(-4.607, 7.012)
    g = Frame(origin.x, origin.y, origin.a, 59702)
    g.b(0, 0, 0.091, 0.548, 1.491, 0.13, 106)
    g.b(0, 0, 0.218, 0.506, 1.435, 0.948, 224)
    g.b(0, 0, 1.158, 0.555, 1.469, 0.073, 224)
    for s in (-1, 1):
        g.b(-0.26, 0.349 * s, 0.26, 0.037, 0.669, 0.861, 224)
        for v in range(4):
            g.b(-0.287, 0.349 * s, 0.96 + v * 0.037, 0.021, 0.404, 0.017, 204)
        g.b(-0.29, 0.091 * s, 0.605, 0.043, 0.038, 0.218, 124)
    g = g.at(0.012, 1.293)
    g.b(0, 0, 0.104, 0.607, 0.702, 0.11, 106)
    g.b(0, 0, 0.203, 0.585, 0.671, 1.208, 224)
    g.b(0, 0, 1.403, 0.631, 0.695, 0.078, 224)
    g.b(-0.31, 0, 0.346, 0.037, 0.608, 0.983, 224)
    g.b(-0.338, 0.22, 0.742, 0.017, 0.078, 0.13, 124)
    for i in range(7):
        g.b(-0.336, -0.174 + 0.057 * i, 1.211, 0.019, 0.024, 0.084, 204)
    # Zone entry board in the September 2024 photograph. Omit the
    # temporary works sign and do not infer the restriction hours.
    sign = f.at(3.29, 41.636, -1.238)
    casting(sign).lathe(
        0, 0, [(0.098, 0.067), (0.284, 0.067), (0.35, 0.049), (4.06, 0.049)], 124, 10
    )
    sign.b(0, -0.083, 2.083, 1.037, 0.084, 2.011, 124)
    sign.wall(0, -0.13, 2.146, 0.934, 1.892, 132)
    disc(sign, 0, -0.136, 3.62, 0.348, 129, 24)
    disc(sign, 0, -0.143, 3.62, 0.267, 132, 24)
    sign.sign("20", 0, -0.151, 3.492, 0.386, 0.236, 130)
    sign.sign("ZONE", 0, -0.145, 3.086, 0.477, 0.101, 130)
    sign.wall(0, -0.135, 3.025, 0.945, 0.026, 130)
    sign.sign("CONTROLLED", 0, -0.149, 2.873, 0.762, 0.087, 130)
    sign.sign("ZONE KD", 0, -0.149, 2.75, 0.563, 0.085, 130)
    disc(sign, 0, -0.137, 2.462, 0.252, 129, 24)
    disc(sign, 0, -0.145, 2.462, 0.199, 215, 24)
    sign.bar((-0.137, -0.192, 2.599), (0.137, -0.192, 2.325), 0.059, 129)


def run():
    turning()
    lanes()
    markings()
    lights()
