"""Admiralty Arch, the two park arches and Gilbert Scott's canopy."""

from math import sin, cos, pi, tau, hypot, atan2
from shapely.geometry.polygon import orient
from bank_forms import Frame
from wren import ASH, TRIM, SHADE, LEAD, GILT, BRONZE, MARBLE, order, cornice, block, figure
from horse import sash
from lettering import letters
from fleet import rect
from mesh import prism, pieces
from buckingham import axis, fret


def bays(p, h, seed, step=4.16, high=4.48, base=1.47, skip=None):
    points = list(orient(p.simplify(0.47)).exterior.coords)
    for a, b in zip(points, points[1:]):
        w = hypot(a[0] - b[0], a[1] - b[1])
        if w < 3.14:
            continue
        f = Frame((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, atan2(b[0] - a[0], a[1] - b[1]), key=seed)
        if skip and skip(f):
            continue
        for z, d, t, m in [
            (0.36, 0.34, 0.52, SHADE),
            (high + 0.48, 0.42, 0.28, TRIM),
            (h - 1.32, 0.51, 0.26, TRIM),
            (h - 0.61, 0.16, 0.71, ASH),
            (h + 0.08, 0.22, 0.124, TRIM),
        ]:
            block(f, 0.06, 0, z, w, d, t, m)
        n = max(1, int(w / step))
        for j in range(n):
            g = f.child(0, ((j + 0.5) / n - 0.5) * w, key=seed + j * 37)
            for l in range(int((h - base - 0.5) / high) + 1):
                z = base + l * high
                if z + 1.94 >= h - 1.41:
                    continue
                ht = min(2.78, h - 1.45 - z)
                block(g, 0.06, 0, z - 0.11, 1.96, 0.248, ht + 0.23, TRIM)
                block(g, -0.178, 0, z, 1.62, 0.081, ht, 120)
                block(g, -0.236, 0, z, 0.076, 0.079, ht, TRIM)
                block(g, -0.234, 0, z + ht * 0.55, 1.69, 0.08, 0.076, TRIM)
                block(g, 0.05, 0, z - 0.245, 2.14, 0.453, 0.172, TRIM)


def vault(f, w, depth, openings, top, m):
    lo = -w / 2
    for centre, r, z in openings:
        hi = centre - r
        f.block(depth / 2, (hi + lo) / 2, 0.09, depth, hi - lo, top - 0.09, m)
        lo = centre + r

        def v(x, i, t):
            a = i * pi / 28
            return x, centre + r * cos(a), top if t else z + r * sin(a)

        for i in range(28):
            for x in [0, depth]:
                f.face(v(x, i, 0), v(x, i + 1, 0), v(x, i + 1, 1), v(x, i, 1), m)
            f.face(v(0, i, 0), v(0, i + 1, 0), v(depth, i + 1, 0), v(depth, i, 0), SHADE)
        for x, a in [(0, 0), (depth, pi)]:
            g = f.child(x, centre, a)
            g.arch(-0.42, 0, z, r, 0.47, 0.53, TRIM, 23)
            for s in [-1, 1]:
                for j in range(round(z / 0.54)):
                    n = round(z / 0.54)
                    g.block(
                        -0.096, s * (r + 0.37), j * z / n, 0.322, 0.72, z / n - 0.021, ASH if j % 4 else TRIM
                    )
                g.block(-0.1, s * (r + 0.38), z - 0.139, 0.72, 0.95, 0.28, TRIM)
                g.block(-0.08, s * (r + 0.43), 0.184, 0.79, 0.931, 0.64, SHADE)
    f.block(depth / 2, (w / 2 + lo) / 2, 0.09, depth, w / 2 - lo, top - 0.09, m)


def admiralty(shape):
    f = axis.child(986.35, 0, key=59234)
    for b in pieces(shape.difference(rect(f, 3.84, 0, 52, 32.8))):
        if b.area < 28:
            continue
        prism(b, 0, 25.61, ASH, 59234, LEAD)
        bays(b, 25.61, 59239, 3.8, 4.14)
    vault(
        f,
        34.4,
        10.41,
        [
            (-14.67, 1.325, 4.12),
            (-8.47, 3.12, 6.86),
            (0, 3.7, 7.12),
            (8.47, 3.12, 6.86),
            (14.67, 1.325, 4.12),
        ],
        11.63,
        ASH,
    )
    f.block(5.2, 0, 11.628, 10.41, 34.4, 13.07, ASH)
    for side in [0, 1]:
        a = f.child(10.411 * side, 0, side * pi)
        for row in range(-6, 7):
            u = row * 2.64
            bend = (-1 if not side else 1) * u * u / 106
            g = a.child(min(0, bend), u, -u / 53 if not side else 0, key=59235 + row)
            if not side:
                g.block(0.42, 0, 11.58, 1.17 + abs(bend) * 1.72, 2.76, 13.1, ASH)
            t = g.child(-0.32 - abs(bend) * 0.87 if not side else 0, 0)
            cornice(t, -0.18, 0, 19.86, 2.71, 1.09, True)
            block(t, 0.02, 0, 20.94, 2.71, 0.49, 1.91, TRIM)
            block(t, 0.02, 0, 22.81, 2.77, 0.72, 0.41, ASH)
            block(t, 0.01, 0, 24.11, 2.75, 0.58, 0.48, TRIM)
            for z, h in [(12.6, 2.57), (16.63, 2.39), (23.33, 0.64)]:
                if h < 1:
                    block(t, -0.15, 0, z, 1.76, 0.129, h, SHADE)
                else:
                    sash(t, 0, z, 1.47, h, 1 if z < 14 else 0)
        for y in (-12.43, -4.62, 4.62, 12.43):
            g = a.child(-0.41, y)
            order(g, 0, 0, 1.29, 10.09, 0.489, 14, True)
            g.block(0, 0, 0.146, 1.29, 1.33, 1.29, TRIM)
        text = "ANNO DECIMO EDWARDI SEPTIMI REGIS VICTORIAE REGINAE CIVES GRATISSIMI"
        for j, ch in enumerate(text):
            if ch == " ":
                continue
            y = -0.475 * (j - (len(text) - 1) / 2)
            letters(
                a, ch, -0.65 if side else -1.457 - y * y / 52.42, y, 21.51, 0.407, 0.719, BRONZE, serif=True
            )
        for s in [-1, 1]:
            g = a.child(0, s * 14.68)
            g.block(0, 0, 6.39, 1.87, 3.28, 0.41, TRIM)
            figure(g.child(-0.79, 0, 0, 6.79), 3.758, MARBLE)
    fret(f.child(1.4, 0), 7.23, 5.21, True)
    for j in range(-7, 8):
        f.block(5.1, 2.29 * j, 24.63, 10.77, 2.38, 0.31, LEAD)
    for j in range(-2, 3):
        f.block(5.12, 6 * j, 24.84, 1.8, 3.4, 1.14, LEAD)


def park_arch(f, marble):
    w, d, h = (18.34, 9.15, 13.64) if marble else (22.06, 16.38, 18.48)
    v = [(-6.32, 1.465, 5.4), (0, 2.71, 6.68), (6.32, 1.465, 5.4)] if marble else [(0, 4.61, 8.646)]
    m = MARBLE if marble else ASH
    vault(f, w, d, v, h, m)
    for a in [f, f.child(d, 0, pi)]:
        for z, t in [(h - 3.14, 0.98), (h - 0.82, 0.86)]:
            cornice(a, -0.12, 0, z, w, t, True)
        for s in [-1, 1]:
            for y in [3.86, 8.42] if marble else [6.34, 9.42]:
                order(a, -0.486, y * s, 1.22, h - 4.37, 0.478 if marble else 0.693, 12, True)
                a.block(-0.47, y * s, 0.18, 1.88, 1.73, 1.13, TRIM)
            for j in range(3):
                g = a.child(-0.242, s * (6.64 if marble else 8) + j * 0.5 - 0.5)
                figure(g.child(0, 0, 0, 8.05 if marble else 9.02), 1.52 if marble else 3.4, TRIM)
        for j in range(13):
            block(
                a, 0.01, (j - 6) * w / 13, h - 1.93, w / 13 - 0.113, 0.18, 0.91, SHADE if not marble else ASH
            )
    if marble:
        for y, r, z in v:
            fret(f.child(0.98, y), 2 * r - 0.03, z - 0.3, True)
    else:
        f.block(d / 2, 0, h, 10.82, 9.4, 0.83, BRONZE)
        for y in [-3.28, -1.09, 1.09, 3.28]:
            g = f.child(7.11, y, pi, h + 0.74)
            g.ball(0, 0, 2, 1.69, 0.59, 0.891, BRONZE)
            g.limb((0.88, 0, 2.12), (1.43, 0, 3.67), 0.557, 0.38, BRONZE)
            g.ball(1.76, 0, 3.57, 0.634, 0.303, 0.312, BRONZE)
            for s in [-1, 1]:
                for t in [-1, 1]:
                    g.limb((t * 0.89, s * 0.39, 2), (t * 1.26, s * 0.4, 0.09), 0.218, 0.099, BRONZE)
                g.limb((1.33, 0.174 * s, 3.79), (1.29, 0.23 * s, 4.17), 0.096, 0.03, BRONZE)
        u = f.child(11.02, 0, 0, h + 1.41)
        figure(u, 5.4, BRONZE)
        u.block(0, 0, -0.74, 3.2, 3.9, 1.8, BRONZE)
        for s in [-1, 1]:
            for j in range(11):
                u.limb(
                    (0, s * 0.5, 3.91), (1.9, s * (2.2 + 0.215 * j), 4.14 + 0.34 * j), 0.261, 0.074, BRONZE
                )
            u.rail((0, 0, 3.78), (-1.64, 2 * s, 5.23), 0.23, BRONZE)


def albert_memorial():
    f = Frame(-6468.2, -842.6, pi / 2 + 0.16, key=58340)
    for i in range(11):
        d = 32 - 1.08 * i
        f.block(0, 0, i * 0.251, d, d, 0.262, TRIM if i % 2 else ASH)
    for s in (-1, 1):
        for t in (-1, 1):
            g = f.child(s * 11.5, t * 11.5)
            g.block(0, 0, 1.42, 4.85, 4.85, 2.71, ASH)
            for j in (-1, 0, 1):
                figure(g.child(j, j * 0.41, 0, 4.1), 3.21 - 0.63 * abs(j), MARBLE)
    for z, r, h, m in [
        (2.75, 8.1, 2, ASH),
        (4.74, 8.42, 0.58, TRIM),
        (5.31, 7.6, 3.6, BRONZE),
        (8.87, 8, 0.57, GILT),
    ]:
        f.block(0, 0, z, 2 * r, 2 * r, h, m)
    figure(f.child(-1, 0, 0, 9.43), 6.51, GILT)
    for i in range(4):
        g = f.child(0, 0, i * pi / 2)
        for j in range(-9, 10):
            figure(g.child(-7.63, j * 0.765, 0, 5.35), 2.14 + 0.3 * cos(j), TRIM)
        u = g.child(-6.92, -6.92)
        for a in range(6):
            order(u, 0.76 * cos(a * tau / 6), 0.76 * sin(a * tau / 6), 9.33, 12.9, 0.34, 10)
        u.lathe(0, 0, [(21.51, 1.6), (26, 1.29), (27, 1.53), (34, 0.061)], LEAD, 8)
        u.lathe(0, 0, [(32, 0.58), (35.75, 0.02)], GILT, 8)
        g.gable(-7.62, 0, 22.01, 7.19, 8.52, 2.56, LEAD)
        for s in [-1, 1]:
            g.rail((-7.8, s * 7.51, 21.86), (-7.8, 0, 30.91), 0.36, GILT)
            g.rail((-7.8, s * 7.24, 21.42), (-7.8, 0, 29.92), 0.24, TRIM)
        g.arch(-7.59, 0, 17.13, 5.76, 0.68, 1.41, GILT, 19)
        for j in range(8):
            figure(g.child(-7.46, (j - 3.5) * 1.43, 0, 22.17), 2.64, TRIM)
    f.lathe(0, 0, [(22, 8.31), (31, 5.41), (32, 5.6), (37, 4.13), (48, 0.81), (50, 0.13)], LEAD, 8)
    for j in range(8):
        g = f.child(0, 0, j * pi / 4)
        g.rail((-6.52, 0, 28), (-0.15, 0, 50.64), 0.215, GILT)
        g.lathe(-4.38, 0, [(30, 0.72), (34, 0.73), (40, 0.03)], GILT, 6)
    f.block(0, 0, 49.72, 0.33, 0.33, 4.13, GILT)
    f.block(0, 0, 52, 0.32, 2.72, 0.31, GILT)
