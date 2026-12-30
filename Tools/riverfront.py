"""The terrace, tower lantern and restored colour on the Palace river elevation."""

from math import cos, pi, sin, tau

from bank_forms import ENAMEL, LANTERN
from elizabeth import GOLD, BLUE, HONEY, lozenge, ogive
from mesh import tri
from wren import IRON, TRIM, BRONZE, around, panel, bezel

LEADWORK, CANVAS, CLARET, MALACHITE, TIDE, VERMILION = range(221, 227)


def shield(g, x, y, z, w, field, paint):
    # Rounded point, raised gilt rim, cross of St George.
    for dx, scale, m in [(0, 1.15, GOLD), (-0.014, 1, field)]:
        k = w * scale
        p = [
            g.p(x + dx, y + u * k, z + v * k)
            for u, v in [
                (-0.5, 0.56),
                (0.5, 0.56),
                (0.5, -0.16),
                (0.37, -0.4),
                (0, -0.66),
                (-0.37, -0.4),
                (-0.5, -0.16),
            ]
        ]
        for a, b in zip(p[1:], p[2:]):
            tri(p[0], a, b, m, g.key)
    panel(g, x - 0.023, y, z - 0.535 * w, w * 0.205, w * 1.09, paint)
    panel(g, x - 0.024, y, z + 0.025 * w, w, w * 0.215, paint)


def jewels(g):
    for j in range(-3, 4):
        y = j * 1.3
        lozenge(g, -6.48, y, 59.63, 0.48, 0.59, 0.038, GOLD)
        g.disk(-6.53, y, 59.63, 0.127, MALACHITE, 12)
        for k in range(5):
            a = k * tau / 5
            g.disk(-6.55, y + 0.095 * sin(a), 59.63 + 0.095 * cos(a), 0.065, GOLD, 7)
        g.disk(-6.565, y, 59.63, 0.057, VERMILION, 8)
    for j in range(6):
        shield(g, -6.49, (j - 2.5) * 1.3, 59.63, 0.501, ENAMEL, VERMILION)
    for s in (-1, 1):
        for v in (-1, 1):
            # Canted gold leaves trailing along the spandrels.
            for i in range(9):
                a = 0.314 + 0.118 * i
                r = 3.89
                u, t = s * cos(a), v * sin(a)
                extent = 3.988 / max(abs(u), abs(t)) - r
                if extent < 0.16:
                    continue
                length = min(extent, 0.58)
                p = [
                    g.p(-6.554, (r + h) * u - k * t, 55 + (r + h) * t + k * u)
                    for h, k in [(0, 0), (0.43 * length, -0.121), (length, 0), (0.43 * length, 0.121)]
                ]
                for k in (0, 2):
                    tri(p[k], p[k + 1], p[(k + 2) % 4], GOLD, g.key)
                g.rail(
                    (-6.58, r * u, 55 + r * t), (-6.58, (r + length) * u, 55 + (r + length) * t), 0.033, TRIM
                )
        for j in range(26):
            z = 50.168 + j * 0.428
            lozenge(g, -6.732, s * 4.34, z, 0.289, 0.416, 0.036, GOLD)
            g.disk(-6.763, s * 4.34, z, 0.068, MALACHITE if j % 2 else VERMILION, 8)


def heraldry(g):
    for j in range(16):
        y = (j - 7.5) * 0.69
        shield(
            g,
            -5.81,
            y,
            64.766,
            0.229,
            [VERMILION, BLUE, ENAMEL, MALACHITE][j % 4],
            VERMILION if j % 4 == 2 else GOLD,
        )
        lozenge(g, -5.802, y + 0.345, 64.76, 0.24, 0.27, 0.034, GOLD)


def marquee(g, n, colour):
    # Canvas pitches follow the frame bays. A glazed gallery runs below the pelmets.
    pitch = 2.46
    w = n * pitch
    g.block(0, 0, 0.29, 6.59, w, 0.229, BRONZE)
    for end in (-w / 2, w / 2):
        tri(g.p(-3.29, end, 3.137), g.p(3.29, end, 3.137), g.p(0, end, 4.26), CANVAS, g.key)
        g.block(0, end, 0.5, 6.48, 0.077, 2.64, 179)
    for s in (-1, 1):
        g.block(3.219 * s, 0, 0.49, 0.097, w, 2.615, 179)
        for z, h in [(0.51, 0.618), (2.736, 0.125), (3.015, 0.167)]:
            g.block(3.29 * s, 0, z, 0.13, w, h, colour)
        for j in range(n + 1):
            y = -w / 2 + j * pitch
            g.block(s * 3.314, y, 0.468, 0.135, 0.134, 2.662, CANVAS)
            g.rail((0, y, 4.265), (3.41 * s, y, 3.17), 0.085, CANVAS)
            if j == n:
                continue
            for k in range(4):
                a = y + pitch * k / 4
                c = a + pitch / 4
                m = colour if k % 2 else CANVAS
                g.face((0, a, 4.26), (0, c, 4.26), (3.41 * s, c, 3.17), (3.41 * s, a, 3.17), m)
                panel(g, 3.41 * s, (a + c) / 2, 2.886, c - a, 0.284, m)
                tri(
                    g.p(3.41 * s, a, 2.886),
                    g.p(3.41 * s, c, 2.886),
                    g.p(3.41 * s, (a + c) / 2, 2.788),
                    m,
                    g.key,
                )
            g.block(3.332 * s, y + pitch / 2, 1.158, 0.074, 0.073, 1.663, colour)
            g.block(3.338 * s, y + pitch / 2, 2.323, 0.077, pitch, 0.075, colour)
    for j in range(0, n, 2):
        y = (j + 0.5) * pitch - w / 2
        g.block(3.524, y, 0.287, 0.57, 1.95, 0.53, IRON)
        for k in (-0.61, 0, 0.61):
            g.ball(3.541, y + k, 0.864, 0.365, 0.41, 0.34, 5, 7, 4)


def terrace(p):
    # Stone string courses and the dark tidal apron are independent of the water plane.
    p.block(67.03, -144, -5.939, 0.145, 266, 3.85, TIDE)
    for z, h in [(-2.33, 0.219), (-0.692, 0.182), (-0.293, 0.153)]:
        p.block(67.14, -144, z, 0.387, 266, h, TRIM)
    for j in range(26):
        y = -269 + 10 * j
        p.block(67.215, y, -5.967, 0.45, 1.189, 5.66, 212)
        p.block(67.398, y, -0.725, 0.405, 1.389, 0.342, HONEY)
        p.block(67.449, y, -2.367, 0.123, 0.667, 1.66, IRON)
        p.block(67.523, y, -1.758, 0.092, 0.772, 0.549, BRONZE)
        p.block(67.542, y, -1.59, 0.149, 0.458, 0.198, GOLD)
    for y, n, m in [(-111, 18, MALACHITE), (-176, 18, CLARET), (-226, 8, CLARET)]:
        marquee(p.child(61.64, y), n, m)
    for y in [-72, -66, -60, -54, -48, -151, -142, -214, -239]:
        for x in (59.86, 63.17):
            p.lathe(
                x, y, [(0.28, 0.41), (0.37, 0.14), (1.01, 0.107), (1.028, 0.827), (1.105, 0.825)], BRONZE, 10
            )
            p.lathe(x, y, [(1.107, 0.033), (2.56, 0.035), (2.59, 1.253), (3.25, 0.12)], CANVAS, 8)
    for j in range(100):
        y = -241 + 2 * j
        panel(p, 67.032, y, 0.442, 0.94, 0.39, IRON)
        for s in [-0.32, 0, 0.32]:
            panel(p, 67.051, y + s, 0.445, 0.085, 0.39, TRIM)
        p.block(66.777, y + 1, 1.45, 0.478, 0.45, 0.132, HONEY)
    for j in range(25):
        y = -238 + j * 8
        p.block(67.02, y, -0.26, 0.627, 0.407, 0.5, IRON)
        p.block(67.357, y, -0.148, 0.112, 0.358, 0.278, LANTERN)


def octagon(f):
    # Recessed louvres and tapering ribs on the ventilation spire.
    for g in around(f, 8):
        for z, r, dz, dr in [(60, 7.32, 9, 2.47), (69, 4.85, 3, 0.552), (72, 4.29, 14, 3.15)]:
            w = r * 0.343
            v = (r - dr) * 0.343
            for s in (-1, 1):
                for k in (0.43, 1.0):
                    g.rail((-r, s * w * k, z), (-r + dr, s * v * k, z + dz), 0.135 if k < 1 else 0.236, HONEY)
            for i in range(int(dz * 1.9)):
                t = i / (dz * 1.9)
                g.block(
                    -r + dr * t,
                    0,
                    z + dz * t,
                    0.129,
                    2 * (w + (v - w) * t),
                    0.113,
                    TRIM if i % 5 == 0 else 212,
                )
        for s in [-1, 1]:
            g.rail((-9.12, 3.606 * s, 54.79), (-9.12, 0, 61.14), 0.272, TRIM)
            for j in range(6):
                g.block(-9.165, s * (3.578 - j * 0.578), 54.98 + j * 1.012, 0.44, 0.316, 0.491, HONEY)
            ogive(g, -9.211, 1.067 * s, 55.583, 1.64, 1.924, 0.186, HONEY)
        bezel(g, -9.27, 0, 57.984, 0.574, 0.129, TRIM, 12)
        g.disk(-9.24, 0, 57.984, 0.52, IRON, 12)
    for g in around(f, 8, 0, 0.5):
        for j in range(21):
            z = 59.98 + 1.348 * j
            r = 9.624 - (z - 54) * 0.2998 if z < 69 else 5.127 - (z - 69) * 0.231
            g.limb((-r, 0, z), (-r - 0.423, 0, z + 0.66), 0.194, 0.052, TRIM, 5)
        g.rail((-9.71, 0, 60.27), (-5.18, 0, 70.32), 0.29, HONEY)
        g.rail((-5.24, 0, 72.197), (-3.023, 0, 78.857), 0.183, TRIM)
    for z, r in [(68.837, 5.43), (71.784, 4.835), (78.51, 3.317), (84.198, 1.96)]:
        f.lathe(0, 0, [(z, r), (z + 0.33, r), (z + 0.558, r - 0.207)], HONEY, 8, pi / 8)
