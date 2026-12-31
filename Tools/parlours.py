"""West End bay windows, shopfront displays and terraced houses. Local street is towards negative X."""

import retail
from math import cos, pi, sin

from bank_forms import BRICK as STOCK
from bank_forms import IVORY, ROOF
from lettering import letters
from wren import ASH, BRICK, BRONZE, GILT, IRON, LEAD, OAK, PANE, SHADE, TRIM

GLASS, LAMP, F = 120, 123, -0.30
PAINT = (183, 189, 185, IRON, 190, 187, 184, 182)


def slab(f, a, b, c, d, e, g, m):
    f.block((a + b) / 2, (c + d) / 2, e, b - a, d - c, g - e, m)


def plane(f, x, a, b, c, d, m):
    f.face((x, a, c), (x, b, c), (x, b, d), (x, a, d), m)


def raised(f, x, a, b, c, d, p, m, e=3):
    u = x - p
    plane(f, u, a, b, c, d, m)
    if e & 1:
        for z in (c, d):
            f.face((u, a, z), (u, b, z), (x, b, z), (x, a, z), m)
    if e & 2:
        for y in (a, b):
            f.face((u, y, c), (x, y, c), (x, y, d), (u, y, d), m)


def disc(f, x, y, z, r, m, n=4):
    def pt(i):
        return x, y + r * cos(i * pi / 8), z + r * sin(i * pi / 8)

    for i in range(n):
        f.face((x, y, z), pt(2 * i), pt(2 * i + 1), pt(2 * i + 2), m)


def ring(f, x, y, z, r, t, m, p=0, n=8, span=pi, other=None):
    for i in range(n):
        a, b = span * i / n, span * (i + 1) / n
        q = other if other is not None and i % 2 else m
        u = [(y + s * cos(v), z + s * sin(v)) for s, v in ((r, a), (r, b), (r + t, b), (r + t, a))]
        f.face(*[(x - p, *v) for v in u], q)
        if p:
            f.face((x - p, *u[3]), (x - p, *u[2]), (x, *u[2]), (x, *u[3]), q)


def wall(f, l, r, z0, z1, holes, m):
    a = l
    for y, ww, b, t, arc in holes:
        u, v, s = y - ww / 2, y + ww / 2, t - ww / 2 if arc else t
        plane(f, F, a, u, z0, z1, m)
        if b > z0:
            plane(f, F, u, v, z0, b, m)
        if arc:
            for i in range(8):
                c, d = [(y + ww / 2 * cos(j * pi / 8), s + ww / 2 * sin(j * pi / 8)) for j in (i, i + 1)]
                f.face((F, *c), (F, *d), (F, d[0], z1), (F, c[0], z1), m)
                f.face((F, *c), (F, *d), (-0.03, *d), (-0.03, *c), m)
        else:
            plane(f, F, u, v, t, z1, m)
            f.face((F, u, t), (F, v, t), (-0.03, v, t), (-0.03, u, t), m)
        f.face((F, u, b), (F, v, b), (-0.03, v, b), (-0.03, u, b), m)
        for q in (u, v):
            f.face((F, q, b), (-0.03, q, b), (-0.03, q, s), (F, q, s), m)
        a = v
    plane(f, F, a, r, z0, z1, m)


def spokes(f, x, y, z, r, s, n, m):
    for i in range(1, n):
        c, d = cos(pi * i / n), sin(pi * i / n)
        f.face(
            *[
                (x, y + q * c - e * d, z + q * d + e * c)
                for q, e in ((r, -0.012), (s, -0.012), (s, 0.012), (r, 0.012))
            ],
            m,
        )


def sash(f, y, ww, b, t, arc, cols, k):
    l, r, s = y - ww / 2, y + ww / 2, t - ww / 2 if arc else t
    mid = (b + s) / 2
    plane(f, -0.06, l, r, b, s, GLASS)
    if arc:
        disc(f, -0.06, y, s, ww / 2, GLASS)
        ring(f, -0.15, y, s, ww / 2 - 0.07, 0.07, IVORY)
        spokes(f, -0.12, y, s, 0, ww / 2 - 0.05, 4, IVORY)
        plane(f, -0.14, l, r, s - 0.03, s + 0.03, IVORY)
    else:
        plane(f, -0.15, l, r, t - 0.08, t, IVORY)
        if k % 4 == 0:
            plane(f, -0.07, l, r, mid + (t - mid) * 0.35, t, ASH)
    plane(f, -0.15, l, l + 0.07, b, s, IVORY)
    plane(f, -0.15, r - 0.07, r, b, s, IVORY)
    plane(f, -0.152, l, r, b, b + 0.09, IVORY)
    raised(f, -0.06, l, r, mid - 0.035, mid + 0.035, 0.11, IVORY, 1)
    for i in range(1, cols):
        q = l + ww * i / cols
        plane(f, -0.11, q - 0.014, q + 0.014, b, s, IVORY)
    for z in ((b + mid) / 2, (mid + s) / 2)[cols < 3 :]:
        plane(f, -0.113, l, r, z - 0.013, z + 0.013, IVORY)


def dress(f, y, ww, b, t, arc, kind, level, k):
    l, r, s = y - ww / 2, y + ww / 2, t - ww / 2 if arc else t
    slab(f, F - 0.14, F + 0.12, l - 0.14, r + 0.14, b - 0.11, b, ASH if kind == 2 else TRIM)
    if arc:
        ring(f, F, y, s, ww / 2, 0.17, ASH if kind == 2 else TRIM, 0.08, 8, pi, STOCK if kind == 2 else None)
        raised(f, F, y - 0.09, y + 0.09, t - 0.02, t + 0.25, 0.13, TRIM)
    if kind < 2:
        for a in (l - 0.12, r):
            raised(f, F, a, a + 0.12, b, s, 0.05, TRIM, 2)
    if arc:
        return
    if kind == 0:
        f.face(
            (F - 0.03, l - 0.12, t),
            (F - 0.03, r + 0.12, t),
            (F - 0.03, r + 0.25, t + 0.28),
            (F - 0.03, l - 0.25, t + 0.28),
            TRIM,
        )
        raised(f, F, y - 0.09, y + 0.09, t - 0.02, t + 0.33, 0.08, TRIM)
    elif kind == 1:
        raised(f, F, l - 0.12, r + 0.12, t, t + 0.12, 0.05, TRIM)
        slab(f, F - 0.22, F, l - 0.22, r + 0.22, t + 0.12, t + 0.22, TRIM)
        if level == 0:
            f.gable(F - 0.2, y, t + 0.22, ww / 2 + 0.22, 0.36, 0.2, TRIM)
    else:
        raised(f, F, l - 0.16, r + 0.16, t, t + 0.24, 0.06, ASH)
        raised(f, F, y - 0.1, y + 0.1, t - 0.02, t + 0.3, 0.1, STOCK)


def railing(f, x, a, b, z0, z1, step, tip):
    n = max(2, int((b - a) / step))
    for i in range(n + 1):
        y, t = a + (b - a) * i / n, z1 + tip
        f.face((x, y - 0.013, z0), (x, y + 0.013, z0), (x, y + 0.004, t), (x, y - 0.004, t), IRON)
        f.face((x - 0.013, y, z0), (x + 0.013, y, z0), (x + 0.004, y, t), (x - 0.004, y, t), IRON)
    for z in (z0 + 0.1, z1 - 0.04):
        slab(f, x - 0.02, x + 0.02, a, b, z, z + 0.035, IRON)


def balcony(f, a, b, z, d):
    slab(f, F - d, F, a, b, z - 0.15, z, TRIM)
    railing(f, F - d + 0.05, a + 0.04, b - 0.04, z, z + 0.92, 0.21, 0)
    for y in (a + 0.04, b - 0.04):
        slab(f, F - d + 0.05, F, y - 0.02, y + 0.02, z + 0.88, z + 0.915, IRON)
        for x in (F - d * 0.62, F - d * 0.32):
            f.face((x - 0.013, y, z), (x + 0.013, y, z), (x + 0.013, y, z + 0.9), (x - 0.013, y, z + 0.9), IRON)


def door(f, y, z, dw, dh, m):
    plane(f, -0.08, y - dw / 2, y + dw / 2, z, z + dh, m)
    for q in (y - dw * 0.23, y + dw * 0.23):
        for a, b in ((0.09, 0.28), (0.36, 0.6), (0.69, 0.93)):
            raised(f, -0.08, q - dw * 0.17, q + dw * 0.17, z + dh * a, z + dh * b, 0.035, m)
    raised(f, -0.08, y - dw * 0.44, y + dw * 0.44, z + 0.02, z + 0.15, 0.02, GILT, 1)
    raised(f, -0.08, y - 0.14, y + 0.14, z + dh * 0.63, z + dh * 0.66, 0.03, GILT)
    slab(f, -0.17, -0.08, y + dw * 0.41, y + dw * 0.41 + 0.06, z + dh * 0.47, z + dh * 0.47 + 0.06, GILT)


def lantern(f, y, z):
    slab(f, -0.62, F, y - 0.015, y + 0.015, z + 0.38, z + 0.41, IRON)
    slab(f, -0.65, -0.49, y - 0.08, y + 0.08, z, z + 0.27, LAMP)
    slab(f, -0.69, -0.45, y - 0.12, y + 0.12, z + 0.27, z + 0.33, IRON)
    slab(f, -0.67, -0.47, y - 0.1, y + 0.1, z - 0.04, z, IRON)


def stoop(f, y, hw, z):
    slab(f, -1.24, F, y - hw, y + hw, z, z + 0.16, TRIM)
    slab(f, -0.9, F, y - hw * 0.82, y + hw * 0.82, z + 0.16, z + 0.32, TRIM)
    for i in range(12):
        if (i // 2 + i) % 2:
            a, x, d = y + hw * 0.8 * (i // 2 - 3) / 3, -0.88 + i % 2 * 0.29, hw * 0.8 / 3
            f.face(
                (x, a, z + 0.326),
                (x, a + d, z + 0.326),
                (x + 0.28, a + d, z + 0.326),
                (x + 0.28, a, z + 0.326),
                IRON,
            )


def porch(f, y, half, z, g):
    for s in (-1, 1):
        t = g - 0.55
        f.lathe(
            -1.06,
            y + s * half,
            [
                (z + 0.16, 0.18),
                (z + 0.27, 0.18),
                (z + 0.33, 0.135),
                (t - 0.17, 0.11),
                (t - 0.08, 0.17),
                (t, 0.17),
            ],
            TRIM,
            9,
        )
        raised(f, F, y + s * half - 0.13, y + s * half + 0.13, z, t, 0.1, TRIM, 2)
        slab(f, -1.2, -1.02, y + s * half - 0.09, y + s * half + 0.09, g, g + 0.9, TRIM)
        slab(f, -1.03, F, y + s * half - 0.06, y + s * half + 0.06, g + 0.74, g + 0.84, TRIM)
    slab(f, -1.23, F, y - half - 0.17, y + half + 0.17, g - 0.55, g - 0.15, TRIM)
    slab(f, -1.29, F, y - half - 0.2, y + half + 0.2, g - 0.15, g, TRIM)
    slab(f, -1.18, -1.04, y - half, y + half, g + 0.74, g + 0.84, TRIM)
    for i in range(1, 7):
        q = y - half + 2 * half * i / 7
        slab(f, -1.15, -1.07, q - 0.04, q + 0.04, g, g + 0.74, TRIM)


def residence(f, w, z, g, kind, k):
    ys, p = centres(-w / 2, w / 2)
    ww, di = min(1.2, p * 0.48), 0 if k & 1 else len(ys) - 1
    dy, hw, paint = ys[di], min(1.08, p / 2 - 0.01), (PAINT + (IRON,))[(k >> 3) % 4]
    holes = [
        (y, 1.16, z + 0.32, z + 3.2, True) if i == di else (y, ww, z + 0.85, g - 0.72, kind == 1)
        for i, y in enumerate(ys)
    ]
    wall(f, -w / 2, w / 2, z, g, holes, TRIM)
    edges = [-w / 2 - 0.18] + [q for h in holes for q in (h[0] - h[1] / 2, h[0] + h[1] / 2)] + [w / 2 + 0.18]
    for a, b in zip(edges[::2], edges[1::2]):
        a, b = a + 0.18, b - 0.18
        raised(f, F, a, b, z, z + 0.42, 0.08, SHADE)
        c = (g - z - 0.8) / 6
        for i in range(6):
            raised(f, F, a, b, z + 0.46 + i * c, z + 0.42 + (i + 1) * c, 0.045, TRIM, 1)
    slab(f, F - 0.13, F, -w / 2, w / 2, g - 0.24, g - 0.04, TRIM)
    for i, (y, a, b, t, arc) in enumerate(holes):
        if i != di:
            sash(f, y, a, b, t, arc, 3, k >> i)
            dress(f, y, a, b, t, arc, kind, 9, k)
    s = z + 2.62
    door(f, dy, z + 0.32, 1.16, 2.3, paint)
    disc(f, -0.07, dy, s, 0.58, GLASS)
    ring(f, -0.13, dy, s, 0.52, 0.06, IVORY)
    ring(f, -0.12, dy, s, 0.2, 0.03, IVORY)
    spokes(f, -0.12, dy, s, 0.22, 0.54, 6, IVORY)
    raised(f, -0.07, dy - 0.58, dy + 0.58, s - 0.05, s + 0.04, 0.12, IVORY, 1)
    ring(f, F, dy, s, 0.58, 0.17, TRIM, 0.09)
    for a in (dy - 0.76, dy + 0.58):
        raised(f, F, a, a + 0.18, z + 0.32, s, 0.09, TRIM, 2)
        slab(f, F - 0.14, F, a - 0.03, a + 0.21, s - 0.08, s + 0.04, TRIM)
    stoop(f, dy, hw, z)
    if kind == 1:
        porch(f, dy, min(0.88, p / 2 - 0.2), z, g)
    lantern(f, dy + (0.93 if di == 0 else -0.93), z + 2.1)
    for a, b in ((-w / 2 + 0.05, dy - hw), (dy + hw, w / 2 - 0.05)):
        if b - a > 0.6:
            slab(f, -1.21, -1.09, a, b, z, z + 0.12, SHADE)
            railing(f, -1.15, a + 0.03, b - 0.03, z + 0.12, z + 1.1, 0.23, 0.12)


def display(f, l, r, z, top, m, k, window):
    S, sill, zt, n = -0.42, z + 0.7, top - 0.52, max(2, int((r - l) / 1.05 + 0.5))
    slab(f, S, -0.02, l, r, z, z + 0.62, m)
    slab(f, S - 0.07, -0.02, l, r, z + 0.62, sill, m)
    raised(f, S, l + 0.04, r - 0.04, z + 0.02, z + 0.13, 0.015, GILT, 1)
    plane(window, -0.06, l, r, sill, top, GLASS)
    retail.bead(f, -.06, (l+r)*.5, sill, r-l, top-sill, GILT, m)
    plane(f, -0.075, l, r, sill, sill + 0.55, OAK)
    slab(f, S, S + 0.07, l, r, zt, zt + 0.07, m)
    slab(f, -0.24, -0.14, (l + r) / 2 - 0.12, (l + r) / 2 + 0.12, top - 0.1, top - 0.05, LAMP)
    d = (r - l) / n
    for i in range(n + 1):
        y = min(r - 0.03, max(l + 0.03, l + i * d))
        slab(f, S, S + 0.06, y - 0.03, y + 0.03, sill, top, BRONZE if 0 < i < n else m)
    for i in range(n):
        a, c, q = l + i * d, l + (i + 0.5) * d, (k + i) % 3
        for j in (1, 2):
            plane(f, S + 0.03, a + d * j / 3 - 0.012, a + d * j / 3 + 0.012, zt, top, m)
        raised(f, S, a + 0.1, a + d - 0.1, z + 0.2, z + 0.54, 0.03, m)
        slab(f, -0.32, -0.08, c - d * 0.3, c + d * 0.3, sill, sill + 0.16, TRIM)
        # Countertop stock changes with the shop. Recess the shelves behind the
        # bronze glazing bars. A display lamp or handbag is about 25 cm wide.
        choice = (k // 29 + i) % 6
        if choice == 3:
            for j in range(2):
                zf = sill + 0.16 + j * 0.565
                slab(f, -0.303, -0.096, c - 0.31, c + 0.31, zf, zf + 0.028, BRONZE)
                for h in range(5):
                    centre = c - 0.212 + h * 0.106
                    height = 0.208 + 0.047 * ((h + j + k) % 4)
                    slab(
                        f,
                        -0.281,
                        -0.121,
                        centre - 0.048,
                        centre + 0.048,
                        zf + 0.03,
                        zf + 0.03 + height,
                        PAINT[(h + j + k) % 7],
                    )
                    slab(f, -0.29, -0.28, centre - 0.038, centre + 0.038, zf + 0.112, zf + 0.124, IVORY)
        elif choice == 4:
            f.lathe(
                -0.21,
                c,
                [(sill + 0.16, 0.089), (sill + 0.218, 0.109), (sill + 0.35, 0.07), (sill + 0.624, 0.025)],
                BRONZE,
                9,
            )
            f.lathe(-0.21, c, [(sill + 0.601, 0.151), (sill + 0.893, 0.085)], IVORY if i % 2 else LAMP, 10)
            f.ball(-0.21, c, sill + 0.927, 0.028, 0.028, 0.044, GILT, 6, 4)
        elif choice == 5:
            slab(f, -0.3, -0.094, c - 0.191, c + 0.191, sill + 0.159, sill + 0.476, PAINT[(i + k) % 8])
            f.arch(-0.24, c, sill + 0.47, 0.093, 0.022, 0.042, BRONZE, 6)
            slab(f, -0.312, -0.298, c - 0.168, c + 0.168, sill + 0.314, sill + 0.328, GILT)
            slab(f, -0.328, -0.309, c - 0.027, c + 0.027, sill + 0.302, sill + 0.359, BRONZE)
        elif q == 0:
            raised(f, -0.1, c - 0.27, c + 0.27, sill + 0.25, sill + 1.0, 0.05, GILT)
            plane(f, -0.155, c - 0.2, c + 0.2, sill + 0.32, sill + 0.93, PAINT[(k + i) // 3 % 3])
        elif q == 1:
            for j in range(3):
                slab(
                    f,
                    -0.28,
                    -0.12,
                    c - 0.24 + j * 0.17,
                    c - 0.1 + j * 0.17,
                    sill + 0.16,
                    sill + 0.5 + 0.07 * j,
                    PAINT[j],
                )
        else:
            f.lathe(
                -0.2,
                c,
                [(sill + 0.16, 0.06), (sill + 0.36, 0.11), (sill + 0.52, 0.04), (sill + 0.6, 0.08)],
                IVORY,
                7,
            )


def shop(f, w, z, g, kind, sign, k):
    m, zf, side = PAINT[k % len(PAINT)], g - 0.92, 1 if k & 8 else -1
    m = {
        "BALENCIAGA": IRON,
        "CAFFE NERO": 185,
        "CHRISTIAN LOUBOUTIN": 184,
        "BURBERRY": IRON,
        "TWG TEA": 183,
        "MALONE SOULIERS": 190,
        "ZARA": IRON,
        "TOMMY HILFIGER": 185,
    }.get(sign, m)
    l, r, house, posts = -w / 2 + 0.36, w / 2 - 0.36, None, [-w / 2 + 0.18, w / 2 - 0.18]
    if w > 8:
        if side > 0:
            house, r = r - 0.6, r - 1.56
            posts.append(r + 0.18)
        else:
            house, l = l + 0.6, l + 1.56
            posts.append(l - 0.18)
    for y in posts:
        slab(f, -0.5, -0.02, y - 0.18, y + 0.18, z, zf, m)
        raised(f, -0.5, y - 0.18, y + 0.18, z, z + 0.32, 0.05, m)
        raised(f, -0.5, y - 0.1, y + 0.1, z + 0.5, zf - 0.28, 0.03, m)
        raised(f, -0.5, y - 0.18, y + 0.18, zf - 0.15, zf - 0.05, 0.06, GILT)
    for y in posts[:2]:
        slab(f, -0.66, -0.02, y - 0.16, y + 0.16, zf, g - 0.24, m)
        raised(f, -0.66, y - 0.08, y + 0.08, zf + 0.12, g - 0.36, 0.03, GILT)
    slab(f, -0.52, -0.02, -w / 2 + 0.34, w / 2 - 0.34, zf, g - 0.24, m)
    for a in (zf + 0.05, g - 0.31):
        plane(f, -0.527, -w / 2 + 0.42, w / 2 - 0.42, a, a + 0.02, GILT)
    slab(f, -0.74, -0.02, -w / 2, w / 2, g - 0.24, g - 0.09, m)
    slab(f, -0.68, -0.02, -w / 2, w / 2, g - 0.09, g, LEAD)
    if sign:
        letters(
            f,
            sign,
            -0.54,
            0,
            (zf + g - 0.24) / 2 - 0.16,
            min(w - 1.7, len(sign) * 0.36),
            0.32,
            IRON if m in (187, 182, 190) else GILT,
        )
    if house is not None:
        slab(f, -0.46, -0.02, house - 0.6, house + 0.6, z, z + 0.15, SHADE)
        door(f, house, z + 0.15, 1.2, 2.15, (PAINT + (IRON,))[(k >> 4) % 4])
        plane(f, -0.07, house - 0.6, house + 0.6, z + 2.3, zf, GLASS)
        raised(f, -0.07, house - 0.6, house + 0.6, z + 2.28, z + 2.36, 0.12, IVORY, 1)
    c, d = (l + r) / 2, 0.55
    window=retail.room(f,w,"western rows",sign)
    display(f, l, c - d, z, zf, m, k, window)
    display(f, c + d, r, z, zf, m, k + 1, window)
    slab(f, -0.46, -0.02, c - d, c + d, z, z + 0.06, SHADE)
    plane(window, -0.07, c - d, c + d, z + 0.06, zf, GLASS)
    for a, b, u, v in (
        (-d, d, 0.06, 0.8),
        (-d, -d + 0.12, 0.8, 2.3),
        (d - 0.12, d, 0.8, 2.3),
        (-d, d, 2.2, 2.34),
    ):
        raised(f, -0.07, c + a, c + b, z + u, z + v, 0.05, m)
    raised(f, -0.12, c - 0.38, c + 0.38, z + 0.32, z + 0.7, 0.03, m)
    raised(f, -0.12, c - 0.46, c + 0.46, z + 0.08, z + 0.25, 0.015, GILT)
    slab(f, -0.2, -0.16, c + 0.4, c + 0.44, z + 0.95, z + 1.45, GILT)
    if k & 2 or (not sign and k % 3 != 1):
        n = max(6, int((r - l) / 0.38))
        for i in range(n):
            a, b, q = l + (r - l) * i / n, l + (r - l) * (i + 1) / n, IVORY if i % 2 and k % 4 else m
            f.face((-0.52, a, zf), (-0.52, b, zf), (-1.25, b, zf - 0.42), (-1.25, a, zf - 0.42), q)
            f.face(
                (-1.25, a, zf - 0.42),
                (-1.25, b, zf - 0.42),
                (-1.25, b - 0.07, zf - 0.64),
                (-1.25, a + 0.07, zf - 0.64),
                q,
            )
        for y in (l + 0.03, r - 0.03):
            f.rail((-0.5, y, zf - 0.5), (-1.24, y, zf - 0.43), 0.03, IRON)
    else:
        for y in (l + 0.1, r - 0.1):
            f.rail((-0.6, y, g - 0.1), (-1.0, y, g - 0.02), 0.03, GILT)
            slab(f, -1.08, -0.92, y - 0.09, y + 0.09, g - 0.16, g - 0.03, GILT)
            slab(f, -1.05, -0.95, y - 0.05, y + 0.05, g - 0.21, g - 0.16, LAMP)


def centres(a, b):
    n = max(1, int((b - a) / 2.45 + 0.5))
    p = (b - a) / n
    return [a + p * (i + 0.5) for i in range(n)], p


def roof(f, w, T, kind, k, m, ys):
    e = w / 2
    row = (
        [(-0.42, T), (2.3, T + 1.35), (5.0, T), (2.3, T)]
        if kind == 2
        else [(0.1, T), (1.0, T + 1.15), (3.4, T + 1.25), (4.4, T)]
    )
    for i in range(2 if kind == 2 else 3):
        (a, b), (c, d) = row[i], row[i + 1]
        f.face((a, -e, b), (a, e, b), (c, e, d), (c, -e, d), LEAD if kind < 2 and i == 1 else ROOF)
    for y in (-e, e):
        f.face(*[(a, y, b) for a, b in row], m)
    if kind == 2 and k % 4 != 2:
        q = min(1.9, w * 0.24)
        f.gable(F - 0.04, 0, T, q, 1.72, 2.5, m)
        for s in (-q, q):
            f.face((F, s, T + 0.03), (F, 0, T + 1.75), (2.2, 0, T + 1.75), (2.2, s, T + 0.03), ROOF)
            f.rail((F - 0.06, s, T + 0.05), (F - 0.06, 0, T + 1.75), 0.15, ASH)
        slab(f, F - 0.12, F, -0.07, 0.07, T + 1.7, T + 1.98, ASH)
        disc(f, F - 0.06, 0, T + 0.68, 0.3, GLASS, 8)
        ring(f, F - 0.05, 0, T + 0.68, 0.3, 0.13, ASH, 0.06, 12, 2 * pi, STOCK)
    else:
        slab(f, F, -0.02, -e, e, T, T + 0.28, m)
        slab(f, F - 0.05, 0.03, -e, e, T + 0.28, T + 0.36, TRIM)
        for y in ys[::2] if len(ys) > 3 else ys:
            slab(f, 0.25, 1.3, y - 0.52, y + 0.52, T + 0.05, T + 1.16, LEAD)
            slab(f, 0.12, 1.4, y - 0.6, y + 0.6, T + 1.16, T + 1.24, LEAD)
            plane(f, 0.235, y - 0.42, y + 0.42, T + 0.2, T + 1.1, GLASS)
            for a, b, c, d in (
                (-0.45, -0.37, 0.2, 1.12),
                (0.37, 0.45, 0.2, 1.12),
                (-0.02, 0.02, 0.2, 1.12),
                (-0.45, 0.45, 0.62, 0.68),
                (-0.45, 0.45, 1.05, 1.13),
            ):
                plane(f, 0.21, y + a, y + b, T + c, T + d, IVORY)
    y = (e - 0.36) * (1 if k & 4 else -1)
    slab(f, 1.6, 3.0, y - 0.29, y + 0.29, T, T + 1.58, BRICK if kind == 2 else STOCK)
    slab(f, 1.54, 3.06, y - 0.34, y + 0.34, T + 1.58, T + 1.68, ASH)
    for x in (1.87, 2.3, 2.73):
        f.lathe(x, y, [(T + 1.68, 0.12), (T + 1.97, 0.09)], BRICK, 7)


def facade(f, w, h, kind, sign):
    z0, T, e = 0.125 - f.z, h, w / 2
    k = ((abs(int(f.key)) + int(w * 7 + h * 13)) * 2654435761 & 0xFFFFFFFF) >> 9
    m, stone = (STOCK, TRIM, BRICK)[kind], ASH if kind == 2 else TRIM
    g = 4.0 + max(0, min(0.6, (h - 10.8) * 0.045))
    plane(f, -0.015, -e, e, z0, T, PANE)
    for y in (-e, e):
        f.face((F, y, z0), (0, y, z0), (0, y, T), (F, y, T), m)
    if sign in ("SCOTTS", "AUBAINE"):
        dining(f, w, z0, g, sign)
    elif sign or kind == 2:
        shop(f, w, z0, g, kind, sign, k)
    else:
        residence(f, w, z0, g, kind, k)
    room = T - g - 0.75
    n = max(2, int(room / 3.25 + 0.5))
    share = [1.22 - 0.52 * i / (n - 1) for i in range(n)]
    p, bf = 0.72, max(1.5, min(2.2, w * 0.24))
    R, z = bf / 2 + p, g
    whole, pitch = centres(-e, e)
    entry = None if sign or kind != 1 else whole[0 if k & 1 else -1]
    for i in range(n):
        H = room * share[i] / sum(share)
        bay = kind == 2 and i < n - 1 and k % 5 != 1
        zones = [(-e, e)] if kind < 2 else [(-e, -R), (R, e)] if bay else [(-e, -R), (-R, R), (R, e)]
        b = z + (0.2 if i == 0 and kind < 2 else 0.72 * min(1, H / 3))
        for a, c in zones:
            ys, q = centres(a, c)
            ww = min(1.2, q * 0.48)
            t = min(z + H - (0.82 if kind == 1 and i == 0 else 0.42), b + ww * 2.9)
            arc = kind == 2 and i == n - 1 and t - b > ww
            wall(f, a, c, z, z + H, [(y, ww, b, t, arc) for y in ys], m)
            for j, y in enumerate(ys):
                sash(f, y, ww, b, t, arc, 2 if kind == 2 else 3, k >> (i + j) % 11)
                dress(f, y, ww, b, t, arc, kind, i, k)
                if i == 0 and kind < 2 and y != entry and not (kind == 0 and k & 2):
                    balcony(f, y - ww / 2 - 0.22, y + ww / 2 + 0.22, z + 0.18, 0.5)
            if kind == 2:
                raised(f, F, a, c, z, z + 0.2, 0.07, ASH, 1)
                raised(f, F, a, c, z + 0.27, z + 0.35, 0.03, STOCK, 1)
            elif i in (1, n - 1):
                raised(f, F, a, c, z - 0.02, z + 0.14, 0.09, TRIM, 1)
        if i == 0 and kind == 0 and k & 2:
            balcony(f, -e + 0.05, e - 0.05, z + 0.18, 0.72)
        if bay:
            L, t = p * 2**0.5, z + H - 0.42
            for a, x, y, d in (
                (0, F - p, 0, bf),
                (-pi / 4, F - p / 2, bf / 2 + p / 2, L),
                (pi / 4, F - p / 2, -bf / 2 - p / 2, L),
            ):
                c = f.child(x - F * cos(a), y - F * sin(a), a)
                ww = d * (0.54 if a else 0.62)
                wall(c, -d / 2, d / 2, z, z + H, [(0, ww, b, t, False)], m)
                sash(c, 0, ww, b, t, False, 2, k + i)
                raised(c, F, -d / 2, d / 2, b - 0.11, b, 0.09, ASH, 1)
                raised(c, F, -d / 2, d / 2, t, t + 0.22, 0.05, ASH, 1)
                raised(c, F, -d / 2, d / 2, z, z + 0.2, 0.07, ASH, 1)
            if i == 0:
                f.face((F, -R, z), (F, R, z), (F - p, bf / 2, z), (F - p, -bf / 2, z), ASH)
            if i == n - 2:
                u, v = z + H, z + H + 0.42
                f.face(
                    (F - p - 0.06, -bf / 2, u), (F - p - 0.06, bf / 2, u), (F, bf / 2, v), (F, -bf / 2, v), LEAD
                )
                for s in (-1, 1):
                    f.face(
                        (F - p - 0.06, s * bf / 2, u),
                        (F - p / 2, s * (R - p / 2), u),
                        (F, s * R, u),
                        (F, s * bf / 2, v),
                        LEAD,
                    )
        z += H
    plane(f, F, -e, e, z, T, m)
    if kind == 2:
        for a in (-e, e - 0.3):
            raised(f, F, a, a + 0.3, g, z, 0.08, m, 2)
    raised(f, F, -e, e, z + 0.02, z + 0.14, 0.08, stone, 1)
    slab(f, F - 0.2, F, -e, e, T - 0.32, T - 0.17, stone)
    slab(f, F - 0.46, F, -e, e, T - 0.17, T, stone)
    c = max(8, int(w / 0.58))
    for i in range(c):
        y = -e + w * (i + 0.5) / c
        raised(f, F, y - 0.07, y + 0.07, T - 0.42, T - 0.17, 0.36, stone, 2)
    f.rail((F - 0.13, e - 0.12, g + 0.02), (F - 0.13, e - 0.12, T - 0.4), 0.08, LEAD)
    roof(f, w, T, kind, k, m, whole)


def table(f):
    f.lathe(0, 0, [(0.01, 0.203), (0.05, 0.211), (0.114, 0.08), (0.59, 0.044), (0.68, 0.17)], IRON, 9)
    f.lathe(0, 0, [(0.667, 0.392), (0.706, 0.424), (0.722, 0.425)], BRONZE, 16)
    f.lathe(0, 0, [(0.721, 0.416), (0.739, 0.406)], TRIM, 16)
    for s in (-1, 1):
        f.lathe(0, s * 0.206, [(0.74, 0.093), (0.764, 0.122), (0.785, 0.109)], IVORY, 10)
        f.lathe(-0.178, s * 0.117, [(0.741, 0.034), (0.813, 0.012), (0.873, 0.034), (0.913, 0.037)], BRONZE, 6)
        f.block(0.142, s * 0.215, 0.74, 0.017, 0.181, 0.012, IRON)
        # Bentwood cafe chairs with a low cane back and two slender cross braces.
        g = f.child(0, s * 0.634, s * pi / 2)
        for a in (-0.145, 0.145):
            for b in (-0.15, 0.15):
                g.rail((a * 1.24, b * 1.2, 0), (a, b, 0.416), 0.034, OAK)
            g.rail((0.145, a, 0.407), (0.211, a, 0.851), 0.037, OAK)
            g.rail((0.156, a, 0.481), (0.207, -a, 0.813), 0.022, BRONZE)
        g.lathe(0, 0, [(0.391, 0.207), (0.439, 0.213)], OAK, 10)
        for j in range(-2, 3):
            x = 0.202 - 0.009 * j * j
            g.block(x, j * 0.073, 0.774, 0.044, 0.081, 0.103, 183 if j % 2 else IVORY)
    f.lathe(0.19, 0, [(0.741, 0.044), (0.778, 0.017), (0.947, 0.023)], BRONZE, 8)
    f.lathe(0.19, 0, [(0.87, 0.071), (0.961, 0.043)], LAMP, 8)


def dining(f, w, z, g, sign):
    window=retail.room(f,w,"dining",sign,7)
    # A sheltered terrace with a clear passage to the central entrance.
    main = sign == "SCOTTS"
    e = w / 2
    h = g - 0.85
    trim = IRON if main else 190
    slab(f, -0.25, -0.02, -e, e, z, g, ASH)
    for s in (-1, 1):
        m = (e + 0.43) / 2
        span = (e - 1.08) / 2
        plane(window, -0.271, s * m - span, s * m + span, z + 0.31, h - 0.05, GLASS)
        for i in (-1, 0, 1):
            y = s * m + i * span
            slab(f, -0.428, -0.26, y - 0.048, y + 0.048, z + 0.31, h, trim)
        for a in (z + 0.32, 1.18, 2.46):
            slab(f, -0.432, -0.269, s * m - span, s * m + span, a, a + 0.067, trim)
        for y in (s * 0.784, s * (e - 0.154)):
            slab(f, -0.502, -0.25, y - 0.154, y + 0.154, z, g, TRIM)
            slab(f, -0.568, -0.25, y - 0.202, y + 0.202, z, z + 0.344, SHADE)
        # The canopy has its own slope, scalloped valance, projecting rods and underside.
        a, b = s * m - span - 0.061, s * m + span + 0.061
        cloth = 183 if main else IVORY
        f.face((-0.521, a, h), (-0.521, b, h), (-2.33, b, h - 0.457), (-2.33, a, h - 0.457), cloth)
        f.face((-2.331, a, h - 0.45), (-2.331, b, h - 0.45), (-2.331, b, h - 0.66), (-2.331, a, h - 0.66), cloth)
        f.rail((-2.345, a, h - 0.624), (-2.345, b, h - 0.624), 0.028, GILT)
        for y in (a, b):
            f.rail((-0.54, y, 2.11), (-2.321, y, h - 0.475), 0.042, BRONZE)
            f.rail((-0.54, y, h - 0.01), (-2.329, y, h - 0.468), 0.046, BRONZE)
        letters(
            f,
            sign,
            -2.35,
            s * m,
            h - 0.591,
            min(1.43, (b - a) * 0.74),
            0.106,
            IVORY if main else IRON,
            serif=True,
        )
        table(f.child(-1.305, s * m, 0, 0.225))
        f.block(-2.072, s * m, 0.223, 0.401, span * 1.646, 0.452, trim)
        f.block(-2.072, s * m, 0.656, 0.443, span * 1.671, 0.042, BRONZE)
        for j in range(-4, 5):
            f.ball(-2.072, s * m + j * 0.172 * span, 0.774, 0.242, 0.243, 0.217, 48, 7, 4)
            for k in (-1, 1):
                f.ball(
                    -2.072 + k * 0.145,
                    s * m + j * 0.172 * span + 0.056 * k,
                    0.914 + 0.089 * cos(j * 4 + k),
                    0.081,
                    0.068,
                    0.074,
                    45,
                    6,
                    3,
                )
    plane(window, -0.332, -0.719, 0.719, z, h, GLASS)
    for j in (-0.68, 0, 0.68):
        f.block(-0.383, j, z, 0.069, 0.086, h - z, IRON)
        if j == 0:
            for s in (-1, 1):
                f.block(-0.452, 0.089 * s, 1.02, 0.052, 0.034, 0.637, BRONZE)
    slab(f, -0.643, -0.263, -e, e, h, g - 0.168, trim)
    slab(f, -0.718, -0.252, -e, e, g - 0.17, g, TRIM)
    if main:
        letters(f, "SCOTTS", -0.657, 0, h + 0.194, 2.55, 0.332, GILT, serif=True)
        f.rail((-0.665, -0.744, h + 0.485), (-0.665, -0.711, h + 0.59), 0.04, GILT)
    else:
        letters(f, sign, -0.657, 0, h + 0.194, min(w - 0.56, len(sign) * 0.422), 0.338, IVORY, serif=True)
    for y in (-e * 0.81, e * 0.81):
        lantern(f.child(-0.185, 0), y, h + 0.266)
