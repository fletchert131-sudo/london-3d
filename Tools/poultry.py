"""No 1 Poultry, mapped way 143412191. See Historic England 1428881 and
City planning report 15/00496/FULL, p4. Coordinates run from the Bank prow
towards the west, with Poultry on the negative and Queen Victoria St on the
positive side. Street fittings, reliefs and interior are interpretations.
"""

from math import pi, tau, atan2, cos, sin, sqrt, hypot
from shapely import Point, Polygon, LineString
from bank_forms import Frame, BRONZE, BLACK, TRIM, IVORY, SLATE, RECESS, ENAMEL
from mesh import cap, shell, pieces, tri
from lettering import letters
import poultry_opposite

site = Frame(-387.36, 380.78, atan2(-0.598, -10), key=1880)
BANDS, BUFF, GRIT, MOSS, BAY, SHOP, COPPER, DIAL, SCARLET, TILE, LIME, LAWN, TERRA, WINDOW, BRASS = range(
    146, 161
)
centre = (43.65, 0.11)


def solid(f, shape, z, h, mat, top=None, under=None):
    for q in pieces(shape):
        rings = [list(r.coords)[:-1] for r in (q.exterior, *q.interiors)]

        def level(a):
            return [[f.p(x, y, a) for x, y in ring] for ring in rings]

        lo, hi = level(z), level(h)
        for a, b in zip(lo, hi):
            shell(a, b, mat, f.key)
        cap(hi, mat if top is None else top, f.key)
        cap(lo, mat if under is None else under, f.key)


def beam(f, a, b, z, w, h, m):
    x, y = a
    u, v = b
    f.block((x + u) / 2, (y + v) / 2, z, hypot(u - x, v - y) + 0.006, w, h, m, atan2(v - y, u - x))


def glass(f, a, b, z, t, n, rows, m=BAY, trim=COPPER):
    x, y = a
    u, v = b
    f.face((x, y, z), (u, v, z), (u, v, t), (x, y, t), m)
    for j in range(rows + 1):
        h = z + (t - z) * j / rows
        beam(f, a, b, h - 0.059, 0.162, 0.118, trim)
        if j < rows and (t - z) / rows > 1.8:
            beam(f, a, b, h + 0.38, 0.116, 0.044, trim)
    for i in range(n + 1):
        f.block(x + (u - x) * i / n, y + (v - y) * i / n, z, 0.103, 0.137, t - z, trim, atan2(v - y, u - x))


def arc(f, x, y, z, r, s, m, n=52):
    for i in range(n):
        a, b = i * tau / n, (i + 1) * tau / n

        def p(t, w):
            return (x, y + w * sin(t), z + w * cos(t))

        f.face(p(a, r), p(a, s), p(b, s), p(b, r), m)


def clock(f):
    # A glazed watch face on the line of the Bank approach. The face is
    # trapped in a brass and patinated bronze bezel let into the curved wall.
    z = 22.41
    for x, r, m in [(-0.35, 1.69, COPPER), (-0.407, 1.601, BLACK), (-0.454, 1.472, DIAL)]:
        f.disk(x, 0, z, r, m, 80)
    for i in range(72):
        a, b = i * tau / 72, (i + 1) * tau / 72

        def edge(t, x, r):
            return x, r * sin(t), z + r * cos(t)

        f.face(edge(a, -0.345, 1.69), edge(a, 0.59, 1.69), edge(b, 0.59, 1.69), edge(b, -0.345, 1.69), COPPER)
        f.face(
            edge(a, -0.345, 1.69),
            edge(a, -0.461, 1.576),
            edge(b, -0.461, 1.576),
            edge(b, -0.345, 1.69),
            BRASS,
        )
    arc(f, -0.464, 0, z, 1.452, 1.508, BRONZE, 80)
    arc(f, -0.467, 0, z, 1.382, 1.401, BRASS, 80)
    for i in range(60):
        a = i * tau / 60

        def mark(r, x=-0.482):
            return x, r * sin(a), z + r * cos(a)

        major = i % 5 == 0
        f.rail(
            mark(1.073 if major else 1.281),
            mark(1.358),
            0.086 if major else 0.027,
            SCARLET if major else ENAMEL,
        )
        if major:
            f.disk(-0.47, 1.548 * sin(a), z + 1.548 * cos(a), 0.033, BLACK, 9)
    # Stationary hands, bevels and a central hub.
    for i, r, x, w in [(50.83, 0.923, -0.56, 0.173), (9.86, 1.271, -0.64, 0.103), (31, 1.215, -0.702, 0.034)]:
        a = i * tau / 60

        def hand(d):
            return x, d * sin(a), z + d * cos(a)

        f.rail(hand(-0.245), hand(r), w, SCARLET)
        if w > 0.05:
            f.rail((x - w * 0.56, *hand(0.171)[1:]), (x - w * 0.56, *hand(r * 0.917)[1:]), 0.021, BRASS)
    for x, r, m in [(-0.731, 0.16, COPPER), (-0.754, 0.096, BRASS), (-0.777, 0.046, SCARLET)]:
        f.disk(x, 0, z, r, m, 24)


def tower():
    f = site
    # Projecting twin stone cheeks and revolving door. The arch outline is
    # cut out of the stone so that the glazed entrance has actual depth.
    for s in (-1, 1):
        shape = Polygon([(-0.237, 2.515 * s), (-0.237, 3.074 * s), (9.65, 6.37 * s), (9.65, 2.515 * s)])
        solid(f, shape, 0.096, 10.016, BANDS)
        solid(f, shape.buffer(0.061, join_style=2), 0.122, 0.632, GRIT)
        solid(
            f,
            Polygon([(2, 2.903 * s), (2, 3.748 * s), (10.1, 6.637 * s), (10.1, 2.903 * s)]),
            10.01,
            21.12,
            BANDS,
        )
        solid(
            f,
            Polygon([(3.264, 2.465 * s), (3.264, 4.293 * s), (10.11, 6.678 * s), (10.11, 2.465 * s)]),
            21.12,
            26.71,
            BUFF,
        )
        solid(
            f,
            Polygon([(3.264, 2.465 * s), (3.264, 4.293 * s), (10.11, 6.678 * s), (10.11, 2.465 * s)]),
            26.71,
            28.257,
            BUFF,
        )
        for i in range(6):
            k = 0.247 * i
            lip = Polygon(
                [
                    (2.98 - k, 2 * s),
                    (2.98 - k, (4.41 + k * 1.47) * s),
                    (10.25, (6.81 + k * 1.32) * s),
                    (10.25, 2 * s),
                ]
            )
            solid(f, lip, 28.257 + 0.058 * i, 28.318 + 0.058 * i, BUFF)
        f.block(-0.153, 2.597 * s, 0.176, 0.37, 0.317, 6.3, GRIT)
        f.block(0.171, 2.388 * s, 0.189, 0.092, 0.117, 5.865, COPPER)
        f.block(-0.393, 2.832 * s, 1.211, 0.038, 0.356, 0.59, COPPER)
        for j in range(4):
            f.block(-0.42, 2.832 * s, 1.564 - 0.058 * j, 0.011, 0.247, 0.018, BRASS)
        # Narrow retrenchments in the side wall.
        for z in (2.68, 14.2):
            g = f.child(7.772, 5.817 * s, -s * (pi / 2 - 0.328))
            g.block(-0.047, 0, z, 0.192, 0.676, 0.638, GRIT)
            g.block(-0.151, 0, z + 0.056, 0.043, 0.517, 0.538, BAY)
    arch = 6.1
    for i in range(34):
        a, b = [pi * (i + k) / 34 for k in (0, 1)]

        def v(t, x, top=False):
            return (x, 2.57 * cos(t), 10.021 if top else arch + 2.57 * sin(t))

        f.face(v(a, -0.24), v(b, -0.24), v(b, -0.24, True), v(a, -0.24, True), BANDS)
        f.face(v(a, -0.24), v(b, -0.24), v(b, 1.76), v(a, 1.76), GRIT)
    f.arch(-0.367, 0, arch, 2.393, 0.282, 0.439, GRIT, 25)
    f.arch(-0.087, 0, arch, 2.353, 0.046, 1.88, COPPER, 24)
    f.disk(1.746, 0, arch, 2.438, SHOP, 56)
    glass(f, (1.752, -2.52), (1.752, 2.52), 0.171, arch, 4, 3, SHOP)
    for z, w in [(5.94, 4.86), (6.387, 4.88), (7.468, 4.352)]:
        f.block(1.61, 0, z, 0.294, w, 0.125, COPPER)
    for s in (-1, 1):
        f.block(1.615, s * 0.793, 6.217, 0.126, 0.052, 2.347, COPPER)
    f.lathe(1.344, 0, [(0.166, 1.678), (0.284, 1.664)], GRIT, 42)
    f.lathe(1.344, 0, [(0.261, 1.58), (3.354, 1.58)], SHOP, 42)
    f.lathe(1.344, 0, [(3.342, 1.623), (3.47, 1.689), (3.727, 1.689), (3.769, 1.526)], COPPER, 42)
    for j in range(-4, 5):
        a = j * 0.337
        f.block(1.344 - 1.577 * cos(a), 1.577 * sin(a), 0.245, 0.082, 0.071, 3.178, COPPER, a)
    f.block(2.01, 0, 9.964, 4.54, 6.14, 0.233, GRIT)
    f.block(3.11, 0, 9.806, 5.43, 5.217, 0.186, GRIT)
    f.lathe(1.762, 0, [(9.531, 0.369), (9.646, 0.442)], IVORY, 18)
    for s in (-1, 1):
        glass(f, (-0.374, 0), (2.86, 3.539 * s), 10.13, 19.34, 3, 6)
        beam(f, (-0.381, 0), (2.86, 3.539 * s), 10.041, 0.328, 0.36, COPPER)
        beam(f, (-0.381, 0), (2.86, 3.539 * s), 19.227, 0.318, 0.283, COPPER)
        glass(f, (2.86, 3.539 * s), (3.76, 3.181 * s), 10.16, 19.34, 1, 6)
    # A recessed, darker lobby behind the two tiers of glazing.
    f.block(3.46, 0, 0.157, 0.308, 5.439, 9.838, RECESS)
    f.block(6.51, 0, 9.94, 5.89, 6.37, 17.952, BANDS)
    # Watch cylinder. Deep narrow slot above and cantilever decks.
    x = 3.092
    f.lathe(
        x,
        0,
        [
            (18.849, 3.129),
            (19.522, 3.286),
            (27.363, 3.286),
            (27.521, 3.182),
            (28.331, 3.182),
            (28.42, 3.292),
            (30.471, 3.292),
            (30.514, 3.214),
        ],
        BANDS,
        88,
    )
    f.lathe(x, 0, [(30.429, 3.277), (30.59, 3.319), (33.607, 3.319), (33.753, 3.38)], BANDS, 88)
    for z in (27.483, 30.524, 33.69):
        f.lathe(x, 0, [(z, 3.332), (z + 0.069, 3.358)], GRIT, 88)
    f.lathe(x, 0, [(33.74, 3.37), (33.913, 3.486), (34.083, 3.452)], COPPER, 88)
    for j in [0, pi / 2, -pi / 2, pi]:
        g = f.child(x, 0, j)
        g.block(-3.214, 0, 31.213, 0.332, 1.733, 1.246, GRIT)
        glass(g, (-3.395, -0.732), (-3.395, 0.732), 31.316, 32.356, 2, 1)
    for z in (25.26, 26.314):
        f.block(-0.217, 0, z, 0.123, 0.292, 0.561, COPPER)
    clock(f)
    f.lathe(x, 0, [(34.08, 0.266), (34.47, 0.16), (34.531, 0.065), (39.44, 0.034)], TRIM, 12)
    f.ball(x, 0, 39.466, 0.08, 0.08, 0.081, BRASS, 8, 4)
    for s in (-1, 1):
        f.block(x, s * 4.83, 29.84, 3.15, 4.57, 0.429, GRIT)
        f.block(x, s * 4.83, 30.263, 3.18, 4.607, 0.097, BUFF)
        for a in [-1, 1]:
            f.rail((x + a * 1.23, s * 3, 28.612), (x + a * 1.23, s * 6.87, 29.879), 0.265, GRIT)
            for i in range(9):
                f.block(x + a * 1.532, s * (3.034 + i * 0.505), 30.351, 0.062, 0.067, 1.318, COPPER)
            for z in [30.535, 30.841, 31.626, 31.743]:
                f.block(x + a * 1.543, 5.015 * s, z, 0.085, 4.106, 0.067, COPPER)
        for i in range(-4, 5):
            f.block(x + i * 0.379, 7.068 * s, 30.348, 0.038, 0.072, 1.314, COPPER)
        for z in [30.535, 30.841, 31.626, 31.743]:
            f.block(x, s * 7.068, z, 3.156, 0.067, 0.067, COPPER)


def bullnose(f, y, w, z=10.35):
    # Smooth granite roll over the shadow line above the colonnade.
    f.limb((-0.501, y - w / 2, z), (-0.501, y + w / 2, z), 0.679, 0.679, GRIT, 28)
    f.limb((-0.501, y - w / 2, z), (-0.501, y - w / 2 + 0.036, z), 0.689, 0.689, TRIM, 28)
    f.block(-0.053, y, z - 0.684, 0.831, w, 0.113, COPPER)
    f.block(0.231, y, z + 0.278, 1.02, w, 0.195, GRIT)


def street_bay(f, span, n):
    w = span / n
    for i in range(n + 1):
        v = w * i
        f.block(0.287, v, 0.145, 1.187, 1.387, 9.934, BANDS)
        f.block(0.264, v, 0.145, 1.268, 1.49, 0.616, GRIT)
        f.block(0.224, v, 9.578, 1.333, 1.501, 0.347, BUFF)
        f.block(0.293, v, 0.744, 1.208, 1.398, 0.085, COPPER)
        for z in [2.513, 7.441]:
            f.block(-0.357, v, z, 0.21, 0.507, 0.222, COPPER)
            f.block(-0.401, v, z - 0.027, 0.21, 0.379, 0.031, IVORY)
        if i == n:
            continue
        y = v + w * 0.5
        g = f.child(0, y)
        # Reveals, bowed bronze shopfronts and a clerestory.
        g.block(3.19, 0, 0.111, 1.48, w, 0.616, GRIT)
        for j in range(4):

            def pt(k):
                t = k / 4 - 0.5
                return 2.436 + 0.432 * t * t * 4, t * w

            glass(g, pt(j), pt(j + 1), 0.713, 4.738, 1, 1, SHOP)
        g.block(2.575, 0, 4.624, 0.63, w, 0.679, COPPER)
        g.block(2.221, 0, 4.688, 0.071, w, 0.051, BRASS)
        glass(g, (2.631, -w / 2), (2.631, w / 2), 5.303, 9.92, 3, 2, WINDOW)
        g.block(1.39, 0, 9.769, 3.319, w, 0.436, GRIT)
        for u in [-1, 1]:
            g.block(1.539, u * w * 0.25, 9.735, 0.461, 0.303, 0.048, IVORY)
            g.block(2.302, u * 0.253, 1.234, 0.062, 0.057, 1.216, BRASS)
        g.block(1.64, 0, 0.14, 2.51, w, 0.073, GRIT)
        bullnose(f, y, w - 0.014)


def bow(f, w):
    # Chord by chord, the stone spandrels stand proud of recessed windows.
    sag = 1.746
    count = 9

    def point(i, depth=0):
        t = i / count - 0.5
        return -0.239 + sag * 4 * t * t + depth, w * t

    for i in range(count):
        a, b = point(i), point(i + 1)
        for lo, hi in [
            (10.626, 12.091),
            (14.181, 15.979),
            (18.065, 19.913),
            (22.047, 23.789),
            (25.63, 27.252),
        ]:
            solid(f, Polygon([a, b, (2.433, b[1]), (2.433, a[1])]), lo, hi, BANDS)
            beam(f, a, b, hi - 0.057, 0.114, 0.108, BUFF)
        for lo, hi in [(12.083, 14.197), (15.967, 18.085), (19.906, 22.054), (23.771, 25.651)]:
            c, d = point(i, 0.389), point(i + 1, 0.389)
            glass(f, c, d, lo, hi, 2, 1, WINDOW)
            f.block(a[0] + 0.335, a[1], lo, 0.728, 0.313, hi - lo, BANDS)
            beam(f, c, d, hi - 0.251, 0.162, 0.065, TRIM)
            if not i % 2:
                f.block(c[0] - 0.096, c[1] + 0.23, lo + 0.083, 0.13, 0.194, hi - lo - 0.189, COPPER)
        beam(f, a, b, 27.235, 0.358, 0.231, BUFF)
    f.block(1.53, w / 2, 10.679, 1.807, 0.409, 16.561, BANDS)


def prism_bay(f, w, lo=10.686, top=26.545):
    for s in [-1, 1]:
        a = (-0.79, 0)
        b = (1.672, s * w * 0.5)
        glass(f, a, b, lo, top, 4, 8 if lo < 12 else 6)
        for z in (lo, top):
            beam(f, a, b, z - 0.077, 0.363, 0.228, GRIT)
        for j in range(1, 4):
            beam(f, a, b, lo + (top - lo) * j / 4 - 0.22, 0.252, 0.277, COPPER)
    f.block(-0.775, 0, lo, 0.213, 0.218, top - lo, COPPER)
    solid(
        f,
        Polygon([(-0.86, 0), (1.699, w / 2), (2.14, w / 2), (2.14, -w / 2), (1.699, -w / 2)]),
        top,
        top + 0.172,
        GRIT,
        SLATE,
    )


def relief(f, w):
    # A terracotta processional frieze. Shallow, overlapping coats,
    # banners and carriage wheels sit in the strip over the north entrance.
    f.block(-0.267, 0, 10.28, 0.562, w, 1.613, TERRA)
    for z in (10.257, 11.771):
        f.block(-0.534, 0, z, 0.413, w, 0.157, TERRA)
    for i in range(-7, 8):
        v = i * w / 16
        g = f.child(-0.621, v)
        g.ball(0, 0, 11.4, 0.131, 0.132, 0.148, TERRA, 7, 4)
        g.lathe(0, 0, [(10.704, 0.198), (10.964, 0.107), (11.218, 0.174), (11.312, 0.086)], TERRA, 7)
        for s in (-1, 1):
            g.limb((-0.064, 0, 11.177), (-0.143, s * 0.27, 10.989 + s * 0.191 * cos(i)), 0.081, 0.041, TERRA)
            g.rail((0, 0.063 * s, 10.706), (0, s * 0.173, 10.391), 0.104, TERRA)
        if not i % 4:
            g.rail((-0.145, 0.274, 10.631), (-0.145, 0.274, 11.684), 0.043, TERRA)
            g.block(-0.126, 0.437, 11.468, 0.066, 0.328, 0.23, TERRA)
        if i in [-4, -2, 2, 4]:
            arc(g, -0.247, 0, 10.689, 0.239, 0.297, TERRA, 18)
            for j in range(6):
                g.rail(
                    (-0.22, 0, 10.69),
                    (-0.223, 0.243 * sin(j * pi / 3), 10.689 + 0.243 * cos(j * pi / 3)),
                    0.035,
                    TERRA,
                )


def gate(g, span, north):
    # Battered stone portal. The left and right jambs are separate tapered
    # solids, keeping the centre of Bucklersbury Passage clear.
    for s in (-1, 1):

        def ends(z, inner, outer):
            return [
                g.p(x, s * y, z) for x, y in [(-0.734, inner), (-0.734, outer), (3.14, outer), (3.14, inner)]
            ]

        lo = ends(0.133, 4.381, span / 2)
        hi = ends(9.07, 1.763, span / 2)
        shell(lo, hi, BANDS, g.key)
        cap([hi], BANDS, g.key)
        g.block(-0.693, s * (span * 0.25 + 2.017), 0.167, 0.261, span / 2 - 3.964, 0.51, GRIT)
        g.rail((-0.781, s * 4.381, 0.209), (-0.781, s * 1.763, 9.121), 0.152, GRIT)
        g.block(2.867, s * 4.231, 0.127, 1.68, 0.419, 9.266, GRIT)
        if north:
            letters(g, "1", -0.766, s * 4.767, 5.691, 0.663, 1.47, BRASS, weight=0.174)
            letters(g, "POULTRY", -0.762, s * 4.867, 5.131, 1.923, 0.332, BRASS, weight=0.138)
        g.block(-0.891, s * 4.881, 3.038, 0.43, 0.69, 0.162, COPPER)
        g.block(-0.974, s * 4.881, 3.006, 0.21, 0.403, 0.047, IVORY)
    g.block(1.13, 0, 8.979, 3.711, span, 1.533, BANDS)
    g.block(1.581, 0, 8.815, 4.181, 5.76, 0.176, COPPER)
    for i in range(-2, 3):
        g.block(0.688, i * 0.932, 8.729, 1.672, 0.148, 0.122, IVORY)
    if north:
        relief(g, span - 0.172)
    else:
        bullnose(g, 0, span)
    # The lower glazed arc is carried on the portal. Above it a further
    # segmental office floor completes the centre of the long elevation.
    for i in range(12):

        def pt(k):
            return (-0.564 + 1.697 * (k / 6 - 1) ** 2, span * (k / 12 - 0.5))

        a, b = pt(i), pt(i + 1)
        glass(g, a, b, 11.91 if north else 10.67, 18.113, 1, 4)
        for z in [18.04, 20.58, 24.39]:
            solid(g, Polygon([a, b, (2.458, b[1]), (2.458, a[1])]), z, z + 1.76, BANDS)
        for lo, top in [(19.764, 20.61), (22.28, 24.437), (26.118, 27.062)]:
            glass(g, (a[0] + 0.301, a[1]), (b[0] + 0.301, b[1]), lo, top, 1, 1, WINDOW)
            g.block(a[0] + 0.301, a[1], lo, 0.71, 0.241, top - lo, BANDS)
        beam(g, a, b, 27.026, 0.618, 0.338, BUFF)


def wings():
    for s in [-1, 1]:
        # Set out from the two actual entrances, which have different axes.
        north = s < 0
        door = 36.52 if north else 43.96
        pitch = 0.339 if north else 0.321
        length = sqrt(1 + pitch * pitch)
        angle = -s * (pi / 2 - atan2(pitch, 1))
        end = 77.3 if north else 89.75

        def wall(x):
            return site.child(x, s * (3.074 + x * pitch), angle, key=1881)

        half = 6.339
        gate(wall(door), 2 * half, north)
        for start, finish in ((9.716, door - half / length), (door + half / length, end)):
            n = round((finish - start) * length / 4.336)
            street_bay(wall(start if s == 1 else finish), (finish - start) * length, n)
            widths = [0.378, 0.622] if finish < door else [0.303, 0.388, 0.309]
            x = start
            for i, w in enumerate(widths):
                t = (finish - start) * w
                f = wall(x + t / 2)
                if i % 2 == 0:
                    prism_bay(f, t * length)
                else:
                    bow(f, t * length)
                x += t
        f = wall(9.521)
        f.block(0.631, 0, 10.102, 2.437, 1.281, 16.31, BANDS)
        f.block(0.798, 0, 0.115, 2.143, 1.34, 9.956, BANDS)
        g = wall(end)
        g.block(0.941, 0, 0.132, 2.867, 1.532, 25.783, BANDS)
        for z in [3.371, 5.438, 14.71, 19.268]:
            g.block(-0.507, 0, z, 0.134, 0.649, 0.724, GRIT)
            g.block(-0.594, 0, z + 0.073, 0.043, 0.519, 0.591, BAY)


outline = [
    (8.87, -6.12),
    (78.21, -29.609),
    (81.113, -28.781),
    (83.663, -22.95),
    (83.76, -10.17),
    (89.08, -10.211),
    (89.192, 7.91),
    (91.09, 7.91),
    (94.87, 24.05),
    (92.3, 32.579),
    (8.87, 5.941),
]


def floors():
    # The upper slab wraps the sky court. At grade two open portals lead
    # into the same void, so a flight can continue from one street to the other.
    f = site.child(0, 0, key=1882)
    plan = Polygon(outline)
    lamp = Point(*centre).buffer(9.64, quad_segs=30)
    end = Polygon([(77, -29.53), (79, -24), (79, -10), (87, 24), (89.8, 33), (106, 36), (106, -36)])
    solid(f, plan.buffer(-1.94, join_style=2).difference(lamp), 10.34, 25.951, BANDS, SLATE, GRIT)
    solid(f, plan.intersection(end), 0.13, 24.186, BANDS, SLATE)
    solid(f, plan.intersection(end), 24.18, 26.43, BUFF, SLATE)
    solid(f, plan.intersection(end).buffer(0.063, join_style=2), 7.486, 8.992, GRIT)
    alley = LineString([(36.52, -16.1), (38.21, -10.71), centre, (43.51, 12.81), (43.96, 18.1)])
    lower = plan.buffer(-3.76, join_style=2).union(
        Polygon([(7.1, -3.23), (12, -3.71), (12, 3.33), (7.1, 3.11)])
    )
    solid(f, lower.difference(alley.buffer(3.35)).difference(lamp), 0.101, 10.391, BANDS, COPPER)
    frame = plan.difference(lamp)
    solid(f, frame.buffer(-0.082, join_style=2), 9.906, 10.589, GRIT, GRIT, COPPER)
    solid(f, frame, 25.82, 26.186, BANDS, GRIT)
    solid(f, frame.difference(frame.buffer(-0.392)), 26.166, 26.791, BUFF, GRIT)
    f.block(9.871, 0, 10.426, 1.89, 8.936, 16.282, BANDS)
    # Honeycomb roof lights above the passage between the street and court.
    for s in [-1, 1]:
        g = f.child(39.14 if s < 0 else 43.79, s * 10.047, 0.435 if s < 0 else -0.021)
        for i in range(11):
            t = i * 0.431 * s
            g.block(0, t, 9.789, 6.641, 0.058, 0.129, BRASS)
            for j in [-2, -1, 0, 1, 2]:
                g.block(j * 1.23, t, 9.813, 1.113, 0.411, 0.093, IVORY if (j + i) % 4 == 0 else GRIT)
        for i in range(-5, 6):
            g.block(i * 0.614, 2.107 * s, 9.729, 0.047, 4.651, 0.151, COPPER)


def draw():
    floors()
    wings()
    tower()
    courtyard()
    garden()
    west_end()
    poultry_opposite.draw(site)


def courtyard():
    # The courtyard is a genuine aperture. Two clear sectors at street
    # level let the passage run through the building on its original skew.
    f = site.child(*centre, key=1883)
    for j in range(36):
        t = tau * j / 36
        g = f.child(0, 0, t)
        w = 1.655
        entry = j in [8, 9, 10, 11, 23, 24, 25, 26]
        if not entry:
            glass(g, (9.371, -w / 2), (9.371, w / 2), 0.299, 6.964, 1, 3, SHOP)
            g.block(9.338, -0.794, 0.223, 0.343, 0.196, 8.62, COPPER)
            g.block(9.374, 0, 6.89, 0.493, w, 2.84, BANDS)
            if j % 3 == 0:
                g.block(8.939, 0, 0.133, 1.256, 0.819, 9.818, BANDS)
        for z in [9.582, 13.932, 18.543, 25.689]:
            g.block(9.211, 0, z, 0.85, w, 0.324, BUFF)
        g.block(9.447, 0, 9.847, 0.465, w, 4.181, BANDS)
        g.block(9.388, 0, 14.203, 0.624, w, 3.921, BANDS)
        g.block(9.017, 0, 15.157, 0.149, 1.359, 1.688, COPPER)
        glass(g, (8.921, -0.565), (8.921, 0.565), 15.288, 16.681, 1, 1)
        g.block(9.331, 0, 18.021, 0.771, w, 8.131, TILE)
        if j % 12 in [0, 1, 2, 3, 4, 8, 9, 10, 11]:
            projection = (1 - (min(j % 12, 12 - j % 12) / 5)) * 2.22
            r = 9.071 - projection
            g.block((r + 9.66) / 2, 0, 18.446, 9.66 - r, w, 7.469, TILE)
            g.block(r - 0.054, 0, 18.331, 0.322, w, 0.332, BUFF)
            for i in range(2):
                z = 19.128 + i * 3.643
                g.block(r - 0.109, 0, z, 0.266, 1.317, 2.53, [TERRA, LIME, DIAL][(j + i) % 3])
                glass(g, (r - 0.256, -0.541), (r - 0.256, 0.541), z + 0.162, z + 2.36, 1, 2)
        g.block(9.393, 0, 26.342, 0.476, w, 1.384, BANDS)
        g.block(9.316, 0, 27.672, 0.688, w, 0.194, GRIT)
        a, b = 9.032 * cos(pi / 36), 9.032 * sin(pi / 36)
        g.block(a, 0, 9.264, 0.15, b * 2 + 0.013, 0.168, BRASS)
        g.block(a, 0, 9.506, 0.447, b * 2 + 0.022, 0.114, IVORY)
    # A stepped bronze rim and radial floor inlay mark the former court.
    for r, m in [
        (6.336, COPPER),
        (6.177, BRASS),
        (5.887, COPPER),
        (2.73, GRIT),
        (2.39, BRASS),
        (0.895, BRASS),
    ]:
        for i in range(72):

            def pt(k):
                return (r * cos(k * tau / 72), r * sin(k * tau / 72))

            beam(f, pt(i), pt(i + 1), 0.193, 0.062, 0.009, m)
    for i in range(24):
        a = tau * i / 24
        g = f.child(0, 0, a)
        g.block(4.371, 0, 0.189, 2.987, 0.037, 0.009, GRIT)
        if i % 4 == 0:
            g.block(1.579, 0, 0.188, 0.768, 0.071, 0.011, COPPER)
    f.lathe(0, 0, [(0.184, 0.814), (0.198, 0.814)], GRIT, 48)


def garden():
    f = site.child(0, 0, key=1884)
    # Roof terrace, raised axial lawn and clipped hedges above the eastern
    # part, rooflights and restaurant pavilion around the open court.
    lawn = Polygon([(10.55, -3.217), (31.73, -7.671), (31.73, 7.794), (10.55, 3.2)])
    solid(f, lawn, 26.159, 26.413, GRIT, LAWN)
    for s in (-1, 1):
        for i in range(10):
            x = 11.47 + 2.047 * i
            y = (4.739 + 0.213 * (x - 11)) * s
            f.block(x, y, 26.138, 2.122, 1.228, 0.397, GRIT, 0.211 * s)
            f.block(x, y, 26.469, 2.107, 1.157, 0.721, MOSS, 0.211 * s)
            if i % 2 == 0:
                f.lathe(x, y, [(27.177, 0.123), (27.731, 0.111)], COPPER, 7)
                f.ball(x, y, 28.146, 0.638, 0.618, 0.824, MOSS, 9, 5)
        for i in range(15):
            x = 29.4 + i * 2.88
            y = s * (0.326 * x + 1.126)
            f.block(x, y, 26.14, 3.024, 0.462, 0.922, MOSS, s * 0.315)
            f.block(x, y, 26.167, 0.134, 0.123, 1.639, BRONZE)
            f.block(x, y, 27.732, 3.092, 0.103, 0.082, TRIM, s * 0.315)
    g = f.child(0, 0)
    for i in range(3):
        g.block(66.37, 0, 26.11, 24.756, 24.254 - i * 1.316, 3.191 + 0.281 * i, GRIT)
    for s in [-1, 1]:
        for j in range(13):
            x = 55.12 + j * 1.836
            glass(g, (x - 0.9, s * 12.197), (x + 0.9, s * 12.197), 26.338, 29.207, 1, 1, SHOP)
            g.block(x, s * 13.27, 29.236, 1.815, 3.031, 0.092, IVORY)
            g.block(x, s * 14.491, 26.158, 0.119, 0.119, 3.179, COPPER)
        for j in range(6):
            for lane in [0, 1]:
                x, y = 61.739 + 2.795 * j, (15.949 + 2.314 * lane) * s
                g.lathe(x, y, [(26.18, 0.271), (26.24, 0.261), (26.273, 0.041), (26.906, 0.041)], COPPER, 8)
                g.lathe(x, y, [(26.898, 0.575), (26.984, 0.575)], BUFF, 14)
                for d in [-1, 1]:
                    g.block(x + d * 0.898, y, 26.187, 0.43, 0.449, 0.511, BRONZE)
                    g.block(x + d * 1.058, y, 26.688, 0.091, 0.453, 0.382, TILE)
    for j in range(4):
        x = 57.286 + 6.017 * j
        g.block(x, 0, 29.531, 4.019, 16.432, 0.721, GRIT)
        for k in range(12):
            g.block(x, k * 1.291 - 7.115, 30.237, 3.876, 1.223, 0.138, BAY)
    for j in range(5):
        for i in range(2):
            x, y = 81.31 + i * 3.772, 4.031 * j - 6.737
            g.block(x, y, 26.184, 3.152, 3.469, 1.635, GRIT)
            g.lathe(x, y, [(27.789, 1.384), (28.189, 1.31)], TRIM, 16)
            g.lathe(x, y, [(28.183, 1.176), (28.209, 1.167)], RECESS, 19)
            for k in range(-3, 4):
                g.block(x + 0.282 * k, y, 28.214, 0.09, 1.893, 0.082, TRIM)


def west_end():
    f = site.child(0, 0, key=1885)
    # Follow the breaks in the mapped rear elevation, including the two returns.
    for i, ((x, y), (u, v)) in enumerate(zip(outline[1:-2], outline[2:-1])):
        g = f.child(x, y, atan2(v - y, u - x) + pi / 2)
        w = hypot(u - x, v - y)
        n = int(w / 2.73)
        # Lay each course around slim recessed lights on the service elevation.
        sill = 9.041
        for z in [11.893, 15.593, 19.287, 22.228]:
            mat = BUFF if z > 19 and i >= 6 else BANDS
            g.block(-0.081, -w / 2, sill, 0.199, w + 0.029, z - sill, mat)
            if n == 0:
                g.block(-0.083, -w / 2, z, 0.199, w + 0.025, 0.617, mat)
            for j in range(n):
                t = -(j + 0.5) * w / n
                half = w / (2 * n)
                for sign in (-1, 1):
                    g.block(-0.079, t + sign * (half + 0.467) * 0.5, z, 0.199, half - 0.461, 0.616, mat)
                g.block(-0.012, t, z, 0.05, 0.946, 0.617, RECESS)
                g.block(-0.034, t, z + 0.039, 0.029, 0.843, 0.523, WINDOW)
                g.block(-0.114, t, z - 0.038, 0.286, 1.029, 0.073, GRIT)
            sill = z + 0.616
        g.block(-0.081, -w / 2, sill, 0.199, w + 0.029, 26.444 - sill, BUFF)
        g.block(-0.094, -w / 2, 7.457, 0.326, w + 0.092, 1.602, GRIT)
        g.block(-0.227, -w / 2, 7.423, 0.151, w + 0.106, 0.124, COPPER)
        g.block(-0.05, -w / 2, 0.103, 0.143, w + 0.051, 0.482, GRIT)
        if i == 7:
            # Triangular opening beneath the grey stone band.
            for side, r, z in [(-0.098, 1.604, 4.52), (-0.124, 1.393, 4.634)]:
                pts = [g.p(side, -w / 2 + d, z + h) for d, h in [(-r, 0), (r, 0), (0, 1.593 * r)]]
                tri(*pts, GRIT if side > -0.11 else WINDOW, f.key)
            g.block(-0.141, -w / 2, 4.629, 0.042, 0.054, 2.177, COPPER)
        elif n >= 2:
            for j in range(n):
                t = -(j + 0.5) * w / n
                b = w / n - 0.41
                g.block(-0.044, t, 0.526, 0.139, b, 5.734, COPPER)
                glass(g, (-0.132, t - b / 2 + 0.107), (-0.132, t + b / 2 - 0.107), 0.614, 5.166, 2, 2, SHOP)
                for k in range(7):
                    g.block(-0.136, t, 5.312 + 0.131 * k, 0.115, b - 0.171, 0.049, GRIT)
