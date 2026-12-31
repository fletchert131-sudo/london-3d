"""Dulwich Road at Regent Road. © OpenStreetMap contributors, ODbL 1.0.

The exterior of the Prince Regent follows CAMRA's 2022 photograph. Meath
House follows Lambeth's archive plate. Colour, interiors and dimensions of the
street furniture are interpretations. Map footprints control the primary mass.
"""

from itertools import pairwise
from math import atan2, cos, pi, sin, tau
from random import Random

import district
import mesh
from bridges import stroke, taper, tube
from brockwell import LIDO
from fulham import Frame
from lettering import letters
from stockedge import casting, disc, elevation, fence

PUB, MEATH, WEST = 142242672, 142242671, 1026750101
EXCLUDE = {PUB, MEATH}
KEY, FLATS, TERRACE = 7280, 36382, 13008
F = Frame(LIDO.x, LIDO.y, LIDO.a, KEY)
RED, STOCK, ASHLAR, CLAY, BROWN = 196, 197, 198, 199, 200
WINDOW, BLACK, STONE, IRON, INK, SILVER, ROOM, OAK = range(201, 209)
IVORY, SAGE = 222, 210
CREAM, LAMP, BRASS, TIMBER, TARNISH, PLUM, OLIVE = 222, 214, 186, 208, 181, 223, 210
STEEL, SOOT, ZINC = 227, 228, 229
PAVE, GRANITE, MARK, YELLOW, TACTILE, SETT, DRAIN = 105, 106, 107, 108, 109, 111, 113
P, WIDTH = elevation((-1537.62, -6244.52), (-1523.51, -6252.16), KEY)
M, SPAN = elevation((-1499.01, -6246.23), (-1458.49, -6271.15), FLATS)
CAMERAS = [
    P.view("The Prince Regent", (13.884, -15.825, 2.014), (7.822, 0.081, 5.479), 46),
    P.view("The public bar", (6.413, -6.354, 1.839), (7.518, 0.322, 2.279), 55),
    P.view("The Regent niche", (9.98, -8.012, 8.182), (7.452, 0.174, 9.327), 42),
    P.view("Slate and chimneys", (16.99, -11.349, 16.209), (8.08, 1.549, 9.834), 49),
    P.view("The side door", (22.306, -5.928, 1.984), (15.251, 0.691, 3.334), 54),
    P.view("At the lanterns", (1.951, -6.096, 1.967), (5.438, -0.103, 2.214), 57),
    P.view("Inside the window", (5.178, -2.331, 2.296), (5.164, 2.687, 2.048), 53),
    F.view("Regent Road mouth", (-20.791, 53.064, 2.499), (-28.154, 65.33, 0.193), 55),
    F.view(
        "Kerbside cycle stands", (-39.872, 62.804, 1.895), (-33.961, 63.192, 0.931), 53
    ),
    F.view("Brockwell Lido stop", (-51.23, 60.31, 1.913), (-56.389, 54.09, 2.788), 57),
    F.view("Dulwich Road homes", (-78.19, 59.431, 2.174), (-69.141, 74.19, 4.575), 57),
    M.view("Meath House", (10.298, -35.201, 5.661), (22.81, 0.387, 11.685), 47),
    M.view("Meath entrance", (18.71, -8.42, 1.841), (19.365, 0.148, 2.579), 58),
    M.view("Split-level bays", (34.73, -10.608, 11.034), (32.715, 0.151, 12.239), 54),
    F.view("Outside the lido", (-39.118, 24.556, 52.35), (-30.242, 66.011, 3.012), 63),
]


def loop(f, r):
    return [
        ((x - f.x) * f.c + (y - f.y) * f.s, (y - f.y) * f.c - (x - f.x) * f.s)
        for x, y in r
    ]


def shape(f, r, z, h, m, top):
    p = f.outline(r)
    assert p.is_valid
    a, b = mesh.plan(p, z), mesh.plan(p, h)
    for lo, hi in zip(a, b):
        mesh.shell(lo, hi, m, f.k)
    mesh.cap(b, top, f.k)


def edge(f, a, b):
    return elevation(f.p(*a, 0)[:2], f.p(*b, 0)[:2], f.k)


def sill(f, x, z, w, m=IVORY):
    f.b(x, -0.074, z - 0.122, w + 0.228, 0.192, 0.124, m)
    f.b(x, -0.092, z - 0.036, w + 0.266, 0.226, 0.061, m)


def sash(f, x, z, w, h, m=CREAM, lit=False):
    f.wall(x, -0.019, z - 0.041, w + 0.146, h + 0.105, BLACK)
    f.wall(x, -0.046, z, w, h, ROOM if lit else WINDOW)
    f.wall(x, -0.068, z + 0.803 * h, w - 0.056, h * 0.169, 229 if lit else 204)
    for s in (-1, 1):
        f.b(x + s * w * 0.493, -0.075, z - 0.026, 0.069, 0.131, h + 0.119, m)
    for s in (0, 0.483, 0.98):
        f.b(x, -0.089, z + s * h, w + 0.084, 0.094, 0.063, m)
    sill(f, x, z, w)


def leaves(f, x, y, z, w, h, seed, flower=True):
    rng = Random(seed)
    n = round(w * 17) + 3
    for i in range(n):
        t = i * tau * 0.382
        a = rng.uniform(-0.44, 0.44) * w + x
        b = rng.uniform(-0.127, 0.134) + y
        high = h * rng.uniform(0.446, 1.29)
        side = 0.047 + 0.038 * rng.random()
        tip = a + 0.154 * sin(t), b + 0.112 * cos(t), z + high
        f.plate(
            (a, b, z - 0.064),
            (a + side * cos(t), b + side * sin(t), z + 0.143),
            tip,
            (a - side * cos(t), b - side * sin(t), z + 0.181),
            41,
        )
        if flower and i % 2 == 0:
            u, v, q = tip
            for k in range(4):
                m = t + k * pi * 0.5
                mesh.tri(
                    f.p(u, v, q),
                    f.p(u + 0.051 * cos(m), v + 0.027, q + 0.052 * sin(m)),
                    f.p(
                        u + 0.043 * cos(m + 0.966),
                        v - 0.026,
                        q + 0.047 * sin(m + 0.966),
                    ),
                    CREAM if i % 3 else 223,
                    f.k,
                )


def lancet(f, x, z, r, w, d, m, n=22):
    for j in range(n):

        def pt(angle, rad, y=0, x=x, z=z):
            return x + rad * cos(angle), y, z + rad * sin(angle)

        a, b = pi * j / n, pi * (j + 1) / n
        f.plate(pt(a, r), pt(a, r + w), pt(b, r + w), pt(b, r), m)
        for rad in (r, r + w):
            f.plate(pt(a, rad), pt(a, rad, d), pt(b, rad, d), pt(b, rad), m)


def rosette(f, x, y, z, r):
    disc(f, x, y, z, r, STONE, 14)
    for j in range(6):
        t = j * tau / 6
        disc(
            f,
            x + r * 0.587 * cos(t),
            y - 0.017,
            z + r * 0.587 * sin(t),
            r * 0.247,
            CREAM,
            7,
        )
    disc(f, x, y - 0.028, z, 0.234 * r, IVORY, 8)


def niche(g):
    # A small cream stone relief in an arched recess above the middle sash.
    g.b(0, 0.17, 7.763, 2.069, 0.866, 3.301, STOCK)
    g.plate(
        (-1.034, -0.261, 11.059),
        (1.034, -0.261, 11.059),
        (0.033, -0.261, 12.239),
        (-0.033, -0.261, 12.239),
        RED,
    )
    for s in (-1, 1):
        g.bar((s * 1.13, -0.255, 11.004), (0, -0.255, 12.291), 0.131, IVORY)
        g.b(0.792 * s, -0.341, 7.92, 0.323, 0.264, 1.642, IVORY)
        g.b(0.962 * s, -0.371, 7.878, 0.537, 0.299, 0.225, CREAM)
        rosette(g, 0.924 * s, -0.471, 8.347, 0.271)
        rosette(g, 0.872 * s, -0.491, 8.739, 0.134)
    g.wall(0, -0.294, 8.002, 1.289, 1.501, 182)
    for k in range(18):
        a, b = k * pi / 18, (k + 1) * pi / 18
        mesh.tri(
            g.p(0, -0.294, 9.497),
            g.p(0.646 * cos(a), -0.294, 9.497 + 0.646 * sin(a)),
            g.p(0.646 * cos(b), -0.294, 9.497 + 0.646 * sin(b)),
            182,
            g.k,
        )
    h = g.at(0, -0.471)
    lancet(h, 0, 9.481, 0.638, 0.342, 0.207, IVORY)
    lancet(h.at(0, -0.056), 0, 9.481, 0.922, 0.089, 0.089, CREAM)
    for j in range(11):
        a = (j + 0.5) * pi / 11
        rosette(g, 0.832 * cos(a), -0.499, 9.481 + 0.832 * sin(a), 0.077)
    # Faceted masonry figure and drapery, sized to this niche.
    a = casting(g)
    a.lathe(0, -0.478, [(8.077, 0.297), (8.153, 0.253), (8.21, 0.202)], IVORY, 10)
    for s in (-1, 1):
        a.limb(
            (s * 0.102, -0.479, 8.204),
            (s * 0.093, -0.518, 8.914),
            0.054,
            0.106,
            CREAM,
            7,
        )
        a.limb(
            (s * 0.147, -0.421, 9.29), (s * 0.281, -0.505, 8.88), 0.084, 0.049, IVORY, 7
        )
    a.lathe(
        0,
        -0.422,
        [(8.734, 0.192), (9.032, 0.142), (9.277, 0.227), (9.381, 0.091)],
        CREAM,
        9,
    )
    a.lathe(
        0,
        -0.478,
        [
            (9.332, 0.026),
            (9.409, 0.098),
            (9.521, 0.116),
            (9.599, 0.083),
            (9.651, 0.014),
        ],
        IVORY,
        9,
    )
    for k in range(-2, 3):
        g.bar((k * 0.073, -0.59, 8.753), (k * 0.048, -0.591, 9.256), 0.036, IVORY)
    g.b(0, -0.311, 7.793, 2.332, 0.568, 0.152, IVORY)


def lantern(f, x, y, z):
    g = casting(f)
    g.lathe(
        x,
        y,
        [
            (z, 0.203),
            (z + 0.067, 0.209),
            (z + 0.132, 0.141),
            (z + 0.62, 0.113),
            (z + 0.76, 0.139),
            (z + 0.82, 0.079),
            (z + 2.651, 0.062),
            (z + 2.739, 0.107),
            (z + 2.79, 0.075),
            (z + 2.88, 0.126),
        ],
        IRON,
        10,
    )
    for h in (0.744, 0.912, 2.482, 2.716):
        tube(f, x, y, z + h, 0.113, 0.041, TARNISH, 10)
    taper(f, x, y, z + 2.866, z + 3.352, 0.179, 0.282, LAMP, 4)
    for k in range(4):
        a = k * pi / 2
        f.bar(
            (x + 0.181 * cos(a), y + 0.181 * sin(a), z + 2.878),
            (x + 0.282 * cos(a), y + 0.282 * sin(a), z + 3.357),
            0.033,
            IRON,
        )
    taper(f, x, y, z + 3.351, z + 3.488, 0.327, 0.131, IRON, 4)
    g.lathe(
        x,
        y,
        [
            (z + 3.47, 0.136),
            (z + 3.531, 0.106),
            (z + 3.602, 0.031),
            (z + 3.647, 0.057),
            (z + 3.73, 0.017),
        ],
        TARNISH,
        8,
    )


def canopy(f, x, w):
    f.b(x, -0.254, 3.502, w + 0.24, 0.324, 0.114, OLIVE)
    for j in range(9):
        l = x - w * 0.5 + w * j / 9
        r = l + w / 9
        f.plate(
            (l, -0.238, 3.527),
            (r, -0.238, 3.527),
            (r, -1.843, 2.46),
            (l, -1.843, 2.46),
            210,
        )
        f.bar((l, -0.244, 3.537), (l, -1.839, 2.464), 0.011, TARNISH)
    f.wall(x, -1.844, 2.236, w, 0.234, SAGE)
    f.b(x, -1.844, 2.448, w + 0.023, 0.049, 0.069, BLACK)
    f.b(x, -1.846, 2.233, w, 0.048, 0.047, 203)
    # Lettering follows the slope of the fabric.
    g = f.at(x, -1.072)

    class Cloth:
        key = g.k

        def p(self, depth, u, v):
            u0 = 0.832 * v - 0.014
            fabric = 3.527 + (u0 - 1.072 + 0.238) * (1.067 / 1.605)
            return g.p(-u, u0, fabric + 0.014)

    letters(
        Cloth(),
        "THE PRINCE REGENT",
        0,
        0,
        0,
        w * 0.746,
        0.177,
        222,
        weight=0.111,
        serif=True,
    )
    for s in (-1, 1):
        f.bar(
            (x + s * (w * 0.5 - 0.061), -0.165, 2.041),
            (x + s * (w * 0.5 - 0.061), -1.816, 2.433),
            0.044,
            STEEL,
        )
        f.bar(
            (x + s * w * 0.5, -0.261, 3.504),
            (x + s * w * 0.5, -1.831, 2.472),
            0.053,
            STEEL,
        )


def front(f, x, w, n):
    f.b(x, -0.084, 0.159, w, 0.171, 0.719, SAGE)
    f.b(x, -0.082, 3.286, w, 0.176, 0.318, TARNISH)
    for h in (0.237, 0.802, 2.714, 3.261):
        f.b(x, -0.153, h, w, 0.155, 0.073, SAGE)
    for i in range(n):
        a = x + w * ((i + 0.5) / n - 0.5)
        f.wall(a, -0.073, 2.769, w / n - 0.097, 0.493, 201)
        f.wall(a, -0.191, 0.292, w / n - 0.137, 0.483, TARNISH)
        f.wall(a, -0.204, 0.353, w / n - 0.239, 0.363, 210)
        if i % 3 == 1 and n > 1:
            f.wall(a, -0.061, 0.896, w / n - 0.079, 1.811, 201)
        else:
            f.wall(a, -0.059, 2.504, w / n - 0.081, 0.207, 191)
        f.b(a - w / (2 * n), -0.117, 0.856, 0.113, 0.214, 2.486, SAGE)
        f.b(a - w / (2 * n), -0.241, 0.943, 0.031, 0.047, 1.702, BRASS)
    f.b(x + w / 2, -0.117, 0.856, 0.116, 0.211, 2.486, SAGE)
    f.b(x, -0.192, 0.813, w + 0.097, 0.289, 0.093, STONE)


def door(f, x, w, number=False):
    f.b(x, -0.036, 0.188, w, 0.129, 2.707, OLIVE)
    for s in (-1, 1):
        a = x + s * w * 0.248
        f.wall(a, -0.119, 0.872, w * 0.375, 1.823, 207 if number else 191)
        f.b(a, -0.138, 0.326, w * 0.358, 0.072, 0.433, TARNISH)
        f.wall(a, -0.184, 0.383, w * 0.271, 0.314, SAGE)
        f.b(x + s * w * 0.459, -0.142, 0.223, 0.089, 0.151, 2.626, SAGE)
        f.b(x + s * w * 0.061, -0.223, 1.038, 0.031, 0.059, 0.284, BRASS)
        f.b(x + s * w * 0.493, -0.159, 0.217, 0.111, 0.227, 2.802, TARNISH)
    for h in (2.776, 3.241):
        f.b(x, -0.175, h, w + 0.108, 0.188, 0.123, OLIVE)
    f.wall(x, -0.091, 2.896, w, 0.342, 204)
    if number:
        f.sign("69", x, -0.156, 2.947, 0.366, 0.22, 222, 0.094)


def barroom(f):
    # A shallow room behind genuine openings. Bottles are silhouettes grouped
    # on the two highest shelves. The view from the path can reach the pendants.
    f.b(7.622, 2.343, 0.221, 13.49, 0.621, 0.916, 180)
    f.b(7.622, 2.322, 1.121, 13.676, 0.876, 0.134, OAK)
    for k in range(14):
        x = 1.382 + k * 0.951
        f.wall(x, 2.009, 0.31, 0.824, 0.631, 208)
        f.wall(x, 1.992, 0.379, 0.688, 0.497, 180)
    for j in range(3):
        z = 1.363 + j * 0.457
        f.b(7.887, 2.807, z, 13.014, 0.322, 0.086, 208)
        f.wall(7.887, 2.93, z + 0.094, 12.962, 0.367, 191)
        for i in range(48):
            x = 1.763 + i * 0.2577
            h = 0.109 + ((j + i * 7) % 7) * 0.014
            tint = (183, 186, 188, 223, 205)[(j + 3 * i) % 5]
            f.wall(x, 2.693, z + 0.088, 0.118, h, tint)
            f.wall(x, 2.693, z + 0.088 + h, 0.051, 0.089, tint)
            f.wall(x, 2.674, z + 0.118, 0.109, 0.056, 187)
    for x in (1.234, 3.563, 5.737, 7.54, 9.204, 11.394, 13.329):
        tube(f, x, 1.344, 2.687, 0.014, 0.635, BRASS, 6)
        taper(f, x, 1.344, 2.31, 2.689, 0.301, 0.084, 187, 9)
        taper(f, x, 1.344, 2.281, 2.342, 0.314, 0.301, TARNISH, 9)
        casting(f).lathe(
            x,
            1.344,
            [
                (2.199, 0.018),
                (2.243, 0.058),
                (2.291, 0.071),
                (2.347, 0.052),
                (2.371, 0.018),
            ],
            214,
            8,
        )


def pilaster(f, x, w):
    f.b(x, -0.121, 0.197, w, 0.324, 3.429, 200)
    for z, h, d, m in (
        (0.191, 0.347, 0.436, 229),
        (0.516, 0.097, 0.422, 204),
        (2.981, 0.226, 0.405, 210),
        (3.196, 0.159, 0.471, 210),
        (3.351, 0.125, 0.59, 181),
    ):
        f.b(x, -0.126, z, w + 0.067, d, h, m)
    f.wall(x, -0.294, 0.647, w * 0.793, 2.219, 200)


def basket(f, x):
    f.bar((x, -0.169, 3.262), (x, -0.635, 3.162), 0.048, TARNISH)
    f.bar((x, -0.161, 2.948), (x, -0.483, 3.193), 0.036, TARNISH)
    for j in range(3):
        f.bar(
            (x, -0.602, 3.138),
            (x + 0.142 * cos(j * tau / 3), -0.602 + 0.142 * sin(j * tau / 3), 2.616),
            0.012,
            IRON,
        )
    taper(f, x, -0.602, 2.44, 2.629, 0.099, 0.204, 180, 8)
    leaves(f, x, -0.602, 2.555, 0.581, 0.193, round(x * 967))


def foreground(f):
    for x, w, n in [
        (2.223, 3.519, 3),
        (5.511, 1.64, 2),
        (9.496, 1.603, 2),
        (12.729, 3.463, 3),
    ]:
        front(f, x, w, n)
    for x, w in (
        (0.236, 0.461),
        (4.34, 0.699),
        (6.429, 0.213),
        (8.593, 0.209),
        (10.66, 0.702),
        (14.618, 0.316),
    ):
        pilaster(f, x, w)
    f.b(7.479, 0.312, 3.116, 2.144, 1.141, 0.263, SAGE)
    f.b(7.491, -0.148, 3.015, 2.181, 0.264, 0.142, 210)
    for s in (-1, 1):
        x = 7.503 + 1.018 * s
        f.b(x, 0.339, 0.163, 0.213, 1.153, 2.762, OLIVE)
        f.b(x, -0.267, 0.212, 0.264, 0.164, 2.991, 210)
        for z in (0.231, 0.913, 2.689, 2.853):
            f.b(x, -0.278, z, 0.329, 0.223, 0.099, TARNISH)
        rosette(f, x, -0.376, 3.092, 0.101)
        f.bar((x, -0.344, 2.923), (x + 0.229 * s, -0.454, 3.327), 0.109, OLIVE)
    door(f.at(7.501, 0.718), 0, 1.833, True)
    f.b(7.494, -0.302, 0.193, 2.133, 1.088, 0.073, IVORY)
    f.b(7.49, -0.819, 0.242, 2.251, 0.129, 0.048, IRON)
    f.b(7.492, -0.191, 3.309, 14.893, 0.497, 0.782, SAGE)
    for z, h, d, m in (
        (3.31, 0.097, 0.563, TARNISH),
        (3.411, 0.081, 0.492, IRON),
        (3.941, 0.094, 0.586, OLIVE),
        (4.042, 0.142, 0.622, TARNISH),
        (4.16, 0.091, 0.673, IVORY),
    ):
        f.b(7.417, -0.129, z, 14.831, d, h, m)
    f.wall(7.474, -0.448, 3.497, 6.067, 0.424, 181)
    f.sign("THE PRINCE REGENT", 7.473, -0.469, 3.566, 5.826, 0.281, 222, 0.101)
    for x in (1.354, 3.231, 5.285, 7.531, 9.668, 11.678, 13.731):
        f.bar((x, -0.201, 4.294), (x, -0.677, 4.132), 0.029, 204)
        f.b(x, -0.667, 4.071, 0.139, 0.117, 0.082, IRON)
        f.b(x, -0.681, 4.061, 0.106, 0.095, 0.018, LAMP)
    for x in (4.339, 10.661):
        basket(f, x)
        g = f.at(x, -0.447)
        for j in range(10):
            a, b = j * pi / 10, (j + 1) * pi / 10

            def petal(t, r):
                return 0.542 * r * cos(t), -0.045, 4.128 + 0.358 * r * sin(t)

            g.plate(petal(a, 0.857), petal(a, 1), petal(b, 1), petal(b, 0.857), 210)
            stroke(
                g, 0, -0.021, 4.14, 0.444 * cos(a), 4.14 + 0.254 * sin(a), 0.047, 210
            )
        g.b(0, 0.096, 1.42, 0.498, 0.064, 0.752, 208)
        g.wall(0, 0.042, 1.462, 0.434, 0.661, BLACK)
        g.sign("MENU", 0, 0.034, 1.961, 0.304, 0.094, IVORY, 0.113)
        for j in range(6):
            g.wall(0.012, 0.032, 1.539 + 0.06 * j, 0.364 - 0.017 * (j % 3), 0.012, 203)
    for x, w in ((2.19, 3.418), (12.745, 3.416)):
        canopy(f, x, w)


def flanks(f, w, kind):
    for h, t, d, m in (
        (0.241, 0.428, 0.122, 229),
        (3.338, 0.598, 0.313, OLIVE),
        (3.923, 0.217, 0.403, TARNISH),
        (4.159, 0.076, 0.223, IVORY),
        (7.719, 0.231, 0.331, IVORY),
        (8.391, 0.138, 0.237, 204),
    ):
        f.b(w / 2, -d * 0.39, h, w + 0.046, d, t, m)
    for j in range(7):
        f.wall(w / 2, -0.018, 4.316 + j * 0.563, w, 0.278, STOCK)
    if kind == "angle":
        door(f.at(w / 2, -0.202), 0, w - 0.58)
        for x in (0.108, w - 0.108):
            pilaster(f, x, 0.241)
        # Painted panel on the 45-degree corner, with a profile relief.
        f.b(w / 2, -0.134, 4.284, w - 0.127, 0.11, 3.347, 204)
        f.wall(w / 2, -0.194, 4.353, w - 0.24, 3.214, 229)
        g = f.at(w / 2, -0.212)
        disc(g, 0.041, -0.005, 6.733, 0.613, 182)
        disc(g, 0.118, -0.009, 6.864, 0.532, 200)
        g.wall(-0.139, -0.025, 6.442, 0.474, 0.589, 186)
        for k in range(6):
            a = 0.079 + 0.433 * cos(0.617 * k)
            b = 6.929 + 0.411 * sin(0.617 * k)
            disc(g, a, -0.031 - 0.002 * k, b, 0.136, 200, 9)
        g.plate(
            (-0.306, -0.052, 6.791),
            (-0.459, -0.052, 6.576),
            (-0.254, -0.052, 6.537),
            (-0.212, -0.052, 6.661),
            186,
        )
        g.wall(-0.087, -0.053, 6.205, 0.338, 0.308, 186)
        g.sign("PRINCE", 0, -0.046, 5.514, 1.049, 0.16, 187)
        g.sign("REGENT", 0, -0.046, 5.208, 1.133, 0.172, 187)
    else:
        n = max(2, round(w / 2.41))
        for j in range(n):
            x = w * ((j + 0.5) / n)
            pane = w / n - 0.536
            sash(f, x, 4.584, min(1.147, pane), 2.33, 222, j % 3 == 0)
            g = f.at(x, -0.111)
            g.wall(0, -0.053, 0.692, pane, 2.621, 201)
            for l in (-1, 0, 1):
                g.b(l * 0.49 * pane, -0.092, 0.691, 0.096, 0.127, 2.619, 210)
            g.b(0, -0.082, 2.681, pane, 0.098, 0.104, 210)
            sill(g, 0, 0.789, pane, OLIVE)
            pilaster(f, j * w / n + 0.135, 0.248)
            if kind == "side" and j % 2:
                basket(f, x)
        if kind == "side":
            f.sign(
                "THE PRINCE REGENT", w * 0.51, -0.314, 3.529, 5.369, 0.264, 222, 0.104
            )
            f.b(1.073, -0.317, 7.215, 1.811, 0.068, 0.351, 222)
            f.sign("REGENT ROAD", 1.073, -0.359, 7.312, 1.612, 0.15, 204, 0.117)


def mansard(f, r):
    # The front and east return rise into a low flat lead roof. A gabled
    # centre breaks through both the parapet and the ridge.
    top = [(x, y) for x, y in r]
    top[0] = (0.172, 0.895)
    top[1] = (14.323, 0.895)
    top[2] = (15.321, 1.838)
    top[3] = (15.91, 11.884)
    a = [f.p(*p, 8.49) for p in r]
    b = [f.p(*p, 11.302) for p in top]
    mesh.shell(a, b, 229, f.k)
    mesh.cap([b], 221, f.k)
    for u, v in pairwise([*b, b[0]]):
        mesh.beam(u, v, 0.121, 206, f.k)
    # Rounded slate tails. Keep the flanks quiet behind the chimney breasts.
    for j in range(11):
        h = 8.57 + j * 0.238
        y = (h - 8.49) * 0.895 / 2.812 - 0.023
        for k in range(56):
            x = 0.222 + 0.254 * k + (j % 2) * 0.127
            if min(abs(x - u) for u in (1.651, 5.424, 7.457, 9.738, 13.262)) < 0.645:
                continue

            def tip(a, x=x, y=y, h=h):
                return x + 0.124 * cos(a), y + 0.025 * sin(a), h + 0.079 * sin(a)

            f.plate(
                tip(0),
                tip(-pi / 3),
                tip(-2 * pi / 3),
                tip(-pi),
                204 if (k + j) % 7 else 227,
            )
    for i, x in enumerate((1.626, 5.403, 9.74, 13.212)):
        g = f.at(x, -0.041)
        g.b(0, 0.596, 8.491, 1.664, 1.168, 2.384, STOCK)
        for sign in (-1, 1):
            for j in range(4):
                g.b(0.689 * sign, 0.359, 8.617 + j * 0.543, 0.301, 0.877, 0.264, RED)
        sash(g.at(0, -0.059), 0, 8.652, 1.047, 1.963, 222, i == 1)
        for h, w, d in ((10.656, 1.874, 0.978), (10.829, 2.046, 1.166)):
            g.b(0, 0.339, h, w, d, 0.196, 198)
        g.b(0, 0.378, 10.994, 1.921, 1.133, 0.088, 221)
        disc(g, 0, -0.236, 10.917, 0.071, IVORY, 10)
    for y in (3.428, 7.833):
        g = f.at(15.952, y, pi / 2)
        g.b(0, 0.329, 8.502, 1.714, 0.835, 2.226, 197)
        sash(g.at(0, -0.106), 0, 8.65, 1.022, 1.873)
        g.b(0, 0.283, 10.676, 1.889, 1.183, 0.255, 198)
    for x, y, h in (
        (0.191, 2.036, 11.728),
        (7.543, 1.837, 12.362),
        (15.945, 2.345, 11.994),
        (12.991, 9.958, 11.984),
    ):
        f.b(x, y, 8.531, 0.869, 0.751, h - 8.531, 197)
        f.b(x, y, h - 0.271, 1.044, 0.917, 0.21, 196)
        f.b(x, y, h - 0.091, 0.96, 0.837, 0.117, 199)
        for i in range(5):
            f.b(x, y, 8.684 + i * 0.636, 0.876, 0.756, 0.267, 196)
        for u in (-0.198, 0.198):
            tube(f, x + u, y, h, 0.116, 0.394, 199)
            tube(f, x + u, y, h + 0.351, 0.139, 0.067, 198)
            tube(f, x + u, y, h + 0.384, 0.097, 0.046, 202)
    for i in range(2):
        x = 4.121 + 8.025 * i
        f.b(x, 6.848, 11.293, 1.61, 1.193, 0.507, 227)
        for j in range(8):
            f.b(x, 6.368 + 0.137 * j, 11.798, 1.574, 0.073, 0.061, 204)


def pub(rec):
    f = P
    r = loop(f, rec[1][0])
    assert len(r) == 7 and abs(district.envelope(rec)[0] - 11.3) < 0.001
    r = [r[0], (14.796, 0), (WIDTH + 0.081, 1.346), *r[2:]]
    # The long window opens into a single deep bar. Its two side walls and
    # soffit are closed on the common wall of the west house.
    ground = [r[0], (0.429, 0), (0.429, 3.136), (14.476, 3.136), (14.476, 0), *r[1:]]
    shape(f, ground, 0.065, 3.342, 210, 204)
    shape(f, r, 3.342, 8.524, 196, 221)
    f.b(7.459, 1.468, 0.081, 14.134, 3.523, 0.157, 180)
    f.b(7.459, 1.592, 3.296, 14.166, 3.209, 0.06, 180)
    barroom(f)
    foreground(f)
    flanks(*edge(f, r[1], r[2]), "angle")
    flanks(*edge(f, r[2], r[3]), "side")
    flanks(*edge(f, r[3], r[4]), "rear")
    for a, b in pairwise(r[4:6]):
        g, w = edge(f, a, b)
        g.b(w * 0.5, -0.086, 4.153, w, 0.247, 0.091, IVORY)
    for x in (1.638, 5.402, 7.49, 9.735, 13.202):
        sash(f, x, 4.709, 1.126, 2.47, 222, x in (1.638, 9.735))
        f.b(x, -0.046, 7.245, 1.46, 0.181, 0.199, STOCK)
        f.plate(
            (x - 0.092, -0.211, 7.119),
            (x + 0.092, -0.211, 7.119),
            (x + 0.144, -0.211, 7.753),
            (x - 0.144, -0.211, 7.753),
            IVORY,
        )
        f.b(x, -0.214, 4.41, 1.207, 0.327, 0.251, 200)
        f.b(x, -0.212, 4.622, 1.284, 0.372, 0.052, 199)
        leaves(
            f,
            x,
            -0.259,
            4.644,
            1.104,
            0.148 if x not in (5.402, 9.735) else 0.469,
            round(x * 454),
            x in (5.402, 9.735),
        )
    for i in range(8):
        f.wall(7.399, -0.012, 4.267 + 0.543 * i, 14.772, 0.274, 197)
    for x in (3.315, 3.808, 11.227, 11.711):
        f.b(x, -0.05, 4.211, 0.401, 0.149, 4.344, 196)
    for x in (6.421, 8.561):
        f.b(x, -0.137, 4.267, 0.401, 0.258, 3.58, IVORY)
        for j in range(7):
            rosette(f, x, -0.294, 5.729 + j * 0.254, 0.074 + j * 0.006)
        for h in (4.233, 4.38, 7.43, 7.584):
            f.b(x, -0.167, h, 0.514, 0.357, 0.104, 208 if h == 7.43 else 222)
    for h, d, w, m in (
        (4.296, 0.209, 0.057, IVORY),
        (7.666, 0.239, 0.096, 198),
        (7.746, 0.302, 0.113, IVORY),
        (8.443, 0.193, 0.115, 221),
    ):
        f.b(7.382, -0.081, h, 14.863, d, w, m)
    niche(f.at(7.49, -0.044))
    mansard(f, r)


def furniture(g):
    for s in (-1, 1):
        for j in range(2):
            g.b(0, s * (0.658 + j * 0.134), 0.609, 1.91, 0.117, 0.061, 208)
        for y in (-0.657, 0.644):
            g.bar((y, s * 0.789, 0.201), (y, s * 0.201, 1.006), 0.083, 200)
            if s == 1:
                g.b(y, 0, 0.529, 0.093, 1.71, 0.097, 200)
    g.b(0, 0, 0.701, 0.094, 1.319, 0.085, 180)
    for j in range(5):
        g.b(0, (j - 2) * 0.134, 0.985, 1.932, 0.12, 0.067, 208)
    for y in (-0.684, 0.684):
        g.b(y, 0, 0.914, 0.092, 0.653, 0.082, 180)
    disc(g, 0, -0.357, 0.903, 0.047, BRASS, 7)


def garden(f):
    f.b(7.819, -2.238, 0.071, 15.25, 4.428, 0.119, PAVE)
    for x in (1.561, 4.112, 10.878, 13.457):
        furniture(f.at(x, -2.711))
    for x in (3.024, 11.92):
        lantern(f, x, -4.011, 0.191)
    for x, w in ((2.971, 5.879), (12.175, 6.49)):
        f.b(x, -4.408, 0.133, w, 0.256, 0.608, SAGE)
        f.b(x, -4.408, 0.729, w + 0.064, 0.341, 0.098, 198)
        for u in (-1, 1):
            a = x + w * u * 0.5
            f.b(a, -4.393, 0.117, 0.409, 0.422, 0.729, 197)
            f.b(a, -4.393, 0.836, 0.469, 0.498, 0.109, 198)
        f.b(x, -4.418, 0.213, w, 0.284, 0.052, 181)
    for j in range(11):
        f.b(0.148, -2.333, 0.261 + 0.147 * j, 0.073, 4.078, 0.12, 208)
    for y in (-4.24, -2.339, -0.344):
        f.b(0.142, y, 0.197, 0.147, 0.154, 1.729, 180)


def terrace(rec):
    # The lower edge and cornice continue the private residential terrace.
    # Its fitted shell and rear roof stay in the district file.
    r = rec[1][0]
    assert abs(district.envelope(rec)[0] - 9.7) < 0.006
    for i, n in ((0, 6), (2, 1)):
        g, w = elevation(*r[i : i + 2], TERRACE)
        g.wall(w * 0.5, -0.026, 0.113, w, 9.602, 197)
        g.wall(w * 0.5, -0.039, 0.116, w, 3.213, 203)
        g.wall(w * 0.5, -0.041, 6.111, w, 3.597, IVORY)
        g.b(w * 0.5, -0.087, 0.155, w, 0.185, 0.421, 198)
        g.b(w * 0.5, -0.079, 6.064, w, 0.206, 0.111, IVORY)
        g.b(w * 0.5, -0.059, 9.691, w, 0.186, 0.124, 221)
        for j in range(n):
            pitch = w / n
            x = pitch * (j + 0.5)
            a = g.at(x, -0.064)
            s = 1 if j % 2 == 0 else -1
            d = -s * 0.309 * pitch
            door(a.at(d, -0.088), 0, 1.042)
            a.b(d, -0.437, 0.117, 1.307, 0.784, 0.131, 198)
            a.b(d, -0.352, 2.903, 1.662, 0.738, 0.117, 229)
            a.b(d + 0.621 * s, -0.139, 1.471, 0.194, 0.139, 0.265, 204)
            a.b(d + 0.621 * s, -0.226, 1.563, 0.168, 0.046, 0.097, 207)
            a.b(d + 0.621 * s, -0.228, 1.442, 0.151, 0.043, 0.052, 186)
            # Two-paned ground window and white first floor surrounds.
            for k in (-0.5, 0.5):
                sash(
                    a,
                    0.121 * s * pitch + k * 0.233 * pitch,
                    0.849,
                    0.221 * pitch,
                    1.691,
                    222,
                    j % 3 == 1,
                )
                sash(a, k * 0.401 * pitch, 3.708, 1.05, 1.882, 222, k > 0)
            a.b(0, -0.094, 8.161, pitch - 0.789, 0.104, 0.047, 206)
            for l in (-1, 0, 1):
                u = (pitch - 0.682) / 3
                a.wall(
                    l * u, -0.052, 6.723, u - 0.107, 1.637, 201 if (j + l) % 3 else 207
                )
                for h in (6.703, 8.352):
                    a.b(l * u, -0.081, h, u - 0.037, 0.089, 0.06, 204)
                a.b((l - 0.5) * u, -0.083, 6.711, 0.059, 0.093, 1.629, 204)
            a.b(0, -0.119, 6.626, pitch - 0.596, 0.239, 0.094, IVORY)
            # Brick gables lift in front of a recessed third floor.
            hw = min(1.96, pitch * 0.321)
            u = x + 0.19 * pitch * s
            mesh.tri(
                g.p(u - hw, -0.197, 6.142),
                g.p(u + hw, -0.197, 6.142),
                g.p(u, -0.197, 7.319),
                197,
                g.k,
            )
            for side in (-1, 1):
                g.bar((u + hw * side, -0.22, 6.119), (u, -0.22, 7.387), 0.113, 198)
            g.b(u, -0.253, 6.069, hw * 2.191, 0.208, 0.081, STONE)
            g.b(x - pitch * 0.5 + 0.151, -0.172, 0.222, 0.072, 0.087, 6.474, 204)
            for z in (0.758, 3.199, 5.881):
                g.b(x - pitch * 0.5 + 0.151, -0.172, z, 0.112, 0.172, 0.112, 204)
            # Individual hard standings, low planted divisions, gate openings.
            reach = 6.02 if i == 0 else 6.104
            a.flat(0, -reach * 0.525, 0.164, pitch - 0.017, reach * 1.049, PAVE)
            a.flat(d, -reach * 0.512, 0.176, 1.299, reach * 1.014, 106)
            b = x + s * (pitch * 0.159)
            g.b(b, -reach, 0.161, pitch * 0.523, 0.223, 0.526, 197)
            g.b(b, -reach, 0.648, pitch * 0.539, 0.271, 0.115, IVORY)
            g.b(b, -reach + 0.521, 0.154, pitch * 0.513, 0.612, 0.264, 47)
            leaves(
                g,
                b,
                -reach + 0.499,
                0.356,
                pitch * 0.506,
                0.647,
                517 + j + i * 13,
                False,
            )
            fence(g.at(b, -reach), -pitch * 0.247, pitch * 0.247, 0.577, 0.713)
            g.b(x - pitch * 0.5 + 0.141, -reach, 0.163, 0.336, 0.329, 0.837, 197)
            g.b(x - pitch * 0.5 + 0.141, -reach, 0.977, 0.371, 0.387, 0.117, IVORY)
        if i == 0:
            g.b(w * 0.5, 4.302, 9.749, w - 0.097, 8.48, 0.149, 221)
            for j in range(3):
                g.b(4.331 + 10.47 * j, 5.627, 9.863, 1.261, 0.916, 0.399, 227)
                g.b(4.331 + 10.47 * j, 5.627, 10.202, 1.438, 1.037, 0.113, 229)


def balcony(f, x, w, z, index):
    # A duplex spans the two glazing styles between projecting brick fins.
    f.b(x, 0.614, z - 0.118, w, 1.392, 0.152, 198)
    f.b(x, 0.056, z - 0.095, w, 0.23, 0.191, IVORY)
    for j in range(3):
        a = x + (j - 1) * (w - 0.243) / 3
        u = (w - 0.27) / 3
        m = (207, 201, 191, 201, 207)[(index * 3 + j) % 5]
        for h, t in ((0.289, 1.78), (2.145, 0.583), (4.259, 1.477)):
            f.wall(a, 1.199, z + h, u - 0.052, t, m)
            if m == 191 or (h > 4 and index % 3 == 0):
                f.wall(
                    a,
                    1.175,
                    z + h + t * 0.783,
                    u - 0.088,
                    t * 0.191,
                    IVORY if index % 4 == 1 else 229,
                )
        f.wall(a, 1.198, z + 3.173, u - 0.056, 1.061, 203 if index % 7 else IVORY)
        f.b(a - u * 0.5, 1.157, z + 0.196, 0.069, 0.143, 5.874, IVORY)
        f.wall(a, 0.036, z + 0.147, u - 0.027, 0.712, IVORY if j % 2 else 206)
        f.b(a - u * 0.5, 0.024, z + 0.124, 0.057, 0.069, 1.046, 204)
    f.b(x, 1.137, z + 2.803, w, 0.166, 0.303, 204)
    f.b(x, 1.126, z + 2.718, w, 0.176, 0.101, IVORY)
    f.b(x, 1.149, z + 4.172, w, 0.121, 0.124, IVORY)
    f.b(x, 0.018, z + 0.884, w, 0.093, 0.062, 204)
    f.b(x, 0.013, z + 1.147, w, 0.103, 0.072, 204)
    if index % 5 in (2, 4):
        f.b(x + 0.365, 0.361, z + 0.487, 0.872, 0.331, 0.43, 200)
        leaves(f, x + 0.365, 0.361, z + 0.872, 0.869, 0.513, 4172 + index, False)
    if index % 9 == 1:
        f.b(x - 0.379, 0.591, z + 0.754, 0.092, 0.094, 0.474, 208)
        f.b(x - 0.379, 0.599, z + 1.191, 0.701, 0.587, 0.079, 180)


def meath(rec):
    r = loop(M, rec[1][0])
    assert abs(district.envelope(rec)[0] - 25.6) < 0.003
    f = M
    front = [(x, y + 1.253) for x, y in r[:2]]
    shape(f, [*front, *r[2:]], 0.072, 25.571, 200, 221)
    pitch = SPAN / 11
    c = pitch * 4.5
    # Four left bays, six to the right of the landings. Alternate low,
    # open balcony rows with the tall upper storey visible behind.
    for j in range(11):
        x = (j + 0.5) * pitch
        if j == 4:
            continue
        for i in range(4):
            balcony(f, x, pitch - 0.093, 0.446 + i * 6.196, j + i * 11)
        f.b(x, 0.611, 24.989, pitch, 1.391, 0.588, 229)
    for j in range(12):
        x = j * pitch
        f.b(x, 0.626, 0.086, 0.198 if j not in (0, 11) else 0.349, 1.5, 25.577, 200)
        f.b(x, -0.102, 0.103, 0.221, 0.099, 25.539, 196)
        f.b(x, 0.584, 25.579, 0.254, 1.584, 0.17, 198)
        for i in range(1, 8):
            f.b(x, -0.176, 0.394 + i * 3.098, 0.222, 0.023, 0.107, 198)
    f.b(c, 0.476, 0.087, pitch - 0.163, 1.692, 25.577, 200)
    f.b(SPAN * 0.5, 0.713, 0.049, SPAN, 1.23, 0.299, 198)
    f.b(c - 1.167, -0.477, 0.136, 1.824, 0.258, 25.437, 197)
    for i in range(1, 8):
        z = 0.843 + i * 3.098
        f.b(c, -0.389, z - 0.453, pitch, 0.329, 0.132, 198)
        f.wall(c + 0.796, -0.408, z, 1.693, 2.391, 201 if i % 3 else 207)
        f.b(c + 0.749, -0.435, z, 0.06, 0.116, 2.398, 206)
        f.b(c + 0.808, -0.447, z + 1.363, 1.776, 0.083, 0.067, 203)
        f.b(c + 0.823, -0.458, z - 0.092, 1.839, 0.231, 0.111, IVORY)
    for j in (-1, 1):
        g = f.at(c + j * 0.667, -0.426)
        g.b(0, -0.039, 0.272, 1.271, 0.159, 2.456, 204)
        g.wall(0, -0.136, 0.54, 1.034, 2.051, 207)
        g.b(-0.472 * j, -0.192, 1.166, 0.034, 0.056, 0.473, 206)
        g.b(j * 1.019, -1.739, 0.223, 0.119, 0.162, 2.876, 227)
    f.b(c, -0.826, 0.145, 3.821, 2.632, 0.152, 198)
    f.b(c, -1.042, 3.003, 4.309, 2.386, 0.208, 229)
    f.b(c, -2.174, 3.156, 4.378, 0.176, 0.407, 204)
    f.sign("MEATH HOUSE", c, -2.273, 3.28, 2.484, 0.188, 222, 0.121)
    for g, w in [edge(f, front[1], r[2]), edge(f, r[3], front[0])]:
        for i in range(8):
            z = 0.173 + i * 3.098
            g.b(w / 2, -0.051, z, w, 0.142, 0.117, 198)
            sash(g, w * 0.486, z + 1.028, 0.891, 1.571, IVORY, i % 3 == 1)
    # Back landings are inferred. Their openings preserve a distinct stair stack.
    g, w = edge(f, r[2], r[3])
    for j in range(11):
        x = (j + 0.5) * pitch
        for i in range(8):
            z = 0.177 + i * 3.098
            g.wall(x, -0.029, z + 0.774, 2.147, 1.657, 201 if (i + j) % 3 else 207)
            g.b(x, -0.068, z + 0.797, 0.059, 0.129, 1.636, IVORY)
            g.b(x, -0.071, z + 0.692, 2.276, 0.19, 0.09, 198)
            if i % 2 == 0:
                g.b(x, -0.374, z, pitch, 0.826, 0.139, 198)
                g.b(x, -0.739, z + 0.797, pitch, 0.099, 0.116, 204)
                g.b(x, -0.748, z + 0.12, 0.066, 0.074, 0.694, 204)
    for x in (3.377, 21.092, 42.215):
        f.b(x, 6.16, 25.564, 2.093, 2.867, 0.978, 197)
        f.b(x, 6.163, 26.486, 2.327, 3.11, 0.19, 221)
    for a, b in pairwise([*r, r[0]]):
        g, w = edge(f, a, b)
        g.b(w * 0.5, 0.144, 25.575, w, 0.27, 0.181, 229)
    # The standard turf uses two-dimensional grain. The weathering on
    # architectural moss would stretch in lines across this level lawn.
    for a, b in ((0, c - 2.116), (c + 2.116, SPAN)):
        f.flat((a + b) * 0.5, -8.405, 0.066, b - a, 16.599, 2)
        fence(f.at(0, -16.917), a, b, 1.128, 0.102)
        for j in range(round((b - a) / 2)):
            t = (j + 0.5) / round((b - a) / 2)
            if 0.35 < t < 0.58:
                continue
            leaves(
                f,
                a + (b - a) * t,
                -1.11,
                0.087,
                1.905,
                0.683,
                round(112 * a + 749 * t),
                False,
            )
    f.flat(c, -8.504, 0.138, 3.781, 16.969, 105)
    for s in (-1, 1):
        f.flat(c + s * 1.85, -8.481, 0.144, 0.149, 16.962, 106)


def rack(x, y):
    f = F.at(x, y, pi * 0.5)
    for side in (-1, 1):
        u = side * 0.448
        tube(f, u, 0, 0.145, 0.032, 0.694, 228, 8)
        tube(f, u, 0, 0.497, 0.035, 0.124, 186, 8)
        tube(f, u, 0, 0.152, 0.073, 0.044, 204, 8)
        for j in range(4):
            a, b = j * pi / 8, (j + 1) * pi / 8
            f.bar(
                (side * (0.27 + 0.178 * cos(a)), 0, 0.832 + 0.178 * sin(a)),
                (side * (0.27 + 0.178 * cos(b)), 0, 0.832 + 0.178 * sin(b)),
                0.057,
                228,
            )
    f.b(0, 0, 0.987, 0.552, 0.051, 0.057, 204)
    f.b(0, 0, 0.482, 0.893, 0.05, 0.079, 228)


def speedplate(f):
    tube(f, 0, 0, 0.106, 0.043, 3.694, 227)
    f.b(0, -0.05, 2.069, 0.687, 0.064, 1.563, 204)
    for z in (2.452, 3.236):
        f.wall(0, -0.091, z - 0.351, 0.627, 0.709, 222)
        disc(f, 0, -0.096, z, 0.259, 129, 36)
        disc(f, 0, -0.107, z, 0.209, 222, 36)
    f.sign("20", 0, -0.121, 3.147, 0.284, 0.178, 202, 0.16)
    f.sign("ZONE", 0, -0.116, 2.891, 0.431, 0.078, 202, 0.16)
    f.sign("7", -0.104, -0.118, 2.396, 0.079, 0.122, 202, 0.186)
    disc(f,-.033,-.118,2.407,.017,202,12)
    f.sign("5", .041, -.118, 2.396, .081,.122,202,.186)
    f.sign("T", 0.126, -0.123, 2.393, 0.068, 0.096, 202, 0.149)
    for z in (2.221, 3.464):
        f.b(0, 0.056, z, 0.496, 0.052, 0.051, 227)
        tube(f, 0, 0, z, 0.059, 0.061, 204, 7)


def drains(f, x, y):
    f.flat(x, y, 0.158, 0.673, 0.354, DRAIN)
    f.flat(x, y, 0.161, 0.614, 0.292, 110)
    for j in range(10):
        f.flat(x + (j - 4.5) * 0.058, y, 0.164, 0.032, 0.218, 113)
    for u in (-0.268, 0.268):
        f.flat(x + u, y - 0.132, 0.168, 0.034, 0.025, 106)


def cover(f, x, y):
    q = f.at(x, y, 0.141)
    for z, r, m in ((0.157, 0.44, 113), (0.158, 0.412, 110), (0.16, 0.381, 113)):
        for i in range(18):
            a, b = i * tau / 18, (i + 1) * tau / 18
            mesh.tri(
                q.p(0, 0, z),
                q.p(r * cos(a), r * sin(a), z),
                q.p(r * cos(b), r * sin(b), z),
                m,
                q.k,
            )
    for side in (-1, 1):
        for j in range(-4, 5):
            u = j * 0.066
            q.flat(u, side * 0.129, 0.164, 0.041, 0.201 - 0.033 * abs(j), 110)


def ground_line(f, a, b, w, z, m):
    g, length = edge(f, a, b)
    g.flat(length / 2, 0, z, length, w, m)


def street():
    # Existing paint, studs, kerb cuts, lamp posts and bus flag stay in place.
    # Add non-colliding castings and segmented gutters inside the old asphalt.
    west = F.at(-36.51, 59.03, atan2(-2.06, 64.15))
    east = F.at(-36.51, 59.03, atan2(-0.56, 39.59))
    reg = F.at(-28.56, 58.85, atan2(134.0, 11.76))
    for g, x0, x1, sign in (
        (west, -58.281, 0, 1),
        (west, -58.281, 0, -1),
        (east, 0.036, 4.036, 1),
        (east, 12.449, 15.167, 1),
        (east, 19.872, 37.691, 1),
        (east, 0, 14.637, -1),
        (east, 20.026, 38.97, -1),
        (reg, 8.456, 31.894, 1),
        (reg, 8.362, 31.862, -1),
    ):
        n = round((x1 - x0) / 1.108)
        d = (x1 - x0) / n
        for j in range(n):
            x = x0 + (j + 0.498) * d
            g.flat(x, sign * 3.239, 0.155, d - 0.009, 0.107, DRAIN)
            g.flat(x, sign * 3.421, 0.147, d - 0.014, 0.165, 106)
        if n > 6:
            for j in range(max(1, n // 13)):
                u = x0 + (j + 0.434) * (x1 - x0) / max(1, n // 13)
                drains(g, u, sign * 3.098)
    cover(west, -9.114, 1.414)
    cover(west, -32.651, -0.931)
    cover(reg, 13.772, -1.693)
    # Existing crossing studs span the main carriageway. Keep their tactile
    # rectangles untouched. The side street has a separate give-way line.
    for j in range(5):
        for v in (3.592, 3.944):
            reg.flat(v, -0.308 - 0.591 * j, 0.159, 0.159, 0.336, 107)
    for a, b in (
        ((5.78, 1.717), (7.836, 0.821)),
        ((5.78, 1.717), (7.836, 2.613)),
        ((7.836, 0.821), (7.836, 2.613)),
    ):
        ground_line(reg, (a[0], -a[1]), (b[0], -b[1]), 0.121, 0.161, 107)
    for j in range(4):
        reg.flat(5.121 + j * 4.261, 0.038, 0.157, 1.552, 0.09, 107)
    # Racks and the small sign face the traffic entering Regent Road.
    for i in range(4):
        rack(-35.377 + i * 0.839, 63.098 - 0.027 * i)
    speedplate(F.at(-32.317, 68.404, -0.086))
    # Keep clear gaps at the crossing and around the stop. No second bus flag.
    for a, b in ((-26.593, -21.816), (-16.378, -11.517)):
        for i in range(4):
            west.flat(a + (i + 0.49) * (b - a) * 0.25, -1.016, 0.159, 0.68, 0.052, 108)
    for x in (-26.592, -11.521):
        for i in range(3):
            west.flat(x, -1.329 - 0.657 * i, 0.162, 0.067, 0.417, 108)
    west.flat(-19.042, -2.964, 0.159, 15.139, 0.161, 108)
    letters(
        casting(west.at(-17.273, -1.903, pi)),
        "BUS",
        0,
        0,
        0.161,
        1.41,
        1.263,
        108,
        road=True,
        weight=0.092,
    )
    letters(
        casting(west.at(-19.329, -1.903, pi)),
        "STOP",
        0,
        0,
        0.161,
        1.557,
        1.252,
        108,
        road=True,
        weight=0.094,
    )
    stop = F.at(-56.389, 54.09, pi - 0.032)
    stop.wall(0, -0.087, 1.108, 0.297, 0.519, 222)
    stop.wall(0, -0.096, 1.541, 0.292, 0.067, 225)
    for k in range(9):
        stop.wall(0, -0.103, 1.164 + k * 0.038, 0.247, 0.012, 204 if k % 3 else 215)
    stop.wall(0, -0.056, 2.545, 0.508, 0.413, 222)
    stop.sign("BROCKWELL", 0, -0.067, 2.802, 0.429, 0.057, 204, 0.129)
    stop.sign("LIDO", 0, -0.066, 2.699, 0.224, 0.063, 204, 0.127)
    disc(stop, 0, -0.068, 3.112, 0.116, 225, 20)
    disc(stop, 0, -0.079, 3.112, 0.084, 222, 20)
    stop.wall(0, -0.086, 3.093, 0.261, 0.043, 185)

    # The mapped pavement ends short of each building. Close the back of
    # the path without laying a slab over the drainage or tactile paving.
    def patch(points):
        poly = F.outline(points)
        mesh.cap(mesh.plan(poly, 0.13), 105, F.k)

    patch(
        [
            (-92.204, 65.722),
            (-48.817, 64.814),
            (-32.392, 64.821),
            (-32.106, 67.836),
            (-46.116, 67.941),
            (-92.258, 69.514),
        ]
    )
    patch([(-32.531, 66.875), (-31.521, 87.775), (-33.516, 87.705), (-35.133, 66.533)])
    patch([(-23.517, 66.921), (2.086, 67.225), (2.31, 68.149), (-22.98, 69.551)])


def run():
    records = {
        a[0]: a for a in district.data()["buildings"] if a[0] in (PUB, MEATH, WEST)
    }
    assert len(records) == 3
    pub(records[PUB])
    garden(P)
    terrace(records[WEST])
    meath(records[MEATH])
    street()
