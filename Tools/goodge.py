# Design contribution, Claude Opus 5.6
import retail
from math import cos, sin, pi, atan2
from mesh import quad, tri
from lettering import letters

BRICK, STONE, CREAM, TRIM, LEAD, IRON = 174, 171, 172, 173, 175, 178
GLASS, WARM, OX, BLUE, RED, LIT, WHITE, COAL = 201, 231, 223, 228, 129, 247, 240, 242
F = -0.55  # faience plane


def face(f, pts, m):
    quad(*[f.p(*p) for p in pts], m, f.key)


def bx(f, x0, x1, y0, y1, z0, z1, m):
    """Open-backed box, x0 is the street side."""
    a, b, c, d = (x0, y0), (x0, y1), (x1, y1), (x1, y0)
    for p, q in ((b, a), (c, b), (a, d)):
        face(f, (p + (z0,), q + (z0,), q + (z1,), p + (z1,)), m)
    face(f, [p + (z1,) for p in (a, d, c, b)], m)
    face(f, [p + (z0,) for p in (a, b, c, d)], m)


def arc(f, y, z, r0, r1, x0, x1, m, n=20, a0=0, a1=pi):
    def pt(x, r, i):
        t = a0 + (a1 - a0) * i / n
        return x, y + r * cos(t), z + r * sin(t)

    for i in range(n):
        j = i + 1
        face(f, (pt(x0, r0, i), pt(x0, r0, j), pt(x0, r1, j), pt(x0, r1, i)), m)
        face(f, (pt(x0, r1, i), pt(x0, r1, j), pt(x1, r1, j), pt(x1, r1, i)), m)
        if r0 > 0.03:
            face(f, (pt(x0, r0, i), pt(x1, r0, i), pt(x1, r0, j), pt(x0, r0, j)), m)


def disc(f, y, z, r, x, m, n=20):
    for i in range(n):
        t, u = 2 * pi * i / n, 2 * pi * (i + 1) / n
        tri(
            f.p(x, y, z),
            f.p(x, y + r * cos(u), z + r * sin(u)),
            f.p(x, y + r * cos(t), z + r * sin(t)),
            m,
            f.key,
        )


def frame(f, y, z, w, h, x0, x1, t, m):
    a, b = y - w / 2, y + w / 2
    bx(f, x0, x1, a, a + t, z, z + h, m)
    bx(f, x0, x1, b - t, b, z, z + h, m)
    bx(f, x0, x1, a + t, b - t, z, z + t, m)
    bx(f, x0, x1, a + t, b - t, z + h - t, z + h, m)


def roundel(f, y, z, r, x, text=True):
    disc(f, y, z, r * 0.75, x - 0.02, LIT)
    arc(f, y, z, r * 0.7, r, x - 0.06, x, RED, 28, 0, 2 * pi)
    bx(f, x - 0.1, x, y - r * 1.24, y + r * 1.24, z - r * 0.2, z + r * 0.2, BLUE)
    if text:
        letters(f, "UNDERGROUND", x - 0.115, y, z - r * 0.11, r * 2.1, r * 0.22, LIT)


def sash(g, y, z, w, h):
    frame(g, y, z, w + 0.2, h, -0.09, 0, 0.1, STONE)
    a, b, lo, hi = y - w / 2, y + w / 2, z + 0.1, z + h - 0.1
    face(g, ((-0.018, b, lo), (-0.018, a, lo), (-0.018, a, hi), (-0.018, b, hi)), GLASS)
    bx(g, -0.065, -0.02, a, b, z + h * 0.5 - 0.03, z + h * 0.5 + 0.03, WHITE)
    for k in (-1, 1):
        q = y + k * w / 6
        bx(g, -0.045, -0.02, q - 0.014, q + 0.014, lo, hi, WHITE)
        q = z + h * (0.5 + k * 0.24)
        bx(g, -0.04, -0.02, a, b, q - 0.014, q + 0.014, WHITE)
    bx(g, -0.17, 0, y - w / 2 - 0.15, y + w / 2 + 0.15, z - 0.1, z - 0.005, STONE)
    bx(g, -0.13, 0, y - 0.09, y + 0.09, z + h - 0.08, z + h + 0.15, STONE)


def arch_bay(f, c):
    r, s, b, top, n = 1.6, 6.45, 4.65, 8.75, 24
    for i in range(n):
        t, u = pi * i / n, pi * (i + 1) / n
        p, q = c + r * cos(t), c + r * cos(u)
        zp, zq = s + r * sin(t), s + r * sin(u)
        face(f, ((-0.06, p, b), (-0.06, q, b), (-0.06, q, zq), (-0.06, p, zp)), GLASS)
        face(f, ((F, p, zp), (F, q, zq), (F, q, top), (F, p, top)), OX)
    arc(f, c, s, 1.59, 1.75, F - 0.09, -0.03, OX, 24)
    arc(f, c, s, 1.81, 1.89, F - 0.05, F, OX, 24)
    arc(f, c, s, 1.49, 1.585, -0.2, -0.07, WHITE, 24)
    for q in (0.52, 1.02):
        arc(f, c, s, q - 0.025, q + 0.025, -0.15, -0.07, WHITE, 16)
    for i in range(1, 12):
        t = pi * i / 12
        f.rail(
            (-0.12, c + 0.52 * cos(t), s + 0.52 * sin(t)),
            (-0.12, c + 1.52 * cos(t), s + 1.52 * sin(t)),
            0.035,
            WHITE,
        )
    for z in (4.68, 5.5, s - 0.06):
        bx(f, -0.19, -0.07, c - 1.59, c + 1.59, z, z + 0.09, WHITE)
    for k in range(-4, 5):
        w = 0.055 if k in (-4, -1, 1, 4) else 0.02
        bx(f, -0.16, -0.07, c + k * 0.385 - w, c + k * 0.385 + w, 4.78, s - 0.07, WHITE)
    bx(f, F - 0.2, F, c - 0.15, c + 0.15, 7.98, 8.7, OX)
    bx(f, F - 0.25, F, c - 0.22, c + 0.22, 8.55, 8.74, OX)
    for k in (-1, 1):
        arc(f, c + k * 1.55, 8.3, 0.13, 0.2, F - 0.06, F, OX, 14, 0, 2 * pi)
        disc(f, c + k * 1.55, 8.3, 0.09, F - 0.03, OX, 10)


def station(f):
    for k in range(-2, 3):
        y = k * 4.2
        a, b = max(-8.4, y - 0.5), min(8.4, y + 0.5)
        m, w = (a + b) / 2, b - a
        bx(f, F, -0.01, a, b, 0.155, 8.75, OX)
        bx(f, F - 0.1, F, a + 0.01, b - 0.01, 0.155, 0.6, COAL)
        for z in (1.0, 1.8, 2.6, 3.3, 5.3, 6.1):
            bx(f, F - 0.015, F, a + 0.03, b - 0.03, z, z + 0.025, TRIM)
        frame(f, m, 0.8, w * 0.82, 2.65, F - 0.055, F, 0.06, OX)
        frame(f, m, 4.85, w * 0.78, 1.65, F - 0.06, F, 0.065, OX)
        bx(f, F - 0.15, F, a + 0.01, b - 0.01, 6.6, 6.78, OX)
        q = min(0.3, w * 0.38)
        arc(f, m, 7.6, q * 0.65, q, F - 0.1, F, OX, 18, 0, 2 * pi)
        disc(f, m, 7.6, q * 0.55, F - 0.06, OX, 14)
        arc(f, m, 7.3, q * 0.8, q, F - 0.07, F, OX, 10, pi, 2 * pi)
    for c in (-6.3, -2.1, 2.1, 6.3):
        arch_bay(f, c)
        bx(f, F, -0.02, c - 1.6, c + 1.6, 3.6, 4.65, OX)
    # entablature
    for x, a, b, m in (
        (-0.62, 8.75, 9.02, OX),
        (-0.72, 9.02, 9.15, OX),
        (-0.9, 9.3, 9.43, OX),
        (-1.06, 9.43, 9.56, STONE),
    ):
        bx(f, x, -0.01, -8.4, 8.4, a, b, m)
    bx(f, -0.68, -0.01, -8.39, 8.39, 9.15, 9.3, OX)
    for i in range(42):
        y = -8.2 + i * 0.4
        bx(f, -0.84, -0.68, y - 0.09, y + 0.09, 9.16, 9.295, OX)
    # canopy
    bx(f, -1.7, F, -8.3, 8.3, 3.72, 4.32, BLUE)
    for z in (3.68, 4.32):
        bx(f, -1.76, F - 0.01, -8.34, 8.34, z, z + 0.055, WHITE)
    letters(f, "GOODGE STREET", -1.725, 0, 3.86, 5.8, 0.34, LIT, weight=0.14)
    for s in (-1, 1):
        roundel(f, s * 4.2, 4.02, 0.23, -1.71, False)
        for y in (4.2, 8.1):
            f.rail((-1.6, s * y, 4.37), (F, s * y, 5.7), 0.045, IRON)
    for c in (-6.3, -2.1, 2.1, 6.3):
        bx(f, -1.25, -1.1, c - 1.3, c + 1.3, 3.62, 3.675, LIT)
    # projecting double-sided roundel
    for a in (-pi / 2, pi / 2):
        roundel(f.child(-1.55, 0, a, 5.75), 0, 0, 0.64, -0.02)
    bx(f, -1.65, F, -0.035, 0.035, 6.4, 6.47, IRON)
    f.rail((F, 0, 6.95), (-1.5, 0, 6.45), 0.04, IRON)


def ticket_hall(f, c):
    bx(f, -0.04, -0.01, c - 1.6, c + 1.6, 0.155, 3.6, CREAM)
    bx(f, -0.055, -0.04, c - 1.6, c + 1.6, 1.25, 1.38, OX)
    for z in (2.72, 3.3):
        bx(f, -0.3, -0.2, c - 1.4, c + 1.4, z, z + 0.07, LIT)
    bx(f, -0.4, -0.06, c - 1.58, c + 1.58, 2.86, 3.2, BLUE)
    letters(f, "TICKETS" if c < 0 else "WAY OUT", -0.415, c, 2.94, 1.5, 0.18, LIT)
    for k in (-1, 0, 1):
        y = c + k * 0.75
        bx(f, -0.09, -0.055, y - 0.27, y + 0.27, 1.55, 2.5, WARM if k else LIT)
        frame(f, y, 1.5, 0.64, 1.05, -0.13, -0.055, 0.05, IRON)
    for k in range(5):
        y = c + (k - 2) * 0.56
        bx(f, -0.48, -0.1, y - 0.09, y + 0.09, 0.155, 1.1, WHITE)
        bx(f, -0.5, -0.1, y - 0.1, y + 0.1, 1.1, 1.15, COAL)
        bx(f, -0.495, -0.48, y - 0.04, y + 0.04, 0.84, 0.92, LIT if k % 2 else RED)
        if k < 4:
            bx(f, -0.3, -0.27, y + 0.11, y + 0.265, 0.45, 1.03, RED)
            bx(f, -0.3, -0.27, y + 0.295, y + 0.45, 0.45, 1.03, RED)
    # folded lattice gates
    for s in (-1, 1):
        a, b = c + s * 1.57, c + s * 1.3
        for y in (a, b):
            f.rail((-0.51, y, 0.17), (-0.51, y, 2.8), 0.035, IRON)
        for k in range(8):
            z = 0.2 + k * 0.32
            f.rail((-0.51, a, z), (-0.51, b, z + 0.32), 0.02, IRON)
            f.rail((-0.53, b, z), (-0.53, a, z + 0.32), 0.02, IRON)


def shop(f, c, name):
    window=retail.room(f.child(0,c),3.2,"Goodge",name)
    bx(window,-.12,-.01,-1.6,1.6,.65,3.0,120)
    retail.bead(f,-.12,c,.65,3.2,2.35,IRON,OX)
    bx(f, -0.3, -0.01, c - 1.6, c + 1.6, 0.155, 0.65, OX)
    bx(f, -0.4, -0.01, c - 1.6, c + 1.6, 3.0, 3.6, COAL)
    letters(f, name, -0.415, c, 3.14, 1.9, 0.28, LIT)
    for k in range(5):
        y = c + (k - 2) * 0.77
        bx(f, -0.22, -0.12, y - 0.03, y + 0.03, 0.65, 3.0, IRON)
    bx(f, -0.2, -0.12, c - 1.6, c + 1.6, 2.4, 2.46, IRON)
    frame(f, c + 1.15, 0.2, 0.74, 2.18, -0.34, -0.12, 0.07, WHITE)
    f.rail((-0.38, c + 0.9, 1.0), (-0.38, c + 0.9, 1.6), 0.035, WHITE)


def flats(f):
    bx(f, -0.12, -0.01, -8.4, 8.4, 9.56, 24.9, BRICK)
    wall = f.child(-0.12, 0)
    a = atan2(0.83, 0.65)
    for i in range(5):
        z = 9.58 + i * 3.02
        for y in (-7.3, -0.85, 0.85, 7.3):
            sash(wall, y, z + 0.72, 0.85, 1.75)
            if i in (0, 4):
                arc(wall, y, z + 2.48, 0.36, 0.48, -0.12, 0, STONE, 10)
        bx(wall, -0.06, 0, -8.39, 8.39, z + 2.86, z + 2.98, STONE)
        for s in (-1, 1):
            for k in range(5):
                w = 0.42 if k % 2 else 0.27
                y = s * (8.39 - w / 2)
                bx(wall, -0.045, 0, y - w / 2, y + w / 2, z + k * 0.56, z + k * 0.56 + 0.5, STONE)
        for c in (-4.2, 4.2):
            parts = (
                (f.child(-0.95, c), 1.35, (-0.86, 0, 0.86), 0.62),
                (f.child(-0.535, c + 1.675, -a), 0.527, (0,), 0.67),
                (f.child(-0.535, c - 1.675, a), 0.527, (0,), 0.67),
            )
            for g, h, ys, w in parts:
                face(g, ((0, h, z), (0, -h, z), (0, -h, z + 3.02), (0, h, z + 3.02)), BRICK)
                bx(g, -0.07, 0, -h, h, z + 0.06, z + 0.2, STONE)
                bx(g, -0.09, 0, -h, h, z + 2.75, z + 2.94, STONE)
                for y in ys:
                    sash(g, y, z + 0.72, w, 1.75)


def cylinder(f, x, y, z, r, h, m):
    for i in range(10):
        t, u = pi * i / 5, pi * (i + 1) / 5
        p, q = (x + r * cos(t), y + r * sin(t)), (x + r * cos(u), y + r * sin(u))
        face(f, (p + (z,), q + (z,), q + (z + h,), p + (z + h,)), m)
        tri(f.p(x, y, z + h), f.p(*p, z + h), f.p(*q, z + h), COAL, f.key)


def roof(f):
    for c in (-4.2, 4.2):
        face(
            f,
            (
                (-0.12, c - 2, 24.68),
                (-0.12, c + 2, 24.68),
                (-0.95, c + 1.35, 24.68),
                (-0.95, c - 1.35, 24.68),
            ),
            LEAD,
        )
    bx(f, -0.32, -0.01, -8.4, 8.4, 24.9, 25.72, BRICK)
    bx(f, -0.5, -0.01, -8.4, 8.4, 24.75, 24.9, STONE)
    bx(f, -0.8, -0.01, -8.4, 8.4, 25.72, 25.88, STONE)
    arc(f, 0, 25.88, 0.02, 1.2, -0.3, -0.02, BRICK, 24)
    arc(f, 0, 25.88, 1.2, 1.38, -0.42, -0.02, STONE, 24)
    arc(f, 0, 26.4, 0.24, 0.36, -0.4, -0.3, STONE, 18, 0, 2 * pi)
    disc(f, 0, 26.4, 0.25, -0.33, GLASS)
    for y in (-6.7, -2.6, 2.6, 6.7):
        bx(f, -0.68, -0.06, y - 0.65, y + 0.65, 25.88, 27.45, BRICK)
        bx(f, -0.73, -0.03, y - 0.7, y + 0.7, 27.05, 27.16, STONE)
        bx(f, -0.76, -0.02, y - 0.74, y + 0.74, 27.45, 27.6, STONE)
        for k in (-1, 0, 1):
            cylinder(f, -0.38, y + k * 0.42, 27.6, 0.13, 0.5, BRICK)
            cylinder(f, -0.38, y + k * 0.42, 28.1, 0.17, 0.07, TRIM)


def draw(f):
    station(f)
    ticket_hall(f, -2.1)
    ticket_hall(f, 2.1)
    shop(f, -6.3, "CAFE")
    shop(f, 6.3, "NEWS")
    flats(f)
    roof(f)
