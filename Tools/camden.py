"""The east parade on Camden High Street. Each party wall comes from its mapped plot."""

from math import atan2, cos, hypot, pi, sin, tau
from random import Random

from brockwell import ringed
from fulham import Frame
from mesh import loft, tri

INK, LEATHER, SILVER, TRIM, GLASS, LIGHT = 205, 178, 227, 222, 207, 193
POINTS = [
    (-4123.46, 3410.29),
    (-4120.94, 3405.97),
    (-4118.52, 3401.93),
    (-4115.77, 3397.36),
    (-4113.02, 3392.77),
    (-4110.27, 3388.18),
    (-4107.6, 3383.73),
    (-4105, 3379.39),
]
TRADES = [
    ("S PONDER", 178, 205, 222, 10.08),
    ("BREWS", 188, 185, 222, 9.69),
    ("LONDON FAMILY", 188, 184, 222, 10.54),
    ("NEW ROCK", 184, 222, 205, 10.31),
    ("UNIQUE", 178, 205, 222, 10.15),
    ("GIFTS AND SOUVENIRS", 184, 215, 222, 10.04),
    ("CHANGE MONEY", 178, 215, 217, 10.12),
]


def plot(i):
    (x, y), (u, v) = POINTS[i : i + 2]
    return Frame((x + u) / 2, (y + v) / 2, atan2(v - y, u - x), 55600 + i * 10), hypot(u - x, v - y)


F, _ = plot(3)
CAMERAS = [
    F.view("Camden High Street", (6.062, -6.38, 1.862), (-0.11, -1.533, 4.951), 65),
    F.view("Camden shopfronts", (-3.933, -3.573, 1.776), (0.931, -1.056, 2.467), 65),
    ("Camden Lock", (-4236, 3522, 1.87), (-4267, 3556, 4.45), 51),
    ("Camden Market Hall", (-4216, 3505, 1.87), (-4237, 3509, 5.36), 53),
    ("Hawley Wharf", (-4245, 3531, 1.92), (-4211, 3509, 4.1), 52),
    ("Camden Town Bank", (-4043.86, 3238.2, 1.91), (-4035.49, 3257.55, 5.66), 54),
    ("Camden Town Station", (-4015.4, 3273.88, 1.9), (-4027.5, 3276.88, 6.2), 68),
    ("The Camden Eye", (-4014, 3269, 1.93), (-4008.62, 3282.41, 5.7), 58),
]
EXCLUDE = set()


def stud(f, x, y, z, r, m):
    for j in range(14):
        a, b = j * tau / 14, (j + 1) * tau / 14
        tri(
            f.p(x, y, z),
            f.p(x + r * cos(a), y, z + r * sin(a)),
            f.p(x + r * cos(b), y, z + r * sin(b)),
            m,
            f.k,
        )


def link(k, i, z):
    a = tau * k / 12
    return (
        0.109 * cos(a),
        0.084 * sin(a) * (i % 2),
        z + 0.081 * sin(a) * (1 if i % 2 == 0 else 0.183),
    )


def boot(f):
    # Cross sections along the welt, toe cap, instep and leather shaft.
    def sections(profile, m):
        rows = []
        for z, left, right, r in profile:
            pts = []
            for j in range(32):
                a = tau * j / 32
                u = (left + right) / 2 + (right - left) * 0.5 * cos(a)
                pts.append(f.p(u, -1.28 + 0.433 * u + r * sin(a), z + 0.163 * u))
            rows.append(pts)
        loft(rows, m, f.k)

    sections(
        [
            (5.07, -1.48, 0.94, 0.384),
            (5.19, -1.584, 1.053, 0.532),
            (5.53, -1.606, 1.037, 0.557),
            (5.61, -1.524, 1.019, 0.536),
        ],
        INK,
    )
    sections(
        [
            (5.57, -1.493, 1.017, 0.512),
            (5.81, -1.535, 0.997, 0.562),
            (6.058, -1.318, 0.985, 0.574),
            (6.18, -0.734, 0.922, 0.573),
            (6.448, -0.497, 0.967, 0.559),
            (6.986, -0.51, 0.996, 0.593),
            (7.92, -0.576, 1.055, 0.632),
            (8.45, -0.69, 1.128, 0.651),
            (8.558, -0.596, 1.054, 0.571),
        ],
        LEATHER,
    )
    sections([(8.467, -0.699, 1.144, 0.668), (8.622, -0.711, 1.123, 0.681)], INK)
    for j in range(10):
        u = -1.42 + 0.249 * j
        f.b(u, -1.28 + 0.433 * u, 4.971 + 0.163 * u, 0.18, 0.744, 0.219, INK)
    f.bar((-1.41, -2.286, 5.078), (-0.604, -2.105, 5.226), 0.171, SILVER)
    for j in range(3):
        u = 0.593 + 0.056 * j
        z = 6.133 + j * 0.797
        for s in (-1, 1):
            f.bar(
                (u + s * 0.205, -1.737, z - 0.173), (u + 0.094 + s * 0.205, -1.735, z + 0.208), 0.068, SILVER
            )
            f.bar(
                (u - 0.152 + s * 0.046, -1.743, z + s * 0.193),
                (u + 0.253 + s * 0.046, -1.743, z + s * 0.193),
                0.073,
                SILVER,
            )
        f.bar((u + 0.003, -1.755, z), (u + 0.246, -1.755, z + 0.017), 0.048, SILVER)
    # Three draped courses of alternately turned forged links.
    for row in range(3):
        for i in range(10):
            x = -0.562 + 0.118 * i
            y = -1.955 + 0.356 * x + 0.372 * abs(x) ** 2
            z = 6.326 + row * 0.423 + 0.593 * x * x + 0.088 * x
            g = f.at(x, y, 0.201, 1)
            if i in (0, 9):
                g.bar((0, 0, z), (0.267 if i == 0 else 0, 0.527, z + 0.057), 0.068, SILVER)
            for j in range(12):
                g.bar(link(j, i, z), link(j + 1, i, z), 0.046, 227 if i % 2 else 206)
    stud(f, -0.192, -2.028, 8.083, 0.279, SILVER)
    stud(f, -0.192, -2.038, 8.083, 0.224, INK)
    ringed(f, -0.192, -2.049, 8.083, 0.187, 0.042, SILVER)
    for j in range(5):
        u = -1.428 + 0.222 * j
        z = 5.434 + 0.173 * u
        y = -2.036 + 0.216 * u
        tri(
            f.p(u, y, z),
            f.p(u + 0.201, y + 0.055, z + 0.054),
            f.p(u - 0.093, y - 0.044, z + 0.327 + 0.089 * sin(j)),
            184,
            f.k,
        )
    for s in (-1, 1):
        f.bar((s * 0.433, -1.28, 7.57), (s * 0.843, -0.112, 8.082), 0.112, INK)
        f.b(s * 1.626, -0.451, 6.827, 1.279, 0.117, 0.234, 184)
        f.sign("NEW ROCK", s * 1.626, -0.526, 6.882, 1.12, 0.117, TRIM)
    stud(f, 0, -0.592, 4.671, 0.477, TRIM)
    ringed(f, 0, -0.612, 4.671, 0.419, 0.046, INK)
    f.sign("NR", 0, -0.63, 4.536, 0.537, 0.226, INK, 0.176)


def sash(f, x, z, trim):
    f.b(x, -0.297, z - 0.103, 1.226, 0.228, 1.968, trim)
    f.wall(x, -0.424, z, 1.031, 1.744, GLASS)
    for k in (-1, 1):
        f.wall(x + k * 0.176, -0.433, z, 0.028, 1.761, trim)
    for k in range(1, 4):
        f.wall(x, -0.443, z + 0.436 * k, 1.064, 0.056 if k == 2 else 0.026, trim)
    f.b(x, -0.389, z - 0.139, 1.307, 0.337, 0.098, trim)
    f.plate(
        (x - 0.621, -0.411, z + 1.78),
        (x + 0.621, -0.411, z + 1.78),
        (x + 0.806, -0.411, z + 2.049),
        (x - 0.806, -0.411, z + 2.049),
        trim,
    )


def star(f, x, y, z, r, m):
    for j in range(10):

        def p(k):
            a = pi * 0.5 + k * pi * 0.2
            t = r * (0.43 if k % 2 else 1)
            return f.p(x + t * cos(a), y, z + t * sin(a))

        tri(f.p(x, y, z), p(j), p(j + 1), m, f.k)


def mural(f, w):
    # A painted London skyline, brick colour blocks and speech bubbles.
    for i in range(14):
        x = (i - 6.5) * 0.376
        h = 1.3 + 1.04 * cos(i * 2.29)
        f.wall(x, -0.233, 4.028, 0.367, 2.8 + h, (46, 188, 215, 216, 185)[i % 5])
        for j in range(5):
            for s in (-1, 1):
                f.wall(x + s * 0.078, -0.248, 6.187 + j * 0.208, 0.081, 0.119, 177 if (j + i) % 2 else 222)
    for j in range(26):
        x = -2.581 + j * 0.204
        f.wall(x, -0.24, 9.455 + 0.055 * cos(j * 4.42), 0.203, 0.782 + (j % 3) * 0.064, 217)
    f.sign("CAMDEN TOWN", 0, -0.272, 9.634, 4.606, 0.48, 184, 0.168)
    for j, (x, z, t) in enumerate([(-1.999, 6.976, "NW1"), (0.2, 5.462, "LONDON"), (1.869, 6.892, "UK")]):
        stud(f, x, -0.324, z, 0.521, INK)
        stud(f, x, -0.351, z, 0.486, TRIM)
        f.sign(t, x, -0.364, z - 0.076, 0.818, 0.164, 184, 0.156)
    for j in range(9):
        star(f, (j - 4) * 0.552, -0.273, 9.148 + 0.252 * sin(2.1 * j), 0.191, TRIM)


def jacket(f, x, y, z, h, m):
    # Display garments hang by wire over the stall.
    def pt(a, b, c=0):
        return (x + a * h, y + c * h, z + b * h)

    def bar(a, b, c, d, t, mat):
        f.bar(pt(a, b, -0.081), pt(c, d, -0.081), t * h, mat)

    for s in (-1, 1):
        f.plate(pt(0, 0), pt(0.246 * s, 0.03), pt(0.292 * s, 0.799), pt(0, 0.943), m)
        f.plate(pt(0.243 * s, 0.767), pt(0.315 * s, 0.82), pt(0.449 * s, 0.178), pt(0.302 * s, 0.106), m)
        bar(0.092 * s, 0.92, 0.289 * s, 0.804, 0.037, m)
        bar(0.294 * s, 0.813, 0.387 * s, 0.208, 0.102, m)
        bar(0.115 * s, 0.307, 0.207 * s, 0.422, 0.014, 227)
        bar(0.173 * s, 0.887, 0, 1.009, 0.019, 204)
        bar(0.11 * s, 0.876, 0, 0.711, 0.024, 227)
    bar(0, 0.022, 0, 0.761, 0.014, 206)


def store(f, w, i, sign, paint, txt):
    f.b(0, -0.224, 0.151, w, 0.565, 4.16, paint)
    f.b(0, -0.566, 0.149, w, 0.432, 0.102, 172)
    f.b(0, -0.553, 0.261, w - 0.242, 0.109, 2.859, INK)
    for s in (-1, 1):
        x = s * (w / 4 + 0.315)
        span = w * 0.5 - 0.923
        f.wall(x, -0.63, 0.387, span, 2.618, 201)
        for k in range(4):
            f.b(x, -0.791, 0.373 + k * 0.594, span, 0.364, 0.041, 180)
            for j in range(4):
                u = x + span * (j - 1.5) / 4
                m = (184, 182, 204, 188, 178, 185, 189, 184)[(j * k + i + j) % 8]
                if i == 3:
                    f.b(u, -0.823, 0.421 + k * 0.594, 0.283, 0.172, 0.107, 178)
                    f.b(u + 0.061, -0.823, 0.521 + k * 0.594, 0.151, 0.172, 0.224, 205)
                    f.b(u + 0.061, -0.924, 0.641 + k * 0.594, 0.156, 0.039, 0.042, 227)
                else:
                    f.b(u, -0.812, 0.415 + k * 0.594, 0.219, 0.15, 0.284, m)
                    f.wall(u, -0.902, 0.461 + k * 0.594, 0.172, 0.048, TRIM)
        for a in (0.698, w / 2 - 0.106):
            f.b(a * s, -0.816, 0.197, 0.135, 0.624, 2.93, paint)
            f.b(a * s, -1.121, 0.196, 0.151, 0.131, 0.232, 204)
        f.b(x, -0.828, 2.873, span, 0.515, 0.119, LIGHT)
    f.wall(0, -0.628, 0.241, 1.275, 2.516, 191)
    f.b(0, -0.693, 1.09, 0.051, 0.089, 0.51, 206)
    f.b(0, -0.772, 3.123, w, 0.711, 1.146, paint)
    f.b(0, -1.078, 4.191, w + 0.016, 0.298, 0.119, 204)
    f.sign(sign, 0, -1.159, 3.544, w * 0.873, 0.427 if len(sign) < 10 else 0.317, txt, 0.159)
    f.sign(
        ("THE LEATHER AND BOOT STORE" if i == 3 else "CAMDEN TOWN"),
        0,
        -1.164,
        3.243,
        w * 0.814 if i == 3 else 2.163,
        0.143,
        txt,
    )
    f.plate(
        (-w / 2, -0.798, 3.117),
        (w / 2, -0.798, 3.117),
        (w / 2, -1.717, 2.829),
        (-w / 2, -1.717, 2.829),
        paint,
    )
    f.b(0, -1.717, 2.656, w, 0.079, 0.188, paint)
    f.b(0, -1.749, 2.621, w, 0.053, 0.043, txt)
    for s in (-1, 1):
        f.bar((s * (w * 0.5 - 0.079), -0.97, 2.173), (s * (w * 0.5 - 0.079), -1.65, 2.736), 0.036, 204)
    if i in (0, 3, 4, 5):
        f.b(0, -1.364, 2.523, w, 0.055, 0.038, 227)
        for j in range(7):
            jacket(
                f, (j - 3) * w / 7.53, -1.441, 1.837, 0.701, (184, 205, 178, 180, 204, 178, 177)[(j + i) % 7]
            )
    if i in (0, 2, 4, 5):
        x = w * 0.5 - 1.142
        for s in (-1, 1):
            f.b(x + s * 0.636, -1.86, 0.168, 0.042, 0.058, 1.814, 227)
            f.b(x + s * 0.636, -1.86, 0.152, 0.054, 0.646, 0.05, 227)
        f.b(x, -1.86, 1.947, 1.34, 0.059, 0.055, 227)
        for j in range(6):
            jacket(
                f.at(x + (j - 2.5) * 0.216, -1.86, 0.954),
                0,
                0,
                1.041,
                0.923,
                (184, 188, 185, 222, 178, 189)[j],
            )
    f.flat(0, -1.766, 0.206, w, 3.478, 105)
    f.b(0, -3.454, 0.139, w, 0.164, 0.081, 106)


TREES = [(-4119.16, 3394.30), (-4120.98, 3397.46)]


def street_tree(f, height):
    # Pollarded pavement trees. The clipped crowns leave the shop signs and
    # walking line clear. Small radial fans use the city leaf atlas.
    r = Random(f.k)
    f.b(0, 0, 0.124, 1.05, 1.05, 0.065, 47)
    for s in (-1, 1):
        f.b(0.55 * s, 0, 0.143, 0.052, 1.144, 0.055, 204)
        f.b(0, 0.55 * s, 0.143, 1.05, 0.052, 0.055, 204)
        for j in range(12):
            f.b(0.34 * s, (j - 5.5) * 0.088, 0.186, 0.355, 0.038, 0.029, 204)
    z0 = 2.12
    loft(
        [
            [f.p(x + radius * cos(j * tau / 10), radius * sin(j * tau / 10), z) for j in range(10)]
            for z, radius, x in [
                (0.159, 0.152, 0),
                (0.412, 0.092, 0.011),
                (1.728, 0.071, -0.03),
                (2.228, 0.06, 0.012),
                (2.624, 0.049, 0),
            ]
        ],
        69,
        f.k,
    )
    for j in range(13):
        a = j * 2.399 + f.k
        spread = (0.416 + 0.126 * sin(j * 2.1)) * (1 - j / 23)
        end = (spread * cos(a), spread * sin(a), z0 + 0.47 + (height - z0 - 0.878) * j / 13)
        elbow = (spread * 0.49 * cos(a - 0.281), spread * 0.49 * sin(a - 0.281), z0 + 0.207 + j * 0.03)
        f.bar((0, 0, z0 + 0.025 * j), elbow, 0.057, 69)
        f.bar(elbow, end, 0.038, 69)
        for b in range(6):
            theta = a + b * 2.399
            tip = (end[0] + 0.214 * cos(theta), end[1] + 0.214 * sin(theta), end[2] + r.uniform(0.048, 0.26))
            f.bar(end, tip, 0.017, 69)
            for k in range(11):
                a0 = theta + 2.399 * k
                dx, dy = cos(a0), sin(a0)
                length = r.uniform(0.169, 0.421)
                lift = r.uniform(-0.174, 0.332)
                width = length * 0.711
                twist = r.uniform(-1.5, 1.5)
                u = tip[0] + length * dx
                v = tip[1] + length * dy
                z = tip[2] + lift
                w = width * cos(twist)
                h = width * sin(twist)
                tri(
                    f.p(*tip),
                    f.p(u - w * dy, v + w * dx, z + h),
                    f.p(u + w * dy, v - w * dx, z - h),
                    41,
                    55671 + (k + 3 * j + b) % 28,
                )


def run():
    for index, (x, y) in enumerate(TREES):
        street_tree(Frame(x, y, F.a, 55668 + index), 4.324 + 0.52 * index)
    for i, (sign, m, paint, txt, h) in enumerate(TRADES):
        f, w = plot(i)
        f.b(0, 0.891, 0.158, w, 2.201, h - 0.158, m)
        f.b(0, 0.876, h - 0.062, w + 0.031, 2.278, 0.174, 175)
        f.b(0, -0.213, h - 0.124, w, 0.236, 0.145, 204)
        for s in (-1, 1):
            for z in (4.598, 7.241):
                sash(f, s * 1.212, z, INK if i in (2, 6) else TRIM)
        f.b(-w / 2 + 0.074, -0.327, 4.113, 0.091, 0.112, h - 4.163, 204)
        for j in range(4):
            f.b(-w / 2 + 0.069, -0.329, 4.477 + j * 1.473, 0.132, 0.149, 0.074, 204)
        store(f, w, i, sign, paint, txt)
        if i == 3:
            boot(f)
        elif i == 2:
            mural(f, w)
        elif i in (4, 6):
            for j in range(5):
                star(f, (j - 2) * 0.943, -0.288, h - 0.489 + 0.061 * sin(j), 0.308, TRIM)
                star(f, 0, -0.268, 4.86 + j * 0.871, 0.291, TRIM)

    from lockside import run as lockside

    lockside()
