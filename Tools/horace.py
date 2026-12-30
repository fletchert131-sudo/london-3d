# Design contribution, Claude Opus 5.6
from math import cos, pi, sin
from wren import bezel, ASH, TRIM, SHADE, BRICK, LEAD, GILT, IRON, PANE, OAK, BRONZE
from lettering import letters

WARM, CLARET, GREEN, SILVER, DARK = 231, 223, 224, 227, 201
G, SP, EAVES = 0.16, 5.6, 14.0  # floor, arch springing, eaves
AW, AH, PC = 3.42, 2.3, 6.5  # arch half-width, arch rise, pavilion centre


def bx(f, x0, x1, y, w, z, h, m):
    """Box from x0 to x1, centred on y, standing on z."""
    if x1 - x0 > 1e-5 and w > 1e-5 and h > 1e-5:
        f.block((x0 + x1) / 2, y, z, x1 - x0, w, h, m)


def wall(f, y, w, z0, z1, holes, sill, head, m):
    """Front wall .55 thick with true openings, holes = [(centre, width)]."""
    at = y - w / 2
    for c, q in sorted(holes):
        bx(f, 0, 0.55, (at + c - q / 2) / 2, c - q / 2 - at, z0, z1 - z0, m)
        bx(f, 0, 0.55, c, q, z0, sill - z0, m)
        bx(f, 0, 0.55, c, q, head, z1 - head, m)
        at = c + q / 2
    bx(f, 0, 0.55, (at + y + w / 2) / 2, y + w / 2 - at, z0, z1 - z0, m)


def ring(f, x0, x1, a, b, w, m, t0=0, t1=pi, n=40):
    """Elliptical arch moulding, extruded from x0 to x1."""

    def P(x, t, q):
        return x, (a + q) * cos(t), SP + (b + q) * sin(t)

    for i in range(n):
        u, v = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n
        f.face(P(x0, u, 0), P(x0, v, 0), P(x0, v, w), P(x0, u, w), m)
        f.face(P(x0, u, w), P(x0, v, w), P(x1, v, w), P(x1, u, w), m)
        f.face(P(x0, v, 0), P(x0, u, 0), P(x1, u, 0), P(x1, v, 0), m)
    f.face(P(x0, t0, 0), P(x0, t0, w), P(x1, t0, w), P(x1, t0, 0), m)
    f.face(P(x0, t1, w), P(x0, t1, 0), P(x1, t1, 0), P(x1, t1, w), m)


def spandrel(f, x, top, m, back=False, n=40):
    for i in range(n):
        (ya, za), (yb, zb) = [(AW * cos(pi * j / n), SP + AH * sin(pi * j / n)) for j in (i, i + 1)]
        q = [(x, ya, za), (x, yb, zb), (x, yb, top), (x, ya, top)]
        f.face(*(q[::-1] if back else q), m)


def shaped(f, x0, x1, y, rows, m, edge=TRIM, cope=0.13):
    """Solid symmetric silhouette from ascending (z, half-width) rows."""
    for (z0, a), (z1, b) in zip(rows, rows[1:]):
        if z1 > z0:
            f.face((x0, y + a, z0), (x0, y - a, z0), (x0, y - b, z1), (x0, y + b, z1), m)
            f.face((x1, y - a, z0), (x1, y + a, z0), (x1, y + b, z1), (x1, y - b, z1), m)
        for s in (-1, 1):
            q = [(x0, y + s * a, z0), (x0, y + s * b, z1), (x1, y + s * b, z1), (x1, y + s * a, z0)]
            f.face(*q[::s], edge)
            if cope:
                for x in (x0 - 0.02, (x0 + x1) / 2, x1):
                    f.rail((x, y + s * a, z0), (x, y + s * b, z1), cope, edge)


def cornice(f, y, w, z, p, m=TRIM):
    """Four-member cornice .43 high with dentils."""
    for q, dz, h in ((0.35, 0, 0.1), (0.55, 0.1, 0.12), (1, 0.22, 0.14), (0.82, 0.36, 0.07)):
        bx(f, -p * q, 0.05, y, w, z + dz, h, m)
    n = max(2, int(w / 0.27))
    for i in range(n):
        bx(f, -p * 0.85, 0, y - w / 2 + (i + 0.5) * w / n, 0.12, z + 0.11, 0.11, m)


def window(f, y, z, w, h, n=2, d=0.3, head=0, glass=PANE):
    """Stone-lined window. Head: 0 plain, 1 pediment, 2 hood, 3 round."""
    p = -0.07 if d > 0 else -0.2
    bx(f, d, d + 0.05, y, w, z, h, glass)
    for s in (-1, 1):
        bx(f, p, d + 0.05, y + s * (w / 2 + 0.08), 0.2, z, h, TRIM)
        bx(f, d - 0.1, d, y + s * (w / 2 - 0.035), 0.07, z, h, OAK)
        bx(f, p - 0.06, 0, y + s * (w / 2 + 0.04), 0.14, z - 0.34, 0.2, TRIM)
    bx(f, p - 0.11, d + 0.05, y, w + 0.5, z - 0.14, 0.14, TRIM)
    for q in (0, 0.48, 0.97):
        bx(f, d - 0.1, d, y, w, z + q * h, 0.06, OAK)
    for i in range(1, n):
        bx(f, d - 0.11, d, y - w / 2 + i * w / n, 0.075, z, h, TRIM if w > 1.4 else OAK)
    for i in range(n):
        bx(f, d - 0.04, d, y - w / 2 + (i + 0.5) * w / n, 0.025, z, h, OAK)
    if head == 3:
        r = w / 2
        f.arch(p, y, z + h, r, 0.2, d + 0.05 - p, TRIM, 13)
        f.disk(d, y, z + h, r, glass, 20)
        for k in (1, 2, 3):
            f.rail(
                (d - 0.03, y, z + h), (d - 0.03, y + r * cos(k * pi / 4), z + h + r * sin(k * pi / 4)), 0.035, OAK
            )
        return
    bx(f, p, d + 0.05, y, w + 0.36, z + h, 0.22, TRIM)
    bx(f, p - 0.09, 0, y, 0.2, z + h - 0.03, 0.27, ASH)
    if head:
        bx(f, p - 0.17, 0, y, w + 0.56, z + h + 0.22, 0.08, TRIM)
    if head == 1:
        f.gable(p - 0.13, y, z + h + 0.3, w / 2 + 0.26, 0.34, 0.2 - p, TRIM)
        f.ball(p - 0.14, y, z + h + 0.41, 0.05, 0.08, 0.08, ASH)


def swag(f, y, z, w):
    pts = [(-0.07, y - w / 2 + w * i / 8, z - 0.15 * sin(pi * i / 8)) for i in range(9)]
    for a, b in zip(pts, pts[1:]):
        f.limb(a, b, 0.045, 0.045, TRIM, 6)
    for q in pts[::2]:
        f.ball(*q, 0.07, 0.07, 0.07, TRIM, 7, 4)


def crest(f, z, q=0.84):
    """City arms: shield, sword, helm, dragon supporters and scroll."""
    shaped(
        f,
        -0.17,
        0,
        0,
        [(z + a * q, b * q) for a, b in ((0.02, 0), (0.12, 0.17), (0.3, 0.33), (0.55, 0.42), (1, 0.44))],
        SILVER,
        GILT,
        0.035,
    )
    bx(f, -0.21, -0.16, 0, 0.13 * q, z + 0.12 * q, 0.87 * q, CLARET)
    bx(f, -0.21, -0.16, 0, 0.84 * q, z + 0.57 * q, 0.13 * q, CLARET)
    f.rail((-0.2, 0.25 * q, z + 0.74 * q), (-0.2, 0.25 * q, z + 0.95 * q), 0.035, CLARET)
    f.rail((-0.2, 0.19 * q, z + 0.79 * q), (-0.2, 0.31 * q, z + 0.79 * q), 0.03, CLARET)
    f.lathe(
        -0.12,
        0,
        [(z + 1.01 * q, 0.13), (z + 1.12 * q, 0.16), (z + 1.25 * q, 0.12), (z + 1.33 * q, 0.02)],
        SILVER,
        12,
    )
    for i in range(4):
        f.limb(
            (-0.12, -0.14 + 0.07 * i, z + 1.27 * q),
            (-0.12, -0.2 + 0.12 * i, z + 1.5 * q),
            0.035,
            0.015,
            SILVER,
            5,
        )
    for s in (-1, 1):

        def P(a, b):
            return -0.16, s * a * q, z + b * q

        for a, b, r0, r1 in (
            ((0.95, 0.45), (0.74, 0.85), 0.13, 0.15),
            ((0.74, 0.85), (0.8, 1.1), 0.1, 0.06),
            ((0.74, 0.8), (0.47, 0.84), 0.055, 0.035),
            ((0.78, 0.68), (0.47, 0.58), 0.055, 0.035),
            ((0.95, 0.47), (0.76, 0.28), 0.09, 0.06),
            ((0.76, 0.28), (0.84, 0.06), 0.06, 0.04),
            ((0.99, 0.42), (1.25, 0.28), 0.07, 0.05),
            ((1.25, 0.28), (1.32, 0.65), 0.05, 0.02),
        ):
            f.limb(P(*a), P(*b), r0 * q, r1 * q, SILVER)
        f.ball(*P(0.74, 1.15), 0.07, 0.09, 0.06, SILVER)
        for a, b in ((1.02, 1.32), (1.2, 1.2), (1.3, 1.0)):
            f.limb(P(0.82, 0.86), P(a, b), 0.055, 0.015, CLARET, 5)
        f.rail((-0.12, 0, z - 0.05), (-0.12, s * 0.55, z + 0.02), 0.09, GILT)
        f.rail((-0.12, s * 0.55, z + 0.02), (-0.12, s * 1.12, z - 0.03), 0.09, GILT)


def turret(f, y):
    """Corbelled octagonal turret with open lantern and ogee cap."""
    x, k = -0.02, pi / 8
    f.lathe(
        x,
        y,
        [(9.0, 0.03), (9.2, 0.14), (9.45, 0.24), (9.7, 0.4), (9.85, 0.46), (10.02, 0.46), (10.03, 0.37)],
        TRIM,
        8,
        k,
    )
    f.lathe(x, y, [(10.0, 0.37), (15.5, 0.37)], BRICK, 8, k)
    for z in (11.1, 12.35, 13.7, 14.75, 15.35):
        f.lathe(x, y, [(z, 0.36), (z + 0.05, 0.44), (z + 0.16, 0.46), (z + 0.24, 0.37)], TRIM, 8, k)
    for z in (10.45, 11.55, 12.8, 14.12):
        bx(f, x - 0.37, x - 0.3, y, 0.13, z, 0.5, DARK)
        bx(f, x - 0.4, x - 0.3, y, 0.24, z - 0.07, 0.07, TRIM)
        bx(f, x - 0.4, x - 0.3, y, 0.24, z + 0.5, 0.08, TRIM)
    f.lathe(x, y, [(15.55, 0.2), (16.5, 0.2)], DARK, 8, k)
    for i in range(8):
        a = i * pi / 4 + k
        f.lathe(
            x + 0.33 * cos(a),
            y + 0.33 * sin(a),
            [(15.55, 0.07), (15.65, 0.045), (16.4, 0.045), (16.5, 0.07)],
            TRIM,
            8,
        )
    f.lathe(x, y, [(16.48, 0.3), (16.5, 0.42), (16.62, 0.48), (16.7, 0.46), (16.72, 0.38)], TRIM, 8, k)
    f.lathe(
        x,
        y,
        [(16.7, 0.4), (16.95, 0.43), (17.2, 0.38), (17.45, 0.25), (17.7, 0.13), (18.05, 0.07), (18.4, 0.02)],
        LEAD,
        8,
        k,
    )
    f.ball(x, y, 18.45, 0.09, 0.09, 0.09, GILT)
    f.limb((x, y, 18.5), (x, y, 19.05), 0.025, 0.006, GILT, 6)


def shop(f, s):
    """Timber shopfront: stall risers, splayed lobby returns and door."""
    c = s * PC
    for t in (-1, 1):
        y = c + t * 1.13
        bx(f, 0.36, 0.56, y, 1.14, G, 0.66, GREEN)
        bx(f, 0.32, 0.37, y, 0.86, 0.3, 0.36, GREEN)
        bx(f, 0.28, 0.58, y, 1.14, 0.82, 0.08, OAK)
        bx(f, 0.46, 0.5, y, 1.1, 0.9, 2.25, PANE)
        bx(f, 0.46, 0.5, y, 1.1, 3.25, 0.62, WARM)
        bx(f, 0.36, 0.52, y, 1.14, 3.15, 0.1, GREEN)
        for q, w in ((-0.54, 0.09), (-0.18, 0.045), (0.18, 0.045), (0.54, 0.09)):
            bx(f, 0.38, 0.52, y + q, w, 0.82, 3.08, GREEN)
        a, b = c + t * 0.58, c + t * 0.49
        for z0, z1, m in ((G, 0.85, GREEN), (0.85, 3.17, PANE), (3.17, 3.92, WARM)):
            f.face((0.48, a, z0), (1.24, b, z0), (1.24, b, z1), (0.48, a, z1), m)
            f.rail((0.48, a, z1), (1.24, b, z1), 0.07, GREEN)
        f.rail((0.86, (a + b) / 2, 0.85), (0.86, (a + b) / 2, 3.9), 0.045, GREEN)
        bx(f, -0.3, 0.02, c + t * 1.92, 0.3, 4.18, 0.7, TRIM)
        bx(f, -0.22, 0.02, c + t * 1.92, 0.22, 3.85, 0.34, TRIM)
        f.ball(-0.29, c + t * 1.92, 4.68, 0.08, 0.13, 0.13, ASH)
        bx(f, 1.18, 1.3, c + t * 0.45, 0.1, G, 3.76, GREEN)
        bx(f, 1.17, 1.24, c + t * 0.2, 0.3, 0.34, 0.62, GREEN)
    bx(f, 1.22, 1.3, c, 0.82, G, 2.5, OAK)
    bx(f, 1.19, 1.23, c, 0.6, 1.1, 1.4, PANE)
    bx(f, 1.18, 1.3, c, 0.96, 2.66, 0.12, GREEN)
    bx(f, 1.24, 1.3, c, 0.86, 2.78, 1.12, WARM)
    f.limb((1.13, c + s * 0.34, 1.0), (1.13, c + s * 0.34, 1.4), 0.02, 0.02, BRONZE, 6)
    bx(f, 0.34, 1.35, c, 3.4, 3.88, 0.27, GREEN)
    bx(f, -0.18, 0.02, c, 3.55, 4.22, 0.6, CLARET)
    for z in (4.27, 4.74):
        bx(f, -0.2, -0.17, c, 3.4, z, 0.025, GILT)
    # Matching recessed shopfronts line both sides of the public passage.
    for x0, x1 in ((0.55, 1), (3.75, 4.25), (7, 7.5)):
        bx(f, x0, x1, s * 3.61, 0.38, G, 3.74, ASH)
    bx(f, 0.55, 7.5, s * 3.61, 0.38, 3.9, 4.7, ASH)
    bx(f, 0.55, 7.5, s * 3.38, 0.08, 5.3, 0.25, TRIM)
    for x0 in (1, 4.25):
        x1 = x0 + 2.75
        bx(f, x0, x1, s * 3.75, 0.08, 0.75, 3.15, PANE)
        bx(f, x0, x1, s * 3.67, 0.22, G, 0.6, GREEN)
        for z in (0.74, 3.05, 3.82):
            bx(f, x0, x1, s * 3.64, 0.18, z, 0.08, GREEN)
        for i in range(5):
            x = x0 + 0.04 + i * 0.6675
            bx(f, x - 0.04, x + 0.04, s * 3.65, 0.16, 0.76, 3.1, GREEN)
        bx(f, x0, x1, s * 3.41, 0.04, 4.15, 0.5, CLARET)


def pavilion(f, s):
    c = s * PC
    bx(f, 1.35, 7.5, s * 6.35, 5.1, G, 4.74, BRICK)
    bx(f, 0.55, 7.5, s * 6.35, 5.1, 4.9, EAVES - 4.9, BRICK)
    for y, w, z in ((4.3, 1, G), (8.55, 0.7, G), (PC, 3.4, 4.15)):
        bx(f, 0.55, 1.35, s * y, w, z, 4.9 - z, ASH)
    wall(f, c, 4.8, G, 5, [(c, 3.4)], G, 4.15, ASH)
    pair, trio = [c - 0.95, c + 0.95], [c - 1.3, c, c + 1.3]
    wall(f, c, 4.8, 5, 8.45, [(y, 1.3) for y in pair], 5.8, 7.6, BRICK)
    wall(f, c, 4.8, 8.45, 11.15, [(y, 1.2) for y in pair], 9.1, 10.6, BRICK)
    wall(f, c, 4.8, 11.15, EAVES, [(y, 0.82) for y in trio], 11.7, 13.2, BRICK)
    for i, y in enumerate(pair):
        window(f, y, 5.85, 1.2, 1.7, head=1, glass=WARM if (i + s) % 3 == 0 else PANE)
        window(f, y, 9.15, 1.1, 1.4, head=2)
        swag(f, y, 8.98, 0.8)
    for i, y in enumerate(trio):
        window(f, y, 11.75, 0.8, 1, head=3, glass=WARM if i == 1 and s > 0 else PANE)
    for t in (-1, 1):
        y = c + t * 2.05
        bx(f, -0.13, 0, y, 0.7, G, 0.55, SHADE)
        for i in range(8):
            bx(f, -0.06, 0.02, y, 0.68, 0.75 + i * 0.43, 0.39, ASH)
        for i in range(19):
            w = 0.48 if i % 2 else 0.32
            bx(f, -0.055, 0.02, c + t * (2.4 - w / 2), w, 5.42 + i * 0.43, 0.37, TRIM)
    cornice(f, c, 4.8, 4.9, 0.34)
    cornice(f, c, 4.8, 8.38, 0.2)
    cornice(f, c, 4.8, 11.05, 0.2)
    cornice(f, c, 4.8, 13.58, 0.42)
    for z in (6.7, 9.85, 12.72):
        bx(f, -0.025, 0.01, c, 4.75, z, 0.12, TRIM)
    shaped(
        f,
        0,
        0.45,
        c,
        [
            (14, 2.2),
            (14.65, 2.2),
            (14.65, 1.95),
            (14.8, 1.78),
            (15.05, 1.63),
            (15.4, 1.52),
            (15.9, 1.45),
            (15.9, 1.65),
            (16.08, 1.65),
            (16.08, 1.3),
            (16.25, 1.1),
            (16.5, 0.95),
            (16.85, 0.85),
            (17.2, 0.82),
            (17.2, 1),
            (17.34, 1),
            (17.55, 0.84),
            (17.72, 0.55),
            (17.82, 0.25),
            (17.86, 0),
        ],
        BRICK,
    )
    window(f, c, 14.55, 1.15, 1.05, d=-0.03)
    bx(f, -0.12, 0.05, c, 3.2, 15.9, 0.16, TRIM)
    bezel(f, -0.06, c, 16.65, 0.38, 0.12, TRIM, 24)
    f.disk(-0.04, c, 16.65, 0.34, DARK)
    for a in (0, pi / 2):
        f.rail(
            (-0.06, c - 0.33 * cos(a), 16.65 - 0.33 * sin(a)),
            (-0.06, c + 0.33 * cos(a), 16.65 + 0.33 * sin(a)),
            0.04,
            OAK,
        )
    bx(f, -0.12, 0.05, c, 1.9, 17.2, 0.13, TRIM)
    for y, z in ((c, 17.84), (s * 8.58, 14.68)):
        f.lathe(
            0.2,
            y,
            [
                (z, 0.13),
                (z + 0.12, 0.13),
                (z + 0.18, 0.06),
                (z + 0.3, 0.15),
                (z + 0.45, 0.15),
                (z + 0.55, 0.05),
                (z + 0.85, 0.01),
            ],
            TRIM,
            12,
        )
    roof(f, c, 2.4, 2.9)
    bx(f, 0.45, 7.5, s * 8.81, 0.18, EAVES, 0.35, TRIM)
    bx(f, 4.5, 5.9, s * 8.3, 0.7, EAVES, 3.6, BRICK)
    for z, e in ((15.7, 0.04), (17.25, 0.06), (17.5, 0.1)):
        bx(f, 4.5 - e, 5.9 + e, s * 8.3, 0.7 + 2 * e, z, 0.13, TRIM)
    for x in (4.8, 5.2, 5.6):
        f.lathe(
            x,
            s * 8.3,
            [(17.6, 0.14), (18.05, 0.1), (18.12, 0.13), (18.2, 0.13), (18.2, 0.08), (18, 0.08)],
            BRICK,
            10,
        )


def roof(f, y, half, rise):
    f.gable(0.4, y, EAVES, half, rise, 7.1, LEAD)
    f.rail((0.45, y, EAVES + rise), (7.45, y, EAVES + rise), 0.14, LEAD)
    for i in range(12):
        x = 0.75 + i * 0.6
        for s in (-1, 1):
            f.rail((x, y + s * half, EAVES + 0.02), (x, y, EAVES + rise + 0.02), 0.045, LEAD)


def centre(f):
    bx(f, 0.55, 7.5, 0, 7.6, 8.55, EAVES - 8.55, BRICK)
    spandrel(f, 0, 8.55, ASH)
    spandrel(f, 7.5, 8.55, BRICK, True)
    ring(f, 0, 7.5, AW, AH, 0.1, TRIM)
    for x in (2, 3.9, 5.8, 7.32):
        ring(f, x, x + 0.18, 3.34, 2.22, 0.1, ASH)
    for x0, q, w in ((-0.12, 0, 0.2), (-0.2, 0.2, 0.18), (-0.3, 0.38, 0.18)):
        ring(f, x0, 0.05, AW + q, AH + q, w, TRIM)
    for t in (0.2, 0.35, 0.65, 0.8):
        ring(f, -0.34, 0.05, AW, AH, 0.6, ASH, pi * t - 0.035, pi * t + 0.035, 2)
    ring(f, -0.44, 0.05, AW, AH, 0.65, ASH, pi / 2 - 0.075, pi / 2 + 0.075, 3)
    f.ball(-0.46, 0, 8.22, 0.1, 0.15, 0.19, TRIM)
    for s in (-1, 1):
        y = s * 3.76
        bx(f, 0, 0.55, y, 0.68, G, 8.39, ASH)
        bx(f, -0.2, 0, y, 0.58, G, 5.04, ASH)
        for z, h, p, w in (
            (G, 0.5, 0.32, 0.74),
            (0.66, 0.1, 0.27, 0.68),
            (5.2, 0.1, 0.26, 0.66),
            (5.3, 0.16, 0.3, 0.7),
            (5.46, 0.14, 0.36, 0.78),
        ):
            bx(f, -p, 0.02, y, w, z, h, TRIM)
        for k in (-0.18, 0, 0.18):
            bx(f, -0.23, -0.19, y + k, 0.1, 0.95, 4.05, TRIM)
        for k in (-0.24, 0.24):
            f.ball(-0.3, y + k, 5.34, 0.09, 0.1, 0.1, ASH)
        bezel(f, -0.04, s * 3.62, 8.02, 0.33, 0.09, TRIM, 24)
        f.ball(-0.04, s * 3.62, 8.02, 0.1, 0.11, 0.11, CLARET)
        for k in range(8):
            f.ball(
                -0.03,
                s * 3.62 + 0.19 * cos(k * pi / 4),
                8.02 + 0.19 * sin(k * pi / 4),
                0.06,
                0.08,
                0.08,
                TRIM,
                7,
                4,
            )
    # Principal gilt inscription on its framed claret fascia.
    bx(f, -0.36, 0.02, 0, 7.2, 8.55, 0.17, TRIM)
    bx(f, -0.26, 0.02, 0, 7.2, 8.72, 0.9, CLARET)
    for z in (8.77, 9.53):
        bx(f, -0.285, -0.25, 0, 7, z, 0.03, GILT)
    letters(f, "LEADENHALL MARKET", -0.28, 0, 8.9, 6.45, 0.52, GILT, serif=True)
    cornice(f, 0, 7.3, 9.6, 0.46)
    # Windows over the entrance.
    wall(f, 0, 8.2, 8.55, EAVES, [(-2.35, 1.6), (0, 2.3), (2.35, 1.6)], 10.3, 12.75, BRICK)
    window(f, 0, 10.35, 2.2, 2.35, 4, head=1, glass=WARM)
    for s in (-1, 1):
        window(f, s * 2.35, 10.35, 1.5, 2.35, 3, head=2)
        swag(f, s * 2.35, 13.38, 1.1)
    for z in (11.1, 12.1):
        bx(f, -0.025, 0.01, 0, 8, z, 0.12, TRIM)
    for s in (-1, 0, 1):  # shallow iron window guards
        w = 2.1 if s == 0 else 1.4
        for z in (10.42, 10.8):
            f.rail((-0.13, s * 2.35 - w / 2, z), (-0.13, s * 2.35 + w / 2, z), 0.03, IRON)
        for i in range(11):
            y = s * 2.35 - w / 2 + i * w / 10
            f.rail((-0.13, y, 10.35), (-0.13, y, 10.84), 0.022, IRON)
    cornice(f, 0, 8.2, 13.58, 0.5)
    shaped(
        f,
        0,
        0.5,
        0,
        [
            (14, 3.6),
            (14.75, 3.6),
            (14.75, 3.35),
            (14.9, 3.15),
            (15.1, 2.96),
            (15.4, 2.78),
            (15.8, 2.62),
            (16.3, 2.5),
            (16.3, 2.7),
            (16.48, 2.7),
            (16.48, 2.25),
            (16.65, 2.0),
            (16.9, 1.8),
            (17.3, 1.62),
            (17.8, 1.52),
            (17.8, 1.72),
            (17.96, 1.72),
            (18.2, 1.55),
            (18.45, 1.22),
            (18.63, 0.8),
            (18.74, 0.4),
            (18.78, 0),
        ],
        BRICK,
        cope=0.16,
    )
    window(f, 0, 14.6, 2.4, 1.3, 4, d=-0.03)
    for s in (-1, 1):
        bx(f, -0.1, 0.02, s * 1.95, 0.3, 14.1, 2.15, TRIM)
        bx(f, -0.16, 0.02, s * 1.95, 0.4, 16.12, 0.16, TRIM)
        f.ball(-0.1, s * 1.95, 15.3, 0.07, 0.11, 0.16, ASH)
        f.lathe(
            0.22,
            s * 2.57,
            [(16.5, 0.13), (16.62, 0.13), (16.7, 0.06), (16.85, 0.15), (17, 0.13), (17.3, 0.01)],
            TRIM,
            12,
        )
    bx(f, -0.16, 0.05, 0, 5.2, 16.3, 0.16, TRIM)
    crest(f, 16.56)
    bx(f, -0.14, 0.05, 0, 3.3, 17.84, 0.12, TRIM)
    letters(f, "1881", -0.04, 0, 18.05, 0.95, 0.32, GILT, serif=True)
    f.lathe(
        0.24,
        0,
        [(18.74, 0.2), (18.86, 0.2), (18.92, 0.08), (19.05, 0.16), (19.17, 0.12), (19.42, 0.01)],
        TRIM,
        12,
    )
    roof(f, 0, 4.1, 3.8)


def draw(f):
    """Leadenhall Market, Gracechurch Street entrance, Sir Horace Jones, 1881."""
    centre(f)
    for s in (-1, 1):
        pavilion(f, s)
        shop(f, s)
        turret(f, s * 4.1)
