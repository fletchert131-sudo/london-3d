"""The Ned, 27–35 Poultry. Historic England 1064598 and hotel brochure,
pp. 1, 2, 34 and 40. Local x runs into the banking hall, y up Poultry
towards Cheapside. Measured footprint, interpreted vertical detail.
"""

from math import atan2, cos, hypot, pi, sin, tau

from bank_forms import BLACK, BRONZE, LANTERN, RECESS, SLATE, TRIM, Frame
from mesh import data, quad, tri
from poultry import solid
from shapely import Point, Polygon, box

hall = Frame(-393.135965, 399.553691, atan2(0.966735681, 0.255777487), key=1900)
ASH, CREAM, BASE, HALL, SASH, BRASS, POOL, WINE, VERDIGRIS, IRON = range(161, 171)
PITCH = 3.504


def cornice(f, w, z, profile):
    for off, d, h, m in profile:
        f.block(0.43 - d * 0.5, 0, z + off, d, w + 0.055, h, m)


def light(f, y, z, w, h, glass=SASH, n=4, rows=4, x=0, arch=False, bar=0.035):
    # The arch has a true semicircular fanlight, including its radiating bars.
    f.block(x + 0.103, y, z - 0.026, 0.221, w + 0.147, h + 0.077, IRON)
    f.block(x - 0.019, y, z, 0.04, w, h, glass)
    for i in range(n + 1):
        f.block(x - 0.057, y + w * (i / n - 0.5), z, 0.065, bar * (1.7 if i in (0, n) else 1), h, IRON)
    for j in range(rows + 1):
        f.block(
            x - 0.064,
            y,
            z + h * j / rows - 0.014,
            0.073,
            w + 0.044,
            bar * (1.75 if j in (0, rows, rows / 2) else 1),
            IRON,
        )
    if arch:
        r = w / 2

        def radial(a, s):
            return (x - 0.049, y + s * cos(a), z + h + s * sin(a))

        for j in range(28):
            a = pi * j / 28
            b = pi * (j + 1) / 28
            tri(f.p(*radial(0, 0)), f.p(*radial(a, r)), f.p(*radial(b, r)), glass, f.key)
            for radius in [r * 0.5, r]:
                f.rail(radial(a, radius), radial(b, radius), bar * 1.56, IRON)
        for j in range(1, 10):
            f.rail(radial(j * pi / 10, 0.009), radial(j * pi / 10, r), bar, IRON)


def ribbon(f, y, z, r, span, x0, x1, m):
    # Continuous spandrel above a cutout. The centre of the opening stays empty.
    for j in range(18):
        a = pi * j / 18
        b = pi * (j + 1) / 18

        def pt(t, x, top=False):
            return f.p(x, y + r * cos(t), z + (span if top else r * sin(t)))

        quad(pt(a, x0), pt(b, x0), pt(b, x0, True), pt(a, x0, True), m, f.key)
        quad(pt(a, x0), pt(b, x0), pt(b, x1), pt(a, x1), m, f.key)


def grille(f, y, z, w, h, x):
    f.block(x, y, z, 0.064, w, h, RECESS)
    for j in range(1, 6):
        f.block(x - 0.056, y, z + j * h / 6, 0.088, w - 0.04, 0.024, IRON)
    for s in [-1, 1]:
        f.block(x - 0.082, y + s * w * 0.294, z, 0.035, 0.027, h, BRONZE)


def mask(f, y, z):
    # Cut keystone with a carved face and stepped hair.
    f.block(-0.169, y, z, 0.383, 0.343, 0.649, CREAM)
    f.ball(-0.407, y, z + 0.378, 0.189, 0.212, 0.254, BASE, 9, 5)
    f.ball(-0.521, y, z + 0.314, 0.112, 0.144, 0.19, CREAM, 9, 6)
    for j in range(7):
        a = j * pi / 6
        f.ball(-0.531, y + 0.157 * cos(a), z + 0.362 + 0.175 * sin(a), 0.077, 0.081, 0.106, CREAM, 6, 4)
    f.block(-0.646, y, z + 0.293, 0.079, 0.051, 0.093, CREAM)
    for s in [-1, 1]:
        f.rail((-0.607, y + 0.045 * s, z + 0.385), (-0.594, y + 0.12 * s, z + 0.373), 0.034, BASE)
        f.rail((-0.433, y + 0.165 * s, z + 0.225), (-0.348, y + 0.27 * s, z + 0.064), 0.103, CREAM)


def arcade(f, y, small=False):
    r = 1.307
    spring = 5.956
    for s in [-1, 1]:
        for j in range(16):
            f.block(
                0.267,
                y + s * (PITCH / 2 + r) / 2,
                0.128 + j * 0.546,
                0.596,
                PITCH / 2 - r + 0.003,
                0.531,
                ASH,
            )
        f.block(0.203, y + s * 1.531, 0.143, 0.75, 0.444, 0.373, BASE)
        f.block(0.233, y + s * 1.502, 5.784, 0.672, 0.492, 0.163, CREAM)
    ribbon(f, y, spring, r, 2.935, 0.129, 0.682, ASH)
    f.arch(-0.159, y, spring, r, 0.343, 0.64, ASH, 15)
    mask(f, y, 7.564)
    sill = 2.911 if small else 2.121
    f.block(0.234, y, 0.135, 0.551, 2 * r + 0.022, sill - 0.135, ASH)
    for z in (1.05, 1.817) if not small else (1.758,):
        grille(f, y, z, 1.345, 0.388, 0.003)
    f.block(0.241, y, sill - 0.11, 0.674, 2 * r, 0.18, CREAM)
    if small:
        f.arch(0.214, y, spring, 0.77, 0.547, 0.497, CREAM, 13)
        for s in [-1, 1]:
            f.block(0.442, y + s * 1.031, sill, 0.457, 0.547, spring - sill, CREAM)
    width = 1.51 if small else 2.547
    light(f, y, sill + 0.056, width, spring - sill - 0.056, HALL, 4 if small else 6, 7, 0.527, True, 0.037)
    for s in [-1, 1]:
        f.block(0.368, y + s * (width / 2 - 0.012), sill, 0.294, 0.072, spring - sill + 0.065, BRONZE)


def pedestal(f, n, upper=True):
    w = n * PITCH
    cornice(
        f,
        w,
        8.802,
        [
            (0, 0.701, 0.176, CREAM),
            (0.164, 0.842, 0.231, BASE),
            (0.393, 0.944, 0.126, CREAM),
            (0.508, 1.023, 0.126, ASH),
        ],
    )
    f.block(0.201, 0, 9.422, 0.477, w, 3.98, ASH)
    for j in range(n):
        y = (j - (n - 1) / 2) * PITCH
        for t in (-0.875, 0.875):
            for k in [-1, 0, 1]:
                f.block(-0.129, y + t + 0.138 * k, 8.312, 0.195, 0.081, 0.487, CREAM)
                f.block(-0.238, y + t + 0.139 * k, 8.252, 0.083, 0.097, 0.072, BASE)
        light(f, y, 9.873, 1.724, 2.023, SASH, 4, 4, -0.065)
        f.block(-0.115, y, 9.68, 0.284, 1.915, 0.205, BASE)
        f.block(-0.131, y, 11.927, 0.326, 2.105, 0.122, CREAM)
        f.block(-0.216, y, 12.082, 0.306, 0.337, 0.467, ASH)
        for s in [-1, 1]:
            f.block(-0.167, y + s * 1.398, 9.437, 0.298, 0.321, 2.893, CREAM)
            f.block(-0.214, y + s * 1.398, 12.29, 0.412, 0.446, 0.128, ASH)
            f.block(-0.135, y + s * 1.049, 9.58, 0.294, 0.111, 2.41, BASE)
            f.disk(-0.173, y + s * 1.44, 12.831, 0.223, BASE, 10)
            for k in range(8):
                f.ball(
                    -0.213,
                    y + s * 1.44 + 0.124 * cos(k * pi / 4),
                    12.831 + 0.124 * sin(k * pi / 4),
                    0.061,
                    0.064,
                    0.071,
                    CREAM,
                    6,
                    3,
                )
    if upper:
        for j in range(2 * n):
            f.block(-0.333, (j - n + 0.5) * PITCH / 2, 8.975, 0.381, 0.322, 0.255, CREAM)
    cornice(
        f, w, 13.263, [(0, 0.724, 0.099, CREAM), (0.094, 0.854, 0.147, BASE), (0.228, 0.938, 0.181, CREAM)]
    )


def upper_bay(f, y):
    # The tall recessed order spans three floors, ending in an arched sash.
    f.block(0.361, y, 13.583, 0.287, PITCH + 0.013, 12.261, ASH)
    r = 1.322
    for s in (-1, 1):
        f.block(0.169, y + s * 1.539, 13.612, 0.363, 0.445, 12.235, ASH)
        f.block(0.021, y + s * 1.544, 13.637, 0.412, 0.505, 0.245, CREAM)
    ribbon(f, y, 23.317, r, 2.56, 0.035, 0.269, ASH)
    f.arch(-0.031, y, 23.317, r, 0.228, 0.343, ASH, 17)
    for i, (z, h) in enumerate([(14.186, 2.282), (18.297, 2.272), (21.541, 1.776)]):
        light(f, y, z, 1.743, h, SASH, 4, 4, 0.163, i == 2)
        f.block(0.069, y, z - 0.177, 0.361, 2.01, 0.176, CREAM)
        if i < 2:
            f.block(0.124, y, z + h + 0.036, 0.227, 1.894, 0.126, BASE)
    f.disk(0.048, y, 21.014, 0.219, BASE, 12)
    f.disk(0.021, y, 21.014, 0.147, CREAM, 10)
    f.block(-0.063, y, 24.587, 0.213, 0.235, 0.426, CREAM)


def parade(f, n):
    for j in range(n):
        upper_bay(f, (j - (n - 1) / 2) * PITCH)
    w = n * PITCH
    cornice(
        f,
        w,
        25.786,
        [
            (0, 0.659, 0.166, CREAM),
            (0.161, 0.59, 0.367, ASH),
            (0.518, 0.802, 0.222, CREAM),
            (0.728, 0.673, 0.155, BASE),
        ],
    )
    f.block(0.252, 0, 26.645, 0.549, w, 0.58, ASH)
    f.block(0.158, 0, 27.185, 0.732, w + 0.087, 0.143, CREAM)


def finial(f, x, y, z):
    f.block(x, y, z, 0.564, 0.564, 0.234, BASE)
    f.lathe(
        x,
        y,
        [
            (z + 0.222, 0.222),
            (z + 0.339, 0.122),
            (z + 0.437, 0.194),
            (z + 0.541, 0.269),
            (z + 0.793, 0.203),
            (z + 0.87, 0.238),
            (z + 0.928, 0.093),
        ],
        CREAM,
        12,
    )
    f.ball(x, y, z + 0.976, 0.098, 0.098, 0.128, BRONZE, 9, 5)


def temple(f):
    # Stepped attic with double pilasters, carved capitals and small pediment.
    f.block(1.358, 0, 26.529, 2.695, 5.587, 6.751, ASH)
    light(f, 0, 26.534, 2.212, 4.121, SASH, 6, 9, -0.074, True)
    f.arch(-0.418, 0, 30.655, 1.177, 0.324, 0.477, CREAM, 19)
    for s in [-1, 1]:
        for t in (1.524, 2.293):
            y = t * s
            f.block(-0.256, y, 26.608, 0.531, 0.581, 5.678, CREAM)
            for j in range(-2, 3):
                f.block(-0.53, y + 0.094 * j, 27.192, 0.041, 0.037, 4.561, ASH)
            for z, b, w in [
                (26.674, 0.731, 0.213),
                (26.865, 0.679, 0.204),
                (31.821, 0.627, 0.116),
                (32.288, 0.817, 0.139),
                (32.412, 0.852, 0.077),
            ]:
                f.block(-0.304, y, z, 0.651, b, w, CREAM)
            for t0 in range(-2, 3):
                f.limb(
                    (-0.611, y + 0.078 * t0, 31.898), (-0.712, y + 0.124 * t0, 32.225), 0.075, 0.108, CREAM
                )
            for t0 in [-1, 1]:
                f.disk(-0.774, y + t0 * 0.271, 32.211, 0.121, CREAM, 11)
        finial(f, 2.249, 5.013 * s, 30.136)
    for z, h, d in [(32.553, 0.216, 1.2), (32.747, 0.419, 1.013), (33.137, 0.163, 1.311)]:
        f.block(0.005 - d * 0.46, 0, z, d, 5.912, h, CREAM)
    f.gable(-0.779, 0, 33.23, 2.893, 1.196, 2.983, ASH)
    for s in [-1, 1]:
        f.rail((-0.818, s * 2.996, 33.264), (-0.818, 0, 34.538), 0.227, CREAM)
        f.rail((-0.877, s * 2.359, 33.39), (-0.877, 0, 34.362), 0.092, BASE)
    f.block(-0.795, 0, 33.152, 0.362, 6.025, 0.185, CREAM)
    f.disk(-0.774, 0, 32.29, 0.427, BASE, 13)
    for i in range(10):
        f.rail(
            (-0.797, 0, 32.319),
            (-0.867, 0.366 * cos(i * tau / 10), 32.319 + 0.366 * sin(i * tau / 10)),
            0.114,
            CREAM,
        )


def lantern(f, x, y, z):
    f.lathe(x, y, [(z + 0.911, 0.033), (z + 1.171, 0.024), (z + 1.448, 0.015)], IRON, 7)
    f.lathe(x, y, [(z + 0.008, 0.128), (z + 0.105, 0.237), (z + 0.142, 0.236), (z + 0.156, 0.203)], BRASS, 8)
    for j in range(4):
        a = j * pi / 2
        u, v = x + 0.117 * cos(a), y + 0.117 * sin(a)
        f.lathe(u, v, [(z + 0.126, 0.044), (z + 0.382, 0.04)], BRASS, 8)
        f.ball(u, v, z + 0.464, 0.052, 0.053, 0.139, LANTERN, 8, 4)
    f.lathe(x, y, [(z + 0.699, 0.283), (z + 0.749, 0.291), (z + 0.917, 0.064), (z + 0.949, 0.061)], IRON, 8)
    for i in range(8):
        a = i * pi / 4
        f.rail(
            (x + 0.205 * cos(a), y + 0.204 * sin(a), z + 0.111),
            (x + 0.271 * cos(a), y + 0.271 * sin(a), z + 0.721),
            0.028,
            IRON,
        )
    f.ball(x, y, z + 0.02, 0.072, 0.072, 0.109, BRASS)


def sign(f):
    # Hanging fanlight on a wrought-iron bracket. Draw both faces.
    f.block(0.023, 0, 4.987, 0.138, 1.938, 0.091, IRON)
    for s in [-1, 1]:
        f.block(0.026, s * 0.783, 3.707, 0.082, 0.055, 1.321, IRON)
        f.ball(0.027, s * 0.782, 4.934, 0.061, 0.08, 0.108, BRASS, 7, 4)
        f.rail((0.026, s * 0.796, 4.652), (0.026, s * 0.501, 4.41), 0.037, IRON)
        f.rail((0.026, s * 0.91, 5.028), (0.026, s * 0.62, 5.194), 0.044, IRON)
    for z in [3.728, 4.591, 5.222]:
        f.block(0.01, 0, z, 0.086, 1.624, 0.065, IRON)
    for r in [0.242, 0.459, 0.673]:
        for i in range(18):
            a = i * pi / 18
            b = a + pi / 18
            f.rail(
                (0.012, r * cos(a), 3.792 + r * sin(a)), (0.012, r * cos(b), 3.792 + r * sin(b)), 0.025, BRASS
            )
    for i in range(9):
        a = i * pi / 8
        f.rail(
            (0.012, 0.22 * cos(a), 3.792 + 0.22 * sin(a)),
            (0.012, 0.714 * cos(a), 3.792 + 0.714 * sin(a)),
            0.033,
            BRASS,
        )
    for s in [-1, 1]:
        f.block(0, s * 0.484, 3.473, 0.052, 0.036, 0.28, BRASS)

    def rise(t):
        return 0.139 - 0.149 * t * t

    for j in range(16):
        v = j / 8 - 1
        u = v + 0.125
        for x in [-0.059, 0.059]:
            f.face(
                (x, v, 3.017 + rise(v)),
                (x, u, 3.017 + rise(u)),
                (x, u, 3.443 + rise(u)),
                (x, v, 3.443 + rise(v)),
                IRON,
            )
        for z in [3.017, 3.443]:
            f.rail((0, v, z + rise(v)), (0, u, z + rise(u)), 0.118, IRON)
    # Folded swallowtails below the arched banner.
    for side in (-1, 1):
        for x in (-0.041, 0.041):

            def corner(u, z, x=x, side=side):
                return (x, side * u, z)

            f.face(corner(0.671, 3.099), corner(0.98, 3.037), corner(1.124, 2.88), corner(0.737, 2.86), IRON)
            f.face(corner(0.737, 2.86), corner(1.124, 2.88), corner(1.194, 2.697), corner(0.776, 2.792), IRON)
        for z in (3.83, 4.48):
            for dz in (-0.07, 0.07):
                f.rail((0, side * 0.77, z + dz), (0, side * 0.558, z - dz), 0.019, IRON)
    for angle in (0, pi):
        gild(f.child(0, 0, angle), rise)


def gild(f, rise):
    # Painted Roman capitals. Bend the tops and the baseline with the ribbon.
    for ch, t in zip("THENED", (-0.717, -0.476, -0.243, 0.161, 0.402, 0.642)):

        def point(u, v, t=t):
            y = t + 0.199 * (u - 0.5)
            return (-0.066, -y, 3.117 + rise(y) + 0.216 * v)

        def fill(a, b, c, d):
            f.face(point(*a), point(*b), point(*c), point(*d), BRASS)

        def bar(x, y, r, z):
            fill((x, y), (r, y), (r, z), (x, z))

        def stem(x, w=0.162):
            bar(x - w / 2, 0.046, x + w / 2, 0.954)
            for y, v in ((0, 0.088), (1, 0.912)):
                fill((x - 0.184, y), (x + 0.184, y), (x + w / 2, v), (x - w / 2, v))

        if ch == "T":
            # Wide head with downturned ends and a narrow, flared foot.
            bar(-0.035, 0.879, 1.035, 1)
            bar(0.406, 0.04, 0.594, 0.89)
            fill((-0.035, 0.73), (0.018, 0.73), (0.142, 0.89), (-0.035, 0.89))
            fill((1.035, 0.73), (0.982, 0.73), (0.858, 0.89), (1.035, 0.89))
            fill((0.324, 0), (0.676, 0), (0.594, 0.084), (0.406, 0.084))
        elif ch == "H":
            stem(0.176)
            stem(0.824)
            bar(0.24, 0.454, 0.76, 0.554)
        elif ch == "E":
            stem(0.189)
            for y, z in ((0, 0.118), (1, 0.882)):
                bar(0.187, y, 0.921, z)
                fill((0.757, z), (0.921, z), (0.921, y + 2 * (z - y)), (0.879, y + 2 * (z - y)))
            bar(0.227, 0.451, 0.761, 0.548)
            bar(0.709, 0.385, 0.785, 0.614)
        elif ch == "N":
            stem(0.153, 0.103)
            stem(0.833, 0.103)
            fill((0.092, 1), (0.279, 1), (0.884, 0), (0.731, 0))
        else:
            stem(0.156)
            for y, z in ((0, 0.097), (1, 0.903)):
                bar(0.151, y, 0.446, z)

            def bowl(j, inner):
                a = pi * (j / 18 - 0.5)
                return (0.44 + (0.361 if inner else 0.54) * cos(a), 0.5 + (0.404 if inner else 0.5) * sin(a))

            for j in range(18):
                fill(bowl(j, 0), bowl(j + 1, 0), bowl(j + 1, 1), bowl(j, 1))


def trolley(f):
    # Bell cart, carpeted deck, swivelling casters and the curved brass hoop.
    f.block(0, 0, 0.402, 0.631, 1.077, 0.121, BRASS)
    f.block(0, 0, 0.514, 0.637, 1.09, 0.059, WINE)
    for s in (-1, 1):
        for j in (-1, 1):
            x = s * 0.229
            y = 0.439 * j
            f.block(x, y, 0.305, 0.065, 0.084, 0.104, BRASS)
            f.limb((x - 0.052, y, 0.298), (x + 0.052, y, 0.298), 0.104, 0.104, BLACK, 12)
            f.rail((x, y, 0.573), (x, y, 1.647), 0.042, BRASS)
            f.rail((x, y, 1.647), (x * 0.48, y * 0.711, 1.866), 0.042, BRASS)
            f.rail((x * 0.48, y * 0.711, 1.866), (0, 0, 1.994), 0.041, BRASS)
        f.rail((-0.227, 0.438 * s, 1.204), (0.229, 0.438 * s, 1.204), 0.033, BRASS)
    f.ball(0, 0, 2.029, 0.071, 0.071, 0.083, BRASS)


def entrance():
    f = hall.child(0, 0, key=1901)
    # Real 3 m deep porch behind two tapered columns.
    f.block(1.544, 0, 8.039, 3.667, 10.54, 1.122, ASH)
    f.block(1.642, 0, 7.871, 3.919, 10.527, 0.186, BASE)
    for i in range(3):
        f.block(1.186 + 0.308 * i, 0, 0.174 + 0.104 * i, 4.147 - 0.552 * i, 10.502, 0.108, BASE)
    f.block(3.06, 0, 0.47, 0.234, 10.539, 7.692, ASH)
    for s in [-1, 1]:
        y = s * 1.808
        f.block(0.087, y, 0.193, 1.382, 1.385, 0.834, CREAM)
        f.block(0.082, y, 1.023, 1.414, 1.414, 0.121, ASH)
        f.lathe(
            0.083,
            y,
            [
                (1.117, 0.679),
                (1.186, 0.686),
                (1.217, 0.599),
                (1.253, 0.554),
                (1.298, 0.623),
                (1.376, 0.628),
                (1.417, 0.558),
                (1.531, 0.517),
                (3.068, 0.518),
                (7.098, 0.446),
                (7.153, 0.483),
                (7.21, 0.469),
                (7.242, 0.521),
                (7.317, 0.503),
                (7.49, 0.646),
                (7.553, 0.667),
            ],
            CREAM,
            32,
        )
        f.block(0.079, y, 7.522, 1.421, 1.421, 0.442, CREAM)
        f.block(1.541, s * 5.121, 0.472, 3.118, 0.342, 7.501, ASH)
        for k in range(14):
            f.block(1.449, s * 5.017, 0.488 + k * 0.527, 3.041, 0.283, 0.501, ASH)
        for k in range(14):
            f.block(2.885, s * 2.006, 0.481 + k * 0.529, 0.319, 0.811, 0.506, ASH)
        light(f, 3.667 * s, 0.687, 2.163, 4.74, HALL, 4, 7, 2.645)
        for k in [-1, 1]:
            for j in range(6):
                h = 1.017 + j * 0.677
                v = s * 3.667 + 0.464 * k
                for j0 in range(8):
                    a = j0 * tau / 8
                    b = a + tau / 8
                    f.rail(
                        (2.476, v + 0.342 * cos(a), h + 0.335 * sin(a)),
                        (2.476, v + 0.342 * cos(b), h + 0.335 * sin(b)),
                        0.071,
                        IRON,
                    )
        lantern(f, 1.434, 3.53 * s, 5.432)
        f.rail((1.434, 3.53 * s, 6.674), (1.434, 3.53 * s, 7.945), 0.035, IRON)
        for k in range(3):
            f.block(2.438, s * (1.025 + 0.138 * k), 0.472, 0.12, 0.165, 4.786, BRONZE)
    light(f, 0, 0.526, 2.749, 4.128, HALL, 6, 7, 2.457, True, 0.053)
    f.arch(2.199, 0, 4.652, 1.422, 0.292, 0.664, ASH, 17)
    f.block(2.314, 0, 3.919, 0.369, 2.991, 0.536, IRON)
    for s in [-1, 1]:
        for y in [0.037, 0.614, 1.204]:
            f.block(2.314, s * y, 0.512, 0.187, 0.099, 3.381, WINE)
        for z in [1.247, 2.384, 3.773]:
            f.block(2.318, s * 0.622, z, 0.212, 1.206, 0.137, WINE)
        for y in [0.339, 0.915]:
            f.block(2.185, y * s, 0.684, 0.077, 0.493, 0.427, BRONZE)
            f.block(2.122, y * s, 0.731, 0.081, 0.411, 0.339, WINE)
        for j in range(8):
            y = s * (0.093 + j * 0.163)
            f.disk(2.116, y, 4.17, 0.074, BRASS, 9)
            f.disk(2.107, y, 4.17, 0.055, IRON, 10)
    for j in range(14):
        a = pi * j / 14
        b = pi * (j + 1) / 14
        f.rail(
            (2.272, 1.276 * cos(a), 4.665 + 1.276 * sin(a)),
            (2.272, 1.276 * cos(b), 4.665 + 1.276 * sin(b)),
            0.051,
            BRASS,
        )
    for j in [-1, 0, 1]:
        f.block(2.352, j * 1.293, 0.476, 0.189, 0.13, 3.45, BRONZE)
    for s in [-1, 1]:
        f.block(2.297, s * 0.651, 0.523, 0.193, 1.154, 0.528, WINE)
        f.rail((2.196, s * 0.22, 1.353), (2.196, s * 0.22, 2.268), 0.058, BRASS)
    lantern(f, 1.13, 0, 5.73)
    f.rail((1.13, 0, 7.061), (1.13, 0, 7.945), 0.039, IRON)
    for s in [-1, 1]:
        for j in range(2):
            y = s * (2.72 + j * 1.717)
            f.lathe(-1.167, y, [(0.184, 0.157), (0.229, 0.165), (0.311, 0.039), (1.176, 0.028)], BRASS, 10)
            f.ball(-1.167, y, 1.19, 0.066, 0.066, 0.066, BRASS)
        for j in range(12):

            def p(k, s=s):
                return (-1.167, s * (2.72 + k * 1.717 / 12), 1.143 - 0.259 * sin(k * pi / 12))

            f.rail(p(j), p(j + 1), 0.042, WINE)
    trolley(f.child(0.811, -3.872, -0.36, z=0.272))
    sign(f.child(-0.896, -5.668, -pi / 2))
    sign(f.child(-0.896, 5.668, pi / 2))


def carved_end(f, y):
    # Small stone allegories with a scroll and a shield above the mezzanine.
    g = f.child(-0.114, y, z=13.598)
    g.block(0, 0, 0, 0.943, 0.853, 0.247, BASE)
    g.lathe(
        0,
        0,
        [
            (0.24, 0.252),
            (0.32, 0.227),
            (0.737, 0.159),
            (0.912, 0.262),
            (1.23, 0.194),
            (1.482, 0.298),
            (1.556, 0.191),
            (1.608, 0.111),
        ],
        ASH,
        11,
    )
    g.ball(-0.044, 0, 1.822, 0.191, 0.181, 0.249, CREAM, 11, 7)
    for i in range(9):
        a = i * tau / 9
        g.ball(-0.021 + 0.148 * cos(a), 0.147 * sin(a), 1.952, 0.093, 0.094, 0.109, BASE, 7, 4)
    for s in [-1, 1]:
        g.limb((0, s * 0.159, 0.949), (-0.163, s * 0.126, 0.626), 0.124, 0.118, CREAM)
        g.limb((-0.163, s * 0.126, 0.626), (-0.113, 0.179 * s, 0.292), 0.113, 0.083, CREAM)
        g.ball(-0.194, s * 0.174, 0.282, 0.166, 0.086, 0.057, CREAM)
        g.limb((-0.036, 0.237 * s, 1.473), (-0.116, s * 0.319, 1.157), 0.112, 0.087, CREAM)
        g.limb((-0.116, s * 0.319, 1.157), (-0.314, s * 0.176, 1.097), 0.091, 0.079, CREAM)
    g.disk(-0.35, 0, 0.903, 0.305, CREAM, 12)
    g.disk(-0.36, 0, 0.903, 0.226, BASE, 12)
    g.rail((-0.387, -0.185, 0.898), (-0.387, 0.185, 0.898), 0.05, CREAM)
    g.rail((-0.387, 0, 0.712), (-0.387, 0, 1.113), 0.053, CREAM)


def envelope():
    f = hall.child(0, 0, key=1902)

    def local(p):
        x, y = p[0] - f.x, p[1] - f.y
        return (x * f.c + y * f.s, y * f.c - x * f.s)

    record = next(r for r in data["buildings"] if r[0] == 159646583)
    footprint = Polygon([local(p) for p in record[1][0]])

    # Preserve the measured oblique rear walls, including the passage to Princes Street.
    # Cut back both returns behind the arch reveals. Their wall planes are
    # independent of the survey outline, which includes a projecting side bay.
    def reveal(inset):
        return footprint.difference(box(-1, 26.261 - inset, 14.038, 34)).difference(
            box(-1, -34, 14.038, -26.261 + inset)
        )

    low = reveal(0.759).intersection(box(0.723, -50, 50, 50)).difference(box(-1, -5.249, 3.11, 5.249))
    solid(f, low, 0.123, 9.223, ASH, BASE)
    solid(f, reveal(0.464).intersection(box(0.491, -50, 50, 50)), 9.201, 13.626, ASH, BASE)
    high = (
        reveal(0.542)
        .difference(box(-1, -33, 3.276, -22.746))
        .difference(box(-1, 22.746, 3.276, 35))
        .intersection(box(0.527, -50, 50, 50))
    )
    solid(f, high, 13.607, 26.718, ASH, SLATE)
    # The top of this five-storey block steps back from the street in two stages.
    att = high.buffer(-1.876, join_style=2)
    solid(f, att, 26.621, 30.157, ASH, SLATE)
    solid(f, att.difference(att.buffer(-0.25, join_style=2)), 30.121, 30.637, ASH, BASE)
    pent = high.buffer(-4.43, join_style=2)
    solid(f, pent, 30.069, 33.316, CREAM, BASE)
    for s in [-1, 1]:
        f.block(2.713, s * 13.049, 26.518, 0.947, 20.551, 3.392, ASH)
        f.block(2.623, s * 13.099, 29.779, 1.286, 20.712, 0.372, CREAM)
        for i in range(5):
            grille(f, s * (6.971 + 3.197 * i), 27.776, 1.041, 0.368, 2.193)
        f.block(0.229, s * 22.436, 27.029, 0.991, 0.997, 0.612, CREAM)
        f.lathe(
            0.229,
            s * 22.436,
            [(27.548, 0.514), (27.818, 0.479), (30.713, 0.171), (31.136, 0.01)],
            ASH,
            4,
            pi / 4,
        )
        # Detail the sides of the upper setback.
        g = f.child(1.843, s * 22.743, -s * pi / 2)
        g.block(0.164, 0, 13.633, 0.367, 3.287, 13.577, ASH)
        g.block(0.029, 0, 26.104, 0.466, 3.336, 0.534, CREAM)
    for i in range(-6, 7):
        light(f, i * 2.819, 30.772, 1.297, 1.652, SASH, 3, 3, 4.811)
    # Shallow blind openings between the side pediments and drum.
    for sign in [-1, 1]:
        g = f.child(1.885, sign * 24.54, key=1903)
        g.block(1.661, 0, 13.611, 0.507, 3.406, 14.38, ASH)
        g.block(1.544, 0, 27.869, 0.837, 3.504, 0.337, CREAM)
        light(g, 0, 24.369, 1.423, 2.801, SASH, 3, 5, 1.228)
    # A quiet secondary order follows the rear footprint, without rebuilding the adjoining blocks.
    pts = list(footprint.simplify(0.29).exterior.coords)
    for (x, y), (u, v) in zip(pts, pts[1:]):  # noqa: RUF007 - Python 3.9
        length = hypot(u - x, v - y)
        if min(x, u) < 13.72 or length < 5:
            continue
        a = atan2(v - y, u - x)
        if footprint.exterior.is_ccw:
            a += pi
        g = f.child((x + u) / 2, (y + v) / 2, a + pi / 2)
        if footprint.contains(Point(local(g.p(-0.46, 0)))):
            g = g.child(0, 0, pi)
        n = int(length / 3.061)
        for j in range(n):
            y0 = length * ((j + 0.5) / n - 0.5)
            for z in [2.474, 6.582, 10.333, 14.421, 18.275, 22.312]:
                light(g, y0, z, 1.395, 2.038, SASH, 3, 3, -0.146)
                g.block(-0.118, y0, z - 0.127, 0.421, 1.672, 0.13, BASE)
        for z in [8.994, 13.24, 26.221]:
            g.block(-0.071, 0, z, 0.517, length, 0.344, CREAM)


def elevation():
    f = hall
    for j in range(-7, 8):
        if abs(j) > 1:
            arcade(f, j * PITCH, abs(j) in (2, 7))
    pedestal(f, 15)
    parade(f, 13)
    for s in [-1, 1]:
        carved_end(f, 25.673 * s)
        g = f.child(7.009, 26.261 * s, -s * pi / 2, key=1903)
        for j in [-1.5, -0.5, 0.5, 1.5]:
            arcade(g, PITCH * j, True)
        pedestal(g, 4, False)
        parade(g.child(0, -s * PITCH / 2), 3)
        g.block(1.239, -s * PITCH * 0.5, 26.55, 2.421, 10.511, 4.345, ASH)
        for j in [-1, 1]:
            light(g, (j - 0.5 * s) * PITCH, 27.49, 1.396, 2.547, SASH, 3, 4, -0.223)
        temple(g.child(-0.118, -s * PITCH * 0.5))
    temple(f.child(0.592, 0))
    entrance()


def crown():
    f = hall.child(0, 0, key=1904)
    # The lantern sits on a circular drum above the front attic.
    x = 9.017
    f.lathe(
        x,
        0,
        [(32.823, 4.418), (33.506, 4.507), (33.71, 4.191), (35.658, 4.191), (35.828, 4.414), (36.054, 4.34)],
        ASH,
        64,
    )
    for j in range(32):
        g = f.child(x, 0, j * tau / 32)
        g.block(4.18, 0, 33.728, 0.208, 0.118, 1.919, CREAM)
        if j % 2 == 0:
            g.block(4.19, 0.387, 34.263, 0.091, 0.487, 0.888, SASH)
    f.lathe(x, 0, [(36.014, 4.112), (36.313, 3.642), (36.423, 2.381), (36.671, 2.276)], BASE, 56)
    for i in range(20):
        g = f.child(x, 0, tau * i / 20)

        def point(j, a, g=g):
            t = j * pi / 16
            return g.p(2.273 * cos(t) * cos(a), 2.273 * cos(t) * sin(a), 36.612 + 1.192 * sin(t))

        for j in range(8):
            a, b = point(j, 0), point(j + 1, 0)
            quad(a, b, point(j + 1, tau / 20), point(j, tau / 20), SASH, f.key)
            g.rail(
                (2.291 * cos(j * pi / 16), 0, 36.638 + 1.195 * sin(j * pi / 16)),
                (2.291 * cos((j + 1) * pi / 16), 0, 36.638 + 1.195 * sin((j + 1) * pi / 16)),
                0.081,
                VERDIGRIS,
            )
    f.lathe(x, 0, [(37.692, 0.383), (37.90, 0.337), (38.03, 0.081), (42.286, 0.033)], TRIM, 12)
    f.ball(x, 0, 42.34, 0.104, 0.104, 0.114, BRASS)
    for s in [-1, 1]:
        for j in range(6):
            g = f.child(6.721 + j * 3.117, s * 17.007)
            g.block(0, 0, 33.293, 2.976, 2.334, 0.861, SLATE)
            for k in range(12):
                g.block((k - 5.5) * 0.213, 0, 34.131, 0.076, 2.106, 0.089, TRIM)


def draw():
    envelope()
    elevation()
    crown()
    terrace()


def terrace():
    # A setback terrace around a long inset pool. Furniture placement and
    # planting are interpreted from the hotel photographs, not a floor plan.
    f = hall.child(23.318, 1.926, z=33.302, key=1905)
    deck = box(-9.588, -12.443, 10.72, 12.201)
    solid(f, deck.difference(box(-6.644, -2.132, 6.644, 2.132)), 0, 0.41, BASE)
    f.block(0, 0, 0.052, 13.353, 4.311, 0.229, POOL)
    for j in [-1, 1]:
        f.block(0, 2.282 * j, 0.386, 13.942, 0.364, 0.106, CREAM)
        f.block(6.801 * j, 0, 0.385, 0.357, 4.312, 0.104, CREAM)
        for y in [-0.357, 0.357]:
            for i in range(10):
                a = pi * i / 10
                b = pi * (i + 1) / 10
                f.rail(
                    (j * (6.6 + 0.364 * cos(a)), y, 0.473 + 0.613 * sin(a)),
                    (j * (6.6 + 0.364 * cos(b)), y, 0.473 + 0.613 * sin(b)),
                    0.055,
                    TRIM,
                )
            f.rail((j * 6.236, y, 0.118), (j * 6.236, y, 0.481), 0.055, TRIM)
        # Wine and cream striped daybeds, cushions and low side tables.
        for i in range(7):
            g = f.child((i - 3) * 2.117, j * 4.604, 0 if j > 0 else pi)
            for u in [-0.375, 0.375]:
                for v in [-0.884, 0.884]:
                    g.block(u, v, 0.394, 0.068, 0.082, 0.291, VERDIGRIS)
            g.block(0, 0, 0.628, 0.872, 2.096, 0.109, BRONZE)
            for k in range(9):
                x = (k - 4) * 0.099
                m = CREAM if k % 2 else WINE
                g.block(x, -0.339, 0.734, 0.1, 1.398, 0.136, m)
                g.rail((x, 0.379, 0.783), (x, 1.028, 1.357), 0.109, m)
            g.ball(0, 0.779, 1.264, 0.369, 0.139, 0.145, WINE, 10, 6)
            g.lathe(
                0.812,
                0,
                [
                    (0.404, 0.199),
                    (0.446, 0.22),
                    (0.491, 0.052),
                    (0.838, 0.053),
                    (0.842, 0.283),
                    (0.899, 0.278),
                ],
                BRASS,
                12,
            )
        for i in [-2, 0, 2]:
            g = f.child(2.119 * i + 0.673, 5.811 * j)
            g.lathe(0, 0, [(0.41, 0.279), (0.504, 0.252), (0.63, 0.052), (3.436, 0.039)], BRONZE, 10)
            for k in range(16):
                a = k * tau / 16
                b = (k + 1) * tau / 16

                def edge(t, h=0, g=g):
                    return g.p(1.748 * cos(t), 1.748 * sin(t), 2.774 + h)

                m = WINE if k % 2 == 0 else CREAM
                tri(g.p(0, 0, 3.323), edge(a), edge(b), m, g.key)
                quad(edge(a), edge(b), edge(b, -0.121), edge(a, -0.121), m, g.key)
            g.ball(0, 0, 3.428, 0.096, 0.096, 0.136, BRASS)
        for i in range(-4, 5):
            g = f.child(2.116 * i, j * 7.981)
            g.block(0, 0, 0.394, 1.988, 0.739, 0.603, VERDIGRIS)
            for k in range(-3, 4):
                g.ball(0.263 * k, 0, 1.134, 0.347, 0.324, 0.463 + 0.135 * cos(i + k), 149, 8, 5)
        # Glass windbreaks have a real cap and mullions.
        for i in range(17):
            t = i * 1.173 - 9
            f.block(t, 11.812 * j, 0.41, 0.053, 0.059, 1.266, IRON)
            if i < 16:
                f.block(t + 0.586, 11.812 * j, 0.465, 1.142, 0.028, 1.128, SASH)
        f.block(0.39, 11.812 * j, 1.682, 18.944, 0.076, 0.076, BRONZE)
    # Raised planters with fronds in small arching pairs.
    for x in [-8.236, 6.61]:
        for y in [-6.961, 6.96]:
            g = f.child(x, y)
            g.lathe(
                0,
                0,
                [(0.404, 0.378), (0.48, 0.391), (1.084, 0.484), (1.122, 0.513), (1.169, 0.516)],
                BASE,
                14,
            )
            g.lathe(0, 0, [(1.138, 0.081), (2.158, 0.057)], BRONZE, 8)
            for i in range(18):
                a = i * tau / 18
                h = g.child(0, 0, a)

                def leaf(j, s, i=i, h=h):
                    t = j / 6
                    return h.p(
                        t * (0.656 + 0.198 * cos(i * 17)),
                        s * 0.088 * sin(pi * t),
                        2.037 + (0.66 + 0.29 * cos(i * 5)) * sin(t * 2.71) - 0.537 * t,
                    )

                for j in range(6):
                    quad(
                        leaf(j, -1), leaf(j, 1), leaf(j + 1, 1), leaf(j + 1, -1), 149 if i % 2 else 157, g.key
                    )
    # Striped blinds on the rooftop pavilion.
    g = f.child(9.794, -0.87)
    g.block(0, 0, 0.406, 2.567, 18.216, 3.359, SASH)
    for j in range(12):
        t = (j - 5.5) * 1.612
        g.block(-1.317, t, 0.387, 0.122, 0.104, 3.411, VERDIGRIS)
        g.block(-0.844, t, 3.817, 4.742, 1.614, 0.077, ASH)
        for s in [-1, 1]:
            g.block(-1.054, t + s * 0.416, 3.879, 4.832, 0.389, 0.062, VERDIGRIS)
            g.block(-3.385, t + s * 0.416, 3.492, 0.092, 0.389, 0.428, VERDIGRIS)
        g.block(-3.34, t, 3.481, 0.047, 1.62, 0.361, CREAM)
