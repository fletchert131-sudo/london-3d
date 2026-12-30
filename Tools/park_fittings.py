"""Cast lanterns, tub planting and double-sided projecting shop signs."""

from math import cos, hypot, pi, sin, sqrt, tau

from bank_forms import BLACK, GOLD
from lettering import letters
from wren import IRON

SIDES = ((1, 0), (0, 1), (-1, 0), (0, -1))


def at(k, d, t, z):
    c, s = SIDES[k]
    return c * d - s * t, s * d + c * t, z


def skirt(f, z, r, top, s, m):
    for k in range(4):
        f.face(at(k, r, -r, z), at(k, r, r, z), at(k, s, s, top), at(k, s, -s, top), m)


def lamp(f, park=False):
    b = (4.6 if park else 5.8) - 1.05
    for z, w, h in ((0, 0.48, 0.12), (0.12, 0.42, 0.07), (0.19, 0.33, 0.62), (0.81, 0.42, 0.06)):
        f.block(0, 0, z, w, w, h, BLACK)
    for k in range(4):
        f.rail(at(k, 0.165, 0.165, 0.19), at(k, 0.165, 0.165, 0.81), 0.034, BLACK)
        f.face(
            at(k, 0.168, -0.105, 0.27),
            at(k, 0.168, 0.105, 0.27),
            at(k, 0.168, 0.105, 0.73),
            at(k, 0.168, -0.105, 0.73),
            IRON,
        )
        f.face(
            at(k, 0.172, 0, 0.42),
            at(k, 0.172, 0.036, 0.5),
            at(k, 0.172, 0, 0.58),
            at(k, 0.172, -0.036, 0.5),
            GOLD,
        )
    f.lathe(0, 0, ((0.87, 0.17), (0.95, 0.15), (1.02, 0.105), (1.1, 0.125), (1.16, 0.085)), BLACK, 8, pi / 8)
    ring = [(cos(i * tau / 20), sin(i * tau / 20), 0.8 if i % 2 else 1) for i in range(20)]
    for i in range(20):
        (c, s, q), (u, v, w) = ring[i], ring[(i + 1) % 20]
        q, w = q * 0.086, w * 0.086
        f.face(
            (c * q, s * q, 1.15),
            (u * w, v * w, 1.15),
            (u * w * 0.62, v * w * 0.62, b - 0.21),
            (c * q * 0.62, s * q * 0.62, b - 0.21),
            BLACK,
        )
    f.lathe(
        0,
        0,
        ((b - 0.22, 0.055), (b - 0.18, 0.09), (b - 0.14, 0.06), (b - 0.05, 0.075), (b, 0.14)),
        BLACK,
        8,
        pi / 8,
    )
    f.lathe(0, 0, ((b - 0.255, 0.066), (b - 0.23, 0.066)), GOLD, 8, pi / 8)
    f.rail((0, -0.3, b - 0.34), (0, 0.3, b - 0.34), 0.028, BLACK)
    f.block(0, 0, b, 0.34, 0.34, 0.05, BLACK)
    skirt(f, b + 0.05, 0.15, b + 0.55, 0.25, 123)
    for k in range(4):
        f.rail(at(k, 0.15, 0.15, b + 0.04), at(k, 0.25, 0.25, b + 0.56), 0.022, BLACK)
        f.face(
            at(k, 0.155, -0.008, b + 0.05),
            at(k, 0.155, 0.008, b + 0.05),
            at(k, 0.255, 0.008, b + 0.55),
            at(k, 0.255, -0.008, b + 0.55),
            BLACK,
        )
        f.face(
            at(k, 0.223, -0.215, b + 0.39),
            at(k, 0.223, 0.215, b + 0.39),
            at(k, 0.227, 0.22, b + 0.41),
            at(k, 0.227, -0.22, b + 0.41),
            BLACK,
        )
        f.face(
            at(k, 0.284, -0.27, b + 0.563),
            at(k, 0.284, 0.27, b + 0.563),
            at(k, 0.284, 0.27, b + 0.577),
            at(k, 0.284, -0.27, b + 0.577),
            GOLD,
        )
    f.block(0, 0, b + 0.55, 0.56, 0.56, 0.04, BLACK)
    skirt(f, b + 0.59, 0.29, b + 0.77, 0.11, BLACK)
    f.block(0, 0, b + 0.77, 0.24, 0.24, 0.06, BLACK)
    skirt(f, b + 0.83, 0.1, b + 0.91, 0.035, BLACK)
    f.lathe(0, 0, ((b + 0.9, 0.025), (b + 0.945, 0.044), (b + 0.98, 0.018), (b + 1.05, 0.003)), GOLD, 6)


def leaf(f, x, y, z, a, e, w, h, lift, m):
    r, c, s = sqrt(1 - e * e), cos(a), sin(a)
    n, v = (c * r, s * r, e), (-c * e, -s * e, r)
    f.face(
        (x - v[0] * h, y - v[1] * h, z - v[2] * h),
        (x - s * w, y + c * w, z),
        (x + v[0] * h + n[0] * lift, y + v[1] * h + n[1] * lift, z + v[2] * h + n[2] * lift),
        (x + s * w, y - c * w, z),
        m,
    )


def planter(f, flowers=True):
    f.block(0, 0, 0.05, 0.68, 0.68, 0.53, BLACK)
    f.face((-0.33, -0.33, 0.59), (0.33, -0.33, 0.59), (0.33, 0.33, 0.59), (-0.33, 0.33, 0.59), 47)
    for k in range(4):
        f.block(*at(k, 0.34, 0.34, 0), 0.08, 0.08, 0.67, BLACK)
        for z, h in ((0.07, 0.06), (0.55, 0.08)):
            f.block(*at(k, 0.345, 0, z), 0.04, 0.61, h, BLACK, k * pi / 2)
        a = [at(k, 0.342, t, z) for t, z in ((-0.25, 0.16), (0.25, 0.16), (0.25, 0.52), (-0.25, 0.52))]
        b = [at(k, 0.366, t, z) for t, z in ((-0.18, 0.23), (0.18, 0.23), (0.18, 0.45), (-0.18, 0.45))]
        f.face(*b, BLACK)
        for i in range(4):
            j = (i + 1) % 4
            f.face(a[i], a[j], b[j], b[i], BLACK)
    f.limb((0, 0, 0.57), (0.015, 0, 1.24), 0.034, 0.025, 69, 5)
    f.ball(0, 0, 1.56, 0.38, 0.38, 0.38, 42, 10, 6)
    for i in range(60):
        e, a = 1 - (2 * i + 1) / 60, i * 2.39996
        r = 0.386 * sqrt(1 - e * e)
        leaf(f, r * cos(a), r * sin(a), 1.56 + 0.386 * e, a, e, 0.045, 0.062, 0.025, (48, 42, 48, 49)[i % 4])
    for i in range(24):
        a = i * 2.39996
        r = (0.1 + 0.2 * sqrt((i + 0.5) / 24)) * (1 + 0.12 * abs(sin(2 * a)))
        leaf(f, r * cos(a), r * sin(a), 0.655 + 0.025 * (i % 3), a, 0.6, 0.065, 0.07, 0.02, (48, 42, 49)[i % 3])
    if flowers:
        for i in range(13):
            a = i * tau / 13
            r = (0.27 if i % 2 else 0.19) * (1 + 0.14 * abs(sin(2 * a)))
            x, y, z, m = r * cos(a), r * sin(a), 0.73 + 0.035 * (i % 3), 43 if i % 3 else 45
            leaf(f, x, y, z + 0.034, a, 0.98, 0.035, 0.035, 0.008, m)
            for j in range(5):
                q = a + j * tau / 5
                leaf(f, x + 0.038 * cos(q), y + 0.038 * sin(q), z, q, 0.4, 0.032, 0.036, 0.012, m)


def ribbon(f, points, w, m):
    for (x, z), (u, v) in zip(points, points[1:]):
        l = hypot(u - x, v - z)
        p, q = (z - v) * w / l, (u - x) * w / l
        f.face((x - p, 0, z - q), (u - p, 0, v - q), (u + p, 0, v + q), (x + p, 0, z + q), m)
        f.face((x, -w, z), (u, -w, v), (u, w, v), (x, w, z), m)


def scroll(x, z, r, s, start, turn, n):
    return [
        (
            x + (r + (s - r) * i / n) * cos(start + turn * i / n),
            z + (r + (s - r) * i / n) * sin(start + turn * i / n),
        )
        for i in range(n + 1)
    ]


def hanging(f, label=None, side=1):
    f.block(-0.012, 0, -0.18, 0.024, 0.07, 0.56, IRON)
    f.rail((0, 0, 0.3), (-0.8, 0, 0.3), 0.024, IRON)
    ribbon(f, [(-0.25 + 0.23 * cos(i * pi / 12), -0.12 + 0.41 * sin(i * pi / 12)) for i in range(7)], 0.01, IRON)
    ribbon(f, scroll(-0.16, 0.13, 0.088, 0.018, pi / 4, 2.9 * pi, 11), 0.008, IRON)
    ribbon(f, scroll(-0.8, 0.345, 0.045, 0.012, -pi / 2, -2 * pi, 7), 0.008, GOLD)
    for x in (-0.6, -0.4):
        f.rail((x, 0, 0.3), (x, 0, 0.16), 0.014, IRON)
    unit = [(cos((i + 0.5) * tau / 20), sin((i + 0.5) * tau / 20)) for i in range(20)]

    def oval(i, k, y):
        c, s = unit[i % 20]
        return -0.5 + 0.25 * k * c, y, -0.1 + 0.29 * k * s

    for i in range(20):
        f.face(oval(i, 1, -0.025), oval(i + 1, 1, -0.025), oval(i + 1, 1, 0.025), oval(i, 1, 0.025), BLACK)
    for q in (-1, 1):
        y = q * 0.025
        for i in range(9):
            f.face(oval(i, 1, y), oval(i + 1, 1, y), oval(18 - i, 1, y), oval(19 - i, 1, y), BLACK)
        for r, s, u, v in ((1, 0.91, 0.025, 0.034), (0.85, 0.825, 0.029, 0.029)):
            for i in range(20):
                f.face(oval(i, r, q * u), oval(i + 1, r, q * u), oval(i + 1, s, q * v), oval(i, s, q * v), GOLD)
        if label:
            g = f.child(-0.5, 0, -q * pi / 2)
            letters(
                g,
                label,
                -0.036,
                0,
                -0.195,
                (0.15, 0.26, 0.32)[min(len(label), 3) - 1],
                0.19,
                GOLD,
                False,
                0.09,
                True,
            )
        else:
            y = q * 0.032
            f.face((-0.5, y, -0.22), (-0.43, y, -0.1), (-0.5, y, 0.02), (-0.57, y, -0.1), GOLD)
