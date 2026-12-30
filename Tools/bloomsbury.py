from math import atan2, cos, sin, pi, hypot, tau
from mesh import tri, loft
from bank_forms import ROOF, GLASS, LANTERN, PALE
from wren import ASH, TRIM, LEAD, SHADE, BRONZE, GILT, OAK, figure


def span(f, x0, x1, y0, y1, z0, z1, m=ASH):
    f.block((x0 + x1) / 2, (y0 + y1) / 2, z0, abs(x1 - x0), abs(y1 - y0), z1 - z0, m)


def ionic(f, x, y, a=0):
    g = f.child(x, y, a, 2.7)
    g.block(0, 0, 0, 2.05, 2.05, 0.32, TRIM)
    g.lathe(0, 0, [(0.32, 0.98), (0.5, 0.98), (0.57, 0.83), (0.68, 0.83), (0.75, 0.91), (0.88, 0.86)], TRIM)
    rows = []
    for z, r in [(0.88, 0.76), (5.4, 0.735), (13.02, 0.63)]:
        ring = []
        for i in range(40):
            q = r * (0.9 if i % 2 else 1)
            ring.append(g.p(q * cos(i * tau / 40), q * sin(i * tau / 40), z))
        rows.append(ring)
    loft(rows, ASH, g.key)
    g.lathe(0, 0, [(13, 0.65), (13.12, 0.69), (13.36, 0.84)], TRIM)
    g.block(0, 0, 13.34, 1.42, 1.4, 0.32, TRIM)
    for s in (-1, 1):
        for r, d, n in [(0.43, 0.75, 10), (0.28, 0.82, 10), (0.1, 0.89, 6)]:
            g.limb((-d, s * 0.71, 13.23), (d, s * 0.71, 13.23), r, r, TRIM, n)
    g.block(0, 0, 13.66, 1.62, 1.72, 0.34, TRIM)


def crown(f, x0, x1, y0, y1, rich=True, top=True):
    parts = [(0, 1.15, 0, ASH), (1.15, 1.35, 0.16, TRIM), (1.35, 2.4, 0.01, ASH)]
    parts += [(2.4, 2.8, 0.26, TRIM), (2.8, 3.08, 0.76, TRIM), (3.08, 3.3, 0.9, TRIM)]
    if rich:
        parts += [(0.4, 0.78, 0.05, ASH), (0.78, 1.15, 0.1, ASH)]
    if top:
        parts.append((3.3, 4, 0.08, ASH))
    for a, b, e, m in parts:
        span(f, x0 - e, x1 + e, y0 - e, y1 + e, 16.7 + a, 16.7 + b, m)


def teeth(f, x, y, dx, dy, length):
    for i in range(int(length / 0.55) + 1):
        f.block(x + dx * i * 0.55, y + dy * i * 0.55, 19.18, 0.29, 0.29, 0.3, TRIM)


def window(f, x, y, a, z, w, h, rich=False):
    g = f.child(x, y, a, z)
    g.block(-0.02, 0, 0, 0.1, w, h, GLASS)
    g.block(-0.12, 0, -0.24, 0.36, w + 0.8, 0.24, TRIM)
    g.block(-0.08, 0, h, 0.3, w + 0.62, 0.34, TRIM)
    g.block(-0.06, 0, 0, 0.1, 0.09, h, SHADE)
    if rich:
        for s in (-1, 1):
            g.block(-0.08, s * (w / 2 + 0.15), 0, 0.28, 0.3, h, TRIM)
        for t in (0.33, 0.67):
            g.block(-0.06, 0, h * t, 0.1, w, 0.08, SHADE)
        g.block(-0.2, 0, h + 0.34, 0.56, w + 0.95, 0.18, TRIM)


def skylit(f, x, y, a, half, rise, length):
    g = f.child(x, y, a, 20.68)
    g.gable(0, 0, 0, half, rise, length, ROOF)
    w = half * 0.42
    base = rise * 0.62
    g.block(length / 2, 0, base, length - 4, w * 2, rise * 0.38 + 0.55, GLASS)
    g.gable(2, 0, rise + 0.55, w + 0.12, 0.8, length - 4, GLASS)
    g.rail((1.9, 0, rise + 1.38), (length - 1.9, 0, rise + 1.38), 0.18, LEAD)
    for s in (-1, 1):
        g.rail((1.9, s * w, rise + 0.55), (length - 1.9, s * w, rise + 0.55), 0.2, LEAD)
    n = max(2, int((length - 4) / 3))
    for i in range(n + 1):
        u = 2 + (length - 4) * i / n
        g.block(u, 0, base, 0.12, w * 2 + 0.1, rise * 0.38 + 0.6, PALE)


def edge(s):
    s %= 80
    if s < 24:
        return -38, -48 + 4 * s
    if s < 40:
        return -38 + 4.375 * (s - 24), 48
    if s < 64:
        return 32, 48 - 4 * (s - 40)
    return 32 - 4.375 * (s - 64), -48


def foster(f):
    grid = []
    for i in range(9):
        row = []
        for j in range(80):
            x, y = edge(j + (i % 2) / 2)
            a, d, t = atan2(y, x), hypot(x, y) - 22, i / 8
            r = 22 + d * t
            z = 20.8 + 1.5 * (1 - t) + min(4.2, 0.15 * d) * sin(pi * t)
            row.append((r * cos(a), r * sin(a), z))
        grid.append(row)
    for i in range(9):
        for j in range(80):
            a, b = grid[i][j], grid[i][(j + 1) % 80]
            f.rail(a, b, 0.32 if i in (0, 8) else 0.14, PALE)
            if i == 8:
                continue
            c, d = grid[i + 1][j], grid[i + 1][(j + 1) % 80]
            faces = [(a, d, c), (a, b, d)] if i % 2 else [(a, b, c), (b, d, c)]
            for points in faces:
                tri(*[f.p(*p) for p in points], GLASS, f.key)
            f.rail(a, c, 0.14, PALE)
            f.rail(a if i % 2 else b, d if i % 2 else c, 0.14, PALE)


def reading_room(f):
    f.lathe(
        0,
        0,
        [(2.4, 22.3), (3.3, 22.3), (3.3, 22), (20.4, 22), (20.6, 22.3), (21.3, 22.4), (21.5, 22)],
        TRIM,
        60,
    )
    f.lathe(0, 0, [(21.5, 21.9), (24, 21.9), (24.1, 22.3), (24.5, 22.3), (24.6, 20.8), (25, 20.5)], ASH, 60)
    curve = [(24.9 + 9.6 * sin(i * pi / 18), 20.4 * cos(i * pi / 18)) for i in range(9)]
    f.lathe(0, 0, curve, LEAD, 60)
    for i in range(20):
        t = i * tau / 20
        for (z, r), (v, q) in zip(curve[::2], curve[2::2]):
            f.rail((r * cos(t), r * sin(t), z + 0.04), (q * cos(t), q * sin(t), v + 0.04), 0.24, LEAD)
        u = t + pi / 20
        g = f.child(22 * cos(u), 22 * sin(u), u + pi)
        g.block(0, 0, 13.6, 0.14, 2.4, 3.6, GLASS)
        g.ball(0, 0, 17.2, 0.07, 1.2, 1.2, GLASS, 8, 6)
        g.arch(-0.2, 0, 17.2, 1.2, 0.3, 0.3, ASH, 9)
        for s in (-1, 1):
            g.block(-0.08, s * 1.35, 13.4, 0.3, 0.3, 3.8, ASH)
        g.block(0.05, 0, 22.75, 0.2, 3.2, 0.95, GLASS)
    f.lathe(0, 0, [(34.2, 4.3), (34.7, 4.3), (34.7, 3.7), (35.1, 3.7)], PALE, 20)
    f.lathe(0, 0, [(35.1, 3.45), (36.5, 3.45)], GLASS, 20)
    f.lathe(0, 0, [(36.5, 3.9), (36.75, 3.9), (37.5, 1.6), (37.8, 0.25), (38.4, 0.08)], LEAD, 20)
    for i in range(20):
        t = i * tau / 20
        f.block(3.5 * cos(t), 3.5 * sin(t), 35.1, 0.2, 0.2, 1.4, PALE, t)
    for s in (-1, 1):
        for i in range(30):
            t, top = pi - s * (0.35 + i * 0.08), 2.68 + i * 0.28
            f.block(24.1 * cos(t), 24.1 * sin(t), 2.4, 3.9, 2.1, top - 2.4, TRIM, t)
            f.block(26.15 * cos(t), 26.15 * sin(t), 2.4, 0.24, 2.15, top - 1.3, ASH, t)
    for i in range(-5, 6):
        t = i * 0.08
        f.block(24.1 * cos(t), 24.1 * sin(t), 10.2, 3.9, 2.2, 0.6, TRIM, t)
        f.block(26.15 * cos(t), 26.15 * sin(t), 10.2, 0.12, 2.15, 1.7, GLASS, t)
    f.block(-22.1, 0, 2.4, 0.5, 5, 6, ASH)
    f.block(-22.3, 0, 2.4, 0.3, 3.2, 4.8, BRONZE)


def court(f):
    span(f, -38, 32, -48, 48, 0.18, 2.4, TRIM)
    for x, y, a in [(-38, 0, pi), (32, 0, 0), (-3, 48, pi / 2), (-3, -48, -pi / 2)]:
        g = f.child(x, y, a)
        for v in (-5.7, -1.9, 1.9, 5.7):
            g.lathe(
                -1.9,
                v,
                [(2.4, 0.78), (2.75, 0.78), (2.85, 0.6), (11.7, 0.5), (12, 0.76), (12.4, 0.76)],
                TRIM,
                12,
            )
        g.block(-1.2, 0, 12.4, 2.7, 13.4, 1.2, ASH)
        g.block(-1.3, 0, 13.6, 3.2, 14.2, 0.35, TRIM)
        g.gable(-2.7, 0, 13.95, 7, 2.1, 2.7, ASH)
        g.block(-0.05, 0, 2.4, 0.3, 3.7, 7, TRIM)
        g.block(-0.15, 0, 2.4, 0.3, 2.7, 6.2, OAK)
        for v in (12, 19, 26, 33) if x == -3 else (14, 20, 26, 32, 38, 44):
            for s in (-1, 1):
                window(g, 0, s * v, 0, 4.2, 2.1, 4.8)
                window(g, 0, s * v, 0, 11.3, 2.1, 3)
        g.block(-0.1, 0, 10, 0.3, 66 if x == -3 else 92, 0.28, TRIM)


def pediment_front(f):
    f.gable(-91.9, 0, 20, 15.8, 4.75, 0.7, ASH)
    f.gable(-91.3, 0, 20, 16.4, 5.1, 51, ROOF)
    for s in (-1, 1):
        f.rail((-92.45, s * 16.3, 20.1), (-92.45, 0, 25.05), 0.62, ASH)
        f.rail((-92.9, s * 16.6, 20.3), (-92.9, 0, 25.35), 0.42, TRIM)
        for y, h in [(1.9, 3.35), (3.6, 2.95), (5.3, 2.5), (7, 2.05), (8.5, 1.6)]:
            figure(f.child(-92.6, s * y, 0, 20.03), h, TRIM)
        for y, k in [(10.2, 1), (12.3, 0.68)]:
            f.limb(
                (-92.6, s * (y + 0.95), 20.22), (-92.65, s * y, 20.05 + 0.45 * k), 0.17 * k, 0.26 * k, TRIM
            )
            f.limb(
                (-92.65, s * y, 20.05 + 0.3 * k),
                (-92.6, s * (y - 0.6), 20.05 + 0.95 * k),
                0.32 * k,
                0.26 * k,
                TRIM,
            )
            f.ball(-92.62, s * (y - 0.68), 20.05 + 1.2 * k, 0.17 * k, 0.17 * k, 0.21 * k, TRIM, 8, 5)
    figure(f.child(-92.6, 0, 0, 20.03), 3.8, TRIM)
    f.rail((-93, 0.8, 20.05), (-93, 0.8, 23.6), 0.08, GILT)
    f.ball(-92.95, -0.75, 22.3, 0.26, 0.26, 0.26, GILT, 10, 6)


def south_front(f):
    for i in range(12):
        span(f, -93.2 - 0.38 * i, -80, -16.4, 16.4, 0.18, 0.18 + 0.21 * (12 - i), TRIM)
    span(f, -85, -38, -50, 50, 0.18, 2.7)
    span(f, -79.5, -38, -50, 50, 2.7, 16.7)
    crown(f, -92.35, -70, -15.62, 15.62, True, False)
    crown(f, -84.5, -38, -50, 50)
    teeth(f, -92.76, -15.5, 0, 1, 31)
    for i in range(8):
        y = -14.875 + i * 4.25
        ionic(f, -91.6, y)
        f.block(-85.4, y, 16.35, 11.6, 0.7, 0.4, TRIM)
    for v, w, h, m in [(0.05, 6, 10.4, TRIM), (0.15, 4.9, 9.8, SHADE), (0.25, 4.3, 9.4, OAK)]:
        f.block(-79.5 - v, 0, 2.7, 0.3, w, h, m)
    f.block(-79.95, 0, 13.1, 1.1, 6.9, 0.45, TRIM)
    for i in range(12):
        f.block(-79.95, (i % 2 - 0.5) * 2.1, 3 + (i // 2) * 1.5, 0.12, 1.6, 1.15, BRONZE)
    for y in (-8.5, 0, 8.5):
        f.rail((-86, y, 14), (-86, y, 16.5), 0.05, BRONZE)
        f.block(-86, y, 13.1, 0.55, 0.55, 0.85, LANTERN)
    for s in (-1, 1):
        span(f, -97.5, -84, s * 16.4, s * 18.3, 0.18, 2.7)
        span(f, -97.7, -84, s * 16.3, s * 18.5, 2.7, 2.95, TRIM)
        ionic(f, -87.7, s * 14.875, s * -pi / 2)
        teeth(f, -92, s * 16.03, 1, 0, 7)
        teeth(f, -84.91, s * 16.9, 0, s, 17.8)
        for y in (8.5, 12.75, 21.25, 25.5, 29.75, 34):
            window(f, -79.5, s * y, 0, 4.2, 2, 5.3, True)
            window(f, -79.5, s * y, 0, 11.7, 2, 2.8, True)
        for i in range(4):
            ionic(f, -83.75, s * (19.125 + 4.25 * i))
            ionic(f, -122, s * (36.125 + 4.25 * i))
        for i in range(1, 10):
            ionic(f, -122 + 4.25 * i, s * 36.125, s * pi / 2)
        for e, z in [(0.75, 1), (0.4, 2.1), (0, 2.7)]:
            span(f, -123.2 - e, -80, s * (35 - e), s * (49.75 + e), 0.18, z)
        span(f, -118, -79, s * 40.3, s * 49.6, 2.7, 16.7)
        y0, y1 = sorted((s * 35.375, s * 49.65))
        crown(f, -122.75, -80, y0, y1)
        teeth(f, -123.16, s * 35.6, 0, s, 13.8)
        teeth(f, -122.5, s * 34.97, 1, 0, 37)
        for i in range(8):
            x = -115.625 + 4.25 * i
            window(f, x, s * 40.3, s * pi / 2, 4.2, 2, 5.3, True)
            window(f, x, s * 40.3, s * pi / 2, 11.7, 2, 2.8, True)
            window(f, x, s * 49.6, -s * pi / 2, 4.2, 2, 5.3)
        for y in (42.5, 46.75):
            window(f, -118, s * y, 0, 4.2, 2, 5.3, True)
            window(f, -118, s * y, 0, 11.7, 2, 2.8, True)
        skylit(f, -121, s * 42.5, 0, 6.6, 1.7, 41)
        for x in (-70, -49):
            skylit(f, x, s * 33.2 - 16.2, pi / 2, 9.3, 2.8, 32.4)
    pediment_front(f)


def ranges(f):
    span(f, 32, 89, -48.5, 48.5, 0.18, 16.7)
    crown(f, 32, 89, -48.5, 48.5, False)
    for x, half in [(42.5, 9), (62, 9), (80, 7.5)]:
        skylit(f, x, -47, pi / 2, half, 2.8, 94)
    for s in (-1, 1):
        y0, y1 = sorted((s * 48, s * 72))
        span(f, -66, 89, y0, y1, 0.18, 16.7)
        span(f, -66.3, 89.3, s * 60, s * 72.3, 0.18, 2.7, SHADE)
        crown(f, -66, 89, y0, y1, False)
        skylit(f, -64, s * 60, 0, 10, 3.1, 151)
        for i in range(19):
            x = -61 + i * 8
            window(f, x, s * 72, -s * pi / 2, 4.2, 2.3, 4.6)
            window(f, x, s * 72, -s * pi / 2, 11.2, 2.3, 3)
            f.block(x + 4, s * 72, 2.7, 1.2, 0.55, 14, TRIM)
        for y in (55, 61, 67):
            window(f, -66, s * y, 0, 4.2, 2, 5)
            window(f, -66, s * y, 0, 11.4, 2, 2.8)
    for i in range(17):
        y = -64 + i * 8
        window(f, 89, y, pi, 4.2, 2.5, 5)
        window(f, 89, y, pi, 11.2, 2.5, 3.2)
        f.block(89.1, y + 4, 2.7, 0.6, 1.3, 14, TRIM)


def museum(f):
    south_front(f)
    ranges(f)
    court(f)
    reading_room(f)
    foster(f)
