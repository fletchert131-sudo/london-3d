from math import atan2, cos, sin, pi, hypot, tau
from mesh import loft
from bank_forms import ROOF, SLATE
from wren import ASH, TRIM, BRICK, LEAD, SHADE, IRON, BRONZE, GILT, OAK, figure


def light(f, x, y, z, r, h, m=TRIM, n=7, w=0.24, d=0.38, door=0):
    s, q = z + h, x - 0.07
    f.face((q, y - r, z), (q, y - r, s), (q, y + r, s), (q, y + r, z), OAK if door else 120)
    for i in range(3):
        a, b = i * pi / 6.2, (i + 1) * pi / 6.2
        u, v, p, t = r * cos(a), r * cos(b), s + r * sin(a), s + r * sin(b)
        f.face((q, y - u, p), (q, y - v, t), (q, y + v, t), (q, y + u, p), 120)
    f.arch(x - d, y, s, r, w, d, m, n)
    for e in (-1, 1):
        f.block(x - d / 2, y + e * (r + w / 2), z, d, w, h, m)
    f.block(x - d / 2 - 0.08, y, z - 0.2, d + 0.16, 2 * (r + w), 0.2, m)
    f.block(x - 0.1, y, z, 0.1, 0.09, h + r * 0.95, IRON if door else m)
    f.block(x - 0.1, y, s - 0.05, 0.1, 2 * r, 0.1, m)


def sash(f, x, y, z, w, h, m):
    q = x - 0.06
    f.face((q, y - w / 2, z), (q, y - w / 2, z + h), (q, y + w / 2, z + h), (q, y + w / 2, z), 120)
    for e in (-1, 1):
        f.block(x - 0.15, y + e * (w / 2 + 0.12), z, 0.3, 0.24, h, m)
        f.block(x - 0.1, y + e * w / 6, z, 0.08, 0.07, h, BRONZE)
    f.block(x - 0.22, y, z - 0.25, 0.44, w + 0.6, 0.25, m)
    f.block(x - 0.22, y, z + h, 0.44, w + 0.6, 0.35, m)
    f.block(x - 0.1, y, z + h * 0.6, 0.08, w, 0.1, BRONZE)


def faces(f, x, y, l, w):
    for i in range(4):
        a, h = i * pi / 2, (w if i % 2 else l) / 2
        yield i, f.child(x - h * cos(a), y - h * sin(a), a), (l if i % 2 else w)


def roof(f, x, y, z, l, w, rise, hip=0, t=0.2, m=ROOF, glaze=0):
    a, b, c, d, u, top = x - l / 2, x + l / 2, y - w / 2, y + w / 2, w / 2 - hip, z + rise
    A, B, C, D = (a, c, z), (b, c, z), (b, d, z), (a, d, z)
    P, Q, R, S = (x - t, y - u, top), (x + t, y - u, top), (x + t, y + u, top), (x - t, y + u, top)
    for row in ((A, P, S, D), (C, R, Q, B), (A, B, Q, P), (C, D, S, R), (P, Q, R, S)):
        f.face(*row, m)
    f.block(x, y, top, 2 * t + 0.16, 2 * u + 0.16, 0.2, LEAD)
    for i in range(glaze):
        for e in (-1, 1):
            p, q = [y + e * (-u + 2 * u * (i + k) / glaze) for k in (0.06, 0.94)]
            g, h = [(x + e * (l / 2 + (t - l / 2) * k), z + rise * k + 0.08) for k in (0.3, 0.86)]
            f.face(
                (g[0], q, g[1]), (h[0], q, h[1]), (h[0], p, h[1]), (g[0], p, g[1]), 120
            ) if e > 0 else f.face((g[0], q, g[1]), (h[0], q, h[1]), (h[0], p, h[1]), (g[0], p, g[1]), 120)
            f.rail((g[0], p, g[1]), (h[0], p, h[1]), 0.13, LEAD)


def beast(f, x, y, z, k=1, m=ASH):
    for a, c, r, s, t in (
        (0.25, 0.45, 0.6, 0.33, 0.45),
        (-0.2, 0.85, 0.32, 0.3, 0.52),
        (-0.42, 1.36, 0.3, 0.25, 0.28),
        (-0.7, 1.28, 0.2, 0.13, 0.12),
    ):
        f.ball(x + a * k, y, z + c * k, r * k, s * k, t * k, m, 7, 4)
    for e in (-0.2, 0.2):
        f.limb((x - 0.35 * k, y + e * k, z + 0.9 * k), (x - 0.55 * k, y + e * k, z), 0.13 * k, 0.1 * k, m, 5)
    f.limb(
        (x + 0.75 * k, y, z + 0.2 * k), (x + 0.95 * k, y + 0.2 * k, z + 0.95 * k), 0.08 * k, 0.04 * k, m, 5
    )


def snake(f, x, y, z, h, r):
    pts = [(x + r * cos(i * 0.72), y + r * sin(i * 0.72), z + h * i / 26) for i in range(27)]
    for i in range(26):
        f.limb(pts[i], pts[i + 1], 0.1 - 0.002 * (26 - i), 0.1 - 0.002 * (25 - i), SHADE, 5)
    f.ball(*pts[-1], 0.2, 0.14, 0.1, SHADE, 6, 4)


def strings(f, w, rows):
    for z, d, h, m in rows:
        f.block(-d / 2, 0, z, d, w, h, m)


def elevation(f, w, n):
    b = w / n
    strings(
        f,
        w,
        [
            (z, 0.05, 0.2, SHADE if i % 2 else SLATE)
            for i, z in enumerate((3.6, 5, 6.4, 7.8, 10.7, 12, 13.3, 14.7, 16.6, 17.9))
        ],
    )
    strings(
        f,
        w,
        (
            (0.18, 0.45, 0.5, SHADE),
            (2.7, 0.32, 0.35, TRIM),
            (9.1, 0.4, 0.4, TRIM),
            (15.4, 0.34, 0.35, TRIM),
            (19.55, 0.7, 0.45, TRIM),
            (20, 1, 0.3, SHADE),
            (20.3, 0.75, 0.8, ASH),
        ),
    )
    for i in range(n + 1):
        y = -w / 2 + i * b
        f.block(-0.3, y, 0.18, 0.6, 0.85, 20.9, ASH)
        for z in (3.6, 6.4, 10.7, 13.3, 16.6):
            f.block(-0.32, y, z, 0.64, 0.9, 0.24, SHADE)
        f.block(-0.36, y, 21, 0.9, 1.1, 0.25, TRIM)
        if i % 2:
            beast(f, -0.25, y, 21.25, 0.9)
    for i in range(n):
        y = -w / 2 + (i + 0.5) * b
        for e in (-1, 1):
            f.block(-0.05, y + e * b * 0.2, 1, 0.1, b * 0.3, 1.3, 120)
            light(f, 0, y + e * b * 0.2, 4, b * 0.16, 3.3)
            light(f, 0, y + e * b * 0.2, 10.4, b * 0.155, 3.2)
        for e in (-1, 0, 1):
            light(f, 0, y + e * b * 0.24, 16.7, b * 0.083, 1.5, ASH, 5, 0.16, 0.25)
        f.ball(-0.12, y, 8.55, 0.16, 0.34, 0.34, SHADE, 8, 4)
        f.ball(-0.12, y, 14.9, 0.16, 0.3, 0.3, TRIM, 8, 4)
    for i in range(int(w / 0.85)):
        f.block(-0.28, -w / 2 + 0.42 + i * 0.85, 19.05, 0.56, 0.34, 0.5, ASH)


def tower(f, y):
    t = f.child(5, y)
    t.block(0, 0, 0.18, 10, 10, 20.4, ASH)
    t.block(0, 0, 20.5, 9.4, 9.4, 24.7, ASH)
    for i, g, w in faces(t, 0, 0, 10, 10):
        if i == 0:
            strings(g, 10, [(z, 0.05, 0.22, SHADE) for z in (3.4, 4.8, 6.2, 7.6, 11, 12.5, 14, 15.5)])
            for e in (-1.7, 1.7):
                light(g, 0, e, 4, 1, 3.4)
                light(g, 0, e, 11.4, 1, 4)
        strings(
            g,
            10,
            ((2.7, 0.35, 0.4, TRIM), (9.4, 0.4, 0.5, TRIM), (18.4, 0.4, 0.4, SHADE), (20, 0.55, 0.7, TRIM)),
        )
        h = g.child(0.3, 0)
        strings(h, 9.4, [(z, 0.05, 0.24, SHADE if z % 4 else SLATE) for z in range(22, 44, 2)])
        strings(h, 9.4, ((35, 0.4, 0.6, TRIM), (44.1, 0.7, 0.5, TRIM), (44.6, 1, 0.6, SHADE)))
        for e in (-1.6, 1.6):
            light(h, 0, e, 23.4, 0.95, 9, TRIM, 9, 0.32, 0.55)
            h.block(-0.18, e, 28.2, 0.3, 1.9, 0.5, ASH)
        for e in (-2.5, 0, 2.5):
            light(h, 0, e, 37, 0.85, 4.5, TRIM, 7, 0.3, 0.6)
        for k in range(9):
            h.block(-0.3, k - 4, 43.5, 0.6, 0.4, 0.6, ASH)
        h.gable(-0.4, 0, 45.2, 2.1, 3.6, 0.9, ASH)
        h.ball(-0.42, 0, 46.4, 0.15, 0.6, 0.6, SHADE, 8, 4)
    for a in (-4.7, 4.7):
        for b in (-4.7, 4.7):
            t.lathe(
                a,
                b,
                [
                    (0.18, 1.15),
                    (20, 1.1),
                    (20.4, 1.3),
                    (21, 0.98),
                    (44.4, 0.95),
                    (45, 1.3),
                    (48, 1),
                    (48.3, 1.2),
                    (53, 0.06),
                ],
                ASH,
                8,
                pi / 8,
            )
            for z in (6, 12, 26, 31, 39):
                t.lathe(a, b, [(z, 1.2), (z + 0.35, 1.2)], SHADE, 8, pi / 8)
            t.ball(a, b, 53, 0.22, 0.22, 0.3, TRIM, 6, 4)
    t.lathe(0, 0, [(45, 3.9), (50, 3.8), (50.2, 4.3), (50.7, 4.3)], ASH, 8, pi / 8)
    t.lathe(0, 0, [(50.7, 3.9), (54.4, 2), (58.3, 0.15)], ROOF, 8, pi / 8)
    t.lathe(0, 0, [(54.2, 2.25), (54.5, 2.1)], TRIM, 8, pi / 8)
    t.lathe(0, 0, [(58, 0.3), (58.5, 0.35), (60, 0.03)], GILT, 6)
    for i in range(8):
        a = i * tau / 8
        light(t.child(-3.53 * cos(a), -3.53 * sin(a), a), 0, 0, 46.2, 0.7, 2.5, TRIM, 5, 0.2, 0.3)


def natural(f):
    f.block(7.25, 0, 0.18, 5.5, 15, 15.02, ASH)
    f.block(5.3, 0, 15.2, 9.4, 15, 11.8, ASH)
    for i in range(14):
        x = -6.3 + 0.45 * i
        f.block((x + 4.5) / 2, 0, 0.18, 4.5 - x, 14.9, 0.173 * (i + 1), TRIM if i % 2 else ASH)
    for i in range(14):
        a, b = pi - pi * i / 14, pi - pi * (i + 1) / 14
        p, q = (0.6, 6.4 * cos(a), 7.8 + 6.4 * sin(a)), (0.6, 6.4 * cos(b), 7.8 + 6.4 * sin(b))
        f.face(p, (0.6, p[1], 15.2), (0.6, q[1], 15.2), q, ASH)
    for k in range(5):
        r, x = 6.3 - 0.55 * k, 0.25 + 0.75 * k
        f.arch(x, 0, 7.8, r, 0.55, 1.3, (TRIM, SHADE, ASH, SLATE, TRIM)[k], 25)
        for e in (-1, 1):
            f.block(x + 0.75, e * (r + 0.1 + 7.5) / 2, 2.6, 0.76, 7.4 - r, 5.2, ASH if k % 2 else SHADE)
            f.lathe(
                x + 0.2,
                e * (r + 0.27),
                [(2.6, 0.36), (3, 0.24), (7.2, 0.23), (7.5, 0.38), (7.8, 0.4)],
                TRIM,
                8,
            )
            if k == 0:
                snake(f, x + 0.2, e * (r + 0.27), 3, 4.1, 0.3)
                f.block(-0.9, e * 7, 0.18, 2.2, 1, 3.3, ASH)
                beast(f, -1, e * 7, 3.48, 1.25, TRIM)
                f.lathe(-6, e * 7, [(0.18, 0.4), (1, 0.3), (1.2, 0.1), (4, 0.07)], IRON, 8)
                f.ball(-6, e * 7, 4.3, 0.26, 0.26, 0.36, 123, 8, 5)
        for i in range(21 if k in (1, 3) else 0):
            a = pi * (i + 0.5) / 21
            f.ball(x, (r + 0.27) * cos(a), 7.8 + (r + 0.27) * sin(a), 0.13, 0.17, 0.17, TRIM, 5, 3)
    for e in (-2, 2):
        light(f, 4.5, e, 2.65, 1.5, 2.9, TRIM, 13, 0.3, 0.6, 1)
    light(f, 4.5, 0, 8.4, 1.1, 0.9, TRIM, 9)
    f.lathe(4, 0, [(2.6, 0.4), (3, 0.25), (6.6, 0.25), (7.2, 0.5)], TRIM, 10)
    c = f.child(0.6, 0)
    strings(
        c,
        15,
        (
            (15.2, 0.5, 0.5, TRIM),
            (17.5, 0.05, 0.22, SHADE),
            (19.2, 0.05, 0.22, SLATE),
            (21.4, 0.45, 0.45, TRIM),
            (23.5, 0.05, 0.22, SHADE),
            (26.7, 0.6, 0.5, TRIM),
        ),
    )
    for i in range(5):
        light(c, 0, (i - 2) * 2.7, 16.6, 0.9, 2.7)
    for i in range(3):
        light(c, 0, (i - 1) * 3.6, 22.5, 1, 2.4)
    c.gable(-0.3, 0, 27.2, 7.5, 6.4, 1.2, ASH)
    c.gable(0.9, 0, 27, 7.4, 6, 9, ROOF)
    light(c, -0.3, 0, 28.2, 0.9, 1.4)
    c.block(0.2, 0, 33.3, 1, 1, 0.7, TRIM)
    figure(c.child(0.2, 0, 0, 34), 2.4, TRIM)
    f.block(44, 0, 0.18, 68, 22, 21, ASH)
    roof(f.child(44, 0, pi / 2), 0, 0, 21.18, 23, 68, 10, 0, 0.5, ROOF, 17)
    for e in (-1, 1):
        tower(f, e * 12.5)
        f.block(15, e * 12.5, 0.18, 10, 10, 20.4, ASH)
        f.block(49, e * 14.2, 0.18, 58, 6.6, 13.5, ASH)
        s = f.child(44, e * 11, -e * pi / 2)
        strings(s, 68, ((14, 0.3, 0.4, TRIM), (20.5, 0.6, 0.7, TRIM)))
        for i in range(12):
            light(s, 0, -29 + i * 5.3, 14.9, 1.3, 3.2, ASH)
        f.block(11.5, e * 52.75, 0.18, 17, 70.5, 20.4, ASH)
        elevation(f.child(3, e * 52.75), 70.5, 11)
        roof(f, 11.5, e * 52.75, 20.6, 16.4, 70.5, 8.6, 0, 0.3)
        for i in range(24):
            f.block(11.5, e * (19 + i * 2.95), 29.3, 0.09, 0.09, 0.8, IRON)
        for i in range(11):
            y = e * (17.5 + (i + 0.5) * 70.5 / 11)
            f.block(5.2, y, 21, 3.4, 2.5, 2.6, ASH if i % 2 else ROOF)
            f.gable(3.4, y, 23.6, 1.5, 1.9, 4.6, ASH if i % 2 else ROOF)
            light(f, 3.5, y, 21.7, 0.55, 1.2, TRIM, 5, 0.2, 0.25)
        y = e * 96.5
        f.block(10, y, 0.18, 20, 17, 27, ASH)
        for i, g, w in faces(f, 10, y, 20, 17):
            if i == 0 or i == 2 + e:
                elevation(g, w, 3)
            strings(g, w, ((22, 0.05, 0.22, SHADE), (24.2, 0.05, 0.22, SLATE), (26.6, 0.8, 0.7, TRIM)))
            for k in range(4):
                light(g, 0, (k - 1.5) * 3.3, 21.9, 0.9, 2.6)
            g.gable(-0.1, 0, 27.2, 2.3, 4, 1.6, ASH)
            light(g, -0.1, 0, 27.8, 0.6, 1, TRIM, 5)
        roof(f, 10, y, 27.2, 18.5, 15.5, 13, 6, 1.6)
        for a in (0.4, 19.6):
            for b in (-8.2, 8.2):
                f.lathe(
                    a,
                    y + b,
                    [(0.18, 1.5), (26.5, 1.35), (27.2, 1.75), (31, 1.35), (31.4, 1.65), (37, 0.06)],
                    ASH,
                    8,
                    pi / 8,
                )
                for z in (9, 15.4, 22, 29):
                    f.lathe(a, y + b, [(z, 1.6), (z + 0.35, 1.6)], SHADE, 8, pi / 8)
        for k in range(4):
            y = e * (25.5 + 21.9 * k)
            f.block(52, y, 0.18, 64, 16, 9, ASH)
            roof(f.child(52, y, pi / 2), 0, 0, 9.18, 16, 64, 4.2, 0, 0.3, ROOF, 12)
            f.block(52, e * (36.45 + 21.9 * k), 0.18, 64, 6, 7.2, SHADE)
        f.block(97, e * 52.5, 0.18, 26, 105, 14.5, ASH)
        roof(f, 97, e * 52.5, 14.68, 25, 104, 5.5, 8, 2, ROOF, 14)
        g = f.child(110, e * 52.5, pi)
        strings(g, 105, ((0.18, 0.4, 0.8, SHADE), (7.6, 0.3, 0.4, TRIM), (14, 0.6, 0.7, TRIM)))
        for i in range(10):
            for z in (2.4, 9):
                light(g, 0, -47.25 + i * 10.5, z, 1.4, 2.8, ASH)
        f.block(81, e * 14.5, 0.18, 7, 7, 40, ASH)
        for i, g, w in faces(f, 81, e * 14.5, 7, 7):
            strings(
                g,
                7,
                ((24, 0.3, 0.5, TRIM), (28, 0.05, 0.3, SHADE), (32, 0.3, 0.5, TRIM), (39.6, 0.7, 0.7, TRIM)),
            )
            for k in (-1.5, 1.5):
                light(g, 0, k, 33.5, 0.8, 4)
        roof(f, 81, e * 14.5, 40.3, 7, 7, 7, 3.2, 0.3)
    g = f.child(65, 105, -pi / 2)
    strings(g, 90, ((3, 0.3, 0.35, TRIM), (8.7, 0.5, 0.6, TRIM)))
    for i in range(14):
        light(g, 0, -42 + i * 6.3, 4, 1.2, 2.6, ASH)
    f.block(64, -130, 0.18, 76, 50, 6.7, TRIM)
    f.block(64, -128.75, 6.88, 76, 47.5, 15.3, TRIM)
    roof(f.child(64, -129, pi / 2), 0, 0, 22.2, 30, 60, 4.5, 6, 2, LEAD, 14)
    g = f.child(64, -155, pi / 2)
    strings(g, 76, [(z, 0.08, 0.5, ASH) for z in (1, 2.2, 3.4, 4.6)] + [(6.1, 0.5, 0.7, ASH)])
    for e in (-1, 1):
        g.block(1.3, e * 33.5, 6.88, 2.6, 9, 12, TRIM)
        for z in (8.4, 14):
            sash(g, 0, e * 33.5, z, 2.6, 3.4, ASH)
    g.block(1.2, 0, 18.8, 2.9, 76, 2, ASH)
    g.block(1, 0, 20.8, 3.4, 76.8, 0.5, TRIM)
    for i in range(10):
        y = (i - 4.5) * 6.2
        g.lathe(1.1, y, [(6.88, 0.95), (7.3, 0.75), (17.8, 0.62), (18.1, 0.9), (18.8, 0.95)], ASH, 12)
        if i < 9:
            sash(g, 2.5, y + 3.1, 8.2, 3, 8.8, ASH)
            if i != 4:
                sash(g, 0, y + 3.1, 2.4, 2.4, 2.7, ASH)
    light(g, 0, 0, 0.3, 1.8, 3.2, ASH, 13, 0.6, 0.7, 1)
    for x, a in ((26, 0), (102, pi)):
        g = f.child(x, -130, a)
        strings(g, 50, ((6.4, 0.4, 0.6, ASH), (19, 0.3, 0.5, ASH), (21.5, 0.7, 0.7, ASH)))
        for i in range(7):
            sash(g, 0, (i - 3) * 6.6, 8.4, 2.6, 3.6, ASH)
            sash(g, 0, (i - 3) * 6.6, 14.2, 2.6, 3.2, ASH)


def oval(t, d=0):
    a, b = cos(t) / 40, sin(t) / 36
    l = hypot(a, b)
    return 40 * cos(t) + d * a / l, 36 * sin(t) + d * b / l, atan2(b, a) + pi


def ring(f, rows, m, n=88):
    loft([[f.p(*oval(i * tau / n, d)[:2], z) for i in range(n)] for z, d in rows], m, f.key)


def balustrade(g, w, z, n=5):
    g.block(0, 0, z, 0.3, w + 0.06, 0.16, TRIM)
    g.block(0, 0, z + 0.85, 0.34, w + 0.06, 0.17, TRIM)
    for j in range(n):
        g.block(0, (j - (n - 1) / 2) * w / n, z + 0.16, 0.17, 0.45 if j == 0 else 0.17, 0.69, TRIM)


def albert(f):
    for i in range(4):
        ring(f, [(0.18, 2.7 - 0.55 * i), (0.35 + 0.17 * i, 2.7 - 0.55 * i)], TRIM)
    ring(f, [(0.18, 0.4), (1.4, 0.4), (1.6, 0.1)], TRIM)
    ring(f, [(1.5, 0), (17.3, 0)], BRICK)
    for z in (2.5, 3.5, 4.5, 5.5):
        ring(f, [(z, 0.05), (z + 0.28, 0.05)], TRIM)
    ring(f, [(6.2, 0.2), (6.5, 0.55), (6.95, 0.55)], TRIM)
    ring(f, [(16.2, 0.3), (16.8, 0.35), (17.2, 1.3), (17.6, 1.3)], TRIM)
    ring(f, [(17.6, -1), (21.3, -1)], BRICK)
    ring(f, [(21.1, -0.7), (21.45, -0.6)], TRIM)
    ring(f, [(21.45, -0.9), (24, -0.9)], OAK)
    ring(f, [(24, -0.65), (24.25, -0.6)], TRIM)
    ring(f, [(24.25, -0.85), (25.3, -0.85)], ASH)
    ring(f, [(25.3, -0.6), (25.7, -0.1), (26, 0.4), (26.3, 0.4)], TRIM)
    ring(f, [(26.3, -1), (26.55, -5.5)], LEAD)
    ring(f, [(26.5, -5.4), (27.3, -5.4), (27.6, -5.1), (27.8, -5.1)], TRIM)
    for i in range(44):
        t, k = pi + i * tau / 44, i % 11
        w = hypot(40 * sin(t), 36 * cos(t)) * tau / 44
        g = f.child(*oval(t))
        if k not in (0, 1, 10):
            light(g, 0, 0, 1.9, 1, 2.3, TRIM, 7, 0.35)
            light(g, 0, 0, 8.3, 1.25, 5.2, TRIM, 9, 0.42, 0.45)
            g.arch(-0.3, 0, 13.5, 1.68, 0.35, 0.3, BRICK, 9)
            g.block(-0.3, 0, 7, 0.6, 3.3, 1, TRIM)
            g.block(-0.15, 0, 10.9, 0.22, 2.5, 0.2, TRIM)
        if k not in (0, 10):
            p = f.child(*oval(t + pi / 44))
            p.block(-0.25, 0, 6.95, 0.6, 1.25, 9.3, BRICK)
            p.block(-0.32, 0, 6.95, 0.8, 1.45, 0.7, TRIM)
            p.block(-0.32, 0, 15.5, 0.8, 1.5, 0.75, TRIM)
            p.block(-0.2, 0, 1.5, 0.5, 1.3, 4.7, TRIM)
        for j in range(3):
            g.block(-0.6, (j - 1) * w / 3, 16.5, 1.1, 0.32, 0.7, TRIM)
        balustrade(f.child(*oval(t, 1.1)), w, 17.6)
        balustrade(f.child(*oval(t, 0.1)), w, 26.3)
        u = f.child(*oval(t, -1))
        light(u, 0, 0, 18.9, 0.6, 1.2, TRIM, 5)
        u.block(-0.12, w / 2, 17.6, 0.3, 0.7, 3.5, TRIM)
        z = f.child(*oval(t, -0.9))
        for j in range(6):
            y, q = (j - 2.5) * w / 6, (i * 5 + j * 3) % 4
            h, m = 1.55 + 0.1 * q, (ASH, TRIM, SHADE, ASH)[q]
            z.block(-0.07, y, 21.5, 0.14, 0.46 - 0.05 * q, h * 0.6, m)
            z.block(-0.1, y, 21.5 + h * 0.6, 0.2, 0.36, h * 0.4, m)
            z.block(-0.11, y + 0.03 * q, 21.56 + h, 0.2, 0.2, 0.28, m)
            z.rail((-0.12, y, 21.4 + h), (-0.12, y + 0.42, 21 + h + 0.25 * q), 0.1, m)
            z.block(0, y, 24.5, 0.16, 0.12 + 0.1 * q, 0.5, OAK)
    for i in range(4):
        g = f.child(*oval(pi + i * pi / 2))
        g.block(-1, 0, 0.18, 5, 15.6, 16.4, BRICK)
        for k in range(4):
            g.block(-3.4 - 0.35 * (3 - k), 0, 0.18, 1.2, 15 + 0.7 * (3 - k), 0.17 * (k + 1), TRIM)
        h = g.child(-3.5, 0)
        strings(
            h,
            15.6,
            [(z, 0.05, 0.28, TRIM) for z in (1.6, 2.6, 3.6, 4.6, 5.6)]
            + [
                (6.2, 0.5, 0.75, TRIM),
                (15.3, 0.3, 0.5, TRIM),
                (16.2, 0.6, 0.7, TRIM),
                (16.9, 0.9, 0.7, TRIM),
            ],
        )
        g.block(-1, 0, 16.9, 5.6, 16.4, 0.7, TRIM)
        for e in (-4.9, 0, 4.9):
            light(h, 0, e, 0.9, 1.55, 3, TRIM, 11, 0.4, 0.6, 1)
            light(h, 0, e, 8.3, 1.25, 4.7, TRIM, 9, 0.42, 0.5)
            h.block(-0.3, e, 7, 0.6, 3.3, 1, TRIM)
        for y in (-7.25, -2.45, 2.45, 7.25):
            h.block(-0.25, y, 0.86, 0.6, 1.05, 5.3, TRIM)
            h.block(-0.25, y, 6.95, 0.6, 1.05, 8.4, BRICK)
            h.block(-0.32, y, 14.7, 0.8, 1.3, 0.7, TRIM)
            h.ball(-0.75, y * 0.98, 4.9, 0.16, 0.16, 0.26, 123, 7, 4)
        balustrade(h.child(0.1, 0), 15.6, 17.6, 17)
        for e in (-1, 1):
            balustrade(g.child(-1.4, e * 7.7, pi / 2), 3.8, 17.6, 5)
            for y in (2.2, 7.6):
                h.block(0.1, e * y, 17.6, 0.7, 0.7, 1.4, TRIM)
                h.ball(0.1, e * y, 19.3, 0.34, 0.34, 0.36, TRIM, 8, 5)
        if i == 0:
            h.gable(-0.2, 0, 18.6, 2.6, 1.9, 0.6, TRIM)
            h.ball(-0.25, 0, 19.2, 0.16, 0.42, 0.5, GILT, 9, 5)
            for e in (-1, 1):
                beast(h, 0.1, e * 3.3, 18.6, 0.8, TRIM)

    def cap(s, t, lift=0):
        return 34.6 * s * cos(t), 30.6 * s * sin(t), 27.8 + 11.8 * (1 - s * s) + lift

    scale = [1, 0.94, 0.82, 0.7, 0.58, 0.46, 0.34, 0.22, 0.1]
    rows = [[f.p(*cap(s, j * tau / 60)) for j in range(60)] for s in scale]
    loft(rows[:2], LEAD, f.key)
    loft(rows[1:], 120, f.key)
    for j in range(60):
        t, v = j * tau / 60, (j + 1) * tau / 60
        for a, b in list(zip(scale, scale[1:]))[: 5 if j % 2 else 8]:
            f.rail(cap(a, t, 0.1), cap(b, t, 0.1), 0.13 if j % 2 else 0.3, LEAD if j % 2 else TRIM)
        for s in (0.94, 0.7, 0.46, 0.22):
            f.rail(cap(s, t, 0.1), cap(s, v, 0.1), 0.16, TRIM)
    f.lathe(0, 0, [(39.3, 3.7), (39.9, 3.7), (40.1, 3.3), (40.7, 3.2), (40.9, 3.5), (41.5, 0.3)], LEAD, 24)
    f.lathe(0, 0, [(41.3, 0.3), (42, 0.2), (42.6, 0.03)], TRIM, 8)
