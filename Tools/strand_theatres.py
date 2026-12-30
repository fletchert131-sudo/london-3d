# Design contribution, Claude Opus 5.6
from math import sin, cos, pi
from wren import block, panel
from lettering import letters

G = 0.23


def row(c, n, p):
    return [c + (i - (n - 1) / 2) * p for i in range(n)]


def piers(f, c, w, ys, ow, z, h, d, m):
    e = [c - w / 2] + [v for y in sorted(ys) for v in (y - ow / 2, y + ow / 2)] + [c + w / 2]
    for a, b in zip(e[::2], e[1::2]):
        block(f, 0, (a + b) / 2, z, b - a, d, h, m)


def bulb(f, x, y, z, r=0.045, m=253):
    f.lathe(
        x, y, [(z - r, r * 0.1), (z - r * 0.4, r * 0.9), (z + r * 0.4, r * 0.9), (z + r, r * 0.1)], m, n=6
    )


def baluster(f, x, y, z, h, m=172):
    f.lathe(
        x,
        y,
        [(z, 0.05), (z + 0.12 * h, 0.035), (z + 0.35 * h, 0.07), (z + 0.75 * h, 0.03), (z + h, 0.05)],
        m,
        n=6,
    )


def loop(f, x, p, t, m):
    for a, b in zip(p, p[1:] + p[:1]):
        f.rail((x, a[0], a[1]), (x, b[0], b[1]), t, m)


def octo(y, z, a, b, c):
    return [
        (y + a - c, z - b),
        (y - a + c, z - b),
        (y - a, z - b + c),
        (y - a, z + b - c),
        (y - a + c, z + b),
        (y + a - c, z + b),
        (y + a, z + b - c),
        (y + a, z - b + c),
    ]


def octwindow(f, y, z, a, b, c, xf, xb, glass, wall):
    p = octo(y, z, a, b, c)
    for q in ((0, 1, 2, 7), (7, 2, 3, 6), (6, 3, 4, 5)):
        f.face(*[(xb, p[i][0], p[i][1]) for i in q], glass)
    for i, j, cy, cz in (
        (1, 2, y - a, z - b),
        (3, 4, y - a, z + b),
        (5, 6, y + a, z + b),
        (7, 0, y + a, z - b),
    ):
        u, v = p[i], p[j]
        f.face((xf, cy, cz), (xf,) + v, (xf, (u[0] + v[0]) / 2, (u[1] + v[1]) / 2), (xf,) + u, wall)
        f.face((xf,) + v, (xb,) + v, (xb,) + u, (xf,) + u, wall)


def lozenge(f, x, y, z, a, b, c, s, step, t, m):
    n = int((s * a + b) / step) + 1
    for sg in (-1, 1):
        g = sg * s
        for i in range(-n, n):
            k = (i + 0.5) * step
            lo, hi = -a, a
            lim = [(g, k, b), (-g, -k, b)] + [
                (u + v * g, v * k, a + b - c) for u in (-1, 1) for v in (-1, 1)
            ]
            for A, B, C in lim:
                q = (C - B) / A
                if A > 0:
                    hi = min(hi, q)
                else:
                    lo = max(lo, q)
            if hi - lo > 0.1:
                f.rail(
                    (x + sg * 0.004, y + lo, z + k + g * lo), (x + sg * 0.004, y + hi, z + k + g * hi), t, m
                )


def arch(f, y, z, r, top, xf, m, trim, glass, bar, n=12, t=0.1):
    p, o = [[(y + q * cos(pi * i / n), z + q * sin(pi * i / n)) for i in range(n + 1)] for q in (r, r + t)]
    xt, xb = xf - 0.06, -0.05
    for i in range(n):
        a, b, u, v = p[i], p[i + 1], o[i], o[i + 1]
        f.face((xf,) + a, (xf,) + b, (xf, b[0], top), (xf, a[0], top), m)
        f.face((xt,) + a, (xb,) + a, (xb,) + b, (xt,) + b, m)
        f.face((xt,) + a, (xt,) + b, (xt,) + v, (xt,) + u, trim)
        f.face((xt,) + v, (xf,) + v, (xf,) + u, (xt,) + u, trim)
    for i in range(n // 2):
        f.face((xb,) + p[i], (xb,) + p[n - i], (xb,) + p[n - i - 1], (xb,) + p[i + 1], glass)
    for i in (3, 6, 9):
        f.rail(
            (-0.08, y, z), (-0.08, y + 0.97 * r * cos(pi * i / n), z + 0.97 * r * sin(pi * i / n)), 0.03, bar
        )
    block(f, -0.04, y, z - 0.03, 2 * r, 0.08, 0.06, bar)
    block(f, xf, y, z + r - 0.05, 0.15, 0.12, t + 0.14, trim)


def sash(f, y, z, w, h, glass=201, m=255, cols=2, rows=4, x=-0.06):
    panel(f, x, y, z, w, h, glass)
    for s in (-1, 1):
        block(f, x + 0.01, y + s * (w / 2 - 0.03), z, 0.06, 0.07, h, m)
    for i in range(rows + 1):
        t = 0.055 if i in (0, rows // 2, rows) else 0.024
        block(f, x + 0.01, y, z + i * (h - 0.055) / rows, w - 0.12, 0.06 if t > 0.05 else 0.04, t, m)
    for c in row(y, cols - 1, w / cols):
        block(f, x + 0.01, c, z + 0.05, 0.024, 0.035, h - 0.1, m)


def surround(f, y, z, w, h, x, m, t=0.11, d=0.07):
    for s in (-1, 1):
        block(f, x, y + s * (w + t) / 2, z, t, d, h, m)
    block(f, x, y, z + h, w + 2 * t, d + 0.02, t, m)
    block(f, x, y, z - 0.1, w + 0.3, d + 0.07, 0.1, m)


def gable(f, x, y, z, w, h, d, m, trim, t=0.07):
    q = x - d
    L, R, T = (y + w / 2, z), (y - w / 2, z), (y, z + h)
    f.face((q, y, z), (q,) + R, (q,) + T, (q,) + L, m)
    f.face((q,) + L, (q,) + T, (x,) + T, (x,) + L, trim)
    f.face((q,) + T, (q,) + R, (x,) + R, (x,) + T, trim)
    for e in (L, R):
        f.rail((q - 0.01,) + e, (q - 0.01,) + T, t, trim)


def prow(f, y, z, w, d0, d1, h, m):
    a, b, c = (-d0, y + w / 2), (-d1, y), (-d0, y - w / 2)
    e = (-d0, y)
    t = z + h
    f.face(a + (z,), b + (z,), b + (t,), a + (t,), m)
    f.face(b + (z,), c + (z,), c + (t,), b + (t,), m)
    f.face(e + (t,), a + (t,), b + (t,), c + (t,), m)
    f.face(e + (z,), c + (z,), b + (z,), a + (z,), m)


def cornice(f, c, w, z, h, d, m, n=0):
    for i, q in enumerate((0.62, 0.8, 1)):
        block(f, 0, c, z + i * h / 3, w, d * q, h / 3, m)
    for y in row(c, n, w / max(n, 1)):
        block(f, -d * 0.62, y, z + h * 0.07, w / n * 0.52, d * 0.14, h * 0.25, m)


def grille(f, y, z, w, h, x, n, m):
    block(f, x, y, z, w, 0.015, h, 178)
    for i in range(n):
        block(f, x - 0.015, y, z + (i + 0.25) * h / n, w - 0.04, 0.025, h / n * 0.45, m)


def doors(f, y, w, top, metal, tr=0):
    panel(f, -0.03, y, 0.25, w, top - 0.25, 237)
    block(f, -0.02, y, G, w, 0.38, 0.02, 254)
    for x in (-0.2, -0.3):
        block(f, x, y, 0.25, w * 0.88, 0.04, 0.005, 237)
    dh, lw = top - 0.27 - tr, w / 2 - 0.03
    for s in (-1, 1):
        c = y + s * w / 4
        e = c - s * (lw / 2 - 0.035)
        for k in (-1, 1):
            block(f, -0.04, c + k * (lw / 2 - 0.035), 0.27, 0.07, 0.06, dh, metal)
        for z, q in ((0.27, 0.25), (1.12, 0.05), (0.2 + dh, 0.07)):
            block(f, -0.04, c, z, lw - 0.14, 0.055, q, metal)
        block(f, -0.095, c, 0.3, lw - 0.18, 0.01, 0.17, 254)
        f.rail((-0.17, e, 0.92), (-0.17, e, 1.62), 0.035, 254)
        for z in (1.0, 1.52):
            block(f, -0.095, e, z, 0.03, 0.07, 0.03, 254)
    if tr:
        block(f, -0.04, y, top - tr, w, 0.1, 0.07, metal)
        for c in row(y, 7, w / 7):
            block(f, -0.04, c, top - tr + 0.07, 0.03, 0.06, tr - 0.07, 254)


def showcase(f, y, z, w, h, x, m, bg=223):
    panel(f, x - 0.01, y, z, w, h, 237)
    for s in (-1, 1):
        block(f, x, y + s * (w / 2 - 0.035), z, 0.07, 0.16, h, m)
    for q in (z, z + h - 0.07):
        block(f, x, y, q, w - 0.14, 0.16, 0.07, m)
    for i in range(3):
        block(
            f,
            x - 0.015,
            y,
            z + 0.07 + i * h * 0.09,
            w * (0.64 - i * 0.18),
            0.03 + 0.01 * i,
            h * 0.09,
            (bg, 254, bg)[i],
        )
    for i in range(1, 8):
        a = pi * i / 8
        r = w * 0.34
        f.rail(
            (x - 0.035, y + 0.12 * cos(a), z + h * 0.38 + 0.12 * sin(a)),
            (x - 0.035, y + r * cos(a), z + h * 0.38 + r * sin(a)),
            0.018,
            254,
        )
    for c in row(y, 4, w * 0.2):
        bulb(f, x - 0.08, c, z + h - 0.12, 0.03)
    panel(f, x - 0.13, y, z + 0.07, w - 0.14, h - 0.14, 180)


def canopy(f, c, w, z, h, d, metal, n):
    block(f, -0.1, c, z, w, d - 0.1, h, 178)
    block(f, -0.1, c, z + h, w - 0.1, d - 0.18, 0.04, 175)
    block(f, -0.5, c, z - 0.03, w - 0.3, d - 0.7, 0.03, 240)
    for q in (z + 0.04, z + 0.1, z + h - 0.04):
        f.rail((-d - 0.02, c - w / 2 + 0.02, q), (-d - 0.02, c + w / 2 - 0.02, q), 0.035, metal)
        for s in (-1, 1):
            f.rail((-0.45, c + s * (w / 2 - 0.005), q), (-d, c + s * (w / 2 - 0.005), q), 0.03, metal)
    for y in row(c, n, (w - 0.2) / n):
        bulb(f, -d + 0.1, y, z - 0.05)


def vaudeville(f, w, h):
    p = w * 0.184
    ys = row(0, 5, p)
    gs = row(0, 6, p)
    r = 0.56
    # Ground arcade
    piers(f, 0, w, ys, 2 * r, G, 3.3 - G, 0.42, 171)
    block(f, 0, 0, 3.3, w, 0.42, 0.95, 172)
    for i, y in enumerate(gs):
        block(f, -0.42, y, G, 0.44, 0.05, 0.5, 173)
        for z in (0.98, 1.26, 1.54, 1.82, 2.1):
            panel(f, -0.427, y, z, 0.42, 0.018, 173)
        block(f, -0.42, y, 2.27, 0.42, 0.05, 0.08, 172)
        block(f, -0.42, y, 3.98, 0.22, 0.2, 0.27, 173)
        if 0 < i < 5:
            block(f, -0.42, y, 1.68, 0.1, 0.03, 0.36, 254)
            f.rail((-0.44, y, 1.72), (-0.57, y, 1.72), 0.03, 254)
            f.lathe(-0.57, y, [(1.74, 0.03), (1.8, 0.07), (1.98, 0.08), (2.06, 0.02)], 253, n=8)
            f.lathe(-0.57, y, [(2.05, 0.09), (2.12, 0.03), (2.17, 0.01)], 254, n=8)
    for i, y in enumerate(ys):
        arch(f, y, 2.35, r, 3.3, -0.42, 171, 172, 237, 254)
        if i in (0, 4):
            block(f, 0, y, G, 2 * r, 0.36, 0.62, 173)
            grille(f, y, 0.36, 0.86, 0.34, -0.36, 6, 254)
            showcase(f, y, 0.85, 2 * r, 1.46, -0.04, 254)
        else:
            doors(f, y, 2 * r, 2.32, 181)
    # Canopy, slender crest and suspension rods
    canopy(f, 0, w - 0.3, 3.44, 0.5, 2.2, 254, 17)
    letters(f, "VAUDEVILLE", -2.215, 0, 3.59, 3.9, 0.27, 253, weight=0.11, serif=True)
    for s in (-1, 1):
        for y in row(s * 3.05, 7, 0.26):
            block(f, -2.2, y, 3.6, 0.05, 0.035, 0.24, 254)
    gable(f, -2.12, 0, 3.98, 2.3, 0.34, 0.06, 223, 254, 0.045)
    for y in row(0, 13, 0.62):
        if abs(y) > 1.2:
            f.lathe(-2.12, y, [(3.98, 0.035), (4.03, 0.05), (4.12, 0.02), (4.2, 0.004)], 254, n=6)
    for y in ys:
        for x in (-0.95, -1.55):
            f.lathe(x, y, [(3.36, 0.05), (3.38, 0.13), (3.41, 0.13)], 253, n=8)
            block(f, x + 0.17, y, 3.395, 0.34, 0.34, 0.015, 254)
    for y in gs[1:5]:
        f.rail((-2.05, y, 3.98), (-0.36, y, 5.95), 0.035, 178)
    # First floor loggia
    block(f, 0, 0, 4.25, w, 0.66, 0.16, 172)
    piers(f, 0, w, ys, 2 * r, 4.41, 3.44, 0.34, 171)
    block(f, -0.44, 0, 4.41, w, 0.2, 0.08, 172)
    block(f, -0.42, 0, 5.18, w, 0.24, 0.12, 172)
    for y in ys:
        sash(f, y, 4.41, 2 * r, 2.34, 237, 255, 3, 4)
        arch(f, y, 6.75, r, 7.85, -0.34, 171, 172, 237, 255)
        for b in row(y, 4, 0.27):
            baluster(f, -0.55, b, 4.49, 0.69)
        bulb(f, -0.3, y, 7.12, 0.055)
    for y in gs:
        block(f, -0.34, y, 4.41, 0.34, 0.34, 0.9, 172)
        f.lathe(
            -0.5,
            y,
            [(5.31, 0.15), (5.39, 0.15), (5.45, 0.11), (6.42, 0.09), (6.48, 0.12), (6.56, 0.1), (6.7, 0.16)],
            172,
            n=10,
        )
        block(f, -0.34, y, 6.7, 0.34, 0.33, 0.12, 172)
        loop(f, -0.35, octo(y, 7.5, 0.13, 0.13, 0.055), 0.04, 172)
    cornice(f, 0, w, 7.85, 0.4, 0.66, 172, 43)
    # Second and third floor wall
    for z, q in ((8.25, 0.8), (11.05, 1.6), (14.35, 0.75)):
        block(f, 0, 0, z, w, 0.34, q, 171)
    piers(f, 0, w, ys, 0.98, 9.05, 2, 0.34, 171)
    piers(f, 0, w, ys, 0.98, 12.65, 1.7, 0.34, 171)
    for i, y in enumerate(ys):
        sash(f, y, 9.05, 0.98, 2, 237 if i in (1, 2) else 201)
        surround(f, y, 9.05, 0.98, 2, -0.34, 172)
        block(f, -0.34, y, 8.45, 0.92, 0.04, 0.38, 172)
        loop(f, -0.39, octo(y, 8.64, 0.36, 0.12, 0.07), 0.025, 173)
        for s in (-1, 1):
            block(f, -0.41, y + s * 0.545, 10.8, 0.1, 0.1, 0.36, 172)
        block(f, -0.34, y, 11.17, 1.3, 0.24, 0.1, 172)
        if 0 < i < 4:
            gable(f, -0.34, y, 11.27, 1.28, 0.42, 0.22, 171, 172)
            loop(f, -0.57, octo(y, 11.42, 0.09, 0.09, 0.035), 0.03, 172)
        else:
            block(f, -0.34, y, 11.27, 1.22, 0.18, 0.07, 172)
        sash(f, y, 12.65, 0.98, 1.7, 237 if i == 3 else 201)
        surround(f, y, 12.65, 0.98, 1.7, -0.34, 172)
        block(f, -0.42, y, 14.28, 0.18, 0.08, 0.34, 172)
    for y in gs:
        for z, q in ((8.25, 3.7), (12.09, 2.75)):
            block(f, -0.34, y, z, 0.34, 0.14, 0.16, 172)
            block(f, -0.34, y, z + 0.16, 0.26, 0.1, q - 0.36, 172)
            for s in (-1, 0, 1):
                panel(f, -0.446, y + s * 0.07, z + 0.32, 0.02, q - 0.72, 173)
            block(f, -0.34, y, z + q - 0.2, 0.36, 0.15, 0.2, 172)
    block(f, 0, 0, 11.95, w, 0.52, 0.14, 172)
    block(f, 0, 0, 15.1, w, 0.38, 0.65, 172)
    letters(f, "VAUDEVILLE", -0.39, 0, 15.23, 5.6, 0.38, 254, weight=0.10, serif=True)
    cornice(f, 0, w, 15.75, 0.6, 0.69, 172, 37)
    # Parapet, tablet and urns
    block(f, 0, 0, 16.35, w, 0.42, 0.14, 172)
    for y in ys[:2] + ys[3:]:
        block(f, -0.17, y, 17.2, p - 0.4, 0.22, 0.12, 172)
        for b in row(y, 5, 0.23):
            baluster(f, -0.28, b, 16.49, 0.71)
    for y in gs[:2] + gs[4:]:
        block(f, 0, y, 16.49, 0.4, 0.46, 0.85, 172)
        f.lathe(
            -0.31,
            y,
            [
                (17.34, 0.12),
                (17.42, 0.05),
                (17.5, 0.05),
                (17.68, 0.13),
                (17.86, 0.12),
                (17.9, 0.14),
                (17.96, 0.06),
                (18.08, 0.05),
                (18.2, 0.01),
            ],
            172,
            n=10,
        )
    block(f, 0, 0, 16.49, 1.98, 0.44, 1.02, 171)
    block(f, 0, 0, 17.51, 2.1, 0.54, 0.08, 172)
    gable(f, 0, 0, 17.59, 2.06, 0.5, 0.48, 171, 172)
    loop(f, -0.45, octo(0, 17, 0.72, 0.34, 0.16), 0.05, 172)
    loop(f, -0.45, octo(0, 17, 0.2, 0.24, 0.09), 0.04, 254)
    # The auditorium is well behind the narrow entrance block.
    for j in range(7):
        block(f, 2.1 + j * 0.53, 0, 16.46 + 0.24 * j, w - 0.24, 0.565, 0.247, 228)
    block(f, 7.45, 0, 17.99, w - 0.24, 2.22, 0.172, 175)
    for j in range(6):
        f.rail((1.632, (j - 2.5) * 1.49, 16.692), (5.31, (j - 2.5) * 1.49, 18.211), 0.066, 241)


def adelphi(f, w, h):
    P = w * 0.33
    F = w - P
    pc = F / 2
    fc = -P / 2
    p = F / 8.3
    ys = row(fc, 8, p)
    gs = row(fc, 9, p)
    # Foyer beneath black glass fascia
    piers(f, fc, F, ys, 1.42, G, 3.1 - G, 0.42, 178)
    block(f, 0, fc, 3.1, F, 0.42, 1.3, 228)
    for y in gs:
        block(f, -0.42, y, G, 0.32, 0.05, 0.3, 173)
        for s in (-1, 0, 1):
            block(f, -0.42, y + s * 0.085, 0.56, 0.035, 0.06 if s else 0.09, 2.48, 242 if s else 254)
        block(f, -0.42, y, 3.04, 0.32, 0.12, 0.06, 242)
        bulb(f, -0.58, y, 2.98, 0.05)
    for i, y in enumerate(ys):
        if i in (0, 7):
            block(f, 0, y, G, 1.42, 0.37, 0.62, 228)
            grille(f, y, 0.36, 1.16, 0.34, -0.37, 6, 242)
            showcase(f, y, 0.85, 1.42, 2.25, -0.04, 242)
        else:
            doors(f, y, 1.42, 3.1, 242, 0.5)
    # Deep marquee
    canopy(f, fc, F - 0.24, 3.46, 0.7, 2.6, 242, 29)
    letters(f, "ADELPHI", -2.62, fc, 3.67, 5.2, 0.37, 253, weight=0.13)
    for s in (-1, 1):
        for i, y in enumerate(row(fc + s * 4.95, 15, 0.27)):
            block(f, -2.6, y, 3.64, 0.05, 0.06 if i % 2 else 0.035, 0.42, 254 if i % 2 else 242)
    for i in range(3):
        block(f, -2.3, fc, 4.2 + i * 0.1, 6 - i * 1.5, 0.24 - i * 0.04, 0.1, (228, 254, 242)[i])
    for y in ys:
        for x in (-0.85, -1.4, -1.95):
            block(f, x, y, 3.4, 1.2, 0.12, 0.03, 253)
            block(f, x + 0.03, y, 3.415, 1.3, 0.18, 0.015, 242)
    for y in gs[1::2]:
        f.rail((-2.3, y, 4.2), (-0.3, y, 5.75), 0.045, 242)
    # Black fascia wall with recessed octagon
    a, b, c, zc = 4.5, 2.5, 1.25, 8.75
    for z, q in ((4.4, 1.85), (11.25, 4.95), (20.2, 3)):
        block(f, 0, fc, z, F, 0.3, q, 178)
    piers(f, fc, F, [fc], 2 * a, zc - b, 2 * b, 0.3, 178)
    octwindow(f, fc, zc, a, b, c, -0.3, -0.05, 237, 178)
    loop(f, -0.32, octo(fc, zc, a + 0.03, b + 0.03, c), 0.12, 242)
    loop(f, -0.33, octo(fc, zc, a + 0.2, b + 0.2, c + 0.08), 0.06, 254)
    loop(f, -0.12, octo(fc, zc, a - 0.06, b - 0.06, c - 0.02), 0.09, 242)
    lozenge(f, -0.1, fc, zc, a - 0.06, b - 0.06, c - 0.02, 1.35, 1.18, 0.04, 178)
    for y in (fc - 1.55, fc + 1.55):
        f.rail((-0.17, y, zc - b), (-0.17, y, zc + b), 0.08, 242)
    loop(f, -0.19, octo(fc, zc, 0.62, 1.15, 0.42), 0.055, 254)
    loop(f, -0.19, octo(fc, zc, 0.4, 0.85, 0.28), 0.035, 254)
    for z in (4.95, 5.6, 20.85, 21.5, 22.15, 22.8):
        panel(f, -0.307, fc, z, F - 0.02, 0.018, 241)
    for s in (-1, 1):
        panel(f, -0.311, fc + s * 5.9, 4.42, 0.018, 11.7, 241)
        for z in (6.7, 7.7, 8.7, 9.7, 10.7):
            panel(f, -0.307, fc + s * (F / 4 + 2.4), z, F / 2 - 4.84, 0.018, 241)
    for i, z in enumerate((11.9, 12.05, 12.2, 14.85, 15, 15.15)):
        f.rail((-0.33, fc - F / 2 + 0.3, z), (-0.33, fc + F / 2 - 0.3, z), 0.05, 254 if i % 3 == 1 else 242)
    letters(f, "ADELPHI", -0.34, fc, 12.62, 9.6, 1.8, 253, weight=0.12)
    # Upper slot windows and faceted ribs
    sl = row(fc, 7, 1.75)
    piers(f, fc, F, sl, 0.8, 16.2, 4, 0.3, 178)
    for i, y in enumerate(sl):
        sash(f, y, 16.2, 0.8, 4, 237 if i in (2, 5) else 201, 242, 2, 6)
        block(f, -0.3, y, 16.1, 0.94, 0.1, 0.1, 242)
        gable(f, -0.3, y, 20.25, 0.9, 0.45, 0.08, 228, 254, 0.045)
    for y in row(fc, 8, 1.75):
        prow(f, y, 15.5, 0.44, 0.3, 0.6, 7.1, 228)
        f.rail((-0.61, y, 15.5), (-0.61, y, 22.6), 0.035, 242)
        gable(f, -0.3, y, 22.6, 0.44, 0.3, 0.26, 254, 254, 0.03)
    block(f, 0, fc, 23.2, F, 0.24, h - 23.35, 228)
    block(f, 0, fc, 23.2, F, 0.4, 0.14, 242)
    block(f, 0, fc, h - 0.15, F, 0.42, 0.15, 240)
    zs = [fc - F / 2 + 0.25 + i * (F - 0.5) / 22 for i in range(23)]
    for i in range(22):
        u, v = (23.55, 24.45) if i % 2 else (24.45, 23.55)
        f.rail((-0.26, zs[i], u), (-0.26, zs[i + 1], v), 0.055, 254)
    # Cream tower base, box office and flanking lit cases
    bx = [pc - 2.3, pc, pc + 2.3]
    block(f, 0, pc, G, P, 0.5, 0.72, 228)
    piers(f, pc, P, bx, 1.5, 0.95, 2.15, 0.46, 240)
    block(f, 0, pc, 3.1, P, 0.46, 1.3, 240)
    for y in (bx[0], bx[2]):
        showcase(f, y, 0.95, 1.5, 2.15, -0.04, 254)
        grille(f, y, 0.38, 1.3, 0.4, -0.5, 7, 254)
    panel(f, -0.03, pc, 0.95, 1.5, 2.15, 237)
    octwindow(f, pc, 2.025, 0.75, 1.075, 0.3, -0.3, -0.035, 237, 228)
    loop(f, -0.32, octo(pc, 2.025, 0.72, 1.04, 0.29), 0.07, 254)
    block(f, -0.1, pc, 0.95, 1.7, 0.56, 0.07, 254)
    for y in row(pc, 7, 0.18):
        f.rail((-0.2, y, 1.42), (-0.2, y, 2.85), 0.022, 254)
    block(f, -0.18, pc, 1.4, 1.36, 0.05, 0.04, 254)
    loop(f, -0.23, octo(pc, 1.85, 0.17, 0.17, 0.07), 0.035, 254)
    for y in bx:
        surround(f, y, 0.99, 1.5, 2.11, -0.46, 255, 0.09, 0.05)
        for i in range(3):
            block(f, -0.46, y, 3.42 + i * 0.13, 1.5 - i * 0.42, 0.05 + i * 0.03, 0.13, (255, 254, 255)[i])
    for y in row(pc, 4, 2.3):
        if abs(y - pc) < 2:
            prow(f, y, 2, 0.2, 0.46, 0.62, 0.62, 254)
            bulb(f, -0.56, y, 2.7, 0.07)
    block(f, 0, pc, 4.4, P, 0.64, 0.13, 255)
    block(f, 0, pc, 4.53, P, 0.56, 0.12, 254)
    # Tower shaft with stacked stair windows
    fl = [pc - 2.65, pc + 2.65]
    block(f, 0, pc, 4.65, P, 0.46, 1.95, 240)
    piers(f, pc, P, fl, 0.7, 6.6, 13.2, 0.46, 240)
    block(f, 0, pc, 19.8, P, 0.46, h - 21.4, 240)
    block(f, 0, pc, h - 1.6, P, 0.2, 1.6, 240)
    block(f, 0, pc, h - 1.6, P, 0.52, 0.1, 255)
    block(f, 0, pc, 4.65, 3.4, 0.54, h - 5.25, 240)
    block(f, 0, pc, h - 0.6, 3.4, 0.58, 0.08, 254)
    block(f, 0, pc, 4.65, 2.5, 0.58, h - 4.65, 255)
    for y in fl:
        for i in range(4):
            z = 6.6 + i * 3.3
            sash(f, y, z, 0.7, 2.55, 237 if (i + (y > pc)) % 3 == 0 else 201, 242, 2, 5)
            block(f, 0, y, z + 2.55, 0.7, 0.34, 0.75, 240)
            gable(f, -0.34, y, z + 2.68, 0.56, 0.4, 0.05, 255, 254, 0.035)
        block(f, -0.46, y, 6.48, 0.9, 0.12, 0.12, 255)
        for i in range(3):
            block(f, -0.46, y, 20.15 + i * 0.22, 1.1 - i * 0.3, 0.05 + i * 0.04, 0.22, (255, 254, 255)[i])
        grille(f, y, 5.3, 0.7, 0.65, -0.46, 7, 254)
    for s in (-1, 1):
        for i in range(16):
            for q, t in ((2, 0.56), (3.317, 0.58)):
                panel(f, -0.467, pc + s * q, 5.05 + i * 0.95, t, 0.016, 173)
        prow(f, pc + s * 1.475, 5.1, 0.36, 0.54, 0.69, h - 6.1, 240)
        f.rail((-0.555, pc + s * 1.7, 4.7), (-0.555, pc + s * 1.7, h - 0.7), 0.035, 254)
    # Vertical illuminated name
    block(f, -0.58, pc, 7.65, 1.94, 0.03, 13.15, 178)
    loop(f, -0.62, [(pc + 0.94, 7.7), (pc - 0.94, 7.7), (pc - 0.94, 20.75), (pc + 0.94, 20.75)], 0.06, 254)
    for i, ch in enumerate("ADELPHI"):
        z = 19 - i * 1.8
        letters(f, ch, -0.62, pc, z, 0.36 if ch == "I" else 1.12, 1.35, 253, weight=0.16)
        if i:
            f.rail((-0.62, pc - 0.5, z + 1.57), (-0.62, pc + 0.5, z + 1.57), 0.03, 242)
    for s in (-1, 1):
        for i in range(22):
            bulb(f, -0.645, pc + s * 0.8, 7.95 + i * 0.6, 0.04)
    # Lower emblem and faceted crown
    loop(f, -0.6, octo(pc, 6.25, 0.85, 0.95, 0.34), 0.06, 254)
    for i in range(8):
        q = 2 * pi * i / 8
        f.rail(
            (-0.6, pc + 0.22 * cos(q), 6.25 + 0.22 * sin(q)),
            (-0.6, pc + 0.72 * cos(q), 6.25 + 0.72 * sin(q)),
            0.035,
            254,
        )
    bulb(f, -0.6, pc, 6.25, 0.09)
    for i, y in enumerate(row(pc, 5, 0.46)):
        t = (1.3, 0.7, 0.2, 0.7, 1.3)[i]
        prow(f, y, 21.1, 0.4, 0.58, 0.69, h - 21.1 - t, 240)
        f.rail((-0.692, y, 21.1), (-0.692, y, h - t), 0.015, 254)
