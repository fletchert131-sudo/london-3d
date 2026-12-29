"""Mansion House, mapped way 33695114. Metres, north portico at the origin.

The TfL heritage statement (photos 1–2, section A–A and floor plans), Historic
England 1064604 and the City's visitor guide inform the elevations. The relief,
roof furniture, lighting and tiny fittings are interpretations for this scale.
"""

from math import atan2, pi, sin, cos, tau, sqrt
from bank_forms import (
    Frame,
    STONE,
    PALE,
    RECESS,
    BRONZE,
    GOLD,
    ROOF,
    SLATE,
    LANTERN,
    BLACK,
    ENAMEL,
    TRIM,
    PANEL,
)
from mesh import loft, quad
from exchange import corinthian

# x runs back to the Egyptian Hall, positive y faces Mansion House Place.
house = Frame(-335.35, 368.06, atan2(-18.82, -6.68), key=1800)
BLUE, SASH, ASHLAR, OAK = 142, 143, 144, 145
axes = [3.16 * (i - 2.5) for i in range(6)]
floor = 3.78
cornice = 16.28


def mould(f, x, y, z, length, rows):
    for offset, d, h, m in rows:
        f.block(x - d * 0.5, y, z + offset, d + 0.037, length, h, m)


def balustrade(f, y0, y1, z, n, rise=0, height=1.07):
    step = (y1 - y0) / n

    def centre(i):
        return y0 + step * i, z + rise * i / n

    for h, w in [(0, 0.178), (height, 0.199)]:
        f.rail((0, y0, z + h), (0, y1, z + rise + h), w, PALE)
    for i in range(n):
        y, q = centre(i + 0.5)
        f.lathe(
            0,
            y,
            [
                (q + r * height, d)
                for r, d in [
                    (0.046, 0.098),
                    (0.17, 0.114),
                    (0.215, 0.087),
                    (0.31, 0.121),
                    (0.427, 0.113),
                    (0.69, 0.053),
                    (0.77, 0.058),
                    (0.84, 0.095),
                    (0.969, 0.096),
                ]
            ],
            STONE,
            8,
        )


def pilaster(f, y):
    f.block(-0.142, y, floor + 0.12, 0.398, 0.947, 11.548, STONE)
    for z, d, h, w in [
        (3.78, 0.56, 0.246, 1.36),
        (4.02, 0.479, 0.207, 1.168),
        (4.23, 0.43, 0.115, 1.095),
        (14.782, 0.43, 0.175, 1.142),
        (15.67, 0.563, 0.268, 1.412),
        (15.935, 0.654, 0.345, 1.568),
    ]:
        f.block(-d * 0.5, y, z, d + 0.016, w, h, PALE)
    for j in range(5):
        u = y + (j - 2) * 0.207
        f.limb((-0.312, u, 14.946), (-0.491, u + (j - 2) * 0.052, 15.614), 0.066, 0.134, PALE, 6)
        f.ball(-0.507, u + (j - 2) * 0.069, 15.597, 0.117, 0.128, 0.131, STONE, 7, 4)


def window(f, y, z, w, h, cap=0, bars=3):
    # Dark reveals, raised stone architrave, putty-white sash and meeting rail.
    f.block(-0.049, y, z - 0.024, 0.157, w + 0.22, h + 0.082, RECESS)
    f.block(-0.138, y, z, 0.035, w, h, SASH)
    for s in [-1, 1]:
        f.block(-0.167, y + s * (w * 0.5 + 0.115), z - 0.079, 0.362, 0.15, h + 0.188, STONE)
        f.block(-0.17, y + s * (w * 0.5 - 0.028), z, 0.07, 0.063, h, ENAMEL)
    for v in (0, h * 0.476, h):
        f.block(-0.184, y, z + v - 0.032, 0.082, w, 0.071, ENAMEL)
    for k in range(1, bars):
        f.block(-0.176, y + (k / bars - 0.5) * w, z, 0.052, 0.033, h, ENAMEL)
    rows = 6 if h > 2.4 else 4
    for i in range(1, rows):
        if i != rows // 2:
            f.block(-0.173, y, z + h * i / rows, 0.051, w, 0.027, ENAMEL)
    f.block(-0.203, y, z - 0.217, 0.436, w + 0.562, 0.171, PALE)
    f.block(-0.159, y, z + h + 0.057, 0.344, w + 0.446, 0.152, STONE)
    if not cap:
        return
    for s in (-1, 1):
        f.block(-0.242, y + s * (w * 0.5 + 0.12), z + h + 0.21, 0.451, 0.214, 0.37, PALE)
        f.disk(-0.487, y + s * (w * 0.5 + 0.12), z + h + 0.352, 0.127, PANEL, 12)
        f.disk(-0.507, y + s * (w * 0.5 + 0.12), z + h + 0.352, 0.073, PALE, 12)
    z += h + 0.574
    f.block(-0.269, y, z, 0.559, w + 0.835, 0.131, PALE)
    r = (w + 0.82) * 0.5
    if cap == 1:
        f.gable(-0.353, y, z + 0.123, r, 0.414, 0.378, STONE)
        for s in (-1, 1):
            f.rail((-0.484, y, z + 0.556), (-0.484, y + s * r, z + 0.128), 0.149, PALE)
    else:
        for j in range(12):

            def a(k):
                t = k / 6 - 1
                return (-0.482, y + t * r, z + 0.152 + 0.361 * (1 - t * t))

            u, v = a(j), a(j + 1)
            f.face(u, v, (-0.482, v[1], z + 0.1), (-0.482, u[1], z + 0.1), STONE)
            f.rail(u, v, 0.14, PALE)


def arched(f, y, r, z, door=False):
    f.block(-0.121, y, 0.167, 0.275, 2 * r, z - 0.148, OAK if door else BLUE)
    f.disk(-0.244, y, z, r, BLUE)
    f.arch(-0.416, y, z, r + 0.018, 0.236, 0.431, STONE, 13)
    for i in range(-3, 4):
        a = i * pi / 8
        f.rail((-0.288, y, z), (-0.291, y + r * sin(a), z + r * cos(a)), 0.035, TRIM)
    for s in (-1, 1):
        f.block(-0.274, y + s * (r + 0.143), 0.175, 0.343, 0.228, z - 0.127, ASHLAR)
    if door:
        f.block(-0.278, y, 0.177, 0.052, r * 2, z - 0.17, OAK)
        for s in [-1, 1]:
            for h in (0.454, 1.23):
                f.block(-0.33, y + s * r * 0.493, h, 0.06, r * 0.754, 0.683, BRONZE)
                f.block(-0.368, y + s * r * 0.493, h + 0.062, 0.061, r * 0.624, 0.56, OAK)
            f.ball(-0.403, y + s * 0.113, 1.126, 0.049, 0.043, 0.043, GOLD, 7, 4)
    else:
        for j in range(-4, 5):
            f.block(-0.277, y + j * r * 0.211, 0.173, 0.06, 0.032, z - 0.137, TRIM)
        for v in [0.663, 1.154, 1.632]:
            f.block(-0.291, y, v, 0.044, r * 2, 0.04, TRIM)
    f.block(-0.283, y, z, 0.124, 2 * r, 0.102, BRONZE)


def podium(f, start, length, n, portico=False):
    span = length / n
    f.block(0.079, start + length * 0.5, 0.094, 0.334, length, 3.69, ASHLAR)
    for i in range(n):
        y = start + (i + 0.5) * span
        for j in range(8):
            z = 0.231 + 0.406 * j
            # Deep mortar beds and staggered vertical joints. The shallow
            # bevel on each top edge catches light from the pavement.
            cuts = [-0.5, -0.173, 0.173, 0.5] if j % 2 else [-0.5, 0, 0.5]
            for left, right in zip(cuts, cuts[1:]):
                mid = y + span * (left + right) / 2
                width = span * (right - left) - 0.031
                f.block(-0.123, mid, z, 0.245, width, 0.36, ASHLAR)
                f.block(-0.097, mid, z + 0.36, 0.186, width - 0.041, 0.018, STONE)
                f.face(
                    (-0.2455, mid - width / 2, z + 0.36),
                    (-0.2455, mid + width / 2, z + 0.36),
                    (-0.19, mid + width / 2, z + 0.378),
                    (-0.19, mid - width / 2, z + 0.378),
                    STONE,
                )
            f.block(-0.132, y, z - 0.046, 0.09, span, 0.066, PANEL)
        arched(
            f.child(-0.084, 0), y, 0.76 if portico else 0.635, 2.046 if portico else 1.905, portico and i == 2
        )
    mould(
        f,
        -0.073,
        start + length * 0.5,
        0,
        length + 0.09,
        [(0.15, 0.35, 0.219, PANEL), (3.393, 0.269, 0.148, STONE), (3.535, 0.434, 0.245, PALE)],
    )


def course(f, l, edge=False):
    # Three fasciae, modillions and stepped corona. Return on the cheeks.
    mould(
        f,
        0,
        l / 2,
        cornice,
        l,
        [
            (0, 0.52, 0.211, PALE),
            (0.204, 0.478, 0.238, STONE),
            (0.433, 0.564, 0.131, PALE),
            (0.558, 0.422, 0.688, ASHLAR),
            (1.239, 0.62, 0.143, PALE),
            (1.375, 0.587, 0.445, STONE),
            (1.807, 0.968, 0.197, PALE),
            (1.991, 1.046, 0.123, STONE),
            (2.101, 1.123, 0.163, PALE),
        ],
    )
    n = round(l / 0.541)
    for i in range(n):
        y = l * (i + 0.5) / n
        f.block(-0.688, y, 17.669, 0.447, 0.234, 0.354, PALE)
        f.block(-0.795, y, 17.636, 0.269, 0.288, 0.115, STONE)
        if edge:
            for d in [-0.077, 0.077]:
                f.disk(-0.943, y + d, 17.756, 0.059, PANEL, 9)


def attic(f, l, n):
    f.block(0.266, l / 2, 18.51, 0.613, l, 3.147, STONE)
    w = l / n
    for j in range(n):
        y = w * (j + 0.5)
        window(f, y, 19.202, 1.482, 1.542)
        f.block(-0.151, j * w, 18.548, 0.417, 0.433, 2.837, PALE)
        f.block(-0.207, j * w, 21.489, 0.582, 0.611, 1.616, STONE)
        f.block(-0.21, j * w, 22.99, 0.709, 0.74, 0.181, PALE)
        balustrade(f.child(-0.228, 0), j * w + 0.212, (j + 1) * w - 0.212, 21.876, 7)
    mould(f, -0.046, l / 2, 0, l, [(21.47, 0.434, 0.239, STONE), (21.699, 0.557, 0.188, PALE)])


def front():
    f = house
    # First floor is raised. Five arches lie below the six front shafts.
    f.block(2.03, 0, 0.113, 4.63, 18.27, 3.667, STONE)
    podium(f.child(-0.279, 0), -7.9, 15.8, 5, True)
    for s in (-1, 1):
        f.block(-0.124, 8.496 * s, 0.16, 0.851, 1.249, 3.62, ASHLAR)
        # The shallow returns sit between the stairs and the end columns.
        for j in range(8):
            f.block(2.037, s * 9.106, 0.204 + j * 0.417, 4.673, 0.141, 0.394, ASHLAR)
        f.block(2.02, s * 9.105, 3.482, 4.741, 0.348, 0.299, PALE)
    # Clear portico with fluted front ranks, two columns on the returns.
    for y in axes:
        corinthian(f, 0.526, y, floor, fluted=True)
    for s in (-1, 1):
        corinthian(f, 3.293, s * 7.9, floor, fluted=True)
    face = f.child(4.358, 0)
    for i in range(-4, 5):
        y = i * 3.16
        if i:
            window(face, y, 5.036, 1.507, 3.039, 1 if i % 2 else 2)
        else:
            face.block(-0.06, 0, 3.769, 0.24, 2.412, 5.318, RECESS)
            for s in (-1, 1):
                face.block(-0.249, s * 0.581, 3.788, 0.195, 1.135, 4.532, OAK)
                for z in (4.047, 5.608, 7.154):
                    face.block(-0.342, s * 0.576, z, 0.118, 0.827, 1.162, PANEL)
                    face.block(-0.412, s * 0.576, z + 0.056, 0.068, 0.724, 1.039, OAK)
                face.block(-0.342, 1.401 * s, 3.778, 0.71, 0.258, 5.594, STONE)
                face.ball(-0.488, 0.172 * s, 5.316, 0.081, 0.069, 0.068, GOLD)
            face.block(-0.375, 0, 9.35, 0.77, 3.742, 0.254, PALE)
            face.gable(-0.672, 0, 9.6, 1.77, 0.656, 0.705, STONE)
        window(face, y, 11.739, 1.46, 2.635)
        face.block(-0.264, y, 10.305, 0.599, 2.162, 0.179, PALE)
        for j in range(-2, 3):
            face.block(-0.304, y + 0.409 * j, 10.076, 0.371, 0.193, 0.256, STONE)
    for i in range(-5, 5):
        pilaster(face, (i + 0.5) * 3.16)
    for s in [-1, 1]:
        podium(face, s * 11.45 - 3.56, 7.12, 2)
        for y in (s * 6.32, s * 9.48, s * 12.64):
            face.block(-0.532, y, 4.284, 0.57, 1.991, 0.507, BRONZE)
            face.block(-0.581, y, 4.651, 0.635, 2.132, 0.132, TRIM)
            for j in range(-5, 6):
                face.ball(-0.633, y + j * 0.172, 4.815 + 0.041 * cos(j), 0.157, 0.178, 0.171, 141, 7, 4)
                face.ball(-0.721, y + j * 0.166, 4.937 + 0.036 * sin(j), 0.071, 0.069, 0.084, ENAMEL, 6, 4)
    attic(face.child(0.259, -15), 30, 9)
    course(face.child(0, -15), 30)
    # Shadowed stone soffit with a recessed coffer grid and central lantern.
    f.block(2.14, 0, 16.28, 4.611, 18.29, 2.18, ASHLAR)
    for i in range(-3, 4):
        for j in range(2):
            f.block(1.521 + j * 1.643, i * 2.304, 16.195, 1.456, 2.047, 0.116, STONE)
    course(f.child(-0.257, -9.242), 18.484, True)
    for s in (-1, 1):
        course(f.child(2.126, s * 9.155, -s * pi / 2).child(0, -2.451), 4.902)
    f.gable(-0.432, 0, 18.442, 10.196, 4.07, 4.914, ASHLAR)
    f.gable(-0.513, 0, 18.71, 9.232, 3.481, 0.248, PANEL)
    for s in (-1, 1):
        for x, z, w in [(-0.784, 18.577, 0.201), (-1.014, 18.754, 0.236), (-1.221, 18.911, 0.129)]:
            f.rail((x, s * 10.244, z), (x, 0, z + 3.964), w, PALE)
        for j in range(28):
            y = 0.168 + 0.357 * j
            f.block(-0.863, s * y, 18.464 + 3.966 * (1 - y / 10.258), 0.348, 0.17, 0.212, PALE)
        f.face(
            (-1.271, 0, 22.947),
            (-1.271, 10.241 * s, 18.982),
            (4.734, 10.241 * s, 18.982),
            (4.734, 0, 22.947),
            SLATE,
        )
    f.block(-0.808, 0, 18.459, 0.946, 20.61, 0.167, STONE)
    f.lathe(1.286, 0, [(22.37, 0.112), (22.992, 0.08), (30.34, 0.043)], ENAMEL, 12)
    f.ball(1.286, 0, 30.403, 0.085, 0.085, 0.108, GOLD)


def draw():
    house.block(34.93, 0, 0.026, 61.14, 30.02, 18.48, ASHLAR)
    house.block(34.99, 0, 18.506, 60.71, 29.61, 3.212, SLATE)
    front()
    staircases()
    triumph()
    wings()
    roofscape()


def lantern(f, x, y, z, k=1):
    g = f.child(x, y, z=z)

    def turn(profile, m, n=12):
        g.lathe(0, 0, [(a * k, b * k) for a, b in profile], m, n)

    turn(
        [
            (0, 0.272),
            (0.088, 0.292),
            (0.16, 0.241),
            (0.263, 0.147),
            (0.396, 0.114),
            (0.511, 0.168),
            (0.567, 0.139),
            (0.707, 0.233),
        ],
        BRONZE,
    )
    turn([(0.304, 0.151), (0.364, 0.147), (0.393, 0.154)], GOLD)
    turn([(0.624, 0.209), (0.721, 0.315), (0.785, 0.299), (0.807, 0.243)], GOLD, 8)
    turn([(0.807, 0.235), (1.427, 0.406), (1.623, 0.316)], LANTERN, 8)
    for j in range(8):
        a = j * pi / 4

        def point(r, h):
            return (r * cos(a) * k, r * sin(a) * k, h * k)

        for p, q in [
            ((0.236, 0.798), (0.408, 1.441)),
            ((0.408, 1.441), (0.318, 1.633)),
            ((0.349, 1.693), (0.074, 2.042)),
        ]:
            g.rail(point(*p), point(*q), 0.037 * k, BRONZE)
        if j % 2 == 0:
            g.limb(point(0.247, 0.707), point(0.378, 1.202), 0.041 * k, 0.016 * k, GOLD)
            g.ball(*point(0.374, 1.207), 0.051 * k, 0.05 * k, 0.12 * k, GOLD, 7, 4)
    turn(
        [(1.602, 0.33), (1.685, 0.414), (1.768, 0.324), (1.827, 0.211), (1.981, 0.115), (2.017, 0.089)],
        GOLD,
        8,
    )
    turn([(1.667, 0.427), (1.701, 0.424)], BRONZE, 8)
    turn([(2.008, 0.094), (2.111, 0.115), (2.243, 0.028)], GOLD)


def iron(f, y0, y1, z):
    n = round((y1 - y0) / 0.163)
    for v in [0.246, 1.216, 1.411]:
        f.block(0, (y0 + y1) / 2, z + v, 0.044, y1 - y0, 0.048, BLACK)
    for i in range(n + 1):
        y = y0 + i * (y1 - y0) / n
        r = 0.033 if i % 6 else 0.054
        f.block(0, y, z, r, r, 1.47, BLACK)
        f.lathe(0, y, [(z + 1.427, 0.022), (z + 1.489, 0.047), (z + 1.596, 0.005)], BRONZE, 5)
        if not i % 6:
            f.lathe(0, y, [(z + 1.483, 0.051), (z + 1.581, 0.05), (z + 1.683, 0.01)], GOLD, 7)


def staircases():
    f = house.child(0, 0, key=1801)
    for s in (-1, 1):
        for i in range(21):
            y = s * (15.315 - 0.296 * i)
            z = 0.184 + (floor - 0.184) * (i + 1) / 21
            f.block(1.619, y, 0.138, 3.565, 0.298, z - 0.138, STONE)
            f.block(1.619, y + 0.129 * s, z - 0.054, 3.673, 0.068, 0.056, PALE)
        for x in [-0.123, 3.373]:
            g = f.child(x, 0)
            balustrade(g, s * 15.043, s * 9.051, 0.461, 18, 3.451)
            for i in range(21):
                g.block(0, s * (15.33 - i * 0.296), 0.182, 0.342, 0.296, 0.341 + 0.1697 * i, ASHLAR)
            # Stepped retaining blocks under the raking handrail.
            for j in range(9):
                count = 19 - 2 * j
                for i in range(0, count, 4):
                    n = min(4, count - i)
                    y = s * (15.33 - (2 * j + 1 + i + (n - 1) * 0.5) * 0.296)
                    g.block(0, y, 0.202 + j * 0.339, 0.398, n * 0.296 - 0.022, 0.315, ASHLAR)
            for y, z in [(15.184, 0.217), (9.061, 3.639)]:
                g.block(0, s * y, z, 0.594, 0.684, 1.482, STONE)
                g.block(0, s * y, z + 1.475, 0.741, 0.79, 0.154, PALE)
                g.block(0, s * y, z + 0.214, 0.683, 0.697, 0.137, PALE)
            if x < 0:
                lantern(g, 0, 15.184 * s, 1.846)
        for a in [1.014, 2.397]:
            g = f.child(a, s * 5.259)
            g.lathe(0, 0, [(floor, 0.314), (4.23, 0.517), (4.398, 0.55)], BRONZE)
            g.lathe(
                0,
                0,
                [
                    (4.321, 0.593),
                    (4.711, 0.637),
                    (5.078, 0.536),
                    (5.378, 0.477),
                    (6.019, 0.254),
                    (6.447, 0.028),
                ],
                141,
                15,
            )
        iron(f.child(-1.093, 0), min(8.85 * s, 1.384 * s), max(8.85 * s, 1.384 * s), 0.209)
        f.block(-1.09, s * 5.112, 0.178, 0.244, 7.497, 0.164, PANEL)
        lantern(f, -0.784, s * 1.278, 0.257, 0.87)
    f.block(-0.129, 0, 0.167, 1.633, 2.437, 0.114, STONE)
    f.lathe(2.742, 0, [(14.537, 0.02), (16.263, 0.021)], BRONZE, 8)
    lantern(f, 2.742, 0, 13.271, 0.663)


def triumph():
    """A separate bas-relief with the City, an armorial shield, cargo and the river."""
    f = house.child(-0.573, 0, z=18.626, key=1802)

    def rod(a, b, r, s=None, m=STONE):
        f.limb(a, b, r, r if s is None else s, m, 8)

    def oval(x, y, z, a, b, c, m=PALE):
        f.ball(x, y, z, a, b, c, m, 12, 7)

    # An undulating bed of rock and waves supports the two reclining groups.
    for i in range(-31, 32):
        y = i * 0.278
        oval(-0.041, y, 0.088 + 0.061 * cos(i), 0.192, 0.389, 0.141 + 0.074 * cos(i * 2.41), STONE)
    # Back-swept mantles form one continuous carved silhouette. Each
    # strip rises behind a shoulder then falls into the neighbouring fold.
    for s in [-1, 1]:
        for j in range(6):
            outer = 1.203 + j * 1.217
            for fold in range(4):
                last = None
                for k in range(10):
                    t = k / 9
                    y = outer - 1.16 + 1.34 * t
                    z = (3.039 - 0.357 * y) * (0.811 - 0.097 * fold - 0.214 * sin(pi * t)) + 0.039 * sin(k)
                    p = (-0.136 - 0.031 * fold - 0.068 * sin(t * pi), s * y, z)
                    if last:
                        rod(last, p, 0.139 - 0.015 * fold, 0.123 - 0.012 * fold, STONE)
                    last = p
        for i in range(8):
            oval(-0.146, (6.09 + 0.31 * i) * s, 0.423 - i * 0.043, 0.18, 0.322, 0.371 - 0.041 * i, STONE)
    for i, (y, z, a, b) in enumerate(
        [
            (0, 3.302, 0.022, 0.0),
            (1.413, 2.682, 0.216, -0.289),
            (-1.39, 2.521, -0.219, 0.236),
            (-2.673, 1.956, -0.318, 0.226),
            (2.596, 2.04, 0.223, -0.379),
            (3.874, 1.697, 0.463, -0.445),
            (-3.977, 1.367, -0.572, 0.579),
            (-5.362, 1.059, -0.298, 0.671),
            (5.446, 1.034, 0.616, -0.784),
        ]
    ):
        sign = 1 if y > 0 else -1
        hip = y + a
        head = y + b
        shoulder = z - 0.458
        waist = max(0.218, shoulder * 0.55)
        # Long carved folds, each hanging from a different shoulder.
        rows = []
        for k, (h, c, r) in enumerate(
            [
                (0.136, hip + sign * 0.164, 0.632),
                (waist * 0.643, hip + 0.127, 0.482),
                (waist, hip, 0.336),
                (waist + 0.142, hip - 0.038, 0.279),
                (shoulder, head, 0.404),
                (shoulder + 0.11, head, 0.26),
            ]
        ):
            row = []
            for j in range(36):
                t = tau * j / 36
                fold = 1 + 0.129 * sin(t * 8 + k * 0.568 + i) + 0.057 * sin(t * 3 + i)
                row.append(f.p(-0.161 + 0.241 * fold * cos(t), c + r * fold * sin(t), h))
            rows.append(row)
        loft(rows, PALE, f.key)
        rod((-0.171, head, shoulder), (-0.256, head, z - 0.129), 0.129, 0.095)
        # Hair, brow and chin project separately from the tympanum.
        oval(-0.243, head, z - 0.184, 0.161, 0.15, 0.188)
        oval(-0.297, head, z - 0.262, 0.116, 0.111, 0.117)
        oval(-0.393, head, z - 0.167, 0.033, 0.116, 0.025)
        rod((-0.398, head, z - 0.164), (-0.443, head + 0.019 * sign, z - 0.25), 0.027, 0.03, PALE)
        oval(-0.397, head, z - 0.287, 0.018, 0.057, 0.013, STONE)
        for j in range(7):
            t = j * tau / 7
            oval(
                -0.218 + 0.127 * cos(t),
                head + 0.123 * sin(t),
                z - 0.064 + 0.024 * cos(3 * t),
                0.084,
                0.093,
                0.083,
                STONE,
            )
        if not i:
            f.lathe(-0.241, 0, [(3.224, 0.178), (3.332, 0.228)], STONE, 12)
            for j in range(8):
                f.block(
                    -0.24 + 0.16 * cos(j * pi / 4), 0.168 * sin(j * pi / 4), 3.324, 0.083, 0.087, 0.14, PALE
                )
        for s in (-1, 1):
            start = (-0.232, head + s * 0.238, shoulder - 0.006)
            elbow = (-0.424, head + s * 0.56, shoulder - 0.21 + 0.163 * sin(3.473 * i + s))
            hand = (
                -0.532,
                head + s * (0.506 + 0.273 * cos(i * 2 + s)),
                max(0.156, shoulder + 0.335 * sin(i * 2 + s)),
            )
            if not i:
                hand = (-0.574, 0.896 * s, 2.492 + 0.211 * s)
            oval(*start, 0.175, 0.177, 0.171)
            oval(*elbow, 0.119, 0.115, 0.117)
            rod(start, elbow, 0.173, 0.111, PALE)
            rod(elbow, hand, 0.117, 0.081, PALE)
            oval(*hand, 0.089, 0.074, 0.094)
            knee = (-0.361, hip + 0.234 * s + sign * (0.543 if i > 2 else 0.157), waist * 0.619 + 0.113 * s)
            oval(*knee, 0.168, 0.143, 0.151, STONE)
            rod((-0.164, hip + 0.086 * s, waist), knee, 0.222, 0.151, STONE)
            rod(knee, (-0.398, hip + 0.32 * s + sign * (1.0 if i > 3 else 0.247), 0.191), 0.137, 0.102, PALE)
        # A continuous, deeply folded sash across the lap. Vary the
        # silhouette with the bend of each knee and the width of the robe.
        rows = []
        for k in range(10):
            u = k / 9
            row = []
            for j in range(29):
                t = j / 28
                pleat = sin(t * 9 * pi + u * 3.116 + i)
                y = (head + 0.276 * sign) * (1 - u) + (hip + sign * 0.16) * u
                depth = -0.253 - (0.184 + 0.061 * pleat) * sin(t * pi) ** 0.44 - 0.13 * sin(u * pi)
                level = (shoulder - 0.046) * (1 - u) + 0.141 * u
                row.append(
                    f.p(
                        depth,
                        y + (t - 0.5) * (0.378 + 0.872 * u),
                        level + 0.108 * sin(u * pi) * cos(t * pi * 2.1),
                    )
                )
            rows.append(row)
        for low, high in zip(rows, rows[1:]):
            for j in range(len(low) - 1):
                quad(low[j], low[j + 1], high[j + 1], high[j], PALE, f.key)
    rod((-0.573, 0.902, 0.378), (-0.556, 0.903, 2.909), 0.033)
    # Shield and raised cross, diagonally stacked bales and scattered coins.
    for i in range(8):
        t = i / 8
        w = 0.427 * sqrt(1 - t * t)
        f.block(-0.55, -0.874, 2.091 - 0.131 * i, 0.159, w * 2, 0.149, STONE)
    f.block(-0.656, -0.874, 1.101, 0.061, 0.112, 1.094, PALE)
    f.block(-0.66, -0.874, 1.803, 0.066, 0.826, 0.107, PALE)
    for s in [-1, 1]:
        for j in range(5):
            f.block(-0.193, (6.04 + 0.321 * j) * s, 0.058, 0.453, 0.54, 0.494 - 0.081 * j, STONE, 0.416 * j)
            oval(-0.395, (5.901 + 0.346 * j) * s, 0.19, 0.157, 0.181, 0.119)
        for j in range(11):
            rod(
                (-0.473, 2.246 * s, 0.269),
                (-0.384, (2.043 + 0.091 * j) * s, 0.582 + 0.169 * sin(j)),
                0.041,
                0.069,
                PALE,
            )
    rod((-0.351, -5.771, 0.841), (-0.255, -6.885, 0.143), 0.051)
    rod((-0.351, -5.658, 0.5), (-0.273, -6.146, 0.987), 0.048)
    for j in range(13):
        t = j * pi / 12
        oval(-0.37, 4.67 + 0.514 * cos(t), 0.387 + 0.581 * sin(t), 0.086, 0.096, 0.112, STONE)


def great_window(f, y):
    # The projecting end pavilions have large round-headed windows and paired pilasters.
    f.block(-0.117, y, 5.026, 0.318, 3.942, 6.809, SASH)
    f.disk(-0.242, y, 11.815, 1.971, SASH, 36)
    f.arch(-0.526, y, 11.815, 1.995, 0.333, 0.581, PALE, 23)
    for s in (-1, 1):
        f.block(-0.297, y + s * 2.151, 4.938, 0.511, 0.337, 6.932, PALE)
        f.block(-0.374, y + s * 2.162, 11.547, 0.611, 0.606, 0.264, STONE)
        for dy in (2.983, 4.427):
            pilaster(f, y + s * dy)
    for j in range(-5, 6):
        f.block(-0.298, y + j * 0.359, 5.026, 0.064, 0.047, 6.806, TRIM)
        t = j * pi / 12
        f.rail((-0.312, y, 11.83), (-0.312, y + 1.982 * sin(t), 11.83 + 1.982 * cos(t)), 0.056, ENAMEL)
    for j in range(16):
        f.block(-0.301, y, 5.035 + j * 0.45, 0.094, 3.968, 0.09 if j % 5 == 0 else 0.047, TRIM)
    f.block(-0.286, y, 4.724, 0.663, 4.884, 0.332, PALE)
    f.block(-0.301, y, 11.758, 0.429, 4.212, 0.138, STONE)
    for j in range(9):
        f.block(-0.32, y + (j - 4) * 0.509, 4.13, 0.523, 0.252, 0.594, STONE)


def walbrook():
    # The working entrance, separate from the ceremonial north doors.
    g = house.child(29.14, -15.12, pi / 2, key=1804)
    for i in range(4):
        g.block(-1.84 + 0.174 * i, 0, 0.176 + i * 0.146, 3.86 - 0.348 * i, 6.242 - i * 0.078, 0.151, STONE)
    for s in (-1, 1):
        for y in [1.778, 2.571]:
            g.block(-2.34, s * y, 0.762, 0.881, 0.798, 0.216, PALE)
            g.lathe(
                -2.34,
                s * y,
                [
                    (0.944, 0.378),
                    (1.04, 0.389),
                    (1.092, 0.323),
                    (1.122, 0.357),
                    (1.165, 0.346),
                    (1.212, 0.303),
                    (3.536, 0.261),
                    (3.558, 0.29),
                    (3.606, 0.287),
                    (3.626, 0.267),
                    (3.687, 0.322),
                    (3.782, 0.389),
                    (3.883, 0.396),
                ],
                PALE,
                20,
            )
            g.block(-2.34, s * y, 3.882, 0.858, 0.816, 0.17, STONE)
        g.block(-0.464, s * 1.155, 0.741, 0.549, 0.292, 2.792, PALE)
        g.block(-0.476, s * 0.486, 0.734, 0.437, 0.951, 2.681, OAK)
        g.block(-0.716, s * 0.487, 1.476, 0.037, 0.626, 1.573, BLUE)
        g.block(-0.732, s * 0.466, 0.824, 0.038, 0.621, 0.451, PANEL)
        g.rail((-0.77, s * 0.175, 1.612), (-0.77, s * 0.175, 2.351), 0.046, GOLD)
        g.block(-0.517, s * 1.762, 1.459, 0.138, 0.433, 0.661, BRONZE)
        for j in range(6):
            g.block(-0.589, s * 1.762, 1.606 + j * 0.046, 0.011, 0.282, 0.014, GOLD)
    for z, l, w, d in [
        (4.036, 3.011, 6.197, 0.227),
        (4.25, 2.845, 6.03, 0.418),
        (4.668, 3.156, 6.516, 0.184),
        (4.852, 3.195, 6.665, 0.121),
    ]:
        g.block(-l / 2, 0, z, l, w, d, PALE if z != 4.25 else ASHLAR)
    g.block(-1.467, 0, 4.974, 2.913, 6.06, 0.027, SLATE)
    g.block(-0.515, 0, 3.409, 0.684, 2.959, 0.271, PALE)
    g.lathe(-1.57, 0, [(3.59, 0.022), (4.092, 0.022)], BLACK, 6)
    lantern(g, -1.57, 0, 2.914, 0.383)
    for x, z, d in [(3.071, 4.21, 0.091), (3.187, 4.617, 0.108), (3.235, 4.795, 0.082)]:
        g.block(-x / 2, 0, z, x, 6.425, d, PALE)
    for i in range(-8, 9):
        g.block(-2.879, i * 0.349, 4.308, 0.071, 0.286, 0.287, PALE)
    for s in [-1, 1]:
        g.block(-2.362, s * 2.186, 0.733, 0.875, 1.61, 0.248, STONE)
        for i in range(6):
            g.block(-0.231, s * 1.714, 0.824 + i * 0.44, 0.335, 0.669, 0.381, ASHLAR)
    for s in [-1, 1]:
        iron(g.child(-2.736, s * 3.374), -0.244, 0.247, 0.182)


def wings():
    for s in (-1, 1):
        g = house.child(4.36 if s > 0 else 65.5, 15.021 * s, -s * pi / 2, key=1803)
        l = 61.14
        course(g, l)
        attic(g.child(0.216, 0), l, 18)
        bay = l / 18
        # The working door is off-centre in a two-bay opening. The
        # backing courses follow the bay edges, independently of the door.
        for j in range(18):
            if s < 0 and j in (6, 7):
                continue
            y = (j + 0.5) * l / 18 if s > 0 else l - (j + 0.5) * l / 18
            podium(g, y - l / 36, l / 18, 1)
        if s < 0:
            for i in range(9):
                g.block(-0.151, l - 7 * bay, 0.197 + i * 0.396, 0.357, 2 * bay, 0.371, STONE)
        for v in [11.44, 57.472]:
            y = (v - 4.36) if s == 1 else 65.5 - v
            great_window(g, y)
            for side in (-1, 1):
                window(g, y + side * 5.875, 5.066, 1.183, 3.083, 1)
                window(g, y + side * 5.875, 11.699, 1.216, 2.758)
        for x in [4.902, 18.428, 20.04, 48.676, 50.267, 64.907]:
            pilaster(g, x - 4.36 if s == 1 else 65.5 - x)
        for j in range(8):
            x = 22.053 + 3.473 * j
            y = x - 4.36 if s == 1 else 65.5 - x
            window(g, y, 5.229, 1.607, 3.29, 2 if (j % 3 == 0) else 1)
            window(g, y, 11.628, 1.59, 2.877)
            g.block(-0.177, y, 10.467, 0.487, 2.071, 0.166, PALE)
        mould(g, 0, l * 0.5, 15.146, l, [(0, 0.253, 0.129, PALE)])
    rear = house.child(65.509, 0, pi, key=1803)
    podium(rear, -15, 30, 9)
    course(rear.child(0, -15), 30)
    attic(rear.child(0.306, -15), 30, 9)
    for i in range(-4, 5):
        window(rear, i * 3.16, 5.074, 1.64, 3.136, 1)
        window(rear, i * 3.16, 11.713, 1.59, 2.692)
    for i in [-14.337, -11.118, -4.719, 4.719, 11.118, 14.337]:
        pilaster(rear, i)
    walbrook()


def roofscape():
    f = house.child(0, 0, key=1805)
    # Longitudinal section A-A: shallow cross-roofs over the ballroom and
    # Egyptian Hall, chimney groups and a glazed lantern over the former court.
    f.block(35.028, 0, 21.712, 59.512, 28.864, 0.131, SLATE)
    for x, b, h in [(15.37, 4.463, 3.191), (55.327, 7.462, 4.076), (36.9, 5.494, 2.23)]:
        z = 21.82
        for s in (-1, 1):
            f.face(
                (x + s * b, -11.8, z),
                (x + s * b, 11.8, z),
                (x, 11.8, z + h),
                (x, -11.8, z + h),
                ROOF if x == 36.9 else SLATE,
            )
            for j in range(27):
                y = (j - 13) * 0.893
                f.rail(
                    (x + s * b, y, z),
                    (x, y, z + h),
                    0.084 if x == 36.9 else 0.045,
                    BRONZE if x == 36.9 else TRIM,
                )
            for j in range(1, 5):
                f.rail(
                    (x + s * b * j / 5, -11.8, z + h * (1 - j / 5)),
                    (x + s * b * j / 5, 11.8, z + h * (1 - j / 5)),
                    0.064,
                    TRIM,
                )
            f.child(x, 11.79 * s, -s * pi / 2).gable(-0.017, 0, z, b, h, 0.211, ASHLAR)
        f.rail((x, -11.901, z + h), (x, 11.901, z + h), 0.19, TRIM)
    for s in (-1, 1):
        for x in (8.863, 21.116, 29.062, 45.261, 62.835):
            f.block(x, 12.632 * s, 21.839, 1.241, 2.694, 1.626, STONE)
            f.block(x, 12.632 * s, 23.453, 1.492, 2.932, 0.191, PALE)
            for j in range(4):
                y = 12.632 * s + (j - 1.5) * 0.594
                f.lathe(x, y, [(23.642, 0.196), (24.186, 0.154), (24.266, 0.201), (24.361, 0.188)], PANEL, 10)
                f.lathe(x, y, [(24.36, 0.137), (24.372, 0.136)], RECESS, 10)
    for x in [25.666, 46.197]:
        f.block(x, 0, 21.839, 2.068, 14.884, 0.937, ASHLAR)
        f.block(x, 0, 22.761, 2.227, 15.093, 0.159, SLATE)
        for i in range(13):
            f.block(x, i - 6, 22.923, 1.136, 0.799, 0.124, TRIM)
