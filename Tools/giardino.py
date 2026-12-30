"""Fountains and carved stonework for the four pools and tazza in the Italian Gardens."""

from math import cos, hypot, pi, sin, sqrt, tau

from mesh import loft
from wren import ASH, MARBLE, SHADE, TRIM

SPRAY, GLINT, MOSS = 27, 28, 209


def cross(a, b):
    v = (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    q = hypot(*v) or 1
    return tuple(c / q for c in v)


def tube(f, pts, radii, m, n=6, side=(0, 1, 0), wide=1):
    rows = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        d = tuple(t - s for s, t in zip(a, b))
        v = cross(d, side)
        u = cross(v, d)
        row = []
        for j in range(n):
            c, s = r * wide * cos(tau * j / n), r * sin(tau * j / n)
            row.append(f.p(*(p[k] + u[k] * c + v[k] * s for k in range(3))))
        rows.append(row)
    loft(rows, m, f.key)


def turned(f, profile, m, lobes=16, div=2, lift=0):
    rows = []
    for z, r, *cut in profile:
        d = cut[0] if cut else 0
        row = []
        for i in range(lobes * div):
            a, q = tau * i / (lobes * div), abs(cos(pi * i / div))
            s = r * (1 - d * (1 - q))
            row.append(f.p(s * cos(a), s * sin(a), z + d * lift * q))
        rows.append(row)
    loft(rows, m, f.key)


def ring(f, x, y, z, a, b, m, n=32, gap=0):
    for i in range(n):
        if gap and i % gap == 0:
            continue
        s, t = tau * i / n, tau * (i + 1) / n
        f.face(
            (x + a * cos(s), y + a * sin(s), z),
            (x + b * cos(s), y + b * sin(s), z),
            (x + b * cos(t), y + b * sin(t), z),
            (x + a * cos(t), y + a * sin(t), z),
            m,
        )


def petal(f, a, path, w, cup, m, skirt=0):
    g, rows, last = f.child(0, 0, a), [], len(path) - 1
    for i, (r, z) in enumerate(path):
        p, q = path[max(0, i - 1)], path[min(last, i + 1)]
        dr, dz = q[0] - p[0], q[1] - p[1]
        l = hypot(dr, dz)
        e = sqrt(max(0.006, 1 - (2 * i / last - 1) ** 2))
        rows.append(
            [
                (r - dz / l * cup * e * h, t * w * e, z + dr / l * cup * e * h)
                for t, h in ((-1, 0), (-0.55, 1), (0, 0.35), (0.55, 1), (1, 0))
            ]
        )
    for p, q in zip(rows, rows[1:]):
        for j in range(4):
            g.face(p[j], q[j], q[j + 1], p[j + 1], m)
        if skirt:
            for j in (0, 4):
                u, v = p[j], q[j]
                g.face(u, v, (v[0], v[1], v[2] - skirt), (u[0], u[1], u[2] - skirt), SHADE)


def spray(f, a, r0, z0, r1, z1, v, w, steps=10, drops=0):
    g = f.child(0, 0, a)

    def at(u):
        return r0 + (r1 - r0) * u, 0, z0 + v * u + (z1 - z0 - v) * u * u

    us = [i / steps for i in range(steps + 1)]
    tube(g, [at(u) for u in us], [w * (0.65 + 0.6 * u) for u in us], SPRAY, 3)
    for i in range(drops):
        x, y, z = at(0.58 + 0.3 * i)
        g.ball(x, (i - 0.5) * 0.07, z + 0.035, w * 1.5, w * 1.5, w * 2, SPRAY, 4, 2)


def scroll(f, a, r, z, k, w, m):
    pts, radii = [], []
    for i in range(13):
        u = i / 12
        t, q = pi + (1 - u) * 3 * pi, k * (0.04 + 0.16 * u)
        pts.append((r + 0.42 * k + q * cos(t), 0, z + q * sin(t)))
        radii.append(k * (0.024 + 0.014 * u))
    for i in range(13):
        u = i / 12
        t, q = u * 3 * pi, k * (0.14 - 0.11 * u)
        pts.append((r + q * cos(t), 0, z + 0.68 * k + q * sin(t)))
        radii.append(k * (0.036 - 0.015 * u))
    tube(f.child(0, 0, a), pts, radii, m, 8, (0, 1, 0), w)


def tablet(f, x, y, z, w, h, d, b, m):
    o = [(x, y + s * w / 2, z + t * h) for s, t in ((-1, 0), (1, 0), (1, 1), (-1, 1))]
    n = [
        (x - d, y + s * (w / 2 - b), z + (b if t == 0 else h - b)) for s, t in ((-1, 0), (1, 0), (1, 1), (-1, 1))
    ]
    for i in range(4):
        j = (i + 1) % 4
        f.face(o[i], o[j], n[j], n[i], SHADE)
    f.face(*n, m)


def scallop(f, x, y, z, r, m):
    rows = []
    for s, d in ((0.08, 0.14), (0.35, 0.3), (0.7, 0.25), (1, 0.12), (1, 0)):
        row = []
        for i in range(29):
            q, a = abs(cos(pi * i / 4)), pi * (-0.08 + 1.16 * i / 28)
            p = r * s * (0.93 + 0.07 * q)
            row.append((x - r * d * (0.6 + 0.4 * q), y + p * cos(a), z + p * sin(a)))
        rows.append(row)
    for a, b in zip(rows, rows[1:]):
        for i in range(28):
            f.face(a[i], b[i], b[i + 1], a[i + 1], m)
    f.ball(x - r * 0.12, y, z, r * 0.13, r * 0.2, r * 0.13, m, 8, 4)


def vase(f, k, m=ASH):
    profile = (
        (0, 0.2),
        (0.05, 0.2),
        (0.08, 0.15),
        (0.14, 0.085),
        (0.2, 0.08),
        (0.24, 0.13),
        (0.28, 0.1),
        (0.32, 0.2, 0.08),
        (0.42, 0.34, 0.12),
        (0.54, 0.41, 0.12),
        (0.62, 0.425),
        (0.66, 0.4),
        (0.84, 0.36, 0.08),
        (0.98, 0.34, 0.08),
        (1.08, 0.4),
        (1.14, 0.5),
        (1.18, 0.51),
        (1.2, 0.47),
        (1.15, 0.4),
        (1.02, 0.27),
    )
    turned(f, [(p[0] * k, p[1] * k, *p[2:]) for p in profile], m, 14)
    for s in (-1, 1):
        g = f.child(0, 0, s * pi / 2)
        head = ((0.32, 0.92), (0.42, 0.93), (0.5, 0.86), (0.55, 0.76))
        tube(g, [(x * k, 0, z * k) for x, z in head], [r * k for r in (0.07, 0.085, 0.06, 0.035)], m)
        for e in (-1, 1):
            pts = []
            for i in range(10):
                u = i / 9
                t, q = pi * (0.65 - 2.5 * u), 0.1 - 0.065 * u
                pts.append(((0.41 + q * cos(t)) * k, e * (0.075 + 0.07 * u) * k, (0.88 + q * sin(t)) * k))
            tube(g, pts, [k * (0.034 - 0.0025 * i) for i in range(10)], m, 4)
        g = f.child(0, 0, 0 if s > 0 else pi)
        pts = []
        for i in range(7):
            u = i / 3 - 1
            pts.append((0.405 * k * cos(u * 1.12), 0.405 * k * sin(u * 1.12), k * (0.74 + 0.13 * u * u)))
        tube(g, pts, [k * (0.022 + 0.018 * (1 - abs(i / 3 - 1))) for i in range(7)], m, 4, (0, 0, 1))


def urn(f):
    for z, w, h, m in (
        (0, 0.92, 0.1, ASH),
        (0.1, 0.8, 0.07, TRIM),
        (0.17, 0.62, 0.28, ASH),
        (0.45, 0.74, 0.05, TRIM),
        (0.5, 0.66, 0.05, ASH),
    ):
        f.block(0, 0, z, w, w, h, m)
    for i in range(4):
        tablet(f.child(0, 0, i * pi / 2), -0.31, 0, 0.2, 0.52, 0.22, 0.025, 0.035, TRIM)
    vase(f.child(0, 0, 0, 0.55), 1)


def rosette(f, r):
    k = r / 2.6
    f.lathe(0, 0, [(0.025, r * 0.56), (0.05, r * 0.6), (0.08, r * 0.58), (0.09, r * 0.5)], MOSS, 48)
    for i in range(12):
        a = tau * i / 12
        back = [(r * (0.36 + 0.33 * j / 4), 0.085 + 0.02 * j / 4) for j in range(5)]
        petal(f, a + pi / 12, back, r * 0.07, 0.025 * k, MOSS)
        path = [(r * (0.17 + 0.49 * j / 8), k * (0.23 - 0.11 * j / 8 + 0.06 * (j / 8) ** 4)) for j in range(9)]
        petal(f, a, path, r * 0.108, 0.055 * k, MARBLE, 0.055 * k)
    for i in range(8):
        path = [(r * (0.1 + 0.3 * j / 8), k * (0.38 - 0.13 * (j / 8) ** 2)) for j in range(9)]
        a = tau * (i + 0.5) / 8
        petal(f, a, path, r * 0.088, 0.055 * k, MARBLE, 0.07 * k)
    boss = ((0.09, 0.4), (0.34, 0.38), (0.42, 0.34, 0.1), (0.52, 0.25, 0.14), (0.58, 0.12, 0.1), (0.62, 0.05))
    turned(f, [(p[0] * k, p[1] * k, *p[2:]) for p in boss], MARBLE, 12)
    for i in range(16):
        a = tau * i / 16
        f.ball(0.37 * k * cos(a), 0.37 * k * sin(a), 0.42 * k, 0.04 * k, 0.04 * k, 0.04 * k, TRIM, 4, 2)
    jet = ((0.6, 0.024), (0.9, 0.028), (1.2, 0.036), (1.5, 0.048), (1.7, 0.055), (1.83, 0.035), (1.92, 0.008))
    tube(f, [(0, 0, z * k) for z, _ in jet], [w * k for _, w in jet], SPRAY)
    for i in range(6):
        spray(f, tau * i / 6 + 0.2, 0.02 * k, 1.74 * k, 0.2 * k, 1.05 * k, 0.42 * k, 0.014 * k, 5)
    for i in range(8):
        a, q = tau * i / 8, r * 0.84
        spray(f, a, 0.28 * k, 0.48 * k, q, 0.025, 2.35 * k, 0.017 * k, 10, 2)
        ring(f, q * cos(a), q * sin(a), 0.018, 0.075 * k, 0.12 * k, GLINT, 10)
    for q, gap in ((0.73, 5), (0.91, 4), (0.985, 7)):
        ring(f, 0, 0, 0.012, r * (q - 0.012), r * q, GLINT, 32, gap)


def dolphin(f, a):
    g = f.child(0, 0, a)
    body = (
        (1.29, 0.99, 0.035),
        (1.21, 1.0, 0.075),
        (1.1, 1.04, 0.14),
        (0.96, 1.08, 0.17),
        (0.81, 1.15, 0.17),
        (0.7, 1.28, 0.15),
        (0.63, 1.45, 0.12),
        (0.64, 1.61, 0.09),
        (0.73, 1.75, 0.065),
        (0.86, 1.82, 0.05),
        (0.98, 1.79, 0.035),
    )
    tube(g, [(x, 0, z) for x, z, _ in body], [r for _, _, r in body], MARBLE, 10)
    g.face((1.0, 0, 1.23), (0.86, 0, 1.31), (0.9, 0, 1.47), (1.02, 0, 1.38), MARBLE)
    for s in (-1, 1):
        g.ball(1.1, s * 0.12, 1.09, 0.03, 0.025, 0.03, SHADE, 6, 4)
        g.face(
            (0.97, s * 0.15, 1.06), (0.9, s * 0.38, 1.16), (0.76, s * 0.36, 1.3), (0.8, s * 0.14, 1.18), MARBLE
        )
        g.face((0.96, 0, 1.79), (1.0, s * 0.2, 1.93), (1.14, s * 0.24, 1.87), (1.05, s * 0.03, 1.77), MARBLE)
    spray(g, 0, 1.29, 0.99, 1.58, 0.86, 0.05, 0.02, 5)


def plinth(f):
    for z, w, h, m in (
        (0, 1.6, 0.2, ASH),
        (0.2, 1.46, 0.1, TRIM),
        (0.3, 1.2, 0.9, ASH),
        (1.2, 1.36, 0.08, TRIM),
        (1.28, 1.54, 0.1, ASH),
        (1.38, 1.3, 0.08, TRIM),
    ):
        f.block(0, 0, z, w, w, h, m)
    for i in range(4):
        g = f.child(0, 0, i * pi / 2)
        tablet(g, -0.6, 0, 0.36, 0.86, 0.72, 0.035, 0.05, TRIM)
        scallop(g, -0.63, 0, 0.6, 0.31, MARBLE)
        for j in range(7):
            g.block(-0.64, (j - 3) * 0.17, 1.12, 0.08, 0.08, 0.08, TRIM)
        scroll(f, pi / 4 + i * pi / 2, 0.8, 0.43, 0.55, 3.2, TRIM)
    vase(f.child(0, 0, 0, 1.46), 0.8, MARBLE)


def tazza(f):
    f.block(0, 0, 0, 1.1, 14.2, 0.14, ASH)
    baluster = (
        (0.28, 0.1),
        (0.34, 0.1),
        (0.37, 0.06),
        (0.47, 0.105),
        (0.55, 0.1),
        (0.72, 0.05),
        (0.77, 0.075),
        (0.81, 0.06),
        (0.9, 0.095),
    )
    for s in (-1, 1):
        plinth(f.child(0, s * 7.7))
        f.block(0, s * 5.075, 0.14, 0.52, 3.95, 0.14, TRIM)
        f.block(0, s * 5.075, 0.9, 0.38, 3.95, 0.06, TRIM)
        f.block(0, s * 5.075, 0.96, 0.54, 3.95, 0.12, ASH)
        for i in range(13):
            f.lathe(0, s * 5.075 + (i - 6) * 0.295, baluster, ASH, 12)
        p = f.child(0, s * 2.75)
        for z, w, h, m in ((0.14, 0.84, 0.16, ASH), (0.3, 0.7, 0.66, ASH), (0.96, 0.82, 0.15, TRIM)):
            p.block(0, 0, z, w, w, h, m)
        for a in (0, pi):
            tablet(p.child(0, 0, a), -0.35, 0, 0.36, 0.54, 0.54, 0.03, 0.04, TRIM)
            scallop(p.child(0, 0, a), -0.375, 0, 0.54, 0.2, MARBLE)
        cone = (
            (1.11, 0.24),
            (1.17, 0.24),
            (1.2, 0.12),
            (1.26, 0.1),
            (1.32, 0.2, 0.15),
            (1.44, 0.23, 0.15),
            (1.6, 0.14, 0.12),
            (1.7, 0.03),
        )
        turned(p, cone, MARBLE, 10, 4)
    c = f.child(-0.9, 0)
    c.lathe(0, 0, [(0, 2.4), (0.14, 2.4), (0.17, 2.36), (0.17, 2.15), (0.3, 2.15), (0.33, 2.1)], ASH, 48)
    basin = (
        (0.33, 1.1),
        (0.42, 1.28),
        (0.5, 1.52, 0.07),
        (0.66, 1.81, 0.07),
        (0.79, 1.91, 0.04),
        (0.83, 1.97),
        (0.93, 2.0),
        (0.96, 1.94),
        (0.94, 1.8),
        (0.72, 1.72),
        (0.66, 0.5),
    )
    turned(c, basin, TRIM, 32, 4)
    for i in range(40):
        a = tau * i / 40
        c.ball(2 * cos(a), 2 * sin(a), 0.88, 0.035, 0.05, 0.035, MARBLE, 4, 2)
    ring(c, 0, 0, 0.84, 0.5, 1.77, GLINT, 48)
    for q in (0.95, 1.3, 1.6):
        ring(c, 0, 0, 0.852, q, q + 0.025, SPRAY, 40, 5)
    core = (
        (0.66, 0.74),
        (0.96, 0.74),
        (1.01, 0.63),
        (1.1, 0.5),
        (1.35, 0.37, 0.12),
        (1.72, 0.31, 0.12),
        (1.86, 0.38),
        (1.93, 0.47),
        (2.0, 0.47),
        (2.07, 0.34),
    )
    turned(c, core, MARBLE, 16, 4)
    for i in range(4):
        dolphin(c, i * pi / 2)
        scroll(c, pi / 4 + i * pi / 2, 0.5, 1.12, 1, 3.6, TRIM)
    bowl = (
        (2.02, 0.32),
        (2.06, 0.55, 0.05),
        (2.13, 0.85, 0.1),
        (2.24, 1.14, 0.13),
        (2.38, 1.37, 0.14),
        (2.49, 1.48, 0.14),
        (2.55, 1.51, 0.14),
        (2.56, 1.45, 0.14),
        (2.45, 1.31, 0.11),
        (2.34, 1.06, 0.08),
        (2.28, 0.7, 0.05),
        (2.26, 0.3),
    )
    turned(c, bowl, MARBLE, 20, 6, 0.6)
    for i in range(16):
        a = tau * i / 16
        leaf = ((0.36, 1.98), (0.5, 2.0), (0.66, 2.03), (0.81, 2.07), (0.92, 2.1), (0.98, 2.07), (0.97, 2.02))
        petal(c, a, leaf, 0.13, -0.035, TRIM)
        foot = ((0.75, 0.8), (0.73, 0.93), (0.66, 1.05), (0.62, 1.15), (0.66, 1.22), (0.72, 1.2))
        petal(c, a, foot, 0.12, -0.03, TRIM)
    ring(c, 0, 0, 2.45, 0.24, 1.24, GLINT, 40)
    finial = (
        (2.26, 0.3),
        (2.5, 0.25),
        (2.55, 0.35),
        (2.61, 0.35),
        (2.65, 0.2),
        (2.72, 0.14),
        (2.79, 0.24, 0.16),
        (2.88, 0.27, 0.16),
        (3.0, 0.2, 0.12),
        (3.08, 0.05),
    )
    turned(c, finial, MARBLE, 12, 4)
    tube(c, [(0, 0, 3.06), (0, 0, 3.14), (0, 0, 3.2)], [0.02, 0.03, 0.006], SPRAY)
    for i in range(8):
        spray(c, tau * (i + 0.5) / 8, 0.12, 3.03, 0.95, 2.46, 0.8, 0.013, 9, 1)
    for i in range(20):
        spray(c, tau * i / 20, 1.5, 2.62, 1.68, 0.85, 0, 0.016, 7, 1)
