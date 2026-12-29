# Design contribution, Claude Opus 5.6
from math import cos, sin, pi, tau

from bank_forms import Frame, ENAMEL, LANTERN
from lettering import letters
from wren import (
    ASH,
    TRIM,
    SHADE,
    LEAD,
    GILT,
    IRON,
    BRONZE,
    around,
    block,
    order,
    cornice,
    panel,
    bezel,
    fan,
    pediment,
    clock,
)

RED = 129  # existing bus-red paint, used for flag cloth
STONE = 198
GLASS = 201
DARK = 202


def mass(f, x0, x1, y0, y1, z, h, m=ASH):
    f.block((x0 + x1) / 2, (y0 + y1) / 2, z, x1 - x0, y1 - y0, h, m)


def rust(f, y, w, z, h, c=0.55):
    n = max(1, round(h / c))
    for i in range(n):
        block(f, 0, y, z + i * h / n + 0.03, w, 0.07, h / n - 0.06, STONE)


def quoins(f, w, z, h):
    n = round(h / 0.5)
    for s in (-1, 1):
        for i in range(n):
            q = 1.0 if i % 2 else 0.65
            block(f, 0, s * (w / 2 - q / 2), z + i * h / n, q, 0.13, h / n - 0.05, TRIM)


def sash(f, y, z, w, h, hood=0, key=0):
    g = f.child(-0.11, y, 0, z, f.key + key)
    panel(g, -0.02, 0, 0, w, h, GLASS)
    for s in (-1, 1):
        block(g, 0.1, s * (w / 2 + 0.13), 0, 0.26, 0.34, h, TRIM)
    block(g, 0.1, 0, h, w + 0.52, 0.36, 0.28, TRIM)
    block(g, 0.1, 0, -0.2, w + 0.7, 0.48, 0.2, TRIM)
    for k in (1, 2, 3):
        block(g, -0.02, w * (k / 4 - 0.5), 0, 0.045, 0.05, h, ENAMEL)
    n = max(2, round(h / 0.5))
    for k in range(1, n):
        block(g, -0.02, 0, h * k / n, w, 0.06, 0.09 if k == n // 2 else 0.045, ENAMEL)
    if not hood:
        return
    a = w / 2 + 0.5
    block(g, 0.1, 0, h + 0.28, w + 0.6, 0.38, 0.27, STONE)
    block(g, 0.1, 0, h + 0.55, 2 * a, 0.66, 0.15, TRIM)
    for s in (-1, 1):
        g.limb((-0.24, s * (a - 0.2), h - 0.15), (-0.42, s * (a - 0.2), h + 0.5), 0.07, 0.15, TRIM, 6)
    b = h + 0.7
    if hood == 1:
        g.gable(-0.38, 0, b, a - 0.05, 0.6, 0.45, STONE)
        for s in (-1, 1):
            g.rail((-0.44, s * a, b + 0.03), (-0.44, 0, b + 0.66), 0.17, TRIM)
    elif hood == 2:
        pts = [(a * (i / 5 - 1), b + 0.58 * (1 - (i / 5 - 1) ** 2)) for i in range(11)]
        for (u, p), (v, q) in zip(pts, pts[1:]):
            g.face((-0.36, u, b), (-0.36, v, b), (-0.36, v, q), (-0.36, u, p), STONE)
            g.face((-0.36, u, p), (-0.36, v, q), (0.1, v, q), (0.1, u, p), LEAD)
            g.rail((-0.44, u, p + 0.03), (-0.44, v, q + 0.03), 0.17, TRIM)


def balustrade(f, x, y, z, w, bays=1):
    block(f, x, y, z, w, 0.42, 0.24, TRIM)
    block(f, x, y, z + 1.02, w, 0.46, 0.2, TRIM)
    for i in range(bays + 1):
        block(f, x + 0.06, y + w * (i / bays - 0.5), z, 0.55, 0.58, 1.32, STONE)
    n = round(w / 0.42)
    for i in range(n):
        f.lathe(
            x - 0.21,
            y + w * ((i + 0.5) / n - 0.5),
            [(z + 0.22, 0.12), (z + 0.32, 0.07), (z + 0.5, 0.135), (z + 0.8, 0.06), (z + 1.03, 0.12)],
            TRIM,
            6,
        )


def venetian(f, z):
    g = f.child(-0.11, 0, 0, 0, f.key + 5)
    fan(g, 0, 0, z, 0.72, 1.9, 0.18, GLASS, 4)
    for s in (-1, 1):
        sash(f, s * 1.45, z, 0.72, 1.85, 0, 7 + s)
        block(f, 0, s * 1.95, z - 0.2, 0.2, 0.42, 2.35, TRIM)
    f.arch(-0.3, 0, z + 2.15, 2.0, 0.28, 0.4, TRIM, 19)


def elevation(f, w, ys, top, hood=1, base=True, feature=False):
    """Rusticated ground floor with arched lights below a sash-windowed piano nobile."""
    if base:
        block(f, 0, 0, 0, w + 0.2, 0.2, 0.7, SHADE)
        rust(f, 0, w, 0.7, 4.6)
        for i, y in enumerate(ys):
            fan(f.child(-0.1, y, 0, 0, f.key + i * 3), 0, 0, 1.4, 0.7, 1.8, 0.2, GLASS, 4)
    block(f, 0, 0, 5.35, w + 0.3, 0.25, 0.4, TRIM)
    block(f, 0, 0, 6.6, w + 0.1, 0.12, 0.2, TRIM)
    rust(f, 0, w, 6.85, top - 7.75, 0.75)
    quoins(f, w, 6.8, top - 7.7)
    for i, y in enumerate(ys):
        if feature and abs(y) < 0.1:
            venetian(f, 7.3)
        else:
            sash(f, y, 7.2, 1.3, 2.3, hood, i * 7 + 1)
        if top > 13:
            sash(f, y, 11.6, 1.15, 1.0, 0, i * 5 + 2)


def spread(n, pitch):
    return [(i - (n - 1) / 2) * pitch for i in range(n)]


def chimney(f, x, y, z, h):
    f.block(x, y, z, 2.4, 1.25, h * 0.7, STONE)
    f.block(x, y, z + h * 0.7, 2.0, 1.0, h * 0.3, ASH)
    f.block(x, y, z + h, 2.35, 1.3, 0.22, TRIM)
    for j in (-1, 0, 1):
        f.lathe(x + j * 0.6, y, [(z + h + 0.2, 0.23), (z + h + 0.8, 0.17), (z + h + 0.86, 0.22)], 199, 8)


def cupola(f):
    f.block(0, 0, 0, 9.4, 9.4, 1.8, STONE)
    f.block(0, 0, 1.8, 9.8, 9.8, 0.28, TRIM)
    p = pi / 8
    f.lathe(0, 0, [(2.05, 4.85), (2.4, 4.8), (2.5, 4.55), (3.2, 4.2), (3.9, 4.1), (8.1, 4.1)], ASH, 8, p)
    f.lathe(0, 0, [(7.75, 4.2), (8, 4.3), (8.15, 4.65), (8.4, 4.75), (8.52, 4.5)], TRIM, 8, p)
    for j in range(8):
        g = f.child(4.08 * cos(p + j * tau / 8), 4.08 * sin(p + j * tau / 8), p + j * tau / 8)
        g.block(0, 0, 2.5, 0.42, 0.8, 5.3, TRIM)
        g.block(0.1, 0, 7.75, 0.9, 1.05, 0.72, TRIM)
        g.block(0.2, 0, 2.1, 1.0, 1.1, 0.55, TRIM)
    for g in around(f, 4, 3.8):
        c = g.child(0, 0, 0, 5.75)
        clock(c, 1.3)
        c.disk(-0.04, 0, 0, 1.28, TRIM, 40)
        # The black mark at two o'clock recalls the hour of Charles I's execution.
        c.rail((-0.12, -1.06, 0.61), (-0.12, -1.16, 0.67), 0.12, DARK)
    for g in around(f, 4, 3.8, 0.5):
        g.disk(-0.04, 0, 5.75, 0.52, DARK, 20)
        bezel(g, -0.08, 0, 5.75, 0.56, 0.16, TRIM, 20)
        for a in (0, pi / 3, 2 * pi / 3):
            g.rail(
                (-0.08, -0.5 * cos(a), 5.75 - 0.5 * sin(a)),
                (-0.08, 0.5 * cos(a), 5.75 + 0.5 * sin(a)),
                0.05,
                ENAMEL,
            )
    f.lathe(
        0, 0, [(8.5, 4.3), (9.1, 4.2), (9.8, 3.85), (10.4, 3.25), (10.9, 2.45), (11.1, 2.1)], LEAD, 8, p
    )
    for j in range(8):
        a = p + j * tau / 8
        rib = [(4.25, 9.1), (3.9, 9.82), (3.3, 10.42), (2.45, 10.95)]
        for (r, z), (s, q) in zip(rib, rib[1:]):
            f.rail((r * cos(a), r * sin(a), z), (s * cos(a), s * sin(a), q), 0.13, SHADE)
    f.lathe(
        0,
        0,
        [(11.05, 2.2), (11.4, 2.15), (11.5, 1.9), (14, 1.9), (14.1, 2.15), (14.4, 2.3), (14.5, 2.0)],
        STONE,
        8,
        p,
    )
    for k, g in enumerate(around(f, 8, 1.76)):
        fan(g, 0, 0, 11.8, 0.4 if k % 2 == 0 else 0.27, 1.35, 0.12, DARK, 0)
    f.lathe(0, 0, [(14.45, 2.0), (14.95, 1.75), (15.35, 1.2), (15.6, 0.4), (15.8, 0.2)], LEAD, 16)
    f.lathe(
        0,
        0,
        [(15.7, 0.22), (15.9, 0.12), (16.1, 0.33), (16.45, 0.4), (16.8, 0.22), (17, 0.07), (18.8, 0.04)],
        GILT,
        12,
    )
    f.face((0, 0.05, 18), (0, 1.1, 18.15), (0, 0.8, 18.4), (0, 0.05, 18.55), GILT)
    f.rail((0, -0.7, 18.27), (0, 0.1, 18.27), 0.07, GILT)


def horse_guards():
    f = Frame(-2956.5, -574, pi + 0.197, 0.22, 2707)
    R, spring = 2.3, 3.2
    for s in (-1, 1):
        mass(f, 0, 21, min(s * R, s * 7), max(s * R, s * 7), 0, 6)
        mass(f, 1, 20, min(s * 7, s * 24), max(s * 7, s * 24), 0, 14)
        for x in (0, 14):
            mass(f, x, x + 7, min(s * 17, s * 24), max(s * 17, s * 24), 0, 17.4)
            t = f.child(x + 3.5, s * 20.5, 0, 17.4)
            t.block(0, 0, 0, 7.6, 7.6, 0.3, TRIM)
            t.lathe(0, 0, [(0.3, 5.2), (1.9, 0.6), (2.1, 0.5)], 204, 4, pi / 4)
            t.ball(0, 0, 2.3, 0.3, 0.3, 0.35, TRIM, 8, 5)
    mass(f, 0, 21, -7, 7, 6, 8)
    # Open carriage vault from Whitehall to the parade ground.
    arc = [(R * cos(pi * i / 24), spring + R * sin(pi * i / 24)) for i in range(25)]
    for (y, z), (v, w) in zip(arc, arc[1:]):
        f.face((0, y, z), (21, y, z), (21, v, w), (0, v, w), STONE)
        for x in (0, 21):
            f.face((x, y, z), (x, v, w), (x, v, 6), (x, y, 6), ASH)
    for x in (4, 10, 16):
        f.arch(x, 0, spring, R - 0.16, 0.16, 0.5, TRIM, 19)
        for s in (-1, 1):
            f.block(x + 0.25, s * (R - 0.08), 0, 0.5, 0.16, spring, TRIM)
    f.rail((8, 0, 5.4), (8, 0, 4.7), 0.04, IRON)
    f.ball(8, 0, 4.4, 0.2, 0.2, 0.32, LANTERN, 8, 5)

    for rear in (False, True):
        g = f.child(21, 0, pi) if rear else f
        elevation(g, 14, [-4.8, 0, 4.8], 14, 1, False, True)
        g.arch(-0.2, 0, spring, R, 0.55, 0.3, TRIM, 19)
        for s in (-1, 1):
            rust(g, s * 4.95, 4.1, 0.6, 4.6)
            block(g, 0, s * 2.6, 0, 0.6, 0.2, spring, TRIM)
            fan(g.child(-0.1, s * 4.9), 0, 0, 0.7, 0.8, 2.2, 0.22, DARK, 0)
            h = g.child(1, s * 12)
            elevation(h, 10, spread(3, 3.1), 14, 3)
            cornice(h, 0, 0, 13.2, 10, 0.8, True)
            balustrade(h, 0.1, 0, 14, 10, 3)
            t = g.child(0, s * 20.5)
            elevation(t, 7, [0], 14, 1, True, True)
            cornice(t, 0, 0, 13.2, 7, 0.75, True)
            sash(t, 0, 15.0, 1.5, 1.2, 0, 9)
            quoins(t, 7, 14.1, 3.2)
        if rear:
            cornice(g, 0, 0, 13.2, 14, 0.8, True)
            balustrade(g, 0, 0, 14, 14, 3)
        else:
            pediment(g, 0, 14, 14, 2.5, 3)
            bezel(g, -0.08, 0, 14.95, 0.6, 0.16, TRIM, 20)
            g.disk(-0.05, 0, 14.95, 0.55, SHADE, 20)
    cupola(f.child(10.5, 0, 0, 14))
    for s in (-1, 1):
        chimney(f, 10.5, s * 7.2, 14, 5)
        chimney(f, 10.5, s * 15, 14, 3.4)
        f.limb((16.5, s * 5.6, 14), (16.5, s * 5.6, 26), 0.11, 0.05, ENAMEL, 8)
        f.ball(16.5, s * 5.6, 26.05, 0.12, 0.12, 0.12, GILT, 7, 4)
        # Pedimented wings frame the Whitehall forecourt.
        mass(f, -27, 12, min(s * 23, s * 45), max(s * 23, s * 45), 0, 11.8)
        a = f.child(-27, s * 34)
        elevation(a, 22, [-6.6, 0, 6.6], 11.8, 1, True, True)
        pediment(a, 0, 11.8, 22, 3.5, 1)
        b = f.child(12, s * 34, pi)
        elevation(b, 22, spread(5, 4), 11.8, 3)
        pediment(b, 0, 11.8, 22, 3.5, 1)
        f.gable(-26, s * 34, 11.8, 11, 3.5, 37, 204)
        for g, w, n in (
            (f.child(-7.5, s * 45, -s * pi / 2), 39, 9),
            (f.child(-13.5, s * 23, s * pi / 2), 27, 6),
        ):
            elevation(g, w, spread(n, 4.2), 11.8, 3)
            cornice(g, 0, 0, 11.05, w, 0.75, True)
        for x in (-17, -2):
            chimney(f, x, s * 34, 14.6, 3)
        q = f.child(-29, s * 9)
        q.block(0, 0, 0, 1.35, 1.35, 0.14, 212)
        q.block(0.08, 0, 0.14, 1.0, 1.15, 2.35, 205)
        panel(q, -0.44, 0, 0.2, 0.74, 1.95, DARK)
        for e in (-1, 1):
            q.block(-0.5, e * 0.46, 0.14, 0.16, 0.16, 2.2, 205)
        q.block(0, 0, 2.45, 1.4, 1.4, 0.13, 205)
        q.lathe(0, 0, [(2.58, 0.95), (3.05, 0.12), (3.2, 0.06)], LEAD, 4, pi / 4)


def pilaster(f, y, z, h, ornate):
    block(f, 0, y, z, 1.1, 0.42, 0.35, TRIM)
    block(f, 0, y, z + 0.35, 0.84, 0.28, h - 0.95, STONE)
    block(f, 0, y, z + h - 0.6, 0.9, 0.34, 0.42, TRIM)
    block(f, 0, y, z + h - 0.18, 1.12, 0.44, 0.18, TRIM)
    for s in (-1, 1):
        f.ball(-0.36, y + s * 0.42, z + h - 0.35, 0.14, 0.17, 0.17, TRIM, 8, 5)
        if ornate:
            f.limb(
                (-0.3, y + s * 0.2, z + h - 0.85), (-0.42, y + s * 0.3, z + h - 0.4), 0.06, 0.13, TRIM, 5
            )


def garland(f, y, z, w):
    for i in range(13):
        t = i / 6 - 1
        r = 0.12 + 0.09 * (1 - t * t)
        f.ball(-0.2, y + t * w / 2, z - 0.5 * (1 - t * t), r, r * 1.15, r, TRIM, 6, 4)


def banqueting():
    f = Frame(-2885.42, -601, 0.17, 0.22, 2708)
    bay = 5.15
    mass(f, 0, 21, -19, 19, 0, 19.8)
    mass(f, -0.5, 0.1, -8.6, 8.6, 0, 19.8)
    c = f.child(-0.5, 0)
    parts = [(c, 0, 17.2), (f, -13.8, 10.4), (f, 13.8, 10.4)]
    for g, y, w in parts:
        block(g, 0, y, 0, w + 0.2, 0.25, 0.5, SHADE)
        rust(g, y, w, 0.5, 2.3, 0.46)
        block(g, 0, y, 2.85, w + 0.25, 0.3, 0.3, TRIM)
        rust(g, y, w, 3.2, 7.2, 0.48)
        rust(g, y, w, 12.0, 6.5, 0.48)
        cornice(g, 0, y, 10.6, w, 1, True)
        block(g, 0, y, 11.65, w + 0.1, 0.25, 0.35, STONE)
        cornice(g, 0, y, 18.7, w, 1.1, True)
        balustrade(g, 0.1, y, 19.85, w, 3 if g is c else 2)
    for i in range(7):
        y = (i - 3) * bay
        g = c if 2 <= i <= 4 else f
        sash(g, y, 1.0, 1.3, 1.05, 0, i)
        for k in (-1, 0, 1):
            block(g, 0, y + k * 0.42, 2.2, 0.34, 0.45, 0.6, TRIM)
        sash(g, y, 4.7, 1.75, 3.2, 2 if i % 2 == 0 else 1, i * 5 + 1)
        sash(g, y, 12.9, 1.75, 3.3, 3, i * 3 + 2)
        if g is c:
            balustrade(g, 0, y, 3.15, 2.8)
        else:
            block(g, 0, y, 3.3, 2.7, 0.18, 1.0, STONE)
        for s in (-1, 1):
            garland(g, y + s * 0.92, 18.35, 1.7)
        g.ball(-0.2, y, 18.3, 0.2, 0.2, 0.28, TRIM, 9, 6)
    for k in range(2, 6):
        y = (k - 3.5) * bay
        order(c, -0.3, y, 3.15, 7.45, 0.43, 16, True)
        order(c, -0.3, y, 11.95, 6.75, 0.39, 16, True)
        for z, k0 in ((10.6, 1), (18.7, 1.1)):
            cornice(c, -0.45, y, z, 0.85, k0)
    for s in (-1, 1):
        for y in (2.5 * bay, 17.3, 18.45):
            pilaster(f, s * y, 3.15, 7.45, False)
            pilaster(f, s * y, 11.95, 6.75, True)
        g = f.child(10.5, s * 19, -s * pi / 2)
        rust(g, 0, 21, 0.5, 9.9, 0.55)
        rust(g, 0, 21, 12, 6.5, 0.55)
        cornice(g, 0, 0, 10.6, 21, 1, True)
        cornice(g, 0, 0, 18.7, 21, 1.1, True)
        balustrade(g, 0.1, 0, 19.85, 21, 4)
        for i, y in enumerate(spread(4, 4.7)):
            sash(g, y, 4.7, 1.6, 3.1, 3, i + 4)
            sash(g, y, 12.9, 1.6, 3.2, 3, i + 9)
    r = f.child(21, 0, pi)
    cornice(r, 0, 0, 10.6, 38, 1)
    cornice(r, 0, 0, 18.7, 38, 1.1, True)
    balustrade(r, 0.1, 0, 19.85, 38, 7)
    for i, y in enumerate(spread(7, bay)):
        sash(r, y, 4.7, 1.7, 3.1, 3, i)
        sash(r, y, 12.9, 1.7, 3.2, 3, i + 7)
    f.lathe(10.5, 0, [(19.8, 0.1), (19.85, 0.1)], LEAD, 4)
    g = f.child(10.5, 0, pi / 2)
    g.gable(-18, 0, 19.8, 9.6, 1.9, 36, LEAD)
    for k in range(2, 6):
        y = (k - 3.5) * bay
        c.limb((-0.2, y, 21.1), (-4.4, y, 23.9), 0.07, 0.035, ENAMEL, 7)


def union(u, v):
    a, b = abs(u - 0.5), abs(v - 0.5)
    if a < 0.09 or b < 0.055:
        return RED
    if a < 0.16 or b < 0.1:
        return ENAMEL
    d = abs(a - b)
    return RED if d < 0.03 else ENAMEL if d < 0.09 else 215


def cloth(kind, u, v):
    if kind == "union":
        return union(u, v)
    if u < 0.5 and v < 0.4:
        return union(u * 2, v / 0.4)
    if kind == "white":
        return RED if abs(u - 0.5) < 0.07 or abs(v - 0.45) < 0.04 else ENAMEL
    if kind == "air":
        d = ((u - 0.55) ** 2 + ((v - 0.7) * 2.2) ** 2) ** 0.5
        return RED if d < 0.12 else ENAMEL if d < 0.23 else 215 if d < 0.36 else 218
    return RED if kind == "red" else 215


def flag(f, y, kind):
    f.lathe(
        -0.3,
        y,
        [(2.35, 0.075), (2.5, 0.05), (6.35, 0.035), (6.4, 0.08), (6.5, 0.05), (6.6, 0.09), (6.72, 0.03)],
        GILT,
        8,
    )
    for z in (3.9, 5.7):
        f.rail((0, y, z), (-0.3, y, z), 0.05, BRONZE)

    def pt(i, j):
        u, v = i / 14, j / 28
        return (
            -0.36 - 0.1 * (0.4 + v) * (1 + sin(u * 11 + v * 2)),
            y + 0.05 - u * (0.24 + 0.5 * v),
            6.25 - 3.2 * v - 0.4 * u,
        )

    for i in range(14):
        for j in range(28):
            f.face(
                pt(i, j),
                pt(i + 1, j),
                pt(i + 1, j + 1),
                pt(i, j + 1),
                cloth(kind, (i + 0.5) / 14, (j + 0.5) / 28),
            )


def cenotaph():
    f = Frame(-2887.2, -808.96, 0.08, 0.22, 2709)
    for z, h, w, l, m in (
        (0, 0.15, 4.4, 8.0, 212),
        (0.15, 0.15, 4.05, 7.4, STONE),
        (0.3, 0.15, 3.7, 6.85, STONE),
        (0.45, 0.6, 3.36, 6.2, STONE),
        (1.05, 0.95, 3.26, 6.1, ASH),
        (2.0, 0.12, 3.12, 5.8, TRIM),
        (2.12, 0.12, 2.9, 5.45, TRIM),
        (2.24, 0.11, 2.7, 5.2, TRIM),
        (2.35, 3.75, 2.55, 5.0, STONE),
        (6.1, 1.5, 2.4, 4.75, STONE),
        (7.6, 1.25, 2.25, 4.4, STONE),
        (8.85, 0.12, 2.15, 4.1, TRIM),
        (8.97, 1.08, 2.0, 3.7, STONE),
        (10.05, 0.1, 2.15, 3.85, TRIM),
        (10.15, 0.14, 2.35, 4.05, TRIM),
        (10.29, 0.2, 1.7, 3.2, STONE),
        (10.49, 0.16, 1.3, 2.6, TRIM),
    ):
        f.block(0, 0, z, w, l, h, m)
    for j in range(24):
        a = j * tau / 24
        f.ball(0.42 * cos(a), 0.42 * sin(a), 10.79, 0.14, 0.14, 0.17, SHADE, 6, 4)
    for s in (-1, 1):
        g = f.child(0, s * 2.5, -s * pi / 2)
        for j in range(30):
            a = j * tau / 30
            for r, t in ((0.6, 0), (0.75, 0.5)):
                b = a + t * tau / 30
                g.ball(-0.07, r * cos(b), 5.1 + r * sin(b), 0.12, 0.1, 0.11, TRIM, 6, 4)
        for e in (-1, 1):
            g.disk(-0.07, e * 1.02, 5.85, 0.12, TRIM, 14)
            bezel(g, -0.07, e * 1.02, 5.85, 0.12, 0.05, SHADE, 14)
            g.rail((-0.04, e * 1.02, 5.75), (-0.04, e * 0.68, 5.45), 0.05, TRIM)
            g.rail((-0.03, e * 1.02, 5.72), (-0.03, e * 1.02, 4.1), 0.04, TRIM)
            g.rail((-0.03, e * 0.06, 4.35), (-0.03, e * 0.06, 3.75), 0.045, TRIM)
        for word, z, w in (("THE", 3.32, 0.55), ("GLORIOUS", 3.0, 1.35), ("DEAD", 2.68, 0.75)):
            letters(g, word, -0.025, 0, z, w, 0.21, SHADE, serif=True)
        for word, z in (("MCM", 6.85), ("XIV" if s > 0 else "XIX", 6.53)):
            letters(g, word, 0.1, 0, z, 0.6, 0.21, SHADE, serif=True)
        h = f.child(s * 1.275, 0, pi if s > 0 else 0)
        for y, kind in zip(
            (1.15, 0.15, -0.85), ("air", "union", "red") if s > 0 else ("blue", "union", "white")
        ):
            flag(h, y, kind)


def draw():
    horse_guards()
    banqueting()
    cenotaph()
