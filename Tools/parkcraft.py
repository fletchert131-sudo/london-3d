"""Cast park benches, mixed flower beds and Serpentine rowing boats."""

from math import cos, hypot, pi, sin, sqrt

from bank_forms import IVORY, RED, ROOF
from mesh import tri
from wren import BRONZE, GILT, IRON, OAK, SHADE, TRIM


def _ribbon(f, y, points, m):
    rows = []
    last = len(points) - 1
    for i, (x, z, w, t) in enumerate(points):
        a, b = points[max(0, i - 1)], points[min(last, i + 1)]
        dx, dz = b[0] - a[0], b[1] - a[1]
        l = hypot(dx, dz) or 1
        u, v = -dz / l * w, dx / l * w
        rows.append([(x + u, y - t, z + v), (x + u, y + t, z + v), (x - u, y + t, z - v), (x - u, y - t, z - v)])
    for a, b in zip(rows, rows[1:]):
        for i in range(4):
            j = (i + 1) % 4
            f.face(a[j], a[i], b[i], b[j], m)
    f.face(*rows[0], m)
    f.face(*rows[-1][::-1], m)


def _skin(f, a, b, m, closed=False):
    n = len(a)
    for i in range(n if closed else n - 1):
        j = (i + 1) % n
        f.face(a[i], a[j], b[j], b[i], m)


def _tri(f, a, b, c, m):
    tri(f.p(*a), f.p(*b), f.p(*c), m, f.key)


def _slat(f, a, b, half):
    dx, dz = b[0] - a[0], b[1] - a[1]
    _ribbon(
        f,
        0,
        [
            (a[0] + dx * 0.065, a[1] + dz * 0.065, 0.011, half),
            (b[0] - dx * 0.065, b[1] - dz * 0.065, 0.011, half),
        ],
        OAK,
    )


def bench(f, ornate=True):
    curve = [
        (-0.272, 0.385),
        (-0.255, 0.438),
        (-0.195, 0.455),
        (-0.13, 0.447),
        (-0.065, 0.434),
        (0, 0.424),
        (0.065, 0.42),
        (0.125, 0.437),
        (0.17, 0.487),
        (0.198, 0.55),
        (0.222, 0.615),
        (0.245, 0.68),
        (0.268, 0.745),
        (0.296, 0.81),
    ]
    if not ornate:
        for i in range(1, 13, 2):
            _slat(f, curve[i], curve[i + 2], 0.89)
        for y in (-0.914, 0.914):
            _ribbon(
                f,
                y,
                [(-0.27, 0.01, 0.026, 0.025), (-0.24, 0.64, 0.022, 0.025), (0.235, 0.665, 0.02, 0.025)],
                IRON,
            )
            _ribbon(
                f, y, [(0.3, 0.01, 0.026, 0.025), (0.15, 0.43, 0.025, 0.025), (0.305, 0.835, 0.018, 0.025)], IRON
            )
        return
    for a, b in zip(curve, curve[1:]):
        _slat(f, a, b, 0.885)
    for y in (-0.904, 0.904):
        _ribbon(
            f,
            y,
            [
                (-0.276, 0.37, 0.018, 0.02),
                (-0.215, 0.45, 0.023, 0.02),
                (-0.05, 0.431, 0.022, 0.02),
                (0.085, 0.422, 0.024, 0.02),
                (0.175, 0.492, 0.025, 0.02),
                (0.247, 0.685, 0.022, 0.02),
                (0.315, 0.845, 0.014, 0.02),
            ],
            IRON,
        )
        _ribbon(
            f,
            y,
            [
                (0.24, 0.655, 0.014, 0.023),
                (0.06, 0.678, 0.017, 0.026),
                (-0.12, 0.674, 0.019, 0.03),
                (-0.245, 0.64, 0.019, 0.03),
                (-0.285, 0.575, 0.016, 0.028),
                (-0.24, 0.525, 0.014, 0.026),
                (-0.195, 0.56, 0.012, 0.024),
                (-0.226, 0.59, 0.009, 0.023),
            ],
            IRON,
        )
        _ribbon(
            f,
            y,
            [
                (-0.24, 0.52, 0.014, 0.018),
                (-0.222, 0.4, 0.027, 0.021),
                (-0.17, 0.24, 0.02, 0.018),
                (-0.243, 0.07, 0.018, 0.018),
            ],
            IRON,
        )
        _ribbon(f, y, [(0.15, 0.43, 0.027, 0.021), (0.175, 0.22, 0.02, 0.018), (0.27, 0.06, 0.018, 0.018)], IRON)
        for x, s in ((-0.235, -1), (0.262, 1)):
            _ribbon(
                f,
                y,
                [
                    (x, 0.085, 0.02, 0.02),
                    (x + s * 0.034, 0.041, 0.031, 0.029),
                    (x + s * 0.09, 0.02, 0.017, 0.036),
                ],
                IRON,
            )
    _ribbon(f, 0, [(0.15, 0.27, 0.012, 0.89), (0.18, 0.27, 0.012, 0.89)], IRON)
    _ribbon(f, 0, [(0.2128, 0.6294, 0.003, 0.085), (0.2288, 0.6746, 0.003, 0.085)], GILT)

    def mark(s, y, w, h, m):
        x, z = 0.2167 + s * 0.333, 0.6534 + s * 0.943
        dx, dz = h * 0.333, h * 0.943
        f.face(
            (x - dx, y - w, z - dz), (x + dx, y - w, z + dz), (x + dx, y + w, z + dz), (x - dx, y + w, z - dz), m
        )

    for s, w in ((0.012, 0.043), (0.001, 0.061), (-0.01, 0.034)):
        mark(s, 0, w, 0.0015, IRON)
    for y in (-0.077, 0.077):
        mark(0.001, y, 0.0027, 0.0027, BRONZE)


def parterre(f, span, depth):
    half = depth / 2
    straight = max(0, span / 2 - half)
    turn = pi * half
    length = 4 * straight + 2 * turn
    seed = f.key * 0.137 + f.x * 0.37 + f.y * 0.73

    def chance(n):
        v = sin(n * 12.9898 + seed) * 43758.5453
        return v - v // 1

    def site(t, q):
        s = t % 1 * length
        if s < straight:
            a, y = 0, s
        elif s < straight + turn:
            a, y = (s - straight) / half, straight
        elif s < 3 * straight + turn:
            a, y = pi, 2 * straight + turn - s
        elif s < 3 * straight + 2 * turn:
            a, y = pi + (s - 3 * straight - turn) / half, -straight
        else:
            a, y = 0, s - length
        r = half * (1 - q) * (0.9 + 0.1 * abs(sin(24 * pi * t)))
        return r * cos(a), y + r * sin(a)

    def ring(q, z, n, rough=0, base=0):
        return [(*site(i / n, q), z + rough * (chance(base + i) - 0.5)) for i in range(n)]

    hedge = [ring(q, z, 96) for q, z in ((0, 0.01), (0.008, 0.15), (0.08, 0.15), (0.088, 0.02))]
    for a, b in zip(hedge, hedge[1:]):
        _skin(f, a, b, 48, True)
    soil = ring(0.084, 0.03, 96)
    for i in range(96):
        _tri(f, soil[i], soil[(i + 1) % 96], (0, 0, 0.03), 47)
    canopy = [
        ring(q, z, 48, rough, 100 * i)
        for i, (q, z, rough) in enumerate(
            ((0.12, 0.045, 0.015), (0.24, 0.15, 0.06), (0.46, 0.2, 0.08), (0.7, 0.26, 0.08), (0.97, 0.33, 0.05))
        )
    ]
    for i, (a, b) in enumerate(zip(canopy, canopy[1:])):
        _skin(f, a, b, 49 if i == 2 else 42, True)

    area = 4 * straight * half + pi * half * half
    size = min(0.16, max(0.07, 0.58 * sqrt(area / 620)))
    serial = 1000
    bands = (
        (0.17, 0.32, 43, 190),
        (0.34, 0.46, 45, 120),
        (0.48, 0.66, 44, 160),
        (0.68, 0.8, 46, 70),
        (0.82, 0.95, 43, 80),
    )
    for q0, q1, colour, count in bands:
        for j in range(count):
            serial += 5
            t = (j * 0.6180339887 + q0 + 0.006 * chance(serial)) % 1
            q = q0 + (q1 - q0) * chance(serial + 1) + 0.025 * cos(24 * pi * t)
            x, y = site(t, q)
            z = 0.19 + 0.24 * (q - 0.24) + 0.06 * chance(serial + 2)
            r = size * (0.74 + 0.46 * chance(serial + 3))
            yaw = 2 * pi * chance(serial + 4)
            for k in range(3):
                a = yaw + k * 2 * pi / 3
                rise = z + r * (0.27 + 0.16 * sin(yaw * 3 + k * 2))
                _tri(
                    f,
                    (x, y, z),
                    (x + r * cos(a - 0.52), y + r * sin(a - 0.52), rise),
                    (x + r * cos(a + 0.52), y + r * sin(a + 0.52), rise + r * 0.08),
                    colour,
                )
            a = yaw + pi / 3
            _tri(
                f,
                (x, y, z - 0.095),
                (x + r * 1.15 * cos(a - 0.28), y + r * 1.15 * sin(a - 0.28), z - 0.025),
                (x + r * 1.15 * cos(a + 0.28), y + r * 1.15 * sin(a + 0.28), z + 0.005),
                49 if j % 3 == 0 else 42,
            )

    for i in range(-4, 5):
        y = straight * i / 4
        for j in range(7):
            n = 8000 + (i + 4) * 31 + j * 3
            a = 2 * pi * (j + 0.65 * chance(n)) / 7
            u, v = cos(a), sin(a)
            reach = 0.17 + 0.13 * chance(n + 1)
            tip = 0.465 + 0.08 * chance(n + 2)
            low = [(u * 0.02 - v * w, y + v * 0.02 + u * w, 0.23) for w in (-0.015, 0.015)]
            mid = [(u * reach * 0.48 - v * w, y + v * reach * 0.48 + u * w, tip - 0.055) for w in (-0.043, 0.043)]
            f.face(low[0], low[1], mid[1], mid[0], 49)
            _tri(f, mid[0], mid[1], (u * reach, y + v * reach, tip), 49)


def lakeside(f):
    body, accent = ((IVORY, RED), (RED, IVORY), (ROOF, IVORY), (TRIM, ROOF))[int(f.key) % 4]
    profile = ((0.04, 0), (0.52, 0.12), (0.8, 0.36), (0.94, 0.66), (1, 1))
    stations = [i / 12 for i in range(13)]

    def beam_at(u):
        if u < 0.42:
            return 0.47 + 0.23 * sin(pi * u / 0.84)
        return max(0.025, 0.7 * cos(pi / 2 * ((u - 0.42) / 0.58) ** 1.7))

    def sheer(u):
        return 0.36 + (0.26 * ((u - 0.4) / 0.6) ** 2 if u > 0.4 else 0.08 * ((0.4 - u) / 0.4) ** 2)

    def keel(u):
        return -0.13 + 0.3 * max(0, (u - 0.72) / 0.28) ** 2 + 0.05 * max(0, (0.3 - u) / 0.3) ** 2

    def floor(u):
        return max(0.07, keel(u) + 0.06)

    def px(u, v=1):
        return -1.97 + 4.02 * u - 0.22 * u**8 * (1 - v)

    def level(u, z):
        return (z - keel(u)) / (sheer(u) - keel(u))

    def breadth(u, z):
        v = min(1, max(0, level(u, z)))
        for (w, a), (t, b) in zip(profile, profile[1:]):
            if v <= b:
                return beam_at(u) * (w + (t - w) * (v - a) / (b - a))
        return beam_at(u)

    def hull(side, w, v, lap=0):
        return [
            (px(u, v), side * (beam_at(u) * w + lap), keel(u) + (sheer(u) - keel(u)) * v - lap) for u in stations
        ]

    def lining(side, k):
        row = []
        for u in stations:
            z = floor(u) + (sheer(u) - floor(u)) * k
            row.append((px(u, level(u, z)), side * max(0.003, breadth(u, z) - 0.025), z))
        return row

    def rim(side, w, z):
        return [(px(u), side * max(0.003, beam_at(u) + w), sheer(u) + z) for u in stations]

    def sheet(side, a, b, m):
        _skin(f, *((b, a) if side > 0 else (a, b)), m)

    for side in (-1, 1):
        for j in range(4):
            a = hull(side, *profile[j], 0.012 if j else 0)
            b = hull(side, *profile[j + 1])
            colour = accent if j == 3 else body
            sheet(side, a, b, colour)
            if j < 3:
                sheet(side, b, hull(side, *profile[j + 1], 0.012), colour)
        inner = [lining(side, k) for k in (0, 0.5, 1)]
        for a, b in zip(inner, inner[1:]):
            sheet(-side, a, b, OAK)
        edge = [rim(side, w, z) for w, z in ((0.035, -0.025), (0.035, 0.02), (-0.03, 0.02), (-0.03, -0.03))]
        for a, b in zip(edge, edge[1:]):
            sheet(side, a, b, OAK)
        for u in (0.2, 0.34, 0.48, 0.62, 0.76):
            z, top = floor(u), sheer(u) - 0.02
            f.rail(
                (px(u), side * (breadth(u, z) - 0.034), z),
                (px(u), side * (breadth(u, top) - 0.034), top),
                0.022,
                OAK,
            )
        z = sheer(0.465) + 0.02
        f.block(-0.1, side * 0.698, z, 0.085, 0.045, 0.022, BRONZE)
        for s in (-1, 1):
            f.rail(
                (-0.1 + s * 0.014, side * 0.698, z + 0.018),
                (-0.1 + s * 0.04, side * 0.698, z + 0.105),
                0.014,
                BRONZE,
            )
        f.limb((-1.02, side * 0.38, 0.338), (1.04, side * 0.3, 0.338), 0.017, 0.021, OAK, 6)
        f.limb((-0.22, side * 0.349, 0.338), (-0.04, side * 0.342, 0.338), 0.025, 0.025, BRONZE, 6)
        _ribbon(
            f,
            side * 0.285,
            [(1.0, 0.338, 0.015, 0.02), (1.19, 0.342, 0.009, 0.052), (1.49, 0.36, 0.007, 0.06)],
            accent,
        )

    _skin(f, lining(-1, 0), lining(1, 0), OAK)
    for y in (-0.15, -0.05, 0.05, 0.15):
        f.face(
            (-1.6, y - 0.004, 0.073),
            (1.1, y - 0.004, 0.073),
            (1.1, y + 0.004, 0.073),
            (-1.6, y + 0.004, 0.073),
            SHADE,
        )
    b, low, high = beam_at(0), keel(0), sheer(0)
    for (w, p), (t, q) in zip(profile, profile[1:]):
        z, top = low + (high - low) * p, low + (high - low) * q
        f.face((-1.97, b * w, z), (-1.97, -b * w, z), (-1.97, -b * t, top), (-1.97, b * t, top), OAK)
    a, b = lining(-1, 0), lining(1, 0)
    c, d = lining(-1, 1), lining(1, 1)
    e, g = lining(-1, 0.5), lining(1, 0.5)
    for p, q, r, s in ((a, b, g, e), (e, g, d, c)):
        f.face(*[(-1.94, row[0][1], row[0][2]) for row in (p, q, r, s)], OAK)
    f.block(-1.965, 0, high - 0.012, 0.05, 2 * beam_at(0) + 0.05, 0.036, OAK)
    _ribbon(
        f,
        0,
        [
            (1.62, -0.02, 0.025, 0.02),
            (1.83, 0.16, 0.029, 0.027),
            (1.95, 0.4, 0.03, 0.034),
            (2.05, 0.66, 0.027, 0.038),
        ],
        OAK,
    )
    for x, w in ((-1.64, 0.5), (-0.55, 0.23), (0.35, 0.23), (1.1, 0.21)):
        wide = min(breadth((x + s * w / 2 + 1.97) / 4.02, 0.28) for s in (-1, 1)) - 0.032
        f.block(x, 0, 0.28, w, 2 * wide, 0.034, OAK)
    f.block(-1.54, 0, 0.314, 0.29, 0.68, 0.038, accent)
    _ribbon(f, 0, [(-1.73, 0.33, 0.012, 0.36), (-1.81, 0.55, 0.012, 0.33)], OAK)
    f.block(-0.98, 0, 0.12, 0.05, 0.62, 0.04, OAK)
