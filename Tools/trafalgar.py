# Design contribution, Claude Opus 5.6
from math import sin, cos, pi, tau
from mesh import loft
from castings import lion, relief
from bank_forms import Frame, LANTERN
from wren import (
    ASH,
    TRIM,
    SHADE,
    LEAD,
    GILT,
    IRON,
    OAK,
    BRONZE,
    around,
    block,
    order,
    cornice,
    panel,
    bezel,
    fan,
    pediment,
    clock,
    railings,
    figure,
)

T, P = 2.85, 4.65  # terrace and portico floor levels


def ring(f, rows, m, n):
    # rows: (z, radius function of angle and index)
    loft(
        [
            [
                f.p(r(tau * i / n, i) * cos(tau * i / n), r(tau * i / n, i) * sin(tau * i / n), z)
                for i in range(n)
            ]
            for z, r in rows
        ],
        m,
        f.key,
    )


def path(f, pts, r, s, m, n=6):
    k = len(pts) - 1
    for i in range(k):
        f.limb(pts[i], pts[i + 1], r + (s - r) * i / k, r + (s - r) * (i + 1) / k, m, n)


def arc(f, a, b, rise, r, m, k=7):
    path(
        f,
        [
            tuple(
                a[j] + (b[j] - a[j]) * i / k + (4 * rise * i / k * (1 - i / k) if j == 2 else 0)
                for j in range(3)
            )
            for i in range(k + 1)
        ],
        r,
        r * 1.5,
        m,
        5,
    )


def flags(f, x0, x1, y0, y1, z, dx=2.4, dy=1.6):
    nx, ny = max(1, round((x1 - x0) / dx)), max(1, round((y1 - y0) / dy))
    u, v = (x1 - x0) / nx, (y1 - y0) / ny
    for i in range(nx):
        for j in range(ny):
            x, y = x0 + i * u, y0 + j * v
            m = 198 if i % 7 == 3 or j % 10 == 5 else (212 if (i * 5 + j * 3) % 7 else SHADE)
            f.face(
                (x + 0.02, y + 0.02, z),
                (x + u - 0.02, y + 0.02, z),
                (x + u - 0.02, y + v - 0.02, z),
                (x + 0.02, y + v - 0.02, z),
                m,
            )


def balustrade(f, x, y, z, w):
    f.block(x, y, z, 0.42, w, 0.2, TRIM)
    f.block(x, y, z + 0.88, 0.46, w, 0.19, TRIM)
    bays = max(1, round(w / 4.5))
    for i in range(bays + 1):
        f.block(x, y + w * (i / bays - 0.5), z, 0.56, 0.6, 1.16, ASH)
    n = int(w / 0.48)
    for i in range(n):
        f.lathe(
            x,
            y + w * ((i + 0.5) / n - 0.5),
            [(z + 0.19, 0.1), (z + 0.4, 0.145), (z + 0.7, 0.06), (z + 0.89, 0.11)],
            TRIM,
            6,
        )


def window(f, x, y, z, w, h, hood=False):
    g = f.child(x, y, 0, 0, f.key + int(abs(y * 7 + z * 13)))
    panel(g, -0.035, 0, z, w, h, 201)
    for s in (-1, 1):
        block(g, 0, s * (w / 2 + 0.13), z, 0.26, 0.24, h, TRIM)
    block(g, 0, 0, z - 0.24, w + 0.8, 0.36, 0.24, TRIM)
    block(g, 0, 0, z + h, w + 0.52, 0.28, 0.3, TRIM)
    if hood:
        block(g, 0, 0, z + h + 0.3, w + 1, 0.52, 0.2, TRIM)
    for t in (1 / 3, 2 / 3):
        block(g, -0.04, w * (t - 0.5), z, 0.05, 0.06, h, 203)
    for i in range(1, 4):
        block(g, -0.04, 0, z + h * i / 4, w, 0.07, 0.05, 203)


def lamp(f, x, y, z, h=5):
    f.lathe(
        x,
        y,
        [
            (z, 0.3),
            (z + 0.3, 0.3),
            (z + 0.45, 0.17),
            (z + 1, 0.15),
            (z + 1.1, 0.08),
            (z + h - 0.8, 0.055),
            (z + h - 0.7, 0.16),
        ],
        IRON,
        8,
    )
    f.lathe(x, y, [(z + h - 0.7, 0.13), (z + h, 0.27)], LANTERN, 6)
    f.lathe(x, y, [(z + h, 0.34), (z + h + 0.22, 0.13), (z + h + 0.45, 0.03)], 208, 6)
    f.lathe(x, y, [(z + 1.05, 0.17), (z + 1.15, 0.17)], GILT, 8)


def nelson(f):
    m = 198
    f.lathe(0, 0, [(0, 0.85), (0.22, 0.85), (0.25, 0.7)], m, 16)
    for s in (-1, 1):
        f.limb((-0.1 * s, s * 0.25, 0.3), (0, s * 0.27, 1.35), 0.17, 0.22, m, 9)
        f.limb((0, s * 0.27, 1.35), (0, s * 0.24, 2.6), 0.22, 0.34, m, 9)
        f.ball(-0.18 - 0.1 * s, s * 0.27, 0.34, 0.32, 0.15, 0.12, m, 8, 4)
        f.limb((0.22, s * 0.32, 1.2), (0.08, s * 0.38, 3), 0.22, 0.3, m)
        f.ball(0, s * 0.66, 4.05, 0.26, 0.28, 0.13, m, 9, 5)
    f.lathe(0, 0, [(2.4, 0.5), (2.9, 0.46), (3.6, 0.62), (4, 0.58), (4.2, 0.22), (4.45, 0.19)], m, 12)
    f.ball(-0.05, 0, 4.67, 0.29, 0.25, 0.36, m, 12, 8)
    f.ball(-0.35, 0, 4.64, 0.09, 0.06, 0.1, m, 6, 4)
    f.ball(0, 0, 4.96, 0.24, 0.58, 0.18, m, 12, 6)
    f.ball(0, 0, 5.1, 0.1, 0.3, 0.2, m, 10, 5)
    path(f, [(0, 0.66, 3.95), (0.1, 0.85, 3.2), (-0.35, 0.62, 2.75)], 0.19, 0.13, m)
    f.limb((0, -0.66, 3.95), (-0.3, -0.35, 3.2), 0.19, 0.13, m)  # the pinned empty sleeve
    f.limb((-0.4, 0.65, 2.8), (-0.35, 0.8, 0.3), 0.06, 0.035, m)
    for z in (0.4, 0.62, 0.84):
        g = f.child(0.6, 0, pi / 2)
        bezel(g, 0, 0, z, 0.3, 0.13, m, 12)


def column(f):
    for z, w, h in [
        (0.2, 13, 0.55),
        (0.75, 11.8, 0.5),
        (1.25, 10.6, 0.5),
        (1.75, 9.5, 0.9),
        (2.65, 8.7, 0.8),
        (3.45, 8.1, 0.75),
        (4.2, 7.5, 0.6),
        (4.8, 7, 0.4),
    ]:
        f.block(0, 0, z, w, w, h, 212)
    f.block(0, 0, 5.2, 6.5, 6.5, 5.5, 212)
    for k in range(4):
        q = f.child(0, 0, k * pi / 2)
        block(q, -3.25, 0, 5.55, 5, 0.08, 4.7, BRONZE)
        for y, z, w, h in [
            (0, 5.4, 5.3, 0.16),
            (0, 10.24, 5.3, 0.16),
            (-2.57, 5.5, 0.16, 4.8),
            (2.57, 5.5, 0.16, 4.8),
        ]:
            block(q, -3.25, y, z, w, 0.23, h, TRIM)
        relief(q.child(-3.33, 0, 0, 5.55), k)
        cornice(q, -3.25, 0, 10.55, 6.5, 1.2, True)
    for z, w, h in [(11.8, 6.6, 0.4), (12.2, 5.2, 0.45)]:
        f.block(0, 0, z, w, w, h, 212)
    f.lathe(
        0,
        0,
        [
            (12.65, 2.35),
            (13.05, 2.4),
            (13.2, 2.1),
            (13.45, 2.02),
            (13.6, 2.2),
            (13.85, 2.15),
            (14, 1.85),
            (14.25, 1.78),
        ],
        212,
        48,
    )
    ring(
        f,
        [
            (z, lambda a, i, r=r: r * (1, 0.94, 0.915, 0.94)[i % 4])
            for z, r in [(14.2, 1.75), (23, 1.72), (32, 1.61), (40.1, 1.48)]
        ],
        212,
        96,
    )
    f.lathe(
        0, 0, [(40, 1.53), (40.2, 1.66), (40.4, 1.5), (42, 1.52), (43.2, 1.95), (43.7, 2.25)], BRONZE, 24
    )
    for tier, z, h, n in [(0, 40.35, 1.35, 8), (0.5, 41.1, 1.7, 8)]:
        for g in around(f, n, 1.5, tier):
            path(
                g,
                [(0, 0, z), (-0.16, 0, z + h * 0.65), (-0.48, 0, z + h), (-0.72, 0, z + h * 0.83)],
                0.32,
                0.13,
                BRONZE,
            )
            for s in (-1, 1):
                g.limb((-0.1, s * 0.2, z + 0.35), (-0.38, s * 0.45, z + h * 0.77), 0.16, 0.07, BRONZE, 5)
    for g in around(f, 4, 2.45, 0.5):
        q = g.child(0, 0, pi / 2)
        bezel(q, 0, 0, 43.15, 0.43, 0.24, BRONZE, 12)
        q.ball(0, 0, 43.15, 0.25, 0.2, 0.2, BRONZE, 8, 5)
        g.limb((0.85, 0, 41.9), (-0.05, 0, 43.55), 0.15, 0.24, BRONZE)
    ring(
        f,
        [
            (z, lambda a, i, k=k: k * (2.1 + 1.05 * abs(cos(2 * a - pi / 2)) ** 3))
            for z, k in [(43.65, 0.94), (43.95, 0.97), (44, 1.04), (44.35, 1.06)]
        ],
        212,
        48,
    )
    f.lathe(
        0, 0, [(44.35, 1.65), (44.7, 1.65), (44.85, 1.4), (45.8, 1.3), (45.95, 1.5), (46.3, 1.45)], 212, 28
    )
    nelson(f.child(0, 0, 0, 46.3))
    for k in range(4):
        a = pi / 4 + k * pi / 2
        g = f.child(9.5 * cos(a), 9.5 * sin(a), a + pi)
        for z, l, w, h in [(0.2, 7.1, 3.2, 0.4), (0.6, 6.7, 2.8, 1.5), (2.1, 7, 3.05, 0.25)]:
            g.block(0, 0, z, l, w, h, 212)
        lion(g.child(0, 0, 0, 2.35))


def fountain(f):
    f.lathe(
        0,
        0,
        [
            (0.23, 15),
            (0.43, 15),
            (0.5, 14.75),
            (0.88, 14.65),
            (0.95, 14.95),
            (1.12, 14.95),
            (1.16, 14.8),
            (1.16, 14.2),
            (0.78, 14.1),
        ],
        212,
        80,
    )

    def w(i, j):
        r, a = 14.13 * i / 12, tau * j / 64
        return r * cos(a), r * sin(a), 0.94 + 0.022 * sin(i * 2.4 + 3 * a)

    for i in range(12):
        for j in range(64):
            f.face(w(i, j), w(i + 1, j), w(i + 1, j + 1), w(i, j + 1), 216)
    f.lathe(
        0, 0, [(0.8, 3.6), (1.1, 3.6), (1.2, 3.35), (2, 3.25), (2.15, 3.5), (2.4, 3.5), (2.45, 3)], 211, 16
    )
    f.lathe(
        0,
        0,
        [
            (2.4, 1.1),
            (2.7, 0.75),
            (3.1, 0.65),
            (3.5, 1.3),
            (3.8, 2.5),
            (4.1, 2.75),
            (4.15, 2.55),
            (3.95, 2.2),
        ],
        BRONZE,
        32,
    )
    f.lathe(0, 0, [(3.9, 0.4), (4.8, 0.3), (5.1, 1), (5.35, 1.2), (5.38, 1.05), (5.25, 0.8)], BRONZE, 24)
    f.lathe(0, 0, [(5.2, 0.13), (7.5, 0.2), (8.9, 0.12), (9.4, 0.02)], 214, 8)
    for g in around(f, 24):
        arc(g, (-2.65, 0, 4.1), (-3.9, 0, 0.95), 0.25, 0.025, 216)
        arc(g, (0, 0, 8.4), (-1.9, 0, 4.1), 0.8, 0.02, 214)
    for g in around(f, 4, 9.3, 0.5):
        g.lathe(0, 0, [(0.8, 1.3), (1.15, 1.2), (1.25, 0.8)], 212, 10)
        figure(g.child(0, 0, pi, 1.1), 2.1, 213)
        for s in (-1, 1):
            path(
                g,
                [(0.8, s * 0.4, 1.5), (0, s * 0.85, 1.65), (-0.8, s * 0.8, 1.45), (-1.25, s * 0.5, 2)],
                0.36,
                0.1,
                213,
                8,
            )
            g.ball(-1.3, s * 0.5, 2.1, 0.12, 0.42, 0.18, 213, 8, 4)
            arc(g, (1.1, s * 0.4, 1.6), (5.2, s * 0.25, 1.1), 1.7, 0.03, 214)


def rider(f):
    B = BRONZE
    f.ball(0, 0, 1.75, 1.15, 0.43, 0.52, B, 14, 8)
    path(f, [(-0.75, 0, 1.95), (-1.2, 0, 2.6), (-1.4, 0, 2.95)], 0.4, 0.2, B, 9)
    f.limb((-1.3, 0, 2.95), (-1.85, 0, 2.55), 0.22, 0.13, B, 8)
    for x in (-0.75, 0.8):
        for s in (-1, 1):
            path(f, [(x, s * 0.24, 1.6), (x - 0.12, s * 0.24, 0.8), (x, s * 0.24, 0.05)], 0.22, 0.08, B)
    path(f, [(1.05, 0, 1.95), (1.4, 0, 1.6), (1.4, 0, 0.6)], 0.16, 0.07, B)
    f.lathe(0, 0, [(2, 0.36), (2.5, 0.27), (3, 0.36), (3.2, 0.13)], B, 10)
    f.ball(0, 0, 3.4, 0.2, 0.18, 0.24, B, 9, 6)
    for s in (-1, 1):
        path(f, [(0, s * 0.3, 2.2), (-0.35, s * 0.5, 1.7), (-0.2, s * 0.5, 1.1)], 0.19, 0.1, B)
        path(f, [(0, s * 0.33, 3), (-0.1, s * 0.5, 2.6), (-0.55, s * 0.2, 2.5)], 0.13, 0.08, B)


def square(f):
    flags(f, -11, 59, -49, 49, 0.25)
    for s in (-1, 1):
        fountain(f.child(33, 25 * s))
        for x in (3, 57):
            for z, l, w, h in [(0.23, 5.6, 3.6, 0.5), (0.73, 4.7, 2.7, 3.2), (3.93, 5.2, 3.2, 0.35)]:
                f.block(x, s * 43, z, l, w, h, 212)
            if x == 3:
                figure(f.child(x, s * 43, 0, 4.28), 3.7, BRONZE)
            elif s < 0:
                rider(f.child(x, s * 43, 0, 4.28))
        f.block(83, s * 32.5, 0.2, 42, 33, T - 0.2, 212)
        block(f, 62, s * 32.5, 0.2, 33, 0.25, 0.5, SHADE)
        block(f, 62, s * 32.5, T - 0.3, 33, 0.22, 0.3, TRIM)
        flags(f, 62.6, 104, min(s * 16, s * 49), max(s * 16, s * 49), T + 0.02, 3, 2.4)
        balustrade(f, 62.35, s * 32.7, T, 32)
        balustrade(f.child(81, s * 48.6, pi / 2), 0, 0, T, 37)
        f.block(62.8, s * 15.6, 0.2, 8.4, 1.2, T + 0.7, 212)
        f.block(62.8, s * 15.6, T + 0.9, 8.7, 1.5, 0.2, TRIM)
        for y in (5, 14.3):
            f.rail((59, s * y, 1.15), (67, s * y, T + 0.95), 0.08, 208)
            for i in range(5):
                f.block(59.1 + 1.95 * i, s * y, 0.25 + 0.63 * i, 0.07, 0.07, 0.95, 208)
        for x, y, z in [
            (59.3, 15.6, T + 1.1),
            (75, 20, T),
            (90, 24, T),
            (75, 42, T),
            (12, 45, 0.25),
            (50, 8, 0.25),
        ]:
            lamp(f, x, s * y, z)
    f.block(85.5, 0, 0.2, 37, 32, T - 0.2, 212)
    flags(f, 67, 101, -16, 16, T + 0.02, 3, 2.4)
    for i in range(16):
        f.block(59.25 + 0.5 * i, 0, 0.2, 0.5, 30, 0.05 + (T - 0.25) * (i + 1) / 16, 198 if i % 2 else 212)
    for i in range(36):
        f.lathe(
            -10.6,
            -47.25 + 2.7 * i,
            [(0.23, 0.19), (0.4, 0.13), (1, 0.1), (1.08, 0.17), (1.25, 0.03)],
            IRON,
            8,
        )


def gallery(f):
    f.block(105, 0, 0.2, 8, 31, P - 0.2, ASH)
    block(f, 101, 0, P - 0.25, 31.3, 0.2, 0.25, TRIM)
    f.block(132, 0, 0.2, 46, 31, 15.4, ASH)
    for i in range(8):
        order(f, 102.1, -14.1 + i * 28.2 / 7, P, 10, 0.62, 18, True)
        if i in (0, 7):
            order(f, 106.7, -14.1 + i * 28.2 / 7, P, 10, 0.62, 14, True)
    f.block(105.4, 0, 14.65, 8, 30.6, 1.35, TRIM)
    pediment(f, 101.35, 16.7, 31, 3.3, 20)
    for y in (-10, -5, 5, 10):
        window(f, 109, y, P + 1.2, 1.8, 3.4, True)
    fan(f, 108.95, 0, P + 0.1, 1.4, 4, 0.3, OAK, 4)
    for s in (-1, 1):
        f.block(129.5, s * 42.75, 0.2, 51, 54.5, 14.6, ASH)
        for i in range(11):
            f.block(102.7, s * (15.75 + 0.5 * i), T - 0.05, 2.6, 0.5, (P - T) * (11 - i) / 11, 198)
        y = s * 42.75
        block(f, 104, y, 0.2, 54.5, 0.25, T + 0.8, SHADE)
        block(f, 104, y, 9.2, 54.5, 0.2, 0.3, TRIM)
        cornice(f, 104, y, 14.1, 54.5, 1.15, True)
        balustrade(f, 104.1, y, 15.3, 54)
        for i in range(12):
            v = s * (18 + i * 4.5)
            window(f, 104, v, 4.9, 1.6, 2.9, True)
            window(f, 104, v, 10.3, 1.4, 1.7)
            if i % 2 == 0:
                block(f, 104, v + s * 2.25, P, 0.95, 0.3, 9.4, TRIM)
        for c, wid in [(39, 13), (64, 10)]:
            g = f.child(0, s * c)
            g.block(102.7, 0, 0.2, 2.8, wid, P - 0.2, ASH)
            for i in range(4):
                order(g, 102.2, (wid - 1.6) * (i / 3 - 0.5), P, 9.4, 0.55, 14, True)
            g.block(102.8, 0, 14.05, 2.6, wid, 0.8, TRIM)
            cornice(g, 101.6, 0, 14.5, wid, 1.1, True)
            g.block(103.2, 0, 15.5, 2.6, wid - 1, 0.8, ASH)
            balustrade(g, 102, 0, 16, wid - 0.5)
        g = f.child(112, s * 64)
        g.lathe(
            0,
            0,
            [(14.8, 2.2), (18.8, 2.2), (19, 2.5), (19.3, 2.5), (20.6, 1.9), (21.5, 0.7), (22.5, 0.1)],
            TRIM,
            16,
        )
        for q in around(g, 8, 2.16):
            fan(q, 0, 0, 16, 0.4, 1.6, 0.14, divisions=2)
        g = f.child(120, s * 42 - 24, pi / 2)
        g.gable(0, 0, 14.9, 7, 3.4, 48, 207)
        for i in range(25):
            for k in (-1, 1):
                g.rail((2 * i, k * 7, 14.95), (2 * i, 0, 18.35), 0.12, LEAD)
    d = f.child(121, 0)
    d.lathe(
        0, 0, [(15, 7), (17.6, 7), (17.8, 6.4), (23.2, 6.4), (23.4, 6.9), (23.9, 7), (24.1, 6.5)], ASH, 48
    )
    for g in around(d, 12, 6.36):
        fan(g, 0, 0, 19, 0.62, 2.3, 0.24, divisions=3)
    dome = [(24 + 6 * sin(i * pi / 18), 6.4 * cos(i * pi / 18)) for i in range(9)]
    d.lathe(0, 0, dome, LEAD, 48)
    for g in around(d, 24):
        path(g, [(-r - 0.03, 0, z) for z, r in dome], 0.13, 0.06, SHADE, 5)
    d.lathe(
        0,
        0,
        [
            (29.8, 1.4),
            (30.2, 1.4),
            (30.3, 0.85),
            (32, 0.85),
            (32.1, 1.15),
            (32.4, 1),
            (33.1, 0.4),
            (34.4, 0.03),
        ],
        TRIM,
        16,
    )
    for g in around(d, 8, 0.87):
        panel(g, -0.03, 0, 30.6, 0.3, 1.1, 202)


def church(f):
    for i in range(10):
        f.block(-3.8 + 0.4 * i, 0, 0.2, 0.4, 24, 0.18 * (i + 1), 198)
    f.block(4.1, 0, 0.2, 8.4, 24, 1.8, ASH)
    f.block(28.5, 0, 0.2, 41, 24, 13.8, ASH)
    for i in range(6):
        order(f, 1, -10.8 + i * 4.32, 2, 10, 0.62, 18, True)
    for s in (-1, 1):
        order(f, 5.2, s * 10.8, 2, 10, 0.62, 16, True)
        for y in (4.5, 8.5):
            fan(f, 7.97, s * y, 7.2, 0.8, 2.2, 0.25)
            fan(f, 7.97, s * y, 2.1, 0.8, 2.5, 0.25, OAK, 3)
        g = f.child(28.5, s * 12, -s * pi / 2)
        cornice(g, 0, 0, 12.4, 41, 1.45, True)
        balustrade(g, 0.2, 0, 13.95, 40.5)
        for i in range(8):
            y = -19.6 + 5.6 * i
            block(g, 0, y, 0.2, 1.5, 0.5, 1.8, SHADE)
            block(g, 0, y, 2, 1.1, 0.38, 9.4, TRIM)
            block(g, 0, y, 11.4, 1.5, 0.6, 1, TRIM)
            if i < 7:
                fan(g, -0.03, y + 2.8, 6.7, 0.95, 3, 0.3)
                window(g, 0, y + 2.8, 3, 1.5, 1.8)
        railings(g, -2.2, 0, 0.22, 40, 1.4, 0.4)
    fan(f, 7.96, 0, 2.1, 1.2, 4, 0.32, OAK, 4)
    f.block(4.3, 0, 12, 7.8, 23.6, 1.7, TRIM)
    pediment(f, 0.4, 14.3, 24, 4, 10)
    f.gable(9, 0, 14, 11, 3.2, 40, LEAD)
    t = f.child(13.5, 0)
    t.block(0, 0, 14, 8.6, 8.6, 8, ASH)
    t.block(0, 0, 22, 7.6, 7.6, 9.2, ASH)
    t.lathe(0, 0, [(31, 3.6), (36.2, 3.4), (36.4, 3.8), (36.8, 3.8)], ASH, 8, pi / 8)
    for k in range(4):
        g = t.child(0, 0, k * pi / 2)
        g.disk(-4.34, 0, 18.7, 1, 201)
        bezel(g, -4.36, 0, 18.7, 1.12, 0.28, TRIM, 24)
        for u in (-0.4, 0, 0.4):
            g.block(-4.4, u, 17.8, 0.06, 0.06, 1.8, IRON)
            g.block(-4.4, 0, 18.7 + u, 0.06, 1.8, 0.06, IRON)
        cornice(g, -4.3, 0, 21.2, 8.6, 1, True)
        fan(g, -3.83, 0, 23.6, 1, 4.2, 0.34, 202, blinds=True)
        for y in (-3.3, -2.1, 2.1, 3.3):
            block(g, -3.8, y, 22.2, 0.75, 0.32, 7.9, TRIM)
        cornice(g, -3.8, 0, 30.1, 7.6, 1.1, True)
        clock(g.child(-3.5, 0, 0, 33.7), 1.45)
        bezel(g, -3.5, 0, 33.7, 1.65, 0.3, TRIM, 24)
        q = t.child(-3.4 * cos(k * pi / 2 + pi / 4), -3.4 * sin(k * pi / 2 + pi / 4))
        q.lathe(0, 0, [(31.2, 0.5), (31.8, 0.3), (32.4, 0.55), (33, 0.4), (33.7, 0.04)], TRIM, 10)
    t.lathe(0, 0, [(36.8, 1.7), (42.4, 1.7)], 202, 8, pi / 8)
    for g in around(t, 8, 2.35):
        g.arch(-0.1, 0, 40.3, 0.55, 0.3, 0.5, TRIM, 9)
        g.block(0.05, 0, 41.2, 0.5, 2, 1.2, ASH)
    for g in around(t, 8, 2.6, 0.5):
        order(g, 0, 0, 36.8, 5.4, 0.3, 10)
    t.lathe(
        0,
        0,
        [
            (42.2, 2.9),
            (42.6, 3.1),
            (42.9, 3),
            (43, 2.3),
            (44, 2.15),
            (44.2, 2.4),
            (44.4, 1.9),
            (47, 1.3),
            (50.5, 0.75),
            (54, 0.22),
        ],
        TRIM,
        8,
        pi / 8,
    )
    for g in around(t, 8):
        for z, r in [(45.4, 1.57), (47.2, 1.18), (49, 0.91), (50.8, 0.66)]:
            g.ball(-r, 0, z, 0.07, 0.15, 0.24, 202, 8, 4)
    t.ball(0, 0, 54.2, 0.4, 0.4, 0.4, GILT, 12, 8)
    t.rail((0, 0, 54.5), (0, 0, 56), 0.09, GILT)
    t.rail((0, -0.45, 55.4), (0, 0.45, 55.4), 0.09, GILT)


def draw():
    f = Frame(-3014.89, -243.73, pi / 2 + 0.265, key=2705)
    square(f)
    column(f)
    gallery(f)
    church(Frame(-2952, -124, 0.012, key=2706))
