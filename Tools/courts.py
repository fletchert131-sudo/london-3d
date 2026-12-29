# Design contribution, Claude Opus 5.6
from math import acos, cos, sin, pi, tau

from mesh import tri
from bank_forms import Frame, LANTERN
from wren import (
    ASH,
    TRIM,
    SHADE,
    LEAD,
    GILT,
    IRON,
    OAK,
    around,
    block,
    cornice,
    panel,
    bezel,
    railings,
    figure,
)

RED, PALE, LIT, BLACK, SLATE, COOL, DIAL, HANDS = 196, 198, 201, 202, 204, 212, 214, 215


def curve(r, n=5):
    # Two arcs struck from beyond the centre line: a true pointed arch.
    q = acos(0.375)
    a = [(r * (1.6 * cos(q * i / n) - 0.6), r * 1.6 * sin(q * i / n)) for i in range(n + 1)]
    return a + [(-y, z) for y, z in a[-2::-1]]


def ring(f, x, y, z, r, w, d, ms=(TRIM,), n=5):
    a, b = curve(r, n), curve(r + w, n)
    for i in range(2 * n):
        m = ms[i % len(ms)]
        p = [(y + u, z + v) for u, v in (a[i], a[i + 1], b[i + 1], b[i])]
        f.face(*[(x, *q) for q in p], m)
        for j in (0, 2):
            f.face((x, *p[j]), (x, *p[j + 1]), (x + d, *p[j + 1]), (x + d, *p[j]), m)


def pierced(f, x, y, z, r, top, d, m, n=4):
    c = [(y + u, z + v) for u, v in curve(r, n)]
    for a, b in zip(c, c[1:]):
        f.face((x, *a), (x, *b), (x, b[0], top(b[0])), (x, a[0], top(a[0])), m)
        f.face((x, *a), (x, *b), (x + d, *b), (x + d, *a), SHADE)


def col(f, x, y, z, h, r, m=PALE):
    f.lathe(
        x,
        y,
        [
            (z, 1.7 * r),
            (z + 1.3 * r, 1.5 * r),
            (z + 1.8 * r, r),
            (z + h - 3 * r, r),
            (z + h - r, 1.8 * r),
            (z + h, 1.9 * r),
        ],
        m,
        6,
    )


def foil(f, x, y, z, r, n, t):
    # A cusped wheel: rim, petals and hub.
    bezel(f, x, y, z, r, t, TRIM, 24 if n > 6 else 10)
    if n > 6:
        for j in range(n):
            a = tau * j / n
            bezel(f, x, y + 0.76 * r * cos(a), z + 0.76 * r * sin(a), 0.175 * r, t * 0.6, TRIM, 8)
            f.rail(
                (x, y + 0.27 * r * cos(a), z + 0.27 * r * sin(a)),
                (x, y + 0.6 * r * cos(a), z + 0.6 * r * sin(a)),
                t * 0.6,
                TRIM,
            )
        bezel(f, x, y, z, 0.27 * r, t * 0.7, TRIM, 12)


def lancet(f, x, y, z, r, h, fine=True, ms=(ASH, COOL)):
    g = f.child(0, 0, 0, 0, f.key + int(abs(y * 7 + z * 13 + f.x * 3)) % 89)
    n = 5 if fine else 3
    panel(g, x - 0.04, y, z, 2 * r, h, LIT)
    c = curve(r, n)
    for a, b in zip(c, c[1:]):
        tri(
            g.p(x - 0.04, y, z + h),
            g.p(x - 0.04, y + a[0], z + h + a[1]),
            g.p(x - 0.04, y + b[0], z + h + b[1]),
            LIT,
            g.key,
        )
    ring(f, x - 0.36, y, z + h, r, 0.2, 0.36, ms, n)
    for s in (-1, 1):
        f.block(x - 0.18, y + s * (r + 0.1), z, 0.36, 0.2, h, ASH)
    f.block(x - 0.24, y, z - 0.22, 0.48, 2 * r + 0.7, 0.21, TRIM)
    for k in range(1, int(h / 1.2) + 1):
        f.block(x - 0.08, y, z + k * h / (int(h / 1.2) + 1), 0.05, 2 * r, 0.05, IRON)
    if not fine:
        return
    ring(f, x - 0.5, y, z + h, r + 0.21, 0.11, 0.5, (TRIM,), n)
    for s in (-1, 1):
        col(f, x - 0.43, y + s * (r + 0.13), z, h, 0.075)
    if r < 0.65:
        return
    f.block(x - 0.16, y, z, 0.17, 0.12, h + 0.35 * r, TRIM)
    for s in (-1, 1):
        c = curve(r / 2, 3)
        for a, b in zip(c, c[1:]):
            f.rail(
                (x - 0.17, y + s * r / 2 + a[0], z + h + a[1]),
                (x - 0.17, y + s * r / 2 + b[0], z + h + b[1]),
                0.1,
                TRIM,
            )
    foil(f, x - 0.17, y, z + h + 0.94 * r, 0.27 * r, 4, 0.09)


def finial(f, x, y, z, h, m=GILT):
    f.lathe(
        x,
        y,
        [
            (z, 0.07 * h),
            (z + 0.3 * h, 0.05 * h),
            (z + 0.38 * h, 0.15 * h),
            (z + 0.5 * h, 0.05 * h),
            (z + h, 0.01),
        ],
        m,
        6,
    )
    f.block(x, y, z + 0.66 * h, 0.05 * h, 0.36 * h, 0.05 * h, m)


def coping(f, x, y, z, half, rise, t=0.3, gilt=True):
    n = max(3, int(rise / 1.1))
    for s in (-1, 1):
        f.rail((x, y, z + rise), (x, y + s * half, z), t, TRIM)
        for j in range(1, n):
            k = j / n
            f.ball(
                x, y + s * half * k, z + rise * (1 - k) + 0.75 * t, 0.5 * t, 0.6 * t, 0.6 * t, TRIM, 5, 3
            )
    finial(f, x, y, z + rise, 5 * t, GILT if gilt else TRIM)


def pinnacle(f, x, y, z, h, r):
    f.block(x, y, z, 2 * r, 2 * r, 0.4 * h, ASH)
    f.block(x, y, z + 0.4 * h, 2.5 * r, 2.5 * r, 0.05 * h, TRIM)
    f.lathe(
        x,
        y,
        [(z + 0.45 * h, 1.2 * r), (z + 0.92 * h, 0.12 * r), (z + 0.95 * h, 0.35 * r), (z + h, 0.02)],
        COOL,
        4,
        pi / 4,
    )


def roof(f, x, y, z, half, rise, l, a=0):
    g = f.child(x, y, a, z)
    g.gable(0, 0, 0, half, rise, l, SLATE)
    for s in (-1, 1):
        for k in range(1, 6):
            t = k / 6
            g.rail(
                (0, s * half * (1 - t), rise * t + 0.03),
                (l, s * half * (1 - t), rise * t + 0.03),
                0.09,
                LEAD,
            )
    g.rail((0, 0, rise), (l, 0, rise), 0.24, LEAD)
    for j in range(int(l / 1.5)):
        g.lathe(1.5 * j + 0.7, 0, [(rise, 0.08), (rise + 0.35, 0.17), (rise + 0.75, 0.01)], IRON, 4)


def spire(f, x, y, z, r, h, m=SLATE, n=8):
    # Slate courses step inward below a leaded, gilded finial.
    rows = []
    for j in range(12):
        t = j / 12
        rows += [(z + h * t, r * (1 - t) + 0.07), (z + h * (t + 0.075), r * (0.925 - t) + 0.07)]
    f.lathe(x, y, rows + [(z + h, 0.05)], m, n, pi / n)
    finial(f, x, y, z + h - 0.2, 0.16 * h + 0.7)


def turret(f, x, y, z, r, h, cap, corbel=False):
    q = r / 0.924
    base = (
        [(z - 2.6, 0.15), (z - 1.8, 0.5 * q), (z - 1.6, 0.62 * q), (z - 0.8, 0.8 * q), (z - 0.6, 0.98 * q)]
        if corbel
        else []
    )
    f.lathe(x, y, base + [(z, q), (z + h, q)], ASH, 8, pi / 8)
    for k in (0.02, 0.34, 0.66, 0.97):
        v = z + h * k
        f.lathe(x, y, [(v, q), (v + 0.1, q + 0.17), (v + 0.25, q + 0.17), (v + 0.34, q)], TRIM, 8, pi / 8)
    g = f.child(x, y, 0, z)
    for i, e in enumerate(around(g, 8, r)):
        lancet(e, 0, 0, h * 0.74, 0.2 * r, h * 0.13, False)
        if i in (0, 1, 7):
            lancet(e, 0, 0, h * (0.12 + 0.3 * (i % 2)), 0.14 * r, h * 0.1, False)
    spire(f, x, y, z + h, q + 0.2, cap, COOL)


def arcade(f, x, y0, y1, z, h, bay, top, m=PALE):
    n = max(1, round((y1 - y0) / bay))
    w = (y1 - y0) / n
    for j in range(n + 1):
        y = y0 + j * w
        col(f, x + 0.16, y, z, h, 0.14, m)
        f.block(x + 0.16, y, z + h, 0.32, 0.32, top - h, ASH)
        if j < n:
            pierced(f, x, y + w / 2, z + h, w / 2 - 0.16, lambda _: z + top, 0.4, ASH, 3)
            ring(f, x - 0.09, y + w / 2, z + h, w / 2 - 0.16, 0.1, 0.09, (TRIM,), 3)


def bands(f, x, y, w, levels, m=COOL):
    for z in levels:
        block(f, x, y, z, w, 0.07, 0.24, m)


def chimney(f, x, y, z, h):
    f.block(x, y, z, 1.3, 2.5, h, ASH)
    for k in (0.55, 0.92):
        f.block(x, y, z + h * k, 1.6, 2.8, 0.28, TRIM)
    for j in (-1, 0, 1):
        f.lathe(x, y + 0.72 * j, [(z + h, 0.29), (z + h + 0.9, 0.22)], 199, 7)


def portal(f):
    def top(y):
        return 13.4 - abs(y)

    pierced(f, -1.4, 0, 3.9, 4.9, top, 0.1, ASH, 9)
    for k in range(6):
        r, x = 4.5 - 0.4 * k, -1.3 + 0.48 * k
        ring(f, x, 0, 3.9, r, 0.4, 0.48, (TRIM, COOL) if k % 2 else (ASH, PALE), 9)
        for s in (-1, 1):
            f.block(x + 0.24, s * (r + 0.2), 0.2, 0.48, 0.4, 3.7, ASH)
            col(f, x - 0.08, s * (r + 0.13), 0.3, 3.6, 0.105, 205 if k % 2 else PALE)
    panel(f, 1.56, 0, 0.3, 5, 3.6, BLACK)
    c = curve(2.5, 7)
    for a, b in zip(c, c[1:]):
        tri(f.p(1.56, 0, 3.9), f.p(1.56, a[0], 3.9 + a[1]), f.p(1.56, b[0], 3.9 + b[1]), BLACK, f.key)
    for s in (-1, 1):
        ring(f, 1.35, s * 1.24, 3.1, 1.05, 0.15, 0.2, (TRIM,), 5)
        for j in range(5):
            f.block(1.48, s * 1.24 + 0.41 * (j - 2), 0.4, 0.1, 0.36, 2.7, OAK)
        for z in (1, 2.5):
            f.block(1.4, s * 1.24, z, 0.07, 1.8, 0.09, GILT)
        f.block(0.1, s * 5.4, 0.2, 3, 1, 7.4, ASH)
        pinnacle(f, -0.8, s * 5.4, 7.6, 5, 0.42)
        f.face((-1.4, 0, 13.4), (1.6, 0, 13.4), (1.6, s * 5.9, 7.5), (-1.4, s * 5.9, 7.5), SLATE)
        lancet(f, 1.6, s * 7.45, 3, 0.85, 3.6)
        coping(f, 1.2, s * 7.45, 7, 1.4, 3.3, 0.18)
        # Gateway lamps
        f.lathe(-2.4, s * 6.8, [(0.2, 0.3), (0.7, 0.24), (0.9, 0.09), (3.7, 0.06), (3.9, 0.2)], IRON, 8)
        f.ball(-2.4, s * 6.8, 4.25, 0.32, 0.32, 0.4, LANTERN, 10, 6)
        finial(f, -2.4, s * 6.8, 4.6, 0.7)
    foil(f, 1.35, 0, 5.8, 0.65, 8, 0.1)
    coping(f, -1.45, 0, 7.5, 5.9, 5.9, 0.34)
    f.ball(-1.5, 0, 12, 0.12, 0.35, 0.42, GILT, 8, 5)
    for j in range(3):
        f.block(-1.35 + 0.25 * j, 0, 0.2 + 0.13 * j, 2.9 - 0.5 * j, 9 - 0.6 * j, 0.13, COOL)


def hall(f):
    # Screen, open gallery, then the great gable standing well behind.
    for s in (-1, 1):
        f.block(3.6, s * 5.8, 0.2, 4, 6.6, 13, ASH)
    f.block(3.6, 0, 11.4, 4, 5, 1.8, ASH)
    f.block(4.3, 0, 13.2, 2.6, 18.2, 3.6, SHADE)
    cornice(f, 1.6, 0, 12.6, 18.2, 0.6, True)
    arcade(f, 1.6, -9, 9, 13.25, 1.6, 1.8, 3.3, 205)
    cornice(f, 1.6, 0, 16.55, 18.2, 0.55, True)
    f.block(49, 0, 0.2, 70, 17, 25.8, ASH)
    roof(f, 14.4, 0, 26, 8.8, 12.5, 69.6)
    f.gable(13.5, 0, 26, 8.8, 13.2, 0.9, ASH)
    coping(f, 13.4, 0, 26, 8.8, 13.2, 0.45)
    cornice(f, 14, 0, 25.4, 17, 0.8, True)
    for k in range(3):
        ring(f, 13 + 0.3 * k, 0, 18.4, 4.5 - 0.35 * k, 0.35, 1 - 0.3 * k, (TRIM, COOL), 8)
    for y, r, h in ((-2.35, 0.85, 2.4), (0, 1.1, 3.3), (2.35, 0.85, 2.4)):
        lancet(f, 14, y, 17, r, h)
    f.disk(13.44, 0, 31, 2.65, 207, 24)
    foil(f, 13.3, 0, 31, 2.65, 12, 0.24)
    bezel(f, 13.3, 0, 31, 3.05, 0.2, COOL, 24)
    for s in (-1, 1):
        turret(f, 13.7, s * 9.8, 0.2, 1.75, 34, 11)
        for i in range(4):
            pinnacle(f, 13.7 + (1.7 if i % 2 else -1.7), s * 9.8 + (1.7 if i > 1 else -1.7), 31, 6.5, 0.28)
        for j in range(8):
            g = f.child(21 + 8 * j, s * 8.5, -s * pi / 2)
            lancet(g, 0, 0, 14, 1.6, 6)
            g.block(-0.8, 4, 0.2, 1.6, 1.2, 22, ASH)
            pinnacle(g, -0.8, 4, 22.2, 6, 0.5)
    # Leaded fleche: open lantern, lattice needle, gilded crown.
    g = f.child(40, 0, 0, 37)
    g.lathe(0, 0, [(-1, 2.5), (1, 2.3), (1.3, 2.5), (1.5, 2)], LEAD, 8, pi / 8)
    g.lathe(0, 0, [(1.5, 0.8), (7.4, 0.7)], BLACK, 8)
    for e in around(g, 8, 1.95):
        e.block(0, 0, 1.4, 0.24, 0.24, 5.8, LEAD)
        ring(e, 0, 0, 5.3, 0.55, 0.14, 0.2, (LEAD,), 3)
        e.lathe(-0.45, 0, [(3, 0.13), (6, 0.17), (8.8, 0.01)], LEAD, 4)
        e.rail((-0.4, 0, 6), (0.9, 0, 9.5), 0.13, LEAD)
    g.lathe(0, 0, [(7.1, 2.2), (7.5, 2.2), (7.7, 1.45), (20, 0.2)], LEAD, 8)
    for j in range(8):
        for k in range(7):
            r, q = 1.5 - 0.17 * k, 1.33 - 0.17 * k
            for d in (-1, 1):
                a, b = tau * j / 8, tau * (j + d) / 8
                g.rail(
                    (r * cos(a), r * sin(a), 7.8 + 1.7 * k),
                    (q * cos(b), q * sin(b), 9.5 + 1.7 * k),
                    0.07,
                    COOL,
                )
    g.lathe(
        0,
        0,
        [
            (19.8, 0.2),
            (20.2, 0.65),
            (20.6, 0.65),
            (21, 0.17),
            (22.5, 0.13),
            (22.7, 0.33),
            (22.9, 0.12),
            (24, 0.08),
        ],
        GILT,
        10,
    )
    finial(g, 0, 0, 23.4, 2.6)


def tower(f, y):
    g = f.child(5.7, y)
    q = 5.7 / 0.924
    g.lathe(0, 0, [(0.2, q + 0.35), (1.6, q + 0.35), (2, q), (30, q)], ASH, 8, pi / 8)
    for z in (6.5, 13.6, 18.4, 28.5, 29.8):
        g.lathe(0, 0, [(z, q), (z + 0.15, q + 0.3), (z + 0.4, q + 0.38), (z + 0.55, q)], TRIM, 8, pi / 8)
    for i, e in enumerate(around(g, 8, 5.7)):
        lancet(e, 0, 0, 20, 1.2, 5)
        coping(e, -0.35, 0, 25.2, 2.1, 5, 0.24)
        for j in range(9):
            e.block(-0.13, (j - 4) * 0.5, 17.9, 0.26, 0.22, 0.45, TRIM)
        if i in (0, 1, 7):
            lancet(e, 0, 0, 8, 0.95, 3.4)
            lancet(e, 0, 0, 2.6, 0.7, 2.2)
        pinnacle(e, 0.1, 2.35, 27, 6, 0.3)
    spire(g, 0, 0, 30.3, q + 0.15, 14)


def link(f, s):
    y = s * 13.6
    f.block(9, y, 0.2, 10, 9.4, 17.8, ASH)
    f.gable(4, y, 18, 4.7, 7.8, 0.7, ASH)
    roof(f, 4.7, y, 18, 4.6, 7.4, 10)
    coping(f, 3.9, y, 18, 4.7, 7.8)
    figure(f.child(4.2, y, 0, 26.2), 2.4, COOL)
    bands(f, 4, y, 9.4, (5.8, 12, 17.7))
    for k in (-1, 1):
        lancet(f, 4, y - s * 1.4 + k * 1.3, 7, 0.68, 2.6)
        lancet(f, 4, y - s * 1.4 + k * 1.3, 13.2, 0.68, 2)
    turret(f, 2.6, s * 17, 0.2, 1.8, 19, 6)


def flank(f, y0, y1, cloister):
    w, y = y1 - y0, (y0 + y1) / 2
    f.block(6.5, y, 0.2, 13, w, 19.8, ASH)
    bands(f, 0, y, w, (1.2, 4.2, 9.9, 11.7), COOL)
    block(f, 0, y, 14.9, w, 0.05, 3.4, RED)
    for z, k in ((7, 0.5), (14.1, 0.6), (19.2, 0.9)):
        cornice(f, 0, y, z, w, k, z > 14)
    n = round(w / 3.4)
    for j in range(n):
        v = y0 + w * (j + 0.5) / n
        lancet(f, 0, v, 8.7, 1.1, 2.7)
        for s in (-1, 1):
            lancet(f, -0.05, v + s * 0.76, 15.4, 0.42, 1.8, False, (PALE, RED))
        lancet(f, 0, v, 2, 0.8, 2.2, False)
    if cloister:
        arcade(f, -2.3, y0, y1, 1, 2.6, 2.6, 5.2, RED)
        f.block(-2.1, y, 0.2, 0.5, w, 0.8, COOL)
        railings(f, -2.1, y, 1, w, 1.2, 0.3)
        f.face((-2.4, y0, 6.2), (-2.4, y1, 6.2), (0, y1, 6.9), (0, y0, 6.9), LEAD)
    roof(f, 6.5, y0, 20, 6.6, 7, w, pi / 2)
    chimney(f, 4, y0 + w * 0.3, 22, 9)


def pavilion(f, y, w, side):
    f.block(6.2, y, 0.2, 13.6, w, 25.8, ASH)
    f.gable(-0.6, y, 26, w / 2, 9.5, 0.7, ASH)
    roof(f, 0.1, y, 26, w / 2, 9.2, 13)
    coping(f, -0.7, y, 26, w / 2, 9.5, 0.36)
    f.disk(-0.65, y, 29.3, 1.35, 207, 20)
    foil(f, -0.75, y, 29.3, 1.35, 8, 0.14)
    bands(f, -0.6, y, w, (4, 11, 17.4, 23.8))
    for z in (6.7, 13.4, 19.2, 25.3):
        cornice(f, -0.6, y, z, w, 0.55, z > 19)
    for z, h in ((2, 2.6), (8.2, 2.8), (14.6, 2.6), (20.6, 2.2)):
        for k in (-1, 1):
            lancet(f, -0.6, y + k * w * 0.21, z, 0.9, h)
    turret(f, -0.3, y + side * w / 2, 12, 1.65, 15, 8, True)


def clocktower(f):
    y = -85.2
    f.block(5.5, y, 0.2, 11, 11, 34.8, ASH)
    c = f.child(5.5, y)
    for e in around(c, 4, 5.5):
        for z in (7, 14, 21, 34.2):
            cornice(e, 0, 0, z, 11, 0.7, z > 20)
        bands(e, 0, 0, 11, (4, 11, 18, 32), RED)
        for k in (-1, 1):
            lancet(e, 0, 2.2 * k, 24, 1.3, 5)
            lancet(e, 0, 2.2 * k, 9, 1, 2.6)
        coping(e, -0.3, 0, 33.8, 3, 5)
        e.gable(-0.2, 0, 34.8, 2.4, 4, 2.5, ASH)
        pinnacle(e, 0.3, 5.2, 33, 8, 0.6)
    spire(c, 0, 0, 35, 7.2, 13, SLATE, 4)
    # Projecting double-faced clock above the Strand.
    f.block(-1.5, y, 16, 2.6, 0.9, 2.7, 218)
    f.gable(-2.8, y, 18.7, 0.65, 1.2, 2.6, GILT)
    f.lathe(-1.5, y, [(14.9, 0.05), (15.4, 0.3), (16, 0.6)], GILT, 8)
    for s in (-1, 1):
        d = f.child(-1.5, y + s * 0.46, -s * pi / 2, 17.35)
        d.disk(-0.03, 0, 0, 1.12, DIAL, 32)
        bezel(d, -0.06, 0, 0, 1.15, 0.12, GILT, 32)
        for j in range(12):
            a = tau * j / 12
            d.rail((-0.06, 0.82 * cos(a), 0.82 * sin(a)), (-0.06, cos(a), sin(a)), 0.05, HANDS)
        for a, r in ((1.05, 0.55), (-0.9, 0.85)):
            d.rail((-0.1, 0, 0), (-0.1, -r * sin(a), r * cos(a)), 0.07, HANDS)


def rear(f):
    for y in (43, -85):
        f.block(60.5, y, 0.2, 95, 11.6, 19.8, ASH)
        roof(f, 13, y, 20, 6, 7, 95)
        for s in (-1, 1):
            g = f.child(60.5, y + s * 5.8, -s * pi / 2)
            cornice(g, 0, 0, 19.2, 95, 0.8)
            bands(g, 0, 0, 95, (7, 13.4), RED)
            for j in range(17):
                for z in (3, 9.2, 15):
                    lancet(g, 0, 5.4 * (j - 8), z, 1, 2.2, False)
        for x in (32, 58, 84):
            chimney(f, x, y, 24, 7)
    f.block(114, -21, 0.2, 12, 140, 21.8, ASH)
    roof(f, 114, -91, 22, 6.2, 8, 140, pi / 2)
    for x, a in ((120, pi), (108, 0)):
        g = f.child(x, -21, a)
        cornice(g, 0, 0, 21.2, 140, 0.8)
        for j in range(23):
            for z in (3, 9.5, 16):
                lancet(g, 0, 5.2 * (j - 11), z, 1.05, 2.4, False)
    for y in (-60, -21, 18):
        chimney(f, 114, y, 27, 7)


def draw():
    f = Frame(-1982.7, 406.45, pi / 2 + 0.327, key=2701)
    portal(f)
    hall(f)
    for s in (-1, 1):
        link(f, s)
        tower(f, s * 24)
    flank(f, 29.5, 39.5, False)
    pavilion(f, 44.2, 9.4, -1)
    flank(f, -43, -29.5, True)
    pavilion(f, -48.5, 11, 1)
    flank(f, -79.7, -54, True)
    clocktower(f)
    rear(f)
    # Western return facing the island church, including the quoin stack.
    g = f.child(6.17, 48.9, -pi / 2)
    for z in (4, 11, 17.4, 23.8):
        bands(g, -0.025, 0, 13.57, [z], RED)
    for z, h in ((2, 2.6), (8.2, 2.8), (14.6, 2.6), (20.6, 2.2)):
        for i in (-1, 0, 1):
            lancet(g, -0.037, 3.782 * i, z, 1.02, h)
        cornice(g, -0.027, 0, z + 4.417, 13.55, 0.582)
    for i in (-1, 1):
        g.block(-0.121, i * 6.25, 0.2, 0.841, 0.847, 26.54, COOL)
        pinnacle(g, -0.121, i * 6.25, 26.53, 5.454, 0.489)
    chimney(g, 2.06, 3.171, 27, 9.035)
