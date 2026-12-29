# Design contribution, Claude Opus 5.6
from math import cos, sin, pi, tau

from mesh import tri
from bank_forms import Frame
from wren import TRIM, SHADE, LEAD, PANE, OAK, block as B, cornice, bezel, clock, figure

S, A, GOLD, BLUE = 211, 212, 217, 215


def win(f, x, y, z, r, h, k=1.0, t=0.25, n=3, orders=2, m=PANE, foil=True):
    """Pointed opening: glass, stepped orders with returns, mullions and tracery."""

    def edge(q):
        row = [(y - q, z)]
        for j in range(13):
            a = pi / 3 * (1 - abs(j - 6) / 6)
            u = q * (2 * cos(a) - 1) * (-1 if j < 6 else 1)
            row.append((y + u, z + h + 2 * q * k * sin(a)))
        return row + [(y + q, z)]

    e = edge(r)
    c = f.p(x - 0.04, y, z + h * 0.5)
    for a, b in zip(e, e[1:] + e[:1]):
        tri(c, f.p(x - 0.04, *a), f.p(x - 0.04, *b), m, f.key)
    for i in range(orders):
        p, q = edge(r + i * t), edge(r + (i + 1) * t)
        d = x - 0.22 - 0.2 * i
        mat = SHADE if i % 2 else TRIM
        for j in range(len(p) - 1):
            a, b, u, v = p[j], p[j + 1], q[j], q[j + 1]
            f.face((d, *a), (d, *b), (d, *v), (d, *u), mat)
            f.face((d + 0.21, *a), (d + 0.21, *b), (d, *b), (d, *a), mat)
            if i == orders - 1:
                f.face((d, *u), (d, *v), (x, *v), (x, *u), mat)
    B(f, x, y, z - 0.25, 2 * (r + orders * t), 0.3 + 0.2 * orders, 0.25, TRIM)
    if n < 2:
        return
    s = 2 * r / n
    for j in range(1, n):
        u = j * s - r
        top = k * max(0, 4 * r * r - (abs(u) + r) ** 2) ** 0.5
        B(f, x - 0.05, y + u, z, 0.13, 0.13, h + top * 0.97, TRIM)
    for j in range(n):
        u = y - r + j * s
        for v in (u, u + s):
            f.rail((x - 0.13, v, z + h - s * 0.6), (x - 0.13, u + s / 2, z + h + s * 0.15), 0.1, TRIM)
    for j in range(1, int(h / 2.6) + 1):
        B(f, x - 0.05, y, z + j * h / (int(h / 2.6) + 1), 2 * r, 0.12, 0.12, TRIM)
    if foil:
        bezel(f, x - 0.15, y, z + h + r * k * 0.7, r * 0.36, 0.12, TRIM, 8)


def pinnacle(f, x, y, z, w, h, m=A, levels=3):
    f.block(x, y, z, w, w, h * 0.38, m)
    for a in (0, pi / 2):
        f.child(x, y, a).gable(-0.6 * w, 0, z + 0.3 * h, 0.5 * w, 0.8 * w, 1.2 * w, TRIM)
    f.lathe(x, y, [(z + 0.38 * h, 0.66 * w), (z + 0.94 * h, 0.07 * w)], m, 4, pi / 4)
    for i in range(levels):
        q = (i + 0.7) / (levels + 0.6)
        r = 0.66 * w * (1 - q) + 0.09 * w
        for j in range(4):
            a = pi / 4 + j * pi / 2
            f.block(
                x + r * cos(a),
                y + r * sin(a),
                z + h * (0.38 + 0.56 * q),
                0.19 * w,
                0.19 * w,
                0.17 * w,
                TRIM,
                a,
            )
    f.lathe(x, y, [(z + 0.92 * h, 0.05 * w), (z + 0.96 * h, 0.2 * w), (z + h, 0.02 * w)], TRIM, 4)


def parapet(f, x, y, z, w, h=1.2, crown=True):
    B(f, x, y, z, w, 0.35, 0.2, TRIM)
    B(f, x, y, z + h - 0.16, w, 0.35, 0.16, TRIM)
    n = max(2, int(w / 0.7))
    for j in range(n):
        v = y + w * ((j + 0.5) / n - 0.5)
        B(f, x - 0.06, v, z + 0.2, 0.2, 0.18, h - 0.36, A)
        if crown and j % 2 == 0:
            B(f, x, v, z + h, 0.62, 0.3, 0.45, A)
            f.gable(x - 0.33, v, z + h + 0.45, 0.36, 0.3, 0.36, TRIM)


def panels(f, x, y, z, w, h, n):
    s = w / n
    for j in range(n + 1):
        B(f, x, y - w / 2 + j * s, z, 0.16, 0.18, h, TRIM)
    for j in range(n):
        u = y - w / 2 + j * s
        for v in (u, u + s):
            f.rail((x - 0.1, v, z + h - s), (x - 0.1, u + s / 2, z + h - 0.1), 0.13, TRIM)
    B(f, x, y, z + h, w + 0.25, 0.3, 0.2, SHADE)


def fly(f, y, x0, z0, x1, z1, w=0.5):
    f.rail((x0, y, z0), (x1, y, z1), w + 0.12, TRIM)
    row = []
    for j in range(6):
        t = j / 5
        row.append(
            (
                x0 + (x1 - x0) * t,
                z0 + (z1 - z0) * t,
                z0 - 1.8 + (z1 - z0 + 1.2) * (0.6 * t + 0.4 * sin(t * pi / 2)),
            )
        )
    for (a, b, c), (d, e, g) in zip(row, row[1:]):
        for v in (y - w / 2, y + w / 2):
            f.face((a, v, c), (d, v, g), (d, v, e), (a, v, b), S)
        f.face((a, y - w / 2, c), (d, y - w / 2, g), (d, y + w / 2, g), (a, y + w / 2, c), SHADE)


def pier(f, y, inset):
    for z, h, d, w in [(0, 1.3, 3.3, 1.75), (1.3, 7, 2.9, 1.45), (8.3, 5.5, 2.3, 1.3), (13.8, 5, 1.7, 1.2)]:
        B(f, 0, y, z, w, d, h, S)
        B(f, 0, y, z + h - 0.12, w + 0.2, d + 0.16, 0.2, TRIM)
    panels(f, -2.3, y, 9, 0.9, 4, 1)
    pinnacle(f, -0.9, y, 18.9, 1.25, 5.6)
    fly(f, y, -0.3, 18.2, inset, 24.2)
    fly(f, y, -0.3, 21.4, inset, 29.3)
    B(f, inset, y, 19, 0.9, 0.55, 13, TRIM)


def bay(f, w, inset):
    """One bay of aisle, gallery, flying buttress and clerestory."""
    win(f, 0, 0, 3.2, 1.35, 4.6)
    win(f, 0, 0, 11.6, 1.25, 0.9, 1, 0.22, 3, 1)
    B(f, 0, 0, 0, w, 0.35, 1.2, SHADE)
    B(f, 0, 0, 10.6, w, 0.28, 0.25, TRIM)
    B(f, 0, 0, 16.1, w, 0.45, 0.4, TRIM)
    parapet(f, 0, 0, 16.5, w, 1)
    f.face((0, -w / 2, 16.6), (0, w / 2, 16.6), (inset, w / 2, 19.3), (inset, -w / 2, 19.3), LEAD)
    win(f, inset, 0, 20.2, 1.6, 6.3, 1, 0.25, 2)
    B(f, inset, 0, 31.2, w, 0.5, 0.45, TRIM)
    parapet(f, inset, 0, 31.7, w, 1)
    pier(f, -w / 2, inset)


def roof(f, x, z, half, rise, length):
    f.gable(x, 0, z, half, rise, length, 204)
    f.rail((x, 0, z + rise), (x + length, 0, z + rise), 0.3, LEAD)
    for j in range(int(length / 1.5) + 1):
        for s in (-1, 1):
            f.rail((x + j * 1.5, s * half, z + 0.04), (x + j * 1.5, 0, z + rise + 0.04), 0.1, LEAD)


def rose(f, x, z, r, n=16):
    f.disk(x - 0.05, 0, z, r, PANE, 40)
    for q, w in [(1.05, 0.5), (0.97, 0.22), (0.63, 0.16), (0.2, 0.18)]:
        bezel(f, x - 0.22, 0, z, r * q, w, TRIM, 32 if q > 0.5 else 12)
    for j in range(n):
        a = tau * j / n
        c, s = cos(a), sin(a)
        f.rail(
            (x - 0.16, r * 0.2 * c, z + r * 0.2 * s), (x - 0.16, r * 0.97 * c, z + r * 0.97 * s), 0.14, TRIM
        )
        b = a + pi / n
        bezel(f, x - 0.18, r * 0.81 * cos(b), z + r * 0.81 * sin(b), r * 0.125, 0.09, TRIM, 8)
        for e in (a, a + tau / n):
            f.rail(
                (x - 0.18, r * 0.5 * cos(e), z + r * 0.5 * sin(e)),
                (x - 0.18, r * 0.62 * cos(b), z + r * 0.62 * sin(b)),
                0.1,
                TRIM,
            )
    f.disk(x - 0.3, 0, z, r * 0.1, GOLD, 12)


def gable(f, x, z, half, rise, depth=0.8, m=S):
    f.gable(x - depth, 0, z, half, rise, depth, m)
    n = max(3, int(rise / 0.9))
    for s in (-1, 1):
        f.rail((x - depth, s * half, z), (x - depth, 0, z + rise), 0.28, TRIM)
        for j in range(1, n):
            t = j / n
            f.block(x - depth, s * half * (1 - t), z + rise * t + 0.1, 0.26, 0.26, 0.32, TRIM)


def cross(f, x, z, h):
    f.block(x, 0, z, 0.16, 0.16, h, GOLD)
    f.block(x, 0, z + h * 0.6, 0.16, h * 0.62, 0.16, GOLD)


def tower(f, s):
    t = f.child(6.5, 10.9 * s)
    t.block(0, 0, 0, 13, 13, 34, A)
    t.block(0, 0, 34, 11.8, 11.8, 26, A)
    for a in (0, -s * pi / 2, pi):
        g = t.child(-6.5 * cos(a), -6.5 * sin(a), a)
        win(g, 0, 0, 5.8, 1.35, 5.4, 1, 0.25, 2)
        win(g, 0, 0, 15.7, 1.65, 1.7, 1, 0.25, 4, 2, 202)
        for y, z in [(-0.72, 17), (0.72, 17), (0, 18.3)]:
            bezel(g, -0.2, y, z, 0.6, 0.15, TRIM, 10)
        win(g, 0, 0, 21.4, 1.5, 6.7, 1, 0.28, 3, 3)
        for y in (-4.7, 4.7):
            B(g, 0, y, 0, 3.7, 1.15, 5, A)
            B(g, 0, y, 5, 3.4, 0.85, 28.3, A)
            for z, h in [(5.4, 6.4), (12.6, 7.4), (21, 4.4), (26.2, 6)]:
                panels(g, -0.85, y, z, 3.1, h, 3)
            cornice(g, -0.85, y, 33.1, 3.5, 0.9)
            parapet(g, -0.95, y, 34.1, 3.6, 1.4, False)
        for z in (5, 14.7, 20.7):
            B(g, 0, 0, z, 6, 0.4, 0.28, TRIM)
        cornice(g, 0, 0, 33.1, 12.8, 1, True)
        parapet(g, -0.2, 0, 34.1, 5.8, 1.1, False)
    for k in range(4):
        a = k * pi / 2
        g = t.child(-5.9 * cos(a), -5.9 * sin(a), a)
        if s > 0 and k in (0, 3):
            clock(g.child(-0.35, 0, 0, 37.9), 2.25)
        else:
            g.disk(-0.1, 0, 37.9, 2.25, TRIM, 28)
            bezel(g, -0.2, 0, 37.9, 2.2, 0.3, TRIM, 24)
            bezel(g, -0.2, 0, 37.9, 1.25, 0.2, SHADE, 16)
            for j in range(12):
                b = j * tau / 12
                g.rail((-0.2, 0, 37.9), (-0.2, 1.2 * cos(b), 37.9 + 1.2 * sin(b)), 0.12, SHADE)
        for v in (-1, 1):
            g.rail((-0.4, v * 2.6, 41.1), (-0.5, 0, 42.6), 0.5, TRIM)
            g.ball(-0.4, v * 1.7, 43.2, 0.35, 0.8, 0.45, TRIM, 8, 4)
        g.ball(-0.6, 0, 42.8, 0.4, 0.5, 0.8, TRIM, 8, 5)
        win(g, 0, 0, 44.9, 1.6, 5.7, 1, 0.3, 3, 3, 202)
        for j in range(12):
            B(g, -0.02, 0, 45.2 + j * 0.46, 3.1, 0.1, 0.15, LEAD)
        for v in (-1, 1):
            g.rail((-0.7, v * 2.6, 51.7), (-0.7, 0, 56.2), 0.3, TRIM)
        pinnacle(g, -0.4, 0, 55.7, 0.6, 3)
        panels(g, 0, 0, 54.6, 5.4, 4, 6)
        for y in (-4.35, 4.35):
            B(g, 0, y, 34, 3.1, 0.75, 25.4, A)
            for z, h in [(35.8, 4.7), (42.1, 2), (45.6, 6), (53.2, 5.6)]:
                panels(g, -0.75, y, z, 1.9, h, 1)
            for z in (41, 44.3, 52.1):
                cornice(g, -0.75, y, z, 3.1, 0.6)
            cornice(g, -0.75, y, 59, 3.1, 0.9)
        for z in (44.3, 59):
            cornice(g, 0, 0, z, 6, 0.7)
        parapet(g, -0.2, 0, 60, 6, 1.4)
        t.block(4.9 * cos(a + pi / 4) * 1.414, 4.9 * sin(a + pi / 4) * 1.414, 59.9, 2.7, 2.7, 1.9, A)
        pinnacle(t, 4.9 * cos(a + pi / 4) * 1.414, 4.9 * sin(a + pi / 4) * 1.414, 61.8, 1.6, 6.4, A, 6)


def west(f):
    f.block(6.6, 0, 0, 12, 9.2, 36, A)
    B(f, 0.6, 0, 0, 8.8, 1.4, 14.2, A)
    win(f, 0.6, 0, 15, 3.35, 10.2, 0.72, 0.28, 7, 3)
    win(f, -0.8, 0, 0.3, 1.25, 2.6, 0.9, 0.3, 2, 5, OAK, False)
    for j in range(10):
        y = (j - 4.5) * 0.84
        figure(f.child(-1.1, y, 0, 7.5), 2.2, TRIM)
        B(f, -0.8, y, 7.1, 0.7, 0.7, 0.35, SHADE)
        pinnacle(f, -1.1, y, 10, 0.5, 1.9, TRIM, 1)
        B(f, -0.8, y, 12.9, 0.6, 0.15, 0.85, GOLD if j % 2 else BLUE)
        B(f, -0.95, y, 13.1, 0.3, 0.08, 0.45, BLUE if j % 2 else GOLD)
    for z in (6.9, 12.2, 13.9):
        cornice(f, -0.8, 0, z, 8.8, 0.5)
    for s in (-1, 1):
        for y in (3.35, 4.05):
            figure(f.child(-1.1, s * y, 0, 3.6), 2, TRIM)
            B(f, -0.8, s * y, 3.2, 0.6, 0.6, 0.35, SHADE)
        for z, h, d in [(0, 13, 2.2), (13, 9, 1.7), (22, 7, 1.3)]:
            B(f, 0.3, s * 5, z, 1.3, d, h, A)
            pinnacle(f, 0.3 - d + 0.35, s * 5, z + h, 0.75, 4, TRIM, 4)
            figure(f.child(-d - 0.1, s * 5, 0, z + h - 3), 2.1, TRIM)
    cornice(f, 0.4, 0, 33.1, 8.8, 1, True)
    parapet(f, 0.4, 0, 34.2, 8.8, 1.7, False)
    gable(f, 2.4, 35.9, 4.4, 6.4, 0.8, A)
    win(f, 1.6, 0, 36.6, 0.8, 1, 1, 0.2, 2, 2)
    cross(f, 2, 42.3, 1.9)


def transept(f, s):
    c = f.child(83, 0, -s * pi / 2)
    c.block(-25.5, 0, 0, 19, 23, 16.6, S)
    c.block(-20.5, 0, 16, 29, 12.6, 16, S)
    roof(c, -34.6, 32, 6.3, 10, 34)
    for y in (19.3, 25.5, 31.7):
        bay(f.child(71.5, s * y), 6.1, 5.2)
        bay(f.child(94.5, s * y, pi), 6.1, 5.2)
    g = c.child(-35, 0)
    # Three deep portals with sculpted tympana and steep gables.
    for y, r, h in [(-8.6, 1.2, 3), (0, 2, 3.6), (8.6, 1.2, 3)]:
        q = g.child(0, y)
        gable(q, -0.05, h + 1.6, r + 2, r * 1.9 + 2.2, 0.6)
        B(q, 0, 0, 0, 2 * r + 3.4, 0.7, h + 1.6, S)
        win(q, -0.7, 0, 0.2, r, h, 1, 0.27, 2, 5, OAK, False)
        B(q, -0.72, 0, h, 2 * r, 0.16, 0.22, GOLD)
        for j in range(5 if r > 1.5 else 3):
            v = (j - (2 if r > 1.5 else 1)) * 0.5
            figure(q.child(-0.95, v, 0, h + 0.22), 1.6 - abs(v) * 0.6, TRIM)
        for v in (-1, 1):
            figure(q.child(-1.8, v * (r + 0.9), 0, 1.3), 1.9, TRIM)
    for j in range(6):
        win(g, 0, (j - 2.5) * 1.75, 13.6, 0.55, 3, 1, 0.16, 1, 2)
    panels(g, 0, 0, 10.8, 10.6, 2.2, 12)
    for z in (10.4, 13.1, 18.7, 30.7):
        cornice(g, 0, 0, z, 11, 0.6)
    rose(g, 0, 24.9, 4.85)
    for y in (-1, 1):
        for z in (20.3, 29.5):
            bezel(g, -0.12, y * 4.5, z, 0.6, 0.16, TRIM, 10)
        win(g, 0, y * 8.8, 10.6, 1.1, 2.6)
        parapet(g, 0, y * 9, 16.5, 5, 1)
        for v, w, d, h in [(6.1, 1.9, 2.4, 31), (11.2, 1.5, 2, 18)]:
            B(g, 0, y * v, 0, w + 0.3, d + 0.4, 8, S)
            B(g, 0, y * v, 8, w, d, h - 8, S)
            for z in range(9, h - 3, 6):
                panels(g, -d, y * v, z, w - 0.3, 4.8, 2)
            pinnacle(g, -d / 2, y * v, h, w, 9 if h > 20 else 6, S, 5)
        fly(g, y * 11, -0.3, 18, 0.4, 19)
    gable(g, 0, 31.7, 6, 10.8)
    q = g.child(-0.8, 0)
    win(q, 0, 0, 33, 0.9, 2.2, 1, 0.2, 2, 2)
    for y in (-2.6, 2.6):
        win(q, 0, y, 32.6, 0.5, 1.2, 1, 0.16, 1, 1)
    cross(g, -0.5, 42.5, 1.9)


def turret(f, y):
    f.lathe(
        -0.5,
        y,
        [
            (0, 1.25),
            (1.4, 1.2),
            (1.6, 0.98),
            (17, 0.95),
            (17.2, 1.2),
            (17.5, 0.95),
            (18.4, 1.02),
            (19.2, 0.72),
            (20, 0.25),
            (21.2, 0.07),
        ],
        S,
        8,
        pi / 8,
    )
    for z in (5, 9.4, 13.4):
        f.lathe(-0.5, y, [(z, 1), (z + 0.12, 1.16), (z + 0.3, 1)], TRIM, 8, pi / 8)
    f.block(-0.5, y, 21, 0.07, 0.07, 1.3, GOLD)
    f.block(-0.5, y + 0.25, 21.8, 0.05, 0.5, 0.35, GOLD)


def ladybay(f, w, inset, cw):
    win(f, 0, 0, 2.6, w * 0.31, 6.8, 0.65, 0.2, 5, 2)
    panels(f, 0, 0, 0.2, w - 1.8, 1.9, 5)
    panels(f, 0, 0, 11.4, w - 1.6, 1.6, 6)
    parapet(f, 0, 0, 13.3, w - 1.6, 1.1)
    win(f, inset, 0, 16, cw * 0.33, 5.8, 0.7, 0.16, 3, 2)
    panels(f, inset, 0, 23.8, cw, 1.6, 4)
    parapet(f, inset, 0, 25.7, cw, 1.1)
    turret(f, -w / 2)
    fly(f, -w / 2, 0, 17, inset, 23.4, 0.35)
    pinnacle(f, inset - 0.2, -w / 2 * cw / w, 25.6, 0.65, 4)


def lady(f):
    f.block(132.75, 0, 0, 21.5, 25, 13.4, S)
    f.block(132.75, 0, 13, 21.5, 12, 12.8, S)
    f.lathe(143.5, 0, [(0, 12.5), (13.4, 12.5)], S, 16)
    f.lathe(143.5, 0, [(13.3, 6), (25.8, 6)], S, 16)
    f.lathe(143.5, 0, [(25.8, 5.7), (28.6, 0.1)], LEAD, 16)
    roof(f, 122, 25.8, 5.7, 2.8, 21.5)
    for s in (-1, 1):
        for i in range(4):
            ladybay(f.child(124.69 + 5.375 * i, s * 12.5, -s * pi / 2), 5.375, 6.5, 5.375)
    for i in range(8):
        a = -pi / 2 + (i + 0.5) * pi / 8
        ladybay(f.child(143.5 + 12.26 * cos(a), 12.26 * sin(a), a + pi), 4.88, 6.37, 2.34)


def draw():
    f = Frame(-3054.55, -1166.1, -0.091, key=2711)
    west(f)
    for s in (-1, 1):
        tower(f, s)
        transept(f, s)
        for i in range(10):
            bay(f.child(16.05 + 6.1 * i, s * 16, -s * pi / 2), 6.1, 9.5)
        for i in range(4):
            bay(f.child(97.8 + 6.1 * i, s * 16, -s * pi / 2), 6.1, 9.5)
    f.block(67, 0, 0, 110, 32, 16.6, S)
    f.block(66, 0, 16, 108, 13, 16, S)
    roof(f, 3, 32, 6.4, 10, 117)
    f.lathe(120, 0, [(16, 6.5), (32, 6.5)], S, 16)
    f.lathe(120, 0, [(32, 6.4), (42, 0.1)], 204, 16)
    for i in range(6):
        a = -pi / 2 + (i + 1.5) * pi / 8
        g = f.child(120 + 6.37 * cos(a), 6.37 * sin(a), a + pi)
        win(g, 0, 0, 27, 0.7, 2.6, 1, 0.18, 2, 1)
        parapet(g, 0, 0, 31.7, 2.5, 1)
    # Low crossing lantern
    f.block(83, 0, 32, 13.4, 13.4, 10.5, S)
    f.lathe(83, 0, [(43, 9.2), (46, 0.2)], LEAD, 4, pi / 4)
    for k in range(4):
        a = k * pi / 2
        g = f.child(83 - 6.7 * cos(a), -6.7 * sin(a), a)
        for y in (-4.9, 4.9):
            win(g, 0, y, 37.2, 0.8, 2.6, 1, 0.2, 2, 1)
        cornice(g, 0, 0, 42, 13.4, 0.7)
        parapet(g, 0, 0, 42.7, 13.4, 1)
        pinnacle(g, 0.3, 6.4, 42, 1, 4.5, S)
    lady(f)
