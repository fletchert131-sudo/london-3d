# Design contribution, Claude Opus 5.6
"""St Clement Danes and St Mary le Strand: the two island churches of the Strand."""

from math import cos, sin, pi, sqrt

from mesh import loft
from bank_forms import Frame
from wren import (
    ASH,
    TRIM,
    SHADE,
    LEAD,
    EDGE,
    GILT,
    PANE,
    OAK,
    BRONZE,
    around,
    block,
    order,
    fan,
    pediment,
    clock,
    bezel,
)

DARK, BLUE = 202, 215


def sides(f, x, y, l, w):
    for a, d, b in [(0, l / 2, w), (pi / 2, w / 2, l), (pi, l / 2, w), (-pi / 2, w / 2, l)]:
        yield f.child(x - d * cos(a), y - d * sin(a), a), b


def tier(f, x, y, z, l, w, k=1.0, dentils=True):
    # Full-plan slabs give properly mitred corners.
    for dz, d, h, m in [
        (0, 0.13, 0.3, TRIM),
        (0.3, 0.06, 0.36, ASH),
        (0.66, 0.32, 0.14, TRIM),
        (0.8, 0.62, 0.2, TRIM),
        (1.0, 0.49, 0.12, EDGE),
    ]:
        f.block(x, y, z + dz * k, l + 2 * d * k, w + 2 * d * k, h * k, m)
    if dentils:
        for g, b in sides(f, x, y, l, w):
            n = max(3, int(b / (0.5 * k)))
            for j in range(n):
                g.block(
                    -0.16 * k, b * ((j + 0.5) / n - 0.5), z + 0.43 * k, 0.24 * k, 0.24 * k, 0.225 * k, TRIM
                )


def hip(f, x, y, z, l, w, rise, il, iw, m=LEAD):
    rows = []
    for t, a, b in [(0, l / 2, w / 2), (rise, il / 2, iw / 2)]:
        rows.append([f.p(x + i * a, y + j * b, z + t) for i, j in [(-1, -1), (1, -1), (1, 1), (-1, 1)]])
    loft(rows, m, f.key)


def urn(f, x, y, z, h):
    f.block(x, y, z, 0.42 * h, 0.42 * h, 0.2 * h, TRIM)
    f.lathe(
        x,
        y,
        [
            (z + h * a, h * r)
            for a, r in [
                (0.19, 0.17),
                (0.27, 0.08),
                (0.36, 0.1),
                (0.52, 0.25),
                (0.64, 0.27),
                (0.68, 0.18),
                (0.75, 0.2),
                (0.86, 0.09),
                (0.93, 0.11),
                (1.03, 0.01),
            ]
        ],
        TRIM,
        10,
    )


def oculus(f, y, z, r):
    f.disk(-0.03, y, z, r, PANE, 20)
    g = f.child(0, y)
    bezel(g, -0.07, 0, z, r + 0.08, 0.2, TRIM, 20)
    for k in (-0.33, 0.33):
        block(g, -0.04, k * r, z - 0.9 * r, 0.05, 0.05, 1.8 * r, LEAD)
        block(g, -0.045, 0, z + k * r, 1.8 * r, 0.05, 0.05, LEAD)


def pilaster(f, y, z, h, w=0.7, d=0.2):
    block(f, 0.02, y, z, w, d, h, TRIM)
    for dz, e, t in [
        (0, 0.12, 0.3),
        (0.3, 0.06, 0.12),
        (h - 0.55, 0.05, 0.1),
        (h - 0.36, 0.09, 0.2),
        (h - 0.16, 0.17, 0.16),
    ]:
        block(f, 0.02, y, z + dz, w + 2 * e, d + e, t, TRIM)


def pierced(f, w, z, h, r, spring, t=0.36):
    """An open arch: daylight passes through the lantern."""
    for s in (-1, 1):
        f.block(t / 2, s * (w / 2 + r) / 2, z, t, w / 2 - r, h, ASH)
        block(f, 0.01, s * (r + 0.13), z + spring - 0.16, 0.32, 0.13, 0.16, TRIM)
    for j in range(12):
        a, b = pi * j / 12, pi * (j + 1) / 12
        p, q = (r * cos(a), z + spring + r * sin(a)), (r * cos(b), z + spring + r * sin(b))
        for x in (0, t):
            f.face((x, *p), (x, *q), (x, q[0], z + h), (x, p[0], z + h), ASH)
        f.face((0, *p), (t, *p), (t, *q), (0, *q), SHADE)
    f.arch(-0.09, 0, z + spring, r, 0.17, 0.14, TRIM, 11)


def ring(f, r, w, rows, m):
    # Broad cardinal faces and narrow canted corners.
    out = []
    for z, o in rows:
        a, b = r + o, w / 2 + 0.414 * o
        out.append(
            [
                f.p(x, y, z)
                for x, y in [(a, -b), (a, b), (b, a), (-b, a), (-a, b), (-a, -b), (-b, -a), (b, -a)]
            ]
        )
    loft(out, m, f.key)


def octagon(f, r, w, z, plinth, h, k, opening):
    ring(f, r, w, [(z, 0.2), (z + plinth - 0.2, 0.2), (z + plinth - 0.12, 0.28), (z + plinth, 0.12)], ASH)
    v = z + plinth
    for g in around(f, 4, r):
        pierced(g, w, v, h, opening, h - opening - 0.55)
        for s in (-1, 1):
            pilaster(g, s * (w / 2 - 0.17), v, h, 0.25, 0.12)
    q, d = (r + w / 2) / sqrt(2), sqrt(2) * (r - w / 2)
    for g in around(f, 4, q, 0.5):
        g.block(0.18, 0, v, 0.36, d, h, ASH)
        pilaster(g, 0, v, h, d * 0.55, 0.22)
    t = v + h
    ring(
        f,
        r,
        w,
        [
            (t, 0.08),
            (t + 0.25 * k, 0.12),
            (t + 0.27 * k, 0.05),
            (t + 0.55 * k, 0.05),
            (t + 0.62 * k, 0.28),
            (t + 0.74 * k, 0.52),
            (t + 0.92 * k, 0.6),
            (t + k, 0.42),
        ],
        TRIM,
    )
    return t + k


def balustrade(f, x, y, z, l, w, gap=0.46):
    for g, b in sides(f, x, y, l, w):
        g.block(0.2, 0, z, 0.42, b, 0.24, TRIM)
        g.block(0.2, 0, z + 1.12, 0.46, b, 0.2, TRIM)
        n = int(b / gap)
        for j in range(n):
            u = b * ((j + 0.5) / n - 0.5)
            if j % 8 == 0:
                g.block(0.2, u, z + 0.22, 0.4, 0.42, 0.92, ASH)
            else:
                g.lathe(
                    0.2,
                    u,
                    [(z + 0.23, 0.1), (z + 0.45, 0.13), (z + 0.85, 0.055), (z + 1.13, 0.11)],
                    TRIM,
                    6,
                )


def doorway(f, y, r, h):
    g = f.child(0, y)
    fan(g, 0, 0, 0.35, r, h, 0.2, OAK, 4)
    for s in (-1, 1):
        order(g, -0.3, s * (r + 0.62), 0.2, h + r + 0.5, 0.2, 10)
    pediment(g, -0.5, h + r + 1.35, 2 * r + 2.2, 0.8, 0.5)


def apse(f, x, r, h, rise, windows):
    f.lathe(
        x,
        0,
        [
            (0, r + 0.2),
            (0.9, r + 0.2),
            (1, r),
            (h, r),
            (h + 0.1, r + 0.15),
            (h + 0.5, r + 0.1),
            (h + 0.65, r + 0.5),
            (h + 0.9, r + 0.55),
            (h + 1, r + 0.35),
        ],
        ASH,
        32,
    )
    f.lathe(x, 0, [(h + 0.98, r + 0.2), (h + 1 + rise * 0.6, r * 0.62), (h + 1 + rise, 0.05)], LEAD, 32)
    for b in (-1.0, 0, 1.0):
        g = f.child(x + (r + 0.03) * cos(b), (r + 0.03) * sin(b), b + pi)
        for z, a, t in windows:
            fan(g, 0, 0, z, a, t, 0.17, PANE, 4)
    for b in (-1.45, -0.5, 0.5, 1.45):
        pilaster(f.child(x + r * cos(b), r * sin(b), b + pi), 0, 1, h - 1, 0.6, 0.22)


def marshal(f):
    for z, w, h, m in [
        (0, 2.5, 0.35, SHADE),
        (0.35, 2.1, 0.25, TRIM),
        (0.6, 1.5, 1.75, ASH),
        (2.35, 1.75, 0.16, TRIM),
        (2.51, 1.5, 0.14, TRIM),
        (2.65, 1.0, 0.1, BRONZE),
    ]:
        f.block(0, 0, z, w, w, h, m)
    block(f, -0.75, 0, 1.15, 0.8, 0.05, 0.6, BRONZE)
    for s in (-1, 1):
        f.limb((0, 0.17 * s, 2.8), (0, 0.15 * s, 4.1), 0.13, 0.18, BRONZE, 9)
        f.ball(-0.1, 0.18 * s, 2.82, 0.25, 0.12, 0.1, BRONZE, 8, 4)
        f.limb((0, 0.36 * s, 5.05), (0.06, 0.47 * s, 4.5), 0.13, 0.1, BRONZE)
        f.limb((0.06, 0.47 * s, 4.5), (-0.24, 0.3 * s, 4.2), 0.1, 0.07, BRONZE)
        f.block(0, 0.36 * s, 5.12, 0.24, 0.22, 0.05, BRONZE)
    f.lathe(
        0,
        0,
        [(3.72, 0.38), (4.3, 0.29), (4.42, 0.31), (4.95, 0.37), (5.17, 0.27), (5.22, 0.11), (5.38, 0.1)],
        BRONZE,
        14,
    )
    f.block(0, 0, 4.36, 0.64, 0.64, 0.07, BRONZE)
    f.ball(-0.02, 0, 5.52, 0.17, 0.15, 0.22, BRONZE, 12, 8)
    f.lathe(0, 0, [(5.6, 0.18), (5.68, 0.18), (5.75, 0.25), (5.8, 0.2)], BRONZE, 14)
    f.block(-0.2, 0, 5.61, 0.18, 0.26, 0.03, BRONZE)


def clement():
    f = Frame(-2055, 348, 0.18, key=2732)
    c = f.child(4.5, 0)
    # Nave, with two tiers of round-headed lights along both flanks.
    f.block(21.2, 0, 0, 25.8, 19, 13.1, ASH)
    f.block(21.2, 0, 0, 26.1, 19.3, 0.9, SHADE)
    tier(f, 21.2, 0, 13.1, 25.8, 19, 1)
    f.block(21.2, 0, 14.2, 25.6, 18.8, 0.75, ASH)
    hip(f, 21.2, 0, 14.93, 25, 18.2, 4, 19, 1.2)
    for s in (-1, 1):
        for j in range(22):
            u = (j + 0.5) / 22 - 0.5
            f.rail((21.2 + 25 * u, s * 9.05, 15), (21.2 + 19 * u, s * 0.6, 18.97), 0.09, LEAD)
        g = f.child(21.2, s * 9.5, -s * pi / 2)
        block(g, 0.02, 0, 6, 25.9, 0.24, 0.32, TRIM)
        for j in range(6):
            y = (j - 2.5) * 4.2
            fan(g, 0, y, 7.6, 0.78, 3.4, 0.2, PANE, 5)
            if j == (0 if s > 0 else 5):
                doorway(g, y, 0.72, 2.1)
            else:
                fan(g, 0, y, 2.3, 0.72, 1.6, 0.18, PANE, 4)
        for j in range(7):
            for e in (-0.42, 0.42):
                pilaster(g, (j - 3) * 4.2 + (e if 0 < j < 6 else e * 0.9), 6.32, 6.76, 0.58)
            block(g, 0.02, (j - 3) * 4.1, 0.9, 1.4, 0.14, 5.1, ASH)
        # Low vestibules hold the tower between their shoulders.
        y = s * 6.35
        f.block(5.1, y, 0, 6.6, 5.1, 9.2, ASH)
        tier(f, 5.1, y, 9.2, 6.6, 5.1, 0.75)
        hip(f, 5.1, y, 10, 6.5, 5, 1.7, 2, 1.2)
        g = f.child(1.8, y)
        doorway(g, 0, 0.75, 2.2)
        oculus(g, 0, 7.4, 0.72)
        block(g, 0.02, 0, 5.75, 5.1, 0.16, 0.24, TRIM)
        g = f.child(5.1, s * 8.9, -s * pi / 2)
        fan(g, 0, 0, 2.2, 0.75, 1.7, 0.18, PANE, 4)
        oculus(g, 0, 7.4, 0.72)
    apse(f, 34, 5, 10.2, 2.4, [(2.2, 0.65, 1.5), (5.7, 0.7, 2.6)])
    # Wren's square tower.
    c.block(0, 0, 0, 7.6, 7.6, 30.6, ASH)
    for i in (-1, 1):
        for j in (-1, 1):
            c.block(i * 3.3, j * 3.3, 0, 1.3, 1.3, 22.6, ASH)
            c.block(i * 3.3, j * 3.3, 0, 1.6, 1.6, 1.1, SHADE)
            urn(c, i * 3.25, j * 3.25, 31.7, 2.3)
    for z, k in [(10.4, 0.6), (17, 0.65), (22.5, 0.65), (26.1, 0.4)]:
        tier(c, 0, 0, z, 7.6, 7.6, k, False)
    tier(c, 0, 0, 30.5, 7.6, 7.6, 1.12)
    for k, g in enumerate(around(c, 4, 3.8)):
        fan(g, 0, 0, 27.1, 0.82, 2.1, 0.24, DARK, 1, True)
        for s in (-1, 1):
            fan(g, 0, s * 0.67, 18.5, 0.48, 2.3, 0.15, PANE, 3)
            if k == 0:
                fan(g, 0, s * 0.67, 6.6, 0.48, 2.2, 0.15, PANE, 3)
        oculus(g, 0, 14.2, 0.68)
        d = g.child(-0.03, 0, 0, 24.7)
        clock(d, 1.3)
        d.disk(-0.036, 0, 0, 1.24, BLUE, 40)
    doorway(f.child(0.7, 0), 0, 0.95, 2.4)
    # Gibbs's three diminishing octagons.
    z = octagon(c, 2.75, 3.9, 31.7, 0.9, 4.2, 0.95, 0.72)
    for g in around(c, 4, 2.98, 0.5):
        urn(g, 0, 0, z - 0.03, 1.6)
    z = octagon(c, 2.05, 2.7, z, 0.7, 3.4, 0.8, 0.5)
    for g in around(c, 4, 2.15, 0.5):
        urn(g, 0, 0, z - 0.03, 1.2)
    z = octagon(c, 1.35, 1.6, z, 0.6, 2.8, 0.65, 0.34)
    c.lathe(
        0,
        0,
        [
            (z, 1.5),
            (z + 0.25, 1.4),
            (z + 0.75, 1.12),
            (z + 1.15, 0.66),
            (z + 1.3, 0.62),
            (z + 2.25, 0.5),
            (z + 2.35, 0.75),
            (z + 2.5, 0.72),
            (z + 2.8, 0.36),
            (z + 3.4, 0.08),
        ],
        TRIM,
        16,
    )
    for g in around(c, 8, 0.6):
        block(g, 0.05, 0, z + 1.35, 0.15, 0.12, 0.92, ASH)
    vane(c, z + 3.4, 52)
    marshal(f.child(-7, -2.5))


def vane(f, z, top):
    f.ball(0, 0, z + 0.2, 0.24, 0.24, 0.24, GILT, 12, 8)
    f.limb((0, 0, z), (0, 0, top), 0.06, 0.025, GILT)
    m = z + (top - z) * 0.68
    f.rail((0, -0.48, m), (0, 0.48, m), 0.09, GILT)
    for s in (-1, 1):
        f.ball(0, s * 0.48, m, 0.09, 0.09, 0.09, GILT, 6, 4)


def mary():
    f = Frame(-2259, 240, 0.565, key=2733)
    f.block(13.75, 0, 0, 25.5, 14, 13.2, ASH)
    f.block(13.75, 0, 0, 25.9, 14.4, 1.1, SHADE)
    tier(f, 13.75, 0, 6.5, 25.5, 14, 0.85)
    tier(f, 13.75, 0, 13.2, 25.5, 14, 1.1)
    balustrade(f, 13.75, 0, 14.43, 25.5, 14)
    hip(f, 15.5, 0, 14.4, 21, 12.6, 1.8, 18, 1)
    for s in (-1, 1):
        g = f.child(13.75, s * 7, -s * pi / 2)
        for j in range(7):
            y = (j - 3) * 3.6
            fan(g, 0, y, 2.2, 0.68, 2.2, 0.18, SHADE, 0)
            fan(g, 0, y, 8.6, 0.68, 2.0, 0.18, PANE, 5)
            if j % 2:
                g.arch(-0.35, y, 11.75, 0.75, 0.22, 0.4, TRIM, 11)
            else:
                pediment(g.child(0, y), -0.3, 12.15, 2.1, 0.55, 0.32)
        for j in range(8):
            y = (j - 3.5) * 3.55
            order(g, -0.12, y, 1.1, 5.4, 0.29, 10)
            order(g, -0.12, y, 7.5, 5.7, 0.28, 10, True)
            urn(g, 0.2, y, 15.72, 1.25)
    apse(f, 26.5, 4.5, 11.6, 1.6, [(2.2, 0.65, 2.1), (7.6, 0.65, 2.2)])
    # The round Ionic porch beneath a paired Corinthian temple front.
    g = f.child(1, 0)
    for j in range(4):
        g.lathe(0, 0, [(0.18 * j, 4.5 - 0.35 * j), (0.18 * j + 0.18, 4.5 - 0.35 * j)], TRIM, 32)
    for b in (-1.38, -0.83, -0.28, 0.28, 0.83, 1.38):
        order(g, -2.9 * cos(b), 2.9 * sin(b), 0.72, 5.75, 0.31, 14, True)
    g.lathe(
        0,
        0,
        [(6.45, 3.2), (6.7, 3.25), (6.72, 3.15), (7.05, 3.15), (7.15, 3.5), (7.4, 3.7), (7.5, 3.5)],
        TRIM,
        40,
    )
    g.lathe(0, 0, [(7.49, 3.4), (7.72, 0.2)], LEAD, 32)
    urn(g, -2.2, 0, 7.5, 1.9)
    fan(g, 0, 0, 0.72, 0.95, 3.1, 0.22, OAK, 4)
    fan(g, 0, 0, 8.3, 1.2, 2.9, 0.3, PANE, 7)
    for s in (-1, 1):
        for y in (2.35, 3.3):
            order(g, -0.55, s * y, 7.7, 5.5, 0.34, 14, True)
        pilaster(g, s * 6.55, 7.5, 5.7, 0.8)
        fan(g, 0, s * 5.1, 8.7, 0.6, 1.9, 0.18, PANE, 4)
        pediment(g.child(0, s * 5.1), -0.35, 12.2, 2.0, 0.55, 0.37)
        fan(g, 0, s * 5.1, 2.3, 0.65, 2.2, 0.18, PANE, 4)
        urn(g, 0.25, s * 6.7, 15.72, 1.6)
    g.block(-0.5, 0, 13.2, 1.1, 7.7, 0.6, TRIM)
    pediment(g, -1.05, 14.5, 8.2, 1.65, 1.7)
    # Tower: clock stage, columned belfry, open temple and small lantern.
    c = f.child(4.5, 0)
    c.block(0, 0, 14.4, 5.4, 7, 4.9, ASH)
    tier(c, 0, 0, 19.1, 5.4, 7, 0.55, False)
    for g, b in sides(c, 0, 0, 5.4, 7):
        for s in (-1, 1):
            block(g, 0.02, s * (b / 2 - 0.5), 14.5, 1, 0.16, 4.6, TRIM)
        if abs(g.a - f.a) < 2:
            clock(g.child(-0.12, 0, 0, 17.7), 1.02)
            pediment(g, -0.35, 19.35, 3, 0.6, 0.4)
    c.block(0, 0, 19.7, 4.2, 5.8, 5, ASH)
    for g, b in sides(c, 0, 0, 4.2, 5.8):
        fan(g, 0, 0, 20.5, 0.75, 2.4, 0.22, DARK, 1, True)
        for y in ((b / 2 - 0.2, b / 2 - 1.0) if b > 5 else (b / 2 - 0.3,)):
            for s in (-1, 1):
                order(g, -0.3, s * y, 19.7, 5, 0.25, 12, True)
    tier(c, 0, 0, 24.7, 4.9, 6.5, 0.85)
    c.block(0, 0, 25.6, 3.5, 4.4, 1.3, ASH)
    for g, b in sides(c, 0, 0, 3.5, 4.4):
        oculus(g, 0, 26.25, 0.36)
    for g, b in sides(c, 0, 0, 2.7, 3.4):
        pierced(g, b, 26.9, 3.6, 0.5, 2.1)
        for s in (-1, 1):
            order(g, -0.24, s * (b / 2 - 0.22), 26.9, 3.6, 0.17, 10, True)
    tier(c, 0, 0, 30.5, 3.3, 4, 0.6)
    for i in (-1, 1):
        for j in (-1, 1):
            urn(c, i * 2.3, j * 3.1, 25.6, 1.4)
            urn(c, i * 1.5, j * 1.85, 31.15, 1.2)
    z = octagon(c, 0.95, 1.15, 31.15, 0.5, 1.7, 0.4, 0.26)
    c.lathe(
        0,
        0,
        [(z, 1.05), (z + 0.3, 0.92), (z + 0.7, 0.45), (z + 1.0, 0.32), (z + 1.15, 0.36), (z + 1.4, 0.07)],
        LEAD,
        16,
    )
    vane(c, z + 1.4, 37)


def draw():
    clement()
    mary()
