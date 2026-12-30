from math import cos, sin, pi, tau, radians, sqrt
from wren import ASH, TRIM, MARBLE, SHADE, GILT, BRONZE

STAND = (
    (0, 0, 0, 0.72, 0.85, 0.10),
    (0.25, 0.02, 0, 0.66, 0.78, 0.12),
    (1.2, 0.06, 0.03, 0.55, 0.64, 0.13),
    (2.1, 0.06, 0.05, 0.48, 0.58, 0.09),
    (2.75, 0, 0.04, 0.46, 0.60, 0.06),
    (3.3, 0, 0, 0.34, 0.44, 0.05),
    (3.85, 0.04, 0, 0.42, 0.52, 0.03),
    (4.25, 0, 0, 0.36, 0.64, 0.03),
    (4.5, -0.02, 0, 0.26, 0.50, 0.02),
    (4.65, 0, 0, 0.15, 0.17, 0),
    (4.95, 0.03, 0, 0.14, 0.15, 0),
)
FLIGHT = (
    (0, -0.45, 0.10, 0.75, 0.60, 0.16),
    (0.35, -0.35, 0.08, 0.72, 0.62, 0.17),
    (1.2, -0.10, 0.04, 0.60, 0.60, 0.15),
    (2.1, 0.05, 0, 0.50, 0.56, 0.11),
) + STAND[4:]
SEAT = (
    (0, 0.85, 0, 0.95, 1.0, 0.07),
    (0.3, 0.85, 0, 0.90, 0.95, 0.09),
    (1.1, 0.75, 0, 0.85, 0.86, 0.10),
    (1.65, 0.62, 0, 0.95, 0.84, 0.08),
    (2.0, 0.40, 0, 1.0, 0.80, 0.06),
    (2.3, 0.12, 0, 0.66, 0.66, 0.05),
    (2.65, 0, 0, 0.42, 0.50, 0.04),
    (3.15, 0.04, 0, 0.44, 0.54, 0.03),
    (3.6, 0, 0, 0.38, 0.64, 0.03),
    (3.85, -0.02, 0, 0.26, 0.50, 0.02),
    (4.0, 0, 0, 0.15, 0.17, 0),
    (4.3, 0.03, 0, 0.14, 0.15, 0),
)


def scaled(s):
    return lambda *p: tuple(s * c for c in p)


def unit(v):
    l = sqrt(sum(c * c for c in v)) or 1
    return tuple(c / l for c in v)


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def skin(f, rows, m):
    n = len(rows[0])
    for a, b in zip(rows, rows[1:]):
        for i in range(n):
            j = (i + 1) % n
            f.face(a[i], a[j], b[j], b[i], m)
    low, top = rows[0], rows[-1]
    for i in range(1, n - 2, 2):
        f.face(low[0], low[i + 2], low[i + 1], low[i], m)
        f.face(top[0], top[i], top[i + 1], top[i + 2], m)


def plinth(f, x, y, hx, hy, cut, profile, m):
    rows = []
    for z, o in profile:
        u, v = hx + o, hy + o
        plan = (
            (u, cut - v),
            (u, v - cut),
            (u - cut, v),
            (cut - u, v),
            (-u, v - cut),
            (-u, cut - v),
            (cut - u, -v),
            (u - cut, -v),
        )
        rows.append([(x + p, y + q, z) for p, q in plan])
    skin(f, rows, m)


def leaf(f, a, b, w, m, normal=(1, 0, 0.15), bend=0):
    d = unit([q - p for p, q in zip(a, b)])
    c = unit(cross(d, normal))
    e = cross(c, d)
    rows = []
    for t, k in ((0, 0.5), (0.35, 1), (0.78, 0.85), (1, 0.12)):
        o = [a[i] + (b[i] - a[i]) * t + c[i] * bend * sin(pi * t) for i in range(3)]
        rows.append(
            [
                tuple(o[i] + k * w * (c[i] * u - e[i] * v * 0.28) for i in range(3))
                for u, v in ((1, 0), (0, 1), (-1, 0), (0, -1))
            ]
        )
    skin(f, rows, m)


def figure(f, s, m, spec, arms, n=16, k=5, turn=0):
    v, seated = scaled(s), spec is SEAT
    rows = []
    for j, (z, x, y, a, b, e) in enumerate(spec):
        row = []
        for i in range(n):
            t = tau * i / n
            r = 1 + e * (cos(k * t + turn + 0.22 * j) + 0.35 * sin((k + 2) * t - 0.3 * j))
            row.append(v(x + a * r * cos(t), y + b * r * sin(t), z))
        rows.append(row)
    skin(f, rows, m)
    sh = 3.72 if seated else 4.36
    h = sh + 0.79
    f.ball(*v(0.05, 0, h, 0.26, 0.23, 0.35), m, 10, 6)
    f.ball(*v(-0.09, 0, h + 0.08, 0.28, 0.27, 0.31), m, 8, 5)
    f.ball(*v(-0.36, 0, h + 0.02, 0.15, 0.16, 0.16), m, 6, 3)
    f.limb(v(0.27, 0, h + 0.08), v(0.33, 0, h - 0.06), 0.03 * s, 0.055 * s, m, 4)
    for side, (elbow, hand) in zip((1, -1), arms):
        f.limb(v(0, side * 0.48, sh), v(*elbow), 0.20 * s, 0.15 * s, m, 6)
        f.limb(v(*elbow), v(*hand), 0.15 * s, 0.09 * s, m, 6)
        f.ball(*v(*elbow, 0.17, 0.17, 0.17), m, 6, 3)
        f.ball(*v(*hand, 0.15, 0.12, 0.13), m, 6, 3)
        f.ball(*v(1.72 if seated else 0.5, side * 0.27, 0.09, 0.32, 0.15, 0.13), m, 6, 3)
        if seated:
            f.limb(v(0.1, side * 0.4, 2.05), v(1.35, side * 0.42, 1.88), 0.42 * s, 0.36 * s, m, 6)
            f.limb(v(1.35, side * 0.42, 1.88), v(1.45, side * 0.4, 0.12), 0.35 * s, 0.24 * s, m, 6)
            f.ball(*v(1.36, side * 0.42, 1.88, 0.38, 0.37, 0.37), m, 6, 3)
    if seated:
        f.block(-0.3 * s, 0, 0, 1.5 * s, 1.9 * s, 1.9 * s, m)


def wing(f, side, s, x, z, m, counts, joints):
    def at(t, dx=0):
        return x + s * (dx - 0.55 * t), side * s * (0.2 + 1.4 * t), z + s * 1.35 * sin(t * pi / 2)

    for i in range(joints):
        f.limb(
            at(i / joints),
            at((i + 1) / joints),
            s * (0.24 - 0.11 * i / joints),
            s * (0.24 - 0.11 * (i + 1) / joints),
            m,
            6,
        )
    for count, length, width, dx in zip(counts, (2.4, 1.5, 0.8), (0.19, 0.17, 0.14), (0, 0.06, 0.11)):
        for i in range(count):
            u = i / (count - 1)
            a, l = radians(-85 + 165 * u**1.25), s * length * (0.62 + 0.38 * u)
            p = at(0.08 + 0.92 * u**0.75, dx)
            q = p[0] - 0.24 * l, p[1] + side * 0.62 * l * cos(a), p[2] + l * sin(a)
            leaf(f, p, q, s * width * (1.25 if joints < 4 else 1), m, bend=side * 0.07 * l)


def eagle(f):
    f.ball(0, 0, 0.75, 0.30, 0.32, 0.60, BRONZE, 8, 5)
    f.ball(0.13, 0, 1.42, 0.22, 0.18, 0.22, BRONZE, 8, 4)
    f.limb((0.28, 0, 1.45), (0.52, 0, 1.32), 0.09, 0.015, BRONZE, 5)
    leaf(f, (-0.1, 0, 0.6), (-0.4, 0, 0.02), 0.26, BRONZE)
    for side in (1, -1):
        f.limb((0, side * 0.15, 0.45), (0.1, side * 0.16, -0.02), 0.13, 0.08, BRONZE, 5)
        wing(f, side, 0.5, -0.1, 0.95, BRONZE, (6, 5, 4), 3)


def queen(f):
    s, v = 1.05, scaled(1.05)
    figure(
        f,
        s,
        MARBLE,
        SEAT,
        (((0.15, 0.95, 2.95), (0.95, 0.98, 2.75)), ((0.15, -0.95, 2.95), (0.95, -0.98, 2.75))),
        24,
        7,
    )
    f.block(*v(-0.8, 0, 0, 0.5, 2.5, 5.2), TRIM)
    f.ball(*v(-0.8, 0, 5.2, 0.24, 0.95, 0.6), MARBLE, 12, 6)
    f.lathe(0.03, 0, [(4.93, 0.20), (5.05, 0.27), (5.28, 0.25), (5.38, 0.05)], MARBLE, 10)
    leaf(f, v(-0.25, 0, 4.75), v(-0.42, 0, 2.9), 0.42, MARBLE)
    for y in (-1.1, 1.1):
        f.block(*v(0.1, y, 0, 1.7, 0.35, 2.5), TRIM)
        f.ball(*v(0.95, y, 2.42, 0.24, 0.22, 0.24), MARBLE, 8, 4)
        f.limb(v(-0.8, y, 5.1), v(-0.8, y, 5.65), 0.16 * s, 0.07 * s, MARBLE, 6)
        f.ball(*v(-0.8, y, 5.75, 0.17, 0.17, 0.2), MARBLE, 6, 4)
    f.limb(v(1.0, -0.98, 2.4), v(0.85, -1.05, 4.5), 0.06, 0.045, MARBLE, 6)
    f.ball(*v(0.85, -1.05, 4.55, 0.13, 0.13, 0.17), MARBLE, 6, 4)
    f.ball(*v(1.0, 0.98, 3.02, 0.22, 0.22, 0.22), MARBLE, 8, 5)
    f.rail(v(1.0, 0.98, 3.2), v(1.0, 0.98, 3.5), 0.07, MARBLE)


def attendants(f, kind):
    v = scaled(0.9)
    rest = ((0.25, 0.95, 3.0), (0.95, 0.85, 2.65)), ((0.25, -0.95, 3.0), (0.95, -0.85, 2.65))
    if kind == 1:
        poses = rest[0], ((0.35, -0.95, 3.05), (1.0, -0.9, 3.0))
    elif kind == 3:
        poses = ((0.35, 0.95, 3.2), (0.75, 0.95, 3.95)), rest[1]
    else:
        poses = ((0.3, 1.0, 3.0), (0.85, 0.7, 2.65)), ((0.35, -1.0, 2.95), (0.85, -1.2, 2.45))
    figure(f, 0.9, MARBLE, SEAT, poses, 24, 7, kind)
    reach = ((0.35, 0.72, 3.6), (0.8, 0.4, 3.3)), ((0.3, -0.8, 3.7), (0.7, -0.85, 4.4))
    fold = ((0.3, 0.75, 3.5), (0.62, 0.2, 3.35)), ((0.3, -0.75, 3.5), (0.62, -0.15, 3.2))
    if kind == 1:
        f.limb(v(1.0, -0.9, 2.75), v(1.05, -0.95, 5.3), 0.10, 0.025, MARBLE, 4)
        f.rail(v(1.0, -1.25, 3.2), v(1.0, -0.55, 3.2), 0.09, MARBLE)
        figure(f.child(0.35, 1.6, 0.25), 0.68, MARBLE, STAND, fold, turn=1)
        figure(f.child(1.0, -1.7, -0.3), 0.45, MARBLE, STAND, reach, turn=2)
    elif kind == 3:
        f.ball(*v(0.75, 0.95, 4.4, 0.09, 0.38, 0.47), MARBLE, 10, 6)
        figure(f.child(0.35, -1.6, -0.25), 0.68, MARBLE, STAND, reach, turn=3)
    else:
        f.ball(*v(0.75, 0.05, 2.6, 0.30, 0.52, 0.32), MARBLE, 8, 5)
        f.ball(*v(0.72, 0.55, 2.85, 0.20, 0.20, 0.23), MARBLE, 8, 5)
        figure(f.child(0.95, 1.6, -0.4), 0.47, MARBLE, STAND, fold, turn=1)
        figure(f.child(0.85, -1.65, 0.45), 0.53, MARBLE, STAND, reach, turn=4)


def winged_victory(f):
    v = scaled(0.8)
    figure(
        f,
        0.8,
        GILT,
        FLIGHT,
        (((0.2, 0.95, 3.7), (0.85, 1.05, 3.5)), ((0.15, -0.95, 5.1), (0.25, -0.85, 5.95))),
        36,
        8,
    )
    for side in (1, -1):
        wing(f, side, 0.8, -0.2, 3.28, GILT, (20, 16, 13), 5)
        leaf(f, v(-0.2, side * 0.3, 2.6), v(-1.65, side * 0.65, 0.75), 0.30, GILT, (0.3, side, 0.2), 0.18)
    ring = [v(0.25, -0.85 + 0.45 * sin(tau * i / 14), 6.4 - 0.45 * cos(tau * i / 14)) for i in range(14)]
    for i, p in enumerate(ring):
        f.limb(p, ring[(i + 1) % 14], 0.06, 0.06, GILT, 5)
        a = tau * i / 14 + (0.75 if i < 7 else -0.75)
        leaf(f, p, (p[0] + 0.06, p[1] + 0.25 * sin(a), p[2] - 0.25 * cos(a)), 0.07, GILT)
    base, tip = v(0.85, 1.05, 3.3), v(0.65, 1.4, 5.5)
    f.limb(base, tip, 0.055, 0.025, GILT, 5)
    for i in range(12):
        t, side = 0.3 + 0.062 * i, 1 if i % 2 else -1
        p = tuple(a + (b - a) * t for a, b in zip(base, tip))
        leaf(f, p, (p[0], p[1] + side * 0.3, p[2] + 0.38), 0.06, GILT)


def victory(f):
    steps = [(0.15, 11.7)]
    for i in range(7):
        r, z = 11.7 - 0.42 * i, 0.41 + 0.2 * i
        steps += [(z, r), (z, r - 0.42 if i < 6 else 0.05)]
    f.lathe(0, 0, steps, ASH, 40)
    base = ((1.5, 0.12), (1.8, 0.12), (1.9, 0), (3.05, 0), (3.15, 0.1), (3.32, 0.1))
    plinth(f, 0, 0, 4.2, 4.2, 1.2, base + ((3.36, 0.04),), MARBLE)
    courses = [(3.3, 0.25), (3.9, 0.25), (4.05, 0.05)]
    for i in range(5):
        z = 4.05 + 1.2 * i
        courses += [(z + 0.06, 0), (z + 1.15, 0), (z + 1.2, -0.035)]
    courses += [
        (10.4, 0),
        (10.55, 0.12),
        (10.9, 0.12),
        (11.0, 0),
        (11.4, 0),
        (11.5, 0.2),
        (11.7, 0.42),
        (11.95, 0.45),
        (12.1, 0.35),
    ]
    plinth(f, 0, 0, 2.0, 2.0, 0.5, courses, MARBLE)
    plinth(
        f,
        0,
        0,
        1.45,
        0.95,
        0.25,
        ((12.0, 0.12), (12.4, 0.12), (12.5, 0), (14.7, 0), (14.85, 0.15), (15.1, 0.22), (15.35, 0.15)),
        MARBLE,
    )
    f.lathe(
        0,
        0,
        [
            (15.3, 1.1),
            (15.5, 1.1),
            (15.6, 0.95),
            (16.4, 0.8),
            (16.55, 0.95),
            (16.75, 1.0),
            (16.9, 0.8),
            (17.15, 0.6),
        ],
        TRIM,
        24,
    )
    for side in range(4):
        g = f.child(0, 0, side * pi / 2)
        plinth(g, 4.6, 0, 1.2, 2.3, 0.3, base + ((3.4, 0.04),), MARBLE)
        arc = [(2.03, -1.35 * cos(pi * i / 8), 8.6 + 1.35 * sin(pi * i / 8)) for i in range(9)]
        for a, b in zip(arc, arc[1:]):
            g.face((2.03, a[1], 3.4), (2.03, b[1], 3.4), b, a, SHADE)
            g.limb(a, b, 0.13, 0.13, TRIM, 6)
        for y in (-1.35, 1.35):
            g.rail((2.03, y, 3.8), (2.03, y, 8.65), 0.22, TRIM)
        d = f.child(0, 0, side * pi / 2 + pi / 4)
        path = [(2.35 + 2.0 * (1 - i / 6) ** 1.7, 0, 3.3 + 3.5 * i / 6) for i in range(7)]
        for i, (a, b) in enumerate(zip(path, path[1:])):
            d.limb(a, b, 0.46 - 0.04 * i, 0.42 - 0.04 * i, MARBLE, 6)
        h = g.child(3.0, 0, 0, 3.36)
        if side:
            attendants(h, side)
        else:
            queen(h)
        if side % 2:
            poses = (
                ((0.3, 0.95, 3.1), (0.9, 0.7, 2.6)),
                ((0.3, -0.95, 3.2), (0.8, -0.85, 3.9))
                if side == 1
                else ((0.3, -0.95, 3.0), (0.9, -0.7, 2.6)),
            )
            figure(g.child(1.3, 0, 0, 12.07), 0.55, GILT, SEAT, poses, 20, 6, side)
        else:
            eagle(g.child(1.95, 0, 0, 12.07))
    f.ball(0, 0, 17.95, 0.95, 0.95, 0.95, GILT, 16, 10)
    winged_victory(f.child(0, 0, 0, 18.8))
