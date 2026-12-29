# Design contribution, Claude Opus 5.6
"""Somerset House, the Savoy and the Lyceum. Local x runs into each building; metres."""
from math import cos, sin, pi, tau

from mesh import loft
from bank_forms import Frame, ENAMEL, LANTERN
from wren import (
    ASH,
    TRIM,
    SHADE,
    LEAD,
    GILT,
    IRON,
    OAK,
    BRONZE,
    PANE,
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
from lettering import letters

G = 0.22


def mass(f, x0, x1, y0, y1, z0, z1, m):
    f.block((x0 + x1) / 2, (y0 + y1) / 2, z0, x1 - x0, y1 - y0, z1 - z0, m)


def hip(f, x0, x1, y0, y1, z, rise, inset, m=204):
    def ring(i, h):
        return [
            f.p(x0 + i, y0 + i, h),
            f.p(x1 - i, y0 + i, h),
            f.p(x1 - i, y1 - i, h),
            f.p(x0 + i, y1 - i, h),
        ]

    loft([ring(0, z), ring(inset, z + rise)], m, f.key)


def stack(f, x, y, z, h=2.4, w=2.2, m=198):
    f.block(x, y, z, 1.1, w, h, m)
    f.block(x, y, z + h, 1.4, w + 0.3, 0.22, TRIM)
    for j in range(4):
        v = y + (j - 1.5) * w / 4
        f.lathe(x, v, [(z + h + 0.2, 0.19), (z + h + 0.85, 0.14), (z + h + 0.95, 0.2)], 199, 6)


def balustrade(f, x, y, z, w, step=0.65):
    f.block(x, y, z, 0.4, w, 0.18, SHADE)
    f.block(x, y, z + 0.92, 0.44, w, 0.17, TRIM)
    n = max(1, round(w / 5))
    for j in range(n + 1):
        f.block(x, y + (w - 0.6) * (j / n - 0.5), z, 0.54, 0.6, 1.16, ASH)
    n = int(w / step)
    for j in range(n):
        f.lathe(
            x,
            y + w * ((j + 0.5) / n - 0.5),
            [(z + 0.17, 0.08), (z + 0.42, 0.14), (z + 0.93, 0.07)],
            TRIM,
            5,
        )


def sash(f, y, z, w, h, hood=0, rich=True):
    g = f.child(0, y, 0, 0, f.key * 31 + int(abs(y * 7 + z * 13)) % 997)
    panel(g, -0.03, 0, z, w, h, 201)
    for s in (-1, 1):
        block(g, 0, s * (w / 2 + 0.12), z - 0.05, 0.25, 0.2, h + 0.3, TRIM)
    block(g, 0, 0, z + h, w + 0.02, 0.17, 0.24, TRIM)
    block(g, 0, 0, z - 0.2, w + 0.7, 0.36, 0.18, SHADE)
    block(g, -0.02, 0, z + h * 0.5, w, 0.1, 0.09, ENAMEL)
    if rich:
        for u in (-w / 6, w / 6):
            block(g, -0.02, u, z, 0.05, 0.07, h, ENAMEL)
        for k in (0.25, 0.75):
            block(g, -0.02, 0, z + h * k, w, 0.065, 0.045, ENAMEL)
    if hood:
        block(g, 0, 0, z + h + 0.34, w + 0.85, 0.42, 0.16, TRIM)
        for s in (-1, 1):
            block(g, 0, s * (w / 2 + 0.24), z + h - 0.12, 0.2, 0.32, 0.46, ASH)
    if hood == 2:
        g.gable(-0.4, 0, z + h + 0.5, w / 2 + 0.42, 0.52, 0.4, TRIM)


def grid(f, w, n, levels, sw=1.3, rich=False, hood=0):
    for z, h in levels:
        for j in range(n):
            sash(f, (j - (n - 1) / 2) * w / n, z, sw, h, hood, rich)


def rustic(f, w, n, base=G):
    # Deep horizontal joints, stopping clear of every arch.
    b = w / n
    for j in range(n + 1):
        y, d = (j - n / 2) * b, b - 3
        if j in (0, n):
            d /= 2
            y += d / 2 if j == 0 else -d / 2
        for k in range(9):
            block(f, 0, y, base + 0.12 + k * 0.72, d, 0.24 if k else 0.36, 0.6, ASH)


def bays(f, w, n, ground=True, upper=True, opened=()):
    b = w / n
    if ground:
        rustic(f, w, n)
        block(f, 0, 0, 6.85, w, 0.38, 0.3, TRIM)
    for j in range(n):
        y = (j - (n - 1) / 2) * b
        if ground and j not in opened:
            fan(f, 0, y, 1.2, 1.02, 3, 0.25, PANE, 4)
        if upper:
            sash(f, y, 8.5, 1.55, 3, 2 if j % 2 else 1)
            sash(f, y, 13.3, 1.5, 1.9)
    if upper:
        block(f, 0, 0, 12.5, w, 0.16, 0.22, TRIM)
        cornice(f, 0, 0, 16.3, w, 1, w < 60)
        balustrade(f, 0.25, 0, 17.4, w, 0.8)


def tunnel(f, x0, x1, y, z, r, top, m):
    for i in range(12):
        a, b = pi * i / 12, pi * (i + 1) / 12
        p, q = (y + r * cos(a), z + r * sin(a)), (y + r * cos(b), z + r * sin(b))
        for x in (x0, x1):
            f.face((x, *q), (x, *p), (x, p[0], top), (x, q[0], top), m)
        f.face((x0, *p), (x1, *p), (x1, *q), (x0, *q), SHADE)
    f.arch(x0 - 0.3, y, z, r, 0.42, 0.3, TRIM, 13)


def dome(f, x, y, z, r, m=213):
    f.block(x, y, z, 2.5 * r, 2.5 * r, 0.5 * r, ASH)
    z += 0.5 * r
    f.lathe(
        x,
        y,
        [
            (z, 1.08 * r),
            (z + 0.1 * r, r),
            (z + 0.62 * r, r),
            (z + 0.66 * r, 1.13 * r),
            (z + 0.76 * r, 1.13 * r),
        ],
        TRIM,
        24,
    )
    z += 0.76 * r
    f.lathe(
        x,
        y,
        [(z + r * sin(k * pi / 16), 1.02 * r * cos(k * pi / 16)) for k in range(8)]
        + [(z + 1.02 * r, 0.1 * r)],
        m,
        28,
    )
    f.lathe(x, y, [(z + r, 0.13 * r), (z + 1.15 * r, 0.16 * r), (z + 1.4 * r, 0.02)], GILT, 8)


def lamp(f, x, y, z, h=3.6):
    f.lathe(
        x,
        y,
        [
            (z, 0.32),
            (z + 0.35, 0.25),
            (z + 0.6, 0.08),
            (z + h * 0.6, 0.06),
            (z + h * 0.63, 0.13),
            (z + h, 0.06),
        ],
        IRON,
        8,
    )
    f.lathe(x, y, [(z + h, 0.14), (z + h + 0.5, 0.25)], LANTERN, 6)
    f.lathe(x, y, [(z + h + 0.5, 0.3), (z + h + 0.75, 0.05), (z + h + 0.95, 0.02)], IRON, 6)


def somerset():
    f = Frame(-2301.45, 191.2, -pi / 2 + 0.432, key=2702)
    front, b = f.child(1.4, 0), 55 / 9
    for s in (-1, 1):
        mass(f, 1.4, 15, min(s * 7.67, s * 27.5), max(s * 7.67, s * 27.5), G, 7.2, 198)
        mass(f, 1.4, 15, s * b / 2 - (b - 3) / 2, s * b / 2 + (b - 3) / 2, G, 7.2, 198)
    for y in (-b, 0, b):
        tunnel(f, 1.4, 15, y, 4.2, 1.5, 7.2, 198)
        f.lathe(8, y, [(4.3, 0.12), (4.8, 0.24), (4.9, 0.05)], LANTERN, 6)
        f.rail((8, y, 4.9), (8, y, 5.7), 0.035, IRON)
    mass(f, 1.4, 15, -27.5, 27.5, 7.2, 17.4, 198)
    bays(front, 55, 9, opened=(3, 4, 5))
    for j in range(10):
        y = max(-26.2, min(26.2, (j - 4.5) * b))
        block(front, 0, y, 7.15, 2.6, 1.3, 0.5, ASH)
        for s in (-0.63, 0.63):
            order(front, -0.6, y + s, 7.65, 8.35, 0.44, 12, True)
    block(front, 0, 0, 16, 55, 1.05, 0.66, ASH)
    cornice(front, -0.55, 0, 16.6, 55, 1, True)
    mass(front, 0.7, 9, -9.3, 9.3, 17.4, 22, 198)
    attic = front.child(0.7, 0)
    grid(attic, 18.4, 3, [(18.7, 1.9)], 1.5, True)
    cornice(attic, 0, 0, 21.7, 18.6, 0.9, True)
    for y in (-9, -3.06, 3.06, 9):
        block(attic, 0, y, 17.4, 1.2, 0.9, 1.2, TRIM)
        figure(front.child(0.15, y, 0, 18.6), 2.7, ASH)
    # Royal arms crown the attic; the domed cupola stands on the axis behind.
    front.ball(1, 0, 23.7, 0.35, 1, 1.15, TRIM, 12, 7)
    for s in (-1, 1):
        figure(front.child(1, s * 1.7, 0, 22.5), 2.1, ASH)
        hip(f, 3, 14, min(s * 10, s * 27), max(s * 10, s * 27), 17.5, 2.8, 4)
        stack(f, 9, s * 13, 18.5)
        stack(f, 9, s * 23, 18.5)
    bays(f.child(15, 0, pi), 55, 9, opened=(3, 4, 5))
    # Court floor and the grid of jets.
    mass(f, 1.4, 79, -3 * b / 2, 3 * b / 2, 0.08, 0.25, 212)
    mass(f, 15, 79, -27.5, 27.5, 0.06, 0.24, 212)
    # Individual jets let into a paved court, with flush brass grates and
    # a broken crown of airborne droplets. The paving remains visible.
    for i in range(11):
        for j in range(5):
            h = 1.21 + 0.68 * sin(i * 1.7 + j)
            a = f.child(38 + i * 2.8, (j - 2) * 3.5)
            a.lathe(0, 0, [(0.248, 0.224), (0.27, 0.22)], 208, 12)
            a.lathe(0, 0, [(0.271, 0.046), (0.27 + h * 0.72, 0.024), (0.27 + h, 0.011)], 203, 5)
            for k in range(5):
                t = k * 1.257 + i + j
                r = 0.109 + 0.044 * cos(t)
                a.limb((0, 0, 0.21 + h), (0.078 * cos(t), 0.078 * sin(t), 0.267 + h), 0.014, 0.01, 214, 4)
                a.ball(
                    r * cos(t), r * sin(t), 0.22 + h + 0.089 * cos(7 * t), 0.022, 0.025, 0.032, 203, 5, 3
                )
                a.ball(
                    2 * r * cos(t),
                    2 * r * sin(t),
                    0.23 + 0.64 * h + 0.214 * cos(11 * t),
                    0.018,
                    0.016,
                    0.038,
                    203,
                    5,
                    3,
                )
    for m in [-1, 1]:
        for k in [8.86, 9.18]:
            f.block(52, k * m, 0.255, 32.88, 0.092, 0.012, 212)
    for s in (-1, 1):
        y0, y1 = sorted((s * 27.5, s * 42.5))
        mass(f, 15, 79, y0, y1, G, 17.4, 198)
        hip(f, 15, 79, y0 + 1, y1 - 1, 17.5, 3, 5)
        g = f.child(47, s * 27.5, s * pi / 2)
        bays(g, 64, 11)
        block(g, 0, 0, 7.1, 13, 1.5, 0.4, TRIM)
        for y in (-5.8, -4.5, -1.5, 1.5, 4.5, 5.8):
            order(g, -0.8, y, 7.5, 8.5, 0.45, 10)
        block(g, 0, 0, 16, 13.4, 1.4, 0.7, ASH)
        cornice(g, -0.9, 0, 16.6, 13.4, 0.9, True)
        for x in (22, 32, 62, 72):
            stack(f, x, s * 35, 20)
        # Small clock turret above each side range.
        f.block(47, s * 35, 18, 4, 4, 6.4, ASH)
        dome(f, 47, s * 35, 24.2, 1.6, LEAD)
        clock(g.child(5.45, 0, 0, 22.4), 1.15)
        grid(f.child(47, s * 42.5, -s * pi / 2), 64, 11, [(2, 2.8), (8.5, 3), (13.3, 1.9)])
        for x in (24, 70):
            lamp(f, x, s * 13, 0.24)
    f.block(23, 0, 0.24, 4.2, 5, 1.7, 212)
    f.block(23.3, 0, 1.94, 2.2, 2.2, 2, ASH)
    figure(f.child(23.3, 0, 0, 3.94), 3, BRONZE)
    f.ball(21.6, 0, 2.4, 0.65, 1.7, 0.6, BRONZE, 10, 6)
    # River wing with portico, copper dome and terrace.
    mass(f, 79, 98, -69.5, 69.5, G, 17.4, 198)
    hip(f, 80, 97, -68.5, 68.5, 17.5, 3.4, 6)
    g = f.child(79, 0)
    bays(g, 55, 9)
    block(g, 0, 0, 6.9, 18, 1.8, 0.6, TRIM)
    for y in (-8, -6.6, -2.3, 2.3, 6.6, 8):
        order(g, -1, y, 7.5, 8.5, 0.52, 12, True)
    block(g, 0, 0, 16, 18.2, 1.7, 0.8, ASH)
    cornice(g, -1.1, 0, 16.7, 18.2, 1, True)
    mass(g, 0, 8, -7, 7, 17.4, 20.5, 198)
    pediment(g, 0, 20.5, 14, 2.8, 8)
    dome(f, 88.5, 0, 20.8, 4.3)
    f.rail((88.5, 0, 30), (88.5, 0, 36), 0.1, ENAMEL)
    for s in (-1, 1):
        bays(f.child(79, s * 56), 27, 4)
        for y in (14, 24, 36, 48, 60):
            stack(f, 88.5, s * y, 20.2)
        grid(f.child(88.5, s * 69.5, -s * pi / 2), 19, 3, [(2, 2.8), (8.5, 3), (13.3, 1.9)])
    mass(f, 98, 105.4, -69.5, 69.5, G, 6.95, 198)
    bays(f.child(105.4, 0, pi), 139, 23, upper=False)
    balustrade(f, 105.1, 0, 7.05, 139, 0.8)
    r = f.child(98, 0, pi)
    bays(r, 139, 23, ground=False)
    for y in (-44, 0, 44):
        for v in (-6.04, -3.02, 3.02, 6.04):
            order(r, -0.75, y + v, 7.1, 8.9, 0.48, 10)
        block(r, 0, y, 16, 13.6, 1.35, 0.6, ASH)
        cornice(r, -0.8, y, 16.5, 13.6, 0.9, True)


def savoy():
    f = Frame(-2510.8, 75.3, -pi / 2 + 0.55, key=2703)
    floors = [(6.7, 2.4), (10.2, 2.3), (13.7, 2.2), (17.2, 2.1), (20.7, 1.9)]
    for s in (-1, 1):
        y0, y1 = sorted((s * 6, s * 18))
        mass(f, 1.9, 24, y0, y1, G, 24, 198)
        g = f.child(0, s * 12)
        for t in (-1, 1):
            mass(g, 0, 1.9, min(t * 2.6, t * 6), max(t * 2.6, t * 6), G, 24, 198)
            for k in range(32):
                block(g, 0, t * 5.5, 0.4 + k * 0.72, 0.9, 0.12, 0.62, ASH)
            grid(g.child(0, t * 3.9), 1, 1, floors, 0.9, True)
            order(g, -0.35, t * 2.95, G, 5, 0.3, 10, True)
        # Concave bays: facets follow an arc centred out over the pavement.
        for a in (-0.45, 0, 0.45):
            q = g.child(-2.7 + 4 * cos(a), 4 * sin(a), a)
            q.block(0.3, 0, G, 0.6, 1.95, 23.8, 198)
            grid(q, 1, 1, floors, 1.2, True)
            panel(q, -0.05, 0, 0.7, 1.5, 3.4, 207)
            for z, _ in floors:
                block(q, 0, 0, z - 0.85, 1.9, 0.24, 0.5, TRIM)
                q.ball(-0.24, 0, z - 0.6, 0.13, 0.5, 0.2, ASH, 8, 4)
        cornice(g, 0, 0, 5.2, 12, 0.7, True)
        cornice(g, 0, 0, 23.6, 12, 1.2, True)
        balustrade(g, 0.4, 0, 25, 12)
        hip(f, 1, 24, y0 + 0.4, y1 - 0.4, 24.5, 4.2, 3.6)
        stack(f, 8, s * 12, 27)
        stack(f, 18, s * 12, 27)
        # Passage elevation, balcony and illuminated side canopy.
        c = f.child(12.9, s * 6, s * pi / 2)
        grid(c, 21.5, 6, floors, 1.4, True, 1)
        cornice(c, 0, 0, 23.6, 22, 1.1, True)
        for z in (5.4, 9.3, 16.4):
            cornice(c, 0, 0, z, 22, 0.55)
        for j in range(6):
            y = (j - 2.5) * 3.55
            panel(c, -0.04, y, 0.5, 2.6, 3.2, 207)
            block(c, 0, y + 1.77, G, 0.5, 0.25, 5.1, TRIM)
            c.ball(-0.3, y + 1.77, 5, 0.18, 0.3, 0.35, ASH, 7, 4)
        block(c, 0, 0, 4.05, 15, 1.7, 0.28, 206)
        block(c, -1.7, 0, 4.1, 15, 0.05, 0.16, LANTERN)
        mass(f, 24, 70, min(0, s * 18), max(0, s * 18), G, 25, 198)
        grid(f.child(47, s * 18, -s * pi / 2), 46, 10, floors)
        grid(f.child(94.5, s * 31, -s * pi / 2), 49, 9, floors + [(24.4, 1.9)])
        grid(f.child(70, s * 24.5), 13, 3, floors + [(24.4, 1.9)])
    hip(f, 24, 70, -18, 18, 25, 4.5, 5)
    # Stainless steel entrance at the head of the court.
    h = f.child(24, 0)
    panel(h, -0.05, 0, G, 11.6, 5, 207)
    for j in range(9):
        block(h, -0.06, (j - 4) * 1.4, G, 0.1, 0.12, 4.9, 208)
    grid(h, 11, 4, floors[1:], 1.3, True, 1)
    cornice(h, 0, 0, 24.4, 12, 1.1, True)
    for k, (d, w) in enumerate([(5.2, 9), (5.8, 10.4), (6.4, 11.7)]):
        block(h, 0, 0, 5.1 + k * 0.34, w, d, 0.3, 206)
        block(h, -d, 0, 5.17 + k * 0.34, w - 0.3, 0.05, 0.14, LANTERN)
    block(h, -5.6, 0, 6.12, 11.4, 0.4, 1.45, 206)
    h.gable(-6, 0, 7.57, 5.7, 0.8, 0.4, 206)
    letters(h, "SAVOY", -6.1, 0, 6.35, 7.4, 1.05, 205)
    from castings import savoy as knight

    knight(h.child(-5.8, 0, 0, 8.37))
    h.rail((-6.1, -0.6, 8.4), (-6.1, -0.6, 11.9), 0.06, 217)
    for j, m in enumerate((210, 215, 196, 196, 203, 215)):
        y = (-4.4, -3.4, -2.4, 2.4, 3.4, 4.4)[j]
        h.limb((-5.7, y, 7.6), (-6.2, y, 11), 0.045, 0.03, ENAMEL, 5)
        h.block(-6.05, y - 0.3, 9.6, 0.05, 0.55, 1.2, m)
    # Bracketed Art Deco clock.
    k = f.child(-1.1, 6.8, 0, 8.2)
    k.block(0.6, 0, -0.12, 1.2, 0.2, 0.24, 206)
    k.block(0.12, 0, -0.9, 0.24, 1.8, 1.8, 205)
    k.disk(-0.03, 0, 0, 0.78, 214, 32)
    bezel(k, -0.05, 0, 0, 0.8, 0.09, 206)
    for j in range(12):
        a = j * tau / 12
        k.rail((-0.07, 0.57 * cos(a), 0.57 * sin(a)), (-0.07, 0.7 * cos(a), 0.7 * sin(a)), 0.05, 205)
    k.rail((-0.1, 0, 0), (-0.1, 0.36, 0.2), 0.08, 215)
    k.rail((-0.12, 0, 0), (-0.12, -0.42, 0.42), 0.055, 215)
    # Vertical blade sign, then the theatre marquee.
    f.block(-0.45, -7, 9, 0.5, 1.2, 7.2, 205)
    for j, ch in enumerate("SAVOY"):
        letters(f, ch, -0.78, -7, 14.8 - j * 1.36, 0.75, 1.05, LANTERN)
    block(f, 0, 12, 4.35, 9, 1.8, 0.75, 206)
    block(f, -1.8, 12, 4.4, 8.8, 0.05, 0.09, LANTERN)
    letters(f, "SAVOY THEATRE", -1.88, 12, 4.57, 7.8, 0.44, 217)
    # River block.
    mass(f, 70, 119, -31, 31, G, 28.5, 198)
    r = f.child(119, 0, pi)
    grid(r, 62, 13, [(2, 2.8)] + floors + [(24.4, 1.9)], 1.7, True)
    for z in (5.4, 9.3, 12.8, 16.3, 19.8):
        block(r, 0, 0, z, 62, 0.65, 0.16, TRIM)
        railings(r, -0.58, 0, z + 0.16, 61, 0.75, 0.9)
    cornice(r, 0, 0, 28.1, 62, 1.2, True)
    hip(f, 70, 119, -31, 31, 28.8, 5, 6)
    for x in (80, 108):
        for y in (-20, -7, 7, 20):
            stack(f, x, y, 32, 2.8)
    f.block(94, 0, 33.8, 9, 12, 1.8, 212)


def lyceum():
    f = Frame(-2492.3, 158.4, 0.545, key=2704)
    mass(f, 6, 54, -17, 17, G, 15.5, 203)
    mass(f, 9, 50, -14, 14, 15.5, 20.5, 203)
    hip(f, 9, 50, -14, 14, 20.6, 3, 7)
    for y in (-10, -7.6, -2.8, 2.8, 7.6, 10):
        f.block(1.5, y, G, 2.2, 2.2, 1.45, 205)
        order(f, 1.5, y, 1.67, 11.5, 0.72, 20, True)
        for j in range(20):
            c, s = cos(j * tau / 20), sin(j * tau / 20)
            f.limb(
                (1.5 + 0.72 * c, y + 0.72 * s, 2.5),
                (1.5 + 0.6 * c, y + 0.6 * s, 11.95),
                0.055,
                0.045,
                TRIM,
                4,
            )
    mass(f, 0.6, 6, -11.2, 11.2, 13.17, 14.9, 203)
    pediment(f, 0.75, 15.5, 22.4, 3.7, 8.2, 203)
    letters(f, "LYCEUM THEATRE", 0.5, 0, 13.529, 13.83, 1.043, 205, weight=0.129)
    w = f.child(6, 0)
    for k in range(3):
        block(w, 0, 0, G + k * 0.16, 15, 2.1 - k * 0.6, 0.16, 212)
    for y in (-4.9, 0, 4.9):
        fan(w, 0, y, 0.72, 1.25, 4.1, 0.3, OAK, 4)
        for s in (-0.12, 0.12):
            block(w, -0.1, y + s, 1.6, 0.05, 0.08, 0.8, 217)
        block(w, 0, y, 8.8, 3, 0.14, 2.3, TRIM)
        panel(w, -0.17, y, 9.05, 2.5, 1.8, SHADE)
    for y in (-2.45, 2.45):
        f.rail((3.4, y, 9), (3.4, y, 13.2), 0.05, IRON)
        f.lathe(3.4, y, [(7.6, 0.3), (8.7, 0.42)], LANTERN, 6)
        f.lathe(3.4, y, [(8.7, 0.5), (9.05, 0.12), (9.2, 0.04)], IRON, 6)
        for j in range(6):
            c, s = cos(j * tau / 6), sin(j * tau / 6)
            f.rail((3.4 + 0.33 * c, y + 0.33 * s, 7.5), (3.4 + 0.46 * c, y + 0.46 * s, 8.75), 0.045, IRON)
    for s in (-1, 1):
        for y in (8, 10.4, 16.3):
            block(w, 0, s * y, G, 1, 0.3, 12.9, TRIM)
            block(w, 0, s * y, 12.2, 1.35, 0.5, 0.75, ASH)
        sash(w, s * 13.4, 7.2, 1.8, 3.3, 2)
        panel(w, -0.04, s * 13.4, 0.5, 2.6, 3.4, OAK)
        cornice(w, 0, s * 13.6, 4.7, 6.6, 0.6, True)
        cornice(w, 0, s * 14.2, 14.7, 5.6, 0.9, True)
        g = f.child(30, s * 17, -s * pi / 2)
        grid(g, 46, 8, [(3, 2.4), (8, 2.6)])
        cornice(g, 0, 0, 14.8, 48, 0.8)
        for x in (20, 34):
            stack(f, x, s * 11, 21, 2.2, 2, 203)
        mass(f, 8.4, 11, s * 12.3 - 1.8, s * 12.3 + 1.8, 15.5, 22, 203)
        cornice(f, 8.4, s * 12.3, 21.6, 3.6, 0.8, True)
    a = f.child(9, 0)
    grid(a, 20, 5, [(17.6, 1.5)], 1.4, True)
    cornice(a, 0, 0, 20, 21, 0.8, True)
    f.block(43, 0, 23.2, 7, 9, 2.6, 212)
    for y in (-2.5, 2.5):
        f.lathe(43, y, [(25.7, 1.1), (26.3, 1.1), (26.35, 0.9)], LEAD, 14)


def draw():
    somerset()
    savoy()
    lyceum()
