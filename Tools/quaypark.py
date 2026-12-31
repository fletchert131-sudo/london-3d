"""Bazalgette Embankment in the west approach frame of Blackfriars Bridge.

The abutment, stone river wall, sixteen mature trees and both kiosks in
the core remain in place. The new paving joins Paul's Walk below the arch.
See Tests/CityAtlas.md for the survey, references and interpretation.
"""

from itertools import pairwise
from math import atan2, cos, dist, pi, sin, tau
from random import Random

import mesh
import shapely as sh
from cubitt import VIEW
from fulham import Frame
from riverside import crown, spray

Q = Frame(VIEW.x, VIEW.y, VIEW.a, 60690)
FLAGS, GRANITE, DRAIN, SETT = 105, 106, 110, 111
STONE, PALE, SLATE, IRON, GLASS, PLANT, SOIL = 171, 172, 175, 178, 191, 194, 174
BRONZE, RUST, HONEY, TIMBER, WHITE, STEEL, BASALT, METAL = (
    181,
    184,
    193,
    208,
    222,
    227,
    228,
    229,
)

CAMERAS = [
    Q.view(
        "Bazalgette Embankment from the Thames", (-113, -8, 77), (-123, 85, 1.8), 55
    ),
    Q.view("The Blackfriars gardens", (-66, 65, 12), (-48.31, 98.31, 1.21), 58),
    Q.view("Paul's Walk", (-45.19, 94.63, 1.92), (-20.23, 101.17, 2.34), 63),
    Q.view("The new terraces", (-67.19, 90.41, 2.05), (-78.134, 89.956, 2.28), 57),
    Q.view("Waterwall", (-150, 79.4, 2.12), (-145.12, 91.65, 4.48), 56),
    Q.view("The western court", (-196.18, 80.86, 2.12), (-204.54, 90.14, 2.55), 63),
    Q.view("The river wall", (-142, 55, 1.92), (-152.69, 73.121, -0.94), 58),
]

# The reduced line in city.bin follows the surveyed corners of 1359837168.
# Keep the coping centred on the built edge, even at the oblique west return.
SHORE = [
    (-230.12, 92.44),
    (-213.849, 70.527),
    (-207.738, 66.139),
    (-202.598, 65.007),
    (-190.028, 67.047),
    (-36.181, 92.014),
    (-19.96, 92.689),
]
# Ways 1467071648, 1467062012, 1469451396-8, 1467068022 and 39509184.
LOW = [
    (-215.407, 98.437),
    (-215.503, 95.844),
    (-197.595, 72.964),
    (-154.949, 76.861),
    (-82.06, 86.216),
    (-35.525, 94.172),
    (-25.812, 101.787),
]
HIGH = [
    (-235.41, 98.37),
    (-163.10, 99.22),
    (-141.937, 99.744),
    (-135.902, 97.204),
    (-109.883, 97.564),
    (-99.246, 98.25),
    (-88.829, 98.481),
    (-80.435, 99.641),
    (-37.735, 104.56),
    (-19.255, 107.612),
]
PAUL = [(-37.7, 100.543), (-25.8, 101.8), (-21.3, 102), (-9, 102.327)]
CROSS = [(-114.752, 97.493), (-114.307, 93.292), (-113.809, 88.553), (-113.13, 82.218)]
STEPS = [(-25.812, 101.787), (-25.724, 97.488), (-18.334, 97.572), (-18.354, 91.16)]
BYPASS = [
    [(-103.9, 83.92), (-97.91, 85.931), (-93.9, 86.041), (-86, 85.81)],
    [(-95, 98.34), (-91.02, 96.322), (-88.917, 96.49), (-85.314, 98.894)],
]
WALKS = [LOW, HIGH, PAUL, CROSS, STEPS, *BYPASS]
# Exclude the service road spur, and stop behind the bridge stair.
APRON = sh.Polygon(
    [
        *SHORE,
        (-17.08, 92.811),
        (-17.08, 100.875),
        (-35.921, 100.721),
        (-82.33, 100.025),
        (-110.156, 98.878),
        (-149.628, 98.071),
        (-185.571, 97.43),
        (-186.155, 95.928),
        (-187.104, 95.17),
        (-188.84, 95.08),
        (-190.22, 96.24),
        (-190.321, 97.291),
        (-233.113, 96.444),
    ]
)
PATHS = sh.union_all([sh.LineString(p).buffer(1.335, quad_segs=4) for p in WALKS])
# Values are the bases of retained trunks from the current binary.
RETAINED = [
    (-72.66, 92.56),
    (-76.15, 95.62),
    (-90.23, 98.38),
    (-96.63, 84.08),
    (-107.28, 86.79),
    (-110.05, 91.89),
    (-124.67, 95.7),
    (-124.72, 82.03),
    (-174.35, 71.29),
    (-184.51, 72.83),
    (-199.03, 77.2),
    (-206.14, 68.14),
    (-207.71, 70.43),
    (-210.42, 79.86),
    (-215.15, 77.05),
    (-221.32, 90.6),
]
# Centre-lines of the three masonry terraces. Planting rises away from the water.
BEDS = [
    (
        [(-198, 82), (-190, 80.14), (-179, 81.29), (-163, 82.15), (-154, 82.72)],
        3.65,
        0.486,
    ),
    ([(-196, 86.213), (-184, 84.933), (-167, 86.12), (-153, 87.15)], 4.136, 0.973),
    ([(-178, 92.73), (-165, 93.162), (-155, 93.198)], 4.81, 1.483),
    ([(-138, 83.76), (-130, 85.139), (-122, 85.762), (-118.355, 86.03)], 3.82, 0.55),
    ([(-137, 91.263), (-126, 91.642), (-118.6, 91.438)], 4.867, 1.055),
    (
        [
            (-110.311, 89.42),
            (-100.405, 90.747),
            (-91.772, 90.834),
            (-82.321, 91.012),
            (-72.34, 92.515),
            (-61.442, 94.41),
        ],
        3.257,
        0.509,
    ),
    (
        [
            (-109.919, 93.824),
            (-101, 94.017),
            (-93.341, 94.085),
            (-82.026, 95.134),
            (-71.892, 96.343),
            (-61.239, 98.085),
        ],
        3.39,
        0.991,
    ),
    (
        [
            (-58.55, 97.291),
            (-52.28, 97.397),
            (-46.49, 98.52),
            (-39.71, 98.89),
            (-34.562, 99.078),
        ],
        3.752,
        0.473,
    ),
]


def between(a, b, index=0):
    return Q.at(
        0.5 * (a[0] + b[0]), 0.5 * (a[1] + b[1]), atan2(b[1] - a[1], b[0] - a[0]), index
    ), dist(a, b)


def cap(poly, z, m, index=0):
    for p in sh.get_parts(poly.simplify(0.0035)):
        if p.area < 0.003:
            continue
        rings = [
            [Q.p(*xy, z) for xy in list(r.coords)[:-1]]
            for r in (p.exterior, *p.interiors)
        ]
        mesh.cap(rings, m, Q.k + index)


def riser(poly, z, t, m, index=0):
    for p in sh.get_parts(poly.simplify(0.0035)):
        if p.area < 0.003:
            continue
        for r in (p.exterior, *p.interiors):
            xy = list(r.coords)[:-1]
            mesh.shell(
                [Q.p(*q, z) for q in xy], [Q.p(*q, t) for q in xy], m, Q.k + index
            )


def ground():
    # Ramp-free route from Victoria Embankment around the river corner to
    # Paul's Walk. Two wider paved passing places weave round legacy trees.
    cap(APRON, 0.116, FLAGS)
    riser(APRON, 0.024, 0.116, GRANITE)
    path = sh.union_all(
        [
            sh.LineString(p).buffer(w, quad_segs=5, join_style="round")
            for p, w in zip(
                WALKS, (2.134, 1.784, 2.161, 1.78, 1.519, 1.742, 1.628), strict=True
            )
        ]
    ).intersection(APRON)
    cap(path, 0.148, GRANITE)
    cap(path.buffer(-0.137), 0.157, FLAGS)
    edge = sh.LineString(SHORE).buffer(0.62, cap_style="flat").intersection(APRON)
    cap(edge, 0.162, GRANITE)
    # Radial joints mark the western plaza over the shaft. Narrow bands of
    # setts and inset ironwork follow the shift of the river wall.
    centre = sh.Point(-187.634, 87.215)
    for i in range(4):
        d = 3.18 + 2.271 * i
        band = centre.buffer(d, quad_segs=22).difference(
            centre.buffer(d - 0.116, quad_segs=22)
        )
        cap(band.intersection(APRON).difference(path), 0.132, GRANITE)
    for x, y, d, w in (
        (-208.12, 82.09, 1.63, 1.02),
        (-188.119, 87.19, 3.07, 2.815),
        (-144.15, 80.34, 1.67, 1.162),
        (-127.313, 81.949, 1.52, 1.13),
        (-79.24, 88.085, 1.29, 0.846),
        (-56.382, 93.48, 1.742, 1.08),
        (-32.134, 97.656, 1.409, 1.042),
        (-23.367, 95.448, 1.228, 1.038),
    ):
        g = Q.at(x, y, 0.152)
        g.flat(0, 0, 0.17, d + 0.151, w + 0.151, GRANITE)
        g.flat(0, 0, 0.177, d, w, DRAIN)
        g.flat(0, 0, 0.187, d - 0.129, w - 0.125, GRANITE)
        for s in (-1, 1):
            g.flat(s * (d * 0.5 - 0.227), 0, 0.197, 0.172, 0.067, DRAIN)
        g.flat(0, 0, 0.197, 0.028, w - 0.067, DRAIN)
    for x, y, w, a in (
        (-155.3, 78.88, 19, 0.130),
        (-129.2, 82.249, 18, 0.13),
        (-99.25, 86.351, 21, 0.129),
        (-77.1, 89.821, 12, 0.171),
        (-48.92, 94.11, 18, 0.171),
    ):
        g = Q.at(x, y, a)
        g.flat(0, 0, 0.174, w, 0.143, DRAIN)
        n = round(w / 0.36)
        for j in range(n):
            g.flat(w * ((j + 0.5) / n - 0.5), 0, 0.185, 0.036, 0.147, GRANITE)
    # Flush apron through the stair approaches. Keep both sides of the
    # cross-path terraced without putting collision geometry across it.
    g = Q.at(-113.99, 90.822, 0.099)
    for s in (-1, 1):
        for j in range(8):
            g.b(
                s * 2.057,
                (j - 3.5) * 0.531,
                0.114,
                1.352,
                0.529,
                0.151 + j * 0.118,
                STONE,
            )
            g.flat(
                s * 2.057,
                (j - 3.5) * 0.531 - 0.223,
                0.268 + j * 0.118,
                1.349,
                0.079,
                GRANITE,
            )
        g.bar((s * 1.727, -2.044, 1.161), (s * 1.727, 2.03, 2.038), 0.065, METAL)
        for j in range(3):
            g.b(
                s * 1.727,
                1.987 * (j - 1),
                0.212 + 0.421 * j,
                0.047,
                0.051,
                0.988,
                METAL,
            )


def seat(g, w, back=False):
    # Independent timber boards sit on two dark legs with a third on long runs.
    for x in [-0.38 * w, 0, 0.38 * w] if w > 2.9 else [-0.316 * w, 0.316 * w]:
        g.b(x, 0, 0.111, 0.113, 0.449, 0.367, BASALT)
        g.b(x, 0, 0.448, 0.079, 0.622, 0.076, IRON)
    for j in range(5):
        g.b(0, (j - 2) * 0.127, 0.511, w, 0.112, 0.102, TIMBER if j % 3 else BRONZE)
    for x in (-w * 0.398, w * 0.398):
        for j in range(5):
            g.flat(x, (j - 2) * 0.127, 0.618, 0.029, 0.026, STEEL)
        if back:
            g.bar((x, 0.239, 0.49), (x, 0.337, 1.046), 0.059, METAL)
            g.bar((x, -0.242, 0.808), (x, 0.292, 0.808), 0.039, METAL)
            g.bar((x, -0.197, 0.59), (x, -0.197, 0.811), 0.046, METAL)
    if back:
        for j in range(3):
            g.b(0, 0.232 + j * 0.026, 0.739 + 0.113 * j, w, 0.071, 0.099, TIMBER)


SEATS = [
    (-49.19, 97.801, 3.536, 0.034, False),
    (-58.378, 100.356, 3.381, 0.119, False),
    (-39.65, 97.457, 3.033, 0.13, False),
    (-69.677, 90.813, 3.178, 0.139, True),
    (-81.815, 89.012, 3.479, 0.011, True),
    (-101.544, 88.745, 3.336, 0.094, False),
    (-120.87, 83.43, 2.854, 0.099, True),
    (-132.849, 82.186, 3.17, 0.136, True),
    (-158.577, 80.181, 3.208, 0.071, True),
    (-168.43, 79.627, 3.255, 0.056, False),
    (-180.619, 78.989, 3.489, 0.092, True),
    (-192.24, 78.752, 2.695, -0.16, True),
    (-210.028, 85.412, 2.741, -0.912, False),
]


def lamp(x, y):
    # Restored Victorian mooring pier, paired marine scrolls and opal globe.
    g = Q.at(x, y, 0.021, 2)
    g.b(0, 0, 0.052, 1.258, 0.623, 0.217, SLATE)
    g.b(0, 0, 0.267, 1.13, 0.537, 0.897, STONE)
    g.b(0, 0, 1.162, 1.271, 0.597, 0.134, PALE)
    for z, h, r, m in (
        (1.288, 0.114, 0.294, BASALT),
        (1.402, 0.137, 0.235, IRON),
        (1.517, 1.492, 0.118, BASALT),
        (2.882, 0.184, 0.201, BRONZE),
        (3.041, 1.986, 0.082, BASALT),
        (4.969, 0.147, 0.136, IRON),
        (5.103, 0.104, 0.219, BRONZE),
        (5.207, 0.076, 0.333, IRON),
    ):
        mesh.shaft(*g.p(0, 0, z), h, r, m, g.k, 10)
    for s in (-1, 1):
        for j in range(13):

            def pt(k, s=s):
                t = k / 13
                return (
                    s * (0.133 + 0.109 * sin(2 * t * pi) + 0.161 * sin(t * pi)),
                    0,
                    1.489 + 1.424 * t,
                )

            g.bar(pt(j), pt(j + 1), 0.129 - j * 0.005, BASALT)
        g.b(s * 0.245, 0, 1.496, 0.246, 0.241, 0.174, IRON)
        g.b(s * 0.224, -0.126, 1.663, 0.037, 0.031, 0.046, BRONZE)
        g.bar((s * 0.065, 0, 2.701), (s * 0.263, 0, 2.91), 0.082, BASALT)
    rings = [
        mesh.ring(*g.p(0, 0, 5.275 + h), r, 12)
        for h, r in (
            (0, 0.174),
            (0.126, 0.289),
            (0.29, 0.337),
            (0.477, 0.291),
            (0.597, 0.168),
        )
    ]
    mesh.loft(rings, HONEY, g.k)
    for z, h, r, m in (
        (5.857, 0.064, 0.216, IRON),
        (5.921, 0.132, 0.098, BASALT),
        (6.053, 0.171, 0.044, BRONZE),
    ):
        mesh.shaft(*g.p(0, 0, z), h, r, m, g.k, 8)


def ring(g, y, z, r, w, mat, n=16):
    def q(j):
        return (r * cos(j * tau / n), y, z + r * sin(j * tau / n))

    for j in range(n):
        g.bar(q(j), q(j + 1), w, mat)


def lion(g):
    # A small cast bronze mask and suspended ring below the parapet.
    g.b(0, -0.117, -1.56, 0.891, 0.187, 0.968, BRONZE)
    for j in range(15):
        t = j * tau / 15
        g.bar(
            (0.261 * cos(t), -0.398, -1 + 0.274 * sin(t)),
            (0.493 * cos(t), -0.262, -1 + 0.448 * sin(t)),
            0.142,
            BRONZE,
        )
    g.b(0, -0.346, -1.173, 0.492, 0.298, 0.466, BRONZE)
    for s in (-1, 1):
        g.b(s * 0.121, -0.509, -0.986, 0.068, 0.037, 0.071, IRON)
        g.b(s * 0.108, -0.534, -1.219, 0.178, 0.16, 0.151, BRONZE)
    g.b(0, -0.605, -1.122, 0.101, 0.08, 0.068, IRON)
    ring(g, -0.522, -1.449, 0.259, 0.047, BRONZE)


def edge():
    # Open railing 1467972265 returns around the west point. A solid
    # coping and separated rail follow the long eastern face.
    for j, (a, b) in enumerate(pairwise(SHORE)):
        g, w = between(a, b, 1)
        g.b(0, -0.058, -0.586, w + 0.035, 0.219, 0.748, STONE)
        g.b(0, -0.129, -0.207, w + 0.03, 0.187, 0.249, SLATE)
        g.b(0, -0.003, 0.099, w + 0.053, 0.288, 0.182, PALE)
        n = max(1, round(w / 1.793))
        bay = w / n
        if j < 4:
            for z in (0.417, 1.249):
                g.b(0, 0.003, z, w + 0.018, 0.059, 0.058, BASALT)
            for i in range(n):
                u = w * ((i + 0.5) / n - 0.5)
                for r in range(9):
                    g.b(u + (r - 4) * bay * 0.1, 0.003, 0.265, 0.027, 0.026, 1, BASALT)
        else:
            for i in range(n):
                u = w * ((i + 0.5) / n - 0.5)
                g.b(u, -0.076, 0.253, bay - 0.014, 0.376, 0.672, STONE)
                g.b(u, -0.076, 0.924, bay - 0.018, 0.423, 0.107, PALE)
                g.b(u, -0.138, 0.263, bay - 0.019, 0.307, 0.087, SLATE)
            g.b(0, -0.082, 1.239, w + 0.042, 0.073, 0.073, STEEL)
        for i in range(n + 1):
            if j and i == 0:
                continue
            x = w * (i / n - 0.5)
            g.b(
                x,
                -0.043,
                0.278 if j < 4 else 0.983,
                0.073,
                0.092,
                0.988 if j < 4 else 0.315,
                BASALT,
            )
            g.b(x, -0.043, 1.256, 0.101, 0.132, 0.039, BRONZE)

    def station(x):
        a, b = next((a, b) for a, b in pairwise(SHORE) if a[0] <= x <= b[0])
        angle = atan2(b[1] - a[1], b[0] - a[0])
        return Q.at(x, a[1] + (x - a[0]) * (b[1] - a[1]) / (b[0] - a[0]), angle, 2)

    for x in (
        -225.19,
        -217.41,
        -201.78,
        -188.74,
        -170.667,
        -152.69,
        -134.72,
        -116.74,
        -98.77,
        -80.798,
        -62.82,
        -44.85,
        -26.88,
    ):
        lion(station(x))
    for x in (-221.93, -174.722, -131.674, -83.583):
        g = station(x)
        g.b(0, -0.028, 0.481, 0.793, 0.317, 0.791, WHITE)
        g.b(0, -0.043, 0.513, 0.735, 0.357, 0.731, RUST)
        ring(g, 0.169, 0.868, 0.252, 0.139, WHITE, 18)
        ring(g, 0.238, 0.868, 0.247, 0.078, RUST, 18)


def furniture():
    for x, y, w, a, b in SEATS:
        seat(Q.at(x, y, a, 3), w, b)
    # Western four on their surveyed bases. Align the eastern two behind the
    # upper path so both mapped paths stay open on the flat model datum.
    for x, y in [
        (-212.512, 96.649),
        (-190.984, 97.014),
        (-170.555, 97.288),
        (-150.532, 97.818),
        (-130.574, 98.889),
        (-110.945, 99.264),
    ]:
        lamp(x, y)
    for x, y in [(-73.709, 94.287), (-196.694, 71.262), (-138.754, 88.275)]:
        g = Q.at(x, y, 0.178, 3)
        for z, r, h, m in (
            (0.096, 0.282, 0.124, BASALT),
            (0.215, 0.269, 0.743, METAL),
            (0.925, 0.291, 0.063, IRON),
            (0.988, 0.276, 0.037, BRONZE),
        ):
            mesh.shaft(*g.p(0, 0, z), h, r, m, g.k, 10)
        g.b(0, 0, 1.023, 0.243, 0.128, 0.012, IRON)
    # Plinths and two metal vent stacks at the western end.
    for x, y, z in [(-218.197, 85.564, 5.274), (-223.572, 88.5, 6.136)]:
        g = Q.at(x, y, -0.91, 3)
        for h, r, t, m in (
            (0.091, 0.715, 0.25, STONE),
            (0.337, 0.569, z - 0.34, BRONZE),
            (z, 0.573, 0.923, BASALT),
            (z + 0.922, 0.622, 0.142, BRONZE),
        ):
            mesh.shaft(*g.p(0, 0, h), t, r, m, g.k, 20)
        for j in range(8):
            mesh.shaft(*g.p(0, 0, z + 0.089 + j * 0.109), 0.039, 0.603, METAL, g.k, 20)
        for j in range(17):
            f = g.at(0, 0, tau * j / 17)
            f.b(0, -0.571, 0.357, 0.026, 0.032, z - 0.36, STEEL)
    # Narrow lights on the garden side wash the promenade, set back from
    # the water so the long view along the handrail stays uninterrupted.
    for x, y in [
        (-195.641, 76.457),
        (-173.226, 78.742),
        (-152.564, 80.652),
        (-119.604, 84.422),
        (-99.583, 88.475),
        (-78.134, 89.956),
        (-59.823, 94.233),
        (-37.461, 97.726),
    ]:
        g = Q.at(x, y, 0.117, 3)
        for z, t, r in (
            (0.081, 0.29, 0.137),
            (0.362, 3.732, 0.069),
            (4.086, 0.463, 0.048),
        ):
            mesh.shaft(*g.p(0, 0, z), t, r, BASALT, g.k, 8)
        g.b(0, -0.154, 4.518, 0.143, 0.593, 0.093, METAL)
        g.flat(0, -0.265, 4.512, 0.119, 0.324, HONEY)


def stages():
    # Five dark cast forms. The twin overlooks remain against the river wall.
    for x, h, w in [(-163.918, 5.326, 4.425), (-135.062, 4.655, 3.926)]:
        g = Q.at(x, 65.007 + (x + 202.598) * 0.162287, 0.160873, 4)
        g.b(0, -0.136, -3.678, w, 0.559, h + 3.678, BASALT)
        for side in (-1, 1):
            g.b((w * 0.5 - 0.205) * side, 0.573, 0.124, 0.412, 1.08, h - 0.13, BASALT)
        g.b(0, 0.782, 0.127, w, 1.316, 0.371, BASALT)
        for j in range(6):
            g.b(0, 0.313 + 0.162 * j, 0.494, w - 0.862, 0.143, 0.07, METAL)
        g.b(0, 0.116, h - 0.138, w, 0.711, 0.158, METAL)
    # Stage, a recessed seat facing west. Zig Zag folds around the west lawn.
    g = Q.at(-118.15, 90.153, -pi / 2, 4)
    g.b(0, 0, 0.104, 4.526, 0.366, 4.996, BASALT)
    g.b(2.116, -0.718, 0.116, 0.311, 1.766, 4.989, BASALT)
    g.b(0, -0.682, 0.116, 4.506, 1.248, 0.46, BASALT)
    for a, b in pairwise(
        [(-184.985, 90.272), (-185.916, 93.606), (-181.044, 93.755), (-180.473, 90.78)]
    ):
        f, w = between(a, b, 4)
        f.b(0, 0, 0.116, w + 0.217, 0.381, 4.846, BASALT)
        f.b(0, 0.413, 0.115, w, 0.875, 0.439, BASALT)
    # Ribbed face and shallow runnel. Reflected light breaks into narrow
    # filaments in the channels. The water is static.
    g = Q.at(-145.121, 91.657, 0.072, 4)
    g.b(0, 0, 0.116, 5.03, 0.601, 8.8, BASALT)
    g.b(-2.39, 0.637, 0.12, 0.262, 1.588, 8.793, BASALT)
    g.b(0, -0.674, 0.092, 5.509, 1.91, 0.182, SLATE)
    g.flat(0, -0.945, 0.279, 4.963, 1.153, GLASS)
    g.wall(0, -0.31, 0.247, 4.722, 8.376, GLASS)
    rng = Random(8827)
    for i in range(38):
        x = (i - 18.5) * 0.1225
        g.b(x, -0.337, 0.277, 0.059, 0.094, 8.363, BASALT)
        for j in range(3):
            g.wall(
                x + 0.051,
                -0.354,
                0.296 + j * 2.71 + rng.uniform(0.012, 0.71),
                rng.uniform(0.012, 0.023),
                rng.uniform(0.47, 1.83),
                METAL,
            )
    g.b(0, -0.362, 8.647, 4.934, 0.176, 0.096, METAL)


def cabins():
    # Dress the two retained shells. Both existing flat roofs finish at 4.36 m.
    # No operator or opening hours are assumed for the circular kiosk.
    points = [
        (-208.495, 92.818),
        (-208.42, 91.44),
        (-207.859, 90.183),
        (-206.874, 89.218),
        (-205.611, 88.679),
        (-204.239, 88.623),
        (-202.929, 89.066),
        (-201.881, 89.953),
        (-201.211, 91.16),
        (-201.035, 92.525),
        (-201.359, 93.867),
        (-202.678, 95.424),
        (-203.942, 95.973),
        (-205.99, 95.862),
        (-207.194, 95.182),
        (-208.067, 94.119),
    ]
    p = sh.Polygon(points)
    riser(p.buffer(0.235, join_style="mitre"), 3.819, 4.487, METAL, 5)
    cap(p.buffer(0.235, join_style="mitre"), 4.487, SLATE, 5)
    cap(p, 4.502, BASALT, 5)
    for j, (a, b) in enumerate(pairwise(points + points[:1])):
        g, w = between(a, b, 5)
        g.b(0, -0.058, 0.118, w + 0.031, 0.163, 3.731, TIMBER)
        g.flat(0, -0.174, 3.807, w, 0.111, HONEY)
        for i in range(8):
            g.b(w * ((i + 0.5) / 8 - 0.5), -0.166, 0.246, 0.071, 0.067, 3.538, BRONZE)
        if 1 <= j <= 8 or j == 11:
            z = 0.229 if j in (1, 8, 11) else 1.152
            g.b(0, -0.211, z, w - 0.06, 0.084, 3.193 - z, BASALT)
            g.wall(0, -0.263, z + 0.119, w - 0.217, 2.977 - z, GLASS)
            g.b(0, -0.289, z + 0.039, 0.054, 0.056, 3.132 - z, IRON)
            if z < 1:
                g.b(0.16, -0.356, 1.029, 0.032, 0.053, 0.497, BRONZE)
            else:
                g.b(0, -0.321, 1.026, w + 0.102, 0.616, 0.129, TIMBER)
    # Service block also carries a short railing on its upper plane.
    util = [
        (-230.064, 96.52),
        (-226.989, 93.146),
        (-218.168, 94.017),
        (-217.027, 96.816),
    ]
    cap(sh.Polygon(util), 4.39, GRANITE, 5)
    for j, (a, b) in enumerate(pairwise(util + util[:1])):
        g, w = between(a, b, 5)
        for z, h, m in (
            (0.133, 0.464, SLATE),
            (0.597, 3.419, STONE),
            (4.016, 0.296, PALE),
        ):
            g.wall(0, -0.031, z, w, h, m)
        n = round(w / 0.673)
        for i in range(n):
            x = w * ((i + 0.5) / n - 0.5)
            g.b(x, -0.062, 0.613, 0.041, 0.125, 3.385, METAL)
            g.b(x, 0, 4.369, 0.048, 0.061, 1.034, BASALT)
        for z in (4.663, 5.377):
            g.b(0, 0, z, w, 0.054, 0.046, BASALT)
        if j == 3:
            for u in (-5.051, -3.557, 3.913):
                g.b(u, -0.149, 0.141, 1.32, 0.069, 2.847, METAL)
                for l in range(20):
                    g.wall(u, -0.19, 0.413 + 0.118 * l, 1.116, 0.042, BASALT)
                g.b(u + 0.408, -0.231, 1.117, 0.043, 0.071, 0.48, STEEL)


def seatmask():
    return sh.union_all(
        [
            sh.LineString(
                [(x + s * cos(a) * w * 0.5, y + s * sin(a) * w * 0.5) for s in (-1, 1)]
            ).buffer(0.473, quad_segs=3)
            for x, y, w, a, _ in SEATS
        ]
    )


def planting():
    rng = Random(1326253)
    # Exclude room for all approaches, existing trunks and the furniture
    # before building the curved edges. The planting runs have stone coping.
    clear = sh.union_all(
        [
            PATHS,
            seatmask(),
            sh.box(-120.053, 87.66, -116.717, 92.62),
            sh.box(-186.45, 89.99, -179.822, 94.19),
            sh.box(-115.477, 87.901, -112.158, 93.499),
            sh.box(-74.112, 93.869, -73.3, 94.678),
            sh.box(-139.107, 87.966, -138.382, 88.633),
        ]
    )
    old = sh.MultiPoint(RETAINED)
    beds = []
    for points, w, h in BEDS:
        p = sh.LineString(points).buffer(0.5 * w, quad_segs=8)
        p = p.difference(clear).buffer(-0.214, quad_segs=3).buffer(0.214, quad_segs=3)
        for part in sh.get_parts(p):
            if part.area < 2.34:
                continue
            z = 0.115 + h
            inner = part.buffer(-0.217, quad_segs=4)
            riser(part, 0.098, z - 0.091, STONE, 6)
            riser(part, z - 0.091, z, PALE, 6)
            cap(part.difference(inner), z, PALE, 6)
            riser(inner, z - 0.074, z, STONE, 6)
            # Tree pits keep low branches and the existing trunks clear.
            inset = old.buffer(0.437, quad_segs=6)
            cap(inner.difference(inset), z - 0.071, PLANT, 6)
            cap(inner.intersection(inset), z - 0.087, SETT, 6)
            riser(inner.intersection(inset), z - 0.087, z - 0.071, GRANITE, 6)
            beds.append((inner, z - 0.072))
    # The five mapped January 2026 trees at the bridge, then additional
    # trees on the surveyed green terraces. Count includes the retained grove.
    places = [
        (-55.034, 97.105),
        (-34.644, 99.355),
        (-58.455, 97.089),
        (-43.844, 98.455),
        (-47.719, 99.809),
    ]
    for poly, z in beds:
        if poly.is_empty:
            continue
        a, b, c, d = poly.bounds
        for _ in range(int(poly.area * 1.19)):
            x, y = rng.uniform(a, c), rng.uniform(b, d)
            if not sh.contains_xy(poly, x, y):
                continue
            h = rng.uniform(0.21, 0.661)
            near_tree = old.distance(sh.Point(x, y)) < 0.608
            for j in range(9):
                u = j * 2.414 + x
                stem = Q.p(x + 0.115 * cos(u), y + 0.115 * sin(u), z)
                spray(
                    stem,
                    u,
                    rng.uniform(0.67, 1.29) * h,
                    rng.uniform(0.377, 1.392),
                    rng.uniform(0, pi),
                    Q.k + 7 + j % 3,
                )
            if rng.random() < 0.33 and not near_tree:
                for j in range(5):
                    u = j * 2.41 + x
                    # Alternating curved blades among the larger leaves.
                    bx = x + 0.14 * cos(u)
                    by = y + 0.14 * sin(u)
                    mesh.tri(
                        Q.p(x, y, z),
                        Q.p(x + 0.037 * cos(u + 2), y + 0.037 * sin(u + 2), z),
                        Q.p(bx, by, z + h * 1.36),
                        194,
                        Q.k + 7,
                    )

    def candidates():
        zones = []
        for poly, z in beds:
            if not poly.is_empty:
                zones.append(poly.buffer(-0.19, quad_segs=3))
        valid = sh.union_all(zones).difference(old.buffer(1.908))
        for j in range(7000):
            p = (rng.uniform(-198, -33), rng.uniform(78, 100))
            if sh.contains_xy(valid, *p) and all(
                dist(p, r) > (3.362 if j < 3000 else 2.291) for r in places
            ):
                yield p

    for p in candidates():
        places.append(p)
        if len(places) == 55:
            break
    assert len(places) == 55
    for i, (x, y) in enumerate(places):
        z = next((z for poly, z in beds if sh.contains_xy(poly, x, y)), 0.118)
        h = rng.uniform(4.712, 7.36)
        if x > -68:
            h *= 0.876
        r = rng.uniform(0.193, 0.282) * h
        crown(
            *Q.p(x, y, z - 0.042),
            h,
            r * 0.437 if i == 1 else r,
            Q.k + 8 + i % 2,
            small=True,
            stem_limit=0.082,
        )
        if i % 3 == 0:
            g = Q.at(x, y, 0.123, 8)
            for s in (-1, 1):
                g.b(0.201 * s, 0, z, 0.057, 0.056, 1.131, TIMBER)
            g.b(0, 0, z + 0.972, 0.446, 0.062, 0.074, BASALT)


def landing():
    # Junction with Paul's Walk. Match the stair alignment on the existing
    # ground datum. Keep the approach open, without a false flight through
    # the already modelled bridge deck.
    g = Q.at(-22.304, 97.541, 0.011, 3)
    for j in range(11):
        x = (j - 5) * 0.374
        g.flat(x, 0, 0.172, 0.322, 2.643, GRANITE)
        g.flat(x + 0.143, 0, 0.184, 0.044, 2.558, FLAGS)
    for j in range(7):
        x = (j - 3) * 0.197
        for i in range(3):
            g.flat(x + 2.76, 0.122 * (i - 1), 0.196, 0.057, 0.052, DRAIN)
    for x in (-2.16, 0, 2.16):
        g.b(x, -1.519, 0.111, 0.063, 0.063, 1.085, METAL)
        g.b(x, -1.519, 0.137, 0.144, 0.142, 0.103, BASALT)
    for z in (0.651, 1.163):
        g.b(0, -1.519, z, 4.633, 0.062, 0.06, METAL)
    # Ground-level locator beside the gardens, facing the river path.
    h = Q.at(-32.733, 99.041, 0.104, 3)
    h.b(0, 0, 0.112, 1.429, 0.171, 0.737, SLATE)
    h.b(0, 0, 0.842, 1.542, 0.334, 0.147, PALE)
    h.b(0, -0.101, 0.274, 1.354, 0.054, 0.422, BASALT)
    h.sign("BAZALGETTE", 0, -0.142, 0.538, 1.203, 0.111, WHITE)
    h.sign("EMBANKMENT", 0, -0.142, 0.362, 1.208, 0.116, WHITE)


def run():
    ground()
    edge()
    furniture()
    stages()
    landing()
    cabins()
    planting()
