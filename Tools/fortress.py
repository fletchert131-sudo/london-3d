from math import cos, sin, pi, tau, hypot
from bank_forms import ROOF
from wren import ASH, TRIM, BRICK, LEAD, SHADE, IRON, GILT, OAK, block

GLASS, LAMP = 120, 123
STAGES = (
    (3, 3.6, 0.5, 0.5, 1, 1.05),
    (6.6, 6.6, 0.32, 1, 1.6, 2.6),
    (13.2, 7, 0.16, 1.25, 1.5, 2.7),
    (20.2, 4.9, 0, 0.8, 1.1, 1.6),
)
DOME = (
    (31.2, 2.1),
    (31.9, 2.15),
    (32.5, 2.42),
    (33.1, 2.36),
    (33.8, 1.95),
    (34.4, 1.3),
    (34.9, 0.72),
    (35.5, 0.35),
    (36.1, 0.14),
)
TWIST = (
    (0.18, ((-84, -105), (-30, -105), (-30, -57), (-84, -57))),
    (34, ((-80, -99), (-35, -104), (-31, -63), (-75, -59))),
    (65, ((-71, -89), (-47, -99), (-37, -76), (-60, -66))),
)


def taper(f, x, y, z, h, l, w, L, W, m, dx=0):
    a, b = [
        [(x + o + s * p / 2, y + t * q / 2, k) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        for p, q, k, o in ((l, w, z, 0), (L, W, z + h, dx))
    ]
    for i in range(4):
        f.face(a[i], a[i - 3], b[i - 3], b[i], m)
    f.face(*b, m)


def cell(f, y, z, w, h, r, sill, rise, depth, m=ASH, pane=GLASS, n=8):
    side, spring = w / 2 - r, z + sill + rise
    for s in (-1, 1):
        f.block(depth / 2, y + s * (r + side / 2), z, depth, side, h, m)
    if sill:
        f.block(depth / 2, y, z, depth, 2 * r, sill, m)
    for i in range(n):
        (u, a), (v, b) = [(y + r * cos(pi * j / n), spring + r * sin(pi * j / n)) for j in (i, i + 1)]
        f.face((0, u, a), (0, v, b), (0, v, z + h), (0, u, z + h), m)
        f.face((0, u, a), (depth, u, a), (depth, v, b), (0, v, b), m)
    if pane:
        f.block(depth - 0.04, y, z + sill, 0.08, 2 * r, rise + r, pane)


def norman(f, y, z, w, h, r, sill, rise, pair):
    base, spring = z + sill, z + sill + rise
    cell(f, y, z, w, h, r, sill, rise, 0.4 if pair else 0.7, ASH, None if pair else GLASS)
    f.arch(-0.1, y, spring, r, 0.22, 0.35, TRIM, 9)
    block(f, 0.1, y, base - 0.2, 2 * r + 0.7, 0.32, 0.2, TRIM)
    for s in (-1, 1):
        f.block(0.02, y + s * (r + 0.11), base, 0.24, 0.22, rise, TRIM)
        if pair:
            cell(
                f.child(0.4, 0),
                y + s * r / 2,
                base,
                r,
                rise + r,
                r * 0.38,
                0,
                rise - 0.1,
                0.3,
                TRIM,
                GLASS,
                6,
            )
    if pair:
        f.lathe(
            0.3, y, ((base, 0.2), (base + 0.2, 0.12), (spring - 0.4, 0.11), (spring - 0.1, 0.23)), TRIM, 8
        )
    else:
        f.block(0.6, y, base, 0.07, 0.07, rise + r, TRIM)
        for j in range(1, 5):
            f.block(0.61, y, base + j * rise / 4, 0.06, 2 * r, 0.05, TRIM)


def battlements(f, w, z, step=2.1, k=1):
    f.block(0.3, 0, z, 0.7, w, 0.95 * k, ASH)
    n = max(2, round(w / step))
    for i in range(n):
        y = (i + 0.5) * w / n - w / 2
        f.block(0.3, y, z + 0.95 * k, 0.7, w / n * 0.6, 0.9 * k, ASH)
        f.block(0.3, y, z + 1.85 * k, 0.86, w / n * 0.6 + 0.14, 0.14, TRIM)


def keep_wall(f, w, blank=(), door=-1):
    b = w / 4
    for j, (z, h, out, r, sill, rise) in enumerate(STAGES):
        g = f.child(-out, 0)
        for i in range(4):
            y = (i - 1.5) * b
            if i in blank:
                g.block(0.35, y, z, 0.7, b, h, ASH)
            elif j == 1 and i == door:
                cell(g, y, z, b, h, 1.15, 0, 2.9, 0.7, ASH, OAK)
                g.arch(-0.12, y, z + 2.9, 1.15, 0.38, 0.4, TRIM, 11)
            else:
                norman(g, y, z, b, h, r, sill, rise, j > 1)
        g.block(0.3, 0, z + h - 0.2, 0.85, w, 0.2, TRIM)
        for i in (-1, 0, 1):
            g.block(-0.2, i * b, z, 0.5, 1.3, h - 0.45, ASH)
            taper(g, -0.2, i * b, z + h - 0.45, 0.45, 0.5, 1.3, 0.1, 1.3, TRIM, 0.2)
    battlements(f, w, 25.1)


def turret(f, x, y, circular=False):
    sx, sy, k = 1 if x > 0 else -1, 1 if y > 0 else -1, 1.12 if circular else 1
    if circular:
        f.block(14.9, 13.4, 0.18, 5.2, 5.2, 24.9, ASH)
        f.lathe(
            x,
            y,
            (
                (0.18, 4.2),
                (3, 3.65),
                (6.6, 3.6),
                (6.75, 3.48),
                (13.2, 3.46),
                (13.35, 3.38),
                (20.2, 3.36),
                (20.35, 3.3),
                (31.2, 3.3),
            ),
            ASH,
            24,
        )
        for z, r in ((6.4, 3.7), (13, 3.57), (20, 3.47), (25, 3.42), (31, 3.42)):
            f.lathe(x, y, ((z, r - 0.15), (z + 0.05, r), (z + 0.2, r), (z + 0.25, r - 0.15)), TRIM, 24)
        for i in range(12):
            a = i * tau / 12
            g = f.child(x + 3.27 * cos(a), y + 3.27 * sin(a), a + pi)
            g.block(0.3, 0, 31.2, 0.6, 1.76, 0.5, ASH)
            g.block(0.3, 0, 31.7, 0.6, 0.95, 0.62, ASH)
            if i % 3 == 0:
                g.block(0, 0, 28.2, 0.1, 0.8, 1.55, GLASS)
                g.arch(-0.18, 0, 29.5, 0.4, 0.2, 0.3, TRIM, 7)
                for s in (-0.5, 0.5):
                    g.block(-0.05, s, 28.2, 0.26, 0.2, 1.3, TRIM)
    else:
        taper(f, x, y, 0.18, 2.82, 6.9, 6.9, 6.2, 6.2, ASH)
        for z, h, out, *rest in STAGES:
            s = 5.6 + out
            f.block(x, y, z, s, s, h, ASH)
            f.block(x, y, z + h - 0.2, s + 0.18, s + 0.18, 0.2, TRIM)
            for j in range(int(h / 0.9)):
                a = 0.95 if j % 2 else 0.55
                f.block(
                    x + sx * (s / 2 - a / 2 + 0.04),
                    y + sy * (s / 2 - (1.5 - a) / 2 + 0.04),
                    z + j * 0.9,
                    a,
                    1.5 - a,
                    0.82,
                    TRIM,
                )
        for i in range(4):
            a = i * pi / 2
            g = f.child(x + 2.7 * cos(a), y + 2.7 * sin(a), a + pi)
            norman(g, 0, 25.1, 5.4, 6.1, 0.45, 3.2, 1.2, False)
            battlements(g, 5.4, 31.2, 1.1, 0.55)
    f.block(x, y, 31, 4.6, 4.6, 0.22, LEAD)
    f.lathe(x, y, [(z, r * k) for z, r in DOME], LEAD, 20)
    for i in range(10):
        c, s = cos(i * tau / 10) * k, sin(i * tau / 10) * k
        for (z, r), (t, q) in zip(DOME, DOME[1:]):
            f.rail((x + r * c, y + r * s, z), (x + q * c, y + q * s, t), 0.09, LEAD)
    f.limb((x, y, 36), (x, y, 38), 0.07, 0.03, GILT)
    f.ball(x, y, 36.35, 0.27, 0.27, 0.27, GILT)
    f.ball(x, y, 38, 0.1, 0.1, 0.12, GILT, 6, 4)
    f.block(x + 0.5, y, 37.15, 0.85, 0.05, 0.5, GILT)
    f.rail((x - 0.7, y, 37.4), (x + 0.2, y, 37.4), 0.06, GILT)


def timber_stair(f):
    def at(i):
        return 7.25 - i * 0.31 - (1.6 if i > 17 else 0), 6.45 - (i + 1) * 0.174

    f.block(-2.35, 9.5, 6.45, 3.9, 4.2, 0.15, OAK)
    f.block(-3.1, 1.02, 3.3, 2.2, 1.7, 0.1, OAK)
    for i in range(36):
        y, z = at(i)
        f.block(-3.1, y, z, 2.2, 0.35, 0.07, OAK)
        for x in (-4.15, -2.05):
            f.rail((x, y, z), (x, y, z + 1.05), 0.05, OAK)
            if i in (8, 17, 18, 26):
                f.rail((x, y, 0.18), (x, y, z), 0.2, OAK)
    for x in (-4.15, -2.05):
        for a, b in ((0, 17), (17, 18), (18, 35)):
            (y, z), (v, w) = at(a), at(b)
            f.rail((x, y, z - 0.08), (x, v, w - 0.08), 0.24, OAK)
            f.rail((x, y, z + 1.08), (x, v, w + 1.08), 0.11, OAK)
        for y in (7.6, 11.4):
            f.rail((x, y, 0.18), (x, y, 6.45), 0.26, OAK)
    f.rail((-4.15, 7.5, 7.65), (-4.15, 11.5, 7.65), 0.11, OAK)
    f.rail((-4.15, 11.5, 7.65), (-0.8, 11.5, 7.65), 0.11, OAK)
    for i in range(14):
        f.rail((-4.15, 7.5 + i * 0.3, 6.55), (-4.15, 7.5 + i * 0.3, 7.65), 0.05, OAK)
        f.rail((-4.15 + i * 0.25, 11.5, 6.55), (-4.15 + i * 0.25, 11.5, 7.65), 0.05, OAK)


def white_tower(f):
    taper(f, 0, 0, 0.18, 2.85, 37.6, 34.6, 36.1, 33.1, ASH)
    f.block(0, 0, 3, 33.6, 30.6, 21.7, SHADE)
    south = f.child(0, -16, pi / 2)
    keep_wall(south, 25.4, (), 3)
    timber_stair(south)
    keep_wall(f.child(0, 16, -pi / 2), 25.4)
    keep_wall(f.child(-17.5, 0, 0), 22.4)
    keep_wall(f.child(17.5, 0, pi), 22.4, (2, 3))
    for x, y in ((-15.35, -13.85), (-15.35, 13.85), (15.35, -13.85)):
        turret(f, x, y)
    turret(f, 15.2, 13.7, True)
    for y in (-7.8, 7.8):
        f.gable(-15.6, y, 24.7, 7, 1.9, 31.2, LEAD)
    c = f.child(17.4, -9.4)
    c.lathe(0, 0, ((0.18, 7.5), (3.05, 6.95)), ASH, 28)
    c.lathe(0, 0, ((3, 5.5), (24.8, 5.5), (25.2, 0.1)), LEAD, 28)
    for i in range(7):
        a = (i - 3) * pi / 7
        for z, h, out, r, sill, rise in STAGES:
            d, w = 6.2 + out, 0.4565 * (6.2 + out)
            g = c.child(d * cos(a), d * sin(a), a + pi)
            norman(g, 0, z, w, h, min(r, 0.72), sill, rise, False)
            g.block(0.3, 0, z + h - 0.2, 0.85, w, 0.2, TRIM)
        battlements(c.child(6.2 * cos(a), 6.2 * sin(a), a + pi), 2.83, 25.1, 1.4)
        if i:
            b = a - pi / 14
            c.lathe(6.45 * cos(b), 6.45 * sin(b), ((3, 0.6), (13.2, 0.48), (24.6, 0.36), (25.1, 0.1)), ASH, 8)


def brickwork(f, w, z, h, holes):
    e = -w / 2
    for y, o, a, b in sorted(holes) + [(w / 2, 0, 0, 0)]:
        d = y - o / 2 - e
        if d > 0.01:
            f.block(0.5, e + d / 2, z, 1, d, h, BRICK)
        e = y + o / 2
        if o:
            if a > z:
                f.block(0.5, y, z, 1, o, a - z, BRICK)
                block(f, 0.1, y, a - 0.18, o + 0.3, 0.28, 0.18, TRIM)
            f.block(0.5, y, b, 1, o, z + h - b, BRICK)
            f.block(0.8, y, a, 0.1, o, b - a, GLASS)
            n, k = max(2, round(o / 0.85)), max(2, round((b - a) / 1.5))
            for i in range(n + 1):
                f.block(0.71, y - o / 2 + i * o / n, a, 0.12, 0.08, b - a, IRON)
            for i in range(k + 1):
                f.block(0.7, y, a + i * (b - a - 0.08) / k, 0.1, o, 0.08, IRON)


def power_wall(f, w, piers, tall, low):
    brickwork(f, w, 0.18, 5.82, low)
    brickwork(f, w, 6, 29, [(y, 3.4, 7.6, 28) for y in tall])
    for z, d, h, m in (
        (5.8, 0.2, 0.35, BRICK),
        (30.6, 0.2, 0.4, BRICK),
        (33.9, 0.34, 0.4, BRICK),
        (35, 0.3, 0.25, TRIM),
    ):
        block(f, 1, 0, z, w + 2 * d, 1 + d, h, m)
    for y in piers:
        block(f, 0.1, y, 0.18, 1.5, 0.75, 29, BRICK)
        block(f, 0.1, y, 29.18, 1.1, 0.5, 2.6, BRICK)
        block(f, 0.1, y, 31.78, 0.7, 0.3, 2.1, BRICK)
    for i in range(round(w / 1.6)):
        block(f, 0.1, (i + 0.5) * 1.6 - w / 2, 33.3, 0.7, 0.36, 0.6, BRICK)


def chimney(f):
    taper(f, 0, -5, 0.18, 37, 13.5, 13.5, 12.9, 12.9, BRICK)
    f.block(0, -5, 37, 12.2, 12.2, 1.2, BRICK)
    taper(f, 0, -5, 38, 54, 10.8, 10.8, 9, 9, BRICK)
    for i in range(4):
        g = f.child(0, -5, i * pi / 2)
        for y, w, m in ((-0.84, 1.3, BRICK), (0.84, 1.3, BRICK), (-0.3, 0.7, BRICK), (0.3, 0.7, BRICK)):
            g.rail((-5.35, y * 5.4, 38), (-4.45, y * 4.5, 92), w, m)
        for y in (-0.57, 0, 0.57):
            g.rail((-5.38, y * 5.4, 41), (-4.55, y * 4.5, 90), 0.24, SHADE)
        for z, d, h in ((91.6, 0.5, 0.7), (92.3, 0.3, 4.9), (97.2, 0.55, 0.6), (97.8, 0.3, 1.2)):
            g.block(-4.1 - d / 2, 0, z, 0.8 + d, 9 + 2 * d, h, BRICK)
        for y in (-2.4, -0.8, 0.8, 2.4):
            g.block(-4.82, y, 93, 0.12, 0.65, 3.5, IRON)
        for y in (-5.1, 0, 5.1):
            g.block(-6.7, y, 0.18, 0.9, 1.5, 34, BRICK)
    f.block(0, -5, 92, 8, 8, 4.5, IRON)


def switch_house(f):
    def skin(k, u, z, s=1):
        (a, p), (b, q) = TWIST[1:] if z > 34 else TWIST[:2]
        t, n = (z - a) / (b - a), (k + 1) % 4
        x, y = [
            (p[k][i] * (1 - t) + q[k][i] * t) * (1 - u) + (p[n][i] * (1 - t) + q[n][i] * t) * u
            for i in (0, 1)
        ]
        return -55 + (x + 55) * s, -82 + (y + 82) * s, z

    dz = 64.82 / 48
    for j in range(48):
        z, top = 0.18 + j * dz, min(65, 0.18 + (j + 1) * dz)
        for k in range(4):
            f.face(
                skin(k, 0, z, 0.98), skin(k, 1, z, 0.98), skin(k, 1, top, 0.98), skin(k, 0, top, 0.98), BRICK
            )
            if k == 2 and z < 32:
                continue
            a, b = skin(k, 0, z), skin(k, 1, z)
            door = j < 3 and k in (0, 3)
            lo, hi = (0.36, 0.62) if door else (0.12, 0.58 + 0.1 * k)
            slit = door or (j > 4 and (j + 2 * k) % 11 in (4, 5))
            if not door:
                f.rail(a, b, 0.36, BRICK)
            n = max(4, round(hypot(a[0] - b[0], a[1] - b[1]) / 2.7))
            for i in range(n):
                u = (i + 0.25 + 0.5 * (j % 2)) / n
                if not (slit and lo < u < hi):
                    f.rail(skin(k, u, z), skin(k, u, top), 0.8, BRICK)
            if slit:
                f.face(*[skin(k, u, v, 0.992) for u, v in ((lo, z), (hi, z), (hi, top), (lo, top))], GLASS)
                for i in range(9):
                    u = lo + (hi - lo) * i / 8
                    f.rail(skin(k, u, z, 0.995), skin(k, u, top, 0.995), 0.12, IRON)
    f.face(*[skin(k, 0, 63.9, 0.98) for k in range(4)], ROOF)
    for k in range(4):
        f.rail(skin(k, 0, 65), skin(k, 1, 65), 0.5, TRIM)
    f.block(-54, -82, 63.9, 9, 8, 0.9, LEAD, -0.4)


def tate(f):
    f.block(0, -30, 0.18, 162.2, 58.2, 34.2, SHADE)
    f.block(0, -30, 34.38, 162.2, 58.2, 0.22, ROOF)
    tall = [s * (18 + i * 6.6) for s in (-1, 1) for i in range(9)]
    piers = [s * (14.7 + i * 6.6) for s in (-1, 1) for i in range(10)]
    north = f.child(0, 0, -pi / 2)
    low = [(y, 4.6, 1.3, 4.8) for y in tall]
    power_wall(north, 164, piers, tall, low + [(-10, 4.2, 0.18, 4.4), (10, 4.2, 0.18, 4.4)])
    for y in (-10, 10):
        block(north, 0.1, y, 4.5, 5.4, 2.4, 0.25, IRON)
        for s in (-1.5, 1.5):
            north.block(-1.2, y + s, 4.4, 0.3, 0.3, 0.1, LAMP)
    east = [y for y in tall if y < 27]
    power_wall(
        f.child(0, -60, pi / 2), 164, [y for y in piers if y < 29], east, [(y, 4.6, 1.3, 4.8) for y in east]
    )
    for x, a, s in ((-82, 0, 1), (82, pi, -1)):
        g = f.child(x, -30, a)
        power_wall(
            g,
            60,
            [s * y for y in (-26, -8, 0, 6.6, 13.2, 19.8)],
            [s * y for y in (-22, -17, -12, 3.3, 9.9, 16.5)],
            [(s * -17, 15, 0.18, 4.9)] + [(s * y, 4.4, 1.3, 4.8) for y in (3.3, 9.9, 16.5)],
        )
        block(g, 0.1, s * -17, 5, 17, 3.2, 0.3, IRON)
        for y in (-3.4, -26.6 - 30):
            f.block(x * 0.962, y, 0.18, 7.8, 8.2, 36.2, BRICK)
            f.block(x * 0.962, y, 36.38, 8.1, 8.5, 0.3, TRIM)
    chimney(f)
    f.block(0, -24, 34.6, 150, 20, 1.2, LEAD)
    f.block(0, -24, 35.8, 148, 19, 6, GLASS)
    f.block(0, -24, 41.8, 151, 21, 0.5, TRIM)
    f.block(0, -24, 38.7, 148.5, 19.5, 0.22, TRIM)
    for i in range(41):
        for y in (-14.4, -33.6):
            f.block(-74 + i * 3.7, y, 35.8, 0.14, 0.4, 6, TRIM)
    f.gable(-70, -47, 34.6, 4.8, 2.6, 140, GLASS)
    for i in range(36):
        for s in (-1, 1):
            f.rail((-70 + i * 4, -47 + s * 4.85, 34.65), (-70 + i * 4, -47, 37.25), 0.14, IRON)
    switch_house(f)
