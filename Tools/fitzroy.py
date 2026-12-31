# Design contribution, Claude Opus 5.6
from math import cos, sin, pi
from mesh import quad, tri, beam
from lettering import letters
import retail

BRICK, STONE, CREAM, TRIM, LEAD = 174, 171, 172, 173, 175
GILT, IRON, OAK, BRASS, BLACK, RED = 177, 178, 180, 181, 228, 223
DARK, WARM, DIM, LIT = 201, 231, 235, 247


def ribbon(g, lo, hi, x0, x1, m):
    """Solid between two (y, z) outlines, extruded from x0 (outside) to x1."""

    def q(*v):
        quad(*[g.p(x, *yz) for x, yz in v], m, g.key)

    for a, b, c, d in zip(lo, lo[1:], hi[1:], hi):
        q((x0, a), (x0, d), (x0, c), (x0, b))
        q((x1, a), (x1, b), (x1, c), (x1, d))
        q((x0, d), (x1, d), (x1, c), (x0, c))
        q((x0, a), (x0, b), (x1, b), (x1, a))
    q((x0, lo[0]), (x1, lo[0]), (x1, hi[0]), (x0, hi[0]))
    q((x0, lo[-1]), (x0, hi[-1]), (x1, hi[-1]), (x1, lo[-1]))


def bx(g, x0, x1, y0, y1, z0, z1, m):
    ribbon(g, [(y0, z0), (y1, z0)], [(y0, z1), (y1, z1)], x0, x1, m)


def cyl(g, x, y, z0, z1, r, R, m, n=8):
    def ring(rad, z):
        return [g.p(x + rad * cos(2 * pi * i / n), y + rad * sin(2 * pi * i / n), z) for i in range(n)]

    a, b, top = ring(r, z0), ring(R, z1), g.p(x, y, z1)
    for i in range(n):
        j = (i + 1) % n
        quad(a[i], a[j], b[j], b[i], m, g.key)
        tri(top, b[i], b[j], m, g.key)


def curve(y, half, z, rise, n):
    # n=2 gives a triangular pediment, larger n a segmental one
    return [(y - half + 2 * half * i / n, z + 4 * rise * i / n * (1 - i / n)) for i in range(n + 1)]


def pediment(g, y, half, z, rise, n, p):
    bx(g, -p, 0, y - half, y + half, z, z + 0.09, CREAM)
    lo = curve(y, half, z + 0.09, rise, n)
    ribbon(g, [(v, z + 0.09) for v, _ in lo], lo, -0.07, 0, STONE)
    ribbon(g, lo, [(v, w + 0.1) for v, w in lo], -p - 0.02, 0, CREAM)


def window(g, y, z, w, h, floor, lit):
    a, b, t = y - w / 2, y + w / 2, z + h
    bx(g, 0.24, 0.34, a, b, z, t, DIM if lit else DARK)
    for u, v in ((a, a + 0.08), (b - 0.08, b)):
        bx(g, 0.12, 0.24, u, v, z, t, CREAM)
    for u, v, x in ((z, z + 0.13, 0.14), (z + h * 0.5, z + h * 0.5 + 0.07, 0.13), (t - 0.08, t, 0.14)):
        bx(g, x, 0.24, a + 0.08, b - 0.08, u, v, CREAM)
    for k in (1, 2):
        c = a + w * k / 3
        bx(g, 0.19, 0.24, c - 0.016, c + 0.016, z + h * 0.5 + 0.07, t - 0.08, CREAM)
    bx(g, 0.19, 0.24, y - 0.016, y + 0.016, z + 0.13, z + h * 0.5, CREAM)
    for u in (a - 0.17, b):
        bx(g, -0.08, 0, u, u + 0.17, z, t, CREAM)
        bx(g, -0.13, 0, u + 0.02, u + 0.15, z - 0.32, z - 0.14, STONE)
        bx(g, -0.16, 0, u + 0.02, u + 0.15, t + 0.02, t + 0.2, STONE)
    bx(g, -0.18, 0.2, a - 0.25, b + 0.25, z - 0.14, z + 0.03, STONE)
    bx(g, -0.1, 0, a - 0.17, b + 0.17, t, t + 0.2, CREAM)
    ribbon(
        g,
        [(y - 0.08, t - 0.04), (y + 0.08, t - 0.04)],
        [(y - 0.13, t + 0.2), (y + 0.13, t + 0.2)],
        -0.15,
        0,
        STONE,
    )
    pediment(g, y, w / 2 + 0.3, t + 0.2, (0.3, 0.32, 0.16)[floor], (12, 2, 12)[floor], 0.22)


def shop_bay(g, y0, y1, door):
    room = retail.room(g.child(0, (y0+y1)*.5), y1-y0, "Fitzroy Tavern", "TAVERN")
    glass = g.child(0, 0, key=room.key)
    s = (y1 - y0 - 0.44) / 4
    for k in range(4):
        l = y0 + 0.22 + s * k
        r, c = l + s, l + s / 2
        d = door and k in (1, 2)
        p, t = (0.05, 1.15) if d else (-0.03, 0.98)
        bx(glass, 0.14, 0.34, l, r, 0.23, 3.45, 120)
        for u in (l, r - 0.045):
            bx(g, 0.02, 0.14, u, u + 0.045, t, 3.45, OAK)
        bx(g, p, 0.14, l, r, 0.23, t, OAK)
        bx(g, p - 0.05, 0.14, l, r, 0.23, 0.37, BLACK)
        bx(g, p - 0.025, p, l + 0.08, r - 0.08, 0.46, t - 0.1, TRIM)
        bx(g, p - 0.045, p - 0.025, l + 0.13, r - 0.13, 0.51, t - 0.15, RED)
        bx(g, p - 0.05, 0.14, l, r, t, t + 0.06, TRIM)
        bx(g, -0.02, 0.14, l, r, 2.62, 2.7, OAK)
        arch = curve(c, s / 2 - 0.045, 3.02, 0.32, 8)
        ribbon(g, arch, [(v, 3.45) for v, _ in arch], 0.05, 0.14, OAK)
        # etched dado, nested diamonds and a radiating fan in the cut glass
        bx(g, 0.133, 0.14, l + 0.08, r - 0.08, t + 0.12, t + 0.4, DIM)
        zc = (t + 3.02) / 2
        for q in (1, 0.55):
            u, v = (s / 2 - 0.09) * q, (2.52 - zc) * q
            pts = [(c - u, zc), (c, zc + v), (c + u, zc), (c, zc - v)]
            for a, b in zip(pts, pts[1:] + pts[:1]):
                g.rail((0.128, *a), (0.128, *b), 0.014, BRASS)
        for i in range(1, 6):
            v = pi * i / 6
            g.rail((0.128, c, 2.72), (0.128, c + cos(v) * (s / 2 - 0.1), 2.72 + sin(v) * 0.48), 0.012, BRASS)
        if d:
            h = r - 0.1 if k == 1 else l + 0.1
            g.rail((-0.03, h, 1.25), (-0.03, h, 1.75), 0.035, BRASS)
            for z in (1.3, 1.7):
                g.rail((-0.03, h, z), (0.13, h, z), 0.025, BRASS)


def lantern(g, y):
    x = -0.34
    g.rail((-0.12, y, 3.2), (x, y, 3.2), 0.025, IRON)
    g.rail((-0.12, y, 2.95), (-0.27, y, 3.2), 0.018, IRON)
    g.rail((x, y, 3.2), (x, y, 3.08), 0.018, IRON)
    cyl(g, x, y, 2.98, 3.1, 0.15, 0.025, IRON, 6)
    cyl(g, x, y, 2.68, 2.98, 0.075, 0.12, LIT, 6)
    cyl(g, x, y, 2.63, 2.68, 0.04, 0.085, IRON, 6)
    for i in range(6):
        c, s = cos(i * pi / 3), sin(i * pi / 3)
        g.rail((x + 0.08 * c, y + 0.08 * s, 2.67), (x + 0.125 * c, y + 0.125 * s, 2.99), 0.014, IRON)


def hanging_sign(g, y):
    g.rail((0, y, 6.25), (-1.2, y, 6.25), 0.045, IRON)
    bx(g, -0.04, 0, y - 0.07, y + 0.07, 5.35, 6.4, IRON)
    for cx, cz, r in ((-0.2, 6.07, 0.14), (-0.24, 6.43, 0.15), (-0.6, 6.38, 0.1)):
        pts = [
            (cx + r * (1 - i / 22) * cos(i * pi / 7), y, cz + r * (1 - i / 22) * sin(i * pi / 7))
            for i in range(18)
        ]
        for a, b in zip(pts, pts[1:]):
            g.rail(a, b, 0.02, IRON)
    cyl(g, -1.2, y, 6.2, 6.36, 0.05, 0.01, GILT)
    for x in (-1.0, -0.4):
        g.rail((x, y, 6.25), (x, y, 6.02), 0.018, IRON)
    bx(g, -1.12, -0.28, y - 0.035, y + 0.035, 5.02, 6.02, BLACK)
    for z in (5.02, 6.02):
        g.rail((-1.14, y, z), (-0.26, y, z), 0.085, GILT)
    for x in (-1.12, -0.28):
        g.rail((x, y, 5.02), (x, y, 6.02), 0.085, GILT)
    for a in (-pi / 2, pi / 2):
        h = g.child(-0.7, y, a)
        letters(h, "FITZROY", -0.05, 0, 5.62, 0.66, 0.17, GILT, serif=True)
        letters(h, "TAVERN", -0.05, 0, 5.32, 0.62, 0.16, GILT, serif=True)


def facade(g, W, n, front):
    P, hi = W / n, W if front else W - 0.35

    def band(z0, z1, p, m):
        # the front owns the corner square, so the returns meet cleanly
        bx(g, -p, 0, -p if front else 0, W, z0, z1, m)

    def row(z0, z1, p, w, pitch, m):
        k = int((W - 0.6) / pitch)
        for i in range(k + 1):
            y = 0.3 + (W - 0.6) * i / k
            bx(g, -p, 0, y - w / 2, y + w / 2, z0, z1, m)

    for i in range(n):
        shop_bay(g, i * P, (i + 1) * P, i == 1)
    for i in range(n + 1):
        y = i * P
        if i == (0 if front else n):
            continue
        a, b = max(0, y - 0.22), min(W, y + 0.22)
        bx(g, -0.12, 0.33, a, b, 0.23, 3.5, BLACK)
        bx(g, -0.16, -0.12, a, b, 0.23, 0.6, OAK)
        bx(g, -0.15, -0.12, a, b, 3.32, 3.42, GILT)
        for k in range(3):
            c = a + (b - a) * (k + 1) / 4
            bx(g, -0.14, -0.12, c - 0.025, c + 0.025, 0.72, 3.22, OAK)
        for k in range(3):
            bx(g, -0.2 - 0.04 * k, -0.16, a + 0.05, b - 0.05, 3.55 + 0.2 * k, 3.75 + 0.2 * k, OAK)
        if 0 < i < n:
            lantern(g, y)

    bx(g, 0, 0.35, 0, hi, 3.45, 4.37, TRIM)
    band(3.5, 4.15, 0.16, BLACK)
    for z in (3.56, 4.06):
        band(z, z + 0.025, 0.175, GILT)
    for z0, z1, p, m in ((4.15, 4.23, 0.25, OAK), (4.23, 4.32, 0.34, BLACK), (4.32, 4.37, 0.31, LEAD)):
        band(z0, z1, p, m)
    # sign board bridges the central consoles; stacked faces raise the gilding
    w = 7.0 if front else 8.6
    bx(g, -0.31, -0.16, W / 2 - w / 2 - 0.25, W / 2 + w / 2 + 0.25, 3.6, 4.05, BLACK)
    for i in range(4):
        letters(
            g,
            "FITZROY TAVERN",
            -0.322 - 0.012 * i,
            W / 2,
            3.67,
            w,
            0.31,
            GILT if i == 3 else TRIM,
            weight=0.13,
            serif=True,
        )

    ww = 1.5
    for j, (z0, z1, wz, wh) in enumerate(
        ((4.37, 8.2, 4.95, 2.35), (8.2, 12, 8.9, 2.0), (12, 15.2, 12.65, 1.6))
    ):
        bx(g, 0, 0.35, 0, hi, z0, wz, BRICK)
        bx(g, 0, 0.35, 0, hi, wz + wh, z1, BRICK)
        edge = 0
        for i in range(n + 1):
            c = (i + 0.5) * P
            end = hi if i == n else c - ww / 2
            bx(g, 0, 0.35, edge, end, wz, wz + wh, BRICK)
            u = edge + (0.17 if i else 0)
            v = end - (0.17 if i < n else 0)
            for k in range(4):
                z = wz + 0.2 + k * wh / 4
                bx(g, -0.025, 0, u, v, z, z + 0.1, CREAM)
            if i < n:
                window(g, c, wz, ww, wh, j, (i * 3 + j * 2 + front) % 4 == 0)
            edge = c + ww / 2
        if j < 2:
            row(z1 - 0.1, z1, 0.08, 0.1, 0.23, CREAM)
            band(z1, z1 + 0.1, 0.13, CREAM)
            band(z1 + 0.1, z1 + 0.17, 0.19, STONE)

    bx(g, 0, 0.35, 0, hi, 15.2, 15.98, CREAM)
    band(15.2, 15.3, 0.1, STONE)
    row(15.3, 15.48, 0.14, 0.15, 0.5, STONE)
    row(15.48, 15.66, 0.26, 0.17, 0.5, CREAM)
    for z0, z1, p, m in ((15.66, 15.78, 0.32, CREAM), (15.78, 15.9, 0.41, STONE), (15.9, 15.98, 0.38, LEAD)):
        band(z0, z1, p, m)
    bx(g, 0, 0.3, 0, W if front else W - 0.3, 15.98, 16.62, BRICK)
    band(16.62, 16.74, 0.07, STONE)
    bx(g, 0, 0.34, 0, W if front else W - 0.34, 16.62, 16.74, STONE)
    bx(g, -0.05, 0.28, W / 2 - 1.3, W / 2 + 1.3, 16.74, 17.05, BRICK)
    pediment(g.child(-0.05, 0), W / 2, 1.42, 17.05, 0.5, 16, 0.1)
    cap = curve(W / 2, 1.3, 17.05, 0.6, 16)
    ribbon(g, [(v, 17.05) for v, _ in cap], cap, -0.05, 0.28, BRICK)
    for i in range(n + 1):
        if i == (0 if front else n):
            continue
        y = min(W - 0.24, max(0.24, i * P))
        bx(g, -0.04, 0.33, y - 0.2, y + 0.2, 16.74, 17.0, CREAM)
        cyl(g, 0.14, y, 17.0, 17.4, 0.15, 0.02, STONE)
    hanging_sign(g, P if front else W - P)


def chimney(f, x, y, pots):
    h = pots * 0.21
    bx(f, x - 0.35, x + 0.35, y - h, y + h, 15.98, 18.2, BRICK)
    for z, e, m in ((17.5, 0.05, STONE), (18.2, 0.07, BRICK), (18.3, 0.12, STONE)):
        bx(f, x - 0.35 - e, x + 0.35 + e, y - h - e, y + h + e, z, z + 0.1, m)
    for i in range(pots):
        v = y + (i - (pots - 1) / 2) * 0.4
        cyl(f, x, v, 18.4, 18.95, 0.15, 0.115, BRICK)
        cyl(f, x, v, 18.95, 19.03, 0.15, 0.15, TRIM)
        cyl(f, x, v, 19.03, 19.04, 0.1, 0.1, IRON)


def draw(f):
    bx(f, 0.35, 15.32, 0.35, 11, 0.23, 15.9, BRICK)
    bx(f, 0.35, 15.32, 0.35, 11, 15.9, 15.98, LEAD)
    facade(f, 11.0, 3, True)
    facade(f.child(15.32, 0, pi / 2), 15.32, 4, False)

    # shared corner: timber pier, stucco quoins and parapet finial
    bx(f, -0.12, 0.45, -0.12, 0.45, 0.23, 3.5, BLACK)
    bx(f, -0.17, 0.47, -0.17, 0.47, 0.23, 0.6, OAK)
    bx(f, -0.15, 0.46, -0.15, 0.46, 3.32, 3.42, GILT)
    for i in range(25):
        z, a, b = 4.42 + i * 0.43, 0.52, 0.36
        if i % 2:
            a, b = b, a
        bx(f, -0.05, a, -0.05, b, z, z + 0.37, CREAM)
    bx(f, -0.05, 0.4, -0.05, 0.4, 16.74, 17.04, CREAM)
    cyl(f, 0.17, 0.17, 17.04, 17.5, 0.17, 0.02, STONE)

    # plain rear and party parapets
    bx(f, 15.02, 15.32, 0.3, 11, 15.98, 16.62, BRICK)
    bx(f, 0.3, 15.02, 10.7, 11, 15.98, 16.62, BRICK)
    bx(f, 14.98, 15.32, 0.34, 11, 16.62, 16.7, STONE)
    bx(f, 0.34, 14.98, 10.66, 11, 16.62, 16.7, STONE)
    for x, y, pots in ((4.8, 9.6, 4), (10.2, 9.6, 4), (14.4, 4.2, 5)):
        chimney(f, x, y, pots)
    for a, b in (((3, 5.5, 16.02), (12, 5.5, 16.02)), ((7.5, 2, 16.02), (7.5, 9, 16.02))):
        beam(f.p(*a), f.p(*b), 0.06, LEAD, f.key)
