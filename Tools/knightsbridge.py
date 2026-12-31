import emporium
from math import cos, sin, pi, tau, hypot, sqrt
from mesh import loft
from bank_forms import GLASS, LANTERN, ROOF
from shops import GREEN
from wren import ASH, TRIM, BRICK, LEAD, SHADE, IRON, BRONZE, GILT, block, clock, figure
from lettering import letters
import retail


def prism(f, pts, a, b, m):
    loft([[f.p(x, y, z) for x, z in pts] for y in (a, b)], m, f.key)


def glaze(f, y, z, r, h, m=GLASS, n=12):
    for i in range(n):
        a, b = pi * i / n, pi * (i + 1) / n
        u, v = y + r * cos(a), y + r * cos(b)
        f.face(
            (-0.06, u, z), (-0.06, v, z), (-0.06, v, z + h + r * sin(b)), (-0.06, u, z + h + r * sin(a)), m
        )


def window(f, y, z, w, h, m, cols=3, rows=2, d=0.36, bar=TRIM):
    block(f, 0.05, y, z, w + 0.1, 0.11, h, GLASS)
    for s in (-1, 1):
        block(f, 0.04, y + s * (w / 2 + 0.13), z - 0.05, 0.26, d, h + 0.1, m)
    block(f, 0.06, y, z - 0.26, w + 0.86, d + 0.16, 0.28, m)
    block(f, 0.06, y, z + h, w + 0.7, d + 0.1, 0.34, m)
    for i in range(1, cols):
        block(f, 0.03, y - w / 2 + w * i / cols, z - 0.02, 0.12, 0.21, h + 0.04, bar)
    for j in range(1, rows):
        block(f, 0.02, y, z + h * j / rows, w, 0.17, 0.09, bar)


def arched(f, y, z, r, h, m, cols=3, w=0.34, d=0.45, bar=TRIM):
    glaze(f, y, z, r + 0.04, h)
    f.arch(0.03 - d, y, z + h, r, w, d, m, 13)
    for s in (-1, 1):
        block(f, 0.04, y + s * (r + w / 2), z - 0.05, w, d, h + 0.05, m)
        block(f, 0.05, y + s * (r + w / 2), z + h - 0.12, w + 0.16, d + 0.12, 0.24, m)
    block(f, 0.06, y, z - 0.26, 2 * (r + w) + 0.3, d + 0.18, 0.28, m)
    block(f, 0.02, y, z + h - 0.06, 2 * r, 0.17, 0.12, bar)
    for i in range(1, cols):
        q = -r + 2 * r * i / cols
        block(f, 0.03, y + q, z, 0.1, 0.21, h + sqrt(r * r - q * q), bar)


def entablature(f, y, z, w, d, h, m, step=0.7):
    block(f, 0.05, y, z, w, d * 0.55, h * 0.34, m)
    n = int(w / step)
    for i in range(n):
        block(f, 0.02, y - w / 2 + w * (i + 0.5) / n, z + h * 0.3, step * 0.5, d * 0.8, h * 0.24, m)
    block(f, 0.05, y, z + h * 0.5, w + 0.16, d, h * 0.26, m)
    block(f, 0.05, y, z + h * 0.72, w + 0.3, d * 1.18, h * 0.28, m)


def pier(f, y, z, h, w, d, m, e):
    block(f, 0.05, y, z, w, d, h, m)
    block(f, 0.05, y, z, w + 0.2, d + 0.14, 0.9, e)
    block(f, 0.05, y, z + h * 0.3, w * 0.5, d + 0.07, h * 0.6, e)
    for k in range(3):
        block(f, 0.05, y, z + h - 0.9 + k * 0.28, w + 0.1 + 0.14 * k, d + 0.1 + 0.1 * k, 0.3, e)
    f.ball(-d, y, z + h - 1.25, 0.16, 0.3, 0.3, e, 8, 4)


def parapet(f, x, y, z, w, m):
    block(f, x, y, z, w, 0.4, 0.2, m)
    block(f, x + 0.04, y, z + 0.84, w + 0.06, 0.5, 0.2, m)
    n = int(w / 0.5)
    for i in range(n):
        f.block(x - 0.2, y - w / 2 + w * (i + 0.5) / n, z + 0.18, 0.17, 0.17, 0.68, m)


def lights(f, a, b, step=0.42):
    f.rail(a, b, 0.03, IRON)
    n = max(1, int(hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]) / step))
    for i in range(n):
        x, y, z = [u + (v - u) * (i + 0.5) / n for u, v in zip(a, b)]
        x, q = x - 0.05, 0.045
        f.face((x, y + q, z - q), (x, y - q, z - q), (x, y - q, z + q), (x, y + q, z + q), LANTERN)


def mansard(f, x, y, z, l, w, h, inset):
    rows = []
    for q, i in ((z, 0), (z + h, inset), (z + h + 0.5, inset + 1.4)):
        a, b, c, d = x + i, x + l - i, y - w / 2 + i, y + w / 2 - i
        rows.append([f.p(a, c, q), f.p(b, c, q), f.p(b, d, q), f.p(a, d, q)])
    loft(rows, ROOF, f.key)
    f.block(x + inset, y, z + h - 0.1, 0.3, w - 2 * inset, 0.28, LEAD)


def dormer(f, x, y, z, w, h, m, e):
    g = f.child(x, y, 0, z)
    g.block(1.6, 0, 0, 3.2, w, h, m)
    window(g, 0, h * 0.25, w * 0.5, h * 0.55, e, 2, 2, 0.25)
    g.gable(-0.1, 0, h - 0.02, w * 0.6, w * 0.43, 3.4, ROOF)
    g.gable(-0.3, 0, h, w * 0.56, w * 0.38, 0.3, m)
    for s in (-1, 1):
        g.rail((-0.34, s * w * 0.62, h), (-0.34, 0, h + w * 0.45), 0.17, e)
    g.ball(-0.3, 0, h + w * 0.45 + 0.2, 0.2, 0.2, 0.3, e, 8, 4)


def finial(f, x, y, z, h, r, m):
    f.lathe(
        x,
        y,
        [
            (z, r),
            (z + h * 0.2, r),
            (z + h * 0.24, r * 0.6),
            (z + h * 0.85, r * 0.22),
            (z + h * 0.9, r * 0.45),
            (z + h, r * 0.08),
        ],
        m,
        8,
        pi / 8,
    )


def dome(f, x, y, z, r, drum, rise, m, e, skin, lit=False):
    top = z + drum + 0.1 * r
    f.lathe(
        x,
        y,
        [
            (z, r * 1.08),
            (z + 0.3, r * 1.08),
            (z + 0.36, r),
            (z + drum, r),
            (z + drum + 0.06, r * 1.16),
            (top - 0.02, r * 1.16),
            (top, r * 0.96),
        ],
        m,
        8,
        pi / 8,
    )
    arc = [(-0.9 * r * cos(t * pi / 18), 0, top + rise * sin(t * pi / 18)) for t in range(9)]
    if skin is not None:
        f.lathe(x, y, [(p[2], -p[0]) for p in arc], skin, 24)
    for i in range(8):
        g = f.child(x, y, tau * i / 8 + pi)
        h = g.child(-0.924 * r, 0)
        arched(h, 0, z + drum * 0.24, r * 0.2, drum * 0.66 - r * 0.24, e, 2, r * 0.045, 0.08 * r)
        if skin is not None and r > 3:
            h = g.child(-0.86 * r, 0, 0, top + rise * 0.2)
            h.block(0.15 * r, 0, -0.1, 0.3 * r, 0.3 * r, 0.3 * r, e)
            arched(h, 0, 0.05 * r, 0.08 * r, 0.06 * r, e, 1, 0.035 * r, 0.2)
        g = f.child(x, y, tau * (i + 0.5) / 8 + pi)
        g.limb((-r, 0, z + 0.3), (-r, 0, z + drum), 0.075 * r, 0.065 * r, e, 8)
        finial(g, -1.06 * r, 0, top - 0.05, 0.3 * r, 0.07 * r, e)
        for a, b in zip(arc, arc[1:]):
            g.limb(a, b, 0.05 * r, 0.045 * r, e, 6)
            if lit:
                lights(g, (a[0] - 0.06 * r, 0, a[2] + 0.02 * r), (b[0] - 0.06 * r, 0, b[2] + 0.02 * r), 0.38)
    if f.key == 58190 and r > 6:
        return
    q = top + rise * 0.97
    cap = [
        (0, 0.27),
        (0.1, 0.27),
        (0.12, 0.17),
        (0.45, 0.17),
        (0.48, 0.27),
        (0.55, 0.25),
        (0.72, 0.12),
        (0.82, 0.06),
    ]
    cap += [(1.3, 0.015)] if skin is not None else [(0.9, 0.06)]
    f.lathe(x, y, [(q + a * r, b * r) for a, b in cap], e, 12)
    return q + 0.88 * r


def awning(f, y, w):
    pts = [(-0.36 - 1.6 * sin(t * pi / 8), 3.7 + 1.35 * cos(t * pi / 8)) for t in range(5)]
    for a, b in zip(pts, pts[1:]):
        prism(f, [b, a, (a[0], a[1] - 0.05), (b[0] + 0.05, b[1] - 0.05)], y - w / 2, y + w / 2, GREEN)
    for q in (y - w / 2 + 0.01, y + w / 2 - 0.01):
        e = [(u, q, v) for u, v in pts]
        f.face((-0.36, q, 3.7), e[0], e[1], e[2], GREEN)
        f.face((-0.36, q, 3.7), e[2], e[3], e[4], GREEN)
    block(f, -1.92, y, 3.34, w, 0.06, 0.38, GREEN)
    block(f, -1.91, y, 3.31, w + 0.02, 0.09, 0.05, GILT)
    letters(f, "HARRODS", -2.01, y, 3.44, 2.2, 0.2, GILT)


def bay(f, y, sign=False):
    emporium.jewel(f,y,(int(abs(y)/6)+int(y<0))%4)
    block(f, 0.05, y, 0.18, 4.9, 0.5, 0.56, BRONZE)
    glass = retail.room(f.child(0, y), 4.9, "Harrods", default=2, height=4.2)
    block(glass, 0.05, 0, 0.7, 4.9, 0.11, 4.5, 120)
    for i in range(5):
        block(f, -0.412, y - 2.35 + 1.175 * i, 0.72, 0.106, 0.114, 4.45, BRONZE)
    block(f, 0.05, y, 5.15, 5, 0.42, 1.1, GREEN)
    for z in (5.24, 6.06):
        block(f, 0.05, y, z, 4.8, 0.47, 0.06, GILT)
    if sign:
        letters(f, "HARRODS", -0.42, y, 5.42, 3.4, 0.5, GILT)
    awning(f, y, 4.7)
    window(f, y, 7.5, 4, 3.2, BRICK, 4, 2, 0.5, BRONZE)
    window(f, y, 12.3, 3.7, 2.8, ASH, 3, 2, 0.44, BRONZE)
    arched(f, y, 16.5, 1.75, 1.5, ASH, 3, 0.34, 0.5, BRONZE)
    arc = [(-0.56, y + 1.92 * cos(pi * i / 8), 18 + 1.92 * sin(pi * i / 8)) for i in range(9)]
    for a, b in zip(arc, arc[1:]):
        lights(f, a, b, 0.36)
    for s in (-1, 1):
        f.ball(-0.1, y + s * 1.95, 20.1, 0.2, 0.4, 0.4, ASH, 8, 4)
        window(f, y + s * 1.12, 22.4, 1.4, 1.9, BRICK, 2, 2, 0.4, BRONZE)


def band(f, y, z, w):
    block(f, 0.05, y, z - 0.1, w - 0.04, 0.8, 0.12, GILT)
    block(f, 0.05, y, z, w, 0.92, 0.34, ASH)
    block(f, 0.05, y, z + 0.3, w + 0.04, 1.08, 0.16, BRICK)
    lights(f, (-0.9, y - w / 2, z + 0.17), (-0.9, y + w / 2, z + 0.17))


def jewel_pier(f, y, w=1.1):
    pier(f, y, 0.18, 24.9, w, 0.8, BRICK, ASH)
    for s in (-1, 1):
        lights(f, (-0.79, y + s * w * 0.4, 6.9), (-0.79, y + s * w * 0.4, 23.6))


def harrods(f):
    for s in (-1, 1):
        for i in range(7):
            bay(f, s * (14 + 6 * i), i % 3 == 0)
            dormer(f, 1.5, s * (14 + 6 * i), 28, 2.6, 2.5, BRICK, ASH)
            if i:
                jewel_pier(f, s * (11 + 6 * i))
                finial(f, -0.7, s * (11 + 6 * i), 29.05, 1.7, 0.4, ASH)
        for z in (6.35, 11.35, 15.55, 20.95):
            band(f, s * 32, z, 42)
        entablature(f, s * 32, 25.05, 42, 1.5, 3.05, BRICK)
        parapet(f, -0.8, s * 32, 28.07, 41.6, ASH)
        mansard(f, 1.2, s * 32, 27.8, 14, 43, 4.6, 2.5)
        block(f, 0.1, s * 59, 0.18, 12, 0.7, 27.9, BRICK)
        g = f.child(-0.6, s * 59)
        bay(g, 0, True)
        for y in (-5.4, -3.15, 3.15, 5.4):
            jewel_pier(g, y, 0.9)
        for z in (6.35, 11.35, 15.55, 20.95):
            band(g, 0, z, 12.1)
        entablature(g, 0, 25.05, 12.1, 1.6, 3.15, BRICK)
        parapet(g, -0.8, 0, 28.17, 11.8, ASH)
        dome(g, 6.2, 0, 27.9, 4.4, 5, 5.2, BRICK, ASH, BRICK, True)
    block(f, 0.1, 0, 0.18, 22, 0.7, 27.95, BRICK)
    g = f.child(-0.6, 0)
    for s in (-1, 1):
        bay(g, s * 7.05, True)
        for y in (3.9, 10.2):
            jewel_pier(g, s * y, 1.3)
        for z in (11.35, 15.55):
            band(g, s * 7.05, z, 6.3)
        window(g, s * 1.35, 22.4, 1.7, 1.9, ASH, 2, 2, 0.4, BRONZE)
        dome(g, 2.2, s * 9.6, 28, 1.5, 3.4, 2, BRICK, ASH, BRICK)
    emporium.portal(g)
    arched(g, 0, 0.2, 2.4, 3, ASH, 4, 0.4, 0.75, BRONZE)
    arched(g, 0, 9.1, 2.4, 6.6, ASH, 4, 0.5, 0.7, BRONZE)
    for z in (6.35, 20.95):
        band(g, 0, z, 22.1)
    block(g, 0.04, 0, 6.95, 7.2, 1.7, 1.45, GREEN)
    for z in (7.02, 8.24):
        block(g, 0.05, 0, z, 7.3, 1.77, 0.08, GILT)
        lights(g, (-1.76, -3.6, z + 0.04), (-1.76, 3.6, z + 0.04), 0.24)
    letters(g, "HARRODS", -1.71, 0, 7.3, 6, 0.75, GILT)
    entablature(g, 0, 25.05, 22.2, 1.7, 3.2, BRICK)
    g.block(3.3, 0, 27.9, 6.2, 15.4, 5.2, BRICK)
    h = g.child(0.2, 0)
    arched(h, 0, 29, 1.6, 1.6, ASH, 3, 0.4, 0.6)
    for s in (-1, 1):
        arched(h, s * 4.6, 29, 0.9, 1.7, ASH, 2)
        for y in (2.7, 6.7):
            pier(h, s * y, 28.1, 4.5, 0.8, 0.6, BRICK, ASH)
        h.rail((-1, s * 7.4, 33.75), (-1, 0, 37), 0.4, ASH)
        figure(h.child(-0.4, s * 7.2, 0, 33.9), 1.9, ASH)
        figure(h.child(-1, s * 1.6, 0, 33.6), 1.5, ASH)
    entablature(h, 0, 32.5, 15.6, 1.1, 1.15, ASH, 0.5)
    h.gable(-0.7, 0, 33.6, 7, 3.1, 3, BRICK)
    figure(h.child(-1, 0, 0, 33.6), 2.1, ASH)
    figure(h.child(-0.4, 0, 0, 36.7), 2.3, ASH)
    dome(g, 10, 0, 27.9, 6.4, 9, 7.6, BRICK, ASH, BRICK, True)
    for z in (9.1, 10.7):
        f.rail((-0.6, -17, z), (-1.7, -17, z), 0.12, BRONZE)
    f.block(-2.5, -17, 9, 1.8, 0.5, 1.8, GREEN)
    f.block(-2.5, -17, 10.78, 2, 0.7, 0.14, GILT)
    finial(f, -2.5, -17, 10.9, 0.8, 0.3, GILT)
    for s in (-1, 1):
        clock(f.child(-2.5, -17 + s * 0.3, -s * pi / 2, 9.9), 0.74)


def niche(f, x, y, z, h):
    g, r = f.child(x, y, 0, z), h * 0.25
    glaze(g, 0, 0, r + 0.03, h * 0.9, SHADE, 8)
    g.arch(-0.75, 0, h * 0.9, r, 0.2, 0.78, TRIM, 9)
    for s in (-1, 1):
        block(g, 0.04, s * (r + 0.1), -0.05, 0.2, 0.76, h * 0.9 + 0.05, TRIM)
    block(g, 0.05, 0, -0.3, 2 * r + 0.7, 1, 0.32, ASH)
    block(g, 0.04, 0, -0.6, 2 * r + 0.2, 0.7, 0.32, TRIM)
    figure(g.child(-0.45, 0, 0, 0.02), h, ASH)


def va_bay(f, y):
    window(f, y, 2.8, 3.4, 3.7, TRIM, 3, 3, 0.55)
    arched(f, y, 10.5, 1.65, 3, TRIM, 3, 0.42, 0.65)
    for i in range(3):
        block(f, 0.04, y + (i - 1) * 1.2, 8.15, 0.95, 0.3, 0.8, TRIM)
        f.ball(-0.26, y + (i - 1) * 1.2, 8.55, 0.12, 0.27, 0.27, ASH, 8, 4)
        window(f, y + (i - 1) * 1.15, 17.3, 0.65, 0.85, TRIM, 1, 1, 0.22)


def va_pier(f, y, statue=True):
    block(f, 0.05, y, 0.18, 1.9, 0.4, 18.6, BRICK)
    for z in (2.2, 3.3, 4.4, 5.5, 6.6, 9.75, 14.6, 15.5, 17.4, 18.1):
        block(f, 0.04, y, z, 1.96, 0.46, 0.3, TRIM)
    if statue:
        niche(f, -0.34, y, 10.9, 2.2)
    finial(f, -0.5, y, 21.7, 3, 0.5, TRIM)


def victoria_albert(f):
    for s in (-1, 1):
        for i in range(8):
            y = s * (12 + 6.125 * (i + 0.5))
            va_bay(f, y)
            if i % 3 == 1:
                dormer(f, 0.9, y, 21.7, 4.2, 4, BRICK, TRIM)
            else:
                dormer(f, 1.6, y, 21.7, 2.1, 2.3, TRIM, ASH)
            if i:
                va_pier(f, s * (12 + 6.125 * i))
        block(f, 0.1, s * 69, 0.18, 16, 0.9, 21.7, BRICK)
        mansard(f, 1.1, s * 36.5, 21.6, 14, 49, 5.2, 2.7)
        parapet(f, -0.6, s * 36.5, 21.78, 48.6, TRIM)
        g = f.child(-0.8, s * 69)
        for h, y, w in ((f, s * 36.5, 49), (g, 0, 16.1)):
            for z, d, t in ((0.18, 0.8, 1.4), (7.3, 0.62, 0.4), (9.1, 0.75, 0.32), (16.45, 0.7, 0.36)):
                block(h, 0.05, y, z, w, d, t, TRIM)
                block(h, 0.05, y, z + t - 0.03, w + 0.06, d + 0.14, 0.13, ASH)
            entablature(h, y, 18.75, w, 1.35, 3.05, TRIM, 0.65)
        for q in (-1, 1):
            va_bay(g, q * 3.1)
            va_pier(g, q * 6.4)
            dome(g, 1.8, q * 6.3, 21.7, 1.5, 3.6, 2.2, BRICK, TRIM, LEAD)
        va_pier(g, 0)
        dormer(g, 0.3, 0, 21.7, 6.4, 5, BRICK, TRIM)
        mansard(g, 1.7, 0, 21.6, 13, 15, 7.4, 3)
    block(f, 0.1, 0, 0.18, 24, 1.3, 21.75, BRICK)
    g = f.child(-1.2, 0)
    for k in range(6):
        block(g, 0.3, 0, 0.1, 10.4 + 0.7 * (5 - k), 2.7 + 0.38 * (5 - k), 0.08 + 0.16 * (k + 1), ASH)
    glaze(g, 0, 1.15, 2.74, 5.85, GLASS, 18)
    for s in (-1, 1):
        block(g, 0.03, s * 0.72, 1.12, 1.36, 0.24, 3.4, BRONZE)
        for z in (1.4, 2.45, 3.5):
            block(g, 0.03, s * 0.72, z, 0.95, 0.31, 0.8, GILT if z > 3 else BRONZE)
        block(g, 0.04, s * 1.6, 1.12, 0.3, 0.5, 5.9, TRIM)
        for y in (0.9, 1.8):
            block(g, 0.03, s * y, 5, 0.1, 0.22, 2 + sqrt(7.2 - y * y), TRIM)
        figure(g.child(-0.45, s * 0.95, 0, 4.98), 1.6, ASH)
        for k in range(5):
            r, d = 2.7 + 0.42 * k, 0.3 + 0.3 * k
            block(g, 0.05, s * (r + 0.23), 1.1, 0.46, d + 0.05, 5.92, (TRIM, ASH)[k % 2])
            g.limb((-d - 0.03, s * (r + 0.2), 1.5), (-d - 0.03, s * (r + 0.2), 6.7), 0.13, 0.12, ASH, 8)
            block(g, 0.04, s * (r + 0.23), 6.65, 0.5, d + 0.2, 0.34, TRIM)
        pier(g, s * 5.3, 1, 11.4, 0.9, 1.6, TRIM, ASH)
        figure(g.child(-1.15, s * 4.35, 0, 10.4), 1.5, ASH)
        for z in (3.4, 8.4, 14.9):
            niche(g, -0.02, s * 6.65, z, 1.7)
        for y in (1.75, 5.15):
            figure(g.child(-1.5, s * y, 0, 14.45), 2.5, ASH)
        g.lathe(0.3, s * 9.6, [(0.1, 2.2), (1.7, 2.2), (1.8, 1.9), (25.6, 1.9)], BRICK, 8, pi / 8)
        for i in range(15):
            z = 2.6 + 1.52 * i
            g.lathe(0.3, s * 9.6, [(z, 1.95), (z + 0.34, 1.95)], TRIM, 8, pi / 8)
        dome(g, 0.3, s * 9.6, 25.5, 2.05, 4.2, 2.9, BRICK, TRIM, LEAD)
    block(g, 0.04, 0, 4.6, 5.4, 0.8, 0.4, TRIM)
    figure(g.child(-0.45, 0, 0, 4.98), 2.2, ASH)
    for k in range(5):
        g.arch(-0.3 - 0.3 * k, 0, 7, 2.7 + 0.42 * k, 0.46, 0.35 + 0.3 * k, (TRIM, ASH)[k % 2], 27)
    entablature(g, 0, 12.3, 12.4, 2, 2.2, ASH, 0.5)
    letters(g, "VICTORIA AND ALBERT MUSEUM", -1.11, 0, 12.42, 10.6, 0.46, BRONZE)
    for y in (-3.45, 0, 3.45):
        arched(g, y, 14.9, 1.1, 2.1, TRIM, 2, 0.32, 0.6)
    entablature(g, 0, 18.75, 15, 1.5, 3.2, TRIM, 0.6)
    g.block(6.7, 0, 21.6, 12, 13, 9.3, BRICK)
    for i in range(6):
        g.block(6.7, 0, 22.4 + 1.2 * i, 12.06, 13.06, 0.3, TRIM)
    h = g.child(0.7, 0)
    arched(h, 0, 23.3, 2.2, 2.7, TRIM, 4, 0.5, 0.8)
    for s in (-1, 1):
        arched(h, s * 4.2, 23.3, 0.75, 3, TRIM, 2, 0.28, 0.5)
        pier(h, s * 6, 21.8, 7.9, 0.9, 0.6, BRICK, TRIM)
        for x in (0.4, 11.6):
            finial(h, x, s * 6, 31, 4.2, 0.75, TRIM)
    entablature(h, 0, 29.6, 13.3, 1.3, 1.6, TRIM, 0.55)
    top = dome(h, 6, 0, 30.8, 5, 6.6, 6, TRIM, ASH, None)
    figure(h.child(6, 0, 0, top), 3, GILT)
