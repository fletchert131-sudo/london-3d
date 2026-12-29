# Design contribution, Claude Opus 5.6
from math import atan2, cos, pi, sin, sqrt, tau

from bank_forms import ENAMEL, LANTERN, Frame
from mesh import loft
from wren import BRONZE, GILT, IRON, SHADE, TRIM, bezel

GREEN, DEEP, GOLD, RED, BLUE = 218, 213, 217, 219, 215
STONE, PALE, GLASS = 212, 198, 207
LENGTH = 250.317
SPANS = (28.9, 31.85, 35.05, 36.6, 35.05, 31.85, 28.9)
PIER = 3.35
SPRING, RISE = -4.5, 3.25
HUB = 70


def foil(f, x, y, z, r, m, n=16, d=0.1):
    """Pierced quatrefoil: a cusped front plate with its inner return."""
    pts = []
    for i in range(n + 1):
        a = tau * i / n
        q = r * (0.48 + 0.34 * abs(cos(2 * a)))
        pts.append((cos(a), sin(a), q))
    for (c, s, q), (e, t, w) in zip(pts, pts[1:]):
        f.face(
            (x, y + q * c, z + q * s),
            (x, y + w * e, z + w * t),
            (x, y + r * e, z + r * t),
            (x, y + r * c, z + r * s),
            m,
        )
        f.face(
            (x, y + q * c, z + q * s),
            (x, y + w * e, z + w * t),
            (x + d, y + w * e, z + w * t),
            (x + d, y + q * c, z + q * s),
            m,
        )


def shield(f, x, y, z, k):
    outline = [
        (-0.42, 0.5),
        (0.42, 0.5),
        (0.42, -0.05),
        (0.25, -0.38),
        (0, -0.58),
        (-0.25, -0.38),
        (-0.42, -0.05),
    ]
    for g, a, b, m in [(1.2, 0, 0.16, GOLD), (1, -0.06, 0.02, 196)]:
        loft(
            [[f.p(x + u, y + k * g * p, z + k * g * q) for p, q in outline] for u in (a, b)],
            m,
            f.key,
        )
    f.block(x - 0.08, y, z + 0.24 * k, 0.06, 0.8 * k, 0.22 * k, BLUE)
    f.block(x - 0.09, y, z - 0.46 * k, 0.05, 0.1 * k, 0.68 * k, GOLD)
    f.block(x - 0.09, y, z - 0.08 * k, 0.05, 0.76 * k, 0.1 * k, GOLD)


def lantern(f, x, y, z, k=1.0):
    f.lathe(x, y, [(z - 0.16 * k, 0.05), (z, 0.17 * k)], GOLD, 6)
    f.lathe(x, y, [(z, 0.15 * k), (z + 0.5 * k, 0.29 * k), (z + 0.58 * k, 0.27 * k)], LANTERN, 6)
    f.lathe(
        x,
        y,
        [
            (z + 0.57 * k, 0.35 * k),
            (z + 0.65 * k, 0.33 * k),
            (z + 0.83 * k, 0.13 * k),
            (z + 0.94 * k, 0.1 * k),
        ],
        GREEN,
        6,
    )
    f.lathe(x, y, [(z + 0.93 * k, 0.05), (z + 1.02 * k, 0.09 * k), (z + 1.25 * k, 0.01)], GOLD, 5)
    for j in range(6):
        c, s = cos(j * tau / 6), sin(j * tau / 6)
        f.rail(
            (x + 0.16 * k * c, y + 0.16 * k * s, z),
            (x + 0.3 * k * c, y + 0.3 * k * s, z + 0.58 * k),
            0.03,
            GREEN,
        )


def lamp(f, x, y):
    f.block(x, y, 0.12, 0.92, 0.92, 1.44, STONE)
    f.block(x, y, 1.56, 0.74, 0.74, 0.14, GREEN)
    f.lathe(
        x,
        y,
        [
            (1.7, 0.33),
            (1.86, 0.33),
            (1.98, 0.22),
            (2.5, 0.2),
            (2.62, 0.28),
            (2.74, 0.14),
            (3.9, 0.09),
            (4.02, 0.17),
            (4.14, 0.08),
            (4.95, 0.06),
        ],
        GREEN,
        8,
    )
    for z, r in [(2.02, 0.25), (2.78, 0.19), (3.86, 0.15)]:
        f.lathe(x, y, [(z, r), (z + 0.07, r)], GOLD, 8)
    for s in (-1, 1):
        f.limb((x, y, 3.72), (x, y + s * 0.42, 3.78), 0.055, 0.045, GREEN, 5)
        f.limb((x, y + s * 0.42, 3.78), (x, y + s * 0.64, 4.12), 0.045, 0.04, GOLD, 5)
        lantern(f, x, y + s * 0.64, 4.24)
    lantern(f, x, y, 5.0, 1.15)


def layout():
    u = -LENGTH / 2 + 1.1
    arches, piers = [], []
    for i, w in enumerate(SPANS):
        arches.append((u + w / 2, w / 2))
        u += w
        if i < 6:
            piers.append(u + PIER / 2)
            u += PIER
    return arches, piers


def facade(f, arches, piers):
    # Continuous cornice, gilt fillet and handrail.
    for x, z, d, h, m in [
        (0.02, -0.56, 0.3, 0.16, GREEN),
        (-0.09, -0.27, 0.42, 0.13, GREEN),
        (-0.15, -0.14, 0.52, 0.11, GREEN),
        (0.0, -0.03, 0.34, 0.16, GREEN),
        (0.2, 0.12, 0.34, 0.31, GREEN),
        (0.2, 1.16, 0.26, 0.1, GREEN),
        (0.2, 1.26, 0.42, 0.11, GREEN),
        (-0.02, 0.27, 0.07, 0.05, GOLD),
    ]:
        f.block(x, 0, z, d, LENGTH, h, m)
    ends = [-LENGTH / 2 + 0.6, LENGTH / 2 - 0.6]
    posts = piers + ends
    count = 312
    for i in range(count):
        y = LENGTH * ((i + 0.5) / count - 0.5)
        if min(abs(y - p) for p in posts) < 1.35:
            continue
        foil(f, 0.13, y, 0.795, 0.365, GREEN)
        f.block(0.2, y + 0.401, 0.42, 0.13, 0.065, 0.75, GREEN)
        f.block(-0.13, y, -0.4, 0.2, 0.3, 0.14, GOLD)

    for c, half in arches:
        n = 24
        rows = []
        for i in range(n + 1):
            a = pi * i / n
            rows.append(
                (
                    c + half * cos(a),
                    SPRING + RISE * sin(a),
                    c + (half + 0.5) * cos(a),
                    SPRING + (RISE + 0.55) * sin(a),
                )
            )
        for (y, z, v, w), (p, q, r, s) in zip(rows, rows[1:]):
            f.face((-0.1, y, z), (-0.1, p, q), (-0.1, r, s), (-0.1, v, w), GREEN)
            f.face((-0.1, y, z), (-0.1, p, q), (0.55, p, q), (0.55, y, z), GREEN)
            f.face((-0.1, v, w), (-0.1, r, s), (0.32, r, s), (0.32, v, w), GREEN)
            f.face((0.32, v, w), (0.32, r, s), (0.32, r, -0.4), (0.32, v, -0.4), DEEP)
            f.rail((-0.12, v, w - 0.05), (-0.12, r, s - 0.05), 0.09, GREEN)

        def top(t):
            return SPRING + (RISE + 0.55) * sqrt(max(0, 1 - (t / (half + 0.5)) ** 2))

        for s in (-1, 1):
            t = half - 1.25
            shield(f, 0.02, c + s * t, (top(t) - 0.56) / 2 + 0.12, 1.12)
            f.block(0.08, c + s * (half - 0.22), -3.1, 0.2, 0.16, 2.55, GREEN)
            f.block(
                0.08, c + s * (half - 2.0), top(half - 2) - 0.1, 0.18, 0.09, -0.46 - top(half - 2), GREEN
            )
            t = half - 2.08
            for _ in range(7):
                r = 0.44 * (-0.56 - top(t - 0.45))
                if r < 0.13:
                    break
                t -= r
                foil(f, 0.08, c + s * t, -0.58 - r, r, GREEN, 16, 0.2)
                f.ball(0.1, c + s * t, -0.58 - r, 0.07, 0.17 * r, 0.17 * r, GOLD, 6, 4)
                t -= r + 0.06

    for y in posts:
        # Pointed hexagonal granite shafts, moulded at springing and parapet.
        f.lathe(
            -0.28,
            y,
            [
                (-4.9, 1.66),
                (-4.55, 1.62),
                (-4.3, 1.38),
                (-1.0, 1.32),
                (-0.88, 1.47),
                (-0.68, 1.47),
                (-0.56, 1.32),
                (0.92, 1.3),
                (1.05, 1.5),
                (1.3, 1.53),
                (1.46, 1.3),
            ],
            STONE,
            6,
            0,
        )
        f.lathe(-0.28, y, [(-2.72, 1.4), (-2.6, 1.43), (-2.48, 1.4)], TRIM, 6, 0)
        lamp(f, 0.58, y)


def bridge():
    b = Frame(-2588, -1011.7, atan2(-12.6, 250), key=2720)
    arches, piers = layout()
    b.block(0, 0, -0.35, LENGTH, 25.64, 0.47, SHADE)
    for s in (-1, 1):
        facade(b.child(0, s * 12.82, -s * pi / 2), arches, piers)

    for x in piers:
        rows = []
        for z, w, e, p in [
            (-8.2, 2.5, 13.7, 17.0),
            (-5.75, 2.2, 13.4, 16.2),
            (-5.5, 2.05, 13.2, 15.9),
            (-4.7, 1.72, 12.9, 14.8),
        ]:
            rows.append(
                [b.p(x + u, v, z) for u, v in [(w, e), (0, p), (-w, e), (-w, -e), (0, -p), (w, -e)]]
            )
        loft(rows, PALE, b.key)
        b.block(x, 0, -4.72, PIER, 24.8, 4.36, STONE)
        for s in (-1, 1):
            b.block(x + s * 1.72, 0, -4.7, 0.22, 24.6, 0.26, TRIM)

    # Seven inner ribs and cross girders give the wide soffit its depth.
    for c, half in arches:
        n = 14
        for i in range(n):
            a, d = pi * i / n, pi * (i + 1) / n
            x, z = c + half * cos(a), SPRING + RISE * sin(a)
            u, w = c + half * cos(d), SPRING + RISE * sin(d)
            for j in range(-3, 4):
                y = j * 3.1
                b.face((x, y, z), (u, y, w), (u, y, w + 0.55), (x, y, z + 0.55), GREEN)
                b.face((x, y - 0.17, z), (x, y + 0.17, z), (u, y + 0.17, w), (u, y - 0.17, w), GREEN)
            if i:
                b.rail((x, -12.2, z + 0.3), (x, 12.2, z + 0.3), 0.16, GREEN)
                for y in (-9.3, -3.1, 3.1, 9.3):
                    if z < -1.7:
                        b.rail((x, y, z + 0.3), (x, y, -0.36), 0.14, GREEN)


def at(x, r, a):
    return (x, r * sin(a), HUB - r * cos(a))


def capsule(f, a):
    _, y, z = at(0, 62, a)
    f.ball(0, y, z, 3.9, 1.96, 1.96, GLASS, 14, 8)
    for s in (-1, 1):
        bezel(f, s * 1.35, y, z, 1.93, 0.15, ENAMEL, 14)
        f.rail(at(s * 1.35, 60.1, a), at(s * 3, 60, a), 0.24, ENAMEL)
    # Slender longitudinal glazing ribs, following the ellipsoid.
    for j in range(4):
        t = tau * (j + 0.5) / 4
        last = None
        for i in range(8):
            v = -1.4 + 2.8 * i / 7
            q = (3.94 * sin(v), y + 2.0 * cos(v) * cos(t), z + 2.0 * cos(v) * sin(t))
            if last:
                f.rail(last, q, 0.055, ENAMEL)
            last = q
    f.block(0, y, z - 1.72, 4.1, 1.35, 0.13, ENAMEL)


def wheel(f):
    n = 64
    for i in range(n):
        a, b = tau * i / n, tau * (i + 1) / n
        m = (a + b) / 2
        for s in (-1, 1):
            f.limb(at(s * 3, 60, a), at(s * 3, 60, b), 0.29, 0.29, 220, 7)
            f.rail(at(s * 3, 60, a), at(0, 55.6, m), 0.21, ENAMEL)
            f.rail(at(s * 3, 60, b), at(0, 55.6, m), 0.21, ENAMEL)
        f.limb(at(0, 55.6, m - tau / n), at(0, 55.6, m), 0.32, 0.32, 220, 7)
        f.rail(at(-3, 60, a), at(3, 60, a), 0.22, ENAMEL)
        f.rail(at(-3, 60, a), at(3, 60, b), 0.13, ENAMEL)
        s = -1 if i % 2 else 1
        f.rail(at(s * 3.6, 1.95, m), at(0, 55.6, m), 0.075, 206)
        if i % 4 == 0:
            f.rail(at(-s * 2.2, 1.9, m + 1.35), at(0, 55.6, m), 0.075, 206)
    for i in range(32):
        capsule(f, tau * (i + 0.5) / 32)

    # Spindle, bearings, cable flanges and bolted hub cap.
    for x, u, r, s, m in [
        (-5.6, -4.7, 0.7, 1.3, ENAMEL),
        (-4.7, -4.1, 1.75, 1.75, ENAMEL),
        (-4.1, -3.2, 2.2, 2.2, ENAMEL),
        (-3.2, 3.2, 1.45, 1.45, ENAMEL),
        (3.2, 4.1, 2.2, 2.2, ENAMEL),
        (4.1, 5.2, 1.7, 1.45, 206),
        (5.2, 10.4, 1.3, 1.15, ENAMEL),
        (7.0, 9.2, 1.75, 1.75, ENAMEL),
        (10.4, 10.9, 1.4, 1.0, ENAMEL),
    ]:
        f.limb((x, 0, HUB), (u, 0, HUB), r, s, m, 24)
    for i in range(16):
        a = tau * i / 16
        for x in (-4.16, 4.16):
            f.block(x, 1.98 * sin(a), HUB - 1.98 * cos(a) - 0.09, 0.18, 0.18, 0.18, IRON)


def supports(f):
    for s in (-1, 1):
        foot, knee, head = (22, s * 10.5, 1.9), (15.6, s * 5.9, 35), (8.2, s * 0.75, HUB - 0.9)
        f.limb(foot, knee, 0.75, 1.4, ENAMEL, 18)
        f.limb(knee, head, 1.4, 0.82, ENAMEL, 18)
        f.block(22, s * 10.5, -0.4, 6.4, 5.2, 1.3, PALE)
        f.block(22, s * 10.5, 0.9, 4.6, 3.7, 0.65, STONE)
        f.block(22, s * 10.5, 1.55, 3.1, 2.7, 0.2, ENAMEL)
        f.limb((22, s * 10.5, 1.72), (21.85, s * 10.4, 2.5), 1.12, 0.82, ENAMEL, 18)
        for i in range(10):
            a = tau * i / 10
            f.lathe(22 + 1.28 * cos(a), s * 10.5 + 1.15 * sin(a), [(1.74, 0.1), (1.98, 0.1)], IRON, 6)
        # Paired backstays fan from the outboard bearing to one anchor.
        for j in (0.35, 1.0):
            f.limb((10.2, s * j, HUB + 0.5), (43, s * j * 2.6, 1.3), 0.13, 0.13, 206, 7)
            f.limb((41.2, s * j * 2.55, 5.1), (43, s * j * 2.6, 1.3), 0.25, 0.32, ENAMEL, 8)
    f.block(43.3, 0, -0.4, 4.6, 8.2, 1.7, PALE)
    f.block(43.3, 0, 1.3, 3.2, 6.6, 0.2, ENAMEL)


def deck(f, x, u, half, tip, z, h, m):
    plan = [
        (x, -half),
        (x, half),
        ((x + u) / 2, half + tip),
        (u, half),
        (u, -half),
        ((x + u) / 2, -half - tip),
    ]
    loft([[f.p(p, q, w) for p, q in plan] for w in (z, z + h)], m, f.key)


def guard(f, x, half, z):
    n = int(half / 1.1)
    for i in range(n + 1):
        f.block(x, half * (2 * i / n - 1), z, 0.07, 0.07, 1.12, ENAMEL)
    f.face((x, -half, z + 0.12), (x, half, z + 0.12), (x, half, z + 0.98), (x, -half, z + 0.98), GLASS)
    f.block(x, 0, z + 1.1, 0.12, 2 * half, 0.07, 206)


def boarding(f):
    deck(f, -8, 7, 20, 5, 5.0, 0.32, ENAMEL)
    deck(f, -7.7, 6.7, 19.7, 4.8, 5.32, 0.16, STONE)
    deck(f, -27, -7.6, 26, 7, 3.0, 0.36, ENAMEL)
    deck(f, -26.7, -7.9, 25.7, 6.8, 3.36, 0.12, 204)
    guard(f, -7.6, 19.4, 5.48)
    guard(f, -26.5, 25.2, 3.48)
    for s in (-1, 1):
        for y in (6.5, 18.5):
            for x in (-6.3, 5.3):
                f.limb((x, s * y, -0.3), (x, s * y, 5.02), 0.34, 0.27, ENAMEL, 10)
            f.rail((-6.3, s * y, 4.75), (5.3, s * y, 4.75), 0.4, ENAMEL)
            # Tapered cantilever ribs, propped back to river piles.
            f.limb((-17, s * y, -8), (-17, s * y, 2.9), 0.55, 0.45, STONE, 10)
            f.limb((-17, s * y, -1.4), (-25.8, s * y, 2.85), 0.36, 0.17, ENAMEL, 8)
            f.limb((-17, s * y, -1.4), (-8.6, s * y, 2.85), 0.36, 0.2, ENAMEL, 8)
            f.rail((-26.6, s * y, 2.86), (-7.8, s * y, 2.86), 0.38, ENAMEL)
        # Braced restraint towers each side of the passing capsules.
        for x in (-5.7, 5.7):
            for y in (19.0, 23.5):
                f.limb((x, s * y, -0.3), (x, s * y, 14.4), 0.3, 0.24, ENAMEL, 9)
            for z in (5.9, 10.1, 14.2):
                f.rail((x, s * 18.8, z), (x, s * 23.7, z), 0.3, ENAMEL)
            for z in (5.9, 10.1):
                f.rail((x, s * 19, z), (x, s * 23.5, z + 4.1), 0.17, ENAMEL)
                f.rail((x, s * 23.5, z), (x, s * 19, z + 4.1), 0.17, ENAMEL)
            # Curved guide beams carry red lighting and the rim drive motors.
            e = x * 0.86
            for i in range(7):
                a, b = s * (0.25 + i * 0.03), s * (0.28 + i * 0.03)
                f.rail(at(e, 60.1, a), at(e, 60.1, b), 0.5, ENAMEL)
                f.rail(at(e, 59.2, a), at(e, 59.2, b), 0.62, RED)
                f.rail(at(e, 60.1, a), at(e, 58.4, a), 0.16, ENAMEL)
                f.rail(at(e, 58.4, a), at(e, 58.4, b), 0.12, RED)
            f.rail((x, s * 21.2, 14.2), at(e, 60.1, s * 0.36), 0.3, ENAMEL)
        for i in range(9):
            f.ball(-7.95, s * (2 + i * 2.1), 5.16, 0.09, 0.16, 0.1, LANTERN, 6, 4)
        # Handrails follow the landside stair.
        for z, w, m in [(1.05, 0.09, 206), (0.55, 0.05, 206), (-0.16, 0.3, ENAMEL)]:
            f.rail((6.8, s * 2.75, 5.48 + z), (15.2, s * 2.75, 0.22 + z), w, m)
        for i in range(8):
            t = i / 7
            f.block(6.8 + 8.4 * t, s * 2.75, 5.48 - 5.26 * t, 0.07, 0.07, 1.05, ENAMEL)
    for i in range(25):
        f.block(7.0 + i * 0.335, 0, 5.12 - i * 0.21, 0.37, 5.3, 0.17, STONE)
        f.block(6.85 + i * 0.335, 0, 5.292 - i * 0.21, 0.04, 5.2, 0.015, BRONZE)
    f.block(-7.98, 0, 5.36, 0.06, 39, 0.05, GILT)


def draw():
    bridge()
    eye = Frame(-2442, -735, 0.169, key=2721)
    wheel(eye)
    supports(eye)
    boarding(eye)
