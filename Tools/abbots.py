"""St Mary Abbots, Kensington. One frame from the west doors to the chancel.

The two axes follow the church rather than the street. The offset steeple
marks the north-east corner. The tip height follows the parish figure.
"""

from itertools import pairwise
from math import atan2, cos, dist, pi, sin, tau


from fulham import Frame
from mesh import cap, loft, prism, shaft, tri
from stockedge import casting, disc
from trees import plane

EXCLUDE = {110348060}
WEST = Frame(-7467.23, -853.305, 0.299, 60660)
TOWER = (48.37, 11.183)
TIP = 278 * 0.3048
RAG, BATH, DARK, JOINT = 138, 182, 173, 204
LIGHT, SLATE, PITCH = 198, 229, 205
HONEY, OAK, GLASS, AMBER, LEAD = 212, 200, 191, 187, 228
CAMERAS = [
    WEST.view("St Mary Abbots", (115.911, -91.381, 43.712), (48.317, 11.16, 36.92), 52),
    WEST.view("St Mary Abbots from the High Street", (58.4, -68.212, 1.92), (48.34, 10.82, 33.11), 58),
    WEST.view("St Mary Abbots west doors", (-16.283, 0.962, 2.258), (-0.212, 0.261, 7.027), 67),
    WEST.view("St Mary Abbots cloister", (48.114, -45.213, 2.079), (48.715, -31.383, 4.411), 54),
]
STUDY = [
    WEST.view("Abbots steeple", (99.081, -27.882, 61.13), (48.361, 11.28, 59.941), 47),
    WEST.view("Bell louvres", (67.731, 17.063, 28.327), (52.386, 11.486, 30.572), 46),
    WEST.view("Abbots west tympanum", (-5.556, 0.237, 2.613), (-0.511, 0.032, 2.969), 70),
    WEST.view("Abbots south door", (9.883, -12.607, 2.014), (16.898, -13.013, 3.391), 54),
    WEST.view("Abbots through arch", (49.182, -37.028, 2.006), (49.33, -30.647, 2.978), 58),
    WEST.view("Abbots Cloister Walk", (40.991, -29.145, 1.971), (30.732, -25.252, 2.513), 62),
    WEST.view("Abbots east window", (61.951, -1.934, 2.028), (48.791, 0.847, 9.042), 63),
    WEST.view("Abbots north path", (36.171, 18.856, 2.051), (21.69, 14.873, 4.66), 58),
    WEST.view("Abbots graveyard", (-13.171, 10.46, 2.219), (0.146, 8.983, 4.824), 55),
    WEST.view("Abbots slate roofs", (-6.137, -64.788, 59.397), (19.077, -1.363, 13.163), 50),
    WEST.view("Abbots Church Court", (37.671, -42.071, 2.19), (46.224, -33.128, 5.379), 58),
    WEST.view("Abbots and the High Street", (55.93, -117.661, 28.919), (48.128, 11.084, 36.728), 45),
    WEST.view("Kensington War Memorial", (65.74, -41.88, 2.1), (60.984, -32.064, 3.301), 48),
    WEST.view("Flower Corner", (42.32, -41.06, 2.12), (43.73, -35.42, 1.68), 48),
    WEST.view("Abbots from Kensington Church Street", (67.816, -12.347, 2.19), (48.94, -0.617, 9.278), 59),
    WEST.view("Abbots south porch", (36.063, -26.923, 1.882), (21.863, -12.314, 2.482), 53),
    WEST.view("Abbots tracery", (-11.213, 0.62, 16.247), (0.216, 0.158, 16.819), 68),
]


def part(key):
    return Frame(WEST.x, WEST.y, WEST.a, key)


def segment(f, a, b):
    return f.at((a[0] + b[0]) * 0.5, (a[1] + b[1]) * 0.5, atan2(b[1] - a[1], b[0] - a[0])), dist(a, b)


def fill(f, a, b, c, m):
    tri(f.p(*a), f.p(*b), f.p(*c), m, f.k)


def wire(f, a, b, t, m):
    """Two perpendicular webs for thin lead cames, stems and ironwork."""
    x, y, z = a
    u, v, w = b
    r = t * 0.5
    length = dist((x, y), (u, v))
    if length < 0.0001:
        f.plate((x - r, y, z), (x + r, y, z), (u + r, v, w), (u - r, v, w), m)
        f.plate((x, y - r, z), (x, y + r, z), (u, v + r, w), (u, v - r, w), m)
    else:
        dx, dy = (v - y) * r / length, (x - u) * r / length
        f.plate((x - dx, y - dy, z), (x + dx, y + dy, z), (u + dx, v + dy, w), (u - dx, v - dy, w), m)
        f.plate((x, y, z - r), (x, y, z + r), (u, v, w + r), (u, v, w - r), m)


def curve(a, h, n):
    r = (a * a + h * h) / (2 * a)
    t = atan2(h, r - a)
    half = [(a - r + r * cos(i * t / n), r * sin(i * t / n)) for i in range(n)]
    return [(-x, z) for x, z in half] + [(0, h)] + half[::-1]


def head(f, y, z, a, h, m, n=7):
    for (x, b), (u, c) in pairwise(curve(a, h, n)):
        fill(f, (0, y, z), (x, y, z + b), (u, y, z + c), m)


def band(f, y, z, a, h, w, m, n=7, depth=0):
    inner, outer = curve(a, h, n), curve(a + w, h + w * 1.093, n)
    for (x, b), (u, c), (p, d), (q, e) in zip(inner, inner[1:], outer, outer[1:], strict=False):
        f.plate((x, y, z + b), (u, y, z + c), (q, y, z + e), (p, y, z + d), m)
        if depth:
            f.plate(
                (x, y, z + b),
                (u, y, z + c),
                (u, y + depth, z + c),
                (x, y + depth, z + b),
                DARK if m == JOINT else m,
            )
            f.plate((p, y, z + d), (q, y, z + e), (q, y + depth, z + e), (p, y + depth, z + d), m)


def circle(f, x, y, z, r, t, m, n=20):
    for j in range(n):
        a, b = tau * j / n, tau * (j + 1) / n
        f.plate(
            (x + r * cos(a), y, z + r * sin(a)),
            (x + r * cos(b), y, z + r * sin(b)),
            (x + (r - t) * cos(b), y, z + (r - t) * sin(b)),
            (x + (r - t) * cos(a), y, z + (r - t) * sin(a)),
            m,
        )


def rose(f, y, z, r, n=6):
    # Quatrefoils and sexfoils. Narrow cusp openings leave the darker
    # inner rim visible between the tracery and the pale outer moulding.
    disc(f, 0, y, z, r * 1.059, DARK, 24)
    disc(f, 0, y - 0.011, z, r, GLASS, 24)
    circle(f, 0, y - 0.026, z, r * 1.087, r * 0.119, BATH)
    circle(f, 0, y - 0.044, z, r * 0.939, r * 0.041, HONEY)
    for j in range(n):
        a = (j + 0.5) * tau / n
        x, v = r * 0.584 * cos(a), r * 0.584 * sin(a)
        k = r * (0.335 if n > 4 else 0.383)
        disc(f, x, y - 0.052, z + v, k, 188 if j % 3 else 192, 10)
        circle(f, x, y - 0.065, z + v, k, k * 0.203, BATH, 10)
        if r > 0.9:
            circle(f, x, y - 0.074, z + v, k * 0.473, k * 0.109, AMBER, 8)
    circle(f, 0, y - 0.083, z, r * 0.307, r * 0.077, BATH, 12)
    disc(f, 0, y - 0.088, z, r * 0.131, 187, 8)


def light(f, z, s, a, h, index=0, m=GLASS, fine=False):
    """One deeply shaded lancet with alternating stained lights."""
    f.wall(0, -0.017, z, 2 * a, s - z, PITCH if m == PITCH else LEAD)
    head(f, -0.018, s, a, h, m, 5)
    band(f, -0.083, s, a, h, 0.121, BATH, 5, 0.081 if fine else 0)
    for side in (-1, 1):
        f.b((a + 0.065) * side, -0.069, z, 0.141, 0.155, s - z + 0.009, BATH)
    f.b(0, -0.102, z - 0.147, a * 2 + 0.427, 0.268, 0.157, LIGHT)
    if m == PITCH:
        return
    f.wall(0, -0.027, z + 0.082, 1.823 * a, s - z - 0.076, m)
    for i in range(2):
        f.wall(
            (i - 0.5) * 0.771 * a,
            -0.039,
            z + 0.162,
            0.376 * a,
            s - z - 0.268,
            (191, 192, 188, 228, 191)[(index + i) % 5],
        )
    n = max(1, round((s - z) / (0.863 if fine else 1.286)))
    for j in range(1, n):
        t = z + j * (s - z) / n
        f.wall(0, -0.052, t, 1.899 * a, 0.038, JOINT)
        if fine and j % 2 == 1:
            for side in (-1, 1):
                x = side * a * 0.419
                f.plate(
                    (x, -0.062, t + 0.187),
                    (x + a * 0.221, -0.062, t + 0.385),
                    (x, -0.062, t + 0.575),
                    (x - a * 0.221, -0.062, t + 0.385),
                    [188, 189, 187, 191, 215][(index + j + side) % 5],
                )


def paired(f, z, s, a, fine=False, variant=0):
    """Two inset pointed lights, pierced head and a stepped outer hood."""
    rise = a * 1.59
    f.wall(0, -0.013, z, 2 * a, s - z, DARK)
    head(f, -0.013, s, a, rise, JOINT)
    for side in (-1, 1):
        light(
            f.at(side * a * 0.485, -0.021),
            z + 0.096,
            s - 0.081,
            a * 0.39,
            a * 0.733,
            variant + side,
            GLASS if variant % 3 else 188,
            fine,
        )
    rose(f, -0.084, s + rise * 0.515, a * 0.258, 4)
    band(f, -0.181, s, a, rise, 0.169, HONEY, 7, 0.166)
    band(f, -0.218, s, a + 0.195, rise + 0.209, 0.081, BATH, 7)
    for side in (-1, 1):
        f.b(side * (a + 0.096), -0.132, z, 0.213, 0.224, s - z, BATH)
        f.b(side * (a + 0.091), -0.159, s - 0.167, 0.294, 0.271, 0.178, 182)
        f.wall(side * (a + 0.021), -0.262, z + 0.011, 0.038, s - z - 0.176, 173)
    f.b(0, -0.147, z - 0.201, 2 * a + 0.546, 0.379, 0.249, BATH)
    if fine:
        # Inset foil and a returned hood above each glazed pair.
        for side in (-1, 1):
            x = side * a * 0.707
            band(f.at(x, 0), -0.109, s - 0.047, 0.241 * a, 0.413 * a, 0.068, 182, 5)
            disc(f, side * (a + 0.209), -0.251, s - 0.03, 0.118, 114, 10)
            disc(f, side * (a + 0.209), -0.27, s - 0.023, 0.069, 182, 8)
            for i in range(2):
                u = side * a * (0.485 + 0.173 * (i - 0.5))
                f.wall(u, -0.093, z + 0.217, 0.019, s - z - 0.386, 204)
            f.wall(side * (a + 0.171), -0.267, z + 0.132, 0.033, s - z - 0.369, 114)
        f.b(0, -0.131, z + 0.046, 0.088, 0.268, s - z + 0.168, 182)
        f.b(0, -0.179, s - 0.211, 0.262, 0.248, 0.197, 114)


def cross(f, x, z, h):
    f.b(x, 0, z, 0.114 * h, 0.117 * h, h, BATH)
    f.b(x, 0, z + 0.61 * h, 0.604 * h, 0.133 * h, 0.103 * h, LIGHT)
    for p in (-1, 1):
        f.b(x + p * 0.325 * h, 0, z + 0.547 * h, 0.09 * h, 0.128 * h, 0.221 * h, BATH)
    f.b(x, 0, z + 0.907 * h, 0.195 * h, 0.127 * h, 0.095 * h, BATH)


def point(f, z, w, h, ornate=False):
    """A little octagonal stone pyramid over projecting stops and caps."""

    def ring(r, t):
        return [f.p(r * cos((j + 0.5) * pi / 4), r * sin((j + 0.5) * pi / 4), t) for j in range(8)]

    loft(
        [
            ring(w * 0.556, z),
            ring(w * 0.585, z + 0.081 * h),
            ring(w * 0.529, z + 0.113 * h),
            ring(w * 0.043, z + 0.947 * h),
        ],
        BATH,
        f.k,
    )
    casting(f).lathe(
        0,
        0,
        [
            (z + 0.929 * h, w * 0.058),
            (z + 0.95 * h, w * 0.109),
            (z + 0.967 * h, w * 0.081),
            (z + h, w * 0.038),
        ],
        HONEY,
        6,
    )
    for j in range(4 if ornate else 2):
        p = f.at(0, 0, j * pi / 2 if ornate else j * pi)
        wire(p, (0, -w * 0.507, z + 0.123 * h), (0, -w * 0.051, z + 0.928 * h), w * 0.035, 114)
        if ornate:
            for k in range(1, 8):
                t = k * 0.099
                p.b(
                    0,
                    -w * (0.522 - 0.563 * t),
                    z + (0.114 + t) * h,
                    w * 0.111,
                    w * 0.143,
                    w * 0.108,
                    114 if k % 2 else BATH,
                )


def buttress(f, z, w, d, h):
    # Stepped outer projection with sloping stone weatherings.
    for j, (lo, hi) in enumerate(pairwise((0, 0.209, 0.621, 1))):
        a, b = z + lo * h, z + hi * h
        r = d * (1 - j * 0.19)
        u = w * (1 - j * 0.141)
        f.b(0, -r * 0.465, a, u, r, b - a - 0.148, RAG)
        f.b(0, -r * 0.514, b - 0.257, u + 0.139, r + 0.137, 0.164, BATH)
        f.plate(
            (-u * 0.53, -r - 0.064, b - 0.109),
            (u * 0.53, -r - 0.064, b - 0.109),
            (u * 0.53, 0.081, b + 0.529),
            (-u * 0.53, 0.081, b + 0.529),
            HONEY,
        )
        for side in (-1, 1):
            x = u * 0.51 * side
            fill(f, (x, -r - 0.061, b - 0.105), (x, 0.067, b + 0.528), (x, 0.067, b - 0.105), BATH)
            f.wall(u * 0.424 * side, -r * 0.971, a + 0.117, u * 0.156, b - a - 0.454, HONEY)
    if h > 9:
        point(f.at(0, -d * 0.36), z + h + 0.161, w * 0.84, 1.842)


def broach():
    g = part(60661).at(*TOWER)
    # Four masonry stages below the parapet. The tower stands at the side
    # of the chancel, never over the crossing.
    g.b(0, 0, 0.104, 9.318, 9.311, 37.721, RAG)
    for z, w, h, m in [
        (0.137, 9.768, 0.679, 173),
        (0.819, 9.655, 0.342, HONEY),
        (7.709, 9.481, 0.286, BATH),
        (14.477, 9.604, 0.309, HONEY),
        (22.34, 9.712, 0.429, BATH),
        (22.776, 9.914, 0.13, HONEY),
        (36.927, 9.561, 0.239, HONEY),
        (37.677, 9.934, 0.368, BATH),
        (38.012, 10.089, 0.147, DARK),
        (38.164, 10.116, 0.126, 182),
        (39.311, 10.134, 0.221, 182),
    ]:
        g.b(0, 0, z, w, w, h, m)
    for i in range(4):
        f = g.at(0, 0, i * pi / 2).at(0, -4.666)
        for side in (-1, 1):
            # Angular buttress paired with the corner turret.
            buttress(f.at(3.913 * side, 0), 0.123, 1.245, 1.112, 36.84)
            f.b(side * 3.694, -0.415, 22.879, 0.126, 0.181, 12.061, BATH)
            # Hooded string courses and two narrow rising shafts below
            # the louvres keep the side facets readable across the street.
            for j in range(2):
                x = side * (2.218 + 0.343 * j)
                shaft(*f.p(x, -0.141, 14.772), 7.623, 0.123, 182 if j else 114, f.k, 8)
                f.b(x, -0.147, 14.823, 0.312, 0.381, 0.318, HONEY)
                f.b(x, -0.147, 22.101, 0.329, 0.392, 0.236, 182)
            for z in (3.721, 11.163, 17.221, 20.674):
                f.b(side * 2.373, -0.044, z, 1.963, 0.219, 0.072, 114)
            r = f.at(side * 2.385, -0.109)
            r.wall(0, -0.024, 24.547, 1.417, 6.721, 114)
            head(r, -0.024, 31.267, 0.706, 1.63, 114)
            light(r.at(0, -0.058), 24.761, 30.804, 0.347, 1.237, 0, PITCH, True)
            band(r, -0.251, 31.267, 0.732, 1.664, 0.148, HONEY, 6, 0.094)
            r.b(0, -0.199, 24.202, 1.734, 0.316, 0.235, 182)
            for d in (-1, 1):
                r.b(0.796 * d, -0.156, 24.415, 0.168, 0.202, 6.854, BATH)
                r.b(0.796 * d, -0.158, 31.073, 0.264, 0.282, 0.199, HONEY)
            rose(f.at(side * 2.121, 0), -0.045, 35.361, 0.454, 4)
        if i == 1:
            # Narrow paired stair lights on the street side.
            for x, z in [(-1.633, 1.713), (-1.471, 5.156), (0.082, 16.76)]:
                for side in (-1, 1):
                    light(
                        f.at(x + 0.388 * side, 0), z, z + (3.782 if z > 10 else 1.991), 0.184, 0.467, i, PITCH
                    )
        elif i != 0:
            for x in (-1.142, 1.142):
                light(f.at(x, 0), 15.781, 19.711, 0.417, 1.193, i, PITCH)
        # Bell stage, paired louvred openings under a pierced crown.
        f.wall(0, -0.053, 23.177, 3.462, 8.128, JOINT)
        head(f, -0.051, 31.296, 1.736, 2.579, JOINT)
        band(f, -0.316, 31.306, 1.765, 2.578, 0.234, BATH, 10, 0.263)
        band(f, -0.37, 31.308, 2.036, 2.89, 0.103, HONEY, 10)
        for x in (-0.825, 0.825):
            bay = f.at(x, -0.095)
            light(bay, 23.281, 30.983, 0.668, 1.285, 0, PITCH, True)
            for j in range(20):
                z = 23.586 + 0.372 * j
                bay.plate(
                    (-0.634, -0.091, z),
                    (0.634, -0.091, z),
                    (0.634, -0.045, z + 0.189),
                    (-0.634, -0.045, z + 0.189),
                    173,
                )
        rose(f, -0.326, 32.683, 0.434, 4)
        for x in (-1.842, 0, 1.842):
            f.b(x, -0.229, 23.116, 0.218, 0.239, 7.988, BATH)
            f.b(x, -0.247, 30.874, 0.329, 0.328, 0.222, HONEY)
        for j in range(15):
            x = (j - 7) * 0.609
            head(f.at(x, 0), -0.156, 37.18, 0.226, 0.308, 173, 3)
            f.b(x, -0.241, 37.482, 0.219, 0.436, 0.331, 182)
        f.b(0, -0.242, 38.274, 9.788, 0.316, 1.055, 173)
        for j in range(17):
            x = (j - 8) * 0.535
            f.b(x, -0.416, 38.276, 0.123, 0.188, 1.075, 182)
            h = f.at(x + 0.266, -0.427)
            band(h, 0, 38.899, 0.204, 0.238, 0.064, BATH, 3)
            h.wall(0, -0.017, 38.417, 0.325, 0.324, 228)
    # The corner spirelets spring from open canopies lower than the set of
    # tall crocketed shafts above the four faces.
    for i in range(8):
        side = i % 2
        f = g.at(0, 0, (i // 2) * pi / 2).at(4.202 if side else 0, -4.208 if side else -4.349)
        w = 1.291 if side else 1.346
        z = 42.812 if side else 44.87
        for k in range(4):
            h = f.at(0, 0, k * pi / 2)
            h.b(0.483 * w, -0.489 * w, 38.313, 0.213, 0.211, z - 38.309, 182)
            band(h, -0.517 * w, z - 1.086, w * 0.406, 0.929, 0.161, HONEY, 4, 0.146)
            h.b(0, -0.536 * w, z - 0.135, w + 0.171, 0.297, 0.331, 182)
        f.b(0, 0, z - 0.104, w + 0.276, w + 0.273, 0.315, 114)
        point(f, z + 0.151, w + 0.263, 6.449 if side else 9.132, True)


def steeple():
    f = part(60662).at(*TOWER)
    # The parish drawing has two zones of diagonal ornament on a stone
    # needle. Each diaper is on the tapered plane of its own octagonal face.
    low, high = 38.25, 82.677

    def radius(z):
        return 4.562 * (high - z) / (high - low) + 0.159

    def line(z):
        return [
            f.p(radius(z) * cos((k + 0.5) * pi / 4), radius(z) * sin((k + 0.5) * pi / 4), z) for k in range(8)
        ]

    loft([line(low), line(high)], 182, f.k)
    for i in range(8):
        h = f.at(0, 0, i * pi / 4)

        def p(z, x, d=0, h=h):
            return radius(z) * x * sin(pi / 8), -radius(z) * cos(pi / 8) - d, z

        wire(h, p(low, 1, 0.021), p(high, 1, 0.021), 0.091, LIGHT)
        # Narrow coursing becomes fainter towards the peak.
        for j in range(65):
            z = 40.091 + j * 0.634
            h.plate(p(z, -1, 0.016), p(z, 1, 0.016), p(z + 0.032, 1, 0.016), p(z + 0.032, -1, 0.016), 114)
        for z0, rise, count in ((57.01, 2.567, 5), (74.581, 1.766, 3)):
            for j in range(4):
                z = z0 + rise * (j + 0.5) / 4
                for k in range(count):
                    t = (k + 0.5) * 2 / count - 1
                    h.plate(
                        p(z - rise * 0.109, t, 0.029),
                        p(z, t + 0.994 / count, 0.029),
                        p(z + rise * 0.109, t, 0.029),
                        p(z, t - 0.994 / count, 0.029),
                        114 if (j + k) % 2 else 229,
                    )
            for z in (z0, z0 + rise):
                wire(h, p(z, -1, 0.042), p(z, 1, 0.042), 0.098, HONEY)
        if not i % 2:
            # Small gabled lucarnes protrude from the sloping broaches.
            h.b(0, -3.966, 39.238, 1.998, 0.968, 3.92, 114)
            light(h.at(0, -4.463), 39.418, 41.686, 0.584, 1.129, 0, PITCH)
            for side in (-1, 1):
                fill(h, (0, -4.481, 44.749), (1.177 * side, -4.481, 43.104), (0, -4.481, 43.104), 182)
                h.bar((1.213 * side, -4.528, 42.98), (0, -4.528, 44.852), 0.147, BATH)
    casting(f).lathe(
        0, 0, [(82.644, 0.217), (82.848, 0.314), (83.019, 0.173), (83.276, 0.241), (83.551, 0.111)], 186, 12
    )
    f.b(0, 0, 83.512, 0.092, 0.103, TIP - 83.512, 186)
    f.b(0, 0, 84.181, 0.884, 0.118, 0.092, 186)
    f.b(0, 0, 84.183, 0.107, 0.882, 0.093, 186)


def ridge(f, length, w, bottom, top, m=SLATE):
    # Double pitch with separate slate courses, flashings and copper ridge.
    for side in (-1, 1):
        k = w * side
        f.plate((0, k, bottom), (length, k, bottom), (length, 0, top), (0, 0, top), m)
        f.b(length * 0.5, k, bottom - 0.207, length + 0.027, 0.176, 0.213, LEAD)
        n = round((top - bottom) * 2.98)
        for i in range(1, n):
            y = k * (1 - i / n)
            z = bottom + (top - bottom) * i / n
            f.plate(
                (0.126, y, z + 0.031),
                (length - 0.129, y, z + 0.031),
                (length - 0.129, y - 0.04 * side, z + 0.077),
                (0.126, y - 0.04 * side, z + 0.077),
                175,
            )
        for x in (0.04, length - 0.04):
            f.bar((x, k, bottom - 0.056), (x, 0, top + 0.008), 0.204, BATH)
    f.b(length * 0.5, 0, top - 0.082, length + 0.044, 0.215, 0.193, 190)


def peak(f, w, bottom, top, grain=False):
    fill(f, (-w, 0, bottom), (w, 0, bottom), (0, 0, top), RAG)
    for side in (-1, 1):
        f.bar((side * (w + 0.138), -0.068, bottom - 0.124), (0, -0.068, top + 0.156), 0.242, BATH)
    if grain:
        n = round((top - bottom) / 0.417)
        for i in range(n):
            z = bottom + (i + 0.311) * 0.417
            half = w * (1 - (z + 0.439 - bottom) / (top - bottom))
            for j in range(-9, 10):
                x = (j + 0.5 * (i % 2)) * 0.752
                if abs(x) + 0.35 > half:
                    continue
                f.plate(
                    (x, -0.024, z),
                    (x - 0.318, -0.024, z + 0.181),
                    (x, -0.024, z + 0.362),
                    (x + 0.318, -0.024, z + 0.181),
                    BATH if (j + i) % 5 == 0 else 114,
                )
    cross(f.at(0, -0.063), 0, top, 0.951)


def nave():
    g = part(60660)
    for i, (x, end, w, eave, top) in enumerate(
        ((0.081, 31.714, 5.284, 15.698, 22.084), (31.687, 49.003, 5.207, 14.173, 19.874))
    ):
        length = end - x
        f = g.at(x, 0)
        f.b(length * 0.5, 0, 0.107, length, w * 2, eave - 0.091, RAG)
        ridge(f, length, w + 0.083, eave, top)
        for y in (-1, 1):
            h = f.at(length * 0.5, y * w, 0 if y < 0 else pi)
            # Running cornice with individual projecting corbels.
            h.b(0, -0.119, eave - 0.912, length, 0.293, 0.132, 182)
            h.b(0, -0.167, eave - 0.308, length, 0.413, 0.278, BATH)
            n = round(length / 0.467)
            for j in range(n):
                u = length * ((j + 0.5) / n - 0.5)
                h.b(u, -0.183, eave - 0.778, 0.154, 0.324, 0.494, 114)
                h.wall(u, -0.36, eave - 0.568, 0.234, 0.164, BATH)
            if i == 0:
                for j in range(7):
                    u = (j - 3) * 4.421
                    bay = h.at(u, 0)
                    paired(bay, 10.389, 12.271, 1.217, False, 2 * j + y)
                    for side in (-1, 1):
                        h.wall(u + 1.552 * side, -0.051, 10.052, 0.114, 4.486, 114)
                for j in range(8):
                    h.b((j - 3.5) * 4.419, -0.097, 9.627, 0.469, 0.257, 5.198, RAG)
            else:
                for j in range(3):
                    rose(h.at((j - 1) * 4.827, -0.018), -0.195, 11.611, 1.291, 6)
        if i == 0:
            peak(f.at(length + 0.002, 0, pi / 2), w, 15.67, top)
    for side in (-1, 1):
        n = 43.16 if side < 0 else 43.39
        y = 10.956 if side < 0 else 10.872
        g.b(n * 0.5 + 0.117, (5.076 + y) * 0.5 * side, 0.111, n, y - 5.076, 7.224, RAG)
        for x in (0.103, n + 0.073):
            fill(g, (x, 5.143 * side, 7.313), (x, y * side, 7.311), (x, 5.143 * side, 10.095), RAG)
        g.plate(
            (0.024, 5.149 * side, 10.11),
            (n + 0.127, 5.149 * side, 10.11),
            (n + 0.127, side * (y + 0.084), 7.294),
            (0.024, side * (y + 0.084), 7.294),
            229,
        )
        for i in range(9):
            x = i * n / 8 + 0.064
            wire(g, (x, 5.219 * side, 10.117), (x, (y + 0.051) * side, 7.318), 0.071, 190)
        f = g.at(n * 0.5 + 0.107, y * side, 0 if side < 0 else pi)
        for z, w, d, m in (
            (0.126, 0.498, 0.227, 114),
            (0.622, 0.196, 0.312, 173),
            (1.973, 0.205, 0.221, 182),
            (6.814, 0.258, 0.319, BATH),
            (7.173, 0.195, 0.39, LEAD),
        ):
            f.b(0, -0.043, z, n + 0.027, d, w, m)
        # Six articulated low bays on the approach. The later north rooms
        # and the cloister interrupt the cadence where they meet the aisle.
        for j in range(10):
            x = 2.249 + 4.282 * j
            if side > 0 and x > 17.361 or side < 0 and 16.286 < x < 28.441:
                continue
            p = g.at(x, y * side, 0 if side < 0 else pi)
            paired(p, 2.323, 4.387, 1.238, False, j)
            buttress(p.at(-2.029, 0), 0.164, 0.623, 0.659, 6.793)
        h = g.at(43.315, side * 8.136, pi / 2)
        paired(h, 2.028, 5.162, 1.333, True, 1)
        h.b(0, -0.102, 1.646, 5.369, 0.348, 0.309, 182)
    # The northern extension and its subordinate ridges sit below
    # the nave cornice and end tight to the tower.
    g.b(30.623, 11.446, 0.127, 25.861, 3.412, 6.897, RAG)
    g.b(32.168, 12.514, 0.128, 21.37, 7.526, 6.424, RAG)
    # The two returns facing down the north walk.
    g.b(19.563, 12.126, 7.003, 3.813, 2.327, 0.187, SLATE)
    for x, y, d, h in [(17.682, 12.041, 2.273, 7.011), (21.472, 14.823, 2.887, 6.565)]:
        bay = g.at(x, y, -pi / 2)
        bay.b(0, -0.136, h - 0.284, d, 0.422, 0.247, 182)
        bay.b(0, -0.078, 1.381, d, 0.253, 0.156, 114)
        for s in (-1, 1):
            light(bay.at(s * d * 0.201, -0.01), 1.722, 4.347, 0.297, 1.091, s, GLASS, True)
        for s in (-1, 1):
            bay.b(s * (d * 0.5 - 0.096), -0.081, 0.193, 0.229, 0.294, 5.827, RAG)
    bay = g.at(19.609, 13.166, pi)
    paired(bay, 1.974, 4.261, 1.267, True)
    bay.b(0, -0.117, 1.544, 3.935, 0.328, 0.244, BATH)
    for i in range(3):
        x = 25.041 + i * 7.026
        f = g.at(x, 9.454, pi / 2)
        ridge(f, 6.891, 3.492, 6.557, 9.294 if i != 1 else 10.193)
        h = g.at(x, 16.355, pi)
        peak(h, 3.512, 6.524, 9.289 if i != 1 else 10.192)
        for j in (-1, 0, 1):
            light(h.at(j * 1.739, 0), 1.835, 4.838, 0.589, 1.204, j)
        h.b(0, -0.046, 1.436, 6.967, 0.291, 0.189, BATH)
        buttress(h.at(-3.271, 0), 0.144, 0.517, 0.611, 6.732)
    for i in range(7):
        f = g.at(2.48 + 4.491 * i, 0)
        f.b(0, 0, 21.981, 0.175, 0.336, 0.241, BATH)
        if i % 2 == 0:
            point(f, 22.147, 0.258, 0.628)
    for side in (-1, 1):
        f = g.at(31.592, side * 5.127)
        f.b(0, 0, 9.951, 1.121, 1.081, 6.517, 114)
        point(f, 16.382, 1.197, 3.294, True)


def surround(f, z, s, a, rise):
    # Recessed arch with independent voussoirs and multiple mouldings.
    for j, (delta, w, t, m) in enumerate(
        [
            (0, 0.104, -0.147, 173),
            (0.112, 0.103, -0.215, 212),
            (0.227, 0.096, -0.289, 182),
            (0.335, 0.073, -0.358, 173),
            (0.417, 0.177, -0.446, BATH),
            (0.609, 0.083, -0.523, 114),
        ]
    ):
        band(f, t, s, a + delta, rise + delta * 1.09, w, m, 10, 0.127)
        for side in (-1, 1):
            bay = f.at(side * (a + delta + w * 0.5), t + 0.018)
            if j % 2:
                shaft(*bay.p(0, 0, z), s - z, w * 0.673, m, f.k, 8)
            else:
                bay.b(0, 0, z, w, 0.186, s - z, m)
    for side in (-1, 1):
        f.b(side * (a + 0.361), -0.245, s - 0.173, 0.838, 0.655, 0.187, 114)
        f.b(side * (a + 0.357), -0.262, z, 0.861, 0.684, 0.253, 182)
    for side in (-1, 1):
        a1 = curve(a + 0.288, rise + 0.327, 17)
        for j in range(17):
            x, u = a1[j]
            f.b(side * x, -0.351, s + u, 0.085, 0.098, 0.099, 114 if j % 2 else 182)


def west_doors(f):
    """The paired carved timber doors, under the recessed west tympanum."""
    f.b(0, -0.057, 0.101, 5.41, 1.169, 3.61, RAG)
    h = f.at(0, -0.648)
    peak(h, 2.736, 3.65, 7.166)
    h.wall(0, -0.041, 0.301, 3.518, 2.271, PITCH)
    head(h, -0.044, 2.57, 1.775, 2.716, 211)
    band(h, -0.138, 2.574, 1.629, 2.527, 0.105, 182, 10, 0.078)
    # Repeated tooth and rosette carvings set individually around the hood.
    for j, (point0, point1) in enumerate(pairwise(curve(1.948, 2.914, 28))):
        x, z = point0
        u, v = point1
        fill(
            h,
            (x, -0.234, 2.57 + z),
            (u, -0.234, 2.57 + v),
            ((x + u) * 0.466, -0.268, 2.57 + (z + v) * 0.478),
            211 if j % 2 else BATH,
        )
        disc(h, (x + u) * 0.601, -0.507, 2.57 + (z + v) * 0.572, 0.041, 173, 6)
    for j in range(5):
        for x in range(j - 4, 5 - j):
            if abs(x) - 0.4 < (3 - j) * 0.93:
                continue
            h.wall(x * 0.281, -0.045, 5.392 + j * 0.244, 0.263, 0.229, 114 if (j + x) % 3 else 182)
    surround(h, 0.318, 2.571, 1.748, 2.692)
    for side in (-1, 1):
        bay = h.at(0.861 * side, -0.083)
        bay.wall(0, -0.045, 0.364, 1.527, 2.052, 180)
        head(bay, -0.045, 2.415, 0.771, 1.134, 180)
        band(bay, -0.129, 2.405, 0.767, 1.138, 0.112, HONEY, 9, 0.093)
        for j in range(8):
            bay.wall((j - 3.5) * 0.178, -0.059, 0.37, 0.012, 2.018, 204)
        for x, z in ((-0.287, 2.691), (0.287, 2.691), (0, 3.063)):
            circle(bay, x, -0.073, z, 0.194, 0.026, 204, 15)
            disc(bay, x, -0.085, z, 0.046, 186, 7)
        for x, z in curve(0.821, 1.217, 15):
            disc(bay, x, -0.14, 2.409 + z, 0.029, 173, 6)
        for k in range(13):
            disc(bay, 0.828 * side, -0.231, 0.527 + 0.138 * k, 0.032, 114, 6)
        for k in range(4):
            u = side * (1.028 + k * 0.164)
            disc(bay, u, -0.592, 2.472, 0.092, 114, 9)
            for d in range(4):
                ang = d * pi / 2
                disc(bay, u + 0.043 * cos(ang), -0.609, 2.472 + 0.047 * sin(ang), 0.039, 182, 6)
        for j in range(3):
            z = 0.733 + 0.702 * j
            bay.wall(0, -0.081, z, 1.467, 0.041, JOINT)
            for k in (-1, 1):
                x = 0.327 * k
                circle(bay, x, -0.086, z + 0.157, 0.154, 0.025, JOINT, 12)
                # Paired scrolls at the end of the iron hinge straps.
                for turn in (-1, 1):
                    last = (k * 0.132, -0.088, z)
                    for node in range(10):
                        t = node * 0.529
                        r = 0.142 - node * 0.0093
                        end = (x + k * (0.226 + r * sin(t)), -0.089, z + turn * (0.147 - r * cos(t)))
                        wire(bay, last, end, 0.026, JOINT)
                        last = end
                    disc(bay, x + k * 0.337, -0.095, z + 0.04 * turn, 0.03, 186, 7)
                bay.plate(
                    (x, -0.097, z - 0.126),
                    (x + 0.091, -0.097, z),
                    (x, -0.097, z + 0.14),
                    (x - 0.091, -0.097, z),
                    204,
                )
        circle(bay, -0.605 * side, -0.097, 1.526, 0.102, 0.026, 186, 12)
        for k in (-1, 1):
            bay.b(0.811 * k, -0.099, 0.311, 0.103, 0.229, 2.12, 182)
    shaft(*h.p(0, -0.225, 0.33), 2.152, 0.138, HONEY, h.k, 12)
    h.b(0, -0.225, 2.443, 0.451, 0.533, 0.174, BATH)
    for side in (-1, 1):
        h.b(side * 2.142, -0.563, 0.476, 0.094, 0.131, 1.893, 211)
        h.b(side * 2.138, -0.531, 2.331, 0.842, 0.349, 0.231, HONEY)
    # Trefoil relief above the two leaves.
    for x, z in ((-0.244, 3.883), (0.244, 3.883), (0, 4.232)):
        disc(h, x, -0.149, z, 0.321, 114, 16)
        circle(h, x, -0.197, z, 0.342, 0.061, 182, 16)
    casting(h).lathe(
        0, -0.266, [(3.527, 0.145), (3.577, 0.183), (3.794, 0.109), (3.979, 0.131), (4.079, 0.062)], HONEY, 9
    )
    disc(h, 0, -0.354, 4.224, 0.162, 173, 17)
    disc(h, 0, -0.364, 4.224, 0.13, BATH, 15)
    circle(h, 0, -0.347, 4.297, 0.186, 0.034, HONEY, 15)
    for side in (-1, 1):
        h.bar((0, -0.292, 4.027), (side * 0.226, -0.292, 4.192), 0.085, 182)
        for j in range(9):
            h.b(side * (2.746 - 0.29 * j), -0.103, 3.792 + 0.372 * j, 0.187, 0.198, 0.186, 114)
    f.b(0, -1.066, 0.119, 4.997, 1.331, 0.146, 114)
    f.b(0, -0.86, 0.239, 4.783, 1.229, 0.114, BATH)
    for x in (-2.084, 2.084):
        f.flat(x, -1.377, 0.276, 0.397, 0.281, 214)


def ends():
    for east in (False, True):
        g = part(60663 if not east else 60664)
        f = g.at(49.029 if east else 0.063, 0, pi / 2 if east else -pi / 2)
        top = 19.878 if east else 22.071
        bottom = 14.142 if east else 15.661
        peak(f, 5.228, bottom, top, not east)
        f.b(0, -0.077, 0.149, 10.497, 0.218, 0.588, 114)
        f.b(0, -0.136, 0.694, 10.554, 0.257, 0.196, BATH)
        for side in (-1, 1):
            h = f.at(side * 4.982, 0)
            buttress(h, 0.123, 1.395, 1.495, bottom - 0.102)
            casting(h).lathe(
                0,
                -0.255,
                [
                    (bottom - 0.025, 0.659),
                    (bottom + 0.311, 0.734),
                    (bottom + 0.446, 0.651),
                    (bottom + 1.452, 0.57),
                    (bottom + 1.642, 0.659),
                ],
                182,
                8,
            )
            point(h.at(0, -0.257), bottom + 1.612, 1.272, 3.731, True)
        if not east:
            f.b(0, -0.124, 5.624, 9.953, 0.391, 0.237, 114)
            for j in (-1, 0, 1):
                paired(f.at(2.854 * j, -0.109), 5.971, 14.183, 1.125, True, j)
            rose(f, -0.113, 18.448, 1.243, 4)
            west_doors(f)
            for side in (-1, 1):
                h = f.at(side * 8.164, 0.049)
                paired(h, 2.262, 5.394, 1.434, True, 3)
                h.b(0, -0.071, 1.974, 5.478, 0.281, 0.251, BATH)
                h.bar((-2.822 * side, -0.139, 10.217), (2.803 * side, -0.139, 7.281), 0.239, BATH)
                buttress(h.at(2.424 * side, 0), 0.133, 0.927, 1.147, 7.529)
        else:
            # The east elevation has a blind arcade at its base. The doors
            # on the other end of the building face onto the churchyard.
            for j in range(7):
                h = f.at((j - 3) * 1.191, -0.103)
                light(h, 1.29, 2.981, 0.443, 0.707, 0, PITCH)
                h.wall(0, -0.103, 1.331, 0.791, 1.603, 173)
            f.b(0, -0.127, 4.197, 9.539, 0.332, 0.206, HONEY)
            for j in (-1, 0, 1):
                paired(f.at(2.794 * j, -0.124), 4.797, 11.242 if j else 12.762, 1.081, True, 2 + j)
            rose(f, -0.081, 16.339, 0.968)


def vaulted(f, w, height, a, s, rise, depth):
    """A real opening. The spandrels close over the voussoirs to the soffit."""
    for side in (-1, 1):
        width = w * 0.5 - a
        f.b(side * (a + width * 0.5), depth * 0.5, 0.141, width, depth, height - 0.142, RAG)
        f.b(side * (a + width * 0.5), depth * 0.5, 0.166, width + 0.012, depth + 0.084, 0.354, DARK)
        f.b(side * (a + width * 0.5), depth * 0.48, s - 0.218, width + 0.024, depth + 0.131, 0.181, BATH)
    for (x, b), (u, c) in pairwise(curve(a, rise, 11)):
        for d in (0, depth):
            f.plate((x, d, s + b), (u, d, s + c), (u, d, height), (x, d, height), RAG)
        f.plate((x, 0, s + b), (u, 0, s + c), (u, depth, s + c), (x, depth, s + b), BATH)
    for side in (-1, 1):
        j = f.at(0, 0 if side < 0 else depth, 0 if side < 0 else pi)
        band(j, -0.111, s, a, rise, 0.161, BATH, 11, 0.093)
        band(j, -0.163, s, a + 0.174, rise + 0.181, 0.081, 173, 11, 0.056)
        for k in (-1, 1):
            j.b(k * (a + 0.113), -0.044, 0.224, 0.171, 0.166, s - 0.226, HONEY)
            j.b(k * (a + 0.121), -0.098, s - 0.22, 0.332, 0.304, 0.189, 182)


def lantern(f, x, y, z):
    f.b(x, y, z + 0.744, 0.041, 0.039, 1.311, 173)
    casting(f).lathe(x, y, [(z, 0.139), (z + 0.051, 0.158), (z + 0.629, 0.216), (z + 0.707, 0.217)], 214, 8)
    casting(f).lathe(x, y, [(z + 0.689, 0.273), (z + 0.782, 0.173), (z + 0.875, 0.081)], 204, 8)
    for i in range(6):
        a = i * pi / 3
        wire(
            f,
            (x + 0.162 * cos(a), y + 0.162 * sin(a), z),
            (x + 0.235 * cos(a), y + 0.235 * sin(a), z + 0.71),
            0.025,
            204,
        )
    casting(f).lathe(x, y, [(z - 0.024, 0.168), (z + 0.034, 0.187)], 204, 8)


def gate(f, w, front=True):
    top = 6.124 if front else 6.051
    vaulted(f, w, top, 1.513, 3.272, 2.272, 1.137)
    surround(f, 0.311, 3.277, 1.537, 2.267)
    f.b(0, 0.084, top - 0.092, w + 0.21, 0.299, 0.296, 114)
    peak(f.at(0, -0.146), w * 0.431, top + 0.074, top + 2.729)
    h = f.at(0, -0.171)
    h.wall(0, -0.087, top + 0.499, 0.753, 0.569, 173)
    head(h, -0.086, top + 1.066, 0.375, 0.711, 173)
    band(h, -0.244, top + 1.064, 0.377, 0.724, 0.087, BATH, 6, 0.159)
    for s in (-1, 1):
        h.b(0.41 * s, -0.149, top + 0.532, 0.129, 0.222, 0.549, BATH)
    casting(h).lathe(
        0,
        -0.143,
        [(top + 0.538, 0.213), (top + 1.102, 0.127), (top + 1.181, 0.178), (top + 1.209, 0.082)],
        182,
        8,
    )
    disc(h, 0, -0.238, top + 1.296, 0.115, HONEY, 10)
    f.b(0, -0.252, top + 0.434, 1.771, 0.215, 0.121, BATH)
    for side in (-1, 1):
        x = side * (w * 0.5 - 0.228)
        casting(f).lathe(
            x,
            -0.223,
            [
                (0.182, 0.463),
                (0.677, 0.463),
                (0.813, 0.354),
                (4.828, 0.304),
                (5.014, 0.411),
                (5.346, 0.527),
                (5.659, 0.532),
            ],
            RAG,
            8,
        )
        casting(f).lathe(
            x,
            -0.223,
            [(5.612, 0.537), (5.878, 0.631), (6.022, 0.576), (7.319, 0.492), (7.473, 0.573)],
            BATH,
            8,
        )
        point(f.at(x, -0.223), 7.361, 1.093, 2.388, True)
        for i in (-1, 0, 1):
            f.wall(x + i * 0.24, -0.716, 6.148, 0.088, 1.076, 173)
        leaf = f.at(1.479 * side, 1.047, side * pi / 2)
        leaf.b(0, 0, 0.337, 1.39, 0.094, 2.968, 200)
        for z, h in ((0.511, 0.661), (1.326, 1.691)):
            leaf.wall(0, -0.062, z, 1.177, h, 205)
            leaf.wall(0, -0.081, z + 0.073, 1.024, h - 0.151, 208)
        leaf.b(-0.417, -0.096, 1.227, 0.054, 0.061, 0.412, 186)
    # The fanlight is set back from the street, above the open door leaves.
    h = f.at(0, 1.077)
    head(h, -0.032, 3.262, 1.456, 2.209, 191, 10)
    band(h, -0.117, 3.274, 1.428, 2.184, 0.106, 200, 10, 0.145)
    for j in range(-3, 4):
        h.b(0.341 * j, -0.064, 3.278, 0.053, 0.073, 2.169 - 0.433 * abs(j), 180)
    h.b(0, -0.082, 4.153, 2.597, 0.081, 0.084, 180)
    for side in (-1, 1):
        for i in range(3):
            circle(h, side * (1.172 - i * 0.337), -0.103, 3.838 + i * 0.43, 0.136, 0.026, BATH, 8)
        q = f.at(side * 1.805, -0.364)
        for j in range(3):
            shaft(*q.p(side * j * 0.152, 0, 0.393), 2.644, 0.071, 114 if j == 1 else BATH, f.k, 7)
        q.b(0.176 * side, 0, 3.071, 0.711, 0.399, 0.141, 182)
    h.b(0, -0.059, 3.244, 3.031, 0.157, 0.128, 180)


def cloister():
    g = part(60665)
    # Respect the existing school wall to the south. The old bent passage
    # shares a boundary with the school, with a slight reveal at the join.
    ring = [
        (16.782, -16.962),
        (21.789, -18.989),
        (36.854, -32.594),
        (46.911, -32.848),
        (51.771, -32.947),
        (51.894, -26.426),
        (38.69, -26.316),
        (27.786, -15.648),
        (27.759, -10.988),
        (16.798, -10.981),
        (16.782, -16.962),
    ]
    prism(g.outline(ring), 0.107, 0.318, 114, g.k, 105)
    prism(g.outline(ring), 5.786, 6.052, RAG, g.k, 175)
    for i, (a, b) in enumerate(pairwise(ring)):
        f, w = segment(g, a, b)
        if i in (3, 9):
            gate(f, w, i == 3)
            continue
        if i == 8:
            # The inner porch looks into the cloister from the south aisle.
            h = f.at(0, 0.257, pi)
            h.wall(0, 0, 0.581, 3.246, 3.029, OAK)
            head(h, 0, 3.598, 1.621, 1.748, 191)
            surround(h, 0.773, 3.594, 1.617, 1.701)
            for side in (-1, 1):
                h.wall(side * 0.795, -0.036, 0.85, 1.477, 2.691, 200)
                for j in range(5):
                    h.wall(side * (0.218 + 0.283 * j), -0.052, 0.937, 0.021, 2.456, 173)
                h.b(side * 0.173, -0.096, 1.699, 0.089, 0.157, 0.148, 186)
            for j in range(3):
                h.b(-1.316, -1.786 + 0.363 * j, 0.326, 2.081, 0.377, 0.163 * (j + 1), 114)
            continue
        n = {0: 1, 1: 5, 2: 3, 4: 2, 5: 4, 6: 4, 7: 1}[i]
        d = w / n
        f.b(0, 0.017, 5.327, w, 0.169, 0.218, 114)
        f.b(0, 0.056, 5.663, w, 0.277, 0.24, 182)
        for k in range(n):
            bay = f.at(d * ((k + 0.5) - n * 0.5), 0)
            if i in (0, 1):
                bay.b(0, 0.192, 0.199, d - 0.009, 0.379, 5.485, 114)
                h = bay.at(0, 0.401, pi)
                h.wall(0, -0.013, 1.204, 1.357, 1.136, 173)
                h.wall(0, -0.036, 1.303, 1.198, 0.923, 182)
                for j in range(5):
                    h.wall(0, -0.055, 1.483 + 0.136 * j, 0.996 - 0.045 * (j % 2), 0.026, 114)
                band(h, -0.144, 3.188, 1.294, 1.786, 0.133, BATH, 8, 0.108)
            else:
                r = d * 0.355
                vaulted(bay, d - 0.01, 5.771, r, 3.343, 1.638, 0.561)
                bay.b(0, 0.262, 0.16, d - 0.043, 0.593, 0.951, RAG)
                bay.b(0, 0.241, 1.081, d - 0.041, 0.641, 0.136, BATH)
                bay.wall(0, 0.305, 1.192, 2 * r, 0.746, 191)
                head(bay, 0.314, 3.298, r, 1.611, 191)
                # Pair of framed arch lights with an open middle register.
                for t in (-1, 1):
                    o = bay.at(0.437 * r * t, 0.332)
                    band(o, -0.072, 3.331, r * 0.421, 0.572, 0.076, 182, 6, 0.111)
                    bay.b(0.445 * r * t, 0.298, 1.262, 0.048, 0.143, 0.581, 204)
                bay.b(0, 0.264, 1.252, 0.073, 0.147, 2.884, 114)
                rose(bay, 0.289, 4.388, 0.221, 4)
                for t in (-1, 1):
                    h = bay.at(t * r * 0.923, 0.121)
                    h.b(0, -0.189, 0.309, 0.144, 0.183, 2.918, HONEY)
                    h.b(0, -0.174, 2.979, 0.232, 0.244, 0.199, 182)
                for side in (-1, 1):
                    bay.b(r * 0.997 * side, 0.279, 1.241, 0.092, 0.696, 2.077, BATH)
                bay.b(0, 0.255, 1.896, r * 2 + 0.128, 0.211, 0.096, 190)
                bay.b(0, 0.203, 3.267, r * 2 + 0.116, 0.197, 0.101, 190)
            bay.b(-d * 0.423, 0.057, 0.259, 0.216, 0.159, 5.151, RAG)
            for j in range(7):
                bay.b(d * (j / 7 - 0.434), -0.013, 5.421, 0.173, 0.281, 0.194, BATH)
    # One vault per bay. Project the transverse arch above each pair of
    # piers, with diagonal ribs returning to the next boss.
    for a, b, n in [((20.582, -14.004), (37.732, -29.264), 6), ((37.732, -29.264), (49.029, -29.456), 4)]:
        f, w = segment(g, a, b)
        ridge(f.at(-w * 0.5, 0), w, 2.905, 6.046, 7.615)
        # Broken-joint paving stays inside the passage. Each rib ends
        # on a stool over the skirting and a small darker shaft.
        for k in range(6):
            y = 0.723 * (k - 2.5)
            f.flat(0, y, 0.3224, w - 0.837, 0.021, 173)
            for j in range(round(w / 1.394) - 1):
                x = -w * 0.5 + 1.093 + 1.356 * j + 0.56 * (k % 2)
                f.flat(x, y, 0.323, 0.021, 0.709, 173)
        for j in range(n):
            x = w * ((j + 0.5) / n - 0.5)
            h = f.at(x, 0, pi / 2)
            band(h, 0, 3.177, 2.341, 2.378, 0.139, BATH, 9, 0.143)
            for side in (-1, 1):
                h.b(side * 2.369, 0.063, 0.293, 0.269, 0.31, 2.906, 114)
                h.b(side * 2.341, 0.068, 0.294, 0.341, 0.352, 0.261, 182)
                h.b(side * 2.312, 0.047, 2.988, 0.376, 0.419, 0.229, HONEY)
                h.b(side * 2.209, 0.054, 0.563, 0.094, 0.127, 2.406, 182)
            for side in (-1, 1):
                for sign in (-1, 1):
                    for k in range(5):

                        def p(t, side=side, sign=sign, width=w / n):
                            return (
                                side * 2.29 * (1 - t),
                                sign * width * t * 0.5,
                                3.282 + 2.427 * (1 - (1 - t) ** 2),
                            )

                        wire(h, p(k * 0.2), p((k + 1) * 0.2), 0.126, 114)
            if j % 2 == 1:
                lantern(f, x, 0, 3.913)
            for side in (-1, 1):
                t = h.at(2.376 * side, 0.237)
                t.b(0, 0, 0.397, 0.081, 0.143, 2.659, 173)
                t.b(0, 0, 2.817, 0.137, 0.22, 0.162, BATH)
                t.b(-0.058 * side, 0, 2.949, 0.317, 0.217, 0.108, HONEY)
    g.b(22.255, -14.088, 6.019, 10.586, 5.76, 0.501, 175)
    # A dark cornice and rows of carved stops turn the cloister return.
    for a, b in [(ring[2], ring[3]), (ring[4], ring[5]), (ring[5], ring[6]), (ring[6], ring[7])]:
        f, w = segment(g, a, b)
        f.b(0, -0.035, 5.886, w, 0.325, 0.141, 173)
        f.b(0, -0.146, 5.973, w, 0.31, 0.094, 182)
        for j in range(round(w / 0.432)):
            u = w * ((j + 0.5) / round(w / 0.432) - 0.5)
            f.b(u, -0.146, 5.571, 0.146, 0.18, 0.269, 114)
    # The restored stone approach takes the final rise in a gentle curve.
    left = [
        (21.854, -11.862, 0.823),
        (21.219, -12.755, 0.795),
        (20.998, -13.882, 0.741),
        (21.732, -14.761, 0.622),
        (23.489, -15.959, 0.513),
        (25.985, -18.005, 0.336),
    ]
    right = [
        (23.527, -11.932, 0.824),
        (23.071, -12.841, 0.795),
        (22.909, -13.731, 0.741),
        (23.447, -14.272, 0.622),
        (24.764, -15.234, 0.513),
        (26.757, -17.062, 0.336),
    ]
    for (a, b), (p, q) in zip(pairwise(left), pairwise(right), strict=True):
        g.plate(a, b, q, p, 115)
        for c, d in ((a, b), (p, q)):
            g.plate(c, d, (d[0], d[1], 0.322), (c[0], c[1], 0.322), 114)
            wire(g, (c[0], c[1], c[2] + 0.901), (d[0], d[1], d[2] + 0.901), 0.047, 204)
            g.b(c[0], c[1], c[2], 0.047, 0.047, 0.936, 204)
    lantern(g, 22.421, -14.916, 4.116)
    lantern(g, 49.201, -30.108, 3.81)
    # Fitted noticeboard and small warm wash strips face into the passage.
    f = g.at(51.271, -29.432, -pi / 2)
    f.b(0, 0, 1.48, 3.162, 0.178, 1.421, 185)
    for j in range(6):
        f.wall((j - 2.5) * 0.471, -0.106, 1.65, 0.367, 1.04, 171 if j % 2 else 182)
    f.flat(0, -0.117, 2.919, 2.998, 0.116, 214)


def fence(g, links, low=False):
    # Raked coping and wrought-iron flowers between heavier fluted posts.
    for a, b in pairwise(links):
        f, w = segment(g, a, b)
        z = 0.469 if low else 0.811
        h = 1.126 if low else 1.756
        f.b(0, 0, 0.124, w, 0.399, z - 0.121, 114)
        f.b(0, 0, z, w - 0.009, 0.459, 0.123, BATH)
        f.b(0, 0, z + 0.121, w - 0.036, 0.361, 0.059, 114)
        for v in (0.312, h - 0.218, h - 0.104):
            f.b(0, 0, z + v, w, 0.061, 0.049, JOINT)
        n = max(1, round(w / 0.192))
        for j in range(n):
            x = w * ((j + 0.5) / n - 0.5)
            y = z + h
            wire(f, (x, 0, z + 0.149), (x, 0, y), 0.037, 204)
            if j % 2 == 0:
                fill(
                    f,
                    (x - 0.061, -0.008, y - 0.03),
                    (x + 0.061, -0.008, y - 0.03),
                    (x, -0.008, y + 0.139),
                    204,
                )
                if not low:
                    circle(f, x, -0.029, y - 0.342, 0.107, 0.024, 204, 8)
                    f.wall(x, -0.044, y - 0.393, 0.051, 0.093, 186)
        n = max(1, round(w / 2.097))
        for j in range(n):
            x = w * (j / n - 0.5)
            f.b(x, 0, z + 0.063, 0.097, 0.114, h + 0.103, 204)
            f.b(x, 0, z + h + 0.093, 0.132, 0.131, 0.117, 173)
            f.b(x, 0, z + 0.141, 0.134, 0.138, 0.186, 204)


def notice(f, z, w, word):
    for side in (-1, 1):
        f.b(side * w * 0.469, 0, 0.196, 0.067, 0.071, z + 0.16, 204)
    f.b(0, 0, z, w, 0.137, 0.472, 185)
    f.sign(word, 0, -0.084, z + 0.134, w - 0.274, 0.205, 222, 0.129)


def yard():
    g = part(60666)
    # The east boundary jogs back from Kensington Church Street near the
    # memorial. Keep the coping behind the built pavement at the south end.
    east = [
        (57.489, 18.431),
        (59.842, -3.152),
        (60.372, -12.406),
        (60.362, -26.658),
        (59.522, -28.811),
        (57.893, -29.938),
        (56.684, -32.906),
        (51.935, -32.999),
    ]
    fence(g, east)
    fence(g, [(-27.483, -4.98), (-27.926, -0.112)], True)
    fence(g, [(-27.783, 2.716), (-27.33, 13.542), (-7.368, 14.794)], True)
    fence(g, [(-26.636, -5.073), (-7.062, -5.244)], True)
    fence(g, [(-6.768, -5.071), (-6.898, -0.159)], True)
    fence(g, [(-6.916, 2.993), (-7.274, 14.514)], True)
    # Grass, chest tombs and flat grave slabs. Preserve the approach
    # between the two rows of planes and the side walk along the school.
    for ring, z in [
        ([(-27.343, 2.543), (-27.006, 13.307), (-7.588, 14.527), (-7.373, 2.801)], 0.229),
        ([(-27.366, -4.851), (-27.501, -0.107), (-7.057, 0.128), (-7.212, -4.989)], 0.227),
        ([(-1.917, 11.242), (-1.987, 15.023), (17.141, 16.113), (17.118, 11.25)], 0.216),
        (
            [
                (44.327, -6.08),
                (49.906, -6.016),
                (50.081, 4.767),
                (54.315, 4.763),
                (54.473, 16.715),
                (44.032, 16.816),
                (43.915, 17.689),
                (57.035, 18.407),
                *east[1:-1],
                (52.213, -32.598),
                (52.304, -25.924),
                (38.944, -25.824),
                (28.441, -15.483),
                (28.493, -11.538),
                (44.392, -11.527),
            ],
            0.238,
        ),
    ]:
        area = g.outline(ring)
        prism(area, 0.098, z, 47, g.k, 2)
    for j in range(4):
        for n in range(6):
            if (n + j * 3) % 7 in (0, 2):
                continue
            f = g.at(-24.699 + n * 2.811, 4.126 + j * 2.178, 0.03 * ((n + j) % 4))
            f.b(0, 0, 0.235, 1.974, 0.934, 0.068, 173 if n % 3 else 114)
            f.flat(0, 0, 0.312, 1.867, 0.819, 114 if n % 3 else 171)
            for k in range(3):
                f.flat(0.031, (k - 1) * 0.104, 0.322, 0.601 - 0.063 * k, 0.019, 173)
    for x, y in [(-10.811, 9.691), (-23.774, -3.808), (-16.964, 12.321)]:
        f = g.at(x, y, 0.019)
        f.b(0, 0, 0.244, 2.637, 1.339, 0.222, 114)
        f.b(0, 0, 0.446, 2.413, 1.192, 0.716, 171)
        f.b(0, 0, 1.138, 2.641, 1.351, 0.141, 114)
        f.b(0, 0, 1.271, 2.391, 1.236, 0.077, 182)
        for i in (-1, 1):
            for j in (-1, 1):
                f.b(i * 1.083, j * 0.557, 0.494, 0.192, 0.133, 0.606, 182)
    notice(g.at(-6.987, -0.913, -pi / 2), 1.696, 2.093, "ST MARY ABBOTS")
    notice(g.at(54.594, -33.053), 1.563, 2.193, "ST MARY ABBOTS")
    # Existing street, paving and gate positions determine the paths. The
    # grass stops before the steps. Slab joints follow each change in angle.
    runs = [
        ([(-28.919, 1.132), (-4.147, 1.645), (-1.097, -0.037)], 2.31),
        ([(-4.309, -12.071), (-4.121, 1.656), (-4.529, 16.069), (57.663, 19.712), (58.714, 19.837)], 1.797),
        ([(-3.993, -12.173), (16.561, -13.149)], 1.963),
        ([(49.764, -35.061), (50.727, -39.781), (51.634, -46.291)], 2.398),
    ]
    for j, (points, w) in enumerate(runs):
        for a, b in pairwise(points):
            h, length = segment(g, a, b)
            z = 0.302 + j * 0.0061
            h.flat(0, 0, z, length + 0.143, w, 105)
            for s in (-1, 1):
                h.flat(0, s * w * 0.481, z + 0.003, length, 0.089, 114)
            n = max(1, round(length / 1.073))
            for k in range(n):
                h.flat(length * ((k + 0.41) / n - 0.5), 0, z + 0.003, 0.023, w - 0.144, 111)
    cap(
        [
            [
                g.p(x, y, 0.294)
                for x, y in [
                    (36.779, -32.845),
                    (61.014, -32.94),
                    (60.736, -39.361),
                    (38.031, -39.268),
                    (36.978, -36.421),
                ]
            ]
        ],
        105,
        g.k,
    )
    # Short band of angled setts at the cloister threshold and the
    # slightly inset iron channel between the apron and the pavement.
    h = g.at(49.353, -34.124, -0.019)
    for j in range(7):
        for k in range(12):
            h.flat(
                (k - 5.5) * 0.259 + 0.107 * (j % 2),
                (j - 3) * 0.164,
                0.307,
                0.242,
                0.148,
                [114, 173, 109, 190, 138, 173, 109][(j * 11 + k * 2) % 7],
            )
    h.flat(0, -0.698, 0.311, 3.361, 0.181, 204)
    for j in range(48):
        h.flat((j - 23.5) * 0.069, -0.698, 0.317, 0.027, 0.147, 190)
    for j in range(14):
        g.flat(38.361 + 1.637 * j, -36.093, 0.298, 0.034, 6.025, 114)
    for j in range(6):
        g.flat(48.814, -33.726 - j * 0.934, 0.301, 21.439, 0.029, 114)
    # Foliage occupies the garden only. Portal and pavement clearances
    # are checked against the packed scene, including the older shop arcade.
    for j, (x, y, growth) in enumerate(
        [
            (-24.74, 4.846, 1.443),
            (-17.324, 5.813, 1.282),
            (-9.011, 6.016, 1.476),
            (-25.346, -2.452, 1.157),
            (-17.103, -4.783, 1.291),
            (-9.147, -4.697, 1.278),
            (32.193, -16.567, 1.466),
            (53.973, -23.665, 1.392),
            (56.153, -7.827, 1.493),
            (56.426, 4.334, 1.117),
        ]
    ):
        plane(*g.p(x, y, 0)[:2], 60660 + j, growth)
    # Sparse, low clusters of foliage around the chest tombs and the wall.
    for x, y, r in [
        (-10.272, 11.051, 0.654),
        (-8.773, 12.938, 0.455),
        (-24.953, 12.126, 0.573),
        (-25.848, 12.482, 0.476),
        (-19.632, 13.15, 0.683),
        (-18.946, 13.157, 0.735),
        (47.627, -24.189, 0.671),
        (44.396, -24.761, 0.569),
        (43.126, -24.934, 0.715),
        (34.328, -14.238, 0.853),
        (35.104, -14.076, 0.612),
        (36.097, -14.166, 0.742),
    ]:
        for i in range(4):
            u = x + 0.496 * r * cos(i * 1.793)
            v = y + 0.493 * r * sin(i * 1.793)
            casting(g).lathe(
                u,
                v,
                [
                    (0.236, r * 0.243),
                    (0.406 + (i % 2) * 0.052, r * 0.516),
                    (0.429 + r * (0.472 + 0.137 * i), r * 0.216),
                ],
                194 if i % 2 else 224,
                6,
            )
    for j in range(24):
        x = 57.716 - 1.54 * cos(j * 0.315)
        y = -22.734 + j * 1.078
        casting(g).lathe(
            x,
            y,
            [(0.239, 0.331), (0.544, 0.726), (0.796 + ((j * 117) % 7) * 0.096, 0.342)],
            194 if j % 4 else 224,
            7,
        )


def parasol(g, x, y, r, z, material):
    f = g.at(x, y)
    shaft(*f.p(0, 0, 0.297), z - 0.234, 0.057, 204, g.k, 8)
    for j in range(10):
        a, b = tau * j / 10, tau * (j + 1) / 10
        u, v = (r * cos(a), r * sin(a), z - 0.559), (r * cos(b), r * sin(b), z - 0.559)
        fill(f, u, v, (0, 0, z), material)
        f.plate(u, v, (*v[:2], z - 0.783), (*u[:2], z - 0.783), material)
        wire(f, (*u[:2], z - 0.588), (0, 0, z - 0.032), 0.033, 114)
        wire(f, (*u[:2], z - 0.598), (0, 0, z - 1.043), 0.024, 190)
    shaft(*f.p(0, 0, z), 0.142, 0.069, 185, g.k, 8)


def stand():
    # The independent florist just west of the cloister entrance.
    g = part(60667).at(44.202, -35.429, 0.022)
    parasol(g, 0.037, 0.268, 2.161, 3.312, 198)
    parasol(g, -3.571, 0.276, 1.763, 3.073, 224)
    g.b(-1.74, 0.624, 0.317, 7.602, 0.963, 0.823, 183)
    g.b(-1.694, 0.089, 0.451, 7.641, 0.573, 0.611, 204)
    g.b(-1.642, -0.536, 0.326, 7.704, 0.811, 0.381, 208)
    g.wall(-0.711, -0.026, 0.832, 3.592, 0.452, 183)
    g.b(-1.72, 0.246, 1.081, 7.654, 1.642, 0.084, 114)
    for j in range(3):
        for i in range(15):
            x = -5.224 + i * 0.511 + 0.025 * sin(i * 7.718)
            y = -0.831 + 0.643 * j
            z = (0.711, 1.175, 1.179)[j]
            casting(g).lathe(
                x, y, [(z, 0.129), (z + 0.357, 0.179), (z + 0.398, 0.194)], 229 if i % 4 else 190, 7
            )
            mat = [226, 217, 222, 223, 184, 182, 215, 224, 186, 222, 226][(i * 5 + 3 * j) % 11]
            for n in range(6):
                a = n * 2.399
                r = 0.199 if n % 2 else 0.111
                u, v = x + r * cos(a), y + r * sin(a)
                top = z + 0.567 + j * 0.117 + ((n * 197 + i * 313) % 10) * 0.018
                wire(g, (x, y, z + 0.278), (u, v, top), 0.039, 194)
                fill(g, (x, y, z + 0.334), (u, v, top - 0.103), (u + 0.095, v - 0.087, top - 0.068), 224)
                for k in range(4):
                    a, b = k * pi / 2, (k + 1) * pi / 2
                    fill(
                        g,
                        (u, v, top + 0.062),
                        (u + 0.102 * cos(a), v + 0.102 * sin(a), top),
                        (u + 0.102 * cos(b), v + 0.102 * sin(b), top),
                        mat,
                    )
                    fill(
                        g,
                        (u, v, top - 0.117),
                        (u + 0.102 * cos(a), v + 0.102 * sin(a), top),
                        (u + 0.102 * cos(b), v + 0.102 * sin(b), top),
                        mat,
                    )
    # Slots in the crate faces, folded wrapping and plant labels lift the
    # silhouette without putting a bollard in the public route.
    for j in range(7):
        x = -4.993 + j * 1.063
        g.b(x, -0.985, 0.421, 0.943, 0.151, 0.198, 183)
        for i in (-1, 0, 1):
            g.wall(x + i * 0.227, -1.071, 0.47, 0.176, 0.089, 204)
        g.b(x, -0.886, 1.141, 0.017, 0.027, 0.337, 114)
        g.wall(x, -0.922, 1.442, 0.219, 0.137, 182)
        g.wall(x, -0.928, 1.516, 0.161, 0.019, 173)
    g.b(-0.033, -1.866, 2.209, 2.492, 0.093, 0.311, 183)
    g.sign("FLOWER CORNER", -0.038, -1.921, 2.286, 2.122, 0.149, 222)
    for x in (-1.146, 1.116):
        wire(g, (x, -1.866, 2.448), (x, -1.435, 2.943), 0.028, 204)
    # The mapped pillar box is on the opposite jamb, in the wider apron.
    p = part(60667).at(53.512, -38.946)
    casting(p).lathe(0, 0, [(0.151, 0.332), (0.514, 0.328), (0.577, 0.289)], 204, 12)
    casting(p).lathe(
        0, 0, [(0.562, 0.283), (1.521, 0.281), (1.577, 0.344), (1.632, 0.341), (1.693, 0.175)], 226, 16
    )
    p.wall(0, -0.29, 1.313, 0.344, 0.082, 205)
    p.b(0, -0.303, 1.401, 0.394, 0.094, 0.042, 184)
    p.wall(0, -0.298, 0.958, 0.227, 0.281, 222)


def memorial():
    # Portland stone monument on the south-east corner outside the railings.
    f = part(60668).at(60.991, -32.064, 0.788)
    for z, w, d, h, m in [
        (0.241, 1.871, 2.051, 0.204, 114),
        (0.443, 1.731, 1.881, 0.156, 171),
        (0.592, 1.579, 1.764, 0.64, 171),
        (1.221, 1.774, 1.869, 0.141, 182),
        (1.35, 1.471, 1.622, 0.161, 171),
        (1.49, 1.181, 1.293, 0.991, 171),
        (2.463, 1.299, 1.424, 0.113, 182),
        (2.568, 0.817, 0.886, 3.697, 171),
        (6.251, 0.948, 1.011, 0.182, 182),
    ]:
        f.b(0, 0, z, w, d, h, m)
    for i in range(4):
        p = f.at(0, 0, i * pi / 2)
        h = p.at(0, -0.445)
        h.wall(0, -0.024, 2.998, 0.587, 1.653, 114)
        head(h, -0.023, 4.635, 0.294, 0.447, 114)
        band(h, -0.058, 4.631, 0.31, 0.446, 0.089, 182, 6)
        h.b(0, -0.062, 2.946, 0.622, 0.206, 0.119, 182)
        h.b(0, -0.043, 5.417, 0.422, 0.187, 0.716, 182)
        h.b(0, -0.072, 5.576, 0.277, 0.054, 0.449, 114)
        point(h, 6.083, 0.296, 0.923)
        # Stylised carved niches. No individual likeness is implied.
        casting(h).lathe(0, -0.086, [(3.064, 0.164), (3.841, 0.106), (4.023, 0.139), (4.118, 0.071)], 198, 7)
        casting(h).lathe(0, -0.097, [(4.121, 0.086), (4.216, 0.109), (4.316, 0.078)], 182, 8)
        h.b(0, -0.231, 1.868, 0.461, 0.132, 0.377, 173)
        h.wall(0, -0.307, 1.904, 0.311, 0.28, 184)
        for j in range(5):
            h.wall(0, -0.462, 0.701 + j * 0.089, 1.228 - 0.094 * (j % 2), 0.019, 114)
    point(f, 6.345, 0.762, 1.412, True)
    cross(f, 0, 7.554, 0.914)
    for x in (-0.448, -0.029, 0.391):
        circle(f, x, -1.029, 0.598, 0.241, 0.1, 184, 12)
        circle(f, x, -1.045, 0.611, 0.212, 0.074, 129, 20)


def run():
    nave()
    broach()
    steeple()
    ends()
    cloister()
    yard()
    stand()
    memorial()
