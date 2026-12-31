"""London Blackfriars, from Bankside to Queen Victoria Street.

Five iron spans carry a working deck between two very different entrances.
Coordinates in the station frame follow the railway north over the Thames.
See Tests/Elevations.md for survey sources and reconstruction limits.
"""

from itertools import pairwise
from math import atan2, cos, dist, hypot, pi, sin, tau

from fulham import Frame
from mesh import beam, prism, shaft
from stockedge import casting, disc
from shapely.geometry import Polygon

# The core horizon omits the station buildings and its six old pier proxies.
EXCLUDE = {
    147969007,
    152107546,
    147968999,
    147969002,
    147969004,
    164438911,
    164438920,
    1226254366,
}
SITE = Frame(-1300.965, 0, -0.024, 60360)
PADS = (-96.496, -37.229, 25.811, 84.356)
BAYS = 49
PITCH = 7.014
FIRST = -171.352
LAST = FIRST + BAYS * PITCH
RED, DARK, SLATE, ALUM = 184, 228, 175, 240
SIGN, LETTER, ARROW, GLOW, GOLD = 185, 222, 226, 193, 177
CAMERAS = [
    SITE.view(
        "Blackfriars railway bridge", (95.38, -69.57, 2.13), (9.421, 3.947, 6.124), 32
    ),
    SITE.view(
        "Blackfriars solar roof", (-19.315, 212.36, 91.721), (-1, 19.734, 13.851), 40
    ),
    SITE.view(
        "Blackfriars north entrance",
        (-76.209, 203.786, 2.421),
        (-49.103, 192.054, 7.994),
        48,
    ),
    SITE.view(
        "Blackfriars South Bank",
        (48.048, -149.605, 2.118),
        (34.056, -158.651, 4.537),
        51,
    ),
]
STUDY = [
    SITE.view(
        "Blackfriars station from the west",
        (-108.53, 46.647, 2.118),
        (-6, -37.692, 4.064),
        43,
    ),
    SITE.view(
        "Cast iron piers", (-65.433, -64.281, -1.324), (-23.118, -38.222, 4.781), 46
    ),
    SITE.view("Under the station", (47.718, -7.227, -2.716), (0, -7.773, 5.855), 53),
    SITE.view(
        "Platform four", (-14.119, -68.748, 11.689), (-11.716, -15.327, 11.831), 50
    ),
    SITE.view("Thameslink", (0.251, 15.763, 11.891), (-1.546, -31.124, 12.133), 55),
    SITE.view(
        "Blackfriars platforms", (13.749, -16.648, 11.801), (7.317, 19.714, 11.672), 54
    ),
    SITE.view("Solar bays", (33.511, 55.643, 27.753), (3.626, 26.813, 15.642), 48),
    SITE.view(
        "Bankside station doors",
        (-27.861, -162.264, 2.064),
        (-18.717, -164.231, 3.049),
        47,
    ),
    SITE.view(
        "Victoria Embankment", (49.165, 119.661, 2.169), (1.9, 122.89, 6.844), 49
    ),
    SITE.view("Thames Path", (27.814, -149.663, 1.884), (-2.523, -156.841, 2.876), 53),
    SITE.view(
        "Blackfriars departures",
        (-2.787, 83.122, 11.759),
        (-10.662, 106.217, 11.517),
        54,
    ),
    SITE.view(
        "North concourse", (-62.148, 196.567, 1.91), (-49.657, 189.864, 3.028), 47
    ),
    SITE.view(
        "The railway from Bankside",
        (68.96, -229.775, 65.985),
        (-9.012, -54.494, 11.911),
        48,
    ),
]


def part(key):
    return Frame(SITE.x, SITE.y, SITE.a, key)


def web(g, p, q, t, m):
    """Slim rail reduced to two crossing planes on repeated members."""
    x, y, z = p
    u, v, w = q
    a, b = u - x, v - y
    length = hypot(a, b)
    if length < 0.001:
        h = t * 0.5
        g.plate((x - h, y, z), (u - h, v, w), (u + h, v, w), (x + h, y, z), m)
        g.plate((x, y - h, z), (u, v - h, w), (u, v + h, w), (x, y + h, z), m)
        return
    dx, dy = -b * t * 0.5 / length, a * t * 0.5 / length
    g.plate(
        (x - dx, y - dy, z),
        (u - dx, v - dy, w),
        (u + dx, v + dy, w),
        (x + dx, y + dy, z),
        m,
    )
    g.plate(
        (x, y, z - t * 0.5),
        (u, v, w - t * 0.5),
        (u, v, w + t * 0.5),
        (x, y, z + t * 0.5),
        m,
    )


def edge(g, a, b):
    p, q = g.p(*a, 0), g.p(*b, 0)
    return Frame(
        (p[0] + q[0]) * 0.5, (p[1] + q[1]) * 0.5, atan2(q[1] - p[1], q[0] - p[0]), g.k
    ), dist(a, b)


def arrow(g, x, y, z, w, mat=ARROW):
    # Double Arrow. Raised diagonal strokes over two parallel rails.
    for s in (-1, 1):
        g.wall(x, y, z + s * w * 0.129, w, w * 0.091, mat)
        for a, b in [
            ((-0.314, 0.378), (0.214, 0.129)),
            ((0.214, 0.129), (-0.102, -0.014)),
        ]:

            def pt(p, d, s=s):
                return x + s * p[0] * w, y - 0.003, z + s * (p[1] + d) * w

            g.plate(pt(a, -0.054), pt(b, -0.054), pt(b, 0.054), pt(a, 0.054), mat)


def piers():
    f = part(60360)
    remnants = [
        (-31.684, -23.259, -97.061),
        (-31.612, -23.218, -37.555),
        (-31.642, -23.4, 25.02),
        (-31.695, -23.561, 84.46),
    ]
    for j, y in enumerate(PADS):
        spread = 24.03 if j == 3 else 14.397
        # Widened cutwaters and the two rows of free-standing cast-iron remnants.
        for side, x in [(-1, -15.252), (1, spread - 0.311)]:
            c = casting(f)
            for z, w, mat in [
                (-6.553, 3.851, 173),
                (-2.173, 3.948, 114),
                (-1.813, 3.704, 171),
                (-0.982, 3.296, 198),
                (4.878, 3.092, 173),
                (5.129, 3.264, 198),
                (6.026, 3.391, 114),
                (6.348, 3.441, 203),
            ]:
                high = {
                    -6.553: -2.171,
                    -2.173: -1.815,
                    -1.813: -0.978,
                    -0.982: 4.879,
                    4.878: 5.127,
                    5.129: 6.029,
                    6.026: 6.348,
                    6.348: 6.667,
                }[z]
                c.lathe(
                    x,
                    y,
                    [(z, w), (high, w - 0.163 if mat == 198 else w - 0.021)],
                    mat,
                    16,
                )
            c.lathe(x, y, [(6.672, 2.879), (7.64, 2.696)], 204, 16)
            for k in range(7):
                z = 0.573 * k + 0.481
                a = 3.296 - 0.163 * (z + 0.982) / 5.86
                # A partial horizontal bed joint, only on the exposed half.
                for n in range(8):
                    t = (n - 4) * pi / 8
                    b = t + pi / 8

                    def p(t, x=x, y=y, a=a, z=z, side=side):
                        return (x + side * a * cos(t), y + a * sin(t), z)

                    web(f, p(t), p(b), 0.029, 173)
            if side == 1:
                # Square front with a battered foot and stepped cornice
                # above the rebuilt cutwaters on the downstream side.
                g = f.at(x + 3.127, y, pi / 2)
                g.b(0, -0.127, -4.977, 4.944, 0.995, 4.543, 173)
                g.b(0, -0.136, -0.464, 5.048, 1.109, 0.433, 114)
                g.b(0, 0.119, -0.055, 4.873, 1.048, 5.805, 198)
                for k in range(10):
                    g.wall(0, -0.412, 0.32 + 0.519 * k, 4.862, 0.021, 114)
                for s in (-1, 1):
                    g.b(2.326 * s, -0.412, 0.208, 0.216, 0.166, 5.42, 171)
                g.b(0, -0.269, 5.591, 5.095, 0.673, 0.231, 114)
                g.b(0, -0.332, 5.814, 5.271, 0.772, 0.183, 198)
                g.b(0, -0.397, 6.008, 5.448, 0.811, 0.327, 171)
                g.b(0, -0.318, 6.322, 5.569, 0.959, 0.149, 203)
        left, right, base = remnants[j]
        for x in (left, right):
            c = casting(f)
            c.lathe(
                x, base, [(-6.45, 2.984), (-3.543, 2.781), (-3.191, 2.783)], 173, 20
            )
            c.lathe(
                x, base, [(-3.194, 2.638), (-2.658, 2.596), (-2.49, 2.055)], 114, 20
            )
            c.lathe(
                x,
                base,
                [
                    (-2.479, 2.121),
                    (-2.014, 2.13),
                    (-1.91, 1.873),
                    (-1.562, 1.741),
                    (5.293, 1.58),
                    (5.362, 1.738),
                    (5.541, 1.741),
                    (5.603, 1.831),
                    (5.894, 1.832),
                    (6.219, 2.32),
                ],
                RED,
                20,
            )
            for z, r in [
                (-2.032, 2.166),
                (-1.704, 1.892),
                (5.365, 1.777),
                (6.165, 2.391),
            ]:
                c.lathe(x, base, [(z, r), (z + 0.058, r + 0.011)], 189, 16)
            for n in range(16):
                a = n * pi / 8
                g = f.at(x, base, a)
                g.bar((1.718, 0, 5.652), (2.326, 0, 6.17), 0.141, 189)
            f.b(x, base, 6.225, 4.875, 4.875, 0.32, 184)
            f.b(x, base, 6.552, 4.934, 4.934, 0.078, 189)
            f.b(x, base, 6.644, 4.359, 4.359, 0.108, 171)
            for a in (0, pi / 2, pi, 1.5 * pi):
                g = f.at(x, base, a)
                web(g, (1.767, 0, -1.638), (1.621, 0, 5.341), 0.095, 189)
                g.b(2.214, 0, 6.107, 0.537, 1.122, 0.199, 184)
                g.b(2.246, 0, 6.612, 0.472, 1.272, 0.127, 114)
        f.b((spread - 15.931) * 0.5, y, -6.51, spread + 14.381, 5.67, 6.198, 173)
        f.b((spread - 15.931) * 0.5, y, -0.319, spread + 14.381, 4.989, 7.961, 198)
        f.b((spread - 15.931) * 0.5, y, 6.321, spread + 14.336, 5.631, 1.435, 204)


def arches():
    # The masonry still carries the five iron arches. Span centres
    # are fixed by four groups of mapped piers, including the broader north one.
    f = part(60361)
    for j, (start, end) in enumerate(pairwise((-155.671, *PADS, 140.292))):
        low, high = start + 2.423, end - 2.423
        w = high - low

        def soffit(t, j=j):
            # Landward springings clear the retained riverside lamps,
            # the Thames Path and the whole of Victoria Embankment.
            t2 = min(1, 2 * t) if j == 0 else min(1, 2 * (1 - t))
            crown = 6.004 if j == 4 else 5.769
            if (j == 0 and t <= 0.5) or (j == 4 and t >= 0.5):
                return crown - (0.801 if j == 4 else 0.943) * (1 - t2) ** 2
            return 0.505 + (crown - 0.505) * (1 - (2 * t - 1) ** 2)

        def sweep(x, t, j=j):
            if x < 16:
                return x
            return x + (
                7.388 * (0.5 - 0.5 * cos(pi * t)) if j == 3 else 7.388 if j == 4 else 0
            )

        for x in (
            -16.38,
            -13.31,
            -10.07,
            -6.714,
            -3.36,
            0,
            3.332,
            6.712,
            10.012,
            13.43,
            16.231,
        ):
            outer = abs(x) > 16
            count = 24 if outer else 12
            for k in range(count):
                a, b = k / count, (k + 1) / count
                p, q = sweep(x, a), sweep(x, b)
                u, v = low + w * a, low + w * b
                h, z = soffit(a), soffit(b)
                depth = 0.897 if outer else 0.668
                f.plate(
                    (p, u, h),
                    (q, v, z),
                    (q, v, z + depth),
                    (p, u, h + depth),
                    190 if outer else 204,
                )
                for dz, r in (
                    (0, 0.487 if outer else 0.28),
                    (depth, 0.496 if outer else 0.281),
                ):
                    f.plate(
                        (p - r, u, h + dz),
                        (q - r, v, z + dz),
                        (q + r, v, z + dz),
                        (p + r, u, h + dz),
                        227 if outer else 229,
                    )
                if outer:
                    side = 1 if x > 0 else -1
                    f.b(p, u, h + 0.082, 0.096, 0.109, depth - 0.14, 173)
                    H = h + depth
                    if 7.37 - H > 0.204:
                        # Open spandrels between paired stiffeners and top chords.
                        f.b(p, u, H, 0.334, 0.171, 7.39 - H, 227)
                        for s in (-1, 1):
                            web(
                                f,
                                (p + 0.163 * side, u, H + 0.37),
                                (p + 0.163 * side, u + s * 0.366, H + 0.083),
                                0.091,
                                190,
                            )
                            web(
                                f,
                                (p + 0.16 * side, u, 6.937),
                                (p + 0.16 * side, u + s * 0.389, 7.299),
                                0.118,
                                190,
                            )
                        if 7.37 - H > 2.41:
                            f.b(p, u, 4.677, 0.348, 0.339, 0.363, 190)
                            web(f, (p, u, 4.854), (q, v, 4.854), 0.193, 227)
                    if k % 4 == 1:
                        f.b(p, u, h + 0.041, 0.816, 0.122, depth - 0.078, 229)
                elif k % 2 == 0:
                    web(f, (p, u, h + 0.54), (p, u, 7.562), 0.224, 229)
            if outer:
                for rail, m in ((7.311, 227), (7.471, 204), (8.312, 190)):
                    for n in range(6):
                        a, b = n / 6, (n + 1) / 6
                        web(
                            f,
                            (sweep(x, a), low + w * a, rail),
                            (sweep(x, b), low + w * b, rail),
                            0.206,
                            m,
                        )
        for k in range(7):
            u = low + w * (k + 0.5) / 7
            f.b(0.11, u, 7.353, 32.469, 0.213, 0.432, 204)
            f.b(0.11, u, 7.341, 32.525, 0.511, 0.079, 190)


def deck():
    g = part(60362)
    # First vertices follow the precise end of the existing Bankside Yards deck.
    shape = [(-1323.801, -188.57), (-1300.201, -188.57)]
    shape.extend(
        g.p(x, y, 0)[:2]
        for x, y in [
            (15.879, -173.118),
            (16.566, -129.87),
            (16.291, 46.235),
            (23.642, 85.148),
            (23.261, 144.123),
            (17.712, 172.468),
            (-17.588, 172.524),
            (-17.532, 123.271),
            (-16.883, -154.595),
            (-16.933, -171.187),
        ]
    )
    prism(Polygon(shape), 7.647, 8.872, DARK, g.k, SLATE)
    # Separate maintenance rails trace the actual widening to the east.
    for a, b in pairwise(shape[2:]):
        if abs(a[1] - b[1]) < 4:
            continue
        p, q = a, b
        f = Frame(
            (p[0] + q[0]) * 0.5,
            (p[1] + q[1]) * 0.5,
            atan2(q[1] - p[1], q[0] - p[0]),
            g.k,
        )
        length = dist(a, b)
        f.b(0, -0.073, 7.727, length, 0.283, 0.931, 190)
        f.b(0, -0.198, 7.682, length, 0.522, 0.124, 204)
        f.b(0, -0.226, 8.641, length, 0.529, 0.156, 227)
        for i in range(round(length / 3.472)):
            x = ((i + 0.5) / round(length / 3.472) - 0.5) * length
            f.b(x, -0.244, 7.843, 0.083, 0.268, 0.814, 204)
        if b[1] > a[1] and b[1] > 80:
            for z in (9.352, 9.812):
                f.b(0, -0.092, z, length, 0.069, 0.063, 190)
            for i in range(round(length / 2.2)):
                x = ((i + 0.5) / round(length / 2.2) - 0.5) * length
                web(f, (x, -0.086, 8.817), (x, -0.086, 9.857), 0.071, 227)
    # Side and under-deck brackets over the north bank, clear of the Embankment.
    for x in (-14.526, -3.792, 9.413, 19.46):
        g.b(x, 137.712, 0.071, 2.344, 3.774, 7.859, 171)
        g.b(x, 137.712, 6.871, 3.181, 4.411, 0.798, 198)
    g.b(3.116, 140.167, 0.089, 40.317, 1.656, 7.638, 171)
    g.b(3.227, 138.631, 5.171, 41.286, 2.966, 2.498, 190)
    g.b(3.317, 137.241, 5.148, 41.414, 0.426, 0.212, 227)
    g.b(0, -154.232, 4.762, 33.936, 2.199, 2.904, 190)
    g.b(0, -153.149, 4.741, 34.032, 0.339, 0.169, 227)
    for side in (-1, 1):
        g.b(16.22 * side, -154.351, 0.125, 1.717, 2.084, 4.762, 171)
    g.b(22.821, 138.388, 0.123, 1.573, 2.141, 5.223, 171)
    for x in (-12.11, -2.331, 13.914):
        g.b(x, -153.591, 0.112, 2.284, 2.361, 7.616, 198)


# Track centres reconstructed at sections through mapped curves. Platform
# edges and the conductor rails follow the very same interpolation as the rails.
ALIGNMENT = [
    (-171.352, (-11.02, -7.7, 0.87, 4.425)),
    (-146, (-10.4, -7.3, 3.5, 6.9)),
    (-90, (-10.51, -7.31, 3.9, 7.341)),
    (0, (-10.58, -7.361, 4.47, 7.98)),
    (65, (-10.63, -7.4, 3.8, 8.01)),
    (86, (-10.66, -7.41, 3.21, 7.08)),
    (99, (-10.71, -7.42, 1.3, 5.12)),
    (131, (-3.6, -0.3)),
    (154, (-7.2, -3.8)),
    (172, (-9.6, -6.1)),
    (205, (-15.6, -11.9)),
]


def tracks():
    g = part(60363)
    prism(
        g.outline(
            [(-17.24, 172.411), (-2.33, 172.411), (-9.299, 205.2), (-17.76, 205.2)]
        ),
        7.639,
        8.864,
        204,
        g.k,
        SLATE,
    )
    for i in range(4):
        # Preserve all four junctions with the pre-existing, world-axis rails.
        x = -1324.012 + 5.231 + 4.117 * i
        u, v = x - g.x, -188.57 - g.y
        stations = [(u * g.c + v * g.s, -u * g.s + v * g.c)]
        stations.extend(
            (centres[i - 4], y) for y, centres in ALIGNMENT if i - 4 >= -len(centres)
        )
        for segment, ((x, a), (u, b)) in enumerate(pairwise(stations)):
            f, w = edge(g, (x, a), (u, b))
            f.flat(0, 0, 8.884, w, 2.943, 173)
            n = round(w / 0.817)
            for j in range(n):
                f.flat(
                    w * ((j + 0.5) / n - 0.5),
                    0,
                    8.907,
                    0.226,
                    2.587,
                    204 if j % 7 else 229,
                )
            for side in (-1, 1):
                # The far ends of the Bankside rails are cut on world Y,
                # so use an exact world-coordinate join for the first bay.
                end = f.p(w * 0.5, 0.716 * side, 9.015)
                start = (
                    f.p(-w * 0.5, 0.716 * side, 9.015)
                    if segment
                    else (-1324.012 + 5.231 + i * 4.117 - 0.716 * side, -188.57, 9.015)
                )
                beam(start, end, 0.106, 190, f.k)
                f.flat(0, 0.716 * side, 9.077, w, 0.067, 227)
            # The four mapped running lines use third-rail electrification.
            off = 1.159 if i % 2 else -1.159
            f.b(0, off, 9.005, w - 0.238, 0.117, 0.126, 229)
            for j in range(0, n, 4):
                f.b(w * ((j + 0.5) / n - 0.5), off, 8.904, 0.131, 0.209, 0.114, 171)
        if i < 2:
            g.b(u, b - 0.12, 9.016, 2.633, 0.531, 0.793, 204)
            g.b(u, b - 0.41, 9.647, 2.587, 0.191, 0.241, 226)
            for side in (-1, 1):
                g.b(u + 0.776 * side, b - 0.498, 9.589, 0.369, 0.327, 0.363, 229)
                g.b(u + 0.776 * side, b - 0.691, 9.799, 0.201, 0.076, 0.092, 129)
                g.bar(
                    (u + 0.766 * side, b - 0.24, 9.643),
                    (u + 0.766 * side, b - 1.53, 9.072),
                    0.228,
                    204,
                )


def platforms():
    g = part(60364)
    for i in range(3):
        sections = []
        for y, a in ALIGNMENT:
            if len(a) == 4:
                left, right = [
                    (-16.368, a[0] - 1.46),
                    (a[1] + 1.46, a[2] - 1.46),
                    (a[3] + 1.46, 16.387),
                ][i]
            elif y > 172:
                break
            elif i == 1:
                continue
            elif i == 0:
                left, right = -16.368, a[0] - 1.46
            else:
                left, right = a[1] + 1.46, 16.387
            sections.append((y, left, right))
        if i == 0:
            sections.insert(7, (99.623, -16.368, -0.25))
            sections[6] = (99, -16.368, -12.17)
            sections.insert(7, (99.617, -16.368, -12.17))
        poly = [(a, y) for y, a, b in sections] + [
            (b, y) for y, a, b in reversed(sections)
        ]
        prism(g.outline(poly), 8.875, 9.927, 171, g.k, 182)
        for (a, left, r), (b, u, v) in pairwise(sections):
            if b - a < 0.8:
                continue
            n = round((b - a) / 3.277)
            for j in range(n):
                t = (j + 0.49) / n
                x, k = left + (u - left) * t, r + (v - r) * t
                g.flat((x + k) * 0.5, a + (b - a) * t, 9.933, k - x - 0.081, 0.021, 173)
            for side, (p, q) in enumerate(((left, u), (r, v))):
                if (side == 0 and i == 0) or (side == 1 and i == 2):
                    continue
                f, w = edge(g, (p, a), (q, b))
                sign = 2 * side - 1
                for offset, z, depth, m in [
                    (0.208, 9.946, 0.416, 114),
                    (0.063, 9.954, 0.106, 222),
                    (0.574, 9.945, 0.152, 177),
                    (1.116, 9.947, 0.315, 111),
                ]:
                    f.flat(0, offset * sign, z, w, depth, m)
                f.wall(0, -0.012 * sign, 8.975, w, 0.573, 173)
                f.wall(0, -0.015 * sign, 9.718, w, 0.098, 222)
                for j in range(n):
                    x = w * ((j + 0.27) / n - 0.5)
                    f.wall(x, -0.037 * sign, 8.959, 0.474, 0.611, 171)
                    f.flat(x, 0.218 * sign, 9.961, 0.031, 0.415, 173)
    # Underlit lateral screens. Glass at the kick-plate and the high clerestory,
    # open slots between the mullions where the Thames is seen through glass.
    for side in (-1, 1):
        f = g.at(side * 16.458, (LAST + FIRST) * 0.5, side * pi / 2)
        f.b(0, 0, 8.875, LAST - FIRST, 0.279, 1.022, 190)
        f.b(0, -0.077, 9.937, LAST - FIRST, 0.237, 0.191, 204)
        for z, w, m in [
            (10.246, 0.079, 227),
            (10.96, 0.074, 227),
            (13.377, 0.201, 204),
            (14.517, 0.23, 227),
        ]:
            f.b(0, 0, z, LAST - FIRST, 0.201, w, m)
        for j in range(BAYS):
            p = PITCH * (j + 0.5 - BAYS * 0.5)
            f.wall(
                p,
                -0.031,
                10.082,
                PITCH - 0.024,
                0.921,
                (188, 191, 188, 188, 201)[j % 5],
            )
            f.wall(p, 0.044, 13.512, PITCH - 0.048, 1.021, 191 if j % 3 else 201)
            f.wall(p, -0.063, 10.323, PITCH - 0.029, 0.042, 206)
            for step in (-1, 0, 1):
                x = p + step * PITCH * 0.25
                web(f, (x, -0.044, 10.082), (x, -0.044, 14.744), 0.064, 227)
            if j % 8 == 1:
                f.wall(p, -0.106, 10.117, 0.852, 0.769, 226)
                f.wall(p, -0.12, 10.313, 0.446, 0.392, 222)
                f.wall(p, -0.136, 10.4, 0.283, 0.239, 226)


def bench(f):
    # Pressed seat shells on a single rail with yellow end and middle arms.
    for x in (-1.168, 1.168):
        f.b(x, -0.044, 9.945, 0.188, 0.445, 0.423, 229)
    f.b(0, -0.053, 10.279, 3.722, 0.16, 0.088, 204)
    for j in range(6):
        x = (j - 2.5) * 0.612
        f.flat(x, -0.191, 10.397, 0.588, 0.494, 190)
        f.wall(x, -0.429, 10.31, 0.588, 0.084, 229)
        f.plate(
            (x - 0.294, 0.051, 10.38),
            (x + 0.294, 0.051, 10.38),
            (x + 0.294, 0.189, 10.819),
            (x - 0.294, 0.189, 10.819),
            227,
        )
        f.wall(x, 0.171, 10.873, 0.588, 0.063, 229)
    for x in (-1.814, -0.603, 0.603, 1.814):
        web(f, (x, -0.362, 10.43), (x, -0.279, 10.604), 0.052, GOLD)
        web(f, (x, -0.279, 10.604), (x, 0.08, 10.639), 0.055, GOLD)


def furnishing():
    g = part(60365)
    for side in (-1, 1):
        for j in range(13):
            y = FIRST + (3.3 + j * 3) * PITCH
            if j % 3:
                bench(g.at(15.518 * side, y, -side * pi / 2))
            else:
                f = g.at(15.89 * side, y, -side * pi / 2)
                f.b(0, 0, 9.94, 3.656, 0.438, 1.363, 190)
                f.b(0, 0, 11.188, 3.783, 0.486, 0.304, LETTER)
                f.sign("LONDON BLACKFRIARS", 0, -0.259, 11.258, 3.366, 0.173, SIGN)
                for x in (-1.13, 0, 1.13):
                    f.b(x, -0.23, 10.046, 1.084, 0.151, 1.036, ALUM)
                    f.wall(x, -0.319, 10.367, 0.83, 0.539, 201 if x else 222)
                    for z in (10.438, 10.55, 10.672, 10.812):
                        f.wall(x, -0.332, z, 0.694, 0.027, 185 if not x else 227)
    for j in range(5):
        y = FIRST + (6 + j * 7) * PITCH
        for side in (-1, 1):
            bench(g.at(-1.774 + side * 0.734, y, -side * pi / 2))
        for x, num in [(-13.487, 4), (-4.247, 3), (1.031, 2), (12.27, 1)]:
            h = g.at(x, y + 3.781)
            h.b(0, 0, 12.314, 1.91, 0.256, 0.922, 204)
            for p in (-0.773, 0.781):
                h.b(p, 0, 13.197, 0.072, 0.076, 1.938, 190)
            for k in range(2):
                f = h.at(0, 0, pi * k)
                f.wall(-0.554, -0.137, 12.407, 0.664, 0.738, SIGN)
                f.sign(str(num), -0.558, -0.152, 12.532, 0.349, 0.461, 222)
                for z in (12.523, 12.733, 12.94):
                    for p in range(2):
                        f.wall(
                            0.055 + p * 0.505,
                            -0.145,
                            z,
                            [0.321, 0.436][p],
                            0.061,
                            193 if p else 187,
                        )


def roof():
    g = part(60366)

    # A sawtooth runs across the line. Each slope faces south, interrupted
    # down the middle by an exposed spine. Outboard blades fold under it.
    def z(u, t):
        return 15.263 + 1.308 * t + 0.197 * (1 - u / 19.41)

    for j in range(BAYS):
        y = FIRST + j * PITCH
        for side in (-1, 1):

            def p(x, t, dz=0, side=side, y=y):
                return side * x, y + PITCH * t, z(x, t) + dz

            g.plate(p(0, 0), p(18.021, 0), p(19.344, 1), p(0, 1), ALUM)
            g.plate(p(0, 1), p(19.344, 1), p(19.344, 1, -0.222), p(0, 1, -0.222), 190)
            g.plate(
                p(0, 1, -0.222),
                p(17.761, 1, -0.222),
                p(17.761, 1, -1.308),
                p(0, 1, -1.308),
                191,
            )
            for x in (2.612, 6.029, 9.441, 12.865, 16.24):
                web(g, p(x, 1, -0.21), p(x, 1, -1.331), 0.129, 190)
            g.plate(
                p(18.021, 0),
                p(19.344, 1),
                p(19.344, 1, -0.193),
                p(18.021, 0, -0.193),
                227,
            )
            g.plate(
                p(18.021, 0, -0.193),
                p(19.344, 1, -0.193),
                p(16.551, 1, -1.947),
                p(16.551, 0, -0.614),
                190,
            )
            web(g, p(18.021, 0, -0.146), p(19.344, 1, -0.146), 0.121, 222)
            # The dark mounting underlay avoids shimmering white pinholes
            # between neighbouring modules when seen from far up the river.
            g.plate(
                p(0.978, 0.066, 0.017),
                p(17.173, 0.066, 0.017),
                p(17.173, 0.916, 0.017),
                p(0.978, 0.916, 0.017),
                229,
            )
            # Fine separation between banks and individual modules.
            for row in range(4):
                a, b = (row * 0.209) + 0.071, (row * 0.209) + 0.276
                for column in range(11):
                    left = 1.031 + column * 1.465
                    r = left + 1.445
                    m = 228 if (column * 17 + row * 11 + j * 13) % 23 else 215
                    g.plate(
                        p(left, a, 0.035),
                        p(r, a, 0.035),
                        p(r, b, 0.035),
                        p(left, b, 0.035),
                        m,
                    )
            # Column, knife bracket, insulated panels and linear gutter light.
            g.b(16.542 * side, y, 8.742, 0.282, 0.227, 6.405, 227)
            g.b(16.558 * side, y - 0.027, 10.091, 0.377, 0.288, 0.291, 190)
            g.bar((16.509 * side, y, 13.271), (18.061 * side, y, 15.21), 0.197, 190)
            web(
                g,
                (16.733 * side, y + 0.435, 14.693),
                (16.733 * side, y + 6.536, 14.693),
                0.082,
                216,
            )
            web(g, p(17.517, 0.052, -0.426), p(18.887, 0.954, -0.48), 0.067, 216)
            g.bar((16.668 * side, y, 14.697), (0.031 * side, y, 14.878), 0.321, 190)
            # Reflector over platform, with illuminated rectangles cut into it.
            for x in (6.191, 12.841):
                u = x * side
                g.flat(u, y + 0.5 * PITCH, 14.499, 1.547, PITCH - 0.042, 227)
                g.flat(u, y + 0.5 * PITCH, 14.466, 1.283, PITCH - 0.087, 229)
                for delta in (1.74, 5.254):
                    g.flat(u, y + delta, 14.446, 0.466, 2.172, 193)
                    for k in (-1, 1):
                        g.flat(u + k * 0.221, y + delta, 14.425, 0.038, 2.172, 222)
        if j % 2 == 0:
            x = -2.554 if j < 4 else -1.641 if j < 36 else -13.98 if j < 42 else 11.281
            g.b(x, y, 9.938, 0.464, 0.419, 4.967, 227)
            g.b(x, y, 9.929, 0.491, 0.476, 0.406, 190)
            for side in (-1, 1):
                g.bar((x, y, 13.745), (x + side * 1.611, y, 14.837), 0.213, 227)
    # The north view looks down a continuous pale centre walk. Horizontal
    # louvers break the dark northern face below each splayed solar tray.
    mid = (FIRST + LAST) * 0.5
    g.b(0, mid, 15.434, 1.797, LAST - FIRST, 1.335, 229)
    g.b(0, mid, 16.758, 1.931, LAST - FIRST, 0.092, 240)
    for side in (-1, 1):
        g.b(0.891 * side, mid, 16.845, 0.091, LAST - FIRST, 0.103, 227)
    for j in range(BAYS):
        y = FIRST + (j + 1) * PITCH
        for k in range(3):
            for side in (-1, 1):
                x0, x1 = side * 0.947, side * 17.626
                h = 16.337 - k * 0.295
                web(g, (x0, y + 0.054, h), (x1, y + 0.054, h - 0.161), 0.068, 227)
    for j in range(16):
        y = LAST + (0.413 * j) - 0.51
        for k in range(10):
            a, b = k * pi / 10, (k + 1) * pi / 10

            def pt(t, y=y):
                return 2.559 * cos(t), y, 16.029 + 1.157 * sin(t)

            u, v = pt(a), pt(b)
            g.plate(u, v, (v[0], y + 0.412, v[2]), (u[0], y + 0.412, u[2]), 190)
            web(g, u, v, 0.077, 227)
    for side in (-1, 1):
        g.b(side * 2.557, LAST + 2.801, 13.865, 0.167, 6.869, 2.199, 227)
    for y in (FIRST, LAST):
        g.b(0, y, 14.711, 36.417, 0.237, 0.428, 190)
        for side in (-1, 1):
            g.b(16.239 * side, y, 9.964, 0.208, 0.199, 4.833, 227)
            g.b(16.351 * side, y, 12.818, 0.324, 0.231, 0.431, 190)


def lift(f, z):
    """Stainless lift opening, board, call pad and contrast sill."""
    f.b(0, 1.212, z, 2.315, 2.366, 3.181, 190)
    f.wall(0, 0.011, z + 0.051, 1.911, 2.439, 204)
    for side in (-1, 1):
        f.wall(0.451 * side, -0.004, z + 0.056, 0.879, 2.378, 227)
        f.wall(0.451 * side, -0.016, z + 1.016, 0.882, 0.074, 190)
        f.wall(0.971 * side, -0.014, z + 0.056, 0.114, 2.558, 171)
    f.b(0, -0.038, z + 0.01, 2.087, 0.144, 0.056, 222)
    f.b(0, -0.059, z + 2.531, 1.963, 0.261, 0.467, SIGN)
    f.sign("LIFT", 0, -0.202, z + 2.642, 0.819, 0.21, 222)
    f.wall(1.083, -0.023, z + 0.924, 0.13, 0.368, 204)
    f.wall(1.083, -0.037, z + 1.12, 0.077, 0.091, 193)
    f.flat(0, -0.398, z + 0.018, 1.951, 0.648, 111)


def escalators(f):
    # Stair and two escalator mouths in the lower hall, a shallow return
    # at the head. The machinery is deliberately outside the visible model.
    for i in range(21):
        y = 0.264 * i
        z = 0.16 + 0.164 * i
        f.b(0, y, z, 5.482, 0.273, 0.164, 190 if i % 3 else 229)
        f.flat(0, y - 0.094, z + 0.169, 5.367, 0.042, 222)
    for x in (-2.762, -1.3, 1.3, 2.762):
        f.plate(
            (x, -0.715, 0.167), (x, -0.715, 1.097), (x, 0, 1.114), (x, 0, 0.167), 188
        )
        f.plate(
            (x, 0.001, 0.169),
            (x, 0.001, 1.111),
            (x, 5.553, 4.558),
            (x, 5.553, 3.573),
            188,
        )
        f.bar((x, -0.714, 1.142), (x, 0, 1.147), 0.098, 204)
        f.bar((x, 0, 1.147), (x, 5.532, 4.572), 0.092, 204)
        f.bar((x, 0, 0.31), (x, 5.646, 3.771), 0.136, 227)
        for j in range(3):
            t = j * 0.4 + 0.141
            f.b(x, t * 5.552, 0.194 + 3.434 * t, 0.053, 0.061, 0.931, 190)
    f.b(0, 5.867, 3.504, 5.687, 0.869, 0.172, 229)
    f.wall(0, 6.245, 3.673, 5.617, 0.448, 188)


def hall(f, w, stairs):
    """Step-free approach through a generous opening into a recessed foyer."""
    f.b(0, w * 0.143, 3.526, w, 0.235, 0.344, 204)
    for x in (-0.49, 0.49):
        f.b(x * w, 0.522, 0.136, 0.419, 1.081, 3.837, 190)
        f.wall(x * w, -0.033, 0.167, 0.368, 3.788, 227)
        f.wall(x * w, -0.041, 1.061, 0.382, 0.13, 205)
    f.wall(0, 10.042, 0.143, w + 1.322, 5.102, 204)
    # Returns close the back of the foyer around the lift, with the back
    # wall set deep enough for the approach to read from outside.
    if not stairs:
        f.wall(0.168 * w, 9.696, 0.182, w * 0.601, 2.355, 229)
        f.wall(0.168 * w, 9.671, 0.431, w * 0.602, 1.613, 191)
        for j in range(3):
            f.b((j - 1) * w * 0.212 + 0.168 * w, 9.593, 0.169, 0.129, 0.188, 2.391, 190)
        f.b(0.169 * w, 9.472, 2.563, 0.617 * w, 0.361, 0.236, 227)
        f.flat(0.167 * w, 9.283, 2.533, 0.592 * w, 0.117, 214)
    f.b(0, 5.719, 4.018, w, 8.662, 0.125, 229)
    for i in range(4):
        f.flat(0, 2.042 + i * 1.861, 3.937, w - 0.575, 0.142, GLOW)
    for x in (-0.413, 0.413):
        f.b(x * w, 2.758, 0.158, 0.261, 1.318, 1.027, 190)
        f.b(x * w, 2.758, 1.176, 0.287, 1.433, 0.089, 229)
        f.flat(x * w, 2.251, 1.272, 0.193, 0.176, 177)
        f.wall(x * w, 2.073, 0.883, 0.152, 0.154, 194)
    lift(f.at(-w * 0.278, 5.861), 0.16)
    if stairs:
        escalators(f.at(w * 0.204, 3.82))
    else:
        f.b(1.177, 3.58, 2.83, 2.245, 0.217, 0.434, SIGN)
        f.sign("PLATFORMS", 1.172, 3.456, 2.941, 1.819, 0.164, LETTER)
    f.flat(-w * 0.274, 2.733, 0.179, 0.593, 5.552, 111)


def south():
    g = part(60367)
    # The fore-edge follows the river wall. The southern edge is held back
    # from the already-built commercial wedge where the two footprints meet.
    crescent = [
        (16.146, -158.4),
        (16.214, -172.206),
        (21.14, -172.231),
        (24.992, -172.168),
        (29.451, -172.201),
        (34.789, -169.678),
        (37.31, -168.234),
        (40.19, -166.799),
        (41.29, -165.968),
        (42.017, -164.74),
        (42.613, -162.605),
        (42.525, -160.767),
        (42.17, -159.26),
        (40.989, -157.587),
        (39.881, -156.71),
        (38.361, -155.839),
        (36.38, -155.036),
        (33.764, -154.414),
        (30.842, -154.423),
        (27.425, -154.58),
        (23.945, -155.31),
        (19.308, -156.835),
        (16.146, -158.4),
    ]
    prism(g.outline(crescent), 4.244, 4.661, 190, g.k, 171)
    prism(g.outline(crescent), 0.034, 0.156, 114, g.k, 105)
    # Continuous bullnose ring, stainless sill and faceted upper glass.
    for i, (a, b) in enumerate(pairwise(crescent)):
        f, w = edge(g, a, b)
        f.b(0, 0.051, 4.353, w + 0.061, 0.183, 0.116, 227)
        f.b(0, 0.377, 4.669, w, 0.119, 0.069, 190)
        f.flat(0, 0.768, 4.221, 0.196, 0.216, GLOW)
        if i in (11, 12, 13, 14, 15):
            continue
        n = max(1, round(w / 1.843))
        for j in range(n):
            x = w * ((j + 0.5) / n - 0.5)
            f.wall(
                x,
                1.125,
                0.131,
                w / n - 0.012,
                4.094,
                (228, 191, 201, 188, 191, 201)[(j + i) % 6],
            )
            f.wall(x, 1.116, 3.425, w / n - 0.014, 0.384, 206 if i % 2 else 188)
            f.wall(x, 1.097, 1.232, w / n, 0.078, 227)
            f.wall(x, 1.091, 1.355, w / n, 0.041, 227)
            f.b(x - w * 0.5 / n, 1.127, 0.156, 0.077, 0.146, 4.12, 204)
        if i % 2 == 0:
            shaft(*g.p(*a, 0.151), 4.101, 0.132, 190, g.k, 10)
    portal, w = edge(g, (41.877, -160.535), (35.441, -155.113))
    portal = portal.at(0, 0.417)
    hall(portal, 7.506, False)
    portal.b(0, 0.11, 2.984, 7.712, 0.522, 1.212, 228)
    portal.wall(0, -0.165, 3.908, 7.698, 0.123, 191)
    portal.b(0, -0.091, 2.964, 7.891, 0.403, 0.106, 227)
    arrow(portal, -2.783, -0.218, 3.567, 1.146)
    portal.sign("BLACKFRIARS", 0.644, -0.225, 3.254, 5.324, 0.61, 247, 0.142)
    portal.flat(0, -0.111, 2.937, 6.313, 0.145, 193)
    for i in range(4):
        portal.flat(0, 0.291 + i * 1.077, 0.166, 7.668, 0.033, 114)
    # The other portal is set into the railway brickwork. Keep the mapped
    # footpath along the river free between the wall and the lanterns.
    g.b(-0.852, -179.159, 0.123, 31.002, 17.441, 7.631, 173)
    g.b(-1.207, -156.252, 0.113, 31.881, 2.584, 7.638, 190)
    g.b(-0.814, -160.667, 0.108, 32.425, 0.925, 7.714, 229)
    g.b(-0.642, -163.978, 5.831, 31.278, 13.588, 1.838, 204)
    g.b(-16.516, -180.019, 0.137, 1.216, 16.46, 8.451, 200)
    g.b(-18.284, -159.979, 0.127, 2.019, 3.772, 7.533, 190)
    g.b(-18.107, -170.28, 0.132, 1.396, 4.122, 7.582, 229)
    side = g.at(-19.889, -164.835, -pi / 2)
    hall(side, 5.444, False)
    side.b(0, 1.21, 3.21, 6.185, 2.991, 1.99, 229)
    side.b(0, -0.451, 4.454, 6.31, 1.381, 0.211, 227)
    side.wall(0, -0.302, 3.342, 6.062, 1.012, 228)
    arrow(side, -2.288, -0.329, 3.832, 0.927)
    side.sign("BLACKFRIARS", 0.54, -0.339, 3.621, 4.291, 0.458, 247, 0.149)
    # Public approach, under-deck bay returns and flanking stair heads.
    g.flat(-0.193, -163.118, 0.155, 39.302, 17.598, 105)
    for x in (-14.975, -3.565, 13.175):
        lift(g.at(x, -165.691, pi), 9.939)
    for side in (-1, 1):
        f = g.at(21.911 * side, -155.155)
        f.b(0, 0, 6.197, 10.511, 6.594, 5.337, 229)
        f.b(0, 0, 11.514, 10.723, 6.853, 0.373, 227)
        f.b(0, 0, 6.127, 10.666, 6.776, 0.263, 190)
        for face, w in (
            (f.at(0, 3.305, pi), 10.523),
            (f.at(side * 5.261, 0, side * pi / 2), 6.594),
        ):
            for z in (6.568, 9.098):
                face.wall(0, -0.026, z, w, 2.372, 191)
                face.wall(0, -0.033, z + 1.728, w, 0.486, 188)
                face.b(0, -0.053, z + 2.232, w, 0.157, 0.139, 227)
            for j in range(6):
                face.b(w * (j / 6 - 0.5), -0.064, 6.43, 0.094, 0.159, 4.987, 227)
        for p in (-2.652, 2.425):
            shaft(*f.p(side * 2.191, p, 0.123), 6.113, 0.316, 190, f.k, 10)
    # Five recessed arches in the abutment, lit from the underside.
    face = g.at(0, -154.932, pi)
    for i in range(5):
        x = (i - 2) * 6.006
        face.wall(x, -0.043, 0.159, 5.449, 4.582, 204)
        face.wall(x, -0.052, 0.209, 5.143, 4.453, 191 if i % 2 else 201)
        for z in (1.561, 3.346, 4.403):
            face.wall(x, -0.067, z, 5.296, 0.082, 227)
        for j in range(5):
            face.b(x + (j - 2) * 1.24, -0.077, 0.168, 0.076, 0.167, 4.395, 190)
        for j in range(12):
            a, b = pi * j / 12, pi * (j + 1) / 12
            face.bar(
                (x + 2.833 * cos(a), -0.151, 4.133 + 1.9 * sin(a)),
                (x + 2.833 * cos(b), -0.151, 4.133 + 1.9 * sin(b)),
                0.234,
                227,
            )
        face.flat(x, -1.096, 7.603, 4.133, 0.175, 193)


def roundel(f, x, y, z, r):
    for j in range(36):
        a, b = tau * j / 36, tau * (j + 1) / 36

        def p(t, k):
            return x + r * k * cos(t), y, z + r * k * sin(t)

        f.plate(p(a, 1), p(b, 1), p(b, 0.676), p(a, 0.676), 226)
    f.b(x, y - 0.063, z - 0.211 * r, 2.412 * r, 0.103, 0.422 * r, 185)
    f.sign("UNDERGROUND", x, y - 0.124, z - 0.096 * r, 2.105 * r, 0.189 * r, 222)


def north():
    g = part(60368)
    # Low return behind the northern ticket hall, alongside the railway.
    east = [
        (-3.17, 172.708),
        (15.857, 172.661),
        (15.954, 148.711),
        (23.219, 148.698),
        (23.276, 188.413),
        (24.838, 188.532),
        (24.741, 205.306),
        (6.213, 205.297),
        (6.24, 198.531),
        (0.191, 195.316),
        (-5.063, 195.341),
        (-3.873, 188.421),
        (-3.47, 184.058),
        (-3.17, 172.708),
    ]
    prism(g.outline(east), 0.103, 13.892, 171, g.k, 190)
    for i, (a, b) in enumerate(pairwise(east)):
        f, w = edge(g, a, b)
        f.b(0, 0.018, 13.877, w, 0.152, 0.197, 227)
        if i in (3, 4, 5, 6):
            continue
        for z in (3.027, 6.489, 10.627):
            f.wall(0, -0.025, z, w, 1.843, 201)
            f.b(0, -0.062, z + 1.722, w, 0.113, 0.216, 227)
            n = max(1, round(w / 1.445))
            for k in range(n):
                x = (k / n - 0.5) * w
                f.wall(x, -0.047, z, 0.115, 1.731, 190)
    for x, y in ((4.821, 183.133), (12.983, 199.256), (18.354, 192.121)):
        g.b(x, y, 13.898, 5.073, 3.551, 0.946, 229)
        g.b(x, y, 14.783, 5.176, 3.768, 0.176, 227)
        for side in (-1, 1):
            for j in range(4):
                g.b(x, y + 1.791 * side, 14.073 + j * 0.174, 4.919, 0.109, 0.069, 190)
            shaft(*g.p(x + side * 1.361, y, 14.947), 0.114, 0.893, 173, g.k, 12)
    # Tightening approach to the covered cutting at the north end.
    g.b(-13.534, 204.973, 8.881, 9.61, 0.219, 5.185, 204)
    for side in (-1, 1):
        g.b(-13.534 + side * 4.447, 204.366, 8.886, 0.486, 1.192, 5.212, 171)
    g.b(-13.534, 204.397, 13.882, 9.692, 1.45, 0.548, 190)
    g.b(2.864, 145.619, 0.113, 40.099, 4.307, 7.691, 198)
    g.b(-7.244, 163.167, 0.118, 20.123, 19.738, 7.623, 229)
    g.b(-28.617, 188.903, 0.144, 23.334, 32.912, 7.493, 190)
    g.b(-23.913, 189.47, 7.627, 13.867, 31.627, 2.255, 171)
    g.b(-23.946, 189.535, 9.881, 14.106, 31.886, 0.169, 227)
    g.b(-26.63, 187.648, 10.036, 6.676, 17.668, 1.342, 229)
    for i in range(13):
        g.b(-26.615, 180.11 + 1.254 * i, 11.369, 6.521, 0.739, 0.116, 190)
    # Open area beyond the buffers and upstands for the north-side lifts.
    for x in (-14.925, 14.029):
        lift(g.at(x, 155.711), 9.951)
    for side in (-1, 1):
        x = -10.983 if side < 0 else 10.251
        f = g.at(x, 131.417)
        f.b(0, 0, 9.937, 4.781, 14.418, 0.16, 204)
        for k in range(24):
            f.flat(0, -6.658 + k * 0.568, 10.121, 4.223, 0.064, 190)
        for p in (-2.323, 0, 2.323):
            f.b(p, 0, 10.098, 0.098, 14.352, 0.984, 188)
            f.b(p, 0, 11.064, 0.177, 14.412, 0.114, 204)
        f.b(0, 6.863, 10.109, 4.578, 0.156, 0.974, 190)
    # Curving face of the hall, including the stone return against the offices.
    front = [
        (-34.559, 214.629),
        (-36.022, 213.868),
        (-38.163, 212.019),
        (-41.326, 208.524),
        (-43.052, 206.593),
        (-44.743, 203.674),
        (-46.653, 200.489),
        (-48.524, 196.234),
        (-49.442, 193.491),
        (-50.046, 191.057),
        (-50.625, 187.223),
        (-51.047, 183.476),
        (-51.157, 168.813),
    ]
    back = [(-31.657, 168.769), (-31.521, 205.255), (-34.404, 205.373), front[0]]
    plan = front + back
    prism(g.outline(plan), 0.029, 0.147, 114, g.k, 105)
    prism(g.outline(plan), 15.948, 16.291, 190, g.k, 171)
    for a, b in pairwise(plan):
        f, w = edge(g, a, b)
        f.b(0, 0.051, 16.25, w + 0.017, 0.129, 0.176, 227)
    for k in range(7):
        x = -49.817 + 2.814 * k
        yend = 188.347 if k == 0 else 197.171 if k == 1 else 203.716
        g.flat(x, (yend + 168.981) * 0.5, 16.307, 0.086, yend - 168.981, 229)
        g.flat(x, (yend + 169.388) * 0.5, 15.913, 0.186, yend - 169.388, 193)
    # Offset inner leaf, pale stone ends, brushed steel portal jambs.
    for i, (a, b) in enumerate(pairwise(plan)):
        f, w = edge(g, a, b)
        if i in (0, 1, 11, 12, 13, 14, 15):
            if i in (11, 12):
                for j in range(31):
                    f.b(w * (j / 31 - 0.5), -0.063, 0.183, 0.117, 0.226, 15.741, 190)
            f.wall(0, 0, 0.147, w, 15.809, 198 if i < 11 else 171)
            for j in range(7):
                f.wall(0, -0.022, 0.686 + j * 2.186, w, 0.047, 114)
            continue
        low = 4.804 if 7 <= i <= 10 else 0.163
        f.wall(0, 0.133, low, w, 15.88 - low, (191, 188, 201, 237)[i % 4])
        f.wall(0, 0.123, 9.684, w, 2.337, (188, 191, 201)[i % 3])
        f.wall(0, 0.101, 14.615, w, 0.744, 228)
        n = max(1, round(w / 1.631))
        for j in range(n):
            x = (j / n - 0.5) * w
            f.b(x, 0.091, low, 0.087, 0.178, 15.966 - low, 190)
            f.wall(x, -0.051, low, 0.047, 15.966 - low, 227)
            f.wall(x + 0.293, -0.036, low, 0.039, 15.966 - low, 171)
            for z in (5.327, 9.716, 14.917):
                f.b(x, -0.084, z, 0.211, 0.431, 0.083, 190)
        for j in range(24):
            z = 0.701 + j * 0.627
            if z < low:
                continue
            f.wall(0, -0.086, z, w, 0.057, 227)
            f.flat(0, -0.135, z + 0.063, w, 0.164, 190)
        if i in (2, 3, 4, 5, 6, 7, 9):
            x = w * 0.326 if i == 3 else 0
            for side in (-1, 1):
                f.bar(
                    (x + side * 0.436, -0.306, low),
                    (x + side * 0.078, -0.298, 8.287),
                    0.084,
                    227,
                )
                f.bar(
                    (x + side * 0.078, -0.307, 8.271),
                    (x + side * 0.493, -0.298, 15.932),
                    0.086,
                    227,
                )
            f.b(x, -0.293, low, 0.143, 0.178, 15.992 - low, 190)
    fascia = [
        (-48.557, 196.273),
        (-50.463, 197.014),
        (-51.663, 193.904),
        (-52.37, 190.947),
        (-53.075, 186.866),
        (-53.437, 183.614),
        (-51.021, 183.379),
        (-48.557, 196.273),
    ]
    prism(g.outline(fascia), 4.391, 4.831, SIGN, g.k, 227)
    for a, b in pairwise(fascia[1:6]):
        f, w = edge(g, a, b)
        f.flat(0, 0.284, 4.365, w - 0.132, 0.139, 193)
        f.wall(0, -0.024, 4.763, w, 0.07, 227)
    # Long sign is set straight across the otherwise faceted edge.
    f, w = edge(g, fascia[1], fascia[5])
    f.b(0, -0.586, 4.327, w + 0.112, 0.29, 0.548, SIGN)
    f.sign("BLACKFRIARS STATION", 0.192, -0.746, 4.474, 5.337, 0.241, 247)
    roundel(f, -3.127, -0.791, 4.639, 0.298)
    arrow(f, 3.61, -0.765, 4.645, 0.594, 222)
    hall(f.at(0, 2.011), 12.477, True)
    f.b(0, 1.075, 3.961, 12.97, 3.664, 0.378, 205)
    for j in (-2, -1, 0, 1, 2):
        f.flat(j * 2.399, 1.045, 3.946, 1.745, 0.211, 193)
    # Distinctive visible station roundel and National Rail sign on the approach.
    blade = f.at(-7.819, -1.117)
    blade.b(0, 0, 0.137, 0.158, 0.15, 3.162, 229)
    blade.b(0, 0, 3.188, 1.344, 0.163, 1.948, 222)
    roundel(blade, 0, -0.105, 3.793, 0.514)
    arrow(blade, 0, -0.111, 4.721, 0.832)
    for j in (-1, 1):
        for k in (0, 1):
            shaft(
                *f.p((5.211 + 1.007 * k) * j, -1.424, 0.125), 1.087, 0.126, 229, f.k, 8
            )
            shaft(
                *f.p((5.211 + 1.007 * k) * j, -1.424, 1.014), 0.083, 0.135, 227, f.k, 8
            )


def river_details():
    g = part(60369)
    # Footway outside the glass screens, two small running rails, drains
    # and repeated joints along the fascia, clear of the old column caps.
    for side in (-1, 1):
        end = 125.614 if side < 0 else 44.714
        first = -151.484
        length = end - first
        f = g.at(16.936 * side, 0.5 * (end + first), side * pi / 2)
        f.b(0, 0.174, 8.82, length, 0.97, 0.144, 190)
        for z, t, m in [(8.903, 0.161, 227), (9.473, 0.088, 190), (9.967, 0.121, 227)]:
            f.b(0, -0.264, z, length, t, t, m)
        n = round(length / 3.509)
        for j in range(n):
            a = length * ((j + 0.5) / n - 0.5)
            web(f, (a, -0.263, 8.969), (a, -0.263, 10.067), 0.096, 227)
            web(f, (a, -0.242, 8.977), (a, 0.331, 8.411), 0.115, 190)
            if j % 2:
                f.b(a, -0.125, 7.927, 0.318, 0.521, 0.841, 227)
                f.b(a, -0.175, 7.788, 0.46, 0.536, 0.179, 229)
        for j in range(n // 4):
            a = length * ((j + 0.5) / (n // 4) - 0.5)
            for x in (-0.62, 0.62):
                f.wall(a + x, -0.283, 8.132, 0.733, 0.266, 173)
                f.wall(a + x, -0.305, 8.226, 0.442, 0.058, 227)
    # The small navigation lights hang on the arch over the main channel.
    for side in (-1, 1):
        f = g.at(16.928 * side, (PADS[1] + PADS[2]) * 0.5, side * pi / 2)
        f.b(0, -0.029, 5.611, 3.741, 0.411, 0.653, 229)
        f.b(0, -0.073, 6.233, 3.935, 0.486, 0.081, 190)
        for j in range(3):
            x = (j - 1) * 1.201
            f.b(x, -0.263, 5.826, 0.397, 0.221, 0.378, 204)
            disc(f, x, -0.384, 6.022, 0.138, 193 if j != 1 else 177, 10)
        for x in (-1.824, 1.824):
            f.b(x, -0.166, 6.208, 0.079, 0.139, 1.384, 190)
    # Thames Path paving is fitted between the two existing lamp lines.
    g.flat(0.154, -149.336, 0.126, 54.911, 4.266, 105)
    for i in range(37):
        g.flat(-26.625 + 1.495 * i, -149.335, 0.13, 0.023, 4.265, 114)
    for i in range(3):
        g.flat(0.152, -150.371 + 1.043 * i, 0.133, 54.914, 0.027, 114)
    g.flat(0.163, -151.275, 0.142, 54.937, 0.132, 110)
    for i in range(11):
        g.flat(-25.265 + 5.027 * i, -151.26, 0.149, 0.634, 0.178, 173)
    for x in (-13.658, -8.145, -2.565, 3.016, 8.451, 14.132):
        g.b(x, -150.971, 6.934, 0.239, 3.61, 0.148, 190)
        g.flat(x, -150.947, 6.924, 0.178, 3.231, 214)
    for x in (-21.918, 21.927):
        g.flat(x, -154.551, 0.135, 10.523, 6.156, 105)
        for j in range(9):
            g.flat(x + (j - 4) * 1.213, -154.568, 0.137, 0.022, 6.148, 114)
    # Two contrasting approaches. Gritstone setts on the Thames side,
    # contrasting large format paving on the north bank.
    for x, y, w, h, a in (
        (38.562, -157.829, 11.369, 3.331, 2.441),
        (-19.944, -164.814, 7.626, 5.021, -pi / 2),
        (-52.192, 190.367, 15.635, 3.941, -1.801),
    ):
        f = g.at(x, y, a)
        f.flat(0, -h * 0.5, 0.145, w, h, 105)
        for j in range(1, 10):
            f.flat((j / 10 - 0.5) * w, -h * 0.5, 0.149, 0.019, h, 114)
        for j in range(4):
            f.flat(0, -h * (j + 0.45) / 4, 0.152, w, 0.017, 114)
        for k in range(3):
            f.flat(-w * 0.241 - k * 0.111, -h * 0.5, 0.154, 0.053, h, 111)
    # Passenger information. Suspended indicator housings, miniature
    # departure rows, raised platform numbers and a consistent running-in board.
    for y in (-118.842, -51.813, 29.222, 80.072):
        for side in (-1, 1):
            f = g.at((-3.614 if side == -1 else 0.512), y, 0 if side < 0 else pi)
            f.b(0, 0, 12.433, 2.516, 0.194, 1.024, 204)
            f.b(0, 0.012, 13.492, 2.622, 0.237, 0.113, 190)
            f.b(0, 0, 11.943, 2.51, 0.193, 0.387, SIGN)
            for x in (-0.865, 0.865):
                f.b(x, 0, 13.441, 0.078, 0.071, 1.825, 190)
            f.wall(0, -0.103, 12.514, 2.361, 0.874, 205)
            f.sign(
                "PLATFORM " + str(3 if side < 0 else 2),
                0,
                -0.114,
                12.013,
                1.838,
                0.179,
                LETTER,
            )
            for row in range(3):
                z = 12.698 + 0.212 * row
                f.wall(-0.929, -0.116, z, 0.294, 0.068, 193)
                f.wall(-0.319, -0.116, z, 0.653, 0.067, 193)
                f.wall(0.199, -0.116, z, 0.209, 0.064, 187)
                f.wall(0.883, -0.116, z, 0.402, 0.067, 214)
    for side in (-1, 1):
        f = g.at(15.995 * side, 0, -side * pi / 2)
        for y in (-77.312, 11.681, 68.173):
            f.b(y, 0, 12.139, 4.457, 0.137, 0.562, 171)
            f.wall(y, -0.083, 12.223, 4.228, 0.416, 222)
            f.sign("LONDON BLACKFRIARS", y, -0.097, 12.281, 3.954, 0.251, 185, 0.129)
            for d in (-1.675, 1.675):
                web(f, (y + d, 0, 12.694), (y + d, 0, 14.657), 0.063, 190)


def run():
    piers()
    arches()
    deck()
    tracks()
    platforms()
    furnishing()
    roof()
    south()
    north()
    river_details()
